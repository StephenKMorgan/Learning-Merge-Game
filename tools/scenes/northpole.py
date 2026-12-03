"""The North Pole trip: four scenes (workshop, Mrs. Claus's kitchen, reindeer stables, sleigh launch) and the
characters who live there (elves, Mrs. Claus, Santa, the lead reindeer). Each task has a layer shown on done:<task>.
A layer can also need two things: "done:a&undone:b" (the sleigh on the runway until it lifts off)."""
import math
from common import *

FLOOR = 620

# ---------------------------------------------------------------- characters

def face(cx, cy, r, cheeks="#ff9aa8", glasses=False, smile=True):
    s = (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#skin)"/>'
         f'<circle cx="{cx - r * 0.36}" cy="{cy - r * 0.05}" r="{r * 0.09}" fill="#3a2418"/>'
         f'<circle cx="{cx + r * 0.36}" cy="{cy - r * 0.05}" r="{r * 0.09}" fill="#3a2418"/>'
         f'<circle cx="{cx - r * 0.55}" cy="{cy + r * 0.28}" r="{r * 0.16}" fill="{cheeks}" opacity="0.7"/>'
         f'<circle cx="{cx + r * 0.55}" cy="{cy + r * 0.28}" r="{r * 0.16}" fill="{cheeks}" opacity="0.7"/>')
    if smile: s += f'<path d="M{cx - r * 0.25},{cy + r * 0.3} Q{cx},{cy + r * 0.55} {cx + r * 0.25},{cy + r * 0.3}" stroke="#7a3a2a" stroke-width="{r * 0.08}" fill="none" stroke-linecap="round"/>'
    if glasses:
        for dx in (-0.36, 0.36):
            s += f'<circle cx="{cx + r * dx}" cy="{cy - r * 0.05}" r="{r * 0.22}" fill="none" stroke="#b8860b" stroke-width="{r * 0.06}"/>'
        s += f'<path d="M{cx - r * 0.14},{cy - r * 0.05} H{cx + r * 0.14}" stroke="#b8860b" stroke-width="{r * 0.06}"/>'
    return s

def elf(cx, feet, s=1.0, tunic="#3fa35a", hat="#e3263c", hair="#c8732e", wave=False, flip=False):
    S = lambda v: v * s
    head = feet - S(250)
    g = f'<g transform="translate({cx},0) scale({-1 if flip else 1},1) translate({-cx},0)" filter="url(#shadow)">'
    # legs: striped stockings and curly shoes
    for dx in (-18, 18):
        x = cx + S(dx)
        g += f'<rect x="{x - S(9)}" y="{feet - S(80)}" width="{S(18)}" height="{S(70)}" fill="#ffffff"/>'
        g += "".join(f'<rect x="{x - S(9)}" y="{feet - S(80) + S(k * 16)}" width="{S(18)}" height="{S(8)}" fill="#e3263c"/>' for k in range(5))
        toe = 1 if dx > 0 else -1
        g += f'<path d="M{x - S(14)},{feet - S(6)} Q{x},{feet - S(18)} {x + toe * S(26)},{feet - S(14)} Q{x + toe * S(34)},{feet - S(24)} {x + toe * S(26)},{feet - S(28)} Q{x + toe * S(40)},{feet - S(26)} {x + toe * S(34)},{feet - S(10)} Q{x + toe * S(20)},{feet + S(2)} {x - S(14)},{feet - S(6)} Z" fill="#3a6b2a"/>'
    # tunic with zigzag hem, belt
    hem = " ".join(f"L{cx - S(56) + S(k * 14)},{feet - S(72) + (S(12) if k % 2 else 0)}" for k in range(9))
    g += f'<path d="M{cx - S(36)},{feet - S(190)} L{cx + S(36)},{feet - S(190)} L{cx + S(56)},{feet - S(72)} {hem} Z" fill="{tunic}"/>'
    g += f'<rect x="{cx - S(46)}" y="{feet - S(130)}" width="{S(92)}" height="{S(14)}" fill="#3a2418"/><rect x="{cx - S(10)}" y="{feet - S(133)}" width="{S(20)}" height="{S(20)}" rx="{S(3)}" fill="none" stroke="#ffd34d" stroke-width="{S(4)}"/>'
    # collar
    g += f'<path d="M{cx - S(40)},{feet - S(192)} L{cx - S(26)},{feet - S(172)} L{cx - S(12)},{feet - S(192)} L{cx},{feet - S(172)} L{cx + S(12)},{feet - S(192)} L{cx + S(26)},{feet - S(172)} L{cx + S(40)},{feet - S(192)} Z" fill="{hat}"/>'
    # arms
    if wave:
        g += f'<path d="M{cx + S(30)},{feet - S(180)} Q{cx + S(70)},{feet - S(220)} {cx + S(74)},{feet - S(262)}" stroke="{tunic}" stroke-width="{S(20)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(76)}" cy="{feet - S(270)}" r="{S(12)}" fill="url(#skin)"/>'
    else:
        g += f'<path d="M{cx + S(32)},{feet - S(180)} Q{cx + S(56)},{feet - S(140)} {cx + S(50)},{feet - S(110)}" stroke="{tunic}" stroke-width="{S(20)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(50)}" cy="{feet - S(104)}" r="{S(11)}" fill="url(#skin)"/>'
    g += f'<path d="M{cx - S(32)},{feet - S(180)} Q{cx - S(56)},{feet - S(140)} {cx - S(50)},{feet - S(110)}" stroke="{tunic}" stroke-width="{S(20)}" fill="none" stroke-linecap="round"/><circle cx="{cx - S(50)}" cy="{feet - S(104)}" r="{S(11)}" fill="url(#skin)"/>'
    # ears, hair, face
    r = S(46)
    g += f'<path d="M{cx - r * 0.9},{head} L{cx - r * 1.55},{head - r * 0.45} L{cx - r * 0.85},{head + r * 0.3} Z" fill="url(#skin)"/>'
    g += f'<path d="M{cx + r * 0.9},{head} L{cx + r * 1.55},{head - r * 0.45} L{cx + r * 0.85},{head + r * 0.3} Z" fill="url(#skin)"/>'
    g += f'<path d="M{cx - r},{head + r * 0.1} Q{cx - r * 1.1},{head - r * 0.8} {cx},{head - r * 0.9} Q{cx + r * 1.1},{head - r * 0.8} {cx + r},{head + r * 0.1} Z" fill="{hair}"/>'
    g += face(cx, head, r)
    # floppy hat with a bell
    g += f'<path d="M{cx - r * 1.02},{head - r * 0.45} Q{cx - r * 0.4},{head - r * 2.6} {cx + r * 1.5},{head - r * 1.9} Q{cx + r * 0.6},{head - r * 1.3} {cx + r * 1.02},{head - r * 0.45} Z" fill="{hat}"/>'
    g += f'<rect x="{cx - r * 1.1}" y="{head - r * 0.62}" width="{r * 2.2}" height="{r * 0.36}" rx="{r * 0.18}" fill="#ffffff"/>'
    g += f'<circle cx="{cx + r * 1.55}" cy="{head - r * 1.84}" r="{r * 0.2}" fill="url(#brass)"/>'
    return g + "</g>"

