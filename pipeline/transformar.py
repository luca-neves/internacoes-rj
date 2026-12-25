"""Transforma os arquivos da ANS no modelo estrela que o Power BI importa (dados/modelo/*.parquet).

Uso: python -X utf8 pipeline/transformar.py
"""
import json
import sys
import zipfile
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
BRUTO, CSV = RAIZ / "dados" / "bruto", RAIZ / "dados" / "csv"
REFERENCIA, MODELO = RAIZ / "dados" / "referencia", RAIZ / "dados" / "modelo"
TABELAS = ("fInternacao", "dOperadora", "dPaciente", "dMunicipio", "dDiagnostico", "dAtendimento", "dMotivoSaida", "dSituacao")
MESES_ESPERADOS = 24


def extrair_csv() -> None:
    CSV.mkdir(parents=True, exist_ok=True)
    for arquivo in sorted(BRUTO.glob("*_HOSP_CONS.zip")):
        with zipfile.ZipFile(arquivo) as pacote:
            for interno in pacote.namelist():
                destino = CSV / Path(interno).name
                if not destino.exists() or destino.stat().st_mtime < arquivo.stat().st_mtime:
                    destino.write_bytes(pacote.read(interno))


def carregar_referencias(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("create table termo as select tabela, codigo::int codigo, termo from read_csv(?, header=true)",
                [str(REFERENCIA / "terminologias.csv")])
    municipios = json.loads((REFERENCIA / "municipios_rj.json").read_text(encoding="utf-8"))
    con.execute("create table municipio (cod_municipio varchar, municipio varchar, regiao varchar)")
    # A ANS usa o código do IBGE sem o dígito verificador
    con.executemany("insert into municipio values (?, ?, ?)",
                    [(str(m["id"])[:6], m["nome"], m["microrregiao"]["mesorregiao"]["nome"]) for m in municipios])
    con.execute("create table cid_categoria (cid3 varchar, descricao varchar)")
    con.execute("create table cid_capitulo (numero int, inicio varchar, fim varchar, capitulo varchar)")
    with zipfile.ZipFile(REFERENCIA / "cid10.zip") as pacote:
        def linhas(nome: str) -> list[list[str]]:
            return [linha.split(";") for linha in pacote.read(nome).decode("latin-1").splitlines()[1:] if linha.strip()]
        con.executemany("insert into cid_categoria values (?, ?)", [(c[0], c[2]) for c in linhas("CID-10-CATEGORIAS.CSV")])
        con.executemany("insert into cid_capitulo values (?, ?, ?, ?)",
                        [(int(c[0]), c[1], c[2], " ".join(c[3].split(" - ", 1)[1].split())) for c in linhas("CID-10-CAPITULOS.CSV")])


def montar(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("create table bruto as select * from read_csv(?, delim=';', header=true, all_varchar=true, union_by_name=true)",
                [str(CSV / "*_HOSP_CONS.csv")])
    meses = con.execute("select count(distinct ANO_MES_EVENTO) from bruto").fetchone()[0]
    if meses != MESES_ESPERADOS:
        raise SystemExit(f"Esperava {MESES_ESPERADOS} meses e achei {meses}. Rode pipeline/baixar.py.")
    for roteiro in sorted((RAIZ / "sql").glob("*.sql")):
        con.execute(roteiro.read_text(encoding="utf-8"))
    linhas_brutas, linhas_fato = con.execute("select (select count(*) from bruto), (select count(*) from fInternacao)").fetchone()
    if linhas_brutas != linhas_fato:
        raise SystemExit(f"O modelo ficou com {linhas_fato} internações e a fonte tem {linhas_brutas}.")


def main() -> int:
    extrair_csv()
    MODELO.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    carregar_referencias(con)
    montar(con)
    for tabela in TABELAS:
        con.execute(f"copy (select * from {tabela} order by all) to '{(MODELO / f'{tabela}.parquet').as_posix()}' (format parquet, compression snappy)")
        print(f"{tabela}: {con.execute(f'select count(*) from {tabela}').fetchone()[0]:,}".replace(",", "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
