"""
Rebuilds the PBIR report definition of the Supply Chain Analytics & Performance Intelligence report
on a consistent 1920x1080 design system, then packs a new .pbix.

Usage:  python -I build_report.py <extracted_working_copy_dir> <out_dir> <out_pbix> <working_copy_pbix>

- Existing visuals keep their names, fields, sorting and filter config; only layout/formatting change.
- Missing visuals (Executive Overview charts, Customer Insights cards/charts/table) are added.
- The DataModel is copied byte-for-byte from the working copy (model edits were made in Power BI Desktop).
"""
import copy, hashlib, json, os, shutil, sys, zipfile

BASE, OUT, PBIX_OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ENT = "DataCoSupplyChainDataset_cleaned"
VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
PAGE = {"exec": "c2226e625796acdf30ef", "delivery": "f329ca38c5f57a597119",
        "sales": "9b3dd6a3b4930c9e65f6", "customer": "b345800fb00e08d080ab"}
TRUCK = "Modern_Logistics_Truck_Cutout9002310336798048.png"
DUP_TRUCKS = ["Modern_Logistics_Truck_Cutout6184793506759887.png", "Modern_Logistics_Truck_Cutout7438005894013396.png"]

# ---------------------------------------------------------------- design tokens
NAVY, INK, INK2 = "#142D4E", "#1E2B3A", "#5A6B7F"
BORDER, GRID, PAGE_BG, WHITE = "#DCE3EC", "#E6EBF1", "#F1F4F8", "#FFFFFF"
BLUE, RISK, ORANGE, TEAL, VIOLET = "#2563B8", "#C8553D", "#D07A2C", "#2A9D8F", "#7B61C9"
HDR_SUB, HDR_TAG = "#D6E4F7", "#8DB9F2"
SHADOW = "#0B1F3A"
FONT = "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
FONT_SB = "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif"
FONT_B = "'Segoe UI Bold', wf_segoe-ui_bold, helvetica, arial, sans-serif"
STATUS_COLORS = [("Late delivery", RISK), ("Advance shipping", BLUE), ("Shipping on time", TEAL), ("Shipping canceled", VIOLET)]
CTYPE_COLORS = [("Repeat Customer", BLUE), ("One-Time Customer", ORANGE)]

# ---------------------------------------------------------------- grid (1920 x 1080)
W, H, M, G = 1920, 1080, 32, 16           # canvas, outer margin, gutter
CW = W - 2 * M                            # content width 1856
HEADER_H = 112
SLICER_Y, SLICER_H = 128, 76
KPI_Y, KPI_H = 220, 112                   # detail pages
CH_Y, CH_BOTTOM = 348, 1040               # detail pages chart area
ROW_H = (CH_BOTTOM - CH_Y - G) / 2        # 338
ROW2_Y = CH_Y + ROW_H + G                 # 702
FOOT_Y, FOOT_H = 1048, 24


def cols(n, x0=M, width=CW, gap=G):
    w = (width - gap * (n - 1)) / n
    return [(x0 + k * (w + gap), w) for k in range(n)]


# ---------------------------------------------------------------- PBIR expression helpers
def L(v): return {"expr": {"Literal": {"Value": v}}}
def b(v): return L("true" if v else "false")
def d(v): return L(f"{v}D")
def n(v): return L(f"{int(v)}L")
def s(v): return L("'" + v.replace("'", "''") + "'")
def c(hexv): return {"solid": {"color": s(hexv)}}
def o(props, selector=None):
    r = {"properties": props}
    if selector is not None:
        r["selector"] = selector
    return r
SEL = {"id": "default"}

def M_(name): return {"Measure": {"Expression": {"SourceRef": {"Entity": ENT}}, "Property": name}}
def C_(name): return {"Column": {"Expression": {"SourceRef": {"Entity": ENT}}, "Property": name}}
def P(field, name, active=None, fmt=None, display=None):
    p = {"field": field, "queryRef": f"{ENT}.{name}", "nativeQueryRef": name}
    if active is not None: p["active"] = active
    if fmt: p["format"] = fmt
    if display: p["displayName"] = display
    return p
