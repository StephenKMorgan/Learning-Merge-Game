"""Draws the North Pole merge items that have no good emoji, in the same glossy style as make_peppermint_art.py, plus the
seaplane (side view with an open cockpit for Surf). The sleigh, reindeer and toy sack reuse the scene drawings in
tools/scenes/northpole.py so the board matches the story scenes.

Chains (Content.kt):
  toyshop    wood → np_wheels → np_toy_car → locomotive → np_wrapped_toy → np_gift_stack → np_toy_sack
  peppermint np_mint → peppermint → candy_cane → peppermint_cookie → np_cookie_stack → peppermint_plate → cookie_tin
  reindeer   bell → np_bells → np_bell_strap → np_harness → np_sleigh → np_sleigh_ready → np_sleigh_team

Run: python3 tools/make_northpole_art.py <out_dir>   (prepare_art.py runs it and converts to WebP)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "scenes"))
sys.path.insert(0, HERE)
from render import render
import make_peppermint_art as pm
from make_peppermint_art import doc, shadow, gloss, cookie
import common
import northpole as np_scene

EXTRA = """
<radialGradient id="wheel" cx="0.4" cy="0.35" r="0.8"><stop offset="0" stop-color="#f3c98e"/><stop offset="0.7" stop-color="#d49a5a"/><stop offset="1" stop-color="#9a6234"/></radialGradient>
<linearGradient id="woodbar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6b77c"/><stop offset="1" stop-color="#a86f3e"/></linearGradient>
<radialGradient id="bellg" cx="0.35" cy="0.3" r="0.9"><stop offset="0" stop-color="#fff2a8"/><stop offset="0.5" stop-color="#f2b824"/><stop offset="1" stop-color="#9c6208"/></radialGradient>
<linearGradient id="leather" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2475a"/><stop offset="1" stop-color="#8f1426"/></linearGradient>
<linearGradient id="plane" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff6b78"/><stop offset="0.6" stop-color="#e3263c"/><stop offset="1" stop-color="#a5102a"/></linearGradient>
<linearGradient id="float" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#b9c8d8"/></linearGradient>
"""
pm.DEFS += EXTRA

def scene_doc(body, x, y, size):
    """An item drawn with the scene helpers: the box (x, y, size) of scene space fills the 256px tile."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="{x} {y} {size} {size}">'
            f'{common.DEFS}{body}</svg>')

# ------------------------------------------------------------------ toy bench

def wheel(cx, cy, r):
    s = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#wheel)" stroke="#7d4a24" stroke-width="{r * 0.12}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.62}" fill="none" stroke="#b47a44" stroke-width="{r * 0.06}" opacity="0.7"/>'
    for a in range(0, 360, 60):
        s += f'<path d="M{cx},{cy} l0,{-r * 0.62}" stroke="#9a6234" stroke-width="{r * 0.1}" stroke-linecap="round" transform="rotate({a} {cx} {cy})"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.2}" fill="#e3263c" stroke="#7d0c1c" stroke-width="{r * 0.05}"/>'
    return s + gloss(cx - r * 0.35, cy - r * 0.4, r * 0.28, r * 0.14)

def np_wheels():
    s = shadow(128, 214, 100)
    s += '<rect x="58" y="146" width="140" height="16" rx="8" fill="url(#woodbar)"/>'
    s += wheel(70, 150, 56) + wheel(186, 150, 56)
    return doc(s)

