# Premium Redesign (v2)

The v2 redesign lives in the real report, `report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix`. It is built only from native Power BI features:

- PBIR report definition
- DAX measures that draw SVG graphics
- bookmarks
- a report-page tooltip
- button (pill) slicers
- conditional formatting

It uses no custom visuals, HTML/JavaScript, or pictures of charts. Every number on every page is still a live measure.

| File | Role | SHA-256 |
|---|---|---|
| `report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix` | v2 premium report (opens on Executive Overview) | `7231CD3A…7F6C1BCA` |
| `backup/Final_v1_before_premium_redesign.pbix` | v1 report exactly as delivered before the redesign | `EEC3EE30…92E2F123` |
| `supply chain.pbix` (outside this folder) | Original file, never modified | `505D33B5…4E295459` |

The cleaned CSV was not touched. The data model (table, relationships, calculated column, Power Query, the 15 business measures) is unchanged. The redesign only adds 43 hidden helper measures in the `9. Design helpers` display folder.

---

## 1. Reference video analysis

`output_progressive_…mp4`: 1152×640, 30 fps, 13.73 s, 412 frames, with an AAC audio track. Every frame was extracted and reviewed, using frame-difference analysis and 21 contact sheets. The video shows an "Explore Indian Airlines" Power BI page.

