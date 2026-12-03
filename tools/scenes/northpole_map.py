"""The North Pole trip map: a snowy island with the elf workshop, Mrs. Claus's cottage, the reindeer stables, the
sleigh runway and the seaplane dock. Pins (spots) and animations go to assets/scenes/northpole.json.
Run from the repo root:  python3 tools/scenes/northpole_map.py [preview_dir]"""
import json, math, os, random, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map as town
from common import svg
from render import render
from PIL import Image

MW, MH = 1080, 1500
SCALE = 1.25
OUT = "android/app/src/main/assets/scenes"
town.S = town.SEASONS["winter"]
R = random.Random(12)
town.R = R

PATHS = ["M560,1000 Q560,1150 760,1270", "M600,1010 Q720,1040 820,1000", "M560,860 Q420,760 300,700", "M560,860 Q700,760 800,700", "M560,860 Q560,600 560,400", "M300,700 Q420,560 560,420"]
SPOTS = {"np_launch": (560, 330), "np_kitchen": (270, 650), "np_stables": (830, 640), "np_workshop": (560, 930), "dock": (790, 1290), "northpole_shop": (830, 935)}
ANIM = {"smoke": [], "glints": [], "lights": []}

ISLAND = ("M140,260 Q300,150 540,170 Q800,150 950,260 Q1040,420 1000,640 Q1050,860 960,1060 Q900,1200 760,1220 "
          "Q600,1300 420,1240 Q220,1260 120,1100 Q40,900 80,700 Q30,480 140,260 Z")

def building(x, y, w, h, wall, roof, depth=26, windows=3, chimney=True, stripes=False):
    out = town.house(x, y, w, h, wall=wall, roof=roof, depth=depth, chimney=chimney, windows=windows)
    l = x - w / 2
    for i in range(windows):
        wx = l + 8 + i * (w - 26) / max(1, windows - 1) if windows > 1 else x - 6
        ANIM["lights"].append([wx + 5, y - h + 15])
    if chimney: ANIM["smoke"].append([x + w * 0.18 + 4, y - h - h * 0.75 + 2])
    if stripes:
        out += "".join(f'<rect x="{l + k * 12}" y="{y - 8}" width="6" height="8" fill="#e3263c"/>' for k in range(int(w / 12)))
    return out

def pole(x, y):
    p = f'<ellipse cx="{x + 6}" cy="{y + 4}" rx="22" ry="6" fill="#1e3b25" opacity="0.25"/>'
    p += f'<rect x="{x - 7}" y="{y - 120}" width="14" height="120" fill="#ffffff"/>'
    p += "".join(f'<path d="M{x - 7},{y - 112 + k * 18} l14,-8 v8 l-14,8 Z" fill="#e3263c"/>' for k in range(7))
    p += f'<circle cx="{x}" cy="{y - 126}" r="12" fill="url(#brass)"/>'
    p += f'<rect x="{x + 8}" y="{y - 96}" width="78" height="22" rx="4" fill="#7d4a2c"/><text x="{x + 47}" y="{y - 80}" font-family="Fredoka, Arial" font-weight="700" font-size="12" fill="#fff" text-anchor="middle">NORTH POLE</text>'
    return p

def plane(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="18" rx="60" ry="6" fill="#1e3b25" opacity="0.2"/>'
            f'<rect x="-46" y="10" width="92" height="6" rx="3" fill="#dfe8ef"/><rect x="-40" y="-10" width="70" height="20" rx="10" fill="#e3263c"/>'
            f'<rect x="-56" y="-4" width="120" height="8" rx="4" fill="#ffd34d"/><path d="M-40,-8 l-14,-14 h8 l14,12 Z" fill="#e3263c"/>'
            f'<rect x="10" y="-8" width="14" height="8" rx="2" fill="#bfe6ff"/><circle cx="32" cy="0" r="4" fill="#3a2418"/></g>')