def np_toy_car():
    s = shadow(128, 222, 112)
    s += '<path d="M28,150 Q28,120 58,118 L198,118 Q230,120 230,152 L230,182 Q230,190 222,190 L36,190 Q28,190 28,182 Z" fill="url(#red)"/>'
    s += '<path d="M76,118 L96,74 Q100,66 110,66 L166,66 Q176,66 180,74 L198,118 Z" fill="url(#woodbar)"/>'
    s += '<path d="M104,110 L114,82 L134,82 L134,110 Z M144,110 L144,82 L164,82 L178,110 Z" fill="#bfe6ff"/>'
    s += '<rect x="214" y="138" width="16" height="14" rx="4" fill="#ffd34d"/>'
    s += '<path d="M40,160 H220" stroke="#ffffff" stroke-width="6" stroke-dasharray="14 10" opacity="0.8"/>'
    s += wheel(76, 192, 32) + wheel(184, 192, 32)
    s += gloss(70, 132, 26, 8, 0)
    return doc(s)

def box(x, y, w, h, c, dark, rib):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{c}"/>'
    s += f'<rect x="{x}" y="{y + h * 0.72}" width="{w}" height="{h * 0.28}" rx="8" fill="{dark}" opacity="0.35"/>'
    s += f'<rect x="{x + w / 2 - w * 0.07}" y="{y}" width="{w * 0.14}" height="{h}" fill="{rib}"/>'
    return s + gloss(x + w * 0.25, y + h * 0.25, w * 0.14, h * 0.08)

def bow(cx, cy, r, c):
    return (f'<path d="M{cx},{cy} q{-r * 1.6},{-r * 1.4} {-r * 1.5},{r * 0.1} q{r * 0.5},{r * 0.6} {r * 1.5},{-r * 0.1}z" fill="{c}"/>'
            f'<path d="M{cx},{cy} q{r * 1.6},{-r * 1.4} {r * 1.5},{r * 0.1} q{-r * 0.5},{r * 0.6} {-r * 1.5},{-r * 0.1}z" fill="{c}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.35}" fill="{c}" stroke="#00000022"/>')

def np_gift_stack():
    s = shadow(128, 228, 110)
    s += box(30, 140, 112, 84, "#2f9a55", "#0d4a24", "#ffd34d") + box(130, 150, 96, 74, "#4f7dff", "#1a3a99", "#ffffff")
    s += bow(86, 140, 18, "#ffd34d") + bow(178, 150, 16, "#ffffff")
    s += box(72, 64, 104, 80, "#e3263c", "#7d0c1c", "#ffffff") + bow(124, 64, 22, "#ffffff")
    return doc(s)

def np_toy_sack():
    s = shadow(128, 234, 104)
    # toys peeking out of the top
    s += box(60, 40, 64, 56, "#4f7dff", "#1a3a99", "#ffffff") + bow(92, 40, 12, "#ffffff")
    s += box(128, 26, 72, 66, "#2f9a55", "#0d4a24", "#ffd34d") + bow(164, 26, 14, "#ffd34d")
    s += '<path d="M112,96 L112,30 A14,14 0 0 1 140,30" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'
    s += '<path d="M112,96 L112,30 A14,14 0 0 1 140,30" fill="none" stroke="#e3263c" stroke-width="10" stroke-linecap="round" stroke-dasharray="6 6"/>'
    # the sack
    s += '<path d="M54,96 Q16,150 30,196 Q44,232 128,232 Q212,232 226,196 Q240,150 202,96 Q128,80 54,96 Z" fill="url(#red)"/>'
    s += '<path d="M54,96 Q128,118 202,96 Q206,84 196,80 Q128,98 60,80 Q50,84 54,96 Z" fill="#fff6e8"/>'
    s += '<path d="M60,104 Q128,124 196,104" stroke="url(#gold)" stroke-width="10" fill="none" stroke-linecap="round"/>'
    s += '<path d="M150,114 q10,30 -4,52 M156,114 q22,24 20,50" stroke="url(#gold)" stroke-width="7" fill="none" stroke-linecap="round"/>'
    s += '<circle cx="146" cy="168" r="8" fill="url(#gold)"/><circle cx="176" cy="166" r="8" fill="url(#gold)"/>'
    s += '<path d="M78,160 l6,14 l15,2 l-11,10 l3,15 l-13,-7 l-13,7 l3,-15 l-11,-10 l15,-2 Z" fill="#ffd34d" opacity="0.9"/>'
    s += gloss(70, 150, 14, 40, 10)
    return doc(s)

