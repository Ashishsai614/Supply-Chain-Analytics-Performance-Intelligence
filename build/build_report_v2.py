"""
Premium redesign (v2) of the Supply Chain Analytics & Performance Intelligence report (PBIR inside a .pbix).

Usage: python -I build_report_v2.py <extracted_saved_final_dir> <out_dir> <out_pbix> <saved_final_pbix>

Keeps every existing chart's fields, sorting and filters; changes layout and formatting; converts the categorical
slicers to pill (button) slicers; adds the Executive hero, KPI icons and animated micro-visuals (DAX SVG measures),
leader highlighting, insight subtitles, a report-page tooltip and Clear-filters buttons.
"""
import hashlib, json, os, shutil, sys, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from premium_graphics import CALLOUTS, CARD_W as CO_W, CARD_H as CO_H, TRUCK, HERO_Y0, HERO_Y1, LEADER_BOX  # noqa: E402

BASE, OUT, PBIX_OUT, SRC_PBIX = sys.argv[1:5]
ENT = "DataCoSupplyChainDataset_cleaned"
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
PG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
PAGE = {"exec": "c2226e625796acdf30ef", "delivery": "f329ca38c5f57a597119", "sales": "9b3dd6a3b4930c9e65f6", "customer": "b345800fb00e08d080ab"}
TRUCK_RES = "Modern_Logistics_Truck_Cutout9002310336798048.png"

# ---------------------------------------------------------------- tokens
NAVY, INK, INK2, INK3 = "#142D4E", "#1E2B3A", "#5A6B7F", "#8A97A8"
BORDER, GRID, PAGE_BG, WHITE, SOFT = "#DCE3EC", "#E6EBF1", "#F1F4F8", "#FFFFFF", "#EEF2F7"
BLUE, RISK, ORANGE, TEAL, VIOLET = "#2563B8", "#C8553D", "#D07A2C", "#2A9D8F", "#7B61C9"
HDR_SUB, HDR_TAG, SHADOW = "#D6E4F7", "#8DB9F2", "#0B1F3A"
FONT = "'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
FONT_SB = "'Segoe UI Semibold', wf_segoe-ui_semibold, helvetica, arial, sans-serif"
FONT_B = "'Segoe UI Bold', wf_segoe-ui_bold, helvetica, arial, sans-serif"
W, H, M, G = 1920, 1080, 32, 16
CW = W - 2 * M

# ---------------------------------------------------------------- PBIR helpers
def L(v): return {"expr": {"Literal": {"Value": v}}}
def b(v): return L("true" if v else "false")
def d(v): return L(f"{v}D")
def n(v): return L(f"{int(v)}L")
def s(v): return L("'" + v.replace("'", "''") + "'")
def c(h): return {"solid": {"color": s(h)}}
def o(props, sel=None):
    r = {"properties": props}
    if sel is not None: r["selector"] = sel
    return r
SEL = {"id": "default"}
def ID(x): return {"id": x}
def M_(m): return {"Measure": {"Expression": {"SourceRef": {"Entity": ENT}}, "Property": m}}
def C_(col): return {"Column": {"Expression": {"SourceRef": {"Entity": ENT}}, "Property": col}}
def mexpr(m): return {"expr": M_(m)}
def cm(m): return {"solid": {"color": {"expr": M_(m)}}}          # colour from a measure (field-value conditional formatting)
def P(field, name, active=None, fmt=None, display=None):
    p = {"field": field, "queryRef": f"{ENT}.{name}", "nativeQueryRef": name}
    if active is not None: p["active"] = active
    if fmt: p["format"] = fmt
    if display: p["displayName"] = display
    return p
def PM(m, **k): return P(M_(m), m, **k)
def PC(col, **k): return P(C_(col), col, **k)
def vid(key): return hashlib.md5(("scapi2-" + key).encode()).hexdigest()[:20]
WILD = {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}

def vpath(page, name): return os.path.join(OUT, "Report", "definition", "pages", PAGE.get(page, page), "visuals", name, "visual.json")
def load(page, name):
    with open(vpath(page, name), encoding="utf-8") as f: return json.load(f)
def save(page, vc):
    p = vpath(page, vc["name"]); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(vc, f, ensure_ascii=False, indent=2)
def new_vc(name, visual): return {"$schema": VC, "name": name, "position": {}, "visual": visual}
Z = {"v": 100}
def place(vc, x, y, w, h, tab, z=None):
    if z is None: Z["v"] += 1; z = Z["v"]
    elif z > Z["v"]: Z["v"] = z
    vc["position"] = {"x": round(x, 2), "y": round(y, 2), "z": z, "height": round(h, 2), "width": round(w, 2), "tabOrder": tab}

def bare():
    return {"background": [o({"show": b(False)})], "border": [o({"show": b(False)})], "dropShadow": [o({"show": b(False)})],
            "title": [o({"show": b(False)})], "subTitle": [o({"show": b(False)})], "visualHeader": [o({"show": b(False)})],
            "padding": [o({"top": d(0), "bottom": d(0), "left": d(0), "right": d(0)})]}

def card_frame(radius=14, pad=(14, 12, 18, 18), fill=WHITE, header=True):
    v = {"background": [o({"show": b(True), "color": c(fill), "transparency": d(0)})],
         "border": [o({"show": b(True), "color": c(BORDER), "radius": d(radius), "width": d(1)})],
         "dropShadow": [o({"show": b(True), "color": c(SHADOW), "position": s("Outer"), "preset": s("Custom"), "shadowSpread": d(0),
                           "shadowBlur": d(18), "angle": d(90), "shadowDistance": d(4), "transparency": d(92)})],
         "padding": [o({"top": d(pad[0]), "bottom": d(pad[1]), "left": d(pad[2]), "right": d(pad[3])})]}
    if not header: v["visualHeader"] = [o({"show": b(False)})]
    return v

