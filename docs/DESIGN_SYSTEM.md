# Design System

All four pages are generated from one set of tokens ([`build/build_report.py`](../build/build_report.py)). The same tokens ship as a reusable Power BI theme ([`theme/SCAPI_Navy_Theme.json`](../theme/SCAPI_Navy_Theme.json)), so any new visual inherits the look.

## Colour

| Role | Hex | Used for |
|---|---|---|
| Brand navy | `#142D4E` (RGB 20, 45, 78) | Header band, chart titles, KPI values |
| Ink | `#1E2B3A` | Data labels, table text |
| Secondary ink | `#5A6B7F` | Subtitles, axis labels, KPI labels, footnotes |
| Page background | `#F1F4F8` | Canvas behind the cards |
| Card | `#FFFFFF` + 1px `#DCE3EC` border, 12px radius, soft shadow | Every visual container |
| Gridline | `#E6EBF1` | Line-chart value gridlines (solid hairline) |
| Sales / volume series | `#2563B8` | All sales and volume bars, repeat customers, KPI accent bars |
| Delivery-risk series | `#C8553D` | All Delivery Risk % visuals and risk KPI accent bars |
| One-time customers | `#D07A2C` | One-time customer series and KPI accent bar |
| Delivery status | Late `#C8553D` · Advance `#2563B8` · On time `#2A9D8F` · Canceled `#7B61C9` | Delivery Status donut |
| Header text | `#FFFFFF` title · `#D6E4F7` subtitle · `#8DB9F2` tagline | Navy header |

Rules:
- **One colour per meaning.** Blue always means sales or volume, and terracotta always means delivery risk. Single-series charts use one colour for every bar, never a value ramp.
- **Colour follows the entity.** Repeat customers are blue and one-time customers are orange in every card, chart and table.
- **Checked, not eyeballed.** The palettes were run through a colour-vision-deficiency validator (OKLab ΔE): all adjacent pairs pass the ≥8 CVD target and the ≥15 normal-vision floor, and all marks reach ≥3:1 contrast on white. For example, the four-colour delivery-status set has a worst adjacent CVD ΔE of 15.2.

## Typography (Segoe UI)

| Element | Size | Weight / colour |
|---|---:|---|
| Page title | 24pt | Bold, white |
| Header subtitle / tagline | 12pt / 10pt | Regular / bold |
| Chart title | 15pt | Bold, navy |
| Chart subtitle | 11pt | Regular, secondary ink |
| Axis labels | 11–12pt | Regular, secondary ink |
| Data labels | 12pt | Regular, ink |
| KPI value | 30pt | Bold, navy |
| KPI label | 12pt | Semibold, secondary ink |
| Slicer title | 11pt | Bold, secondary ink |
| Footnote | 9pt | Regular, secondary ink |

## Grid (1920 × 1080 canvas)

| Band | y | Height |
|---|---:|---:|
| Header (title, page navigator, truck image) | 0 | 112 |
| Slicer row (4 × 452 px) | 128 | 76 |
| KPI row (3, 4 or 6 cards) | 220 (128 on Executive Overview) | 112 (120) |
| Chart area | 348 (264) | 692 (776) |
| Footnote | 1048 | 24 |

Layout uses a 32 px outer margin, 16 px gutters and a 1,856 px content width. The build script checks that no two visuals overlap and that every visual sits inside the canvas.

## Chart conventions

- Titles say what the chart shows. Subtitles carry the unit, sort order and any caveat ("descriptive association, not causation").
- Bar and column charts hide the value axis and label each bar. Line charts keep a light value grid, use no point labels and show markers.
- Bars are sorted highest first. Trend charts stay in chronological order. The discount chart is ordered by discount rate.
- Supporting numbers live in tooltips: late-risk record counts, record volume, average sales per record.
- Interactions default to cross-filtering rather than highlighting, so percentage and average measures always show their filtered value.
- Responsive mode is off for every chart, since the canvas is fixed and responsive mode only shrinks labels.
- Each chart has alt text for screen readers.
