"""
Static SVG graphics for the premium redesign, emitted as hidden ImageUrl measures (JSON spec for tom_apply_measures.ps1).
Shared geometry (hero callouts, anchors) is imported by build_report_v2.py so leader lines always meet their cards.
Lines and rings are drawn statically and every animated element is invisible in its un-animated state, so any
captured frame (PDF/PowerPoint export, screenshot) shows the finished graphic and nothing flashes on load.
Usage: python -I premium_graphics.py <out.json>
"""
import json, sys

NAVY, BLUE, RISK, ORANGE = "#142D4E", "#2563B8", "#C8553D", "#D07A2C"
TINT_BG = {BLUE: "#E6EEF9", RISK: "#F8E5E0", ORANGE: "#FBEBDD"}
FOLDER = "9. Design helpers"

# ---------------------------------------------------------------- hero geometry (canvas coordinates, Executive Overview)
HERO_Y0, HERO_Y1 = 112, 600
TRUCK = (980, 250, 560, 210)                 # x, y, w, h of the truck image (2048x768 source, aspect 2.667)
CARD_W, CARD_H = 252, 88
CALLOUTS = [  # name, measure, card x, card y, anchor (on the truck), colour, icon
    ("records", "Total Records", 668, 150, (1090, 318), BLUE, "records"),
    ("orders", "Unique Orders", 1134, 132, (1300, 276), BLUE, "orders"),
    ("customers", "Unique Customers", 1600, 150, (1478, 292), BLUE, "customers"),
    ("sales", "Total Sales", 668, 478, (1104, 440), BLUE, "sales"),
    ("risk", "Delivery Risk %", 1134, 494, (1312, 444), RISK, "risk"),
    ("delay", "Average Shipping Delay", 1600, 478, (1470, 444), RISK, "delay"),
]
LEADER_BOX = (640, HERO_Y0, 1248, HERO_Y1 - HERO_Y0)   # image visual that holds leader lines


def data_uri(svg):
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23")


def dax_string(s):
    return '"' + s.replace('"', '""') + '"'


ICONS = {  # 24x24 line icons, stroke drawn in the KPI colour
    "records": "<path d='M12 3.5 L20.5 8 L12 12.5 L3.5 8 Z'/><path d='M3.5 12 L12 16.5 L20.5 12'/><path d='M3.5 16 L12 20.5 L20.5 16'/>",
    "orders": "<path d='M3.5 7.5 L12 3.5 L20.5 7.5 V16.5 L12 20.5 L3.5 16.5 Z'/><path d='M3.5 7.5 L12 11.5 L20.5 7.5'/><path d='M12 11.5 V20.5'/>",
    "customers": "<circle cx='9' cy='8.5' r='3.2'/><path d='M3.5 19.5 C3.5 15.8 6 13.8 9 13.8 C12 13.8 14.5 15.8 14.5 19.5'/><circle cx='16.6' cy='9.3' r='2.5'/><path d='M16.2 13.9 C18.9 14 20.6 15.9 20.6 18.9'/>",
    "sales": "<circle cx='12' cy='12' r='8.5'/><path d='M14.6 9.2 C14.6 7.9 13.5 7.3 12 7.3 C10.6 7.3 9.5 8 9.5 9.2 C9.5 12 14.6 10.6 14.6 13.5 C14.6 14.9 13.4 15.7 12 15.7 C10.5 15.7 9.4 15 9.4 13.6'/><path d='M12 5.8 V7.3'/><path d='M12 15.7 V17.2'/>",
    "risk": "<path d='M12 4 L20.5 19 H3.5 Z'/><path d='M12 9.6 V13.6'/><circle cx='12' cy='16.4' r='0.4'/>",
    "delay": "<circle cx='12' cy='12' r='8.5'/><path d='M12 7.4 V12 L15.2 14.1'/>",
    "profit": "<path d='M3.5 16.5 L9.2 10.8 L12.8 14.4 L20.5 6.7'/><path d='M15.3 6.7 H20.5 V11.9'/>",
    "discount": "<path d='M3.8 12.3 V4.8 A1 1 0 0 1 4.8 3.8 H12.3 L20.4 11.9 L11.9 20.4 Z'/><circle cx='8.2' cy='8.2' r='1.4'/>",
    "repeat": "<path d='M19.6 10.6 A7.8 7.8 0 0 0 5.4 7.4'/><path d='M4.4 13.4 A7.8 7.8 0 0 0 18.6 16.6'/><path d='M5.2 3.6 V7.6 H9.2'/><path d='M18.8 20.4 V16.4 H14.8'/>",
    "onetime": "<circle cx='12' cy='8.2' r='3.6'/><path d='M5 20 C5 16.2 8 14.2 12 14.2 C16 14.2 19 16.2 19 20'/>",
}