# ---------------------------------------------------------------- reusable components
def image_from_measure(page, key, measure, x, y, w, h, tab, z=None, alt=None):
    vc = new_vc(vid(f"{page}-{key}"), {"visualType": "image", "objects": {"image": [o({"sourceType": s("imageData"), "sourceField": mexpr(measure)})]},
                                       "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    if alt: vc["visual"]["visualContainerObjects"]["general"] = [o({"altText": s(alt)})]
    place(vc, x, y, w, h, tab, z); save(page, vc)

def truck(page, key, x, y, w, h, tab, z=None):
    vc = new_vc(vid(f"{page}-{key}"), {"visualType": "image", "objects": {"image": [o({"sourceType": s("image"), "sourceFile": {"image": {
        "name": s("Modern Logistics Truck Cutout.png"),
        "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": TRUCK_RES}}},
        "scaling": s("Fit")}}})]}, "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    vc["visual"]["visualContainerObjects"]["general"] = [o({"altText": s("Logistics truck illustration")})]
    place(vc, x, y, w, h, tab, z); save(page, vc)

def textbox(page, key, paragraphs, x, y, w, h, tab, z=None, hidden=False):
    vc = new_vc(vid(f"{page}-{key}"), {"visualType": "textbox", "objects": {"general": [o({"paragraphs": paragraphs})]},
                                       "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    if hidden: vc["isHidden"] = True
    place(vc, x, y, w, h, tab, z); save(page, vc)

def run(text, size, color, bold=False):
    st = {"fontSize": f"{size}pt", "color": color}
    if bold: st["fontWeight"] = "bold"
    return {"value": text, "textStyle": st}

def panel(page, key, x, y, w, h, z, fill=WHITE, radius=16, shadow=True, hidden=False):
    """Background surface (shape) behind grouped controls."""
    vc = new_vc(vid(f"{page}-{key}"), {"visualType": "shape", "objects": {
        "shape": [o({"tileShape": s("rectangleRoundedByPixel"), "rectangleRoundedCurve": d(radius)})], "rotation": [o({"shapeAngle": n(0)})],
        "fill": [o({"fillColor": c(fill), "transparency": d(0)}, SEL)],
        "outline": [o({"show": b(True), "lineColor": c(BORDER), "weight": d(1), "transparency": d(0)}, SEL)],
        "glow": [o({"show": b(False)})], "shadow": [o({"show": b(shadow), "color": c(SHADOW), "transparency": d(92), "shadowBlur": d(18), "shadowDistance": d(4), "angle": d(90)})]},
        "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    vc["howCreated"] = "InsertVisualButton"
    if hidden: vc["isHidden"] = True
    place(vc, x, y, w, h, 900, z); save(page, vc)

# ---------------------------------------------------------------- header + footer (all pages)
TITLES = {"exec": ("EXECUTIVE OVERVIEW", "END-TO-END SUPPLY CHAIN CONTROL TOWER"),
          "delivery": ("DELIVERY PERFORMANCE", "LOGISTICS PERFORMANCE CONTROL TOWER"),
          "sales": ("SALES PERFORMANCE", "SALES PERFORMANCE CONTROL TOWER"),
          "customer": ("CUSTOMER INSIGHTS", "CUSTOMER BEHAVIOUR CONTROL TOWER")}
FOOTERS = {
    "exec": "Source: DataCo Smart Supply Chain dataset  |  Grain: one row per order item (180,519 records, orders Jan 2015 - Jan 2018)  |  Descriptive analytics only: associations shown do not imply causation.",
    "delivery": "Delivery Risk % = share of item records with Late_delivery_risk = 1  |  Canceled and suspected-fraud records carry 0, which does not mean successful delivery  |  Oct 2017 onward has fewer records per month (dataset composition change).",
    "sales": "Item-level metrics: Average Profit per Record is not a profit margin and sales per record is not Average Order Value  |  No shipping-cost field is available  |  The discount-profit pattern is descriptive, not causal  |  Sparklines are monthly; Oct 2017 onward has fewer records per month.",
    "customer": "Repeat Customer = more than one distinct order across the full dataset; One-Time Customer = exactly one  |  Customer Type is fixed per customer, so date filters do not reclassify customers  |  Sparklines are monthly; Oct 2017 onward has fewer records per month."}
HEADER_IDS = {"delivery": ("6208b04cda75f5427aca", "5d12d55689daf18626e6", "7449af8d3e38cb70f126"),
              "sales": ("a7c490ad21bb85236a77", "a8c680492ac8c5f34180", "28cdaae4d4de135668e6"),
              "customer": ("f76d62560631326d5821", "5d3ab87b1172664c3af5", "a8efbd0968437d456f86")}

def header(page):
    shape_id, text_id, img_id = HEADER_IDS.get(page, (vid(page + "-hdr-shape"), vid(page + "-hdr-text"), vid(page + "-hdr-img")))
    sh = new_vc(shape_id, {"visualType": "shape", "objects": {"shape": [o({"tileShape": s("rectangle")})], "rotation": [o({"shapeAngle": n(0)})],
        "fill": [o({"fillColor": c(NAVY), "transparency": d(0)}, SEL)], "outline": [o({"show": b(False)})], "glow": [o({"show": b(False)})],
        "shadow": [o({"show": b(False)})]}, "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    sh["howCreated"] = "InsertVisualButton"; place(sh, 0, 0, W, 112, 0, 0); save(page, sh)
    image_from_measure(page, "hdr-bg", "SVG Header BG", 0, 0, W, 112, 1, z=1)
    title, tag = TITLES[page]
    tb = new_vc(text_id, {"visualType": "textbox", "objects": {"general": [o({"paragraphs": [
        {"textRuns": [run(tag, 9.5, HDR_TAG, True)]},
        {"textRuns": [run(title, 25, "#FFFFFF", True)]},
        {"textRuns": [run("Supply Chain Analytics & Performance Intelligence", 11.5, HDR_SUB)]}]})]},
        "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    place(tb, 40, 12, 760, 90, 2, 2); save(page, tb)
    nav = new_vc(vid(page + "-nav"), {"visualType": "pageNavigator", "objects": {
        "shape": [o({"tileShape": s("pill")}, SEL)],
        "fill": [o({"show": b(True)}), o({"fillColor": c(WHITE), "transparency": d(100)}, SEL), o({"fillColor": c(WHITE), "transparency": d(86)}, ID("hover")),
                 o({"fillColor": c(WHITE), "transparency": d(78)}, ID("press")), o({"fillColor": c(WHITE), "transparency": d(0)}, ID("selected"))],
        "text": [o({"fontSize": d(11), "fontColor": c(HDR_SUB), "fontFamily": s(FONT_SB), "leftMargin": d(8), "rightMargin": d(8)}, SEL),
                 o({"fontColor": c(WHITE)}, ID("hover")),
                 o({"fontSize": d(11), "fontColor": c(NAVY), "fontFamily": s(FONT_B), "leftMargin": d(8), "rightMargin": d(8)}, ID("selected"))],
        "outline": [o({"show": b(True)}), o({"lineColor": c(WHITE), "transparency": d(62), "weight": d(1)}, SEL),
                    o({"lineColor": c(WHITE), "transparency": d(40), "weight": d(1)}, ID("hover")), o({"transparency": d(100)}, ID("selected"))],
        "layout": [o({"cellPadding": d(10)})]}, "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    nav["howCreated"] = "InsertVisualButton"; place(nav, 800, 37, 800, 38, 3, 3); save(page, nav)
    truck(page, "hdr-truck", 1621, 6, 267, 100, 4, z=4)
    textbox(page, "footer", [{"textRuns": [run(FOOTERS[page], 9, INK2)]}], M, 1048, CW, 24, 999, z=5)
    return img_id

def action_button(page, key, x, y, w, h, tab, text, link, alt, fill=SOFT, hover="#E1E8F2", press="#D3DDEB", fg=NAVY,
                  outline=True, z=None, hidden=False, size=11):
    vl = {"show": b(True), "type": s(link["type"])}
    if "bookmark" in link: vl["bookmark"] = s(link["bookmark"])
    vc = new_vc(vid(page + "-" + key), {"visualType": "actionButton", "objects": {
        "shape": [o({"tileShape": s("pill")}, SEL)],
        "fill": [o({"show": b(True)}), o({"fillColor": c(fill), "transparency": d(0)}, SEL), o({"fillColor": c(hover), "transparency": d(0)}, ID("hover")),
                 o({"fillColor": c(press), "transparency": d(0)}, ID("selected"))],
        "outline": [o({"show": b(outline)}), o({"lineColor": c(BORDER), "weight": d(1), "transparency": d(0)}, SEL)],
        "text": [o({"show": b(True)}), o({"text": s(text), "fontSize": d(size), "fontColor": c(fg), "fontFamily": s(FONT_SB), "horizontalAlignment": s("center")}, SEL)],
        "icon": [o({"show": b(False)})]},
        "visualContainerObjects": {**bare(), "visualLink": [o(vl)], "general": [o({"altText": s(alt)})]},
        "drillFilterOtherVisuals": True})
    vc["howCreated"] = "InsertVisualButton"
    if hidden: vc["isHidden"] = True
    place(vc, x, y, w, h, tab, z); save(page, vc)

def clear_button(page, x, y, w, h, tab, text="Clear filters", size=11):
    action_button(page, "clear", x, y, w, h, tab, text, {"type": "ClearAllSlicers"}, "Clear all slicer selections on this page", size=size)

# ---------------------------------------------------------------- slicers
SYNC = {"Market": "Market", "Customer Segment": "Customer Segment", "Shipping Mode": "Shipping Mode", "date": "Order Date"}

def pills(page, name, col, x, y, w, h, tab, tiles):
    """Pill (button) slicer. Re-uses the old slicer's name when converting, so filters/sync stay keyed to the same visual."""
    vc = new_vc(name, {"visualType": "advancedSlicerVisual",
        "query": {"queryState": {"Values": {"projections": [PC(col)]}}},
        "objects": {
            "layout": [o({"orientation": d(2), "maxTiles": d(tiles), "cellPadding": d(8)})],
            "shapeCustomRectangle": [o({"tileShape": s("rectangleRoundedByPixel"), "rectangleRoundedCurve": d(18)}, SEL)],
            "fillCustom": [o({"fillColor": c(SOFT), "transparency": d(0)}, SEL),
                           o({"fillColor": c("#E2E9F3"), "transparency": d(0)}, ID("interaction:hover")),
                           o({"fillColor": c("#D3DDEB"), "transparency": d(0)}, ID("interaction:press")),
                           o({"fillColor": c(NAVY), "transparency": d(0)}, ID("selection:selected"))],
            "outline": [o({"show": b(True), "lineColor": c(BORDER)}, SEL), o({"show": b(False)}, ID("selection:selected"))],
            "value": [o({"fontSize": d(10), "fontColor": c(INK), "fontFamily": s(FONT_SB), "horizontalAlignment": s("center")}, SEL),
                      o({"fontColor": c(WHITE)}, ID("selection:selected"))],
            "padding": [o({"paddingSelection": s("Custom"), "leftMargin": d(6), "rightMargin": d(6), "topMargin": d(4), "bottomMargin": d(4)}, SEL)],
            "selectionIcon": [o({"show": b(False)}, SEL)]},
        "visualContainerObjects": {**bare(),
            "title": [o({"show": b(True), "text": s(col.upper()), "fontSize": d(9), "bold": b(True), "fontColor": c(INK3), "fontFamily": s(FONT)})],
            "spacing": [o({"customizeSpacing": b(True), "spaceBelowTitle": d(6)})]},
        "syncGroup": {"groupName": SYNC[col], "fieldChanges": True, "filterChanges": True},
        "drillFilterOtherVisuals": True})
    place(vc, x, y, w, h, tab); save(page, vc)

def dropdown(page, name, x, y, w, h, tab):
    vc = load(page, name)
    pj = vc["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]
    key = "date" if "HierarchyLevel" in pj else pj["Column"]["Property"]
    title = {"date": "ORDER DATE", "Order Region": "ORDER REGION"}.get(key, key.upper())
    vc["visual"]["visualContainerObjects"] = {**bare(),
        "title": [o({"show": b(True), "text": s(title), "fontSize": d(9), "bold": b(True), "fontColor": c(INK3), "fontFamily": s(FONT)})]}
    if key in SYNC: vc["visual"]["syncGroup"] = {"groupName": SYNC[key], "fieldChanges": True, "filterChanges": True}
    else: vc["visual"].pop("syncGroup", None)
    place(vc, x, y, w, h, tab); save(page, vc)

def remove_visual(page, name):
    p = os.path.dirname(vpath(page, name))
    if os.path.isdir(p): shutil.rmtree(p)

# ---------------------------------------------------------------- KPI cards
ICON_OF = {"Total Records": "records", "Unique Orders": "orders", "Unique Customers": "customers", "Total Sales": "sales",
           "Delivery Risk %": "risk", "Average Shipping Delay": "delay", "Average Profit per Record": "profit",
           "Average Discount Rate": "discount", "Repeat Customers": "repeat", "One-Time Customers": "onetime", "Repeat Customer %": "repeat"}
ACCENT_OF = {"Delivery Risk %": RISK, "Average Shipping Delay": RISK, "One-Time Customers": ORANGE}
VIZ_OF = {"Total Records": ("spark", "SVG Spark Total Records"), "Unique Orders": ("spark", "SVG Spark Unique Orders"),
          "Unique Customers": ("spark", "SVG Spark Unique Customers"), "Total Sales": ("spark", "SVG Spark Total Sales"),
          "Delivery Risk %": ("ring", "SVG Ring Delivery Risk"), "Average Shipping Delay": ("spark", "SVG Spark Average Shipping Delay"),
          "Average Profit per Record": ("spark", "SVG Spark Average Profit"), "Average Discount Rate": ("spark", "SVG Spark Average Discount"),
          "Repeat Customers": ("spark", "SVG Spark Repeat Customers"), "One-Time Customers": ("spark", "SVG Spark One-Time Customers"),
          "Repeat Customer %": ("ring", "SVG Ring Repeat Customer")}

def kpi(page, name, measure, x, y, w, h, tab, value_size=30, units=1, prec=None, icon=True, viz=True, label_size=11.5):
    try: vc = load(page, name)
    except FileNotFoundError: vc = new_vc(name, {"visualType": "cardVisual"})
    vc["visual"]["query"] = {"queryState": {"Data": {"projections": [PM(measure)]}}}
    val = {"fontSize": d(value_size), "fontColor": c(NAVY), "bold": b(True), "fontFamily": s(FONT), "labelDisplayUnits": d(units)}
    if prec is not None: val["labelPrecision"] = n(prec)
    left = 76 if icon else 22
    vc["visual"]["objects"] = {
        "value": [o(val, SEL)],
        "label": [o({"show": b(True), "fontSize": d(label_size), "fontColor": c(INK2), "fontFamily": s(FONT_SB), "position": s("aboveValue")}, SEL)],
        "accentBar": [o({"show": b(False)}, SEL)],
        "outline": [o({"show": b(False)}, SEL)],
        "shapeCustomRectangle": [o({"tileShape": s("rectangleRoundedByPixel"), "rectangleRoundedCurve": d(14)}, SEL)],
        "fillCustom": [o({"fillColor": c(WHITE), "transparency": d(0)}, SEL)],
        "shadowCustom": [o({"show": b(False)}, SEL)],
        "padding": [o({"paddingIndividual": b(True), "topMargin": d(16), "bottomMargin": d(12), "leftMargin": d(left), "rightMargin": d(16)}, SEL)]}
    fr = card_frame(radius=14, header=False); fr["padding"] = [o({"top": d(0), "bottom": d(0), "left": d(0), "right": d(0)})]; fr["title"] = [o({"show": b(False)})]
    vc["visual"]["visualContainerObjects"] = fr
    vc["visual"]["drillFilterOtherVisuals"] = True
    place(vc, x, y, w, h, tab); save(page, vc)
    base_z = vc["position"]["z"]
    if icon:
        image_from_measure(page, f"icon-{name}", f"SVG Icon {ICON_OF[measure]}", x + 18, y + (h - 44) / 2, 44, 44, tab, z=base_z + 1)
    if viz and measure in VIZ_OF:
        kind, m = VIZ_OF[measure]
        if kind == "spark":
            image_from_measure(page, f"viz-{name}", m, x + w - 156, y + h - 70, 140, 54, tab, z=base_z + 1, alt=f"Monthly trend of {measure}")
        else:
            image_from_measure(page, f"viz-{name}", m, x + w - 94, y + (h - 74) / 2, 74, 74, tab, z=base_z + 1, alt=f"{measure} progress ring")

# ---------------------------------------------------------------- charts
def axis_cat(size=12):
    return [o({"show": b(True), "fontSize": d(size), "labelColor": c(INK2), "fontFamily": s(FONT), "showAxisTitle": b(False), "gridlineShow": b(False), "concatenateLabels": b(False)})]
def axis_val_hidden(): return [o({"show": b(False), "gridlineShow": b(False), "showAxisTitle": b(False)})]
def axis_val_grid(prec=None):
    p = {"show": b(True), "fontSize": d(11), "labelColor": c(INK2), "fontFamily": s(FONT), "showAxisTitle": b(False),
         "gridlineShow": b(True), "gridlineColor": c(GRID), "gridlineStyle": s("solid")}
    if prec is not None: p["labelPrecision"] = n(prec)
    return [o(p)]
def labels(units=None, prec=None):
    p = {"show": b(True), "color": c(INK), "fontSize": d(12), "fontFamily": s(FONT), "labelPosition": s("OutsideEnd"), "enableBackground": b(False)}
    if units is not None: p["labelDisplayUnits"] = d(units)
    if prec is not None: p["labelPrecision"] = n(prec)
    return [o(p)]
def bars(cf=None, fill=None, units=None, prec=None, point_colors=None, legend=False, cat_size=12):
    ob = {"labels": labels(units, prec), "categoryAxis": axis_cat(cat_size), "valueAxis": axis_val_hidden(),
          "legend": [o({"show": b(legend), "position": s("Top"), "fontSize": d(12), "labelColor": c(INK), "fontFamily": s(FONT), "showTitle": b(False)})]}
    dp = []
    if fill: dp.append(o({"fill": c(fill)}))
    if cf: dp.append(o({"fill": cm(cf)}, WILD))
    for col, val, colr in (point_colors or []):
        dp.append(o({"fill": c(colr)}, {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": C_(col), "Right": {"Literal": {"Value": "'" + val + "'"}}}}}]}))
    if dp: ob["dataPoint"] = dp
    return ob
def lines(color, measure, prec=0):
    return {"dataPoint": [o({"fill": c(color)}), o({"fill": c(color)}, {"metadata": f"{ENT}.{measure}"})],
            "lineStyles": [o({"strokeWidth": d(3), "lineChartType": s("linear"), "showMarker": b(True), "markerShape": s("circle"), "markerSize": d(5)})],
            "labels": [o({"show": b(False)})], "categoryAxis": axis_cat(11), "valueAxis": axis_val_grid(prec), "legend": [o({"show": b(False)})]}

TT_PAGE = vid("tooltip-details")

def chart(page, name, vtype, qs, sort_def, objects, title, subtitle, alt, x, y, w, h, tab, keep_filters=True, tooltip=True):
    try: vc = load(page, name)
    except FileNotFoundError: vc = new_vc(name, {})
    v = {"visualType": vtype, "query": {"queryState": qs}}
    if sort_def: v["query"]["sortDefinition"] = sort_def
    objects = dict(objects)
    if vtype != "tableEx": objects["general"] = [o({"responsive": b(False)})]
    v["objects"] = objects
    fr = card_frame(radius=14)
    fr["title"] = [o({"show": b(True), "text": s(title), "fontSize": d(15), "bold": b(True), "fontColor": c(NAVY), "fontFamily": s(FONT), "alignment": s("left"), "titleWrap": b(True)})]
    sub = mexpr(subtitle) if subtitle.startswith("ST ") else s(subtitle)
    fr["subTitle"] = [o({"show": b(True), "text": sub, "fontSize": d(11), "fontColor": c(INK2), "fontFamily": s(FONT), "alignment": s("left"), "titleWrap": b(True)})]
    fr["general"] = [o({"altText": s(alt)})]
    if tooltip: fr["visualTooltip"] = [o({"section": s(TT_PAGE)})]
    if vtype == "tableEx": fr["actionButtonSection"] = [o({"show": b(False)})]
    v["visualContainerObjects"] = fr
    v["drillFilterOtherVisuals"] = True
    vc["visual"] = v
    if not keep_filters: vc.pop("filterConfig", None)
    place(vc, x, y, w, h, tab); save(page, vc)

def q(category=None, y=None, series=None, tooltips=None, values=None):
    r = {}
    if category: r["Category"] = {"projections": category}
    if series: r["Series"] = {"projections": series}
    if y: r["Y"] = {"projections": y}
    if values: r["Values"] = {"projections": values}
    if tooltips: r["Tooltips"] = {"projections": tooltips}
    return r
def sort(field, desc=True, default=True):
    r = {"sort": [{"field": field, "direction": "Descending" if desc else "Ascending"}]}
    if default: r["isDefaultSort"] = True
    return r
def date_levels():
    def lvl(level):
        return {"field": {"HierarchyLevel": {"Expression": {"Hierarchy": {"Expression": {"PropertyVariationSource": {
            "Expression": {"SourceRef": {"Entity": ENT}}, "Name": "Variation", "Property": "order date (DateOrders)"}}, "Hierarchy": "Date Hierarchy"}}, "Level": level}},
            "queryRef": f"{ENT}.order date (DateOrders).Variation.Date Hierarchy.{level}", "nativeQueryRef": f"order date (DateOrders) {level}", "active": True}
    return [lvl("Year"), lvl("Month")]
STATUS = [("Late delivery", RISK), ("Advance shipping", BLUE), ("Shipping on time", TEAL), ("Shipping canceled", VIOLET)]
CTYPE = [("Repeat Customer", BLUE), ("One-Time Customer", ORANGE)]
RISK_TT = [PM("Late Risk Records"), PM("Total Records")]
SALES_TT = [PM("Average Sales per Record"), PM("Total Records")]

# ================================================================ BUILD
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.copytree(BASE, OUT)
defn = os.path.join(OUT, "Report", "definition")

# drop visuals that are replaced by new components (old KPI micro-elements never existed; old nav/footers/headers are rebuilt by name)
for pg in PAGE.values():
    vdir = os.path.join(defn, "pages", pg, "visuals")
    for name in os.listdir(vdir):
        with open(os.path.join(vdir, name, "visual.json"), encoding="utf-8") as f: vt = json.load(f)["visual"]["visualType"]
        if vt in ("pageNavigator", "image", "textbox", "shape"):
            shutil.rmtree(os.path.join(vdir, name))        # header/footer/hero furniture is regenerated below

for key, pid in PAGE.items():
    pj = os.path.join(defn, "pages", pid, "page.json")
    with open(pj, encoding="utf-8") as f: page = json.load(f)
    page.setdefault("objects", {})["background"] = [o({"color": c(PAGE_BG), "transparency": d(0)})]
    page["objects"]["outspace"] = [o({"color": c(PAGE_BG), "transparency": d(0)})]
    with open(pj, "w", encoding="utf-8") as f: json.dump(page, f, ensure_ascii=False, indent=2)

for pg in PAGE: header(pg)

# ================= EXECUTIVE OVERVIEW (hero)
image_from_measure("exec", "hero-bg", "SVG Hero BG", 0, HERO_Y0, W, HERO_Y1 - HERO_Y0, 900, z=10)
truck("exec", "hero-truck", *TRUCK, 901, z=11)
image_from_measure("exec", "hero-leaders", "SVG Hero Leaders", *LEADER_BOX, 902, z=12)
textbox("exec", "hero-copy", [
    {"textRuns": [run("END-TO-END SUPPLY CHAIN CONTROL TOWER", 10, BLUE, True)]},
    {"textRuns": [run("Supply chain", 38, NAVY, True)]},
    {"textRuns": [run("at a glance", 38, BLUE, True)]},
    {"textRuns": [run("Delivery risk, sales and customer behaviour across 180,519 order items (Jan 2015 - Jan 2018). Pick a shipping mode to refocus every figure on this page.", 12.5, INK2)]}],
    48, 132, 560, 230, 10, z=20)
pills("exec", vid("exec-pills-mode"), "Shipping Mode", 48, 372, 480, 66, 11, 4)
clear_button("exec", 538, 404, 70, 34, 12, text="Clear", size=10)
ins = new_vc(vid("exec-insight"), {"visualType": "cardVisual",
    "query": {"queryState": {"Data": {"projections": [PM("ST Risk Mode", display="DELIVERY RISK BY SHIPPING MODE")]}}},
    "objects": {"value": [o({"fontSize": d(13), "fontColor": c(INK), "bold": b(False), "fontFamily": s(FONT_SB)}, SEL)],
                "label": [o({"show": b(True), "fontSize": d(9), "fontColor": c(BLUE), "fontFamily": s(FONT_B), "position": s("aboveValue")}, SEL)],
                "accentBar": [o({"show": b(True), "color": c(BLUE), "position": s("Left"), "width": d(4)}, SEL)],
                "outline": [o({"show": b(False)}, SEL)],
                "shapeCustomRectangle": [o({"tileShape": s("rectangleRoundedByPixel"), "rectangleRoundedCurve": d(12)}, SEL)],
                "fillCustom": [o({"fillColor": c("#EAF1FB"), "transparency": d(0)}, SEL)],
                "padding": [o({"paddingIndividual": b(True), "topMargin": d(12), "bottomMargin": d(10), "leftMargin": d(20), "rightMargin": d(14)}, SEL)]},
    "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
place(ins, 48, 458, 560, 84, 13); save("exec", ins)

# Key findings sheet trigger (the sheet itself is built after the charts so it stacks above every hero visual)
BM_OPEN, BM_CLOSE = vid("bm-findings-open"), vid("bm-findings-close")
action_button("exec", "findings-open", 48, 556, 196, 36, 14, "View key findings", {"type": "Bookmark", "bookmark": BM_OPEN},
              "Open the key findings panel", fill=NAVY, hover="#1F3F6B", press="#0E223D", fg=WHITE, outline=False)
exec_cards = {"Total Records": "c73d2f1f2b6de19fcec8", "Unique Orders": "b3e0952643db111a8e6b", "Unique Customers": "5f3f29ed31e59e885a66",
              "Total Sales": "d65a2261985ca63fed5c", "Delivery Risk %": "82ccfe96d0fd04699f13", "Average Shipping Delay": "ec8be084a92a0715f757"}
for k, (_, meas, x, y, _, _, _) in enumerate(CALLOUTS):
    units, prec = (1000000, 2) if meas == "Total Sales" else (1, None)
    kpi("exec", exec_cards[meas], meas, x, y, CO_W, CO_H, 20 + k, value_size=22, units=units, prec=prec, viz=False, label_size=10.5)
ER_Y, ER_H = 616, 424
xs = [(M, 440), (M + 456, 560), (M + 1032, 400), (M + 1448, 408)]
def exec_chart_name(key): return hashlib.md5(("scapi-" + key).encode()).hexdigest()[:20]   # names created by v1
chart("exec", exec_chart_name("exec-risk-mode"), "clusteredBarChart",
      q(category=[PC("Shipping Mode", active=True)], y=[PM("Delivery Risk %")], tooltips=RISK_TT), sort(M_("Delivery Risk %")),
      bars(cf="CF Risk Mode"), "Delivery Risk by Shipping Mode", "ST Risk Mode", "Bar chart of Delivery Risk % by shipping mode",
      xs[0][0], ER_Y, xs[0][1], ER_H, 30)
chart("exec", exec_chart_name("exec-risk-trend"), "lineChart",
      q(category=date_levels(), y=[PM("Delivery Risk %")], tooltips=[PM("Total Records"), PM("Late Risk Records")]), None,
      lines(RISK, "Delivery Risk %"), "Monthly Delivery Risk Trend", "ST Risk Trend", "Line chart of monthly Delivery Risk %", xs[1][0], ER_Y, xs[1][1], ER_H, 31)
chart("exec", exec_chart_name("exec-sales-segment"), "clusteredColumnChart",
      q(category=[PC("Customer Segment", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT), sort(M_("Total Sales")),
      bars(cf="CF Sales Segment", units=1000000, prec=2), "Sales by Customer Segment", "ST Sales Segment", "Column chart of total sales by customer segment",
      xs[2][0], ER_Y, xs[2][1], ER_H, 32)
chart("exec", exec_chart_name("exec-sales-market"), "clusteredBarChart",
      q(category=[PC("Market", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT), sort(M_("Total Sales")),
      bars(cf="CF Sales Market", units=1000000, prec=2), "Sales by Market", "ST Sales Market", "Bar chart of total sales by market",
      xs[3][0], ER_Y, xs[3][1], ER_H, 33)

# Key findings sheet over the hero: hidden on load; two bookmarks show/hide only these visuals (no data, no filters)
FINDINGS = [
    ("Shipping mode drives delivery risk", "First Class 95.32% vs Standard Class 38.07%. Standard Class still has the most at-risk records (41,023).", RISK),
    ("Standard Class leads sales volume", "$22.02M of $36.78M total sales. Sales per record is similar across modes ($199.50 to $204.38).", BLUE),
    ("No sustained trend in monthly risk", "Monthly Delivery Risk % stays between about 52% and 57%. Records per month drop from Oct 2017.", RISK),
    ("Regional rate and volume differ", "Central Africa has the highest rate (57.96%); Central America the most at-risk records (15,518).", RISK),
    ("Consumer is the largest segment", "$19.10M, or 51.9% of total sales. Sales per record is similar across segments ($202.34 to $204.22).", BLUE),
    ("Higher discounts coincide with lower profit", "Profit per record is $26.67 at 0% discount vs $17.68 at 20%: a descriptive association, not causal.", BLUE)]
SX, SY, SW, SH = M - 8, 116, CW + 16, 492
panel("exec", "findings-panel", SX, SY, SW, SH, None, radius=16, hidden=True)
textbox("exec", "findings-head", [
    {"textRuns": [run("KEY FINDINGS", 9.5, BLUE, True)]},
    {"textRuns": [run("Six validated findings", 20, NAVY, True)]},
    {"textRuns": [run("Full dataset (180,519 records, Jan 2015 - Jan 2018). These notes do not change with filters or selections.", 10.5, INK2)]}],
    SX + 40, SY + 28, 1300, 100, 950, hidden=True)
action_button("exec", "findings-close", SX + SW - 40 - 104, SY + 36, 104, 34, 951, "Close", {"type": "Bookmark", "bookmark": BM_CLOSE},
              "Close the key findings panel", hidden=True, size=10.5)
PANEL = [(vid("exec-findings-panel"), "shape"), (vid("exec-findings-head"), "textbox"), (vid("exec-findings-close"), "actionButton")]
colw = (SW - 80 - 2 * 40) / 3
for k, (head, body, tone) in enumerate(FINDINGS):
    row, col = divmod(k, 3)
    textbox("exec", f"finding-{k + 1}", [
        {"textRuns": [run(f"{k + 1:02d}", 16, tone, True)]},
        {"textRuns": [run(head, 13, NAVY, True)]},
        {"textRuns": [run(body, 10.5, INK2)]}],
        SX + 40 + col * (colw + 40), SY + 148 + row * 164, colw, 150, 952 + k, hidden=True)
    PANEL.append((vid(f"exec-finding-{k + 1}"), "textbox"))
bm_dir = os.path.join(defn, "bookmarks"); os.makedirs(bm_dir, exist_ok=True)
for bm_name, display, hide in ((BM_OPEN, "Key findings - open", False), (BM_CLOSE, "Key findings - close", True)):
    conts = {}
    for vname, vtype in PANEL:
        sv = {"visualType": vtype, "objects": {}}
        if hide: sv["display"] = {"mode": "hidden"}
        conts[vname] = {"singleVisual": sv}
    bm = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/2.2.0/schema.json",
          "displayName": display, "name": bm_name,
          "options": {"applyOnlyToTargetVisuals": True, "targetVisualNames": [v for v, _ in PANEL], "suppressData": True, "preserveNewVisualVisibility": True},
          "explorationState": {"version": "1.3", "activeSection": PAGE["exec"], "sections": {PAGE["exec"]: {"visualContainers": conts}},
                               "objects": {"merge": {"outspacePane": [o({"expanded": b(False)})]}}}}
    with open(os.path.join(bm_dir, bm_name + ".bookmark.json"), "w", encoding="utf-8") as fh: json.dump(bm, fh, ensure_ascii=False, indent=2)
with open(os.path.join(bm_dir, "bookmarks.json"), "w", encoding="utf-8") as fh:
    json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json",
               "items": [{"name": BM_OPEN}, {"name": BM_CLOSE}]}, fh, ensure_ascii=False, indent=2)

# ================= shared detail-page frame: filter bar + KPI row geometry
FB_Y, FB_H = 124, 92
KPI_Y, KPI_H = 232, 124
CH_Y, CH_BOTTOM = 372, 1040
ROW_H = (CH_BOTTOM - CH_Y - G) / 2
ROW2_Y = CH_Y + ROW_H + G
def cols(nc, x0=M, width=CW, gap=G):
    w = (width - gap * (nc - 1)) / nc
    return [(x0 + k * (w + gap), w) for k in range(nc)]

def filter_bar(page, items, tab0=4):
    panel(page, "filterbar", M - 8, FB_Y - 8, CW + 16, FB_H + 16, z=50, radius=16)   # the shape is drawn ~8 px inside its frame
    x = M + 18
    for kind, name, col, w, tiles in items:
        if kind == "pills": pills(page, name, col, x, FB_Y + 12, w, 66, tab0, tiles)
        elif kind == "dropdown": dropdown(page, name, x, FB_Y + 12, w, 66, tab0)
        tab0 += 1; x += w + G
    clear_button(page, M + CW - 18 - 132, FB_Y + 44, 132, 36, tab0)

# ================= DELIVERY PERFORMANCE
filter_bar("delivery", [("pills", "7a57001898a90f8195a2", "Shipping Mode", 480, 4), ("pills", "369621a15554ed021316", "Market", 540, 5),
                        ("dropdown", "948a923f4267ffb04c9c", None, 270, 0), ("dropdown", "5dafc1b22d3a34a92b34", None, 270, 0)])
four = cols(4)
for k, (name, meas) in enumerate([("a51fd6c55d94b969d4f2", "Total Records"), ("3e9f52905ab97a7eac3d", "Unique Orders"),
                                   ("8f009239fa94c1ecc535", "Delivery Risk %"), ("bcf4d574846b2ab2fd2f", "Average Shipping Delay")]):
    kpi("delivery", name, meas, four[k][0], KPI_Y, four[k][1], KPI_H, 10 + k)
A_X, A_W, B_X, B_W = M, 600, M + 616, 704
C_X, C_W = B_X + B_W + G, W - M - (B_X + B_W + G)
chart("delivery", "790a47dd804e2ead7d95", "clusteredBarChart", q(category=[PC("Shipping Mode", active=True)], y=[PM("Delivery Risk %")], tooltips=RISK_TT),
      sort(M_("Delivery Risk %")), bars(cf="CF Risk Mode"), "Delivery Risk by Shipping Mode", "ST Risk Mode",
      "Bar chart of Delivery Risk % by shipping mode", A_X, CH_Y, A_W, ROW_H, 20)
chart("delivery", "f6488662fb128146d3cc", "lineChart", q(category=date_levels(), y=[PM("Delivery Risk %")], tooltips=[PM("Total Records"), PM("Late Risk Records")]),
      None, lines(RISK, "Delivery Risk %"), "Delivery Risk Trend Over Time", "ST Risk Trend", "Line chart of monthly Delivery Risk %", B_X, CH_Y, B_W, ROW_H, 21)
donut = {"dataPoint": [o({"fill": c(col)}, {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": C_("Delivery Status"), "Right": {"Literal": {"Value": "'" + val + "'"}}}}}]}) for val, col in STATUS],
         "labels": [o({"show": b(True), "labelStyle": s("Percent of total"), "fontSize": d(12), "color": c(INK), "fontFamily": s(FONT)})],
         "legend": [o({"show": b(True), "position": s("RightCenter"), "fontSize": d(12), "labelColor": c(INK), "fontFamily": s(FONT), "showTitle": b(False)})],
         "slices": [o({"innerRadiusRatio": d(64)})], "centerValue": [o({"show": b(False)})]}
chart("delivery", "a7a37355bf1bbe1e7ed3", "donutChart", q(category=[PC("Delivery Status", active=True)], y=[PM("Total Records")]), sort(M_("Total Records")),
      donut, "Delivery Status Distribution", "ST Delivery Status", "Donut chart of item records by delivery status", A_X, ROW2_Y, A_W, ROW_H, 22)
chart("delivery", "9ef605b41761af84abc2", "clusteredColumnChart", q(category=[PC("Shipping Mode", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT),
      sort(M_("Total Sales")), bars(cf="CF Sales Mode", units=1000000, prec=2), "Total Sales by Shipping Mode", "ST Sales Mode",
      "Column chart of total sales by shipping mode", B_X, ROW2_Y, B_W, ROW_H, 23)
chart("delivery", "21107738def516e9853e", "clusteredBarChart", q(category=[PC("Order Region", active=True)], y=[PM("Delivery Risk %")], tooltips=RISK_TT),
      sort(M_("Delivery Risk %"), default=False), bars(cf="CF Risk Region", cat_size=11), "Delivery Risk by Region", "ST Risk Region",
      "Bar chart of Delivery Risk % for all 23 order regions", C_X, CH_Y, C_W, CH_BOTTOM - CH_Y, 24)

# ================= SALES PERFORMANCE
filter_bar("sales", [("pills", "ea42c6af740648ead902", "Market", 540, 5), ("pills", "ece439528202f9d8f3d8", "Customer Segment", 340, 3),
                     ("pills", "1571537ec05bae64c461", "Shipping Mode", 480, 4), ("dropdown", "ea630d5fe0e8069c4dca", None, 230, 0)])
three = cols(3)
for k, (name, meas, units, prec) in enumerate([("34a656c766868e0b4929", "Total Sales", 1000000, 2), ("b4eb76f49465098d98ed", "Average Profit per Record", 1, None),
                                                ("49b802658e3fc6d5194e", "Average Discount Rate", 1, None)]):
    kpi("sales", name, meas, three[k][0], KPI_Y, three[k][1], KPI_H, 10 + k, units=units, prec=prec)
(c1x, c1w), (c2x, c2w) = cols(2)
chart("sales", "b8de7e1eefc7f97c7259", "clusteredColumnChart", q(category=[PC("Shipping Mode", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT),
      sort(M_("Total Sales")), bars(cf="CF Sales Mode", units=1000000, prec=2), "Sales by Shipping Mode", "ST Sales Mode",
      "Column chart of total sales by shipping mode", c1x, CH_Y, c1w, ROW_H, 20)
chart("sales", "4dedaa180aa2d51b75bb", "clusteredColumnChart", q(category=[PC("Customer Segment", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT),
      sort(M_("Total Sales")), bars(cf="CF Sales Segment", units=1000000, prec=2), "Sales by Customer Segment", "ST Sales Segment",
      "Column chart of total sales by customer segment", c2x, CH_Y, c2w, ROW_H, 21)
chart("sales", "198941128c1db3709134", "clusteredBarChart", q(category=[PC("Market", active=True)], y=[PM("Total Sales")], tooltips=SALES_TT),
      sort(M_("Total Sales")), bars(cf="CF Sales Market", units=1000000, prec=2), "Sales by Market", "ST Sales Market",
      "Bar chart of total sales by market", c1x, ROW2_Y, c1w, ROW_H, 22)
chart("sales", "ae4a01d4b7d2800a302e", "lineChart", q(category=[PC("Order Item Discount Rate", active=True, fmt="0%")], y=[PM("Average Profit per Record")], tooltips=[PM("Total Records")]),
      sort(C_("Order Item Discount Rate"), desc=False), lines(BLUE, "Average Profit per Record"), "Average Profit by Discount Rate", "ST Discount",
      "Line chart of average profit per record across item discount rates", c2x, ROW2_Y, c2w, ROW_H, 23, tooltip=False)

# ================= CUSTOMER INSIGHTS
filter_bar("customer", [("pills", "7f9333ba08b2d0abbe6e", "Market", 540, 5), ("pills", "8561757fe1b83c8c96d8", "Customer Segment", 340, 3),
                        ("pills", "f32942d9345ccf79bb4e", "Shipping Mode", 480, 4), ("dropdown", "cb1f3a033eee1a30dc63", None, 230, 0)])
cust_cards = {m: exec_chart_name("cust-kpi-" + m) for m in ["Unique Customers", "Repeat Customers", "One-Time Customers", "Repeat Customer %"]}
for k, meas in enumerate(cust_cards):
    kpi("customer", cust_cards[meas], meas, four[k][0], KPI_Y, four[k][1], KPI_H, 10 + k)
D_W = 1120
chart("customer", exec_chart_name("cust-type-dist"), "clusteredColumnChart",
      q(category=[PC("Customer Segment", active=True)], series=[PC("Customer Type", active=True)], y=[PM("Unique Customers")], tooltips=[PM("Repeat Customer %")]),
      sort(M_("Unique Customers")), bars(units=1, point_colors=[("Customer Type", v, col) for v, col in CTYPE], legend=True),
      "Customer Type Distribution", "ST Customer Dist", "Clustered column chart of repeat and one-time customers in each customer segment",
      M, CH_Y, D_W, ROW_H, 20, keep_filters=False)
chart("customer", exec_chart_name("cust-sales-type"), "clusteredBarChart",
      q(category=[PC("Customer Type", active=True)], y=[PM("Total Sales")], tooltips=[PM("Unique Customers"), PM("Unique Orders")]),
      sort(M_("Total Sales")), bars(units=1000000, prec=2, point_colors=[("Customer Type", v, col) for v, col in CTYPE]),
      "Total Sales by Customer Type", "ST Customer Type", "Bar chart of total sales for repeat and one-time customers",
      M + D_W + G, CH_Y, CW - D_W - G, ROW_H, 21, keep_filters=False)
tbl_cols = ["Customer Segment", "Unique Customers", "Repeat Customers", "One-Time Customers", "Repeat Customer %", "Total Sales"]
tbl = {"columnHeaders": [o({"fontColor": c(NAVY), "backColor": c(SOFT), "fontSize": d(12), "bold": b(True), "fontFamily": s(FONT), "wordWrap": b(True)})],
       "values": [o({"fontColorPrimary": c(INK), "backColorPrimary": c(WHITE), "fontColorSecondary": c(INK), "backColorSecondary": c("#F8FAFC"), "fontSize": d(12), "fontFamily": s(FONT)})],
       "total": [o({"totals": b(True), "fontColor": c(NAVY), "backColor": c(SOFT), "fontSize": d(12), "bold": b(True), "fontFamily": s(FONT)})],
       "grid": [o({"gridHorizontal": b(True), "gridHorizontalColor": c(GRID), "gridHorizontalWeight": d(1), "gridVertical": b(False), "rowPadding": d(8), "outlineColor": c(BORDER)})],
       "columnWidth": [o({"value": d(w)}, {"metadata": f"{ENT}.{col}"}) for col, w in zip(tbl_cols, [370, 284, 284, 284, 284, 284])],
       "columnFormatting": [o({"alignment": s("Right"), "styleHeader": b(True), "styleValues": b(True), "styleTotal": b(True)}, {"metadata": f"{ENT}.{col}"}) for col in tbl_cols[1:5]]
                         + [o({"alignment": s("Right"), "styleHeader": b(True), "styleValues": b(True), "styleTotal": b(True), "labelDisplayUnits": d(1000000), "labelPrecision": n(2)}, {"metadata": f"{ENT}.Total Sales"})]}
chart("customer", exec_chart_name("cust-table"), "tableEx", q(values=[P(C_("Customer Segment"), "Customer Segment")] + [PM(m) for m in tbl_cols[1:]]),
      sort(M_("Unique Customers")), tbl, "Customer Summary by Segment", "Unique, repeat and one-time customers with total sales (USD) by segment",
      "Table of customer counts, repeat customer share and total sales by customer segment", M, ROW2_Y, CW, ROW_H, 22, keep_filters=False, tooltip=False)

# ================= TOOLTIP PAGE (report-page tooltip shared by every category chart)
tt_dir = os.path.join(defn, "pages", TT_PAGE)
os.makedirs(os.path.join(tt_dir, "visuals"), exist_ok=True)
with open(os.path.join(tt_dir, "page.json"), "w", encoding="utf-8") as f:
    json.dump({"$schema": PG, "name": TT_PAGE, "displayName": "Tooltip - Details", "displayOption": "ActualSize", "height": 260, "width": 400,
               "type": "Tooltip", "visibility": "HiddenInViewMode",
               "objects": {"background": [o({"color": c(WHITE), "transparency": d(0)})]}}, f, ensure_ascii=False, indent=2)
PAGE["tooltip"] = TT_PAGE
def tt_card(key, measures, x, y, w, h, value_size, label=True, tiles=1, units_sales=False, value_color=NAVY, bold=True, tab=0):
    vc = new_vc(vid("tt-" + key), {"visualType": "cardVisual", "query": {"queryState": {"Data": {"projections": [PM(m[0], display=m[1]) if isinstance(m, tuple) else PM(m) for m in measures]}}},
        "objects": {"value": [o({"fontSize": d(value_size), "fontColor": c(value_color), "bold": b(bold), "fontFamily": s(FONT), "labelDisplayUnits": d(1)}, SEL)]
                             + ([o({"labelDisplayUnits": d(1000000), "labelPrecision": n(2)}, {"metadata": f"{ENT}.Total Sales"})] if units_sales else []),
                    "label": [o({"show": b(label), "fontSize": d(9), "fontColor": c(INK2), "fontFamily": s(FONT_SB), "position": s("aboveValue")}, SEL)],
                    "layout": [o({"orientation": d(0 if tiles > 1 else 2), "columnCount": d(tiles), "rowCount": d(2), "maxTiles": d(6), "cellPadding": d(6)})],
                    "outline": [o({"show": b(False)}, SEL)], "accentBar": [o({"show": b(False)}, SEL)],
                    "fillCustom": [o({"fillColor": c(WHITE), "transparency": d(0)}, SEL)],
                    "padding": [o({"paddingIndividual": b(True), "topMargin": d(4), "bottomMargin": d(4), "leftMargin": d(6), "rightMargin": d(6)}, SEL)]},
        "visualContainerObjects": bare(), "drillFilterOtherVisuals": True})
    place(vc, x, y, w, h, tab); save("tooltip", vc)
tt_card("context", ["TT Context"], 14, 10, 372, 40, 13, label=False, tab=1)
tt_card("grid", [("Total Records", "Records"), ("Delivery Risk %", "Delivery risk"), ("Late Risk Records", "Late-risk records"),
                  ("Average Shipping Delay", "Avg delay"), ("Total Sales", "Sales"), ("Average Sales per Record", "Sales per record")],
        14, 52, 372, 150, 15, tiles=3, units_sales=True, tab=2)
tt_card("risk-vs", ["TT Risk vs All"], 14, 206, 372, 22, 10, label=False, value_color=INK2, bold=False, tab=3)
tt_card("share", ["TT Sales Share"], 14, 230, 372, 22, 10, label=False, value_color=INK2, bold=False, tab=4)

with open(os.path.join(defn, "pages", "pages.json"), encoding="utf-8") as f: pages = json.load(f)
pages["pageOrder"] = [PAGE[k] for k in ("exec", "delivery", "sales", "customer", "tooltip")]
pages["activePageName"] = PAGE["exec"]
with open(os.path.join(defn, "pages", "pages.json"), "w", encoding="utf-8") as f: json.dump(pages, f, ensure_ascii=False, indent=2)

# ================================================================ checks
def rect(v): p = v["position"]; return p["x"], p["y"], p["x"] + p["width"], p["y"] + p["height"]
problems, inv = [], {}
LAYERS = ("shape", "image", "textbox", "pageNavigator")
for key in ("exec", "delivery", "sales", "customer"):
    vdir = os.path.join(defn, "pages", PAGE[key], "visuals")
    vcs = []
    for name in os.listdir(vdir):
        with open(os.path.join(vdir, name, "visual.json"), encoding="utf-8") as f: v = json.load(f)
        assert v["name"] == name
        x0, y0, x1, y1 = rect(v)
        if x0 < 0 or y0 < 0 or x1 > W + 0.01 or y1 > H + 0.01: problems.append(f"{key}: {name} outside canvas")
        vcs.append(v)
    inv[key] = sorted(v["visual"]["visualType"] for v in vcs)
    interactive = [v for v in vcs if v["visual"]["visualType"] not in LAYERS and not v.get("isHidden")]
    for i in range(len(interactive)):
        for j in range(i + 1, len(interactive)):
            a, bb = rect(interactive[i]), rect(interactive[j])
            if a[0] < bb[2] - 0.01 and bb[0] < a[2] - 0.01 and a[1] < bb[3] - 0.01 and bb[1] < a[3] - 0.01:
                problems.append(f"{key}: overlap {interactive[i]['visual']['visualType']} {interactive[i]['name']} x {interactive[j]['visual']['visualType']} {interactive[j]['name']}")
    # interactive visuals must sit above every decorative layer they overlap
    for v in interactive:
        for lay in vcs:
            if lay["visual"]["visualType"] in ("image",) and lay["position"]["z"] > v["position"]["z"]:
                a, bb = rect(v), rect(lay)
                if a[0] < bb[2] and bb[0] < a[2] and a[1] < bb[3] and bb[1] < a[3] and lay["position"]["width"] > 400:
                    problems.append(f"{key}: decorative image {lay['name']} covers {v['visual']['visualType']} {v['name']}")
    for hv in [v for v in vcs if v.get("isHidden")]:
        for v in vcs:
            if not v.get("isHidden") and v["position"]["z"] >= hv["position"]["z"]:
                a, bb = rect(v), rect(hv)
                if a[0] < bb[2] and bb[0] < a[2] and a[1] < bb[3] and bb[1] < a[3]:
                    problems.append(f"{key}: visible {v['visual']['visualType']} {v['name']} stacks above hidden panel part {hv['name']}")
for k, v in inv.items(): print(k, len(v))
if problems: print("\n".join(problems)); sys.exit("LAYOUT CHECK FAILED")
print("layout check: OK")

# ================================================================ pack
with zipfile.ZipFile(SRC_PBIX) as zin:
    entries = [(i.filename, i.compress_type) for i in zin.infolist()]
    blobs = {i.filename: zin.read(i.filename) for i in zin.infolist() if not i.filename.startswith("Report/")}
ct = blobs["[Content_Types].xml"].decode("utf-8-sig")
ct = ct.replace('<Override PartName="/SecurityBindings" ContentType="" />', "")
blobs["[Content_Types].xml"] = ("\ufeff" + ct).encode("utf-8")
files = []
for root, _, fs in os.walk(os.path.join(OUT, "Report")):
    for fn in fs:
        full = os.path.join(root, fn); files.append((os.path.relpath(full, OUT).replace(os.sep, "/"), full))
os.makedirs(os.path.dirname(os.path.abspath(PBIX_OUT)), exist_ok=True)
with zipfile.ZipFile(PBIX_OUT, "w") as z:
    for name, ctype in entries:
        if name == "SecurityBindings" or name.startswith("Report/"): continue
        z.writestr(zipfile.ZipInfo(name, date_time=(2026, 12, 11, 0, 0, 0)), blobs[name], compress_type=zipfile.ZIP_STORED if ctype == 0 else zipfile.ZIP_DEFLATED)
    for arc, full in sorted(files):
        with open(full, "rb") as f: z.writestr(zipfile.ZipInfo(arc, date_time=(2026, 12, 11, 0, 0, 0)), f.read(), compress_type=zipfile.ZIP_DEFLATED)
print("packed", PBIX_OUT, os.path.getsize(PBIX_OUT))