# ------------------------------------------------------------------ peppermint

def np_cookie_stack():
    s = shadow(128, 226, 100)
    for i, y in enumerate([196, 168, 140, 112]):
        s += f'<ellipse cx="128" cy="{y + 10}" rx="84" ry="26" fill="#9a5a22"/>'
        s += f'<ellipse cx="128" cy="{y}" rx="84" ry="26" fill="url(#dough)"/>'
    s += f'<ellipse cx="128" cy="108" rx="66" ry="18" fill="url(#icing)"/>'
    s += pm.swirl(128, 104, 22).replace('<circle', '<circle transform="matrix(1,0,0,0.45,0,57)"', 1)
    for x, y, c in [(86, 106, "#e3263c"), (166, 102, "#2f9a55"), (110, 118, "#e3263c"), (150, 118, "#ffffff")]:
        s += f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>'
    s += '<path d="M44,170 Q128,206 212,170" stroke="#e3263c" stroke-width="10" fill="none"/>' + bow(128, 186, 16, "#e3263c")
    return doc(s)

# ------------------------------------------------------------------ sleigh gear

def bell_shape(cx, cy, r, rot=0):
    return (f'<g transform="rotate({rot} {cx} {cy})">'
            f'<path d="M{cx - r},{cy + r * 0.7} Q{cx - r * 0.9},{cy - r * 0.9} {cx},{cy - r} Q{cx + r * 0.9},{cy - r * 0.9} {cx + r},{cy + r * 0.7} Z" fill="url(#bellg)"/>'
            f'<rect x="{cx - r * 1.1}" y="{cy + r * 0.6}" width="{r * 2.2}" height="{r * 0.28}" rx="{r * 0.14}" fill="#c98a12"/>'
            f'<circle cx="{cx}" cy="{cy + r * 0.98}" r="{r * 0.2}" fill="#9c6208"/>'
            f'<circle cx="{cx}" cy="{cy - r * 1.05}" r="{r * 0.16}" fill="none" stroke="#c98a12" stroke-width="{r * 0.1}"/>'
            f'{gloss(cx - r * 0.4, cy - r * 0.3, r * 0.18, r * 0.42, 15)}</g>')

def round_bell(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bellg)"/>'
            f'<path d="M{cx - r * 0.7},{cy + r * 0.15} H{cx + r * 0.7}" stroke="#9c6208" stroke-width="{r * 0.14}" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy + r * 0.45}" r="{r * 0.14}" fill="#7a4a06"/>{gloss(cx - r * 0.35, cy - r * 0.35, r * 0.28, r * 0.16)}')

def np_bells():
    s = shadow(128, 226, 90)
    s += bell_shape(92, 150, 50, -14) + bell_shape(166, 150, 50, 14)
    s += bow(128, 84, 28, "#e3263c")
    s += '<path d="M128,90 q-6,30 -10,52 M128,90 q6,30 10,52" stroke="#c21d34" stroke-width="8" fill="none" stroke-linecap="round"/>'
    s += '<path d="M118,60 q-6,-18 8,-22 q2,14 -8,22z M138,60 q8,-18 22,-12 q-8,12 -22,12z" fill="#2f9a55"/>'
    return doc(s)

def strap(path, width):
    return (f'<path d="{path}" stroke="#6b0a1a" stroke-width="{width + 6}" fill="none" stroke-linecap="round"/>'
            f'<path d="{path}" stroke="url(#leather)" stroke-width="{width}" fill="none" stroke-linecap="round"/>'
            f'<path d="{path}" stroke="#ffd34d" stroke-width="2.5" fill="none" stroke-dasharray="6 6" opacity="0.8"/>')