def icon_svg(key, color):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 44 44' width='44' height='44'>"
            f"<circle cx='22' cy='22' r='22' fill='{TINT_BG[color]}'/>"
            f"<g transform='translate(10 10)' fill='none' stroke='{color}' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>"
            f"{ICONS[key]}</g></svg>")


def header_svg():
    routes = ["M-10 94 C 300 18 640 112 980 60 S 1580 8 1930 66",
              "M-10 34 C 260 106 720 4 1080 82 S 1660 106 1930 26",
              "M-10 70 C 420 58 760 26 1240 98 S 1700 54 1930 96"]
    paths = "".join(f"<path d='{d}'/>" for d in routes)
    nodes = "".join(f"<circle cx='{x}' cy='{y}' r='2.4'/>" for x, y in [(980, 60), (1080, 82), (1240, 98), (640, 78), (380, 52)])
    packet = (f"<circle r='2.8' fill='#9CC9FF' opacity='0'><set attributeName='opacity' to='0.95' begin='0.25s'/>"
              f"<set attributeName='opacity' to='0' begin='2.85s'/>"
              f"<animateMotion begin='0.25s' dur='2.6s' fill='freeze' calcMode='spline' keyPoints='0;1' keyTimes='0;1' keySplines='0.4 0 0.2 1' path='{routes[0]}'/></circle>")
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1920 112' width='1920' height='112' preserveAspectRatio='none'>"
            "<defs><linearGradient id='b' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#0C1F3A'/><stop offset='0.6' stop-color='#142D4E'/><stop offset='1' stop-color='#1B3C69'/></linearGradient>"
            "<radialGradient id='w' cx='0.85' cy='0.55' r='0.3'><stop offset='0' stop-color='#3B82F6' stop-opacity='0.30'/><stop offset='1' stop-color='#3B82F6' stop-opacity='0'/></radialGradient></defs>"
            "<rect width='1920' height='112' fill='url(#b)'/><rect width='1920' height='112' fill='url(#w)'/>"
            f"<g fill='none' stroke='#FFFFFF' stroke-opacity='0.10' stroke-width='1.3' stroke-linecap='round'>{paths}</g>"
            f"<g fill='#9CC9FF' fill-opacity='0.35'>{nodes}</g>{packet}"
            "<rect y='111' width='1920' height='1' fill='#FFFFFF' fill-opacity='0.10'/></svg>")


def hero_bg_svg():
    cx, cy = TRUCK[0] + TRUCK[2] / 2, TRUCK[1] + TRUCK[3] / 2 - HERO_Y0
    rings = "".join(f"<circle cx='{cx:.0f}' cy='{cy:.0f}' r='{r}' stroke-opacity='{op}'/>"
                    for r, op in [(150, 0.16), (235, 0.12), (320, 0.09), (405, 0.06)])
    sweep = (f"<g opacity='0'><set attributeName='opacity' to='1' begin='0.3s'/><set attributeName='opacity' to='0' begin='2.5s'/>"
             f"<path d='M{cx:.0f} {cy:.0f} L{cx + 405:.0f} {cy:.0f} A405 405 0 0 0 {cx + 405 * 0.866:.0f} {cy - 405 * 0.5:.0f} Z' fill='url(#s)'>"
             f"<animateTransform attributeName='transform' type='rotate' from='0 {cx:.0f} {cy:.0f}' to='-360 {cx:.0f} {cy:.0f}' begin='0.3s' dur='2.2s' fill='freeze'/></path></g>")
    h = HERO_Y1 - HERO_Y0
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1920 {h}' width='1920' height='{h}' preserveAspectRatio='none'>"
            "<defs><linearGradient id='bg' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#F7F9FC'/><stop offset='1' stop-color='#E9F0F9'/></linearGradient>"
            "<radialGradient id='halo' cx='0.66' cy='0.5' r='0.42'><stop offset='0' stop-color='#FFFFFF' stop-opacity='0.95'/><stop offset='1' stop-color='#FFFFFF' stop-opacity='0'/></radialGradient>"
            "<linearGradient id='s' x1='0' y1='0' x2='1' y2='0'><stop offset='0' stop-color='#2563B8' stop-opacity='0'/><stop offset='1' stop-color='#2563B8' stop-opacity='0.10'/></linearGradient>"
            "<pattern id='dots' width='24' height='24' patternUnits='userSpaceOnUse'><circle cx='2' cy='2' r='1' fill='#142D4E' fill-opacity='0.06'/></pattern></defs>"
            f"<rect width='1920' height='{h}' fill='url(#bg)'/><rect width='1920' height='{h}' fill='url(#dots)'/><rect width='1920' height='{h}' fill='url(#halo)'/>"
            f"<g fill='none' stroke='#2563B8' stroke-width='1.2'>{rings}</g>{sweep}</svg>")