def mrs_claus(cx, feet, s=1.0, wave=True):
    S = lambda v: v * s
    head = feet - S(300)
    g = '<g filter="url(#shadow)">'
    g += f'<path d="M{cx - S(46)},{feet - S(240)} Q{cx - S(80)},{feet - S(60)} {cx - S(86)},{feet} L{cx + S(86)},{feet} Q{cx + S(80)},{feet - S(60)} {cx + S(46)},{feet - S(240)} Z" fill="#d6283e"/>'
    g += f'<path d="M{cx - S(86)},{feet} L{cx + S(86)},{feet} L{cx + S(86)},{feet - S(14)} Q{cx},{feet - S(4)} {cx - S(86)},{feet - S(14)} Z" fill="#ffffff"/>'
    # apron with a candy cane pocket
    g += f'<path d="M{cx - S(40)},{feet - S(200)} L{cx + S(40)},{feet - S(200)} L{cx + S(56)},{feet - S(30)} Q{cx},{feet - S(14)} {cx - S(56)},{feet - S(30)} Z" fill="#ffffff"/>'
    g += f'<path d="M{cx - S(54)},{feet - S(30)} Q{cx},{feet - S(14)} {cx + S(54)},{feet - S(30)}" stroke="#e3263c" stroke-width="{S(6)}" fill="none" stroke-dasharray="{S(8)} {S(8)}"/>'
    g += f'<path d="M{cx + S(12)},{feet - S(70)} L{cx + S(12)},{feet - S(120)} A{S(10)},{S(10)} 0 0 0 {cx - S(8)},{feet - S(120)}" stroke="#e3263c" stroke-width="{S(7)}" fill="none" stroke-linecap="round"/>'
    # arms
    g += f'<path d="M{cx - S(40)},{feet - S(230)} Q{cx - S(76)},{feet - S(170)} {cx - S(60)},{feet - S(130)}" stroke="#d6283e" stroke-width="{S(24)}" fill="none" stroke-linecap="round"/><circle cx="{cx - S(58)}" cy="{feet - S(124)}" r="{S(12)}" fill="url(#skin)"/>'
    if wave:
        g += f'<path d="M{cx + S(40)},{feet - S(230)} Q{cx + S(86)},{feet - S(270)} {cx + S(88)},{feet - S(320)}" stroke="#d6283e" stroke-width="{S(24)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(88)}" cy="{feet - S(330)}" r="{S(13)}" fill="url(#skin)"/>'
    else:
        g += f'<path d="M{cx + S(40)},{feet - S(230)} Q{cx + S(76)},{feet - S(170)} {cx + S(60)},{feet - S(130)}" stroke="#d6283e" stroke-width="{S(24)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(58)}" cy="{feet - S(124)}" r="{S(12)}" fill="url(#skin)"/>'
    g += f'<path d="M{cx - S(40)},{feet - S(244)} Q{cx},{feet - S(226)} {cx + S(40)},{feet - S(244)} L{cx + S(30)},{feet - S(256)} L{cx - S(30)},{feet - S(256)} Z" fill="#ffffff"/>'
    r = S(48)
    g += f'<circle cx="{cx}" cy="{head - r * 0.95}" r="{r * 0.45}" fill="#f4f1ee"/>'  # bun
    g += f'<path d="M{cx - r * 1.05},{head + r * 0.2} Q{cx - r * 1.2},{head - r * 1.05} {cx},{head - r * 1.0} Q{cx + r * 1.2},{head - r * 1.05} {cx + r * 1.05},{head + r * 0.2} Z" fill="#f4f1ee"/>'
    g += face(cx, head, r * 0.92, glasses=True)
    g += f'<path d="M{cx - r * 0.85},{head - r * 0.45} Q{cx},{head - r * 0.95} {cx + r * 0.85},{head - r * 0.45}" stroke="#e8e2dc" stroke-width="{S(10)}" fill="none"/>'
    return g + "</g>"

def santa(cx, feet, s=1.0, arm_out=False):
    S = lambda v: v * s
    head = feet - S(330)
    g = '<g filter="url(#shadow)">'
    for dx in (-30, 30):
        g += f'<rect x="{cx + S(dx) - S(18)}" y="{feet - S(90)}" width="{S(36)}" height="{S(80)}" fill="#c81f33"/>'
        g += f'<path d="M{cx + S(dx) - S(24)},{feet - S(34)} h{S(48)} v{S(26)} q0,{S(10)} -{S(10)},{S(10)} h-{S(42)} q-{S(8)},0 -{S(8)},-{S(10)} Z" fill="#2b1d17"/>'
    g += f'<ellipse cx="{cx}" cy="{feet - S(170)}" rx="{S(92)}" ry="{S(100)}" fill="#d6283e"/>'
    g += f'<rect x="{cx - S(8)}" y="{feet - S(270)}" width="{S(16)}" height="{S(190)}" fill="#ffffff"/>'
    g += f'<rect x="{cx - S(92)}" y="{feet - S(150)}" width="{S(184)}" height="{S(22)}" fill="#2b1d17"/><rect x="{cx - S(16)}" y="{feet - S(154)}" width="{S(32)}" height="{S(30)}" rx="{S(4)}" fill="none" stroke="#ffd34d" stroke-width="{S(6)}"/>'
    g += f'<path d="M{cx - S(90)},{feet - S(84)} Q{cx},{feet - S(60)} {cx + S(90)},{feet - S(84)}" stroke="#ffffff" stroke-width="{S(16)}" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M{cx - S(80)},{feet - S(230)} Q{cx - S(130)},{feet - S(170)} {cx - S(110)},{feet - S(120)}" stroke="#d6283e" stroke-width="{S(32)}" fill="none" stroke-linecap="round"/><circle cx="{cx - S(108)}" cy="{feet - S(112)}" r="{S(16)}" fill="#ffffff"/>'
    if arm_out:
        g += f'<path d="M{cx + S(80)},{feet - S(230)} Q{cx + S(140)},{feet - S(220)} {cx + S(160)},{feet - S(180)}" stroke="#d6283e" stroke-width="{S(32)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(164)}" cy="{feet - S(172)}" r="{S(16)}" fill="#ffffff"/>'
    else:
        g += f'<path d="M{cx + S(80)},{feet - S(230)} Q{cx + S(130)},{feet - S(170)} {cx + S(110)},{feet - S(120)}" stroke="#d6283e" stroke-width="{S(32)}" fill="none" stroke-linecap="round"/><circle cx="{cx + S(108)}" cy="{feet - S(112)}" r="{S(16)}" fill="#ffffff"/>'
    r = S(52)
    g += face(cx, head, r, glasses=True)
    # beard and moustache
    g += f'<path d="M{cx - r * 1.05},{head + r * 0.1} Q{cx - r * 1.1},{head + r * 1.9} {cx},{head + r * 2.2} Q{cx + r * 1.1},{head + r * 1.9} {cx + r * 1.05},{head + r * 0.1} Q{cx},{head + r * 0.6} {cx - r * 1.05},{head + r * 0.1} Z" fill="#f7f4f0"/>'
    g += f'<path d="M{cx},{head + r * 0.35} q-{r * 0.5},-{r * 0.2} -{r * 0.7},{r * 0.15} q{r * 0.4},{r * 0.1} {r * 0.7},-{r * 0.05} q{r * 0.3},{r * 0.15} {r * 0.7},{r * 0.05} q-{r * 0.2},-{r * 0.35} -{r * 0.7},-{r * 0.15} Z" fill="#ffffff"/>'
    g += f'<circle cx="{cx}" cy="{head + r * 0.18}" r="{r * 0.16}" fill="#f08a8a"/>'
    g += f'<path d="M{cx - r * 1.05},{head - r * 0.45} Q{cx - r * 0.2},{head - r * 2.3} {cx + r * 1.4},{head - r * 1.4} Q{cx + r * 0.8},{head - r * 0.9} {cx + r * 1.05},{head - r * 0.45} Z" fill="#d6283e"/>'
    g += f'<rect x="{cx - r * 1.15}" y="{head - r * 0.65}" width="{r * 2.3}" height="{r * 0.42}" rx="{r * 0.21}" fill="#ffffff"/><circle cx="{cx + r * 1.45}" cy="{head - r * 1.35}" r="{r * 0.26}" fill="#ffffff"/>'
    return g + "</g>"