def np_bell_strap():
    s = shadow(128, 226, 104)
    p = "M30,96 Q128,226 226,96"
    s += strap(p, 30)
    for t in (0.15, 0.32, 0.5, 0.68, 0.85):
        x = (1 - t) ** 2 * 30 + 2 * (1 - t) * t * 128 + t * t * 226
        y = (1 - t) ** 2 * 96 + 2 * (1 - t) * t * 226 + t * t * 96
        s += round_bell(x, y + 2, 17)
    s += '<rect x="16" y="78" width="30" height="30" rx="6" fill="none" stroke="url(#gold)" stroke-width="7"/>'
    s += '<rect x="210" y="78" width="30" height="30" rx="6" fill="none" stroke="url(#gold)" stroke-width="7"/>'
    return doc(s)

def np_harness():
    s = shadow(128, 230, 96)
    # a padded collar (horseshoe) with bells, a buckle and the reins
    s += '<path d="M60,70 Q40,200 128,214 Q216,200 196,70" stroke="#6b0a1a" stroke-width="50" fill="none" stroke-linecap="round"/>'
    s += '<path d="M60,70 Q40,200 128,214 Q216,200 196,70" stroke="url(#leather)" stroke-width="42" fill="none" stroke-linecap="round"/>'
    s += '<path d="M60,70 Q40,200 128,214 Q216,200 196,70" stroke="#fff6e8" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.9"/>'
    s += '<path d="M60,70 Q40,200 128,214 Q216,200 196,70" stroke="#e3263c" stroke-width="4" fill="none" stroke-dasharray="4 10"/>'
    for x, y in [(58, 120), (80, 182), (128, 200), (176, 182), (198, 120)]:
        s += round_bell(x, y, 16)
    s += '<rect x="44" y="40" width="34" height="36" rx="8" fill="none" stroke="url(#gold)" stroke-width="8"/>'
    s += '<rect x="178" y="40" width="34" height="36" rx="8" fill="none" stroke="url(#gold)" stroke-width="8"/>'
    s += '<path d="M128,214 Q128,240 150,246" stroke="#7d4a24" stroke-width="8" fill="none"/>'
    s += '<path d="M122,32 q-14,-22 6,-26 q4,16 -6,26z M134,32 q14,-22 26,-12 q-10,12 -26,12z" fill="#2f9a55"/><circle cx="128" cy="34" r="8" fill="#e3263c"/>'
    return doc(s)

def np_sleigh():
    return scene_doc(np_scene.sleigh(560, 640, 0.95), 345, 400, 440)

def np_sleigh_ready():
    body = np_scene.sleigh(560, 640, 0.95)
    body += np_scene.ln_sack(500, 560, 0.62)
    body += '<g filter="url(#shadow)"><path d="M720,470 V430" stroke="#3a2418" stroke-width="5"/>'
    body += '<rect x="706" y="430" width="28" height="34" rx="6" fill="#ffd34d" stroke="#a8701c" stroke-width="4"/>'
    body += '<circle cx="720" cy="447" r="26" fill="#fff3b0" opacity="0.45"/></g>'
    body += '<path d="M410,560 Q520,590 690,560 L680,600 Q520,620 420,600 Z" fill="#2f7d43" opacity="0.95"/>'
    return scene_doc(body, 345, 360, 440)

def np_sleigh_team():
    body = '<path d="M540,640 Q600,620 640,560" stroke="#7d4a24" stroke-width="6" fill="none"/>'
    body += np_scene.sleigh(420, 700, 0.6)
    body += np_scene.ln_sack(380, 650, 0.4)
    body += np_scene.reindeer(680, 620, 0.8, flying=True, blanket=True)
    body += "".join(f'<path d="M{x},{y} l5,12 l12,5 l-12,5 l-5,12 l-5,-12 l-12,-5 l12,-5 Z" fill="#fff6c8"/>' for x, y in [(330, 420), (560, 380), (840, 640)])
    return scene_doc(body, 290, 300, 570)

