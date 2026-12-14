# DAX Measures & Model Reference

Generated from the saved `Supply_Chain_Analytics_Performance_Intelligence_Final.pbix` semantic model (table `DataCoSupplyChainDataset_cleaned`). Measures marked **(added)** were created during completion; all others existed in the original report and were kept unchanged apart from format strings, descriptions and display folders.

## 1. Volume

### Total Records

Number of order-item records (dataset grain = one row per order item).

- Format: dynamic (see below)

```dax
Total Records =
COUNTROWS(
    'DataCoSupplyChainDataset_cleaned'
)
```

Dynamic format string (locale-independent thousands separators, so 180,519 never renders as 1,80,519):

```dax
VAR v = ABS ( SELECTEDMEASURE () )
RETURN
    IF ( v >= 1000000, "#\,###\,##0", IF ( v >= 1000, "#\,##0", "0" ) )
```

### Unique Customers

Distinct Customer Id count.

- Format: `#,0`

```dax
Unique Customers =
DISTINCTCOUNT(
    'DataCoSupplyChainDataset_cleaned'[Customer Id]
)
```

### Unique Orders

Distinct Order Id count.

- Format: `#,0`

```dax
Unique Orders =
DISTINCTCOUNT(
    'DataCoSupplyChainDataset_cleaned'[Order Id]
)
```

## 2. Delivery

### Average Shipping Delay

Average real shipping days minus average scheduled shipping days.

- Format: `0.00" days";-0.00" days";0.00" days"`

```dax
Average Shipping Delay =
AVERAGE(
    'DataCoSupplyChainDataset_cleaned'[Days for shipping (real)]
)
-
AVERAGE(
    'DataCoSupplyChainDataset_cleaned'[Days for shipment (scheduled)]
)
```

### Delivery Risk %

Share of item records flagged Late_delivery_risk = 1. Canceled / suspected-fraud records carry 0, which does not mean successful delivery.

- Format: `0.00%`

```dax
Delivery Risk % =
AVERAGE(
    'DataCoSupplyChainDataset_cleaned'[Late_delivery_risk]
)
```

### Late Risk Records **(added)**

Count of item records flagged Late_delivery_risk = 1.

- Format: `#,0`

```dax
Late Risk Records =
SUM ( 'DataCoSupplyChainDataset_cleaned'[Late_delivery_risk] )
```

### Order-level Delivery Risk %

Share of distinct orders with at least one late-risk item (order-level cross-check of Delivery Risk %).

- Format: `0.00%`

```dax
Order-level Delivery Risk % =
DIVIDE(
    SUMX(
        VALUES('DataCoSupplyChainDataset_cleaned'[Order Id]),
        CALCULATE(
            MAX('DataCoSupplyChainDataset_cleaned'[Late_delivery_risk])
        )
    ),
    DISTINCTCOUNT('DataCoSupplyChainDataset_cleaned'[Order Id])
)
```

## 3. Sales & Profit

### Average Discount Rate

Average Order Item Discount Rate across item records.

- Format: `0.00%`

```dax
Average Discount Rate =
AVERAGE('DataCoSupplyChainDataset_cleaned'[Order Item Discount Rate])
```

### Average Profit per Record

Average of Order Profit Per Order across item records. Not a profit margin.

- Format: `\$#,0.00`

```dax
Average Profit per Record =
AVERAGE('DataCoSupplyChainDataset_cleaned'[Order Profit Per Order])
```

### Average Sales per Record **(added)**

Total Sales / Total Records. Item-level average - not Average Order Value.

- Format: `\$#,0.00`

```dax
Average Sales per Record =
DIVIDE ( [Total Sales], [Total Records] )
```

### Total Sales

Sum of Sales across order-item records.

- Format: `\$#,0`

```dax
Total Sales =
SUM(
    'DataCoSupplyChainDataset_cleaned'[Sales]
)
```

## 4. Customers

### One-Time Customers

Customers with exactly one distinct order.

- Format: `#,0`

```dax
One-Time Customers =
CALCULATE(
    DISTINCTCOUNT('DataCoSupplyChainDataset_cleaned'[Customer Id]),
    'DataCoSupplyChainDataset_cleaned'[Customer Type] = "One-Time Customer"
)
```

### Orders per Customer

Distinct orders for the customer in context (used by the Customer Type calculated column).

- Format: `#,0`

```dax
Orders per Customer =
CALCULATE(
    DISTINCTCOUNT('DataCoSupplyChainDataset_cleaned'[Order Id]),
    ALLEXCEPT(
        'DataCoSupplyChainDataset_cleaned',
        'DataCoSupplyChainDataset_cleaned'[Customer Id]
    )
)
```

### Repeat Customer % **(added)**

Repeat Customers / Unique Customers.

- Format: `0.00%`

```dax
Repeat Customer % =
DIVIDE ( [Repeat Customers], [Unique Customers] )
```

### Repeat Customers