def reindeer(cx, feet, s=1.0, scarf="#e3263c", flip=False, flying=False, blanket=False):
    S = lambda v: v * s
    g = f'<g transform="translate({cx},0) scale({-1 if flip else 1},1) translate({-cx},0)" filter="url(#shadow)">'
    body_y = feet - S(150)
    legs = [(-70, 0), (-40, 0), (50, 0), (80, 0)]
    for i, (dx, _) in enumerate(legs):
        x = cx + S(dx)
        if flying:
            g += f'<path d="M{x},{body_y + S(20)} L{x + S(30) * (1 if i < 2 else -1)},{body_y + S(90)}" stroke="#8a5530" stroke-width="{S(16)}" stroke-linecap="round"/>'
        else:
            g += f'<rect x="{x - S(8)}" y="{body_y + S(10)}" width="{S(16)}" height="{feet - body_y - S(14)}" rx="{S(6)}" fill="#8a5530"/><rect x="{x - S(10)}" y="{feet - S(16)}" width="{S(20)}" height="{S(16)}" rx="{S(4)}" fill="#3a2418"/>'
    g += f'<ellipse cx="{cx}" cy="{body_y}" rx="{S(115)}" ry="{S(62)}" fill="#a86a3a"/>'
    g += f'<ellipse cx="{cx + S(10)}" cy="{body_y + S(26)}" rx="{S(80)}" ry="{S(28)}" fill="#e8c9a0"/>'
    g += f'<ellipse cx="{cx - S(112)}" cy="{body_y - S(20)}" rx="{S(16)}" ry="{S(12)}" fill="#ffffff"/>'
    if blanket:
        g += f'<path d="M{cx - S(70)},{body_y - S(56)} Q{cx},{body_y - S(70)} {cx + S(60)},{body_y - S(56)} L{cx + S(66)},{body_y + S(30)} L{cx - S(76)},{body_y + S(30)} Z" fill="#c62f3c"/>'
        g += "".join(f'<path d="M{cx - S(70) + S(k * 34)},{body_y - S(60)} v{S(90)}" stroke="#2f7d43" stroke-width="{S(7)}"/>' for k in range(5))
        g += "".join(f'<path d="M{cx - S(74)},{body_y - S(40) + S(k * 30)} h{S(138)}" stroke="#ffd34d" stroke-width="{S(4)}"/>' for k in range(3))
    # neck + head
    hx, hy = cx + S(120), body_y - S(110)
    g += f'<path d="M{cx + S(70)},{body_y - S(30)} Q{cx + S(100)},{body_y - S(80)} {hx - S(10)},{hy + S(20)} L{hx + S(26)},{hy + S(36)} Q{cx + S(130)},{body_y - S(30)} {cx + S(100)},{body_y + S(10)} Z" fill="#a86a3a"/>'
    # antlers
    for side in (-1, 1):
        ax = hx + side * S(16)
        g += f'<path d="M{ax},{hy - S(30)} Q{ax + side * S(10)},{hy - S(80)} {ax + side * S(40)},{hy - S(110)} M{ax + side * S(8)},{hy - S(66)} L{ax + side * S(40)},{hy - S(70)} M{ax + side * S(24)},{hy - S(92)} L{ax + side * S(10)},{hy - S(120)}" stroke="#7a4a2a" stroke-width="{S(10)}" fill="none" stroke-linecap="round"/>'
    g += f'<ellipse cx="{hx}" cy="{hy}" rx="{S(42)}" ry="{S(38)}" fill="#a86a3a"/>'
    g += f'<ellipse cx="{hx + S(36)}" cy="{hy + S(14)}" rx="{S(28)}" ry="{S(22)}" fill="#c48a56"/>'
    g += f'<circle cx="{hx + S(60)}" cy="{hy + S(10)}" r="{S(11)}" fill="#3a2418"/>'
    g += f'<ellipse cx="{hx - S(34)}" cy="{hy - S(26)}" rx="{S(18)}" ry="{S(9)}" fill="#8a5530" transform="rotate(-30 {hx - S(34)} {hy - S(26)})"/>'
    g += f'<circle cx="{hx + S(10)}" cy="{hy - S(8)}" r="{S(7)}" fill="#2b1d17"/><circle cx="{hx + S(12)}" cy="{hy - S(10)}" r="{S(2.5)}" fill="#fff"/>'
    g += f'<path d="M{hx + S(30)},{hy + S(30)} q{S(14)},{S(6)} {S(26)},-{S(2)}" stroke="#5b3220" stroke-width="{S(3)}" fill="none"/>'
    if scarf:
        g += f'<path d="M{hx - S(50)},{hy + S(46)} Q{hx - S(10)},{hy + S(70)} {hx + S(26)},{hy + S(46)}" stroke="{scarf}" stroke-width="{S(20)}" fill="none" stroke-linecap="round"/>'
        g += f'<path d="M{hx - S(36)},{hy + S(56)} l-{S(14)},{S(56)} l{S(20)},{S(2)} z" fill="{scarf}"/>'
    return g + "</g>"

def lamp(x, y, s=1.0, lit=True):
    S = lambda v: v * s
    out = f'<path d="M{x},0 V{y}" stroke="#3a2418" stroke-width="3"/>'
    if lit: out += f'<circle cx="{x}" cy="{y + S(40)}" r="{S(120)}" fill="url(#glow)"/>'
    out += f'<path d="M{x - S(34)},{y + S(30)} L{x - S(20)},{y} L{x + S(20)},{y} L{x + S(34)},{y + S(30)} Z" fill="#2f7d43"/>'
    out += f'<ellipse cx="{x}" cy="{y + S(34)}" rx="{S(18)}" ry="{S(10)}" fill="{"#fff3b0" if lit else "#8a8a8a"}"/>'
    return out

def snow_dots(x0, y0, w, h, n=30, seed=3):
    import random
    R = random.Random(seed)
    return "".join(f'<circle cx="{x0 + R.random() * w:.0f}" cy="{y0 + R.random() * h:.0f}" r="{R.choice([2, 2.5, 3, 4])}" fill="#ffffff" opacity="{R.uniform(0.6, 1):.2f}"/>' for _ in range(n))

def aurora(x0, y0, w, h):
    return (f'<path d="M{x0},{y0 + h * 0.6} Q{x0 + w * 0.3},{y0 + h * 0.1} {x0 + w * 0.55},{y0 + h * 0.5} T{x0 + w},{y0 + h * 0.3}" stroke="#6fffc0" stroke-width="{h * 0.22}" fill="none" opacity="0.45" filter="url(#blur4)"/>'
            f'<path d="M{x0},{y0 + h * 0.8} Q{x0 + w * 0.35},{y0 + h * 0.35} {x0 + w * 0.6},{y0 + h * 0.7} T{x0 + w},{y0 + h * 0.55}" stroke="#b58cff" stroke-width="{h * 0.14}" fill="none" opacity="0.35" filter="url(#blur4)"/>')