def PM(name, **kw): return P(M_(name), name, **kw)
def PC(name, **kw): return P(C_(name), name, active=True, **kw)
def scope(col, value):
    return {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": C_(col), "Right": {"Literal": {"Value": "'" + value + "'"}}}}}]}
def sort(field, desc=True, default=True):
    r = {"sort": [{"field": field, "direction": "Descending" if desc else "Ascending"}]}
    if default: r["isDefaultSort"] = True
    return r


def vid(key):
    return hashlib.md5(("scapi-" + key).encode()).hexdigest()[:20]


# ---------------------------------------------------------------- formatting blocks
def container(title=None, subtitle=None, alt=None, header=True):
    v = {
        "background": [o({"show": b(True), "color": c(WHITE), "transparency": d(0)})],
        "border": [o({"show": b(True), "color": c(BORDER), "radius": d(12), "width": d(1)})],
        "dropShadow": [o({"show": b(True), "color": c(SHADOW), "position": s("Outer"), "preset": s("Custom"),
                          "shadowSpread": d(0), "shadowBlur": d(14), "angle": d(90), "shadowDistance": d(3), "transparency": d(91)})],
        "padding": [o({"top": d(14), "bottom": d(12), "left": d(18), "right": d(18)})],
    }
    if title:
        v["title"] = [o({"show": b(True), "text": s(title), "fontSize": d(15), "bold": b(True), "fontColor": c(NAVY),
                         "fontFamily": s(FONT), "alignment": s("left"), "titleWrap": b(True)})]
    if subtitle:
        v["subTitle"] = [o({"show": b(True), "text": s(subtitle), "fontSize": d(11), "fontColor": c(INK2),
                            "fontFamily": s(FONT), "alignment": s("left"), "titleWrap": b(True)})]
    if alt:
        v["general"] = [o({"altText": s(alt)})]
    if not header:
        v["visualHeader"] = [o({"show": b(False)})]
    return v


def bare_container():
    return {"background": [o({"show": b(False)})], "border": [o({"show": b(False)})], "dropShadow": [o({"show": b(False)})],
            "title": [o({"show": b(False)})], "subTitle": [o({"show": b(False)})],
            "padding": [o({"top": d(0), "bottom": d(0), "left": d(0), "right": d(0)})], "visualHeader": [o({"show": b(False)})]}


def axis_cat(show=True, size=12):
    return [o({"show": b(show), "fontSize": d(size), "labelColor": c(INK2), "fontFamily": s(FONT),
               "showAxisTitle": b(False), "gridlineShow": b(False), "concatenateLabels": b(False)})]


def axis_val_hidden():
    return [o({"show": b(False), "gridlineShow": b(False), "showAxisTitle": b(False)})]


def axis_val_grid(prec=None, units=None):
    p = {"show": b(True), "fontSize": d(11), "labelColor": c(INK2), "fontFamily": s(FONT), "showAxisTitle": b(False),
         "gridlineShow": b(True), "gridlineColor": c(GRID), "gridlineStyle": s("solid")}
    if prec is not None: p["labelPrecision"] = n(prec)
    if units is not None: p["labelDisplayUnits"] = d(units)
    return [o(p)]


def labels(units=None, prec=None, position="OutsideEnd"):
    p = {"show": b(True), "color": c(INK), "fontSize": d(12), "fontFamily": s(FONT), "labelPosition": s(position),
         "enableBackground": b(False)}
    if units is not None: p["labelDisplayUnits"] = d(units)
    if prec is not None: p["labelPrecision"] = n(prec)
    return [o(p)]


def bar_like(fill=None, units=None, prec=None, point_colors=None, legend=False, cat_size=12):
    obj = {"labels": labels(units, prec), "categoryAxis": axis_cat(size=cat_size), "valueAxis": axis_val_hidden(),
           "legend": [o({"show": b(legend), "position": s("Top"), "fontSize": d(12), "labelColor": c(INK),
                         "fontFamily": s(FONT), "showTitle": b(False)})]}
    dp = []
    if fill: dp.append(o({"fill": c(fill)}))
    for col, val, colr in (point_colors or []):
        dp.append(o({"fill": c(colr)}, scope(col, val)))
    if dp: obj["dataPoint"] = dp
    return obj


def line_like(fill, measure, prec=None, units=None):
    # line series colour must target the measure (metadata selector); the bare default alone is ignored by line charts
    return {"dataPoint": [o({"fill": c(fill)}), o({"fill": c(fill)}, {"metadata": f"{ENT}.{measure}"})],
            "lineStyles": [o({"strokeWidth": d(3), "lineChartType": s("linear"), "showMarker": b(True),
                              "markerShape": s("circle"), "markerSize": d(5)})],
            "labels": [o({"show": b(False)})],
            "categoryAxis": axis_cat(size=11),
            "valueAxis": axis_val_grid(prec, units),
            "legend": [o({"show": b(False)})]}


def date_hierarchy_projections():
    def lvl(level):
        return {"field": {"HierarchyLevel": {"Expression": {"Hierarchy": {"Expression": {"PropertyVariationSource": {
                    "Expression": {"SourceRef": {"Entity": ENT}}, "Name": "Variation", "Property": "order date (DateOrders)"}},
                    "Hierarchy": "Date Hierarchy"}}, "Level": level}},
                "queryRef": f"{ENT}.order date (DateOrders).Variation.Date Hierarchy.{level}",
                "nativeQueryRef": f"order date (DateOrders) {level}", "active": True}
    return [lvl("Year"), lvl("Month")]


# ---------------------------------------------------------------- IO helpers
def vpath(page, name): return os.path.join(OUT, "Report", "definition", "pages", PAGE[page], "visuals", name, "visual.json")
def load(page, name):
    with open(vpath(page, name), encoding="utf-8") as f: return json.load(f)
def save(page, vc):
    p = vpath(page, vc["name"]); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(vc, f, ensure_ascii=False, indent=2)
def new_vc(name, visual):
    return {"$schema": VC_SCHEMA, "name": name, "position": {}, "visual": visual}
def place(vc, x, y, w, h, z, tab):
    vc["position"] = {"x": round(x, 2), "y": round(y, 2), "z": z, "height": round(h, 2), "width": round(w, 2), "tabOrder": tab}


Z = {"v": 100}
def nextz():
    Z["v"] += 1
    return Z["v"]


# ---------------------------------------------------------------- header / footer
TITLES = {
    "exec": ("EXECUTIVE OVERVIEW", "END-TO-END SUPPLY CHAIN CONTROL TOWER"),
    "delivery": ("DELIVERY PERFORMANCE", "LOGISTICS PERFORMANCE CONTROL TOWER"),
    "sales": ("SALES PERFORMANCE", "SALES PERFORMANCE CONTROL TOWER"),
    "customer": ("CUSTOMER INSIGHTS", "CUSTOMER BEHAVIOUR CONTROL TOWER"),
}
FOOTERS = {
    "exec": "Source: DataCo Smart Supply Chain dataset  |  Grain: one row per order item (180,519 records, orders Jan 2015 - Jan 2018)  |  Descriptive analytics only: associations shown do not imply causation.",
    "delivery": "Delivery Risk % = share of item records with Late_delivery_risk = 1  |  Canceled and suspected-fraud records carry 0, which does not mean successful delivery  |  Oct 2017 onward has fewer records per month (dataset composition change).",
    "sales": "Item-level metrics: Average Profit per Record is not a profit margin and sales per record is not Average Order Value  |  No shipping-cost field is available  |  The discount-profit pattern is descriptive, not causal.",
    "customer": "Repeat Customer = more than one distinct order across the full dataset; One-Time Customer = exactly one  |  Customer Type is fixed per customer, so date filters do not reclassify customers.",
}
HEADER_IDS = {  # existing header visuals: (shape, textbox, image)
    "delivery": ("6208b04cda75f5427aca", "5d12d55689daf18626e6", "7449af8d3e38cb70f126"),
    "sales": ("a7c490ad21bb85236a77", "a8c680492ac8c5f34180", "28cdaae4d4de135668e6"),
    "customer": ("f76d62560631326d5821", "5d3ab87b1172664c3af5", "a8efbd0968437d456f86"),
}


def build_header(page):
    shape_id, text_id, img_id = HEADER_IDS.get(page, (vid(page + "-hdr-shape"), vid(page + "-hdr-text"), vid(page + "-hdr-img")))
    shape = new_vc(shape_id, {"visualType": "shape", "objects": {
        "shape": [o({"tileShape": s("rectangle")})], "rotation": [o({"shapeAngle": n(0)})],
        "fill": [o({"fillColor": c(NAVY), "transparency": d(0)}, SEL)],
        "outline": [o({"show": b(False)})], "glow": [o({"show": b(False)})], "shadow": [o({"show": b(False)})]},
        "visualContainerObjects": bare_container(), "drillFilterOtherVisuals": True})
    shape["howCreated"] = "InsertVisualButton"
    place(shape, 0, 0, W, HEADER_H, 0, 0)
    title, tag = TITLES[page]
    text = new_vc(text_id, {"visualType": "textbox", "objects": {"general": [o({"paragraphs": [
        {"textRuns": [{"value": title, "textStyle": {"fontWeight": "bold", "fontSize": "24pt", "color": "#ffffff"}}]},
        {"textRuns": [{"value": "Supply Chain Analytics & Performance Intelligence", "textStyle": {"fontSize": "12pt", "color": HDR_SUB}}]},
        {"textRuns": [{"value": tag, "textStyle": {"fontWeight": "bold", "fontSize": "10pt", "color": HDR_TAG}}]},
    ]})]}, "visualContainerObjects": bare_container(), "drillFilterOtherVisuals": True})
    place(text, 40, 13, 800, 88, 1, 1)
    nav = new_vc(vid(page + "-nav"), {"visualType": "pageNavigator", "objects": {
        "shape": [o({"tileShape": s("rectangleRounded"), "roundEdge": n(19)}, SEL)],
        "fill": [o({"show": b(True)}),
                 o({"fillColor": c(WHITE), "transparency": d(100)}, SEL),
                 o({"fillColor": c(WHITE), "transparency": d(86)}, {"id": "hover"}),
                 o({"fillColor": c(WHITE), "transparency": d(78)}, {"id": "press"}),
                 o({"fillColor": c(WHITE), "transparency": d(0)}, {"id": "selected"})],
        "text": [o({"fontSize": d(11), "fontColor": c(HDR_SUB), "fontFamily": s(FONT_SB), "leftMargin": d(8), "rightMargin": d(8)}, SEL),
                 o({"fontColor": c(WHITE)}, {"id": "hover"}),
                 o({"fontSize": d(11), "fontColor": c(NAVY), "fontFamily": s(FONT_B), "leftMargin": d(8), "rightMargin": d(8)}, {"id": "selected"})],
        "outline": [o({"show": b(True)}),
                    o({"lineColor": c(WHITE), "transparency": d(62), "weight": d(1)}, SEL),
                    o({"lineColor": c(WHITE), "transparency": d(40), "weight": d(1)}, {"id": "hover"}),
                    o({"lineColor": c(WHITE), "transparency": d(100), "weight": d(1)}, {"id": "selected"})],
        "layout": [o({"cellPadding": d(10)})]},
        "visualContainerObjects": bare_container(), "drillFilterOtherVisuals": True})
    nav["howCreated"] = "InsertVisualButton"
    place(nav, 800, 37, 800, 38, 2, 2)
    img = new_vc(img_id, {"visualType": "image", "objects": {"image": [o({"sourceType": s("image"), "sourceFile": {"image": {
        "name": s("Modern Logistics Truck Cutout.png"),
        "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": TRUCK}}},
        "scaling": s("Fit")}}})]}, "visualContainerObjects": bare_container(), "drillFilterOtherVisuals": True})
    place(img, 1621, 6, 267, 100, 3, 3)
    foot = new_vc(vid(page + "-footer"), {"visualType": "textbox", "objects": {"general": [o({"paragraphs": [
        {"textRuns": [{"value": FOOTERS[page], "textStyle": {"fontSize": "9pt", "color": INK2}}]}]})]},
        "visualContainerObjects": bare_container(), "drillFilterOtherVisuals": True})
    place(foot, M, FOOT_Y, CW, FOOT_H, 4, 999)
    for vc in (shape, text, nav, img, foot):
        save(page, vc)


