<div align="center">

# Supply Chain Analytics & Performance Intelligence

**An executive four-page Power BI control tower analyzing delivery risk, shipping-mode economics, regional bottlenecks, customer retention, and discount–profit patterns across 180,519 DataCo supply chain order items.**

[![Power BI Desktop](https://img.shields.io/badge/Power%20BI-Desktop%20(PBIR)-F2C811?style=for-the-badge&logo=powerbi&logoColor=142D4E)](report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix)
[![DAX & SVG](https://img.shields.io/badge/DAX-15%20Measures%20%2B%2043%20SVG%20Helpers-142D4E?style=for-the-badge)](docs/DAX_MEASURES.md)
[![Python Validation](https://img.shields.io/badge/Python%20Validation-11%2F11%20Checks%20Passing-2A9D8F?style=for-the-badge&logo=python&logoColor=white)](docs/VALIDATION.md)
[![Dataset](https://img.shields.io/badge/DataCo%20Dataset-180%2C519%20Records-2563B8?style=for-the-badge)](#dataset)

[Executive Snapshot](#executive-snapshot) · [Dashboard Showcase](#dashboard-showcase) · [Key Findings](#six-validated-business-findings) · [Architecture](#architecture--data-model) · [Validation](#three-way-validation) · [Getting Started](#how-to-open-refresh--validate)

</div>

---

## Executive Snapshot

Supply chain leaders often assume expedited shipping modes reduce late deliveries. Across **180,519 order-item records** ($36.78M total sales, Jan 2015 – Jan 2018), the opposite is true: **First Class** carries a **95.32%** late-delivery risk rate, while **Standard Class** drives the largest absolute risk volume (**41,023** late-risk records) and **$22.02M** in sales.

This project is strictly **descriptive and diagnostic** — it quantifies what happened and where, separates rate from volume, and explicitly distinguishes descriptive associations from causation. Built entirely with **native Power BI features** (PBIR report definitions, DAX-generated SMIL SVG graphics, synced pill slicers, bookmarks, conditional formatting, and a report-page tooltip), every headline KPI is verified three ways against the raw CSV using Python (`pandas`) and DAX.

| Total Records | Unique Orders | Unique Customers | Total Sales | Delivery Risk % | Repeat Customer % |
|---:|---:|---:|---:|---:|---:|
| **180,519** | **65,752** | **20,652** | **$36.78M** | **54.83%** | **56.98%** *(92.4% of sales)* |

---

## Dashboard Showcase

### Executive Overview (v2 Control Tower)

![Executive Overview](screenshots/01_Executive_Overview.png)

### Analytical Pages

| Delivery Performance | Sales Performance | Customer Insights |
|:---:|:---:|:---:|
| ![Delivery Performance](screenshots/02_Delivery_Performance.png) | ![Sales Performance](screenshots/03_Sales_Performance.png) | ![Customer Insights](screenshots/04_Customer_Insights.png) |

### Interactive Capabilities (100% Native Power BI)

| Key Findings Sheet (Bookmarks) | Report-Page Tooltip (`Details`) | Synced Pill Slicer State |
|:---:|:---:|:---:|
| ![Key findings sheet](screenshots/interactions/01_key_findings_sheet.png) | ![Report-page tooltip](screenshots/interactions/02_report_page_tooltip.png) | ![Pill filter selected](screenshots/interactions/03_pill_filter_selected.png) |

> **Full PDF Export:** [`docs/Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf`](docs/Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf)  
> **Redesign Details & QA:** [`docs/PREMIUM_REDESIGN.md`](docs/PREMIUM_REDESIGN.md) · [`docs/DESIGN_SYSTEM.md`](docs/DESIGN_SYSTEM.md)

<details>
<summary><strong>View Before / After Redesign Comparisons (v1 → v2)</strong></summary>

| Page | Before / After Comparison |
|---|---|
| Reference Video vs. v2 Control Tower | ![Reference vs Redesign](screenshots/comparison/00_reference_vs_redesign.png) |
| Executive Overview | ![Executive Overview Comparison](screenshots/comparison/01_Executive_Overview_before_after.png) |
| Delivery Performance | ![Delivery Performance Comparison](screenshots/comparison/02_Delivery_Performance_before_after.png) |
| Sales Performance | ![Sales Performance Comparison](screenshots/comparison/03_Sales_Performance_before_after.png) |
| Customer Insights | ![Customer Insights Comparison](screenshots/comparison/04_Customer_Insights_before_after.png) |

All v1 baseline exports are archived in [`screenshots/before/`](screenshots/before/).

</details>

---

## Business Questions

1. **Shipping-mode risk vs. volume:** Which shipping modes carry the highest late-delivery risk, and where is the largest volume of at-risk records?
2. **Revenue distribution:** How are sales distributed across shipping modes, customer segments, and markets?
3. **Temporal trend:** Does delivery risk show a sustained trend over time?
4. **Regional hotspots:** Which order regions have the highest risk rate, and which have the largest number of at-risk records?
5. **Customer retention:** How many customers return, and how much revenue do repeat customers account for?
6. **Discount–profit relationship:** How does average profit per record change across item discount rates?

---

## Six Validated Business Findings

These findings are also embedded directly inside the report via the **View key findings** bookmark sheet on the Executive Overview:

1. **Shipping mode drives delivery risk — rate and volume diverge.**
   - **First Class** has the highest late-delivery risk at **95.32%** (26,513 late-risk records), followed by **Second Class** (**76.63%**), **Same Day** (**45.74%**), and **Standard Class** (**38.07%**).
   - **Standard Class** still carries the **largest volume of at-risk records (41,023)** because it accounts for ~60% of all order items.
2. **Standard Class dominates sales volume, not unit economics.**
   - Standard Class generates **$22.02M** of the **$36.78M** total revenue.
   - Average sales per record remains tight across all modes (**$199.50–$204.38**).
3. **Monthly delivery risk shows no sustained trend — watch the Oct/Nov 2017 shift.**
   - Monthly `Delivery Risk %` fluctuates within a narrow **51.9%–56.9%** band (single-month low of 51.93% in July 2016).
   - Dataset composition changes around **October 2017**: monthly records drop from ~4,729–5,398 to ~2,055–2,255, and from **November 2017** onward every order contains exactly one item.
4. **Regional risk: rate and volume tell different stories.**
   - **Central Africa** records the highest risk rate (**57.96%**, 972 of 1,677 records).
   - **Central America** holds the largest volume of at-risk records (**15,518**), followed closely by **Western Europe** (**15,140**).
5. **Consumer is the largest customer segment.**
   - Consumer generates **$19.10M** (**51.9%** of total sales), ahead of Corporate ($11.17M) and Home Office ($6.52M).
   - Average sales per record is virtually identical across segments (**$202.34–$204.22**).
6. **Higher discounts coincide with lower profit per record (descriptive association).**
   - Average profit per record falls from **$26.67** at 0% discount to **$17.68** at 20% discount (with $19.13 at 25%).
   - *Analytical note:* This is a descriptive association only, not causal proof that discounts reduce profit.

**Customer Retention Summary:** **11,768** of **20,652** customers (**56.98%**) placed more than one order, generating **$33.99M** (**92.4%**) of total sales. Repeat share stays consistent across segments (**56.6%–57.2%**).

---

## Dataset

| Property | Value |
|---|---|
| **Source** | *DataCo Smart Supply Chain for Big Data Analysis*, Constante, Silva & Pereira (2019), [Mendeley Data](https://data.mendeley.com/datasets/8gx2fvg2k6) (CC BY 4.0) · [Kaggle Mirror](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) |
| **File used** | `DataCoSupplyChainDataset_cleaned.csv` (not committed due to ~99 MB size) |
| **Grain** | **One row per order item** (not per order) |
| **Dimensions** | 180,519 rows × 58 columns (original fields + 5 engineered fields: `Order_Month`, `Order_Year`, `Order_Weekday`, `Order_Value_Category`, `Delivery_Risk_Category`) |
| **Entities** | 65,752 unique orders · 20,652 unique customers |
| **Date coverage** | 1 Jan 2015 – 31 Jan 2018 (37 order months) |
| **Total sales** | $36,784,735.01 |
| **Privacy** | Customer email and password fields are masked in the source dataset |

---

## Architecture & Data Model

```mermaid
flowchart LR
    CSV["DataCo CSV<br/>180,519 × 58"] --> PQ["Power Query (M)<br/>DataFilePath param · ISO dates<br/>Proper-case Shipping Mode"]
    PQ --> Model["Semantic Model<br/>1 Fact Table · Auto Date/Time<br/>1 Calculated Column (Customer Type)"]
    Model --> Biz["15 Business Measures<br/>4 Display Folders"]
    Model --> Helpers["43 Hidden Design Helpers<br/>DAX SVG · CF Colours · Subtitles"]
    Biz --> PBIR["PBIR 4-Page Report<br/>1920×1080 Control Tower"]
    Helpers --> PBIR
    CSV --> Py["Python (pandas)<br/>validate_csv.py"]
    Model --> DAXQ["DAX Validation Queries<br/>validation_queries.dax.txt"]
    Py --> Val["3-Way Audit<br/>11 / 11 Checks Pass"]
    DAXQ --> Val
```

### Data Preparation & Semantic Model

- **Power Query (M):** A single `DataFilePath` step isolates the CSV path for one-click repointing. All 58 columns are explicitly typed with locale-independent ISO date parsing, and `Shipping Mode` is proper-cased (`standard class` → `Standard Class`) without altering any underlying metric.
- **Semantic Model:** Single fact table (`DataCoSupplyChainDataset_cleaned`) using Power BI's auto date/time hierarchy on `order date (DateOrders)` and a `Customer Type` (`Repeat` / `One-Time`) calculated column derived from `[Orders per Customer]` via context transition.
- **58 Validated Measures:**
  - **15 Business Measures** organized across four display folders (`1. Volume`, `2. Delivery`, `3. Sales & Profit`, `4. Customers`) with descriptions and format strings (including a dynamic format string on `Total Records` so `180,519` renders consistently across regional locales).
  - **43 Hidden Design-Helper Measures** in `9. Design helpers` generating DAX SVGs (sparklines, progress rings, icons, header/hero art, leader lines), measure-driven leader-emphasis colours (`CF …`), dynamic insight subtitles, and tooltip metrics — zero impact on business numbers.

<details>
<summary><strong>Measure Catalog & Complete DAX Reference</strong> — see <a href="docs/DAX_MEASURES.md"><code>docs/DAX_MEASURES.md</code></a></summary>

| Display Folder | Measures |
|---|---|
| `1. Volume` | `Total Records` (dynamic format string), `Unique Orders`, `Unique Customers` |
| `2. Delivery` | `Delivery Risk %`, `Order-level Delivery Risk %`, `Average Shipping Delay`, `Late Risk Records` |
| `3. Sales & Profit` | `Total Sales`, `Average Sales per Record`, `Average Profit per Record`, `Average Discount Rate` |
| `4. Customers` | `Repeat Customers`, `One-Time Customers`, `Repeat Customer %`, `Orders per Customer` |
| `9. Design helpers` *(hidden)* | 43 SVG visual, conditional-formatting, dynamic subtitle, and tooltip helper measures |

</details>

---

## Report Pages & Design System

All four pages share a **1920 × 1080** grid, custom navy theme ([`theme/SCAPI_Navy_Theme.json`](theme/SCAPI_Navy_Theme.json)), colour-vision-deficiency-checked palette (OKLab ΔE ≥ 8 under CVD simulation), and static-safe SMIL animations (full lines/rings always rendered so PDF/PPTX exports never catch half-drawn visuals).

| Page | Slicers | KPI Cards | Visuals |
|---|---|---|---|
| **Executive Overview** | Shipping Mode (pills, synced) + Clear | Total Records, Unique Orders, Unique Customers, Total Sales, Delivery Risk %, Average Shipping Delay *(hero callouts with icons & leader lines)* | Delivery Risk by Shipping Mode · Monthly Delivery Risk Trend · Sales by Customer Segment · Sales by Market · Live Insight Card · *Key findings* Sheet |
| **Delivery Performance** | Shipping Mode & Market (pills), Order Region & Order Date (dropdowns), Clear filters | Total Records, Unique Orders, Delivery Risk %, Average Shipping Delay | Delivery Risk by Shipping Mode · Delivery Risk Trend Over Time · Delivery Status Distribution · Total Sales by Shipping Mode · Delivery Risk by Region *(all 23 regions)* |
| **Sales Performance** | Market, Customer Segment & Shipping Mode (pills), Order Date, Clear filters | Total Sales, Average Profit per Record, Average Discount Rate | Sales by Shipping Mode · Sales by Customer Segment · Sales by Market · Average Profit by Discount Rate |
| **Customer Insights** | Market, Customer Segment & Shipping Mode (pills), Order Date, Clear filters | Unique Customers, Repeat Customers, One-Time Customers, Repeat Customer % | Customer Type Distribution *(by segment)* · Total Sales by Customer Type · Customer Summary by Segment *(table)* |

### Interactivity Highlights

- **Synced Pill Slicers:** `Shipping Mode` syncs across all 4 pages; `Market` and `Order Date` sync across the 3 detail pages; `Customer Segment` syncs across Sales and Customer; `Order Region` remains local to Delivery Performance.
- **Cross-Filtering by Default:** Clicking any bar cross-filters rather than cross-highlights, keeping non-additive percentages and averages accurate.
- **Report-Page Tooltip (`Details`):** Hovering category bars displays context, 6 core metrics, percentage-point delta vs. all records, and share of total sales.
- **Key Findings Sheet:** Bookmark-driven overlay (`View key findings` / `Close`) summarizing the 6 validated findings without modifying active filters.

---

## Three-Way Validation

Every headline metric was audited against three independent sources: the **project brief**, **DAX queries** against the saved `.pbix` Analysis Services engine ([`build/model/validation_queries.dax.txt`](build/model/validation_queries.dax.txt)), and an **independent Python calculation** straight from the CSV ([`build/validate_csv.py`](build/validate_csv.py)). All **11/11 checks** pass identically before and after v2 redesign, and all 58 model measures evaluate without error. Full breakdown in [`docs/VALIDATION.md`](docs/VALIDATION.md).

| Metric | Expected | Power BI (DAX) | Python (`pandas`) | Status |
|---|---:|---:|---:|:---:|
| Total Records | 180,519 | 180,519 | 180,519 | PASS |
| Unique Orders | 65,752 | 65,752 | 65,752 | PASS |
| Unique Customers | 20,652 | 20,652 | 20,652 | PASS |
| Delivery Risk % | 54.83% | 54.83% | 54.83% | PASS |
| Order-level Delivery Risk % | 54.82% | 54.82% | 54.82% | PASS |
| Average Shipping Delay | 0.5658 days | 0.5658 | 0.5658 | PASS |
| Repeat Customers | 11,768 | 11,768 | 11,768 | PASS |
| One-Time Customers | 8,884 | 8,884 | 8,884 | PASS |
| Repeat Customer % | 56.98% | 56.98% | 56.98% | PASS |
| Standard Class Sales | ≈ $22.02M | $22.02M | $22.02M | PASS |
| Consumer Segment Sales | ≈ $19.10M | $19.10M | $19.10M | PASS |

---

## Technical Limitations & Analytical Caveats

- **Order-item grain:** Each row represents an order item, not an order. Use `Unique Orders` for order counts; `Average Sales per Record` is not Average Order Value, and `Average Profit per Record` is not profit margin.
- **No shipping-cost field:** Logistics cost and cost-to-serve cannot be modeled from this dataset.
- **Oct/Nov 2017 composition shift:** Monthly volume drops from ~4,700–5,400 to ~2,100 in Oct 2017, and every order has exactly one item from Nov 2017 onward — compare trends across that boundary cautiously.
- **Correlation ≠ causation:** Descriptive relationships (such as higher discount rates coinciding with lower profit per record) do not establish causality. No forecasting or hypothesis testing is performed.
- **`Late_delivery_risk = 0` ≠ successful delivery:** `Late_delivery_risk` is `1` exclusively for the 98,977 `"Late delivery"` records; all 7,754 `"Shipping canceled"` records (`CANCELED` / `SUSPECTED_FRAUD`) carry `0`, even though 4,423 of them show real shipping days exceeding scheduled days.
- **Fixed `Customer Type`:** Computed over full customer history via context transition; date filters change which customers appear, not their classification.
- **Auto date/time & platform bounds:** Uses Power BI auto date/time hierarchy; SVG SMIL animations replay on data/filter change inside WebView2/Chromium and render static complete frames in PDF exports. See [`docs/PREMIUM_REDESIGN.md`](docs/PREMIUM_REDESIGN.md#5-platform-limitations-stated-not-faked).

---

## Tools & Technologies

| Layer | Technologies |
|---|---|
| **BI & Visualization** | Power BI Desktop (v2.160, PBIR format), Custom JSON Theme, Button Slicers, Synced Slicers, Bookmarks, Report-Page Tooltip, Conditional Formatting |
| **Semantic & UI Logic** | DAX (measures, context-transition calculated column, dynamic format strings, SVG `ImageUrl` graphics with SMIL motion, dynamic subtitles & tooltips) |
| **Data Ingestion** | Power Query (M) with parameterized `DataFilePath` and explicit column typing |
| **Automation & QA** | Python 3 (`pandas`, `PyMuPDF`, `Pillow`), Tabular Object Model (TOM) PowerShell scripts |

---

## Repository Structure

```text
Supply_Chain_Analytics_Performance_Intelligence/
├── report/
│   └── Supply_Chain_Analytics_Performance_Intelligence_Final.pbix   # Final v2 control-tower report
├── screenshots/                     # 2560×1440 exports used in documentation
│   ├── before/                      # v1 baseline page screenshots
│   ├── comparison/                  # Before/after pairs & reference comparison
│   └── interactions/                # Key findings sheet, report-page tooltip, pill selection
├── docs/
│   ├── PREMIUM_REDESIGN.md          # v2 architecture, motion rules, platform limits, QA log
│   ├── DAX_MEASURES.md              # Full DAX reference, calculated column & Power Query M
│   ├── VALIDATION.md                # 3-way validation results (Brief vs DAX vs pandas)
│   ├── DESIGN_SYSTEM.md             # Colour tokens, typography, 1920×1080 grid, motion spec
│   ├── CHANGELOG.md                 # Inspection findings and version history
│   └── Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf
├── theme/
│   └── SCAPI_Navy_Theme.json        # Power BI report theme JSON
└── build/                           # Reproducible PBIR, SVG, TOM & validation automation
    ├── build_report.py              # v1 PBIR layout builder
    ├── build_report_v2.py           # v2 premium PBIR builder & automated layout checks
    ├── premium_measures.py          # Generates sparkline, ring, colour, subtitle & tooltip measures
    ├── premium_graphics.py          # Generates header, hero, leader-line & icon SVG measures
    ├── export_screenshots.py        # PDF → cropped 2560×1440 PNG exporter
    ├── validate_csv.py              # Independent pandas metric validation script
    ├── make_dax_doc.py              # Auto-generates docs/DAX_MEASURES.md from model metadata
    └── model/                       # TOM PowerShell scripts, JSON measure specs, DAX queries, M script
```

*(Local-only intermediate backups in `backup/` and raw CSVs are excluded via `.gitignore`.)*

---

## How to Open, Refresh & Validate

1. **Explore the Report:**
   - Open [`report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix`](report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix) in [Power BI Desktop](https://www.microsoft.com/power-platform/products/power-bi/desktop) (built with v2.160 PBIR). All 180,519 rows are imported, so no refresh is required to interact with visuals.
2. **Refresh from Your Own CSV:**
   - Download the DataCo dataset ([Mendeley Data](https://data.mendeley.com/datasets/8gx2fvg2k6) / [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)).
   - In Power BI Desktop, go to **Transform data** → select the `DataFilePath` step → update the path to your local CSV → **Close & Apply**.
3. **Run Independent Python Validation:**
   ```bash
   python3 build/validate_csv.py path/to/DataCoSupplyChainDataset_cleaned.csv
   ```
4. **Rebuild Programmatic Layout / Measure Specs:**
   - See the step-by-step rebuild instructions in [`docs/PREMIUM_REDESIGN.md`](docs/PREMIUM_REDESIGN.md#8-rebuilding).
