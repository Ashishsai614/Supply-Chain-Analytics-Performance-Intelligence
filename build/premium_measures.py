"""
Generates the helper measures used by the premium redesign (JSON spec consumed by model/tom_apply_measures.ps1).

Every SVG is a data-URI image (DataCategory = ImageUrl). Animations use SMIL with begin='0.01s', so the un-animated
frame (static renderers, exports) is always the complete, correct graphic; data values are never animated into view
from a wrong number. All DAX is ASCII; special characters come from UNICHAR().
Usage: python -I premium_measures.py <out.json>
"""
import json, sys

T = "'DataCoSupplyChainDataset_cleaned'"
BLUE, RISK, ORANGE, NAVY = "2563B8", "C8553D", "D07A2C", "142D4E"
TINT = {RISK: "E5B3A6", BLUE: "A9C1E8"}
SEP = '"  " & UNICHAR ( 183 ) & "  "'
FOLDER = "9. Design helpers"
measures = []


def add(name, expr, desc, category=None):
    measures.append({"name": name, "expression": expr.strip(), "folder": FOLDER, "hidden": True,
                     "dataCategory": category, "description": desc})


def spark(name, base, color):
    add(f"SVG Spark {name}", f"""
VAR pts =
    ADDCOLUMNS (
        SUMMARIZE ( {T}, {T}[Order_Year], {T}[Order_Month] ),
        "@k", {T}[Order_Year] * 12 + {T}[Order_Month],
        "@v", {base}
    )
VAR n = COUNTROWS ( FILTER ( pts, NOT ISBLANK ( [@v] ) ) )
VAR kmin = MINX ( pts, [@k] )
VAR kmax = MAXX ( pts, [@k] )
VAR vmin = MINX ( pts, [@v] )
VAR vmax = MAXX ( pts, [@v] )
VAR W = 240
VAR H = 72
VAR P = 7
VAR xy =
    ADDCOLUMNS (
        pts,
        "@x", P + DIVIDE ( [@k] - kmin, kmax - kmin ) * ( W - 2 * P ),
        "@y", H - P - DIVIDE ( [@v] - vmin, vmax - vmin, 0.5 ) * ( H - 2 * P )
    )
VAR pline = CONCATENATEX ( xy, FORMAT ( [@x], "0.0" ) & "," & FORMAT ( [@y], "0.0" ), " L", [@k], ASC )
VAR lastY = FORMAT ( MAXX ( FILTER ( xy, [@k] = kmax ), [@y] ), "0.0" )
VAR x0 = FORMAT ( P, "0.0" )
VAR x1 = FORMAT ( W - P, "0.0" )
VAR col = "%23{color}"
RETURN
    IF (
        n >= 2,
        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 " & W & " " & H & "' width='" & W & "' height='" & H & "'>"
            & "<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='" & col & "' stop-opacity='0.24'/><stop offset='1' stop-color='" & col & "' stop-opacity='0'/></linearGradient></defs>"
            // area and line are static: any captured frame (PDF/PowerPoint export, screenshot) shows the whole trend
            & "<path d='M" & x0 & "," & H & " L" & pline & " L" & x1 & "," & H & " Z' fill='url(%23g)'/>"
            & "<path d='M" & pline & "' fill='none' stroke='" & col & "' stroke-width='2.4' stroke-linejoin='round' stroke-linecap='round'/>"
            // one-off scan: a soft glow segment travels along the finished line; it is off the path before and after
            & "<path d='M" & pline & "' fill='none' stroke='" & col & "' stroke-opacity='0.30' stroke-width='8' stroke-linejoin='round' stroke-linecap='round' pathLength='1' stroke-dasharray='0.14 1.2' stroke-dashoffset='0.2'>"
            & "<animate attributeName='stroke-dashoffset' from='0.2' to='-1.06' begin='0.35s' dur='1.4s' fill='freeze' calcMode='spline' keyTimes='0;1' keySplines='0.4 0 0.2 1'/></path>"
            & "<circle cx='" & x1 & "' cy='" & lastY & "' r='4' fill='" & col & "' stroke='white' stroke-width='2'/>"
            & "<circle cx='" & x1 & "' cy='" & lastY & "' r='4' fill='none' stroke='" & col & "' stroke-width='2' opacity='0'>"
            & "<animate attributeName='r' values='4;13' begin='1.75s' dur='1.5s' repeatCount='2'/>"
            & "<animate attributeName='opacity' values='0.6;0' begin='1.75s' dur='1.5s' repeatCount='2'/></circle></svg>"
    )""", f"Animated monthly sparkline of [{base[1:-1]}] for KPI cards (respects all filters).", "ImageUrl")


