# Supply Chain Analytics & Performance Intelligence

A four-page Power BI report that explains delivery performance, shipping-mode performance, sales, regional performance, customer behaviour, and discount–profit patterns for the DataCo Smart Supply Chain dataset. The project is descriptive and diagnostic: it reports what happened and where, and it labels every pattern that is an association rather than a cause.

**Stack:** Power BI Desktop (PBIR report format), DAX, Power Query (M), Python/pandas for independent validation.

![Executive Overview](screenshots/01_Executive_Overview.png)

| Delivery Performance | Sales Performance | Customer Insights |
|---|---|---|
| ![Delivery Performance](screenshots/02_Delivery_Performance.png) | ![Sales Performance](screenshots/03_Sales_Performance.png) | ![Customer Insights](screenshots/04_Customer_Insights.png) |

A PDF of all four pages is in [`docs/Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf`](docs/Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf).

---

## Business questions

1. Which shipping modes carry the highest late-delivery risk, and where is the largest volume of at-risk records?
2. How are sales distributed across shipping modes, customer segments and markets?
3. Does delivery risk show a sustained trend over time?
4. Which order regions have the highest risk rate, and which have the largest number of at-risk records?
5. How many customers return, and how much of revenue do repeat customers account for?
6. How does average profit per record change across item discount rates?

## Dataset