**What it does well**
- A hero image (the selected airline's aircraft) with KPI callouts tied to it by leader lines.
- A pill selector for the main dimension (airline) and an eraser button to clear selections.
- Icons on KPIs, rounded cards, and charts that update almost instantly.

**Where it falls short**
- Low-contrast grey text.
- A mix of serif and sans-serif numerals.
- Dark-red-to-yellow value ramps on nominal categories, with yellow bars on white that fail contrast.
- Data labels on every point of the line chart.
- The hero swaps with a hard 1-frame cut.
- The pill selector has no hover state, and tooltips are the default dark boxes.
- It is a single page with no motion design.

## 2. How v2 matches and exceeds it

| Reference pattern | v2 implementation | Why it is better |
|---|---|---|
| Hero aircraft with KPI callouts and leader lines | Truck hero on a control-tower background (rings, dot grid, one radar sweep). Six live KPI callouts with icons. Leader lines and pulsing anchor dots are drawn by a DAX SVG and anchored to the truck | The callouts are live measures that refocus when a shipping mode is picked. Text contrast meets WCAG AA. |
| Airline pill selector | Pill (button) slicers for Shipping Mode, Market and Customer Segment, with default / hover / pressed / selected states | Hover and pressed feedback (missing in the reference). Pills are synced across pages. |
| Eraser "clear selections" | **Clear** (hero) and **Clear filters** (each detail page) use Power BI's native *Clear all slicers* action | A labelled button rather than an unlabelled icon. |
| Static KPI tiles with icons | KPI cards with tinted line icons, plus a monthly sparkline or a progress ring that follows every filter | Each KPI shows its trend or share, not only a number. |
| Rank-coloured ramps on categories | **Leader emphasis**: the leading category is full colour and the rest are a light tint of the same hue. A DAX measure drives this through conditional formatting and recalculates under every filter | One colour per meaning (blue = sales/volume, terracotta = delivery risk). No value ramps on nominal data. |
| Plain chart subtitles | **Insight subtitles** written by DAX, e.g. "Highest First Class 95.3% · Lowest Standard Class 38.1%", rewritten for the current filters | Each chart says what it shows for the current selection. |
| Default dark tooltip | **Report-page tooltip** "Details": context header, 3×2 metric grid, the change against all records, and share of total sales | Hovering a bar answers "how big, how risky, compared to what". |
| Single page | Four pages joined by pill page-navigation in an animated navy header | |
| No story layer | **View key findings** opens a sheet with the six validated findings, using bookmark-driven show/hide | The analysis is readable inside the report, with its caveats. |
| No motion | Motion that never hides data (section 4) | Motion appears on load and on filter changes, and exports still show complete data. |

Side-by-side images are in [`screenshots/comparison/`](../screenshots/comparison/). `00_reference_vs_redesign.png` compares with the reference; the other four compare each page before and after.

## 3. Design improvements

| Component | v1 | v2 |
|---|---|---|
| Header | Flat navy band, rectangular navigator buttons | Navy gradient SVG band with faint route lines and nodes, a data packet that travels one route on load, a tagline / title / subtitle stack, pill navigator (current page = white pill), and the truck. |
| Executive Overview | Six KPI cards above four charts | Hero (112–600 px): "Supply chain at a glance" headline, a description, Shipping Mode pills with a Clear button, a live insight card (DAX), a *View key findings* button, and the truck with six KPI callouts, leader lines, rings and radar. The four charts sit underneath. |
| Filters | Plain list slicers | One elevated filter bar per detail page: pill slicers, dropdowns for Order Region and Order Date, and a *Clear filters* button aligned to the pill row. |
| KPI cards | Accent bar, value and label | Tinted circular icon, label above the value, monthly sparkline (gradient area and end dot) or a progress ring. Icon colour follows the metric's meaning. |
| Charts | Static titles, single-colour bars | Insight subtitles, leader emphasis, a report-page tooltip, 14 px cards with a soft shadow, and alt text on every chart. |
| Key findings | Only in the README | In-report sheet with three columns of numbered findings. Numerals are terracotta for delivery findings and blue for sales findings. It states that it covers the full dataset and does not react to filters. |
| Grid | 128 px slicer row, 112 px KPI row | Filter bar 124–216, KPI row 232–356, two chart rows 372–1040, footnote at 1048. Gaps are a 16 px rhythm, with a 32 px outer margin. |

The tokens are documented in [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md).

## 4. Animations, effects and interactions

**Motion rule.** Lines, areas, rings and leader lines are always drawn in full. Each animated element (glow, sheen, pulse, packet, sweep) is invisible in its un-animated state. This has two consequences:
- No element flashes or resets on load.
- Any captured frame, such as a PDF or PowerPoint export or a screenshot, shows the finished graphic.

The first v2 build used draw-on reveals. They were replaced after a PDF export caught two sparklines half-drawn.

| Element | How it is built | Behaviour | Verified |
|---|---|---|---|
| KPI sparkline scan | SMIL `stroke-dashoffset` on a 14 %-long soft glow segment over the finished line (DAX SVG, image visual) | A glow travels along the trend once, then the end dot pulses twice. | In Power BI Desktop, frames captured after a Shipping Mode selection show the glow moving left→right, then the pulse. Also frame-by-frame in Chromium at 0 / 0.6 / 1.0 / 1.4 / 2.4 s. |
| KPI ring sheen | SMIL sheen running along the value arc | A white sheen runs from 0 % to the value, then fades. | Chromium frame-by-frame. PDF shows the full arc at the true value. |
| Leader anchor pulses | SMIL radius and opacity pulses | Three soft pulses on each anchor after load. | Static frame verified in PDF. Same SMIL engine as the sparklines. |
| Hero radar sweep | SMIL rotation of a gradient wedge | One revolution around the truck after load. | Static frame verified (invisible at rest). |
| Header data packet | SMIL `animateMotion` along a route | A small light dot travels the first route once. | Static frame verified (invisible at rest). |
| When motion plays | — | When an image receives new data: the first view of a page and every filter or slicer change. Returning to a page whose data has not changed shows the finished graphic, because the browser caches the image. | Observed in Desktop. |
| Pill states | Native button-slicer states | Hover = light blue fill; selected = navy pill with white text; pressed = darker fill. | Hover and selected verified. |
| Page navigator | Native page navigator | Current page = white pill with navy text. Hover = translucent fill and brighter outline. | Verified. |
| Clear / Clear filters | Native *Clear all slicers* action | Clears every slicer on the page. Synced slicers clear on the other pages too. | Verified on Executive, Delivery and Customer pages, with sync clearing the Executive pills. |
| Key findings sheet | Two bookmarks with *Data off, Selected visuals* that show or hide 9 visuals; hidden on load | Opens over the hero; *Close* hides it. Filters are untouched. | Opened and closed in Desktop. |
| Report-page tooltip | Tooltip page bound to every category chart | Context ("First Class", "Jan 2016", "First Class · Europe"), 6 metrics, the change in points against all records, and share of sales. | First Class: 27,814 / 95.32% / 26,513 / 1.00 days / $5.67M / $204.01 / +40.5 pts / 15.4%, matching DAX. |
| Leader emphasis | Conditional formatting by DAX measure | The top category in the current filter context is drawn in full colour. | Recolours correctly under a First Class filter (Consumer and Europe stay emphasised). |
| Insight subtitles | DAX text measures | Rewritten under filters, with a fallback text when only one category remains. | Under First Class: "Monthly range 91.2% to 98.6%", plus fallback texts. |
| Cross-page sync | Slicer sync groups | Shipping Mode on all 4 pages; Market and Order Date on the 3 detail pages; Customer Segment on Sales and Customer; Order Region local. | First Class picked on Executive appears on Delivery; clearing on Delivery clears Executive. |
| Cross-filter | Report setting kept from v1 | Clicking a bar filters the other visuals instead of highlighting them. | Kept from v1 (validated there). |

## 5. Platform limitations (stated, not faked)

- **No page transitions.** Power BI has no animated page transitions, so page changes are instant. None were simulated.
- **No counting KPI numbers.** Native card values cannot count up. An SVG counter would duplicate the number outside the formatted, accessible card, so it was not built.
- **Motion runs inside image visuals only.** The motion uses SVG SMIL inside image visuals, which Power BI Desktop's WebView2 (Chromium) plays. It replays only when the image's data changes (see section 4). It was verified in Desktop. The report was not published, so the Power BI Service and mobile apps were not tested.
- **Exports are static.** PDF, PowerPoint and subscription exports capture a still frame. Because of the motion rule, the frame is always complete. This was verified in the PDF in `docs/`.
- **Bookmark show/hide is instant.** It cannot slide.
- **Ctrl+click in edit mode.** In Desktop edit mode, buttons need Ctrl+click. In reading view and the Service a single click works.
- **One chart keeps the default tooltip.** The discount-rate line chart uses it, because the shared tooltip's context header cannot name a numeric discount bucket.
- **SVG graphics are decorative to screen readers.** Each has alt text, and the numbers they illustrate are always in the native card beside them.
- **The Executive Overview now follows Shipping Mode.** This is a deliberate change from v1, which had no slicers there. The pills are synced across pages, so choosing a shipping mode anywhere refocuses the headline figures. Clear restores the full-dataset view.
- **The Key findings sheet is static text.** It is validated on the full dataset and says so in the sheet. It does not react to filters.

## 6. QA results

**Metrics (DAX on the saved v2 file).** All 11 headline metrics are identical to v1, the brief and the pandas calculation:
- Total Records 180,519
- Unique Orders 65,752
- Unique Customers 20,652
- Delivery Risk 54.83% (order-level 54.82%)
- Average Shipping Delay 0.5658 days
- Repeat Customers 11,768 and One-Time Customers 8,884 (Repeat Customer % 56.98%)
- Standard Class sales $22,022,391.88
- Consumer sales $19,095,790.16

**Model integrity**
- 58 measures (15 business + 43 hidden helpers), all in Ready state, and each evaluates without error.
- 2 relationships (auto date/time), unchanged.
- Calculated column, Power Query and the CSV unchanged.

**Layout (automated in `build/build_report_v2.py`)**
- Every visual sits inside the 1920×1080 canvas.
- No interactive visuals overlap.
- No large decorative image covers an interactive visual.
- The hidden findings sheet stacks above everything it covers.

**Export.** The PDF has 4 pages (the tooltip page is correctly excluded). Every page renders at full scale, and every sparkline and ring shows its finished state.

**Review passes.** Seven builds were opened in Power BI Desktop and checked. Each issue found was fixed and re-checked:

| Found | Fix |
|---|---|
| Pill slicers wrapped into rows too short to show text | Single-row layout (`orientation` = 2) |
| Tooltip metrics squeezed into one row | 3×2 grid, with the layout object written without a selector as Power BI's own card code does |
| *View key findings* / *Close* text missing | The text on/off switch is read only from a selector-less row |
| Findings panel corners cut off, list overflowed | Full-width sheet, 16 px pixel-rounded corners, three columns |
| Shape visuals drawn ~8 px inside their frame (misaligned edges) | Frames oversized by 8 px so the visible edges align with the cards |
| "0.57 days" collided with its sparkline | Narrower sparkline column |
| Hero *Clear* label clipped by the pill ends | Wider button, 10 pt text |
| A PDF export caught sparklines and rings mid-animation | Motion rule in section 4 |
| Leader lines flashed on load (complete → reset → redraw) | Leader lines are static; only the anchors pulse |

## 7. Deliverables

| Path | Content |
|---|---|
| `report/Supply_Chain_Analytics_Performance_Intelligence_Final.pbix` | Redesigned report |
| `backup/Final_v1_before_premium_redesign.pbix`, `backup/Dashboard_v1_before_premium_redesign.pdf` | Untouched v1 report and its PDF |
| `screenshots/0*.png` | v2 pages at 2560×1440 (from the PDF export) |
| `screenshots/before/` | v1 pages |
| `screenshots/comparison/` | Before/after pairs and the reference comparison |
| `screenshots/interactions/` | Key findings sheet, report-page tooltip, selected pill (captured in Power BI Desktop) |
| `docs/Supply_Chain_Analytics_Performance_Intelligence_Dashboard.pdf` | v2 PDF export |
| `build/build_report_v2.py` | Regenerates the v2 PBIR layout from the v1 definition and checks the layout |
| `build/premium_measures.py`, `build/premium_graphics.py` | Generate the 43 helper measures (sparklines, rings, header/hero/leader SVGs, icons, conditional-format colours, insight subtitles, tooltip texts) |
| `build/model/premium_*.json`, `build/model/tom_apply_measures.ps1` | Generated measure specs and the TOM script that applies them to an open report |

## 8. Rebuilding

1. Open the report in Power BI Desktop.
2. Find the local engine port, then run:
   - `python build/premium_measures.py build/model/premium_measures.json`
   - `python build/premium_graphics.py build/model/premium_graphics.json`
   - `tom_apply_measures.ps1 -Port <port> -SpecFile <json>` for each spec
3. Save.
4. Extract the saved .pbix and run `python build/build_report_v2.py <extracted_dir> <out_dir> <out.pbix> <saved.pbix>`.
5. Open the result in Power BI Desktop and save it there.
