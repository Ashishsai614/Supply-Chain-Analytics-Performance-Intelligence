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