def floor_planks():
    return "".join(f'<rect x="0" y="{FLOOR + i * 56 + i * i * 2}" width="{W}" height="{54 + i * 4}" fill="{"#8a5a3c" if i % 2 == 0 else "#7d5034"}"/>' for i in range(6)) + \
        f'<rect y="{FLOOR}" width="{W}" height="14" fill="#000" opacity="0.12"/>'

def gift(x, y, w, h, c, rib):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}"/>'
            f'<rect x="{x + w / 2 - 5}" y="{y}" width="10" height="{h}" fill="{rib}"/><rect x="{x}" y="{y + h / 2 - 4}" width="{w}" height="8" fill="{rib}"/>'
            f'<path d="M{x + w / 2},{y} q-16,-18 -20,-3 q7,5 20,3 q13,2 20,-3 q-4,-15 -20,3" fill="{rib}"/>')

# ---------------------------------------------------------------- 1. the elf workshop

def ws_base():
    beams = "".join(f'<rect x="{x}" y="0" width="34" height="70" fill="#6e3f26"/>' for x in range(40, W, 200))
    window = f'''
    <circle cx="560" cy="250" r="150" fill="#f2e2d2"/>
    <clipPath id="win"><circle cx="560" cy="250" r="132"/></clipPath>
    <g clip-path="url(#win)">
      <rect x="420" y="110" width="280" height="280" fill="#1f3566"/>
      {aurora(420, 140, 280, 120)}
      <path d="M420,330 Q500,300 580,326 Q640,304 700,320 L700,400 L420,400 Z" fill="#eef6ff"/>
      <path d="M470,330 l30,-60 l30,60 Z M600,322 l24,-48 l24,48 Z" fill="#2f7d43"/>
      {snow_dots(420, 120, 280, 200, 26, 5)}
    </g>
    <path d="M560,118 V382 M428,250 H692" stroke="#f2e2d2" stroke-width="10"/>
    <circle cx="560" cy="250" r="132" fill="url(#glass)" opacity="0.5"/>'''
    return f'''
    <rect width="{W}" height="{FLOOR}" fill="#f4dcb8"/>
    {"".join(f'<rect x="{x}" y="70" width="60" height="{FLOOR - 70}" fill="#efd2aa"/>' for x in range(0, W, 120))}
    <rect y="400" width="{W}" height="{FLOOR - 400}" fill="#c94a4a"/>
    {"".join(f'<rect x="{x}" y="400" width="8" height="{FLOOR - 400}" fill="#a83a3a"/>' for x in range(30, W, 90))}
    <rect y="392" width="{W}" height="16" fill="#ffffff"/>
    <rect width="{W}" height="70" fill="#7d4a2c"/>{beams}
    {window}
    {floor_planks()}
    '''

def ws_dark():
    return f'<rect width="{W}" height="{H}" fill="#0d1838" opacity="0.5"/>'

def ws_lamps():
    return "".join(lamp(x, 120, 1.0) for x in (200, 920)) + lamp(560, 70, 0.7)

def ws_bench(broken=False):
    if broken:
        return f'''<g filter="url(#shadow)">
        <rect x="140" y="640" width="24" height="120" fill="#7d4a2c"/>
        <rect x="120" y="600" width="340" height="26" rx="6" fill="url(#wood)" transform="rotate(14 290 613)"/>
        <rect x="400" y="770" width="120" height="22" rx="6" fill="#7d4a2c" transform="rotate(-20 460 780)"/>
        <circle cx="300" cy="790" r="10" fill="#c8a070"/><rect x="250" y="800" width="40" height="18" fill="#d9a066"/></g>'''
    blocks = "".join(f'<rect x="{x}" y="{y}" width="34" height="34" rx="4" fill="{c}"/><text x="{x + 17}" y="{y + 25}" font-family="Fredoka, Arial" font-weight="700" font-size="20" fill="#fff" text-anchor="middle">{t}</text>'
                     for x, y, c, t in [(180, 552, "#e3263c", "A"), (216, 552, "#3f7fd5", "B"), (198, 518, "#3fa35a", "C")])
    return f'''<g filter="url(#shadow)">
      <rect x="130" y="610" width="24" height="170" fill="#7d4a2c"/><rect x="436" y="610" width="24" height="170" fill="#7d4a2c"/>
      <rect x="130" y="720" width="330" height="16" fill="#6e3f26"/>
      <rect x="110" y="586" width="370" height="30" rx="8" fill="url(#woodLight)"/>
      {blocks}
      <rect x="290" y="560" width="70" height="26" rx="4" fill="#ff9f2e"/><circle cx="300" cy="586" r="9" fill="#3a2418"/><circle cx="350" cy="586" r="9" fill="#3a2418"/>
      <path d="M380,580 l50,-30" stroke="#8a5234" stroke-width="8" stroke-linecap="round"/><rect x="420" y="536" width="30" height="16" rx="3" fill="#8a8a96" transform="rotate(-30 435 544)"/>
      <path d="M160,250 H470" stroke="#7d4a2c" stroke-width="0"/>
    </g>'''

def ws_shelves():
    teddy = lambda x, y: (f'<circle cx="{x}" cy="{y}" r="22" fill="#b07148"/><circle cx="{x}" cy="{y - 30}" r="16" fill="#b07148"/>'
                          f'<circle cx="{x - 12}" cy="{y - 44}" r="6" fill="#b07148"/><circle cx="{x + 12}" cy="{y - 44}" r="6" fill="#b07148"/>'
                          f'<circle cx="{x}" cy="{y - 26}" r="5" fill="#e8c9a0"/><circle cx="{x - 5}" cy="{y - 33}" r="2" fill="#2b1d17"/><circle cx="{x + 5}" cy="{y - 33}" r="2" fill="#2b1d17"/>'
                          f'<path d="M{x - 10},{y - 14} l10,6 l10,-6" stroke="#e3263c" stroke-width="5" fill="none"/>')
    drum = lambda x, y: (f'<rect x="{x - 22}" y="{y - 30}" width="44" height="30" fill="#e3263c"/><ellipse cx="{x}" cy="{y - 30}" rx="22" ry="7" fill="#fff6e6"/>'
                         f'<path d="M{x - 22},{y - 26} l11,22 l11,-22 l11,22 l11,-22" stroke="#ffd34d" stroke-width="3" fill="none"/>')
    kite = lambda x, y, c: (f'<path d="M{x},{y - 56} l22,28 l-22,28 l-22,-28 Z" fill="{c}"/><path d="M{x},{y} q10,12 0,24 q-10,12 0,24" stroke="#ff6f9a" stroke-width="3" fill="none"/>')
    return f'''<g filter="url(#shadow)">
      <rect x="40" y="240" width="270" height="14" rx="4" fill="url(#wood)"/>
      <rect x="40" y="350" width="270" height="14" rx="4" fill="url(#wood)"/>
      {teddy(80, 236)}{teddy(150, 236)}{drum(220, 238)}{drum(274, 238)}
      {kite(90, 346, "#7aa0ff")}{kite(160, 346, "#ffd34d")}{kite(230, 346, "#6fcfb4")}{teddy(286, 346)}
    </g>'''