# ------------------------------------------------------------------ the seaplane

# Surf rides in the open cockpit: the app draws Surf's face behind the plane at this spot (fractions of the tile).
SEAPLANE_COCKPIT = (0.5, 0.35, 0.28)  # centre x, centre y, size

def seaplane():
    s = shadow(128, 236, 110)
    # floats and struts
    s += '<path d="M70,160 L84,206 M170,160 L160,206 M92,160 L100,206 M150,160 L144,206" stroke="#8a97a6" stroke-width="5"/>'
    s += '<path d="M30,206 Q30,196 44,196 L196,196 Q232,198 236,212 Q200,222 44,220 Q30,220 30,206 Z" fill="url(#float)" stroke="#8a97a6" stroke-width="3"/>'
    # tail
    s += '<path d="M32,84 L58,84 L74,128 L36,132 Q24,108 32,84 Z" fill="url(#plane)"/>'
    s += '<path d="M28,126 L82,124 L80,138 L30,138 Z" fill="#ffd34d"/>'
    # fuselage, with the cockpit opening cut out at the top (Surf sits in it)
    s += ('<path d="M40,118 Q48,98 90,98 L94,98 Q100,118 128,118 Q156,118 160,98 L200,98 Q236,100 240,134 Q236,166 200,168 '
          'L72,166 Q42,160 40,118 Z" fill="url(#plane)"/>')
    s += '<path d="M94,98 Q100,122 128,122 Q156,122 160,98" stroke="#7d0c1c" stroke-width="5" fill="none"/>'
    s += '<path d="M150,92 L160,98 L188,98 L180,84 Z" fill="#bfe6ff" stroke="#ffffff" stroke-width="3"/>'
    s += '<path d="M48,140 L232,140" stroke="#ffffff" stroke-width="8"/>'
    s += '<circle cx="196" cy="124" r="7" fill="#bfe6ff" stroke="#ffffff" stroke-width="3"/>'
    # low wing (seen edge-on) and its strut
    s += '<path d="M60,150 L210,150 Q220,156 210,162 L60,162 Q52,156 60,150 Z" fill="#ffd34d" stroke="#c98a12" stroke-width="3"/>'
    # nose and propeller
    s += '<path d="M236,112 Q252,134 236,156 Z" fill="#9aa8b6"/>'
    s += '<ellipse cx="248" cy="134" rx="5" ry="48" fill="#5b6672" opacity="0.55"/><circle cx="246" cy="134" r="7" fill="#3a2418"/>'
    s += gloss(206, 110, 18, 5, 0)
    return doc(s)


# ------------------------------------------------------------------ mint and the wrapped toy

pm.DEFS += """
<linearGradient id="mintleaf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#9df08e"/><stop offset="0.5" stop-color="#3fbf5f"/><stop offset="1" stop-color="#17803e"/></linearGradient>
<linearGradient id="mintdark" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6fd47a"/><stop offset="1" stop-color="#0f6a32"/></linearGradient>
<pattern id="stripes" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="22" height="22" fill="#e3263c"/><rect width="9" height="22" fill="#ffffff"/></pattern>
"""