def ring(name, base, color):
    add(f"SVG Ring {name}", f"""
VAR v = {base}
VAR pct = MAX ( 0, MIN ( 1, v ) )
VAR circ = 2 * PI () * 27
VAR dash = FORMAT ( circ * pct, "0.00" )
VAR cs = FORMAT ( circ, "0.00" )
VAR sheenEnd = FORMAT ( 5 - circ * pct, "0.00" )
VAR col = "%23{color}"
RETURN
    IF (
        NOT ISBLANK ( v ),
        "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 76 76' width='76' height='76'>"
            & "<circle cx='38' cy='38' r='27' fill='none' stroke='%23E8EDF4' stroke-width='10'/>"
            // the value arc is static, so any captured frame shows the true value
            & "<circle cx='38' cy='38' r='27' fill='none' stroke='" & col & "' stroke-width='10' stroke-linecap='round' transform='rotate(-90 38 38)' stroke-dasharray='" & dash & " " & cs & "'/>"
            // one-off sheen runs along the arc from start to value; invisible before and after
            & "<circle cx='38' cy='38' r='27' fill='none' stroke='%23FFFFFF' stroke-width='10' stroke-linecap='round' transform='rotate(-90 38 38)' stroke-dasharray='5 " & cs & "' stroke-dashoffset='0' opacity='0'>"
            & "<animate attributeName='stroke-dashoffset' from='0' to='" & sheenEnd & "' begin='0.35s' dur='1.2s' fill='freeze' calcMode='spline' keyTimes='0;1' keySplines='0.4 0 0.2 1'/>"
            & "<animate attributeName='opacity' values='0;0.55;0.55;0' keyTimes='0;0.2;0.8;1' begin='0.35s' dur='1.2s' fill='freeze'/></circle></svg>"
    )""", f"Animated progress ring of [{base[1:-1]}] for KPI cards.", "ImageUrl")


# ---- KPI micro-visuals
spark("Total Records", "[Total Records]", BLUE)
spark("Unique Orders", "[Unique Orders]", BLUE)
spark("Unique Customers", "[Unique Customers]", BLUE)
spark("Total Sales", "[Total Sales]", BLUE)
spark("Delivery Risk", "[Delivery Risk %]", RISK)
spark("Average Shipping Delay", "[Average Shipping Delay]", RISK)
spark("Average Profit", "[Average Profit per Record]", BLUE)
spark("Average Discount", "[Average Discount Rate]", BLUE)
spark("Repeat Customers", "[Repeat Customers]", BLUE)
spark("One-Time Customers", "[One-Time Customers]", ORANGE)
ring("Delivery Risk", "[Delivery Risk %]", RISK)
ring("Repeat Customer", "[Repeat Customer %]", BLUE)

# ---- leader highlight colours (conditional formatting: top bar keeps the series colour, others are tinted)
for nm, base, col, color in [("Risk Mode", "[Delivery Risk %]", "Shipping Mode", RISK),
                             ("Risk Region", "[Delivery Risk %]", "Order Region", RISK),
                             ("Sales Mode", "[Total Sales]", "Shipping Mode", BLUE),
                             ("Sales Segment", "[Total Sales]", "Customer Segment", BLUE),
                             ("Sales Market", "[Total Sales]", "Market", BLUE)]:
    add(f"CF {nm}", f"""
VAR cur = {base}
VAR topv = MAXX ( ALLSELECTED ( {T}[{col}] ), {base} )
RETURN IF ( NOT ISBLANK ( cur ) && cur = topv, "#{color}", "#{TINT[color]}" )""",
        f"Bar colour: the highest {col} keeps the series colour, the rest are tinted (dynamic with filters).")