| Property | Value |
|---|---|
| Source | *DataCo Smart Supply Chain for Big Data Analysis*, Constante, Silva & Pereira (2019), [Mendeley Data](https://data.mendeley.com/datasets/8gx2fvg2k6), CC BY 4.0; mirrored on [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) |
| File used | `DataCoSupplyChainDataset_cleaned.csv` (cleaned version of the DataCo file) |
| Grain | **One row per order item** (not per order) |
| Rows × columns | 180,519 × 58 |
| Unique orders | 65,752 |
| Unique customers | 20,652 |
| Order dates | 1 Jan 2015 – 31 Jan 2018 |
| Total sales | $36.78M |

The CSV (≈99 MB) is not committed to this repository. Download it and point the report at it (see [How to open and refresh](#how-to-open-and-refresh)).

## Data preparation

**Cleaned source file.** The cleaned CSV contains the original DataCo fields plus five engineered fields: `Order_Month`, `Order_Year`, `Order_Weekday`, `Order_Value_Category` and `Delivery_Risk_Category`. Customer email and password fields are masked in the source.

**Power Query.**
- A `DataFilePath` step holds the CSV location, so the source can be repointed in one place.
- All 58 columns are explicitly typed. Dates are ISO-formatted, so parsing does not depend on locale.
- Shipping Mode is proper-cased for display (`standard class` → `Standard Class`). The underlying values and every metric are unchanged, and this was re-validated after refresh.

**Semantic model.**
- A single fact table, `DataCoSupplyChainDataset_cleaned`, with Power BI's auto date/time hierarchy on `order date (DateOrders)` for the trend charts and date slicers.
- One calculated column, `Customer Type` (Repeat / One-Time), derived from the `Orders per Customer` measure through context transition.
- 15 measures organised in four display folders: 1. Volume, 2. Delivery, 3. Sales & Profit, 4. Customers. Each has a description and a format string.

The full DAX for every measure is in [`docs/DAX_MEASURES.md`](docs/DAX_MEASURES.md).

| Folder | Measures |
|---|---|
| 1. Volume | Total Records, Unique Orders, Unique Customers |
| 2. Delivery | Delivery Risk %, Order-level Delivery Risk %, Average Shipping Delay, Late Risk Records |
| 3. Sales & Profit | Total Sales, Average Sales per Record, Average Profit per Record, Average Discount Rate |
| 4. Customers | Repeat Customers, One-Time Customers, Repeat Customer %, Orders per Customer |

## Report pages

All pages share a 1920 × 1080 canvas with the same design system:

- A navy header with the title, subtitle and control-tower tagline.
- A page navigator and the logistics truck image in the header.
- White rounded cards on a light-grey page.
- A footnote on every page stating that page's caveats.

| Page | Slicers | KPI cards | Visuals |
|---|---|---|---|
| **Executive Overview** | none (full-dataset headline view) | Total Records, Unique Orders, Unique Customers, Total Sales, Delivery Risk %, Average Shipping Delay | Delivery Risk by Shipping Mode · Monthly Delivery Risk Trend · Sales by Customer Segment · Sales by Market |
| **Delivery Performance** | Shipping Mode, Market, Order Region, Order Date | Total Records, Unique Orders, Delivery Risk %, Average Shipping Delay | Delivery Risk by Shipping Mode · Delivery Risk Trend Over Time · Delivery Status Distribution · Total Sales by Shipping Mode · Delivery Risk by Region (all 23 regions) |
| **Sales Performance** | Market, Customer Segment, Shipping Mode, Order Date | Total Sales, Average Profit per Record, Average Discount Rate | Sales by Shipping Mode · Sales by Customer Segment · Sales by Market · Average Profit by Discount Rate |
| **Customer Insights** | Market, Customer Segment, Shipping Mode, Order Date | Unique Customers, Repeat Customers, One-Time Customers, Repeat Customer % | Customer Type Distribution (by segment) · Total Sales by Customer Type · Customer Summary by Segment (table) |

**Interactivity**
- **Synced slicers.** Market, Shipping Mode and Order Date are synced across the three detail pages, and Customer Segment across Sales and Customer pages. Order Region stays local to Delivery Performance. The Executive Overview has no slicers, so selections made on other pages never change its headline figures.
- **Cross-filtering.** Clicking a bar filters the other visuals instead of highlighting them, which keeps percentage and average measures readable.
- **Tooltips.** Tooltips carry the supporting context: late-risk record counts, record volume, and average sales per record.

## Six validated business findings

1. **Shipping mode drives delivery risk.**
   - First Class has the highest late-delivery risk at **95.32%**, followed by Second Class (76.63%), Same Day (45.74%) and Standard Class (38.07%).
   - Standard Class still has the **largest volume of at-risk records (41,023)**, because it carries about 60% of all records.
2. **Standard Class dominates sales volume, not sales per record.**
   - Standard Class generates about **$22.02M** of the $36.78M total.
   - Average sales per record is similar across modes ($199.50–$204.38).
3. **No sustained trend in monthly delivery risk.**
   - Monthly Delivery Risk % stays between roughly 52% and 57% (single-month low of 51.9% in July 2016).
   - The dataset composition changes around **October 2017**: monthly records fall from about 4,700–5,400 to about 2,100, and from November 2017 every order has exactly one item.
4. **Regional risk: rate and volume tell different stories.**
   - **Central Africa** has the highest risk rate (**57.96%**, 1,677 records).
   - **Central America** has the largest number of at-risk records (**15,518**), followed by **Western Europe (15,140)**.
5. **Consumer is the largest segment.**
   - Consumer generates about **$19.10M** (51.9% of sales).
   - Average sales per record is similar across segments ($202.34–$204.22).
6. **Higher discounts coincide with lower profit per record.**
   - Average profit per record falls from $26.67 at 0% discount to $17.68 at 20% (with $19.13 at 25%).
   - This is a descriptive association, not evidence that discounts cause lower profit.

**Customer behaviour:**
- 11,768 of 20,652 customers (**56.98%**) placed more than one order, and repeat customers account for $33.99M (92.4%) of sales.
- The repeat share is stable across segments (56.6%–57.2%).

## Validation

Every headline metric was checked three ways:
- the expected value from the project brief,
- a DAX query against the published model,
- an independent pandas calculation straight from the CSV ([`build/validate_csv.py`](build/validate_csv.py)).

All 11 checks pass. Details are in [`docs/VALIDATION.md`](docs/VALIDATION.md).

| Metric | Expected | Power BI (DAX) | Python (pandas) |
|---|---:|---:|---:|
| Total Records | 180,519 | 180,519 | 180,519 |
| Unique Orders | 65,752 | 65,752 | 65,752 |
| Unique Customers | 20,652 | 20,652 | 20,652 |
| Delivery Risk % | 54.83% | 54.83% | 54.83% |
| Order-level Delivery Risk % | 54.82% | 54.82% | 54.82% |
| Average Shipping Delay | 0.5658 days | 0.5658 | 0.5658 |
| Repeat Customers | 11,768 | 11,768 | 11,768 |
| One-Time Customers | 8,884 | 8,884 | 8,884 |
| Repeat Customer % | 56.98% | 56.98% | 56.98% |
| Standard Class Sales | ≈ $22.02M | $22.02M | $22.02M |
| Consumer Segment Sales | ≈ $19.10M | $19.10M | $19.10M |

## Technical limitations

- **Item-level grain.** Each row is an order item, so record counts are not order counts. Use Unique Orders for order volume.
- **Average sales per record is not Average Order Value**, and **average profit per record is not a profit margin.**
- **No shipping-cost field** is available, so logistics cost and cost-to-serve cannot be analysed.
- **Composition change.** The dataset's composition changes around October 2017, with fewer records per month and single-item orders from November 2017. Compare trends across that boundary with care.
- **Correlation, not causation.** Descriptive associations, including the discount–profit pattern, do not prove causation. No predictive modelling, forecasting or hypothesis testing is used.
- **A zero risk flag is not a successful delivery.**
   - `Late_delivery_risk` is 1 exactly for the 98,977 "Late delivery" records.
   - All 7,754 "Shipping canceled" records (every CANCELED and SUSPECTED_FRAUD order) carry 0, although 4,423 of them record more real than scheduled shipping days.
- **Customer Type is fixed per customer.** It is computed over the full history, so date filters change which customers are counted but never reclassify them.
- **Date table.** The model uses Power BI's auto date/time hierarchy. A dedicated date dimension would be the production choice if more fact tables were added.
- **Number formatting.** Values follow the viewer's locale. The one exception is Total Records, which uses a dynamic format string so it always reads 180,519.

## Tools & technologies

- **Power BI Desktop:** PBIR report format, card visuals, synced slicers, page navigator, custom report theme.
- **DAX:** measures, a context-transition calculated column, and a dynamic format string.
- **Power Query (M):** typed CSV ingestion and a parameterised file path.
- **Python 3 (pandas, PyMuPDF, Pillow):** independent metric validation and screenshot export.
- **Tabular Object Model (TOM):** scripted model metadata (measure descriptions, folders, formats). Report-layout automation lives in `build/`.

## Repository structure

```
Supply_Chain_Analytics_Performance_Intelligence/
├── report/
│   └── Supply_Chain_Analytics_Performance_Intelligence_Final.pbix   # final report
├── screenshots/                     # 2560x1440 page exports used in this README
├── docs/
│   ├── DAX_MEASURES.md              # every measure, calculated column and the Power Query script
│   ├── VALIDATION.md                # metric validation (DAX vs pandas vs expected)
│   ├── DESIGN_SYSTEM.md             # colours, typography, grid and chart rules
│   ├── CHANGELOG.md                 # what was found and changed while completing the report
│   └── Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf
├── theme/
│   └── SCAPI_Navy_Theme.json        # Power BI report theme (import via Design > Import theme)
├── build/                           # automation used to build and verify the report
│   ├── build_report.py              # regenerates the PBIR layout on the 1920x1080 grid
│   ├── export_screenshots.py        # PDF export -> cropped PNG screenshots
│   ├── validate_csv.py              # independent pandas validation
│   ├── make_dax_doc.py              # generates docs/DAX_MEASURES.md from the model
│   └── model/                       # TOM scripts, DAX validation queries, Power Query script
└── backup/                          # untouched copy of the original .pbix (not needed on GitHub)
```

## How to open and refresh

1. Install [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (the report was built with version 2.160 in the PBIR format).
2. Open `report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix`. The data is already imported, so no refresh is needed to explore it.
3. To refresh from your own copy of the CSV:
   1. Open **Transform data** and select the `DataFilePath` step.
   2. Replace the path with your local file location.
   3. Choose **Close & Apply**.

## Portfolio summary

> Built a four-page Power BI performance-intelligence report on 180,519 supply-chain order-item records. It shows that First Class shipping carries a 95.3% late-delivery risk while Standard Class holds the largest volume of at-risk records (41,023). Delivery risk stays flat at about 55% month to month, and repeat customers (57% of customers) generate 92% of sales. Every KPI was validated against an independent Python calculation. The design system covers a validated colour-blind-safe palette, a consistent 1920×1080 grid, synced slicers and page navigation.

Résumé bullets:
- Designed and delivered a 4-page Power BI dashboard (DAX, Power Query, PBIR) covering delivery risk, sales, regional and customer performance for 180K+ order-item records.
- Wrote 15 documented DAX measures, including order-level risk, context-transition customer classification and a locale-independent dynamic format string.
- Validated all 11 headline metrics three ways (brief, DAX, pandas) with zero discrepancies, and documented grain and causality limitations directly on the dashboard.
