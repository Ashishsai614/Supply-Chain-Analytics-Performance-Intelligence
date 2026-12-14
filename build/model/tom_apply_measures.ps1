param([int]$Port, [string]$SpecFile, [string]$RemovePrefix = "")
# Creates or replaces measures from a JSON spec (name, expression, folder, hidden, dataCategory, description) via TOM,
# then reports each measure's state so DAX errors are caught before the report uses them.
$bin = Split-Path (Get-Process PBIDesktop | Select-Object -First 1).Path  # Power BI Desktop's own bin folder (TOM DLLs ship with it)
foreach ($dll in "Microsoft.PowerBI.Tabular.Json.dll", "Microsoft.PowerBI.Tabular.dll") { [Reflection.Assembly]::LoadFrom((Join-Path $bin $dll)) | Out-Null }
$server = New-Object Microsoft.AnalysisServices.Tabular.Server
$server.Connect("localhost:$Port")
$t = $server.Databases[0].Model.Tables["DataCoSupplyChainDataset_cleaned"]
if ($RemovePrefix) {
  @($t.Measures | Where-Object { $_.Name.StartsWith($RemovePrefix) }) | ForEach-Object { "removed: " + $_.Name; $t.Measures.Remove($_) | Out-Null }
}
$spec = Get-Content -Raw $SpecFile | ConvertFrom-Json
foreach ($m in $spec) {
  if ($t.Measures.Contains($m.name)) { $mm = $t.Measures[$m.name] } else { $mm = New-Object Microsoft.AnalysisServices.Tabular.Measure; $mm.Name = $m.name; $t.Measures.Add($mm) }
  $mm.Expression = $m.expression
  $mm.DisplayFolder = $m.folder
  $mm.IsHidden = [bool]$m.hidden
  $mm.Description = $m.description
  if ($m.dataCategory) { $mm.DataCategory = $m.dataCategory }
}
$t.Model.SaveChanges() | Out-Null
$t.Model.Sync()
$bad = 0
foreach ($m in $spec) {
  $mm = $t.Measures[$m.name]
  if ($mm.State -ne "Ready") { $bad++; "ERROR  {0}: {1}" -f $mm.Name, $mm.ErrorMessage }
}
"applied {0} measures, {1} with errors; table now has {2} measures" -f @($spec).Count, $bad, $t.Measures.Count
$server.Disconnect()