# ---- insight subtitles (dynamic, filter-aware)
def leader_sub(name, col, base, fmt, prefix, fallback):
    add(f"ST {name}", f"""
VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( {T}[{col}] ), "@v", {base} ), NOT ISBLANK ( [@v] ) )
VAR hi = TOPN ( 1, t, [@v], DESC )
VAR lo = TOPN ( 1, t, [@v], ASC )
RETURN
    IF (
        COUNTROWS ( t ) > 1,
        "{prefix}Highest " & MAXX ( hi, {T}[{col}] ) & " " & FORMAT ( MAXX ( hi, [@v] ), "{fmt}" ) & {SEP}
            & "Lowest " & MAXX ( lo, {T}[{col}] ) & " " & FORMAT ( MAXX ( lo, [@v] ), "{fmt}" ),
        "{fallback}"
    )""", f"Dynamic subtitle naming the highest and lowest {col}.")


def share_sub(name, col, fallback):
    add(f"ST {name}", f"""
VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( {T}[{col}] ), "@v", [Total Sales] ), NOT ISBLANK ( [@v] ) )
VAR hi = TOPN ( 1, t, [@v], DESC )
VAR topv = MAXX ( hi, [@v] )
RETURN
    IF (
        COUNTROWS ( t ) > 1,
        MAXX ( hi, {T}[{col}] ) & " leads with " & FORMAT ( topv / 1000000, "$0.00" ) & "M (" & FORMAT ( DIVIDE ( topv, SUMX ( t, [@v] ) ), "0%" ) & " of sales)" & {SEP} & "hover for sales per record",
        "{fallback}"
    )""", f"Dynamic subtitle naming the {col} with the highest sales and its share.")


leader_sub("Risk Mode", "Shipping Mode", "[Delivery Risk %]", "0.0%", "", "Share of order-item records flagged late-delivery risk")
share_sub("Sales Mode", "Shipping Mode", "Total sales (USD) by shipping mode")
share_sub("Sales Segment", "Customer Segment", "Total sales (USD) by customer segment")
share_sub("Sales Market", "Market", "Total sales (USD) by market")
add("ST Risk Region", f"""
VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( {T}[Order Region] ), "@r", [Delivery Risk %], "@n", [Late Risk Records] ), NOT ISBLANK ( [@r] ) )
VAR hr = TOPN ( 1, t, [@r], DESC )
VAR hn = TOPN ( 1, t, [@n], DESC )
RETURN
    IF (
        COUNTROWS ( t ) > 1,
        "Highest rate " & MAXX ( hr, {T}[Order Region] ) & " " & FORMAT ( MAXX ( hr, [@r] ), "0.0%" ) & {SEP}
            & "Most at-risk records " & MAXX ( hn, {T}[Order Region] ) & " " & FORMAT ( MAXX ( hn, [@n] ), "#,0" ),
        "Delivery Risk % by order region"
    )""", "Dynamic subtitle: highest-rate region and the region with most at-risk records.")
add("ST Risk Trend", f"""
VAR m = FILTER ( ADDCOLUMNS ( SUMMARIZE ( {T}, {T}[Order_Year], {T}[Order_Month] ), "@r", [Delivery Risk %] ), NOT ISBLANK ( [@r] ) )
RETURN
    IF (
        COUNTROWS ( m ) > 1,
        "Monthly range " & FORMAT ( MINX ( m, [@r] ), "0.0%" ) & " to " & FORMAT ( MAXX ( m, [@r] ), "0.0%" ) & {SEP} & "fewer records per month from Oct 2017",
        "Delivery Risk % by order month"
    )""", "Dynamic subtitle with the monthly range of Delivery Risk %.")
add("ST Discount", f"""
VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( {T}[Order Item Discount Rate] ), "@p", [Average Profit per Record] ), NOT ISBLANK ( [@p] ) )
VAR lo = TOPN ( 1, t, {T}[Order Item Discount Rate], ASC )
VAR hi = TOPN ( 1, t, {T}[Order Item Discount Rate], DESC )
RETURN
    IF (
        COUNTROWS ( t ) > 1,
        FORMAT ( MAXX ( lo, [@p] ), "$0.00" ) & " per record at " & FORMAT ( MAXX ( lo, {T}[Order Item Discount Rate] ), "0%" ) & " discount vs "
            & FORMAT ( MAXX ( hi, [@p] ), "$0.00" ) & " at " & FORMAT ( MAXX ( hi, {T}[Order Item Discount Rate] ), "0%" ) & {SEP} & "descriptive, not causal",
        "Average profit per record by item discount rate"
    )""", "Dynamic subtitle comparing profit per record at the lowest and highest discount rates.")
