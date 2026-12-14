# Completion Log

This log records the state of the original `supply chain.pbix` as inspected, what was missing or inconsistent with the project brief, and how each item was resolved. The original file was never modified. A byte-identical copy is kept in `backup/` (SHA-256 `505D33B5…E295459`).

## v2 premium redesign (11 Dec 2026)

Full write-up, verification and platform limits: [`PREMIUM_REDESIGN.md`](PREMIUM_REDESIGN.md).

**Backups.** Before anything changed, the v1 report was copied byte-for-byte to `backup/Final_v1_before_premium_redesign.pbix` (SHA-256 `EEC3EE30…92E2F123`). The v1 PDF is in `backup/Dashboard_v1_before_premium_redesign.pdf`.

**Model.** Added 43 hidden helper measures (display folder `9. Design helpers`) through the Tabular Object Model:
- sparkline, ring, icon, header, hero and leader-line SVGs
- conditional-format colours
- insight subtitles
- tooltip texts

The business measures, calculated column, relationships, Power Query and CSV are unchanged.

**Report** (rebuilt by [`build/build_report_v2.py`](../build/build_report_v2.py) from the v1 definition; every chart kept its fields, sort and filters):
- **Header:** animated SVG header with pill page navigation on every page.
- **Executive Overview:** a truck hero with six KPI callouts, icons and leader lines, Shipping Mode pills with *Clear*, a live insight card, and a *Key findings* sheet (two bookmarks).
- **Detail pages:** a filter bar with pill slicers, dropdowns and *Clear filters*. The Market, Shipping Mode and Customer Segment list slicers became button slicers under the same visual names and sync groups. The v1 file was saved with no slicer selections, so no selection state needed carrying over.
- **KPI cards:** icons, plus a monthly sparkline or a progress ring.
- **Charts:** measure-driven emphasis on the leading category, DAX insight subtitles, and a shared report-page tooltip *Details* on every category chart.
- **Executive Overview sync:** it now has a synced Shipping Mode slicer (deliberate change from v1).

**Motion.** Data marks are static; the glow, sheen, pulses, radar and header packet animate on top. Draw-on reveals from the first build were removed after a PDF export captured them mid-animation.

**QA.**
- Seven builds were reviewed in Power BI Desktop and every issue found was fixed.
- All 11 metrics were re-validated on the saved file, and all 58 measures evaluate without error.
- The PDF export was checked page by page.

## Inspection findings

| Area | Brief said | Actual state found | Resolution |
|---|---|---|---|
| Executive Overview | 6 KPI cards done; 4 charts missing | 6 oversized cards (counts abbreviated as 181K / 66K / 21K), no header, no charts | Added navy header, page navigator and truck image; resized cards to full values; built the 4 required charts |
| Customer Insights | Built: 4 KPI cards + 2 charts | Only header and 4 slicers; no cards or charts | Built the 4 KPI cards, Customer Type Distribution, Total Sales by Customer Type and a Customer Summary table |
| `Repeat Customer %` measure | Exists | Missing | Added `DIVIDE([Repeat Customers], [Unique Customers])` |
| `Orders per Customer` | Calculated column | A measure, used correctly by the `Customer Type` calculated column through context transition | Kept unchanged (results validated) |
| Format strings | — | Total Sales, Average Shipping Delay and Order-level Delivery Risk % had none; counts had no thousands separator | Added currency, percentage, `days` and `#,0` formats, plus descriptions and display folders |
| Shipping Mode values | "First Class", "Standard Class" … | Stored lowercase in the cleaned CSV ("standard class") | Proper-cased in Power Query for display; all metrics re-validated after refresh |
| Data source | — | Pointed to a Mac network share (`\\Mac\Home\…`) that cannot be reached | Repointed to the local CSV through a `DataFilePath` step; CSV untouched |
| Sales Performance header | "SALES PERFORMANCE CONTROL TOWER" | "REVENUE & CUSTOMER SALES ANALYSIS" | Set to the brief's wording |
| Delivery Performance | Region chart | Title "Delivery Risk by Region." (stray full stop) | Corrected |
| Average Profit by Discount Rate | Discount pattern | Sorted by profit, not discount; labels on every point | Ordered by discount rate; axis formatted as %; labels removed (tooltips keep values) |
| Layout | Consistent design | Different header heights per page, overlapping or uneven chart placement, inconsistent font sizes (12–35pt) | Rebuilt every page on one 1920×1080 grid with shared tokens |
| Assets | Keep truck image | Same truck PNG embedded three times (1.9 MB each) | Kept the image; consolidated to one copy (file 17.2 MB → 13.5 MB) |

## Design and interaction decisions

- Applied a single design system across all pages (see [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md)) and a matching report theme.
- Added a **page navigator** to every header, and a **page-specific footnote** stating that page's data caveats.
- **Slicer sync:**
  - Market, Shipping Mode and Order Date are synced across Delivery, Sales and Customer pages.
  - Customer Segment is synced across Sales and Customer pages.
  - Order Region stays local.
  - Slicer headers show friendly titles ("Order Date" instead of "Year").
- The Executive Overview has no slicers, so its headline figures are never changed by selections on other pages.
- Default interaction changed from cross-highlight to **cross-filter**. Highlighting non-additive measures (percentages, averages) is easy to misread.
- **Customer Type Distribution** is a clustered column chart of customers by segment and type, because a two-slice donut would only repeat the KPI cards. The Customer Summary table gives exact values (and a table view of the page).
- Added helper measures **Late Risk Records** and **Average Sales per Record**. They put findings 1, 2, 4 and 5 (risk-record volume and similar sales per record) into tooltips.
- **Total Records** uses a dynamic format string, so the six-digit count reads 180,519 regardless of the viewer's regional settings (an en-IN machine would otherwise show 1,80,519).
- Responsive mode is turned off on charts. It was shrinking data labels on the two-series customer chart.

## How the work was done

- The report uses the PBIR (enhanced report) format, so page layouts were regenerated programmatically from the original visual definitions ([`build/build_report.py`](../build/build_report.py)). Every existing visual kept its identity, fields, sorting and filters.
- Model metadata (new measures, format strings, descriptions, folders) was applied through the Tabular Object Model. The Power Query change, theme import, verification and saving were done in Power BI Desktop.
- Every page was checked visually in Power BI Desktop. Slicer sync and cross-filtering were exercised. All metrics were re-validated on the saved file after re-opening it.
