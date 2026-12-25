# Internações por plano de saúde no RJ: permanência e glosa

Painel em Power BI sobre 1,8 milhão de internações publicadas pela ANS (2024 e 2025). Responde a duas perguntas: onde o paciente fica internado mais que o esperado para o seu perfil, e quanto do valor cobrado as operadoras recusam.

![Visão geral](docs/img/visao-geral.png)

## O que os dados mostram

| Medida | Resultado |
|---|---|
| Permanência média | 4,3 dias em 1,2 milhão de saídas hospitalares |
| Autogestão | 31% mais dias que o esperado para o mesmo diagnóstico, tipo, caráter e idade |
| Niterói | 13% mais dias que o esperado; Volta Redonda, 36% menos |
| Focos | 1.129 pares de município e diagnóstico passam do esperado e somam 212.531 dias a mais |
| Concentração | os 10 maiores focos somam 16,6% desses dias; o maior é R68 (outros sintomas e sinais gerais), no Rio |
| Taxa de glosa | 8,65% do valor cobrado |
| Taxa de glosa sem tratar a base | 97% em outubro de 2025, por contas cobradas em cerca de 1.000 vezes o valor pago |

O índice não ajusta por gravidade: aponta onde investigar. Critérios e limites em [docs/metodologia.md](docs/metodologia.md).

## Como abrir
1. Clone o repositório. Os dados tratados já estão em `dados/modelo`.
2. Abra `powerbi/Internacoes-RJ.pbip` no Power BI Desktop.
3. Se a pasta não for `C:\internacoes-rj`, mude o parâmetro `PastaDados`. Depois clique em **Atualizar**.

## Como refazer os dados
```
pip install -r requirements.txt
python -X utf8 pipeline/baixar.py
python -X utf8 pipeline/transformar.py
python -X utf8 testes/conferir.py
```

## Como é feito
- **Dados:** Python baixa os 24 meses e o DuckDB monta o modelo estrela em SQL (`sql/`), em segundos.
- **Modelo:** uma fato, oito dimensões e as medidas em DAX, versionadas em texto (TMDL).
- **Conferência:** `testes/conferir.py` relê os arquivos originais sem usar o SQL do projeto e compara mês a mês. Com `--sabotar`, estraga o modelo de sete formas e exige que cada erro seja pego.

- **Medidas:** `testes/conferir_dax.ps1` roda 18 medidas DAX no modelo aberto e compara com o mesmo cálculo em SQL.

## Páginas
![Prioridades](docs/img/prioridades.png)
![Município](docs/img/municipio.png)
![Permanência](docs/img/permanencia.png)
![Glosa](docs/img/glosa.png)
![UTI e desfecho](docs/img/uti.png)
![Qualidade do dado](docs/img/qualidade.png)

Projeto independente, sem vínculo com hospitais, operadoras ou a ANS. Código sob licença [MIT](LICENSE); os dados são abertos, da ANS.