def leaders_svg():
    bx, by, bw, bh = LEADER_BOX
    parts = []
    for k, (_, _, x, y, (ax, ay), col, _) in enumerate(CALLOUTS):
        if x <= ax <= x + CARD_W:                    # card above/below its anchor: straight vertical leader
            sx, sy = ax, (y + CARD_H if y < ay else y)
            pts = f"{sx - bx:.1f},{sy - by:.1f} {ax - bx:.1f},{ay - by:.1f}"
        else:                                        # card beside its anchor: short horizontal stub, then diagonal
            left = x + CARD_W < ax
            sx, sy = (x + CARD_W if left else x), y + CARD_H / 2
            ex = sx + (28 if left else -28)
            pts = f"{sx - bx:.1f},{sy - by:.1f} {ex - bx:.1f},{sy - by:.1f} {ax - bx:.1f},{ay - by:.1f}"
        delay = 0.35 + k * 0.08
        parts.append(
            f"<polyline points='{pts}' fill='none' stroke='{col}' stroke-opacity='0.55' stroke-width='1.6' stroke-linejoin='round'/>"
            f"<circle cx='{ax - bx:.1f}' cy='{ay - by:.1f}' r='5' fill='{col}' stroke='#FFFFFF' stroke-width='2.5'/>"
            f"<circle cx='{ax - bx:.1f}' cy='{ay - by:.1f}' r='5' fill='none' stroke='{col}' stroke-width='2' opacity='0'>"
            f"<animate attributeName='r' values='5;16' begin='{delay + 0.9:.2f}s' dur='1.6s' repeatCount='3'/>"
            f"<animate attributeName='opacity' values='0.55;0' begin='{delay + 0.9:.2f}s' dur='1.6s' repeatCount='3'/></circle>")
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {bw} {bh}' width='{bw}' height='{bh}' preserveAspectRatio='none'>"
            + "".join(parts) + "</svg>")


def build():
    out = [{"name": "SVG Header BG", "svg": header_svg(), "desc": "Navy header background with route lines that draw in on page load."},
           {"name": "SVG Hero BG", "svg": hero_bg_svg(), "desc": "Executive hero background: soft gradient, dot grid and control-tower rings."},
           {"name": "SVG Hero Leaders", "svg": leaders_svg(), "desc": "Leader lines joining the hero KPI callouts to the truck."}]
    colors = {"records": BLUE, "orders": BLUE, "customers": BLUE, "sales": BLUE, "risk": RISK, "delay": RISK,
              "profit": BLUE, "discount": BLUE, "repeat": BLUE, "onetime": ORANGE}
    for key, col in colors.items():
        out.append({"name": f"SVG Icon {key}", "svg": icon_svg(key, col), "desc": f"Line icon ({key}) for KPI cards."})
    return [{"name": o["name"], "expression": dax_string(data_uri(o["svg"])), "folder": FOLDER, "hidden": True,
             "dataCategory": "ImageUrl", "description": o["desc"]} for o in out]


if __name__ == "__main__":
    spec = build()
    json.dump(spec, open(sys.argv[1], "w", encoding="ascii"), indent=1)
    print(len(spec), "graphics written;", ", ".join(f"{s['name']}={len(s['expression'])}" for s in spec[:3]))