def ws_train():
    track = '<ellipse cx="700" cy="860" rx="330" ry="48" fill="none" stroke="#5b3220" stroke-width="16"/><ellipse cx="700" cy="860" rx="330" ry="48" fill="none" stroke="#c8a070" stroke-width="6" stroke-dasharray="4 14"/>'
    engine = '''<g>
      <rect x="560" y="850" width="120" height="56" rx="10" fill="#e3263c"/><rect x="636" y="814" width="50" height="50" rx="6" fill="#e3263c"/>
      <rect x="642" y="822" width="38" height="22" rx="4" fill="#bfe6ff"/><rect x="574" y="822" width="22" height="34" fill="#2b1d17"/>
      <path d="M568,822 h34 l-6,-12 h-22 z" fill="#2b1d17"/><circle cx="586" cy="796" r="12" fill="#ffffff" opacity="0.8"/><circle cx="602" cy="778" r="9" fill="#ffffff" opacity="0.6"/>
      <circle cx="590" cy="910" r="14" fill="#2b1d17"/><circle cx="650" cy="910" r="14" fill="#2b1d17"/><circle cx="590" cy="910" r="5" fill="#ffd34d"/><circle cx="650" cy="910" r="5" fill="#ffd34d"/>
      <path d="M686,890 l20,0" stroke="#2b1d17" stroke-width="6"/></g>'''
    cars = "".join(f'''<rect x="{x}" y="864" width="90" height="40" rx="8" fill="{c}"/>{gift(x + 14, 834, 30, 30, "#ffd34d", "#e3263c")}{gift(x + 50, 842, 26, 22, "#7aa0ff", "#ffffff")}
      <circle cx="{x + 20}" cy="908" r="11" fill="#2b1d17"/><circle cx="{x + 70}" cy="908" r="11" fill="#2b1d17"/>''' for x, c in [(706, "#3fa35a"), (806, "#3f7fd5")])
    return f'<g filter="url(#shadow)">{track}{engine}{cars}</g>'

def ws_wrap():
    rolls = "".join(f'<rect x="{x}" y="440" width="22" height="150" rx="8" fill="{c}"/>' + "".join(f'<circle cx="{x + 11}" cy="{460 + k * 30}" r="4" fill="#ffffff" opacity="0.8"/>' for k in range(5))
                    for x, c in [(840, "#e3263c"), (866, "#3fa35a"), (892, "#ffd34d"), (918, "#7aa0ff")])
    return f'''<g filter="url(#shadow)">
      <rect x="820" y="560" width="130" height="50" rx="8" fill="#7d4a2c"/>{rolls}
      <rect x="760" y="650" width="300" height="22" rx="6" fill="url(#woodLight)"/>
      <rect x="780" y="672" width="20" height="120" fill="#7d4a2c"/><rect x="1020" y="672" width="20" height="120" fill="#7d4a2c"/>
      {gift(790, 600, 60, 50, "#ff6f9a", "#ffd34d")}{gift(860, 610, 50, 40, "#6fcfb4", "#e3263c")}{gift(920, 590, 70, 60, "#e3263c", "#ffffff")}{gift(998, 618, 44, 32, "#ffd34d", "#3fa35a")}
      <circle cx="1020" cy="760" r="20" fill="#e3263c"/><circle cx="1020" cy="760" r="8" fill="#a3132a"/>
    </g>'''

def workshop_layers():
    return [
        ("base", 0, "always", ws_base()),
        ("lamps", 4, "done:np_lamps", ws_lamps()),
        ("shelves", 6, "done:np_shelves", ws_shelves()),
        ("bench_broken", 10, "undone:np_bench", ws_bench(True)),
        ("bench", 10, "done:np_bench", ws_bench()),
        ("wrap", 12, "done:np_wrap", ws_wrap()),
        ("pip", 18, "always", elf(470, 800, 0.9, tunic="#3fa35a", hat="#e3263c", hair="#c8732e", wave=True)),
        ("tinsel", 18, "always", elf(760, 800, 0.85, tunic="#e3263c", hat="#3fa35a", hair="#f2c14e", flip=True)),
        *mandy_standing_layers("mandy", 20, "always", 640, 820, 0.62),
        ("surf", 26, "always", surf_sitting(200, 900, 0.62)),
        ("train", 30, "done:np_train", ws_train()),
        ("dark", 60, "undone:np_lamps", ws_dark()),
    ]

# ---------------------------------------------------------------- 2. Mrs. Claus's kitchen

def kt_base():
    stripes = "".join(f'<rect x="{x}" y="54" width="20" height="30" fill="{"#e3263c" if (x // 20) % 2 else "#ffffff"}"/>' for x in range(0, W, 20))
    tiles = "".join(f'<rect x="{c * 90}" y="{FLOOR + r * 54}" width="90" height="54" fill="{"#f6efe6" if (c + r) % 2 else "#e07a7a"}"/>' for r in range(6) for c in range(13))
    return f'''
    <rect width="{W}" height="{FLOOR}" fill="#dff3e6"/>
    {"".join(f'<path d="M{x},84 V{FLOOR}" stroke="#cbe9d6" stroke-width="18"/>' for x in range(40, W, 70))}
    <rect width="{W}" height="54" fill="#7d4a2c"/>{stripes}
    {tiles}<rect y="{FLOOR}" width="{W}" height="12" fill="#000" opacity="0.12"/>
    <!-- the big oven (cold until it's lit) -->
    <g filter="url(#shadow)">
      <rect x="170" y="80" width="80" height="140" fill="#5b5f6b"/>
      <rect x="60" y="210" width="300" height="{FLOOR - 200}" rx="18" fill="#c46b4b"/>
      {"".join(f'<rect x="{70 + (i % 4) * 72 + (36 if (i // 4) % 2 else 0)}" y="{222 + (i // 4) * 36}" width="64" height="30" rx="6" fill="#d98060"/>' for i in range(44) if 222 + (i // 4) * 36 < FLOOR - 20 and 70 + (i % 4) * 72 + (36 if (i // 4) % 2 else 0) < 300)}
      <path d="M110,{FLOOR - 20} V420 Q110,330 210,330 Q310,330 310,420 V{FLOOR - 20} Z" fill="#2b1d17"/>
      <rect x="90" y="{FLOOR - 26}" width="240" height="20" rx="6" fill="#5b5f6b"/>
    </g>
    <!-- window -->
    <rect x="430" y="120" width="230" height="200" rx="12" fill="#ffffff"/>
    <rect x="444" y="134" width="202" height="172" rx="6" fill="#2a477f"/>
    {aurora(444, 140, 202, 90)}
    <path d="M444,270 Q520,246 600,262 L646,256 L646,306 L444,306 Z" fill="#eef6ff"/>{snow_dots(444, 140, 202, 120, 18, 9)}
    <path d="M545,134 V306 M444,220 H646" stroke="#ffffff" stroke-width="8"/>
    <path d="M420,120 Q470,190 440,330 L420,330 Z M670,120 Q620,190 650,330 L670,330 Z" fill="#e3263c"/>
    <!-- counter on the right -->
    <g filter="url(#shadow)">
      <rect x="740" y="470" width="340" height="{FLOOR - 470 + 10}" fill="#ffffff"/>
      {"".join(f'<rect x="{x}" y="490" width="96" height="{FLOOR - 500}" rx="6" fill="#e9f3ec" stroke="#cfe3d6" stroke-width="3"/>' for x in (752, 860, 968))}
      <rect x="730" y="452" width="360" height="24" rx="6" fill="url(#woodLight)"/>
    </g>
    '''

