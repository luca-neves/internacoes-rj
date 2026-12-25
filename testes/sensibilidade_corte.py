"""Mostra como a taxa de glosa muda conforme o corte de valores impossíveis. É a base da escolha em docs/metodologia.md.

Uso: python -X utf8 testes/sensibilidade_corte.py
"""
from pathlib import Path

import duckdb

FATO = (Path(__file__).resolve().parent.parent / "dados" / "modelo" / "fInternacao.parquet").as_posix()
CORTES = {
    "sem corte": "false",
    "500x": "(pago > 1 and informado / pago > 500) or (pago <= 1 and informado > 1000000)",
    "100x (adotado)": "(pago > 1 and informado / pago > 100) or (pago <= 1 and informado > 1000000)",
    "20x": "(pago > 1 and informado / pago > 20) or (pago <= 1 and informado > 1000000)",
}
print("| Corte | Internações fora | Glosa 2024 | Glosa 2025 | Menor mês | Maior mês |\n|---|---|---|---|---|---|")
for nome, regra in CORTES.items():
    fora, a24, a25, menor, maior = duckdb.sql(f"""
        with m as (select mes, sum(glosa) g, sum(informado) i from '{FATO}' where not ({regra}) group by mes)
        select (select count(*) from '{FATO}' where {regra}), sum(g) filter (year(mes) = 2024) / sum(i) filter (year(mes) = 2024),
               sum(g) filter (year(mes) = 2025) / sum(i) filter (year(mes) = 2025), min(g / i), max(g / i) from m""").fetchone()
    print(f"| {nome} | {fora} | " + " | ".join(f"{100 * float(v):.1f}%".replace(".", ",") for v in (a24, a25, menor, maior)) + " |")
