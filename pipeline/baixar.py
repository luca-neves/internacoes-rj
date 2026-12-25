"""Baixa da ANS as internações de planos de saúde no RJ (TISS hospitalar consolidado), um arquivo por mês.

Uso: python -X utf8 pipeline/baixar.py            baixa o que falta
     python -X utf8 pipeline/baixar.py --de-novo  baixa tudo outra vez (a ANS republica meses antigos)
"""
import argparse
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "dados" / "bruto"
URL = "https://dadosabertos.ans.gov.br/FTP/PDA/TISS/HOSPITALAR/{ano}/RJ/RJ_{ano}{mes:02d}_HOSP_CONS.zip"
ANOS = (2024, 2025)
TENTATIVAS = 4


def baixar(ano: int, mes: int, de_novo: bool) -> str | None:
    """Devolve a mensagem de erro, ou None se o arquivo está bom no disco."""
    url = URL.format(ano=ano, mes=mes)
    destino = BRUTO / url.rsplit("/", 1)[1]
    if destino.exists() and not de_novo:
        return None
    erro = ""
    for tentativa in range(TENTATIVAS):
        try:
            with urllib.request.urlopen(url, timeout=60) as resposta:
                conteudo = resposta.read()
            provisorio = destino.with_suffix(".parcial")
            provisorio.write_bytes(conteudo)
            with zipfile.ZipFile(provisorio) as pacote:
                if pacote.testzip():
                    raise zipfile.BadZipFile("conteúdo corrompido")
            provisorio.replace(destino)  # só troca o arquivo bom depois de conferir o novo
            return None
        except (urllib.error.URLError, TimeoutError, zipfile.BadZipFile, ConnectionError) as falha:
            erro = f"{destino.name}: {falha}"
            time.sleep(2 ** tentativa)
    return erro


def main() -> int:
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--de-novo", action="store_true")
    de_novo = argumentos.parse_args().de_novo
    BRUTO.mkdir(parents=True, exist_ok=True)
    meses = [(ano, mes) for ano in ANOS for mes in range(1, 13)]
    with ThreadPoolExecutor(max_workers=4) as fila:
        erros = [e for e in fila.map(lambda m: baixar(*m, de_novo), meses) if e]
    for erro in erros:
        print("FALHOU", erro, file=sys.stderr)
    print(f"{len(meses) - len(erros)} de {len(meses)} meses no disco em {BRUTO}")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