def kt_fire():
    return f'''<circle cx="210" cy="500" r="190" fill="url(#glow)"/>
    <path d="M140,{FLOOR - 26} Q150,450 182,500 Q194,410 214,490 Q232,420 250,500 Q270,450 282,{FLOOR - 26} Z" fill="#ff7a2e"/>
    <path d="M166,{FLOOR - 26} Q180,500 196,524 Q208,464 222,520 Q238,486 256,{FLOOR - 26} Z" fill="#ffd34d"/>
'''

def kt_table():
    return f'<g transform="translate(720,70) scale(0.7,1) translate(-530,0)">{_kt_table()}</g>'

def _kt_table():
    canes = "".join(f'<path d="M{x},{y} v-40 a10,10 0 0 1 20,0" stroke="#ffffff" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M{x},{y} v-40 a10,10 0 0 1 20,0" stroke="#e3263c" stroke-width="9" fill="none" stroke-linecap="round" stroke-dasharray="6 6"/>'
                    for x, y in [(620, 690), (648, 694), (676, 690)])
    return f'''<g filter="url(#shadow)">
      <rect x="320" y="700" width="420" height="170" fill="#8a5234"/>
      <rect x="300" y="684" width="460" height="28" rx="8" fill="url(#woodLight)"/>
      <ellipse cx="460" cy="684" rx="110" ry="22" fill="#fff6f8"/>
      <path d="M360,684 Q400,672 440,684 T520,684 T570,684" stroke="#e3263c" stroke-width="8" fill="none"/>
      <path d="M370,692 Q410,680 450,692 T530,692" stroke="#e3263c" stroke-width="6" fill="none" opacity="0.7"/>
      <rect x="400" y="650" width="150" height="20" rx="10" fill="#d9a074"/><rect x="380" y="654" width="24" height="12" rx="6" fill="#b07148"/><rect x="546" y="654" width="24" height="12" rx="6" fill="#b07148"/>
      {canes}
    </g>'''

def kt_jars():
    return f'<g transform="translate(0,-110)">{_kt_jars()}</g>'

def _kt_jars():
    jar = lambda x: (f'<rect x="{x}" y="300" width="70" height="90" rx="14" fill="#e8f6ff" opacity="0.85"/><rect x="{x + 6}" y="286" width="58" height="18" rx="6" fill="#e3263c"/>'
                     + "".join(f'<circle cx="{x + 20 + (k % 2) * 30}" cy="{372 - (k // 2) * 22}" r="13" fill="#f2c08a"/><circle cx="{x + 20 + (k % 2) * 30}" cy="{372 - (k // 2) * 22}" r="8" fill="#ffffff"/><circle cx="{x + 20 + (k % 2) * 30}" cy="{372 - (k // 2) * 22}" r="4" fill="#e3263c"/>' for k in range(6))
                     + f'<rect x="{x}" y="300" width="70" height="90" rx="14" fill="url(#glass)"/>')
    return f'''<g filter="url(#shadow)">
      <rect x="760" y="392" width="300" height="16" rx="4" fill="url(#wood)"/>
      {jar(776)}{jar(866)}{jar(956)}
      <rect x="760" y="190" width="300" height="16" rx="4" fill="url(#wood)"/>
      <path d="M790,190 v-40 a14,14 0 0 1 28,0" stroke="#e3263c" stroke-width="10" fill="none" stroke-linecap="round"/>
      <rect x="880" y="140" width="60" height="50" rx="8" fill="#3fa35a"/><rect x="960" y="150" width="70" height="40" rx="8" fill="#ffd34d"/>
    </g>'''

def kt_ginger():
    house = lambda x, w, h: (f'<rect x="{x}" y="{452 - h}" width="{w}" height="{h}" fill="#c47a3a"/>'
                             f'<path d="M{x - 8},{452 - h} L{x + w / 2},{452 - h - w * 0.55} L{x + w + 8},{452 - h} Z" fill="#ffffff"/>'
                             f'<path d="M{x - 2},{452 - h + 2} L{x + w / 2},{452 - h - w * 0.45} L{x + w + 2},{452 - h + 2} Z" fill="#c47a3a"/>'
                             f'<rect x="{x + w / 2 - 9}" y="{452 - 26}" width="18" height="26" rx="6" fill="#7d4a2c"/>'
                             f'<rect x="{x + 8}" y="{452 - h + 12}" width="14" height="14" fill="#ffd34d"/><rect x="{x + w - 22}" y="{452 - h + 12}" width="14" height="14" fill="#ffd34d"/>'
                             + "".join(f'<circle cx="{x + 6 + k * (w - 12) / 4}" cy="{452 - h}" r="4" fill="{["#e3263c", "#3fa35a", "#ffd34d"][k % 3]}"/>' for k in range(5)))
    dog = '<ellipse cx="1010" cy="444" rx="16" ry="9" fill="#d48a35"/><circle cx="1024" cy="434" r="8" fill="#d48a35"/>'
    return f'<g filter="url(#shadow)">{house(770, 80, 70)}{house(870, 70, 90)}{house(960, 60, 56)}{dog}</g>'

def kt_cocoa():
    mug = lambda x: (f'<rect x="{x}" y="720" width="34" height="38" rx="8" fill="#e3263c"/><path d="M{x + 34},730 q14,0 14,12 q0,12 -14,12" stroke="#e3263c" stroke-width="5" fill="none"/>'
                     f'<ellipse cx="{x + 17}" cy="722" rx="15" ry="5" fill="#7a4628"/><circle cx="{x + 17}" cy="716" r="7" fill="#fff"/>'
                     f'<path d="M{x + 8},704 q6,-10 0,-20 M{x + 24},704 q6,-10 0,-20" stroke="#ffffff" stroke-width="3" fill="none" opacity="0.6"/>')
    return f'''<g filter="url(#shadow)" transform="translate(-830,40)">
      <ellipse cx="950" cy="900" rx="100" ry="14" fill="#2b1d17" opacity="0.3"/>
      <rect x="940" y="770" width="20" height="130" fill="#6e3f26"/>
      <ellipse cx="950" cy="766" rx="100" ry="20" fill="#3fa35a"/>
      {mug(870)}{mug(1000)}
      <path d="M920,760 q0,-60 30,-60 q30,0 30,60 Z" fill="#ffffff"/><path d="M980,720 q24,-10 30,6" stroke="#ffffff" stroke-width="8" fill="none"/><circle cx="950" cy="696" r="7" fill="#e3263c"/>
    </g>'''

def kitchen_layers():
    return [
        ("base", 0, "always", kt_base()),
        ("fire", 6, "done:np_oven", kt_fire()),
        ("jars", 6, "done:np_jar", kt_jars()),
        ("ginger", 7, "done:np_ginger", kt_ginger()),
        ("surf", 12, "always", surf_lying(230, 760, 0.6)),
        ("mrs_claus", 18, "always", mrs_claus(480, 830, 0.95)),
        *mandy_standing_layers("mandy", 20, "always", 980, 840, 0.62),
        ("table", 30, "done:np_mint", kt_table()),
        ("cocoa", 32, "done:np_cocoa", kt_cocoa()),
    ]

# ---------------------------------------------------------------- 3. the reindeer stables

