"""Recebe o resultado das medidas DAX (ano × modalidade) e compara com SQL sobre os .parquet. Chamado por conferir_dax.ps1."""
import json
import sys
from pathlib import Path

import duckdb

MODELO = (Path(__file__).resolve().parent.parent / "dados" / "modelo").as_posix()
VALOR, SAIDA = "filter (where valor_valido)", "filter (where permanencia_valida)"
MEDIDAS = {
    "Internações": "count(*)",
    "Saídas hospitalares": f"count(*) {SAIDA}",
    "Dias de internação": f"sum(dias) {SAIDA}",
    "Dias esperados": f"sum(dias_esperados) {SAIDA}",
    "Saídas com UTI": "count(*) filter (where permanencia_valida and dias_uti > 0)",
    "Óbitos": "count(*) filter (where permanencia_valida and grupo_saida = 'Óbito')",
    "Valor cobrado": f"sum(informado) {VALOR}",
    "Valor pago": f"sum(pago) {VALOR}",
    "Valor glosado": f"sum(glosa) {VALOR}",
    "Taxa de glosa": f"sum(glosa) {VALOR} / sum(informado) {VALOR}",
    "Permanência média": f"sum(dias) {SAIDA} / count(*) {SAIDA}",
    "Índice de permanência": f"sum(dias) {SAIDA} / sum(dias_esperados) {SAIDA}",
    "Taxa de glosa sem corte": "sum(glosa) / sum(informado)",
    "Contas excluídas": "count(*) filter (where not valor_valido)",
    "Sem diagnóstico": "count(*) filter (where cid3 = 'N/I')",
}
# medidas da página Prioridades: município × diagnóstico com 30 ou mais saídas e dias acima do esperado
FOCOS = {
    "Focos": "count(*)",
    "Dias a mais": "sum(a_mais)",
    "% nos 10 maiores focos": "sum(a_mais) filter (where posicao <= 10) / sum(a_mais)",
}
dax = {(l["ano"], l["modalidade"]): l for l in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))}
sql = duckdb.sql(f"""
    select year(mes), modalidade, {', '.join(f'({conta})::double' for conta in MEDIDAS.values())}
    from '{MODELO}/fInternacao.parquet' join '{MODELO}/dSituacao.parquet' using (id_situacao)
    join '{MODELO}/dOperadora.parquet' using (id_operadora) join '{MODELO}/dMotivoSaida.parquet' using (cod_motivo)
    group by 1, 2""").fetchall()
focos = {(ano, modalidade): valores for ano, modalidade, *valores in duckdb.sql(f"""
    with par as (
        select year(mes) as ano, modalidade, municipio, diagnostico, sum(dias) - sum(dias_esperados) as a_mais
        from '{MODELO}/fInternacao.parquet' join '{MODELO}/dSituacao.parquet' using (id_situacao)
        join '{MODELO}/dOperadora.parquet' using (id_operadora) join '{MODELO}/dMunicipio.parquet' using (cod_municipio)
        join '{MODELO}/dDiagnostico.parquet' using (cid3)
        where permanencia_valida and cid3 <> 'N/I'
        group by all having count(*) >= 30 and a_mais > 0),
    ordenado as (select *, row_number() over (partition by ano, modalidade order by a_mais desc) as posicao from par)
    select ano, modalidade, {', '.join(f'({conta})::double' for conta in FOCOS.values())} from ordenado group by 1, 2""").fetchall()}
erros = [] if len(dax) == len(sql) else [f"DAX tem {len(dax)} grupos e o SQL {len(sql)}"]
for ano, modalidade, *valores in sql:
    linha = dax.get((ano, modalidade), {})
    for medida, esperado in zip([*MEDIDAS, *FOCOS], [*valores, *focos.get((ano, modalidade), [None] * len(FOCOS))]):
        achado = linha.get(medida) or 0
        if abs(achado - (esperado or 0)) > max(1e-6, abs(esperado or 0) * 1e-7):
            erros.append(f"{ano} {modalidade} · {medida}: DAX {achado}, SQL {esperado}")
print("\n".join(erros[:20]) or f"{len(sql)} grupos × {len(MEDIDAS) + len(FOCOS)} medidas: DAX e SQL iguais.")
sys.exit(1 if erros else 0)
