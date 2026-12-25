"""Confere o modelo por um caminho independente: relê os arquivos da ANS com o csv do Python, sem DuckDB nem o SQL do projeto.

Uso: python -X utf8 testes/conferir.py             confere (saída 0 = tudo fecha)
     python -X utf8 testes/conferir.py --sabotar   estraga o modelo em memória e exige que cada erro seja pego
"""
import argparse
import csv
import io
import json
import sys
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "dados" / "modelo"
NOTA = RAIZ / "powerbi/Internacoes-RJ.Report/definition/pages/glosa/visuals/glosa_nota_autogestao/visual.json"
ALTAS_E_OUTRAS = set(range(11, 20)) - {13, 17} | {31, 32, 41, 42, 43} | set(range(61, 68))


def numero(texto: str) -> Decimal:
    return Decimal(texto.replace(",", "."))


def ler_mes(arquivo: Path) -> tuple[str, dict]:
    total: dict = defaultdict(Decimal)
    with zipfile.ZipFile(arquivo) as pacote:
        with pacote.open(pacote.namelist()[0]) as bruto:
            for linha in csv.DictReader(io.TextIOWrapper(bruto, encoding="utf-8"), delimiter=";"):
                informado, pago, glosa = (numero(linha[c]) for c in ("VL_EVENTO_INFORMADO", "VL_EVENTO_PAGO", "VL_EVENTO_GLOSA"))
                total["internacoes"] += 1
                extremo = (pago > 1 and informado > 100 * pago) or (pago <= 1 and informado > 1_000_000)
                if linha["LG_VALOR_PREESTABELECIDO"] != "1" and not extremo:
                    total["informado"] += informado
                    total["pago"] += pago
                    total["glosa"] += glosa
                dias, motivo = int(linha["TEMPO_DE_PERMANENCIA"]), int(linha["CD_MOTIVO_SAIDA"] or 0)
                if linha["CD_REGIME_INTERNACAO"] == "1" and motivo in ALTAS_E_OUTRAS and 1 <= dias <= 365:
                    total["saidas"] += 1
                    total["dias"] += dias
    return arquivo.name[3:9], total


def do_modelo(fato: pd.DataFrame, situacao: pd.DataFrame) -> pd.DataFrame:
    base = fato.merge(situacao, on="id_situacao", validate="many_to_one")
    base["mes"] = pd.to_datetime(base["mes"]).dt.strftime("%Y%m")
    valor, saida = base[base["valor_valido"]], base[base["permanencia_valida"]]
    return pd.DataFrame({
        "internacoes": base.groupby("mes").size(),
        "informado": valor.groupby("mes")["informado"].sum(),
        "pago": valor.groupby("mes")["pago"].sum(),
        "glosa": valor.groupby("mes")["glosa"].sum(),
        "saidas": saida.groupby("mes").size(),
        "dias": saida.groupby("mes")["dias"].sum(),
    }).fillna(0)


def comparar(fonte: dict, fato: pd.DataFrame, dimensoes: dict) -> list[str]:
    erros = []
    modelo = do_modelo(fato, dimensoes["dSituacao"])
    if set(modelo.index) != set(fonte):
        erros.append("meses diferentes entre a fonte e o modelo")
    for mes in sorted(set(fonte) & set(modelo.index)):
        for medida in modelo.columns:
            esperado, achado = float(fonte[mes][medida]), float(modelo.loc[mes, medida])
            if abs(esperado - achado) > 0.05:
                erros.append(f"{mes} {medida}: fonte {esperado:.2f}, modelo {achado:.2f}")
    validas = fato.merge(dimensoes["dSituacao"], on="id_situacao")
    validas = validas[validas["permanencia_valida"]]
    if validas["dias_esperados"].isna().any():
        erros.append("saída válida sem permanência esperada")
    razao = validas["dias"].sum() / validas["dias_esperados"].sum()
    if abs(razao - 1) > 0.0005:
        erros.append(f"observado ÷ esperado do estado deveria ser 1 e deu {razao:.4f}")
    for tabela, chave in (("dOperadora", "id_operadora"), ("dPaciente", "id_paciente"), ("dMunicipio", "cod_municipio"),
                          ("dDiagnostico", "cid3"), ("dAtendimento", "id_atendimento"), ("dMotivoSaida", "cod_motivo"),
                          ("dSituacao", "id_situacao")):
        dimensao = dimensoes[tabela][chave]
        if dimensao.duplicated().any():
            erros.append(f"{tabela}: chave repetida")
        if not fato[chave].isin(dimensao).all():
            erros.append(f"{tabela}: internação sem par na dimensão")
    return erros