def st_base():
    planks = "".join(f'<rect x="{x}" y="0" width="58" height="{FLOOR}" fill="{"#a8693f" if (x // 60) % 2 else "#9a5f38"}"/>' for x in range(0, W, 60))
    stall = lambda x: (f'<rect x="{x}" y="300" width="230" height="{FLOOR - 300}" fill="#6e3f26"/>'
                       f'<rect x="{x + 10}" y="310" width="210" height="{FLOOR - 310}" fill="#7d4a2c"/>'
                       f'<rect x="{x + 10}" y="440" width="210" height="16" fill="#5b3220"/>'
                       f'<path d="M{x + 14},{FLOOR - 4} L{x + 216},460 M{x + 14},460 L{x + 216},{FLOOR - 4}" stroke="#5b3220" stroke-width="12"/>'
                       f'<rect x="{x + 10}" y="310" width="210" height="130" fill="#3a2418"/>')
    return f'''
    {planks}<rect width="{W}" height="60" fill="#5b3220"/>
    <rect x="0" y="232" width="{W}" height="20" fill="#5b3220"/>
    <!-- hayloft window (night sky) -->
    <rect x="420" y="70" width="240" height="150" fill="#5b3220"/>
    <rect x="432" y="82" width="216" height="126" fill="#1f3566"/>{aurora(432, 82, 216, 80)}{snow_dots(432, 82, 216, 126, 16, 2)}
    <circle cx="610" cy="112" r="16" fill="#fff6c8"/>
    <path d="M540,82 V208" stroke="#5b3220" stroke-width="8"/>
    {stall(40)}{stall(425)}{stall(810)}
    <rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="#c9a46a"/>
    {"".join(f'<path d="M{x},{FLOOR + 20 + (x * 7) % 280} l40,{-6 + (x % 13)}" stroke="#e8c27a" stroke-width="4"/>' for x in range(0, W, 37))}
    <rect y="{FLOOR}" width="{W}" height="12" fill="#000" opacity="0.15"/>
    '''

def st_hay():
    pile = lambda x: (f'<path d="M{x - 90},{FLOOR + 20} Q{x - 70},{FLOOR - 50} {x},{FLOOR - 60} Q{x + 70},{FLOOR - 50} {x + 90},{FLOOR + 20} Z" fill="#e8c25a"/>'
                      + "".join(f'<path d="M{x - 70 + k * 14},{FLOOR - 10 - (k % 3) * 12} l{10 + k % 4},-20" stroke="#c9a03a" stroke-width="3"/>' for k in range(11)))
    return f'<g filter="url(#shadow)">{pile(155)}{pile(925)}</g>'

def st_plates():
    plate = lambda x, t: (f'<rect x="{x - 66}" y="262" width="132" height="34" rx="8" fill="url(#brass)"/>'
                          f'<text x="{x}" y="287" font-family="Fredoka, Arial" font-weight="700" font-size="20" fill="#5b3220" text-anchor="middle">{t}</text>')
    return f'''<g filter="url(#shadow)">{plate(155, "DASHER")}{plate(540, "★ LEAD ★")}{plate(925, "COMET")}
      <rect x="215" y="800" width="90" height="26" rx="6" fill="url(#brass)"/><text x="260" y="820" font-family="Fredoka, Arial" font-weight="700" font-size="17" fill="#5b3220" text-anchor="middle">SURF</text></g>'''

def st_bells():
    bells = "".join(f'<circle cx="{x}" cy="{258 + 10 * math.sin(x / 40):.0f}" r="13" fill="url(#brass)"/><circle cx="{x}" cy="{262 + 10 * math.sin(x / 40):.0f}" r="3" fill="#7a4a10"/>' for x in range(30, W, 70))
    return f'<path d="M0,250 Q270,280 540,250 T1080,250" stroke="#c62f3c" stroke-width="12" fill="none"/>{bells}'

def st_blankets():
    blanket = lambda x: (f'<path d="M{x + 20},440 L{x + 210},440 L{x + 200},540 Q{x + 115},556 {x + 30},540 Z" fill="#c62f3c"/>'
                         + "".join(f'<path d="M{x + 40 + k * 40},442 V548" stroke="#2f7d43" stroke-width="10"/>' for k in range(5))
                         + "".join(f'<path d="M{x + 24},{466 + k * 30} H{x + 206}" stroke="#ffd34d" stroke-width="5"/>' for k in range(3)))
    return f'<g filter="url(#shadow)">{blanket(40)}{blanket(810)}</g>'

def st_practice():
    trail = "".join(f'<circle cx="{450 + k * 18}" cy="{190 - k * 6 + 6 * math.sin(k):.0f}" r="{2 + k % 3}" fill="#fff3b0"/>' for k in range(8))
    return f'<g>{trail}{reindeer(600, 198, 0.28, flying=True)}</g>'

def stables_layers():
    return [
        ("base", 0, "always", st_base()),
        ("practice", 2, "done:np_practice", st_practice()),
        ("bells", 4, "done:np_bells", st_bells()),
        ("plates", 5, "done:np_plates", st_plates()),
        ("blankets", 6, "done:np_blankets", st_blankets()),
        ("reindeer", 16, "always", reindeer(470, 820, 1.05, scarf="#e3263c")),
        *mandy_standing_layers("mandy", 20, "always", 860, 840, 0.62),
        ("hay", 14, "done:np_hay", st_hay()),
        ("surf", 26, "always", surf_sitting(150, 880, 0.6)),
    ]

# ---------------------------------------------------------------- 4. the sleigh launch

def ln_base():
    stars = snow_dots(0, 20, W, 300, 60, 21)
    return f'''
    <defs><linearGradient id="night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1d45"/><stop offset="0.7" stop-color="#3a4f8f"/><stop offset="1" stop-color="#9fb6e0"/></linearGradient></defs>
    <rect width="{W}" height="{H}" fill="url(#night)"/>{stars}
    {aurora(0, 40, W, 220)}
    <circle cx="820" cy="140" r="64" fill="#fff6c8"/><circle cx="820" cy="140" r="120" fill="url(#glow)" opacity="0.5"/>
    <path d="M0,470 Q200,380 420,440 Q640,370 860,430 Q980,400 1080,430 L1080,{H} L0,{H} Z" fill="#dde9f7"/>
    <!-- Santa's house -->
    <g filter="url(#shadow)">
      <rect x="60" y="330" width="200" height="140" fill="#c62f3c"/>
      <path d="M40,340 L160,250 L280,340 Z" fill="#ffffff"/><path d="M52,336 L160,262 L268,336 Z" fill="#7d4a2c"/><path d="M40,340 Q160,320 280,340 L280,352 Q160,336 40,352 Z" fill="#ffffff"/>
      <rect x="90" y="370" width="40" height="40" fill="#ffd34d"/><rect x="190" y="370" width="40" height="40" fill="#ffd34d"/>
      <rect x="140" y="400" width="40" height="70" rx="6" fill="#5b3220"/>
      <rect x="210" y="270" width="26" height="50" fill="#7d4a2c"/>
    </g>
    <path d="M0,560 Q540,500 1080,560 L1080,{H} L0,{H} Z" fill="#eef5fc"/>
    <!-- runway -->
    <path d="M470,470 L610,470 L900,{H} L180,{H} Z" fill="#f8fbff"/>
    <path d="M540,480 L540,{H}" stroke="#d6e3f2" stroke-width="10" stroke-dasharray="40 30"/>
    {"".join(f'<path d="M{x},{y} l24,-50 l24,50 Z" fill="#2f7d43"/><path d="M{x + 6},{y - 20} l18,-40 l18,40 Z" fill="#3f9a55"/>' for x, y in [(330, 520), (380, 500), (700, 505), (760, 525), (960, 520), (20, 560)])}
    '''

