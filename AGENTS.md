# internacoes-rj
Permanência e glosa das internações de planos de saúde no RJ (ANS/TISS), em Power BI. Nunca usar nome, logo ou cor de hospital real no painel.

- Dados: `pipeline/baixar.py` → `pipeline/transformar.py` (roda `sql/*.sql` em ordem) → `dados/modelo/*.parquet`. Conferir: `testes/conferir.py` e `--sabotar`.
- Painel: `powerbi/Internacoes-RJ.pbip` (TMDL + PBIR) é a fonte da verdade; edite no Power BI Desktop ou no texto, com o Desktop fechado.
- Medida nova vai em `_Medidas`, com `///` dizendo o critério. Razão sempre com `DIVIDE` de somas.
- `dados/referencia/terminologias.csv` saiu do zip TUSS 202611 da ANS (420 MB, não guardado).
- Permanência = 1 quer dizer entrada e saída no mesmo dia; -1 = não calculada.
- Um Power BI Desktop por vez (~4 a 5,5 GB de RAM cada): `contexto-ia\rules\maquina-windows.md`.
- Rótulo encostando na barra: a folga vem do eixo, com `start`/`end` do `valueAxis` ligados a medida (`Eixo do desvio mínimo`/`máximo`), que acompanha o filtro. Fonte e margem não resolvem.
- A nota da Autogestão (página Glosa) tem número escrito à mão; `testes/conferir.py` confere o texto.
- `cardVisual` corta o número se a folga ficar só em `padding`: zerar também `layout` (`cellPadding`, `paddingUniform`) no seletor `{"id":"default"}`.
- Eixo de meses contínuo: `axisType` é `'Scalar'`. Barra de série única só pega cor com `fill` sem seletor. Largura de coluna de matriz pede `scopeId` por valor da coluna.
- Captura para o README: só depois de "Atualizar" terminar e com o mouse fora da janela (o hover desenha ícones); as primeiras páginas podem sair em branco, é recapturar.
- Conferir medidas, com o painel aberto e atualizado: `powershell -File testes\conferir_dax.ps1`.
- Validar sem abrir janela: `TmdlSerializer.DeserializeDatabaseFromFolder` da `Microsoft.PowerBI.Tabular.dll` do Desktop, no PowerShell 5.1.
- Escala logarítmica no PBIR é `logAxisScale` (booleano); `axisScale` é ignorado sem aviso. Nomes de propriedade: `reportThemeSchema` em microsoft/powerbi-desktop-samples.
- Atualização que falha não muda o estado das tabelas (`NoData`): o motivo está na janela "Atualizar" do Desktop.

## Stack
Power BI porque é a ferramenta comum em hospital e operadora, e o formato PBIP deixa o painel versionado em texto. DuckDB + SQL no preparo: 1,8 milhão de linhas em segundos. Descartado: painel HTML, que perderia o modelo semântico e as medidas DAX.