def build():
    s = f'<rect width="{MW}" height="{MH}" fill="#6fb3d6"/>'
    s += "".join(f'<path d="M{R.uniform(0, MW):.0f},{R.uniform(0, MH):.0f} q14,-6 28,0" stroke="#9fd0ea" stroke-width="3" fill="none"/>' for _ in range(120))
    # ice floes
    for _ in range(14):
        x, y = R.choice([(R.uniform(0, 140), R.uniform(0, MH)), (R.uniform(940, MW), R.uniform(0, MH)), (R.uniform(0, MW), R.uniform(0, 160)), (R.uniform(0, 700), R.uniform(1300, MH))])
        rx = R.uniform(18, 46)
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{rx * 0.5:.0f}" fill="#eef6fb" stroke="#cfe2ee" stroke-width="3"/>'
    for _ in range(40):
        ANIM["glints"].append([round(R.uniform(20, MW - 20)), round(R.choice([R.uniform(1240, MH - 20), R.uniform(10, 150)]))])
    # island with a shore
    s += f'<path d="{ISLAND}" fill="#cfe2ee" transform="translate(6,10)"/>'
    s += f'<path d="{ISLAND}" fill="#f2f6f9" stroke="#dbe7ef" stroke-width="8"/>'
    s += "".join(f'<ellipse cx="{R.uniform(150, 950):.0f}" cy="{R.uniform(250, 1180):.0f}" rx="{R.uniform(40, 110):.0f}" ry="{R.uniform(14, 30):.0f}" fill="#e6eef4"/>' for _ in range(30))
    # mountains along the top
    for x, h in [(200, 150), (330, 190), (760, 170), (900, 140)]:
        s += f'<path d="M{x - 110},{300} L{x},{300 - h} L{x + 110},{300} Z" fill="#c9d9e6"/><path d="M{x},{300 - h} L{x + 110},{300} L{x + 20},{300} Z" fill="#b3c6d6"/>'
        s += f'<path d="M{x - 34},{300 - h * 0.7} L{x},{300 - h} L{x + 34},{300 - h * 0.7} L{x + 14},{300 - h * 0.62} L{x},{300 - h * 0.72} L{x - 14},{300 - h * 0.62} Z" fill="#ffffff"/>'
    # paths
    paths = PATHS
    for d in paths: s += f'<path d="{d}" stroke="#d8c2a0" stroke-width="26" fill="none" stroke-linecap="round"/>'
    for d in paths: s += f'<path d="{d}" stroke="#e9dcc6" stroke-width="16" fill="none" stroke-linecap="round"/>'
    # runway on the hill
    s += '<path d="M430,420 L690,420 L650,200 L470,200 Z" fill="#ffffff" stroke="#dbe7ef" stroke-width="4"/>'
    s += "".join(f'<circle cx="{470 + t * -40 + (0 if side < 0 else 180 + t * 80):.0f}" cy="{200 + t * 220:.0f}" r="5" fill="#ffd34d"/>' for t in [0, 0.25, 0.5, 0.75, 1] for side in (-1, 1))
    s += '<path d="M560,210 V410" stroke="#e1ebf2" stroke-width="6" stroke-dasharray="18 14"/>'
    s += '<g transform="translate(560,300) scale(0.9)"><path d="M-46,20 H40 Q60,20 56,0 M-46,20 Q-58,18 -54,8" stroke="url(#brass)" stroke-width="5" fill="none"/><path d="M-44,10 H30 Q56,-14 46,-26 Q30,-12 16,-12 H-30 Q-48,-26 -56,-12 Q-56,2 -44,10 Z" fill="#d6283e"/></g>'
    # frozen pond
    s += '<ellipse cx="300" cy="960" rx="120" ry="60" fill="#bfe1f2" stroke="#e8f4fb" stroke-width="6"/><path d="M220,950 q40,-20 80,0 t80,0" stroke="#e8f4fb" stroke-width="3" fill="none"/>'
    # forests
    trees = []
    pts = [p for d in paths for p in town.sample_path(d, 8)]
    for _ in range(170):
        x, y = R.uniform(110, 980), R.uniform(330, 1200)
        if any(math.hypot(x - sx, y - sy) < 150 for sx, sy in SPOTS.values()): continue
        if math.hypot((x - 300) / 140, (y - 960) / 80) < 1: continue
        if any(math.hypot(x - px, y - py) < 30 for px, py in pts) or math.hypot(x - 420, y - 840) < 50: continue
        trees.append((x, y))
    # places
    places = [
        (650, building(270, 690, 120, 70, "#f3e1c8", "#e3263c", windows=3, stripes=True)),       # Mrs. Claus's cottage
        (680, building(830, 690, 150, 80, "#b5553c", "#7d4a2c", windows=2) + '<path d="M800,690 v-34 h30 v34" fill="#5b3220"/>'),  # stables
        (990, building(560, 990, 190, 100, "#d6283e", "#2f7d43", windows=4)),                    # workshop
        (1000, building(830, 1000, 120, 66, "#ffe3a8", "#2f7d43", windows=2, stripes=True)),   # Tinsel's toy shop
    ]
    items = [(y, town.tree(x, y, R.uniform(0.75, 1.15), "pine")) for x, y in trees] + places
    items.append((850, pole(420, 850)))
    for _, svgp in sorted(items, key=lambda t: t[0]): s += svgp
    # dock and seaplane
    s += '<rect x="700" y="1230" width="40" height="110" fill="#8a5a3c"/><rect x="700" y="1330" width="170" height="24" fill="#8a5a3c"/>'
    s += "".join(f'<path d="M{x},1240 V1354" stroke="#6b4630" stroke-width="2"/>' for x in range(700, 870, 12) if x < 742)
    s += plane(820, 1300)
    return svg(s, MW, MH)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    w, h = int(MW * SCALE), int(MH * SCALE)
    with tempfile.TemporaryDirectory() as d:
        render([(build(), os.path.join(d, "np.png"), w, h)])
        im = Image.open(os.path.join(d, "np.png")).convert("RGB")
        im.save(os.path.join(OUT, "northpole.webp"), "WEBP", quality=86, method=6)
        if len(sys.argv) > 1: im.resize((675, 938)).save(os.path.join(sys.argv[1], "northpole_map.png"))
    sc = lambda p: [round(v * SCALE) for v in p]
    json.dump({"w": w, "h": h, "spots": {k: sc(v) for k, v in SPOTS.items()},
               "anims": {"smoke": [sc(p) for p in ANIM["smoke"]], "glints": [sc(p) for p in ANIM["glints"]], "lights": [sc(p) for p in ANIM["lights"]]}},
              open(os.path.join(OUT, "northpole.json"), "w"), indent=1)
    print("northpole map", os.path.getsize(os.path.join(OUT, "northpole.webp")) // 1024, "KB")
