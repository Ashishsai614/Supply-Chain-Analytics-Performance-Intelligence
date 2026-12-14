param(
  [Parameter(Mandatory=$true)][int]$Port,
  [Parameter(Mandatory=$true)][string]$QueryFile,
  [string]$Database = ""
)
# Runs DAX / DMV queries (separated by lines containing only ---) against the local Power BI Desktop engine.
$bin = "C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop_2.160.1233.0_x64__8wekyb3d8bbwe\bin"
Add-Type -Path (Join-Path $bin "Microsoft.PowerBI.AdomdClient.dll")
$cs = "Data Source=localhost:$Port"
if ($Database) { $cs += ";Initial Catalog=$Database" }
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection($cs)
$conn.Open()
$queries = (Get-Content -Raw $QueryFile) -split "(?m)^---\s*$"
foreach ($q in $queries) {
  $q = $q.Trim()
  if (-not $q) { continue }
  "### " + ($q -split "`n")[0]
  $cmd = $conn.CreateCommand()
  $cmd.CommandText = $q
  try {
    $r = $cmd.ExecuteReader()
    $cols = 0..($r.FieldCount-1) | ForEach-Object { $r.GetName($_) }
    $rows = @()
    while ($r.Read()) {
      $o = [ordered]@{}
      foreach ($i in 0..($r.FieldCount-1)) { $v = $r.GetValue($i); $o[$cols[$i]] = if ($v -is [string]) { $v -replace "`r?`n", " \n " } else { $v } }
      $rows += [pscustomobject]$o
    }
    $r.Close()
    $rows | Format-Table -AutoSize -Wrap | Out-String -Width 400
  } catch { "ERROR: " + $_.Exception.Message }
}
$conn.Close()
