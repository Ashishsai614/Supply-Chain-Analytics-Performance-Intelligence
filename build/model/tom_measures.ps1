param([int]$Port, [switch]$Apply)
# Adds missing measures, sets format strings, descriptions and display folders via TOM (supported external-tool write ops).
$bin = "C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop_2.160.1233.0_x64__8wekyb3d8bbwe\bin"
foreach ($dll in "Microsoft.PowerBI.Tabular.Json.dll", "Microsoft.PowerBI.Tabular.dll") {
  try { [Reflection.Assembly]::LoadFrom((Join-Path $bin $dll)) | Out-Null } catch { "load warn $dll : $($_.Exception.Message)" }
}
$asm = [AppDomain]::CurrentDomain.GetAssemblies() | Where-Object { $_.GetName().Name -eq "Microsoft.PowerBI.Tabular" }
$serverType = $asm.GetTypes() | Where-Object { $_.Name -eq "Server" -and $_.Namespace -like "*Tabular" } | Select-Object -First 1
"Server type: $($serverType.FullName)"
$ns = $serverType.Namespace
$server = New-Object $serverType.FullName
$server.Connect("localhost:$Port")
$db = $server.Databases[0]
$model = $db.Model
$t = $model.Tables["DataCoSupplyChainDataset_cleaned"]
"Database: $($db.Name)  measures before: $($t.Measures.Count)"

$tbl = "'DataCoSupplyChainDataset_cleaned'"
$new = @(
  @{ Name = "Repeat Customer %";        Expr = "DIVIDE ( [Repeat Customers], [Unique Customers] )" },
  @{ Name = "Late Risk Records";        Expr = "SUM ( $tbl[Late_delivery_risk] )" },
  @{ Name = "Average Sales per Record"; Expr = "DIVIDE ( [Total Sales], [Total Records] )" }
)
foreach ($m in $new) {
  if (-not $t.Measures.Contains($m.Name)) {
    $mm = New-Object "$ns.Measure"
    $mm.Name = $m.Name; $mm.Expression = $m.Expr
    $t.Measures.Add($mm); "added: $($m.Name)"
  } else { "exists: $($m.Name)" }
}

$spec = [ordered]@{
  "Total Records"               = @("#,0", "1. Volume", "Number of order-item records (dataset grain = one row per order item).")
  "Unique Orders"               = @("#,0", "1. Volume", "Distinct Order Id count.")
  "Unique Customers"            = @("#,0", "1. Volume", "Distinct Customer Id count.")
  "Total Sales"                 = @("\$#,0", "3. Sales & Profit", "Sum of Sales across order-item records.")
  "Average Sales per Record"    = @("\$#,0.00", "3. Sales & Profit", "Total Sales / Total Records. Item-level average - not Average Order Value.")
  "Average Profit per Record"   = @("\$#,0.00", "3. Sales & Profit", "Average of Order Profit Per Order across item records. Not a profit margin.")
  "Average Discount Rate"       = @("0.00%", "3. Sales & Profit", "Average Order Item Discount Rate across item records.")
  "Delivery Risk %"             = @("0.00%", "2. Delivery", "Share of item records flagged Late_delivery_risk = 1. Canceled / suspected-fraud records carry 0, which does not mean successful delivery.")
  "Order-level Delivery Risk %" = @("0.00%", "2. Delivery", "Share of distinct orders with at least one late-risk item (order-level cross-check of Delivery Risk %).")
  "Late Risk Records"           = @("#,0", "2. Delivery", "Count of item records flagged Late_delivery_risk = 1.")
  "Average Shipping Delay"      = @('0.00" days";-0.00" days";0.00" days"', "2. Delivery", "Average real shipping days minus average scheduled shipping days.")
  "Repeat Customers"            = @("#,0", "4. Customers", "Customers with more than one distinct order.")
  "One-Time Customers"          = @("#,0", "4. Customers", "Customers with exactly one distinct order.")
  "Repeat Customer %"           = @("0.00%", "4. Customers", "Repeat Customers / Unique Customers.")
  "Orders per Customer"         = @("#,0", "4. Customers", "Distinct orders for the customer in context (used by the Customer Type calculated column).")
}
foreach ($k in $spec.Keys) {
  $mm = $t.Measures[$k]
  $mm.FormatString = $spec[$k][0]; $mm.DisplayFolder = $spec[$k][1]; $mm.Description = $spec[$k][2]
}
if ($Apply) { $r = $model.SaveChanges(); "SaveChanges done" } else { "dry run (no -Apply)"; $model.UndoLocalChanges() }
$model.Sync()
$t.Measures | Sort-Object DisplayFolder, Name | ForEach-Object { "{0,-28} | {1,-38} | {2,-18} | {3}" -f $_.Name, $_.FormatString, $_.DisplayFolder, ($_.Expression -replace "\s+", " ") }
$server.Disconnect()