def sleigh(cx, ground, s=1.0, shiny=True):
    S = lambda v: v * s
    body = "#d6283e" if shiny else "#8a7a76"
    trim = "url(#brass)" if shiny else "#a09080"
    g = '<g filter="url(#shadow)">'
    g += f'<path d="M{cx - S(170)},{ground} Q{cx - S(200)},{ground - S(10)} {cx - S(190)},{ground - S(40)} M{cx - S(170)},{ground} H{cx + S(160)} Q{cx + S(220)},{ground} {cx + S(210)},{ground - S(60)}" stroke="{trim}" stroke-width="{S(12)}" fill="none" stroke-linecap="round"/>'
    for dx in (-110, 90):
        g += f'<rect x="{cx + S(dx)}" y="{ground - S(50)}" width="{S(12)}" height="{S(50)}" fill="{trim}"/>'
    g += f'<path d="M{cx - S(160)},{ground - S(50)} L{cx + S(140)},{ground - S(50)} Q{cx + S(190)},{ground - S(130)} {cx + S(160)},{ground - S(170)} Q{cx + S(130)},{ground - S(110)} {cx + S(80)},{ground - S(110)} L{cx - S(90)},{ground - S(110)} Q{cx - S(160)},{ground - S(170)} {cx - S(200)},{ground - S(130)} Q{cx - S(200)},{ground - S(70)} {cx - S(160)},{ground - S(50)} Z" fill="{body}"/>'
    g += f'<path d="M{cx - S(150)},{ground - S(70)} Q{cx},{ground - S(56)} {cx + S(130)},{ground - S(70)}" stroke="{trim}" stroke-width="{S(8)}" fill="none"/>'
    if shiny:
        g += "".join(f'<path d="M{cx + S(dx)},{ground - S(dy)} l{S(5)},{S(12)} l{S(12)},{S(5)} l-{S(12)},{S(5)} l-{S(5)},{S(12)} l-{S(5)},-{S(12)} l-{S(12)},-{S(5)} l{S(12)},-{S(5)} Z" fill="#fff6c8"/>' for dx, dy in [(-120, 150), (60, 130), (170, 200)])
    else:
        g += "".join(f'<circle cx="{cx + S(dx)}" cy="{ground - S(dy)}" r="{S(14)}" fill="#6b6060" opacity="0.5"/>' for dx, dy in [(-80, 80), (20, 95), (100, 75)])
    return g + "</g>"

def flip(body, cx):
    return f'<g transform="translate({cx},0) scale(-1,1) translate({-cx},0)">{body}</g>'

def ln_sack(cx, ground, s=1.0):
    S = lambda v: v * s
    return (f'<g filter="url(#shadow)"><path d="M{cx - S(90)},{ground - S(110)} Q{cx - S(120)},{ground - S(230)} {cx - S(40)},{ground - S(250)} Q{cx + S(10)},{ground - S(280)} {cx + S(50)},{ground - S(240)} Q{cx + S(110)},{ground - S(200)} {cx + S(70)},{ground - S(110)} Z" fill="#8a5234"/>'
            f'{gift(cx - S(70), ground - S(300), S(50), S(44), "#7aa0ff", "#ffffff")}{gift(cx - S(10), ground - S(320), S(60), S(56), "#ffd34d", "#e3263c")}'
            f'<rect x="{cx + S(30)}" y="{ground - S(300)}" width="{S(12)}" height="{S(60)}" fill="#ff9f2e" transform="rotate(20 {cx + S(36)} {ground - S(270)})"/>'
            f'<circle cx="{cx - S(36)}" cy="{ground - S(256)}" r="{S(16)}" fill="#b07148"/></g>')

def ln_lanterns():
    out = ""
    for t in [0.12, 0.3, 0.5, 0.72, 0.95]:
        y = 480 + t * (H - 480)
        for side in (-1, 1):
            x = 540 + side * (70 + t * 300)
            sz = 0.4 + t * 0.8
            out += f'<circle cx="{x:.0f}" cy="{y - 30 * sz:.0f}" r="{50 * sz:.0f}" fill="url(#glow)"/><rect x="{x - 2 * sz:.0f}" y="{y - 40 * sz:.0f}" width="{4 * sz:.1f}" height="{40 * sz:.0f}" fill="#5b3220"/>'
            out += f'<rect x="{x - 10 * sz:.0f}" y="{y - 58 * sz:.0f}" width="{20 * sz:.0f}" height="{22 * sz:.0f}" rx="{4 * sz:.1f}" fill="#fff3b0" stroke="#e3263c" stroke-width="{3 * sz:.1f}"/>'
    return out

def ln_list():
    return '''<g filter="url(#shadow)">
      <path d="M760,640 Q740,700 770,760 Q800,820 760,880 L840,880 Q880,820 850,760 Q820,700 840,640 Z" fill="#fff8e6"/>
      ''' + "".join(f'<path d="M{778 + (k % 2) * 4},{660 + k * 18} h{44 - (k % 3) * 8}" stroke="#8a5a44" stroke-width="3"/>' for k in range(12)) + '''
      <ellipse cx="800" cy="884" rx="46" ry="12" fill="#e8d8b8"/>
      <path d="M786,700 l6,6 l12,-14 M786,760 l6,6 l12,-14" stroke="#34c759" stroke-width="4" fill="none"/>
    </g>'''

def ln_liftoff():
    trail = "".join(f'<circle cx="{160 + k * 36}" cy="{300 - k * 14 + 12 * math.sin(k / 1.5):.0f}" r="{3 + (k % 3)}" fill="#fff3b0" opacity="{0.4 + 0.6 * k / 16:.2f}"/>' for k in range(17))
    team = "".join(reindeer(820 + i * 70, 160 - i * 26, 0.22, flying=True, scarf="#e3263c" if i == 3 else "") for i in range(4))
    tracks = '<path d="M400,{0} Q520,700 560,520 M440,{0} Q560,700 600,520" stroke="#cbd8e8" stroke-width="6" fill="none"/>'.format(H)
    return f'{tracks}{trail}<g>{sleigh(760, 220, 0.3)}{team}</g>'

def launch_layers():
    return [
        ("base", 0, "always", ln_base()),
        ("lanterns", 4, "done:np_lanterns", ln_lanterns()),
        ("liftoff", 5, "done:np_liftoff", ln_liftoff()),
        ("team", 8, "undone:np_liftoff", reindeer(170, 770, 0.6, scarf="#e3263c", flip=True)),
        ("sleigh_dull", 10, "undone:np_sleigh", flip(sleigh(450, 800, 0.95, shiny=False), 450)),
        ("sleigh", 10, "done:np_sleigh&undone:np_liftoff", flip(sleigh(450, 800, 0.95), 450)),
        ("sack", 11, "done:np_sack&undone:np_liftoff", ln_sack(500, 750, 0.85)),
        ("santa", 18, "always", santa(870, 880, 0.78, arm_out=True)),
        ("list", 19, "done:np_list", f'<g transform="translate(200,-10)">{ln_list()}</g>'),
        *mandy_standing_layers("mandy", 20, "always", 690, 890, 0.6),
        ("surf", 26, "always", surf_sitting(580, 920, 0.55)),
    ]

SCENES = {"np_workshop": workshop_layers, "np_kitchen": kitchen_layers, "np_stables": stables_layers, "np_launch": launch_layers}