# ---------------------------------------------------------------- slicers
SLICER_TITLE = {"Market": "Market", "Customer Segment": "Customer Segment", "Shipping Mode": "Shipping Mode",
                "Order Region": "Order Region", "date": "Order Date"}
SYNC = {"Market", "Customer Segment", "Shipping Mode", "date"}   # Order Region stays page-local


def slicer_key(vc):
    pj = vc["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]
    return "date" if "HierarchyLevel" in pj else pj["Column"]["Property"]


def style_slicer(page, name, x, w, tab):
    vc = load(page, name)
    key = slicer_key(vc)
    v = vc["visual"]
    v["visualContainerObjects"] = {
        "title": [o({"show": b(True), "text": s(SLICER_TITLE[key]), "fontSize": d(11), "bold": b(True),
                     "fontColor": c(INK2), "fontFamily": s(FONT)})],
        "subTitle": [o({"show": b(False)})],
        "background": [o({"show": b(True), "color": c(WHITE), "transparency": d(0)})],
        "border": [o({"show": b(True), "color": c(BORDER), "radius": d(12), "width": d(1)})],
        "dropShadow": [o({"show": b(True), "color": c(SHADOW), "position": s("Outer"), "preset": s("Custom"),
                          "shadowSpread": d(0), "shadowBlur": d(14), "angle": d(90), "shadowDistance": d(3), "transparency": d(91)})],
        "padding": [o({"top": d(8), "bottom": d(8), "left": d(14), "right": d(14)})],
        "visualHeader": [o({"show": b(False)})],
    }
    if key in SYNC:
        v["syncGroup"] = {"groupName": SLICER_TITLE[key], "fieldChanges": True, "filterChanges": True}
    else:
        v.pop("syncGroup", None)
    place(vc, x, SLICER_Y, w, SLICER_H, nextz(), tab)
    save(page, vc)
    return key


# ---------------------------------------------------------------- KPI cards
def kpi(page, name, measure, x, y, w, h, accent, tab, units=1, prec=None):
    try:
        vc = load(page, name)
        q = vc["visual"].get("query")
    except FileNotFoundError:
        vc, q = new_vc(name, {"visualType": "cardVisual"}), None
    proj = PM(measure)
    vc["visual"]["query"] = {"queryState": {"Data": {"projections": [proj]}}}
    val = {"fontSize": d(30), "fontColor": c(NAVY), "bold": b(True), "fontFamily": s(FONT), "labelDisplayUnits": d(units)}
    if prec is not None: val["labelPrecision"] = n(prec)
    vc["visual"]["objects"] = {
        "value": [o(val, SEL)],
        "label": [o({"show": b(True), "fontSize": d(12), "fontColor": c(INK2), "fontFamily": s(FONT_SB), "position": s("aboveValue")}, SEL)],
        "accentBar": [o({"show": b(True), "color": c(accent), "position": s("Left"), "width": d(6)}, SEL)],
        "outline": [o({"show": b(False)}, SEL)],
        "shapeCustomRectangle": [o({"tileShape": s("rectangleRoundedByPixel"), "rectangleRoundedCurve": d(12)}, SEL)],
        "fillCustom": [o({"fillColor": c(WHITE), "transparency": d(0)}, SEL)],
        "shadowCustom": [o({"show": b(False)}, SEL)],
        "padding": [o({"paddingIndividual": b(True), "topMargin": d(14), "bottomMargin": d(12), "leftMargin": d(24), "rightMargin": d(16)}, SEL)],
    }
    cont = container(header=False)
    cont["padding"] = [o({"top": d(0), "bottom": d(0), "left": d(0), "right": d(0)})]
    cont["title"] = [o({"show": b(False)})]
    vc["visual"]["visualContainerObjects"] = cont
    vc["visual"]["drillFilterOtherVisuals"] = True
    place(vc, x, y, w, h, nextz(), tab)
    save(page, vc)


# ---------------------------------------------------------------- charts
def chart(page, name, visual_type, query_state, sort_def, objects, title, subtitle, alt, x, y, w, h, tab, keep_filters=True):
    try:
        vc = load(page, name)
    except FileNotFoundError:
        vc = new_vc(name, {})
    v = {"visualType": visual_type, "query": {"queryState": query_state}}
    if sort_def: v["query"]["sortDefinition"] = sort_def
    v["objects"] = objects
    if visual_type != "tableEx":  # fixed 1920x1080 canvas: responsive mode only shrinks labels (e.g. multi-series charts)
        v["objects"]["general"] = [o({"responsive": b(False)})]
    v["visualContainerObjects"] = container(title, subtitle, alt)
    if visual_type == "tableEx":  # hides the in-visual "Filter (n)" action button
        v["visualContainerObjects"]["actionButtonSection"] = [o({"show": b(False)})]
    v["drillFilterOtherVisuals"] = True
    vc["visual"] = v
    if not keep_filters:
        vc.pop("filterConfig", None)
    place(vc, x, y, w, h, nextz(), tab)
    save(page, vc)


def q(category=None, y=None, series=None, tooltips=None, values=None):
    qs = {}
    if category: qs["Category"] = {"projections": category}
    if series: qs["Series"] = {"projections": series}
    if y: qs["Y"] = {"projections": y}
    if values: qs["Values"] = {"projections": values}
    if tooltips: qs["Tooltips"] = {"projections": tooltips}
    return qs


# ================================================================ BUILD
if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(BASE, OUT)
defn = os.path.join(OUT, "Report", "definition")

# remove the throw-away page navigator created while learning the JSON format
for p in PAGE.values():
    vdir = os.path.join(defn, "pages", p, "visuals")
    for name in os.listdir(vdir):
        with open(os.path.join(vdir, name, "visual.json"), encoding="utf-8") as f:
            vtype = json.load(f)["visual"]["visualType"]
        if vtype == "pageNavigator":
            shutil.rmtree(os.path.join(vdir, name))

# ---------------- page backgrounds + report settings
for key, pid in PAGE.items():
    pj = os.path.join(defn, "pages", pid, "page.json")
    with open(pj, encoding="utf-8") as f: page = json.load(f)
    objs = page.get("objects", {})
    objs["background"] = [o({"color": c(PAGE_BG), "transparency": d(0)})]
    objs["outspace"] = [o({"color": c(PAGE_BG), "transparency": d(0)})]
    page["objects"] = objs
    page["displayOption"] = "FitToPage"; page["width"] = W; page["height"] = H
    with open(pj, "w", encoding="utf-8") as f: json.dump(page, f, ensure_ascii=False, indent=2)

with open(os.path.join(defn, "pages", "pages.json"), encoding="utf-8") as f: pages = json.load(f)
pages["pageOrder"] = [PAGE[k] for k in ("exec", "delivery", "sales", "customer")]
pages["activePageName"] = PAGE["exec"]
with open(os.path.join(defn, "pages", "pages.json"), "w", encoding="utf-8") as f: json.dump(pages, f, ensure_ascii=False, indent=2)

with open(os.path.join(defn, "report.json"), encoding="utf-8") as f: report = json.load(f)
for pkg in report["resourcePackages"]:
    if pkg["type"] == "RegisteredResources":
        pkg["items"] = [it for it in pkg["items"] if it["name"] not in DUP_TRUCKS]
# cross-filter (not cross-highlight) by default: clearer for percentage and average measures
report.setdefault("settings", {})["defaultFilterActionIsDataFilter"] = True
with open(os.path.join(defn, "report.json"), "w", encoding="utf-8") as f: json.dump(report, f, ensure_ascii=False, indent=2)
for dup in DUP_TRUCKS:
    os.remove(os.path.join(OUT, "Report", "StaticResources", "RegisteredResources", dup))

# ---------------- headers + footers
for pg in PAGE:
    build_header(pg)

# ================= EXECUTIVE OVERVIEW
KPI_EXEC_Y, KPI_EXEC_H = 128, 120
EX_CH_Y = KPI_EXEC_Y + KPI_EXEC_H + G            # 264
EX_ROW_H = (CH_BOTTOM - EX_CH_Y - G) / 2           # 380
exec_cards = [("c73d2f1f2b6de19fcec8", "Total Records", BLUE, 1, None),
              ("b3e0952643db111a8e6b", "Unique Orders", BLUE, 1, None),
              ("5f3f29ed31e59e885a66", "Unique Customers", BLUE, 1, None),
              ("d65a2261985ca63fed5c", "Total Sales", BLUE, 1000000, 2),
              ("82ccfe96d0fd04699f13", "Delivery Risk %", RISK, 1, None),
              ("ec8be084a92a0715f757", "Average Shipping Delay", RISK, 1, None)]
for k, ((x, w), (name, meas, acc, units, prec)) in enumerate(zip(cols(6), exec_cards)):
    kpi("exec", name, meas, x, KPI_EXEC_Y, w, KPI_EXEC_H, acc, 10 + k, units, prec)
(c1x, c1w), (c2x, c2w) = cols(2)
r1, r2 = EX_CH_Y, EX_CH_Y + EX_ROW_H + G
chart("exec", vid("exec-risk-mode"), "clusteredBarChart",
      q(category=[PC("Shipping Mode")], y=[PM("Delivery Risk %")], tooltips=[PM("Late Risk Records"), PM("Total Records")]),
      sort(M_("Delivery Risk %")), bar_like(RISK),
      "Delivery Risk by Shipping Mode", "Share of order-item records flagged as late-delivery risk, highest first",
      "Bar chart of Delivery Risk % by shipping mode", c1x, r1, c1w, EX_ROW_H, 20)
chart("exec", vid("exec-risk-trend"), "lineChart",
      q(category=date_hierarchy_projections(), y=[PM("Delivery Risk %")], tooltips=[PM("Total Records"), PM("Late Risk Records")]),
      None, line_like(RISK, "Delivery Risk %", prec=0),
      "Monthly Delivery Risk Trend", "Delivery Risk % by order month (chronological)  |  fewer records per month from Oct 2017",
      "Line chart of monthly Delivery Risk % from January 2015 to January 2018", c2x, r1, c2w, EX_ROW_H, 21)
chart("exec", vid("exec-sales-segment"), "clusteredColumnChart",
      q(category=[PC("Customer Segment")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Sales by Customer Segment", "Total sales (USD) by customer segment  |  hover for average sales per record",
      "Column chart of total sales by customer segment", c1x, r2, c1w, EX_ROW_H, 22)
chart("exec", vid("exec-sales-market"), "clusteredBarChart",
      q(category=[PC("Market")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Sales by Market", "Total sales (USD) by market, highest first",
      "Bar chart of total sales by market", c2x, r2, c2w, EX_ROW_H, 23)

# ================= DELIVERY PERFORMANCE
four = cols(4)
for k, name in enumerate(["7a57001898a90f8195a2", "369621a15554ed021316", "948a923f4267ffb04c9c", "5dafc1b22d3a34a92b34"]):
    style_slicer("delivery", name, four[k][0], four[k][1], 4 + k)
for k, (name, meas, acc) in enumerate([("a51fd6c55d94b969d4f2", "Total Records", BLUE), ("3e9f52905ab97a7eac3d", "Unique Orders", BLUE),
                                        ("8f009239fa94c1ecc535", "Delivery Risk %", RISK), ("bcf4d574846b2ab2fd2f", "Average Shipping Delay", RISK)]):
    kpi("delivery", name, meas, four[k][0], KPI_Y, four[k][1], KPI_H, acc, 10 + k)
A_X, A_W, B_X, B_W = M, 600, M + 600 + G, 704
C_X, C_W = B_X + B_W + G, W - M - (B_X + B_W + G)
chart("delivery", "790a47dd804e2ead7d95", "clusteredBarChart",
      q(category=[PC("Shipping Mode")], y=[PM("Delivery Risk %")], tooltips=[PM("Late Risk Records"), PM("Total Records")]),
      sort(M_("Delivery Risk %")), bar_like(RISK),
      "Delivery Risk by Shipping Mode", "Share of item records flagged late-delivery risk  |  hover for risk-record counts",
      "Bar chart of Delivery Risk % by shipping mode", A_X, CH_Y, A_W, ROW_H, 20)
chart("delivery", "f6488662fb128146d3cc", "lineChart",
      q(category=date_hierarchy_projections(), y=[PM("Delivery Risk %")], tooltips=[PM("Total Records"), PM("Late Risk Records")]),
      None, line_like(RISK, "Delivery Risk %", prec=0),
      "Delivery Risk Trend Over Time", "Monthly Delivery Risk %  |  Oct 2017 onward has fewer records per month",
      "Line chart of monthly Delivery Risk %", B_X, CH_Y, B_W, ROW_H, 21)
donut = {"dataPoint": [o({"fill": c(col)}, scope("Delivery Status", val)) for val, col in STATUS_COLORS],
         "labels": [o({"show": b(True), "labelStyle": s("Percent of total"), "fontSize": d(12), "color": c(INK), "fontFamily": s(FONT)})],
         "legend": [o({"show": b(True), "position": s("RightCenter"), "fontSize": d(12), "labelColor": c(INK), "fontFamily": s(FONT), "showTitle": b(False)})],
         "slices": [o({"innerRadiusRatio": d(62)})],
         "centerValue": [o({"show": b(False)})]}
chart("delivery", "a7a37355bf1bbe1e7ed3", "donutChart",
      q(category=[PC("Delivery Status")], y=[PM("Total Records")]),
      sort(M_("Total Records")), donut,
      "Delivery Status Distribution", "Share of item records by delivery status",
      "Donut chart of item records by delivery status", A_X, ROW2_Y, A_W, ROW_H, 22)
chart("delivery", "9ef605b41761af84abc2", "clusteredColumnChart",
      q(category=[PC("Shipping Mode")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Total Sales by Shipping Mode", "Total sales (USD)  |  hover for average sales per record",
      "Column chart of total sales by shipping mode", B_X, ROW2_Y, B_W, ROW_H, 23)
chart("delivery", "21107738def516e9853e", "clusteredBarChart",
      q(category=[PC("Order Region")], y=[PM("Delivery Risk %")], tooltips=[PM("Late Risk Records"), PM("Total Records")]),
      sort(M_("Delivery Risk %"), default=False), bar_like(RISK, cat_size=11),
      "Delivery Risk by Region", "Delivery Risk % by order region, highest first  |  hover for volume",
      "Bar chart of Delivery Risk % for all 23 order regions", C_X, CH_Y, C_W, CH_BOTTOM - CH_Y, 24)

# ================= SALES PERFORMANCE
for k, name in enumerate(["ea42c6af740648ead902", "ece439528202f9d8f3d8", "1571537ec05bae64c461", "ea630d5fe0e8069c4dca"]):
    style_slicer("sales", name, four[k][0], four[k][1], 4 + k)
three = cols(3)
for k, (name, meas, units, prec) in enumerate([("34a656c766868e0b4929", "Total Sales", 1000000, 2),
                                                ("b4eb76f49465098d98ed", "Average Profit per Record", 1, None),
                                                ("49b802658e3fc6d5194e", "Average Discount Rate", 1, None)]):
    kpi("sales", name, meas, three[k][0], KPI_Y, three[k][1], KPI_H, BLUE, 10 + k, units, prec)
chart("sales", "b8de7e1eefc7f97c7259", "clusteredColumnChart",
      q(category=[PC("Shipping Mode")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Sales by Shipping Mode", "Total sales (USD) by shipping mode  |  hover for average sales per record",
      "Column chart of total sales by shipping mode", c1x, CH_Y, c1w, ROW_H, 20)
chart("sales", "4dedaa180aa2d51b75bb", "clusteredColumnChart",
      q(category=[PC("Customer Segment")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Sales by Customer Segment", "Total sales (USD) by customer segment  |  hover for average sales per record",
      "Column chart of total sales by customer segment", c2x, CH_Y, c2w, ROW_H, 21)
chart("sales", "198941128c1db3709134", "clusteredBarChart",
      q(category=[PC("Market")], y=[PM("Total Sales")], tooltips=[PM("Average Sales per Record"), PM("Total Records")]),
      sort(M_("Total Sales")), bar_like(BLUE, units=1000000, prec=2),
      "Sales by Market", "Total sales (USD) by market, highest first",
      "Bar chart of total sales by market", c1x, ROW2_Y, c1w, ROW_H, 22)
chart("sales", "ae4a01d4b7d2800a302e", "lineChart",
      q(category=[PC("Order Item Discount Rate", fmt="0%")], y=[PM("Average Profit per Record")], tooltips=[PM("Total Records")]),
      sort(C_("Order Item Discount Rate"), desc=False), line_like(BLUE, "Average Profit per Record", prec=0),
      "Average Profit by Discount Rate", "Average profit per record (USD) at each item discount rate  |  descriptive association, not causation",
      "Line chart of average profit per record across item discount rates from 0% to 25%", c2x, ROW2_Y, c2w, ROW_H, 23)

# ================= CUSTOMER INSIGHTS
for k, name in enumerate(["7f9333ba08b2d0abbe6e", "8561757fe1b83c8c96d8", "f32942d9345ccf79bb4e", "cb1f3a033eee1a30dc63"]):
    style_slicer("customer", name, four[k][0], four[k][1], 4 + k)
for k, (meas, acc) in enumerate([("Unique Customers", BLUE), ("Repeat Customers", BLUE), ("One-Time Customers", ORANGE), ("Repeat Customer %", BLUE)]):
    kpi("customer", vid("cust-kpi-" + meas), meas, four[k][0], KPI_Y, four[k][1], KPI_H, acc, 10 + k)
D_W = 1120
chart("customer", vid("cust-type-dist"), "clusteredColumnChart",  # columns: two-series bars cap label size to bar thickness
      q(category=[PC("Customer Segment")], series=[PC("Customer Type")], y=[PM("Unique Customers")],
        tooltips=[PM("Repeat Customer %")]),
      sort(M_("Unique Customers")),
      bar_like(units=1, point_colors=[("Customer Type", v, col) for v, col in CTYPE_COLORS], legend=True),
      "Customer Type Distribution", "Unique customers by segment and type  |  Repeat = more than one distinct order",
      "Clustered column chart of repeat and one-time customers in each customer segment", M, CH_Y, D_W, ROW_H, 20, keep_filters=False)
chart("customer", vid("cust-sales-type"), "clusteredBarChart",
      q(category=[PC("Customer Type")], y=[PM("Total Sales")], tooltips=[PM("Unique Customers"), PM("Unique Orders")]),
      sort(M_("Total Sales")),
      bar_like(units=1000000, prec=2, point_colors=[("Customer Type", v, col) for v, col in CTYPE_COLORS]),
      "Total Sales by Customer Type", "Total sales (USD) generated by repeat vs one-time customers",
      "Bar chart of total sales for repeat and one-time customers", M + D_W + G, CH_Y, CW - D_W - G, ROW_H, 21, keep_filters=False)
tbl_cols = ["Customer Segment", "Unique Customers", "Repeat Customers", "One-Time Customers", "Repeat Customer %", "Total Sales"]
tbl_objects = {
    "columnHeaders": [o({"fontColor": c(NAVY), "backColor": c("#EEF2F7"), "fontSize": d(12), "bold": b(True), "fontFamily": s(FONT), "wordWrap": b(True)})],
    "values": [o({"fontColorPrimary": c(INK), "backColorPrimary": c(WHITE), "fontColorSecondary": c(INK), "backColorSecondary": c("#F8FAFC"), "fontSize": d(12), "fontFamily": s(FONT)})],
    "total": [o({"totals": b(True), "fontColor": c(NAVY), "backColor": c("#EEF2F7"), "fontSize": d(12), "bold": b(True), "fontFamily": s(FONT)})],
    "grid": [o({"gridHorizontal": b(True), "gridHorizontalColor": c(GRID), "gridHorizontalWeight": d(1), "gridVertical": b(False), "rowPadding": d(8), "outlineColor": c(BORDER)})],
    "columnWidth": [o({"value": d(w)}, {"metadata": f"{ENT}.{col}"}) for col, w in zip(tbl_cols, [370, 284, 284, 284, 284, 284])],
    # numeric columns right-aligned (header too); sales in $M so totals never depend on the viewer's digit grouping
    "columnFormatting": [o({"alignment": s("Right"), "styleHeader": b(True), "styleValues": b(True), "styleTotal": b(True)},
                           {"metadata": f"{ENT}.{col}"}) for col in tbl_cols[1:5]]
                        + [o({"alignment": s("Right"), "styleHeader": b(True), "styleValues": b(True), "styleTotal": b(True),
                              "labelDisplayUnits": d(1000000), "labelPrecision": n(2)}, {"metadata": f"{ENT}.Total Sales"})],
}
chart("customer", vid("cust-table"), "tableEx",
      q(values=[P(C_("Customer Segment"), "Customer Segment")] + [PM(m) for m in tbl_cols[1:]]),
      sort(M_("Unique Customers")), tbl_objects,
      "Customer Summary by Segment", "Unique, repeat and one-time customers with total sales (USD) by segment",
      "Table of customer counts, repeat customer share and total sales by customer segment", M, ROW2_Y, CW, ROW_H, 22, keep_filters=False)

# ================================================================ checks
def rect(vc):
    p = vc["position"]; return p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]
problems, inventory = [], {}
for key, pid in PAGE.items():
    vdir = os.path.join(defn, "pages", pid, "visuals")
    vcs = []
    for name in sorted(os.listdir(vdir)):
        with open(os.path.join(vdir, name, "visual.json"), encoding="utf-8") as f: vc = json.load(f)
        assert vc["name"] == name, (name, vc["name"])
        x0, y0, x1, y1 = rect(vc)
        if x0 < 0 or y0 < 0 or x1 > W + 0.01 or y1 > H + 0.01: problems.append(f"{key}: {name} outside canvas {rect(vc)}")
        vcs.append(vc)
    inventory[key] = [(v["visual"]["visualType"], v["name"]) for v in vcs]
    body = [v for v in vcs if not (v["visual"]["visualType"] in ("shape", "textbox", "image", "pageNavigator") and rect(v)[3] <= HEADER_H)]
    for i in range(len(body)):
        for j in range(i + 1, len(body)):
            a, bb = rect(body[i]), rect(body[j])
            if a[0] < bb[2] - 0.01 and bb[0] < a[2] - 0.01 and a[1] < bb[3] - 0.01 and bb[1] < a[3] - 0.01:
                problems.append(f"{key}: overlap {body[i]['name']} x {body[j]['name']}")
for k, v in inventory.items():
    print(k, len(v), sorted(t for t, _ in v))
if problems:
    print("\n".join(problems)); sys.exit("LAYOUT CHECK FAILED")
print("layout check: OK (no overlaps, all inside 1920x1080)")

# ================================================================ pack .pbix
src_pbix = sys.argv[4] if len(sys.argv) > 4 else None
with zipfile.ZipFile(src_pbix) as zin:
    entries = [(i.filename, i.compress_type) for i in zin.infolist()]
    blobs = {i.filename: zin.read(i.filename) for i in zin.infolist() if not i.filename.startswith("Report/")}
ct = blobs["[Content_Types].xml"].decode("utf-8-sig")
assert '<Override PartName="/SecurityBindings" ContentType="" />' in ct, ct
ct = ct.replace('<Override PartName="/SecurityBindings" ContentType="" />', "")
blobs["[Content_Types].xml"] = ("\ufeff" + ct).encode("utf-8")
report_files = []
for root, _, files in os.walk(os.path.join(OUT, "Report")):
    for fn in files:
        full = os.path.join(root, fn)
        report_files.append((os.path.relpath(full, OUT).replace(os.sep, "/"), full))
os.makedirs(os.path.dirname(PBIX_OUT), exist_ok=True)
with zipfile.ZipFile(PBIX_OUT, "w") as zout:
    written = set()
    for name, ctype in entries:
        if name == "SecurityBindings" or name.startswith("Report/"):
            continue
        zout.writestr(zipfile.ZipInfo(name, date_time=(2026, 12, 10, 0, 0, 0)), blobs[name],
                      compress_type=zipfile.ZIP_STORED if ctype == 0 else zipfile.ZIP_DEFLATED)
        written.add(name)
    for arc, full in sorted(report_files):
        with open(full, "rb") as f: data = f.read()
        zout.writestr(zipfile.ZipInfo(arc, date_time=(2026, 12, 10, 0, 0, 0)), data, compress_type=zipfile.ZIP_DEFLATED)
print("packed", PBIX_OUT, os.path.getsize(PBIX_OUT), "bytes")
