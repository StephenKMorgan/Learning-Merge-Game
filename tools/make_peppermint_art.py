"""Draws the North Pole peppermint chain and the keepsake cookies (no emoji for these) in a glossy style that sits
next to the Fluent 3D emoji. Rendered with Chromium (tools/scenes/render.js). Output: 256px PNGs, converted to WebP
by prepare_art.py.   Run: python3 tools/make_peppermint_art.py <out_dir>"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes"))
from render import render

DEFS = """
<radialGradient id="mint" cx="0.38" cy="0.32" r="0.8"><stop offset="0" stop-color="#ffffff"/><stop offset="0.7" stop-color="#f3f0f2"/><stop offset="1" stop-color="#d9cfd6"/></radialGradient>
<radialGradient id="red" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#ff6b78"/><stop offset="0.6" stop-color="#e3263c"/><stop offset="1" stop-color="#a5102a"/></radialGradient>
<radialGradient id="dough" cx="0.38" cy="0.32" r="0.85"><stop offset="0" stop-color="#ffd9a0"/><stop offset="0.65" stop-color="#e8a659"/><stop offset="1" stop-color="#b8702c"/></radialGradient>
<radialGradient id="icing" cx="0.38" cy="0.3" r="0.9"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e8eef6"/></radialGradient>
<radialGradient id="gloss" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fff" stop-opacity="0.85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<radialGradient id="shadow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#3a1a10" stop-opacity="0.35"/><stop offset="1" stop-color="#3a1a10" stop-opacity="0"/></radialGradient>
<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe680"/><stop offset="0.5" stop-color="#f2b824"/><stop offset="1" stop-color="#b9770c"/></linearGradient>
<linearGradient id="tin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff5d6c"/><stop offset="0.55" stop-color="#d91f36"/><stop offset="1" stop-color="#8f0f22"/></linearGradient>
<linearGradient id="mug" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b3182c"/><stop offset="0.35" stop-color="#ff5466"/><stop offset="1" stop-color="#a5102a"/></linearGradient>
<linearGradient id="plate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c8d6e6"/></linearGradient>
"""

def doc(body, w=256):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w}" viewBox="0 0 256 256"><defs>{DEFS}</defs>{body}</svg>'

def shadow(cx, cy, rx, ry=None):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry or rx * 0.22}" fill="url(#shadow)"/>'

def gloss(cx, cy, rx, ry, rot=-25):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#gloss)" transform="rotate({rot} {cx} {cy})"/>'

def swirl(cx, cy, r, n=8, twist=0.55, wrap=True):
    """A starlight peppermint: red and white curved wedges."""
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#mint)"/>'
    for i in range(n):
        if i % 2: continue
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        p0 = (cx + r * 0.96 * math.cos(a0), cy + r * 0.96 * math.sin(a0))
        p1 = (cx + r * 0.96 * math.cos(a1), cy + r * 0.96 * math.sin(a1))
        c0 = (cx + r * 0.6 * math.cos(a0 + twist), cy + r * 0.6 * math.sin(a0 + twist))
        c1 = (cx + r * 0.6 * math.cos(a1 + twist), cy + r * 0.6 * math.sin(a1 + twist))
        s += (f'<path d="M{cx},{cy} Q{c0[0]:.1f},{c0[1]:.1f} {p0[0]:.1f},{p0[1]:.1f} A{r*0.96},{r*0.96} 0 0 1 {p1[0]:.1f},{p1[1]:.1f} '
              f'Q{c1[0]:.1f},{c1[1]:.1f} {cx},{cy} Z" fill="url(#red)"/>')
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#cdbfc8" stroke-width="{r*0.05:.1f}"/>'
    s += gloss(cx - r * 0.3, cy - r * 0.38, r * 0.45, r * 0.2)
    return s

def peppermint():
    wrap = ('<path d="M40,128 L8,96 Q2,128 8,160 Z" fill="#e9f6ff" opacity="0.85" stroke="#bcd8ea" stroke-width="3"/>'
            '<path d="M216,128 L248,96 Q254,128 248,160 Z" fill="#e9f6ff" opacity="0.85" stroke="#bcd8ea" stroke-width="3"/>')
    return doc(shadow(128, 214, 84) + wrap + swirl(128, 128, 84))

def cane_path():
    return "M150,236 L150,92 A42,42 0 0 0 66,92 L66,112"

def candy_cane():
    p = cane_path()
    s = shadow(130, 238, 60)
    s += f'<path d="{p}" fill="none" stroke="#a3132a" stroke-width="40" stroke-linecap="round"/>'
    s += f'<path d="{p}" fill="none" stroke="#fff6f8" stroke-width="34" stroke-linecap="round"/>'
    s += '<clipPath id="cc"><path d="' + p + '" fill="none" stroke="#000" stroke-width="34" stroke-linecap="round"/></clipPath>'
    # diagonal stripes clipped to the stroke: build as a mask using stroke
    s += '<mask id="cm"><path d="' + p + '" fill="none" stroke="#fff" stroke-width="34" stroke-linecap="round"/></mask>'
    stripes = "".join(f'<rect x="{-60 + i * 30}" y="-40" width="13" height="400" fill="#e3263c" transform="rotate(35 128 128)"/>' for i in range(14))
    s += f'<g mask="url(#cm)">{stripes}</g>'
    s += f'<path d="{p}" fill="none" stroke="#fff" stroke-opacity="0.55" stroke-width="7" stroke-linecap="round" transform="translate(-8,-6)"/>'
    return doc(s)

def cookie(cx, cy, r, icing=True, bits=True, center=True):
    s = f'<circle cx="{cx}" cy="{cy + r * 0.08}" r="{r}" fill="#9c5a22"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#dough)"/>'
    if icing:
        s += f'<path d="M{cx - r * 0.78},{cy} ' + " ".join(
            f'Q{cx + r * 0.86 * math.cos(a + 0.2):.1f},{cy + r * 0.86 * math.sin(a + 0.2):.1f} {cx + r * 0.78 * math.cos(a + 0.4):.1f},{cy + r * 0.78 * math.sin(a + 0.4):.1f}'
            for a in [math.pi + i * 0.4 for i in range(16)]) + ' Z" fill="url(#icing)"/>'
    if bits:
        import random
        R = random.Random(int(cx * 7 + cy))
        for _ in range(16):
            a = R.uniform(0, 2 * math.pi); d = R.uniform(0.15, 0.68) * r
            x, y = cx + d * math.cos(a), cy + d * math.sin(a)
            s += f'<rect x="{x:.1f}" y="{y:.1f}" width="{r*0.1:.1f}" height="{r*0.06:.1f}" rx="2" fill="#e3263c" transform="rotate({R.randint(0,180)} {x:.1f} {y:.1f})"/>'
    if center:
        s += swirl(cx, cy, r * 0.32, n=6)
    s += gloss(cx - r * 0.35, cy - r * 0.45, r * 0.4, r * 0.15)
    return s

def peppermint_cookie():
    return doc(shadow(128, 212, 92) + cookie(128, 124, 92))

def peppermint_cocoa():
    s = shadow(128, 226, 90)
    s += '<path d="M180,110 Q236,112 230,150 Q224,190 176,186" fill="none" stroke="#a5102a" stroke-width="20"/>'
    s += '<path d="M52,92 L62,212 Q64,226 80,226 L160,226 Q176,226 178,212 L188,92 Z" fill="url(#mug)"/>'
    for i in range(4):
        s += f'<path d="M{70 + i * 32},150 l8,-12 8,12 -8,12 z" fill="#ffffff" opacity="0.9"/>'
    s += '<ellipse cx="120" cy="92" rx="68" ry="16" fill="#6b3a1e"/>'
    s += '<path d="M60,92 Q58,60 90,62 Q96,36 124,44 Q150,30 160,58 Q190,58 182,92 Z" fill="url(#icing)"/>'
    for (x, y) in [(96, 64), (120, 52), (146, 66), (110, 80), (138, 82)]:
        s += f'<rect x="{x}" y="{y}" width="9" height="5" rx="2" fill="#e3263c" transform="rotate({x % 90} {x} {y})"/>'
    # candy cane stirrer
    s += '<path d="M150,96 L150,30 A16,16 0 0 1 182,30 L182,40" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>'
    s += '<path d="M150,96 L150,30 A16,16 0 0 1 182,30 L182,40" fill="none" stroke="#e3263c" stroke-width="12" stroke-linecap="round" stroke-dasharray="7 7"/>'
    s += gloss(84, 150, 10, 46, 0)
    return doc(s)

def peppermint_plate():
    s = shadow(128, 216, 112)
    s += '<ellipse cx="128" cy="180" rx="116" ry="34" fill="#a9bbd0"/><ellipse cx="128" cy="174" rx="116" ry="34" fill="url(#plate)"/>'
    s += '<ellipse cx="128" cy="174" rx="88" ry="22" fill="#eef4fa"/>'
    s += cookie(72, 150, 44) + cookie(184, 150, 44) + cookie(128, 120, 50)
    # a little sprig of holly
    s += '<path d="M168,70 q16,-10 30,0 q-14,6 -30,0z" fill="#2f9a55"/><path d="M168,70 q-6,-16 4,-28 q4,14 -4,28z" fill="#2f9a55"/>'
    s += '<circle cx="166" cy="72" r="6" fill="#e3263c"/><circle cx="175" cy="76" r="6" fill="#e3263c"/>'
    return doc(s)

def cookie_tin():
    s = shadow(128, 228, 104)
    s += '<path d="M32,120 L36,206 Q128,236 220,206 L224,120 Z" fill="url(#tin)"/>'
    s += '<ellipse cx="128" cy="120" rx="96" ry="26" fill="#7d0c1c"/>'
    # cookies peeking out
    s += cookie(92, 104, 34, center=False) + cookie(150, 98, 38)
    # lid leaning behind? no: a gold band and a bow
    s += '<path d="M34,150 Q128,176 222,150 L222,168 Q128,194 34,168 Z" fill="url(#gold)"/>'
    for x in range(52, 216, 26):
        s += f'<circle cx="{x}" cy="{196 + 8 * math.sin((x - 128) / 70)}" r="5" fill="#ffffff" opacity="0.85"/>'
    s += '<path d="M128,166 q-40,-26 -44,6 q6,14 44,-6z" fill="#2f9a55"/><path d="M128,166 q40,-26 44,6 q-6,14 -44,-6z" fill="#2f9a55"/>'
    s += '<circle cx="128" cy="166" r="10" fill="#1f7a40"/>'
    s += gloss(70, 140, 12, 30, 10)
    return doc(s)

# ------------------------------------------------------------------ keepsake cookies

def emblem(kind):
    if kind == "frosty":
        arms = "".join(f'<g transform="rotate({a} 128 128)"><path d="M128,128 L128,68 M128,86 l-14,-12 M128,86 l14,-12 M128,104 l-10,-9 M128,104 l10,-9" stroke="#ffffff" stroke-width="8" stroke-linecap="round" fill="none"/></g>' for a in range(0, 360, 60))
        return arms + '<circle cx="128" cy="128" r="9" fill="#fff"/>'
    if kind == "northpole":
        return swirl(128, 128, 46, n=8) + ('<path d="M150,186 L150,150 A14,14 0 0 0 122,150" fill="none" stroke="#fff" stroke-width="0"/>')
    if kind == "sweetheart":
        return '<path d="M128,176 C70,136 82,84 116,92 Q128,96 128,110 Q128,96 140,92 C174,84 186,136 128,176 Z" fill="#ff4f8b" stroke="#fff" stroke-width="6"/>'
    if kind == "spring":
        petals = "".join(f'<ellipse cx="128" cy="98" rx="16" ry="28" fill="#ffffff" transform="rotate({a} 128 128)"/>' for a in range(0, 360, 60))
        return petals + '<circle cx="128" cy="128" r="16" fill="#ffd34d"/>'
    if kind == "summer":
        return ('<circle cx="128" cy="112" r="30" fill="#ffd34d"/>' +
                '<path d="M70,160 q14,-18 29,0 t29,0 t29,0 t29,0" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/>' +
                '<path d="M76,180 q12,-14 26,0 t26,0 t26,0 t26,0" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity="0.8"/>')
    if kind == "spooky":
        return ('<circle cx="128" cy="128" r="40" fill="#ffe680"/><circle cx="146" cy="116" r="36" fill="#7a4dc9"/>' +
                "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff"/>' for x, y in [(96, 84), (170, 160), (84, 150)]))
    if kind == "harvest":
        return ('<path d="M128,184 L128,150 M128,150 L90,160 L98,140 L72,124 L94,118 L86,94 L108,104 L112,80 L128,96 L144,80 L148,104 L170,94 L162,118 L184,124 L158,140 L166,160 Z" '
                'fill="#ffb347" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>')
    return ""

KEEPSAKE_COLORS = {"frosty": ("#7cc4ff", "#2f80ed"), "northpole": ("#7fd6a3", "#21915a"), "sweetheart": ("#ffc1d6", "#e83e8c"),
                   "spring": ("#b6efa8", "#34a853"), "summer": ("#8fe3f5", "#0098c7"), "spooky": ("#c9a6ff", "#6b3fb0"),
                   "harvest": ("#ffcf99", "#d9601a")}

def keepsake(kind):
    light, dark = KEEPSAKE_COLORS[kind]
    s = shadow(128, 228, 104)
    s += f'<radialGradient id="face" cx="0.38" cy="0.3" r="0.85"><stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{dark}"/></radialGradient>'
    # scalloped sugar cookie, like a challenge coin
    n = 18
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        rr = 112 if i % 2 == 0 else 104
        pts.append((128 + rr * math.cos(a), 124 + rr * math.sin(a)))
    d = "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
    s += f'<path d="{d}" fill="#a0611f" transform="translate(0,8)"/><path d="{d}" fill="url(#dough)" stroke="#c07a33" stroke-width="3" stroke-linejoin="round"/>'
    s += f'<circle cx="128" cy="124" r="86" fill="url(#face)"/>'
    s += "".join(f'<circle cx="{128 + 86 * math.cos(math.pi * i / 16):.1f}" cy="{124 + 86 * math.sin(math.pi * i / 16):.1f}" r="5.5" fill="#fff"/>' for i in range(32))
    s += f'<circle cx="128" cy="124" r="70" fill="none" stroke="#ffffff" stroke-opacity="0.5" stroke-width="3" stroke-dasharray="4 7"/>'
    s += f'<g transform="translate(0,-4)">{emblem(kind)}</g>'
    s += gloss(92, 72, 46, 16)
    return doc(s)

ITEMS = {"peppermint": peppermint, "candy_cane": candy_cane, "peppermint_cookie": peppermint_cookie,
         "peppermint_cocoa": peppermint_cocoa, "peppermint_plate": peppermint_plate, "cookie_tin": cookie_tin}
for k in KEEPSAKE_COLORS: ITEMS["keepsake_" + k] = (lambda k=k: keepsake(k))

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    render([(f(), os.path.join(os.path.abspath(out), n + ".png"), 256, 256) for n, f in ITEMS.items()])
    print("drew", len(ITEMS), "images")
