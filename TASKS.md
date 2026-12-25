# internacoes-rj

## Onde parei
24/12/2026 · Claude Opus 5.6 — páginas Prioridades e Município, variação sobre 2024 em cada indicador e anos sobrepostos; 18 medidas DAX iguais ao SQL, `conferir.py` fechando e 7 sabotagens pegas.

## Pendências
- [ ] Detalhe do município por clique (drill-through): hoje se escolhe na lista da página Município.

## Quebrado / não verificado
- Causa de o pago ser o dobro ou o triplo exato do cobrado em 4.015 contas da Autogestão: a ANS não informa.
- 24/12, 20:02: a abertura ficou parada em "Sem título" duas vezes com a máquina carregada; sozinho, o mesmo projeto abriu em 6 s, sem mudança. Causa não confirmada.
- `conferir_dax.ps1` cobre 18 medidas, por ano e modalidade. As de formatação (`Anos · …`, `Variação · …`, `Estado · …`) só foram vistas na tela.
- 24/12, 22:06: uma atualização parou com "referência cíclica" em `dMotivoSaida`; reaberto sem mudar nada, atualizou em 21 s, três vezes seguidas. Causa não confirmada.
- Causa das contas cobradas em ~1.000 vezes o pago: inferida, sem confirmação da ANS.

## Decisões
- 24/12/2026 · Foco = município × diagnóstico com 30 ou mais saídas e dias acima do esperado, sem as internações sem CID — porquê: aponta onde investigar; "Não informado" lideraria a lista sem dizer nada.
- 24/12/2026 · Dispersão só com municípios de 1.000 ou mais saídas — porquê: os muito pequenos têm índice instável e espremiam os outros.
- 24/12/2026 · Capítulos da CID com nome curto — porquê: o oficial tem até 100 letras e cortava nos gráficos.
- 24/12/2026 · Modalidades com nome curto (Medicina de grupo, Cooperativa médica, Seguradora) — porquê: o nome da ANS cortava nos gráficos.
- 24/12/2026 · Laranja só para glosa e excesso; azul para o resto; cinza para referência — porquê: a cor carrega o sentido e o par passa em daltonismo.
- 24/12/2026 · A Autogestão fica no gráfico com nota, sem tirar as contas acima do cobrado — porquê: é o dado publicado e a causa não é conhecida.
- 24/12/2026 · Corte de valor em 100 vezes o pago — porquê: 500 deixa meses inflados e 20 tira glosa que pode ser real (`testes/sensibilidade_corte.py`).
- 24/12/2026 · Sem ocupação de leitos nem comparação entre hospitais — porquê: a fonte não identifica o prestador.
- 24/12/2026 · Dados tratados (26 MB) no repositório — porquê: quem clona abre o painel sem baixar nada; são dados abertos.

## Histórico
- 24/12/2026 · Claude Opus 5.6 — painel redesenhado (lateral com navegação e filtros, indicadores com os dois anos) e visto no Power BI; DAX igual ao SQL e `conferir.py` fechando. Próximo: o Operador revisar.
- 24/12/2026 · Claude Opus 5.6 — rótulos da Permanência soltos da barra e nota da Autogestão na página Glosa, vistos no Power BI; DAX igual ao SQL e `conferir.py` fechando.
- 24/12/2026 · Claude Opus 5.6 — painel aberto no Power BI Desktop, DAX igual ao SQL e as 5 páginas vistas e corrigidas; imagens no README.
