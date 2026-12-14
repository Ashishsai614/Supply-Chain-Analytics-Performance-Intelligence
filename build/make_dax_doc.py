"""Generate docs/DAX_MEASURES.md from a JSON dump of the semantic model (measures, calculated columns, Power Query)."""
import json, sys

dump, out = sys.argv[1], sys.argv[2]
m = json.load(open(dump, encoding="utf-8-sig"))
order = ["1. Volume", "2. Delivery", "3. Sales & Profit", "4. Customers"]
added = {"Repeat Customer %", "Late Risk Records", "Average Sales per Record"}

lines = ["# DAX Measures & Model Reference", "",
         "Generated from the saved `Supply_Chain_Analytics_Performance_Intelligence_Final.pbix` semantic model "
         "(table `DataCoSupplyChainDataset_cleaned`). Measures marked **(added)** were created during completion; "
         "all others existed in the original report and were kept unchanged apart from format strings, descriptions and display folders.", ""]
for folder in order:
    lines += [f"## {folder}", ""]
    for r in sorted((x for x in m["measures"] if x["DisplayFolder"] == folder), key=lambda x: x["Name"]):
        tag = " **(added)**" if r["Name"] in added else ""
        fmt = f"`{r['FormatString']}`" if r["FormatString"] else "dynamic (see below)"
        lines += [f"### {r['Name']}{tag}", "", r["Description"], "", f"- Format: {fmt}", "", "```dax",
                  f"{r['Name']} =", r["Expression"], "```", ""]
        if r["DynamicFormat"]:
            lines += ["Dynamic format string (locale-independent thousands separators, so 180,519 never renders as 1,80,519):",
                      "", "```dax", r["DynamicFormat"], "```", ""]
lines += ["## Calculated column", ""]
calc = m["calculatedColumns"]
for c in (calc if isinstance(calc, list) else [calc]):  # PowerShell's ConvertTo-Json unwraps 1-item arrays
    lines += [f"### {c['Name']}", "", "```dax", f"{c['Name']} =", c["Expression"], "```", "",
              "Evaluated in row context, so `[Orders per Customer]` performs a context transition and returns the "
              "customer's distinct order count across the full dataset. Customer Type is therefore fixed per customer.", ""]
lines += ["## Power Query (M)", "",
          "Source CSV path is held in the `DataFilePath` step; update it to your local copy before refreshing. "
          "The final step only changes how Shipping Mode is displayed (the cleaned CSV stores it in lowercase).", "",
          "```powerquery", m["powerQuery"].strip(), "```", ""]
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("wrote", out, len(m["measures"]), "measures")
