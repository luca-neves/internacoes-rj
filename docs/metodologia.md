# Metodologia

## Fonte
Internações de planos de saúde com prestador no RJ, de janeiro de 2024 a dezembro de 2025: [dados abertos da ANS, TISS hospitalar](https://dadosabertos.ans.gov.br/FTP/PDA/TISS/HOSPITALAR/), arquivo consolidado (uma linha por internação). A nota técnica da ANS (`dados/referencia/nota_tecnica.pdf`) avisa que os registros não recebem limpeza estatística. Nomes dos códigos: tabelas TUSS 23, 39, 41 e 57 (versão 202611), CID-10 do DATASUS e municípios do IBGE.

## Valores impossíveis
Em 2025, sobretudo de setembro a novembro, há contas com o valor cobrado perto de 1.000 vezes o valor pago. Somadas como estão, levam a taxa de glosa de outubro de 2025 a 97%. O padrão sugere erro de preenchimento na origem; a ANS não confirma a causa.

Saem das contas de valor as internações cobradas em mais de 100 vezes o pago e as de mais de R$ 1 milhão sem pagamento. O corte de 500 vezes ainda deixa meses inflados, e o de 20 vezes começa a tirar glosas altas que podem ser reais.

| Corte | Internações fora | Glosa 2024 | Glosa 2025 | Menor mês | Maior mês |
|---|---|---|---|---|---|
| sem corte | 0 | 9,9% | 82,5% | 6,0% | 96,8% |
| 500x | 5942 | 9,5% | 19,4% | 6,9% | 44,6% |
| 100x (adotado) | 9975 | 9,0% | 8,3% | 6,9% | 11,5% |
| 20x | 23519 | 8,4% | 7,5% | 6,4% | 9,3% |

Contratos de valor fixo também ficam fora: o pagamento não depende do serviço cobrado. As internações excluídas continuam no modelo, com o motivo em `dSituacao`.

## Autogestão: pago + glosado acima do cobrado
Na Autogestão, o pago (93,9%) e o glosado (8,1%) somam 102,0% do cobrado, e o "Sem desfecho", que é a diferença, fica em −2,0%. Das 252.426 contas dela que entram no valor, 13.875 (5,5%) têm pago + glosado acima do cobrado. Em 2.796 o pago é exatamente o dobro do cobrado e em 1.219, exatamente o triplo. O efeito se concentra em 2024 (105,9%; em 2025, 98,7%) e nas operadoras de grande porte.

A ANS não informa a causa, e as contas continuam no cálculo como foram publicadas. `testes/conferir.py` acusa se os números da nota da página Glosa deixarem de bater com a base.

## Permanência
Conta só a saída de regime hospitalar: alta, transferência ou óbito, com 1 a 365 dias. Entrada e saída no mesmo dia valem 1 dia, como a ANS publica. Ficam fora a conta parcial de quem seguiu internado, o encerramento administrativo, o hospital-dia e a internação domiciliar.

**Permanência esperada:** média do estado para o mesmo diagnóstico (3 caracteres da CID), tipo de internação, caráter e faixa etária. Grupo com menos de 30 saídas passa para um mais amplo. No estado inteiro, observado e esperado são iguais por construção.

**Índice = observado ÷ esperado.** O ajuste não enxerga gravidade, comorbidade nem o hospital. Índice alto indica onde investigar e não prova ineficiência.

## Focos (página Prioridades)
Foco é o par município e diagnóstico com 30 ou mais saídas e dias acima do esperado. "Dias a mais" soma só os focos, sem descontar os pares abaixo do esperado, e por isso é maior que o saldo do estado, que fica perto de zero por construção. As internações sem CID ficam de fora. Um ano sozinho tem menos focos que os dois juntos, porque menos pares chegam a 30 saídas.

## O que a fonte não permite
- Ocupação de leitos e comparação entre hospitais: o prestador não é identificado.
- Motivo da glosa ou item glosado: a glosa vem no total da internação.
- Diagnóstico completo: o envio da CID é opcional por decisão judicial.
- Novembro e dezembro de 2025 têm menos internações que os outros meses; envios atrasados são a explicação provável, não confirmada.
