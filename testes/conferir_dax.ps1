# Compara as medidas DAX do modelo aberto no Power BI Desktop com o mesmo cálculo em SQL sobre os .parquet.
# Uso, com powerbi\Internacoes-RJ.pbip aberto e atualizado:  powershell -File testes\conferir_dax.ps1
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
[void][Reflection.Assembly]::LoadFrom('C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.AdomdClient.dll')
$medidas = 'Internações', 'Saídas hospitalares', 'Dias de internação', 'Dias esperados', 'Saídas com UTI', 'Óbitos',
    'Valor cobrado', 'Valor pago', 'Valor glosado', 'Taxa de glosa', 'Permanência média', 'Índice de permanência',
    'Taxa de glosa sem corte', 'Contas excluídas', 'Sem diagnóstico', 'Focos', 'Dias a mais', '% nos 10 maiores focos'
$colunas = ($medidas | ForEach-Object { "`"$_`", [$_]" }) -join ', '
$dax = "EVALUATE SUMMARIZECOLUMNS(dCalendario[Ano], dOperadora[Modalidade], $colunas)"
$aberto = $null
foreach ($motor in Get-Process msmdsrv -ErrorAction SilentlyContinue) {
    $porta = (Get-NetTCPConnection -OwningProcess $motor.Id -State Listen | Select-Object -First 1).LocalPort
    $conexao = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection "Data Source=localhost:$porta"
    $conexao.Open()
    $comando = $conexao.CreateCommand(); $comando.CommandText = $dax
    try { $leitor = $comando.ExecuteReader(); $aberto = $conexao; break } catch { $falha = $_.Exception.Message; $conexao.Close() }
}
if (-not $aberto) { Write-Error "Nenhum Power BI Desktop com o modelo carregado. $falha" }
$linhas = while ($leitor.Read()) {
    $linha = [ordered]@{ ano = $leitor.GetValue(0); modalidade = $leitor.GetValue(1) }
    for ($i = 0; $i -lt $medidas.Count; $i++) { $v = $leitor.GetValue($i + 2); $linha[$medidas[$i]] = if ($null -eq $v -or $v -is [DBNull]) { $null } else { [double]$v } }
    [pscustomobject]$linha
}
$leitor.Close(); $aberto.Close()
$arquivo = Join-Path $env:TEMP 'internacoes_dax.json'
[IO.File]::WriteAllText($arquivo, (ConvertTo-Json @($linhas) -Depth 3), (New-Object Text.UTF8Encoding $false))
python -X utf8 (Join-Path $raiz 'testes\comparar_dax.py') $arquivo
exit $LASTEXITCODE