add("ST Customer Type", """
VAR rs = DIVIDE ( CALCULATE ( [Total Sales], 'DataCoSupplyChainDataset_cleaned'[Customer Type] = "Repeat Customer" ), [Total Sales] )
RETURN
    IF (
        NOT ISBLANK ( [Unique Customers] ),
        "Repeat customers are " & FORMAT ( [Repeat Customer %], "0.0%" ) & " of customers and " & FORMAT ( rs, "0.0%" ) & " of sales",
        "Total sales (USD) by customer type"
    )""", "Dynamic subtitle: repeat customers' share of customers and of sales.")
add("ST Customer Dist", f"""
VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( {T}[Customer Segment] ), "@p", [Repeat Customer %] ), NOT ISBLANK ( [@p] ) )
RETURN
    IF (
        COUNTROWS ( t ) > 0,
        "Repeat share " & CONCATENATEX ( t, {T}[Customer Segment] & " " & FORMAT ( [@p], "0.0%" ), {SEP}, {T}[Customer Segment], ASC ),
        "Unique customers by segment and type"
    )""", "Dynamic subtitle listing the repeat-customer share by segment.")
add("ST Delivery Status", f"""
VAR late = DIVIDE ( CALCULATE ( [Total Records], {T}[Delivery Status] = "Late delivery" ), [Total Records] )
RETURN
    IF (
        NOT ISBLANK ( [Total Records] ),
        "Late delivery " & FORMAT ( late, "0.0%" ) & " of records" & {SEP} & "canceled records carry a zero risk flag",
        "Share of item records by delivery status"
    )""", "Dynamic subtitle: share of records that are late deliveries.")

# ---- tooltip page helpers
add("TT Context", f"""
VAR d1 = MIN ( {T}[order date (DateOrders)] )
VAR d2 = MAX ( {T}[order date (DateOrders)] )
VAR monthLabel = IF ( NOT ISBLANK ( d1 ) && DATEDIFF ( d1, d2, DAY ) <= 31 && MONTH ( d1 ) = MONTH ( d2 ), FORMAT ( d1, "mmm yyyy" ) )
VAR parts =
    FILTER (
        {{
            ( 1, SELECTEDVALUE ( {T}[Shipping Mode] ) ),
            ( 2, SELECTEDVALUE ( {T}[Market] ) ),
            ( 3, SELECTEDVALUE ( {T}[Order Region] ) ),
            ( 4, SELECTEDVALUE ( {T}[Customer Segment] ) ),
            ( 5, SELECTEDVALUE ( {T}[Customer Type] ) ),
            ( 6, SELECTEDVALUE ( {T}[Delivery Status] ) ),
            ( 7, monthLabel )
        }},
        NOT ISBLANK ( [Value2] )
    )
RETURN COALESCE ( CONCATENATEX ( parts, [Value2], {SEP}, [Value1], ASC ), "All records" )""",
    "Tooltip heading: the filters behind the hovered data point.")
add("TT Risk vs All", """
VAR cur = [Delivery Risk %]
VAR allr = CALCULATE ( [Delivery Risk %], REMOVEFILTERS () )
RETURN
    IF (
        ISBLANK ( cur ),
        BLANK (),
        FORMAT ( ( cur - allr ) * 100, "+0.0;-0.0;0.0" ) & " pts vs all records (" & FORMAT ( allr, "0.0%" ) & ")"
    )""", "Tooltip: Delivery Risk % difference versus the full dataset, in percentage points.")
add("TT Sales Share", """
VAR s = DIVIDE ( [Total Sales], CALCULATE ( [Total Sales], REMOVEFILTERS () ) )
RETURN IF ( ISBLANK ( s ), BLANK (), FORMAT ( s, "0.0%" ) & " of all sales" )""",
    "Tooltip: share of total sales represented by the hovered data point.")

json.dump(measures, open(sys.argv[1], "w", encoding="ascii"), indent=1)
print(len(measures), "measures written")