def conferir_nota(fato: pd.DataFrame, dimensoes: dict) -> list[str]:
    """A nota da página Glosa tem números escritos à mão: se a base mudar, ela precisa mudar junto."""
    base = fato.merge(dimensoes["dSituacao"], on="id_situacao").merge(dimensoes["dOperadora"], on="id_operadora")
    base = base[base["valor_valido"] & (base["modalidade"] == "Autogestão")]
    # centavos inteiros: comparar "dobro exato" em ponto flutuante perderia contas
    cobrado, pago, glosa = ((base[c].astype(float) * 100).round().astype("int64") for c in ("informado", "pago", "glosa"))
    multiplo = (pago > 0) & ((pago == 2 * cobrado) | (pago == 3 * cobrado))
    milhar = lambda n: f"{n:,}".replace(",", ".")
    esperados = (f"{100 * (pago.sum() + glosa.sum()) / cobrado.sum():.1f}%".replace(".", ","),
                 f"{milhar((pago + glosa > cobrado).sum())} das {milhar(len(base))} contas", f"em {milhar(multiplo.sum())},")
    paragrafos = json.loads(NOTA.read_text(encoding="utf-8"))["visual"]["objects"]["general"][0]["properties"]["paragraphs"]
    texto = "".join(trecho["value"] for paragrafo in paragrafos for trecho in paragrafo["textRuns"])
    return [f"nota da Autogestão não traz '{trecho}'" for trecho in esperados if trecho not in texto]


def main() -> int:
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--sabotar", action="store_true")
    sabotar = argumentos.parse_args().sabotar
    with ProcessPoolExecutor(max_workers=6) as fila:
        fonte = dict(fila.map(ler_mes, sorted((RAIZ / "dados" / "bruto").glob("*_HOSP_CONS.zip"))))
    tabelas = {arquivo.stem: ler_parquet(arquivo) for arquivo in MODELO.glob("*.parquet")}
    fato = tabelas.pop("fInternacao")
    erros = comparar(fonte, fato, tabelas) + conferir_nota(fato, tabelas)
    if not sabotar:
        for erro in erros:
            print("ERRO", erro)
        soma = Counter()
        for total in fonte.values():
            soma.update(total)
        print(f"{int(soma['internacoes'])} internações, glosa {100 * soma['glosa'] / soma['informado']:.2f}%, "
              f"permanência {soma['dias'] / soma['saidas']:.3f} dias. {'FALHOU' if erros else 'Tudo fecha.'}")
        return 1 if erros else 0

    def trocar(coluna, funcao):
        copia = fato.copy()
        copia[coluna] = funcao(copia[coluna])
        return copia
    um_valor = lambda s: s.astype(float).where(s.index != s.index[1000], s.astype(float) + 10)
    sabotagens = {
        "linha perdida": fato.iloc[1:],
        "glosa alterada em R$ 10": trocar("glosa", um_valor),
        "linha duplicada": pd.concat([fato, fato.iloc[[5]]]),
        "esperado 1% maior": trocar("dias_esperados", lambda s: s * 1.01),
        "município inexistente": trocar("cod_municipio", lambda s: s.where(s.index != s.index[0], "999999")),
        "corte de valor ignorado": None,
    }
    passou = not erros
    for nome, estragado in sabotagens.items():
        dimensoes = tabelas
        if estragado is None:
            estragado = fato
            dimensoes = {**tabelas, "dSituacao": tabelas["dSituacao"].assign(valor_valido=True)}
        pego = bool(comparar(fonte, estragado, dimensoes))
        passou &= pego
        print("pego   " if pego else "ESCAPOU", nome)
    # uma conta de Autogestão a mais acima do cobrado já tem de invalidar o texto da nota
    autogestao = tabelas["dOperadora"].query("modalidade == 'Autogestão'")["id_operadora"]
    validas = tabelas["dSituacao"].query("valor_valido")["id_situacao"]
    alvo = fato[fato["id_operadora"].isin(autogestao) & fato["id_situacao"].isin(validas) & (fato["pago"] + fato["glosa"] < fato["informado"])].index[0]
    estragado = fato.copy()
    estragado["pago"] = estragado["pago"].astype(float)
    estragado.loc[alvo, "pago"] = float(estragado.loc[alvo, "informado"]) * 2
    pego = bool(conferir_nota(estragado, tabelas))
    passou &= pego
    print("pego   " if pego else "ESCAPOU", "nota da Autogestão desatualizada")
    return 0 if passou else 1


def ler_parquet(arquivo: Path) -> pd.DataFrame:
    # DuckDB aqui é só leitor de arquivo: o pyarrow não está instalado e nenhuma conta passa por ele
    import duckdb
    return duckdb.sql(f"select * from '{arquivo.as_posix()}'").df()


if __name__ == "__main__":
    sys.exit(main())
