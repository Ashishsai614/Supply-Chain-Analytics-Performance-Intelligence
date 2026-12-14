param([int]$Port, [switch]$Apply, [switch]$Revert)
# Locale-independent thousands grouping for Total Records via a dynamic format string (literal commas chosen by magnitude).
$bin = "C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop_2.160.1233.0_x64__8wekyb3d8bbwe\bin"
foreach ($dll in "Microsoft.PowerBI.Tabular.Json.dll", "Microsoft.PowerBI.Tabular.dll") { [Reflection.Assembly]::LoadFrom((Join-Path $bin $dll)) | Out-Null }
$server = New-Object Microsoft.AnalysisServices.Tabular.Server
$server.Connect("localhost:$Port")
$db = $server.Databases[0]
"CompatibilityLevel: $($db.CompatibilityLevel)"
$m = $db.Model.Tables["DataCoSupplyChainDataset_cleaned"].Measures["Total Records"]
"before: FormatString='$($m.FormatString)' Dynamic='$($m.FormatStringDefinition.Expression)'"
if ($Apply) {
  $fsd = New-Object Microsoft.AnalysisServices.Tabular.FormatStringDefinition
  $fsd.Expression = @'
VAR v = ABS ( SELECTEDMEASURE () )
RETURN
    IF ( v >= 1000000, "#\,###\,##0", IF ( v >= 1000, "#\,##0", "0" ) )
'@
  $m.FormatString = $null
  $m.FormatStringDefinition = $fsd
  $db.Model.SaveChanges() | Out-Null
}
if ($Revert) { $m.FormatStringDefinition = $null; $m.FormatString = "#,0"; $db.Model.SaveChanges() | Out-Null }
$db.Model.Sync()
"after: FormatString='$($m.FormatString)' Dynamic='$($m.FormatStringDefinition.Expression -replace "\s+", " ")'"
$server.Disconnect()