Customers with more than one distinct order.

- Format: `#,0`

```dax
Repeat Customers =
CALCULATE(
    DISTINCTCOUNT('DataCoSupplyChainDataset_cleaned'[Customer Id]),
    'DataCoSupplyChainDataset_cleaned'[Customer Type] = "Repeat Customer"
)
```

## Calculated column

### Customer Type

```dax
Customer Type =
IF(
    'DataCoSupplyChainDataset_cleaned'[Orders per Customer] > 1,
    "Repeat Customer",
    "One-Time Customer"
)
```

Evaluated in row context, so `[Orders per Customer]` performs a context transition and returns the customer's distinct order count across the full dataset. Customer Type is therefore fixed per customer.

## Power Query (M)

Source CSV path is held in the `DataFilePath` step; update it to your local copy before refreshing. The final step only changes how Shipping Mode is displayed (the cleaned CSV stores it in lowercase).

```powerquery
let
    DataFilePath = "C:\Users\rishi\Downloads\ashish\DataCoSupplyChainDataset_cleaned.csv",
    Source = Csv.Document(File.Contents(DataFilePath),[Delimiter=",", Columns=58, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"Type", type text}, {"Days for shipping (real)", Int64.Type}, {"Days for shipment (scheduled)", Int64.Type}, {"Benefit per order", type number}, {"Sales per customer", type number}, {"Delivery Status", type text}, {"Late_delivery_risk", Int64.Type}, {"Category Id", Int64.Type}, {"Category Name", type text}, {"Customer City", type text}, {"Customer Country", type text}, {"Customer Email", type text}, {"Customer Fname", type text}, {"Customer Id", Int64.Type}, {"Customer Lname", type text}, {"Customer Password", type text}, {"Customer Segment", type text}, {"Customer State", type text}, {"Customer Street", type text}, {"Customer Zipcode", Int64.Type}, {"Department Id", Int64.Type}, {"Department Name", type text}, {"Latitude", type number}, {"Longitude", type number}, {"Market", type text}, {"Order City", type text}, {"Order Country", type text}, {"Order Customer Id", Int64.Type}, {"order date (DateOrders)", type datetime}, {"Order Id", Int64.Type}, {"Order Item Cardprod Id", Int64.Type}, {"Order Item Discount", type number}, {"Order Item Discount Rate", type number}, {"Order Item Id", Int64.Type}, {"Order Item Product Price", type number}, {"Order Item Profit Ratio", type number}, {"Order Item Quantity", Int64.Type}, {"Sales", type number}, {"Order Item Total", type number}, {"Order Profit Per Order", type number}, {"Order Region", type text}, {"Order State", type text}, {"Order Status", type text}, {"Order Zipcode", Int64.Type}, {"Product Card Id", Int64.Type}, {"Product Category Id", Int64.Type}, {"Product Description", type text}, {"Product Image", type text}, {"Product Name", type text}, {"Product Price", type number}, {"Product Status", Int64.Type}, {"shipping date (DateOrders)", type datetime}, {"Shipping Mode", type text}, {"Order_Month", Int64.Type}, {"Order_Year", Int64.Type}, {"Order_Weekday", type text}, {"Order_Value_Category", type text}, {"Delivery_Risk_Category", type text}}),
    #"Proper-cased Shipping Mode" = Table.TransformColumns(#"Changed Type", {{"Shipping Mode", Text.Proper, type text}})
in
    #"Proper-cased Shipping Mode"
```

## 9. Design helpers (hidden, v2)

Added by the v2 redesign in display folder `9. Design helpers`. All 43 are hidden from report authors' field list and none of them changes a business number. They are generated by [`build/premium_measures.py`](../build/premium_measures.py) and [`build/premium_graphics.py`](../build/premium_graphics.py); the full DAX of each is in [`build/model/premium_measures.json`](../build/model/premium_measures.json) and [`build/model/premium_graphics.json`](../build/model/premium_graphics.json). SVG measures carry the `ImageUrl` data category and return `data:image/svg+xml` strings.

### Sparklines (ImageUrl)

| Measure | Purpose |
|---|---|
| SVG Spark Total Records | Animated monthly sparkline of [Total Records] for KPI cards (respects all filters). |
| SVG Spark Unique Orders | Animated monthly sparkline of [Unique Orders] for KPI cards (respects all filters). |
| SVG Spark Unique Customers | Animated monthly sparkline of [Unique Customers] for KPI cards (respects all filters). |
| SVG Spark Total Sales | Animated monthly sparkline of [Total Sales] for KPI cards (respects all filters). |
| SVG Spark Delivery Risk | Animated monthly sparkline of [Delivery Risk %] for KPI cards (respects all filters). |
| SVG Spark Average Shipping Delay | Animated monthly sparkline of [Average Shipping Delay] for KPI cards (respects all filters). |
| SVG Spark Average Profit | Animated monthly sparkline of [Average Profit per Record] for KPI cards (respects all filters). |
| SVG Spark Average Discount | Animated monthly sparkline of [Average Discount Rate] for KPI cards (respects all filters). |
| SVG Spark Repeat Customers | Animated monthly sparkline of [Repeat Customers] for KPI cards (respects all filters). |
| SVG Spark One-Time Customers | Animated monthly sparkline of [One-Time Customers] for KPI cards (respects all filters). |