def mint_leaf(bx, by, length, width, angle, fill="url(#mintleaf)"):
    """An ovate mint leaf with a toothed edge and deep veins, its base at (bx, by), pointing at `angle` degrees."""
    import math
    n = 34  # points per side; every other one sticks out a little for the toothed edge
    side_pts = lambda sgn: [(length * t, sgn * width * (math.sin(math.pi * t ** 0.8) ** 0.9) * (1.0 + (0.09 if (k % 2) else 0)))
                            for k, t in enumerate([j / n for j in range(n + 1)])]
    up = side_pts(1); down = side_pts(-1)[::-1]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in up + down) + " Z"
    veins = f'<path d="M0,0 Q{length * 0.5},{-width * 0.05} {length * 0.95},0" stroke="#0f6a32" stroke-width="3" fill="none" opacity="0.7"/>'
    for k in range(1, 5):
        x = length * k / 5.2
        w = width * math.sin(math.pi * ((k + 1) / 5.2) ** 0.8) * 0.62
        veins += f'<path d="M{x:.1f},0 Q{x + length * 0.1:.1f},{-w * 0.5:.1f} {x + length * 0.2:.1f},{-w:.1f} M{x:.1f},0 Q{x + length * 0.1:.1f},{w * 0.5:.1f} {x + length * 0.2:.1f},{w:.1f}" stroke="#0f6a32" stroke-width="2" fill="none" opacity="0.5"/>'
    return (f'<g transform="translate({bx},{by}) rotate({angle})"><path d="{d}" fill="{fill}" stroke="#137a3a" stroke-width="2" stroke-linejoin="round"/>'
            f'{veins}<ellipse cx="{length * 0.35}" cy="{-width * 0.35}" rx="{length * 0.18}" ry="{width * 0.12}" fill="#ffffff" opacity="0.35"/></g>')

def np_mint():
    s = shadow(128, 232, 70)
    s += '<path d="M128,234 Q122,160 132,40" stroke="#4a9a3a" stroke-width="9" fill="none" stroke-linecap="round"/>'
    s += mint_leaf(126, 196, 92, 34, 205, "url(#mintdark)") + mint_leaf(128, 196, 92, 34, -25, "url(#mintdark)")
    s += mint_leaf(126, 140, 80, 30, 215) + mint_leaf(129, 138, 80, 30, -35)
    s += mint_leaf(130, 86, 62, 24, 225) + mint_leaf(131, 84, 62, 24, -45)
    s += mint_leaf(132, 44, 46, 18, -90)
    return doc(s)

def np_wrapped_toy():
    s = shadow(128, 226, 100)
    s += '<rect x="40" y="96" width="176" height="126" rx="12" fill="url(#stripes)"/>'
    s += '<rect x="40" y="96" width="176" height="126" rx="12" fill="#000" opacity="0.06"/>'
    s += '<rect x="30" y="80" width="196" height="38" rx="10" fill="url(#stripes)" stroke="#b3182c" stroke-width="3"/>'
    s += '<rect x="114" y="80" width="28" height="142" fill="#2f9a55"/><rect x="40" y="148" width="176" height="22" fill="#2f9a55" opacity="0.0"/>'
    s += bow(128, 80, 30, "#2f9a55")
    # a gift tag on a string
    s += '<path d="M150,90 Q190,110 196,140" stroke="#d8c2a0" stroke-width="3" fill="none"/>'
    s += '<g transform="rotate(14 200 160)"><path d="M184,140 L220,140 L226,152 L226,186 L178,186 L178,152 Z" fill="#fff6e8" stroke="#c9a77a" stroke-width="3"/>'
    s += '<circle cx="202" cy="150" r="4" fill="#c9a77a"/><path d="M190,166 h24 M190,176 h16" stroke="#e3263c" stroke-width="4" stroke-linecap="round"/></g>'
    s += gloss(70, 120, 18, 8, 0)
    return doc(s)

ITEMS = {"np_mint": np_mint, "np_wrapped_toy": np_wrapped_toy, "np_wheels": np_wheels, "np_toy_car": np_toy_car, "np_gift_stack": np_gift_stack, "np_toy_sack": np_toy_sack,
         "np_cookie_stack": np_cookie_stack, "np_bells": np_bells, "np_bell_strap": np_bell_strap, "np_harness": np_harness,
         "np_sleigh": np_sleigh, "np_sleigh_ready": np_sleigh_ready, "np_sleigh_team": np_sleigh_team, "seaplane": seaplane}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    render([(f(), os.path.join(os.path.abspath(out), n + ".png"), 256, 256) for n, f in ITEMS.items()])
    print("drew", len(ITEMS), "images")
