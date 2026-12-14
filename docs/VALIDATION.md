# Validation Report

Every headline figure in the report was checked against three independent references:

1. **Expected:** the value stated in the project brief.
2. **Power BI (DAX):** queries run against the saved `Supply_Chain_Analytics_Performance_Intelligence_Final.pbix` model through the local Analysis Services engine ([`build/model/validation_queries.dax.txt`](../build/model/validation_queries.dax.txt)).
3. **Python (pandas):** an independent calculation straight from `DataCoSupplyChainDataset_cleaned.csv` ([`build/validate_csv.py`](../build/validate_csv.py)). It never reads the Power BI model.

The model was validated twice: before and after the Power Query refresh that proper-cased Shipping Mode. The results were identical, which confirms the refresh did not change any data.

## Headline metrics

| Metric | Expected | Power BI (DAX) | Python (pandas) | Status |
|---|---:|---:|---:|:---:|
| Total Records | 180,519 | 180,519 | 180,519 | PASS |
| Unique Orders | 65,752 | 65,752 | 65,752 | PASS |
| Unique Customers | 20,652 | 20,652 | 20,652 | PASS |
| Delivery Risk % | 54.83% | 54.83% (0.548291) | 54.83% | PASS |
| Order-level Delivery Risk % | 54.82% | 54.82% (0.548242) | 54.82% | PASS |
| Average Shipping Delay | 0.5658 days | 0.5658 (0.565807) | 0.5658 | PASS |
| Repeat Customers | 11,768 | 11,768 | 11,768 | PASS |
| One-Time Customers | 8,884 | 8,884 | 8,884 | PASS |
| Repeat Customer % | 56.98% | 56.98% (0.569824) | 56.98% | PASS |
| Standard Class Sales | ≈ $22.02M | $22,022,391.88 | $22.02M | PASS |
| Consumer Segment Sales | ≈ $19.10M | $19,095,790.16 | $19.10M | PASS |

Other totals: Total Sales $36,784,735.01 · Average Profit per Record $21.97 · Average Discount Rate 10.17% · Late Risk Records 98,977.

## Finding-level checks

### 1. Shipping mode

| Shipping Mode | Records | Delivery Risk % | Late-risk records | Total Sales | Sales per record |
|---|---:|---:|---:|---:|---:|
| First Class | 27,814 | 95.32% | 26,513 | $5.67M | $204.01 |
| Second Class | 35,216 | 76.63% | 26,987 | $7.15M | $202.90 |
| Same Day | 9,737 | 45.74% | 4,454 | $1.94M | $199.50 |
| Standard Class | 107,752 | 38.07% | **41,023** | **$22.02M** | $204.38 |

### 2. Customer segment

| Segment | Records | Total Sales | Sales per record | Unique customers | Repeat share |
|---|---:|---:|---:|---:|---:|
| Consumer | 93,504 | **$19.10M** | $204.22 | 10,695 | 57.21% |
| Corporate | 54,789 | $11.17M | $203.84 | 6,239 | 56.80% |
| Home Office | 32,226 | $6.52M | $202.34 | 3,718 | 56.62% |

### 3. Monthly delivery risk

- Monthly Delivery Risk % ranges from 51.93% (Jul 2016) to 56.85% (Jun 2016) across the 37 order months. There is no sustained trend.
- Records per month: 4,729–5,398 from Jan 2015 to Sep 2017, then 2,055–2,255 from Oct 2017 to Jan 2018.
- From Nov 2017 the monthly record count equals the monthly order count, so each order has one item. This is the composition change.

### 4. Regional performance

| View | Region | Value |
|---|---|---:|
| Highest Delivery Risk % | Central Africa | 57.96% (972 of 1,677 records) |
| Highest late-risk record volume | Central America | 15,518 (54.75% of 28,341) |
| Second-highest volume | Western Europe | 15,140 (55.85% of 27,109) |

### 5. Discount rate vs average profit per record

| Discount | 0% | 5% | 10% | 15% | 20% | 25% |
|---|---:|---:|---:|---:|---:|---:|
| Avg profit per record | $26.67 | $23.78 | $22.13 | $20.06 | $17.68 | $19.13 |

There are 18 distinct discount rates, each with roughly 10,028 records. The full series is in the dashboard line chart. This is a descriptive association only.

### 6. Delivery status vs risk flag

| Delivery Status | Records | Share | Late_delivery_risk |
|---|---:|---:|---:|
| Late delivery | 98,977 | 54.83% | 1 for all |
| Advance shipping | 41,592 | 23.04% | 0 |
| Shipping on time | 32,196 | 17.84% | 0 |
| Shipping canceled | 7,754 | 4.30% | 0 (all CANCELED / SUSPECTED_FRAUD orders) |

4,423 of the canceled records have more real than scheduled shipping days. A zero risk flag therefore does not mean the delivery succeeded.

## Interaction checks (Power BI Desktop)

| Check | Result |
|---|---|
| Market = Europe on Delivery Performance | Total Records 50,252 and Delivery Risk 55.21%, both matching DAX |
| Slicer sync | Market selection carried to Sales Performance (Total Sales $10.87M) and Customer Insights (11,657 customers) |
| Executive Overview isolation | Unchanged by slicer selections on other pages (180,519 records) |
| Cross-filter: click First Class bar | KPIs became 27,814 records / 95.32% risk; trend, donut, region and sales visuals re-computed (filter, not highlight) |
| Selections cleared before saving | Saved file opens unfiltered on Executive Overview |
| Re-open saved file | All 15 measures, formats and the dynamic format string present; all 11 metrics re-validated |

## v2 premium redesign: re-validation (11 Dec 2026)

The same DAX checks were run against the saved v2 report, with the model live in Power BI Desktop.

| Check | Result |
|---|---|
| 11 headline metrics | Identical to the table above: 180,519 · 65,752 · 20,652 · 0.548291 · 0.548242 · 0.565807 days · 11,768 · 8,884 · 0.569824 · $22,022,391.88 · $19,095,790.16 |
| Model measures | 58 (15 business + 43 hidden design helpers). All in Ready state; each evaluates without error. |
| Relationships / calculated column / Power Query | Unchanged (2 auto date/time relationships) |
| Pill selection: Executive Overview → First Class | Callouts 27,814 records · 10,079 orders · 7,594 customers · $5.67M · 95.32% · 1.00 days; charts and insight subtitles follow |
| Shipping Mode sync | First Class chosen on Executive Overview appears selected on Delivery Performance. *Clear filters* there also clears the Executive pills. |
| Customer Insights → Consumer | 10,695 customers · 6,119 repeat · 4,576 one-time · 57.21%, matching the segment table above |
| Report-page tooltip (First Class bar) | 27,814 · 95.32% · 26,513 · 1.00 days · $5.67M · $204.01 · +40.5 pts vs all records · 15.4% of sales |
| Key findings sheet | Opens and closes through its bookmarks; no filter is changed |
| Executive Overview isolation (v1 check above) | Superseded by design: Shipping Mode is now synced to the Executive Overview, and *Clear* restores the full-dataset view |
| Saved file | Opens unfiltered on Executive Overview |
| PDF export | 4 pages (the tooltip page is excluded), all at full scale; sparklines and rings show complete values |