### Progress rings (ImageUrl)

| Measure | Purpose |
|---|---|
| SVG Ring Delivery Risk | Animated progress ring of [Delivery Risk %] for KPI cards. |
| SVG Ring Repeat Customer | Animated progress ring of [Repeat Customer %] for KPI cards. |

### KPI icons (ImageUrl)

| Measure | Purpose |
|---|---|
| SVG Icon records | Line icon (records) for KPI cards. |
| SVG Icon orders | Line icon (orders) for KPI cards. |
| SVG Icon customers | Line icon (customers) for KPI cards. |
| SVG Icon sales | Line icon (sales) for KPI cards. |
| SVG Icon risk | Line icon (risk) for KPI cards. |
| SVG Icon delay | Line icon (delay) for KPI cards. |
| SVG Icon profit | Line icon (profit) for KPI cards. |
| SVG Icon discount | Line icon (discount) for KPI cards. |
| SVG Icon repeat | Line icon (repeat) for KPI cards. |
| SVG Icon onetime | Line icon (onetime) for KPI cards. |

### Header, hero and leader-line graphics (ImageUrl)

| Measure | Purpose |
|---|---|
| SVG Header BG | Navy header background with route lines that draw in on page load. |
| SVG Hero BG | Executive hero background: soft gradient, dot grid and control-tower rings. |
| SVG Hero Leaders | Leader lines joining the hero KPI callouts to the truck. |

### Conditional-format colours (leader emphasis)

| Measure | Purpose |
|---|---|
| CF Risk Mode | Bar colour: the highest Shipping Mode keeps the series colour, the rest are tinted (dynamic with filters). |
| CF Risk Region | Bar colour: the highest Order Region keeps the series colour, the rest are tinted (dynamic with filters). |
| CF Sales Mode | Bar colour: the highest Shipping Mode keeps the series colour, the rest are tinted (dynamic with filters). |
| CF Sales Segment | Bar colour: the highest Customer Segment keeps the series colour, the rest are tinted (dynamic with filters). |
| CF Sales Market | Bar colour: the highest Market keeps the series colour, the rest are tinted (dynamic with filters). |

### Insight subtitles

| Measure | Purpose |
|---|---|
| ST Risk Mode | Dynamic subtitle naming the highest and lowest Shipping Mode. |
| ST Sales Mode | Dynamic subtitle naming the Shipping Mode with the highest sales and its share. |
| ST Sales Segment | Dynamic subtitle naming the Customer Segment with the highest sales and its share. |
| ST Sales Market | Dynamic subtitle naming the Market with the highest sales and its share. |
| ST Risk Region | Dynamic subtitle: highest-rate region and the region with most at-risk records. |
| ST Risk Trend | Dynamic subtitle with the monthly range of Delivery Risk %. |
| ST Discount | Dynamic subtitle comparing profit per record at the lowest and highest discount rates. |
| ST Customer Type | Dynamic subtitle: repeat customers' share of customers and of sales. |
| ST Customer Dist | Dynamic subtitle listing the repeat-customer share by segment. |
| ST Delivery Status | Dynamic subtitle: share of records that are late deliveries. |

### Tooltip texts

| Measure | Purpose |
|---|---|
| TT Context | Tooltip heading: the filters behind the hovered data point. |
| TT Risk vs All | Tooltip: Delivery Risk % difference versus the full dataset, in percentage points. |
| TT Sales Share | Tooltip: share of total sales represented by the hovered data point. |

Example (insight subtitle used on the shipping-mode risk charts):

```dax
ST Risk Mode =VAR t = FILTER ( ADDCOLUMNS ( ALLSELECTED ( 'DataCoSupplyChainDataset_cleaned'[Shipping Mode] ), "@v", [Delivery Risk %] ), NOT ISBLANK ( [@v] ) )
VAR hi = TOPN ( 1, t, [@v], DESC )
VAR lo = TOPN ( 1, t, [@v], ASC )
RETURN
    IF (
        COUNTROWS ( t ) > 1,
        "Highest " & MAXX ( hi, 'DataCoSupplyChainDataset_cleaned'[Shipping Mode] ) & " " & FORMAT ( MAXX ( hi, [@v] ), "0.0%" ) & "  " & UNICHAR ( 183 ) & "  "
            & "Lowest " & MAXX ( lo, 'DataCoSupplyChainDataset_cleaned'[Shipping Mode] ) & " " & FORMAT ( MAXX ( lo, [@v] ), "0.0%" ),
        "Share of order-item records flagged late-delivery risk"
    )
```
