"""Office scene v2: a comic split-screen call. Gleb in Dahab, Sude in Istanbul, one shared desk.

The two rooms are two comic panels cut by a slanted gutter; the desk with the
countdown clock runs across the cut. Left: Dahab (Gleb's whitewashed room with
the door open onto a big terrace to the left: white lattice parapet, wooden
folding chairs, the Sinai mountains, the Gulf of Aqaba, a gold dome, a white
minaret, palms; his real desk things on a pale Apple-Store-style oak desk, the
green I<3SG backpack on the floor, a quartz heater). Right: the v1 night glass studio over Istanbul
(the Challenger, the yacht, the map screen).

    python3 tools/art/office_v2.py           # docs/design/v2/office.png
    python3 tools/art/office_v2.py --site    # src/images/office.webp + src/images/office.json
"""
import datetime as dt
import io
import pathlib
import random
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "docs" / "design" / "v2"
sys.path.insert(0, str(HERE))
import chibi  # noqa: E402

# objects with an original sprite (tools/art/sprites/objects/<id>.png): their scene pixels are not drawn
import json as _json  # noqa: E402
OBJECTS = _json.loads((HERE / 'sprites' / 'sprites.json').read_text()).get('objects', {})
NEW = set(OBJECTS)


def font(name, size):
    """Load a woff2 from src/fonts as a TrueType font for PIL."""
    f = TTFont(ROOT / "src" / "fonts" / name)
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size)

AW, AH, S = 320, 200, 5
OUTL = (22, 14, 22)
base = Image.new('RGBA', (AW, AH), (0, 0, 0, 255)); P = base.load()
emis = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); E = emis.load()       # self-lit pixels (drawn after lighting)
R = random.Random(5)
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def ramp(c):
    r, g, b = hexc(c)
    return (tuple(min(255, int(v + (255 - v) * .22)) for v in (r, g, b)), (r, g, b), (int(r * .7), int(g * .66), int(b * .75)))
class Pen:
    def __init__(self, m): self.d = ImageDraw.Draw(m)
    def __getattr__(self, n):
        fn = getattr(self.d, n)
        def call(*a, **k): k.setdefault('fill', 1); return fn(*a, **k)
        return call
def part(fn, color, line=True, shade=True, tgt=None):
    T = tgt or P
    m = Image.new('1', (AW, AH), 0); fn(Pen(m)); M = m.load(); hi, mid, sh = ramp(color)
    ins = lambda x, y: 0 <= x < AW and 0 <= y < AH and M[x, y]
    for y in range(AH):
        for x in range(AW):
            if not M[x, y]: continue
            edge = not (ins(x-1, y) and ins(x+1, y) and ins(x, y-1) and ins(x, y+1))
            c = OUTL if (line and edge) else sh if (shade and (not ins(x+2, y) or not ins(x, y+2))) else hi if (shade and (not ins(x-2, y) or not ins(x, y-2))) else mid
            T[x, y] = c + (255,)
def box(x0, y0, x1, y1, c, **k): part(lambda d: d.rectangle((x0, y0, x1, y1)), c, **k)
def rect(x0, y0, x1, y1, c, tgt=None):
    T = tgt or P
    for y in range(max(0, y0), min(AH, y1 + 1)):
        for x in range(max(0, x0), min(AW, x1 + 1)): T[x, y] = hexc(c) + (255,)
def px(pts, c, tgt=None):
    T = tgt or P
    for x, y in pts:
        if 0 <= x < AW and 0 <= y < AH: T[x, y] = hexc(c) + (255,)
def eline(pts, c, tgt):
    ImageDraw.Draw(tgt).line(pts, fill=hexc(c) + (255,), width=1)

# ================= base (unlit) =================
GX0, GX1, GY0, GY1 = 64, 256, 6, 112          # big glass wall
rect(0, 0, AW, AH, '#3a3044')                 # side wall panels
for x in (20, 40, 278, 298): rect(x, 6, x, 112, '#352b3e')
rect(0, 0, AW, 6, '#1e1826')
rect(0, 112, AW, AH, '#5a4038')               # dark wood floor
for i, y in enumerate(range(114, AH, 8)):
    rect(0, y, AW, y, '#4e362f')
    for x in range((i * 41) % 97, AW, 97): rect(x, y + 1, x, y + 7, '#4e362f')
rect(0, 110, GX0 - 1, 112, '#241c2a'); rect(GX1 + 1, 110, AW, 112, '#241c2a')
part(lambda d: d.ellipse((70, 164, 250, 206)), '#3a3448', shade=False)    # rug
part(lambda d: d.ellipse((84, 170, 236, 200)), '#443e54', line=False, shade=False)
# terrace (behind glass, lit later by the city): deck, lounge chairs, planters, string lights
rect(GX0, 88, GX1, GY1, '#6a5046')
for y in range(90, GY1, 4): rect(GX0, y, GX1, y, '#5a443c')
for x0 in (86, 206):
    box(x0, 96, x0 + 26, 104, '#c9c2b6'); box(x0, 92, x0 + 8, 100, '#c9c2b6'); box(x0 + 2, 104, x0 + 24, 107, '#7a5a44')
box(150, 98, 170, 104, '#7a5a44')
for x0 in (66, 244): box(x0, 92, x0 + 10, 106, '#5a5a66'); part(lambda d, x0=x0: d.ellipse((x0 - 2, 82, x0 + 12, 94)), '#3f6a3a')
# left panel: shelves (ARŞİV) full of details
for y in (30, 52, 74): box(4, y, 60, y + 2, '#6a4a36')
box(4, 80, 60, 110, '#2e2632'); rect(32, 82, 32, 108, '#1e1826'); px([(29, 94), (35, 94)], '#c9a063')
x = 6                                                        # shelf 1: books
while x < 30:
    w = R.choice([2, 3]); h = R.randint(10, 14); box(x, 30 - h, x + w, 29, R.choice(['#a0303c', '#2b4d6e', '#d9c7a4', '#4b6b3a']), shade=False); x += w + 1
# hackathon cap with a signature (shelf 1)
part(lambda d: d.chord((33, 14, 55, 36), 180, 360), '#1c1c22')
rect(37, 19, 51, 24, '#e8e4dc')                                                     # white front panel
px([(38, 22), (39, 21), (40, 22), (41, 20), (42, 22), (43, 21), (44, 23), (45, 21), (46, 22), (47, 21), (48, 22), (49, 20)], '#1c1c22')   # signature
part(lambda d: d.ellipse((30, 24, 58, 30)), '#e30a17')                              # brim
px([(50, 17), (51, 17)], '#ffd03a')
# shelf 2: Lamborghini model + hackathon trophy
part(lambda d: d.polygon([(8, 50), (12, 45), (22, 43), (30, 46), (34, 50)]), '#f2c200')            # wedge body
rect(13, 45, 20, 46, '#2a3a4a'); box(10, 48, 14, 51, '#151018'); box(27, 48, 31, 51, '#151018')
part(lambda d: d.polygon([(42, 38), (54, 38), (52, 44), (44, 44)]), '#e0b33a'); box(46, 44, 50, 48, '#e0b33a'); box(43, 48, 53, 51, '#6a4a36')
px([(40, 39), (41, 40), (55, 39), (54, 40)], '#e0b33a')
# shelf 3: binders + globe lamp + rubber-duck-free zone
x = 6
while x < 34:
    box(x, 61, x + 3, 73, R.choice(['#e30a17', '#2b4d6e', '#c98a3c', '#4b6b3a', '#5d4a86']), shade=False); rect(x + 1, 64, x + 2, 65, '#efe2c8'); x += 5
box(46, 68, 52, 73, '#3a3a44')
# right panel: roadmap TV, Dodge Challenger (black/red), yacht model, records
box(262, 16, 316, 42, '#141018')
for y in (58, 82): box(262, y, 316, y + 2, '#6a4a36')
part(lambda d: d.polygon([(266, 57), (266, 51), (274, 49), (286, 48), (294, 51), (300, 51), (300, 57)]), '#1a1a20')  # Challenger
rect(268, 53, 298, 53, '#e30a17'); rect(276, 49, 284, 50, '#3a4a5a')
box(268, 55, 273, 59, '#0c0c10'); box(291, 55, 296, 59, '#0c0c10'); px([(270, 57), (271, 57), (293, 57), (294, 57)], '#c9ccd2'); px([(299, 53)], '#ff3a3a'); px([(266, 54)], '#fff3c4'); rect(277, 50, 283, 50, '#9fc9dc')
if 'yacht' not in NEW:
    part(lambda d: d.polygon([(270, 78), (306, 78), (302, 82), (274, 82)]), '#f4f2ee')             # yacht hull
    rect(274, 76, 300, 77, '#a0704a'); box(280, 72, 292, 76, '#f4f2ee'); rect(283, 73, 290, 74, '#2b4d6e')
    rect(286, 62, 286, 75, '#8a6a4a'); part(lambda d: d.polygon([(287, 62), (296, 73), (287, 73)]), '#efe8da', shade=False)
    box(278, 82, 296, 84, '#6a4a36')
part(lambda d: d.ellipse((302, 86, 316, 100)), '#151018'); px([(309, 93)], '#e30a17')                # vinyl on the floor shelf
box(262, 86, 300, 110, '#2e2632'); rect(281, 88, 281, 108, '#1e1826')
# evil-eye charm hanging by the glass
rect(70, 6, 70, 22, '#c9c2b6')

# Sude's university corner (Istanbul): pennant on the wall, coffee table with cold brew + salep, pouf with the uni sweatshirt
rect(264, 44, 303, 57, '#3a3044')                              # clear the v1 low-res Challenger (hi-res model added after bloom)
UNI, UNI2 = '#1e3a6e', '#f4f2ee'                                # placeholder colours until we know her university
rect(262, 86, 318, 111, '#3a3044')                              # clear the v1 cabinet and record
part(lambda d: d.rectangle((264, 98, 294, 101)), '#7a4e2c')     # low coffee table
rect(267, 102, 268, 111, '#5a3a24'); rect(290, 102, 291, 111, '#5a3a24')
if 'coldbrew' not in NEW: box(270, 84, 274, 97, '#3a2416'); rect(271, 82, 273, 83, '#1a1a20'); rect(270, 89, 274, 92, '#e9e2d6')   # cold brew bottle
if 'salep' not in NEW: box(279, 89, 286, 97, '#c9ccd2'); rect(279, 91, 286, 95, '#e8a040'); rect(280, 92, 285, 93, '#fff3dc')     # salep tin
if 'salep' not in NEW: part(lambda d: d.ellipse((288, 93, 292, 97)), '#e9e2d6')                                                  # cup
# (the ottoman, Boğaziçi jacket and kilim are hi-res sprites composited after the bloom)

# =====================================================================
# LEFT PANEL: Dahab. Gleb's room on the right, an open door, a big terrace to the left
# =====================================================================
baseL = Image.new('RGBA', (AW, AH), (0, 0, 0, 255)); emisL = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); EL = emisL.load()
P = baseL.load()
DOOR = 96                                                       # x of the doorframe: terrace to the left, room to the right
rect(0, 0, AW, AH, '#e9e3d8')                                   # whitewashed plaster (room)
for _ in range(300): px([(R.randrange(DOOR, 170), R.randrange(6, 112))], R.choice(['#e2dccf', '#efe9de']))
rect(DOOR, 0, 170, 5, '#d6cfc2')
rect(0, 112, AW, AH, '#eeeae4')                                 # white marble tiles (room floor)
for y in range(112, AH, 14): rect(0, y, AW, y, '#c9c4bc')
for i, y in enumerate(range(112, AH, 14)):
    for x in range((i * 11) % 22, AW, 22): rect(x, y, x, y + 13, '#c9c4bc')
rect(DOOR, 110, 170, 112, '#cfc8bc')
box(104, 2, 130, 8, '#f4f2ee'); rect(107, 6, 127, 6, '#c9c4bc'); px([(126, 4)], '#5fae55')               # AC unit
box(100, 24, 152, 26, '#d9a45c')                                                                         # pine shelf
if 'creatine' not in NEW: box(104, 16, 112, 23, '#f4f2ee'); rect(105, 18, 111, 21, '#3f8a3a'); rect(105, 19, 111, 19, '#a8d070')   # creatine
if 'creed' not in NEW: box(115, 18, 120, 23, '#dfe6ea'); box(116, 15, 119, 18, '#c9ccd2'); rect(116, 20, 119, 22, '#b0505a')    # Creed
if 'shelf-bottle' not in NEW: box(123, 12, 129, 23, '#8fa6c4'); rect(124, 10, 128, 11, '#c9ccd2'); [rect(x, 14, x, 22, '#7a90b0') for x in (124, 126, 128)]
if 'sunglasses' not in NEW: part(lambda d: d.ellipse((132, 19, 136, 23)), '#2a2a40'); part(lambda d: d.ellipse((136, 19, 140, 23)), '#2a2a40')   # sunglasses
box(120, 46, 152, 111, '#d9a45c')                                                                         # pine wardrobe
rect(136, 48, 136, 109, '#b8823e'); box(123, 50, 133, 106, '#dcaa64', shade=False); box(139, 50, 149, 106, '#dcaa64', shade=False)
for (x, y) in ((126, 60), (144, 72), (128, 90), (146, 96)): px([(x, y), (x + 1, y)], '#9a6a30')
px([(134, 78), (138, 78)], '#6a4a20')
if 'cap' not in NEW:
    part(lambda d: d.chord((122, 34, 140, 50), 180, 360), '#1c1c22'); rect(126, 39, 136, 42, '#e8e4dc')  # signed hackathon cap
    px([(127, 41), (128, 40), (129, 41), (130, 40), (131, 41), (132, 40), (133, 41), (134, 40)], '#1c1c22')
    part(lambda d: d.ellipse((119, 43, 144, 48)), '#e30a17')
if 'trophy' not in NEW: part(lambda d: d.polygon([(143, 36), (153, 36), (151, 41), (145, 41)]), '#e0b33a'); box(147, 41, 149, 44, '#e0b33a'); box(144, 44, 152, 46, '#6a4a36')   # trophy
if 'heater' not in NEW: box(116, 174, 150, 198, '#3a3a40'); rect(120, 178, 146, 194, '#2a2a30'); rect(118, 172, 148, 173, '#8a8a92')   # quartz heater (inside)

# soft shadow under the desk where Gleb's bag stands
part(lambda d: d.ellipse((58, 193, 92, 199)), '#b8b2a8', line=False, shade=False)
for x in range(46, 116):
    for y in range(173, 200):
        if (x + y) % 2 == 0: px([(x, y)], '#cfc9be')
# ---- greenery in the room ----
LEAF, LEAF2, LEAFHI = '#3f9a4a', '#2c7a3c', '#7ac85e'
# monstera in a white ceramic pot between the door and the wardrobe
if 'monstera' not in NEW:
    part(lambda d: d.polygon([(102, 100), (116, 100), (114, 111), (104, 111)]), '#f2efe8')
    rect(103, 102, 115, 102, '#d8d2c6')
    for (lx, ly, r, c) in ((104, 80, 6, LEAF2), (114, 78, 6, LEAF), (108, 72, 6, LEAF), (101, 90, 5, LEAF), (116, 89, 5, LEAF2), (109, 86, 6, LEAF)):
        part(lambda d, a=(lx - r, ly - r + 1, lx + r, ly + r - 1): d.ellipse(a), c)
        rect(lx, ly - r + 2, lx, ly + r - 2, '#1f5a2c')                                      # midrib
        for k in (-3, 0, 3):                                                                 # monstera splits from the rim to the midrib
            for t in range(1, r - 1):
                px([(lx - r + t, ly + k + (t // 3)), (lx + r - t, ly + k + (t // 3))], '#e9e3d8' if t < 3 else '#1f5a2c')
        px([(lx - 2, ly - 3), (lx - 3, ly - 2), (lx + 2, ly - 3)], LEAFHI)
        px([(lx - 2, ly - 2), (lx - 1, ly - 3)], LEAFHI)
    for (x0, y0) in ((109, 99), (106, 96), (112, 95)): rect(x0, y0 - 6, x0, y0, '#2c6a30')    # stems
# pothos trailing from both ends of the pine shelf
for (x0, n) in ((101, 26), (149, 20)):
    part(lambda d, x0=x0: d.ellipse((x0 - 3, 19, x0 + 4, 25)), '#c86a3a')                 # little terracotta pot
    for k in range(n):
        y = 27 + k; x = x0 + (1 if (k // 4) % 2 else -1) + (k > n // 2)
        px([(x, y)], '#2c7a3c')
        if k % 3 == 0: px([(x - 1, y), (x + 1, y + 1), (x - 1, y + 1)], LEAF); px([(x + 1, y)], LEAFHI)
    for (dx, dy) in ((-2, 18), (-1, 17), (2, 18), (3, 19), (0, 17)): px([(x0 + dx, dy)], LEAF)
# small cactus on the shelf + a snake plant by the wardrobe
part(lambda d: d.rounded_rectangle((143, 14, 146, 22), 1), LEAF); rect(142, 21, 147, 23, '#c86a3a')
for (x, h) in ((154, 18), (156, 24), (158, 16)):
    part(lambda d, x=x, h=h: d.polygon([(x - 1, 111), (x + 1, 111), (x + 1, 111 - h + 2), (x, 111 - h), (x - 1, 111 - h + 2)]), '#3f8a3a', line=False)
    rect(x, 111 - h + 3, x, 109, '#c8d870')
box(151, 104, 161, 111, '#2a2a30')

# ---- outside, self-lit daylight: the terrace and the view ----
P = base.load()
sky = [(0, '#2a2656'), (7, '#3e2f6a'), (14, '#5e3a78'), (21, '#8a4278'), (27, '#b64e72'), (33, '#dc6862'),
       (38, '#f08a52'), (43, '#fbab52'), (47, '#ffc866'), (51, '#ffe08e')]                          # golden-hour sunset
for y in range(0, 60):
    i = max(k for k, (yy, _) in enumerate(sky) if y >= yy)
    for x in range(0, DOOR):
        c = sky[i][1]
        if i + 1 < len(sky) and y == sky[i + 1][0] - 1 and (x + y) % 2: c = sky[i + 1][1]            # dithered band edge
        px([(x, y)], c, tgt=EL)
SUNX, SUNY = 58, 47
for r, c in ((11, '#ffb85a'), (8, '#ffd27a')): part(lambda d, r=r: d.ellipse((SUNX - r, SUNY - r, SUNX + r, SUNY + r)), c, line=False, shade=False, tgt=EL)
part(lambda d: d.ellipse((SUNX - 6, SUNY - 6, SUNX + 6, SUNY + 6)), '#fff4c8', line=False, shade=False, tgt=EL)   # low sun
for (cx, cy, w, c, hi) in ((26, 9, 44, '#4a3270', '#e87a7a'), (70, 16, 40, '#6a3a78', '#ff9a72'), (20, 26, 34, '#8e4676', '#ffae72'), (80, 33, 30, '#b4566e', '#ffc47a')):
    for (dx, dy, rx, ry) in ((-w // 3, 1, w // 4, 3), (0, -1, w // 3, 4), (w // 3, 1, w // 4, 3)):
        part(lambda d, a=(cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry): d.ellipse(a), c, line=False, shade=False, tgt=EL)
    rect(cx - w // 2 + 3, cy + 3, cx + w // 2 - 3, cy + 4, hi, tgt=EL)                              # undersides lit by the sun
def ridge(x, peaks):
    return min(54, min(base - int(h * max(0, 1 - abs(x - px_) / w)) for (px_, base, h, w) in peaks))
FAR = [(10, 49, 6, 14), (40, 49, 7, 16), (78, 49, 6, 18)]
NEAR = [(22, 54, 13, 20), (52, 54, 7, 14), (74, 54, 10, 18), (92, 54, 6, 10)]
for x in range(0, DOOR):                                       # far range, hazy purple
    top = ridge(x, FAR) + (x * 7) % 3 // 2
    rect(x, top, x, 54, '#b0607a', tgt=EL)
for x in range(0, DOOR):                                       # Sinai mountains, reddish-brown, lit from the left
    top = ridge(x, NEAR) + ((x * 5) % 4 == 0)
    if top >= 54: continue
    lit = ridge(x + 1, NEAR) >= ridge(x - 1, NEAR)             # left-facing slope catches the light
    rect(x, top, x, 54, '#6a3450' if lit else '#4a2440', tgt=EL)
    px([(x, top)], '#ff9a62' if lit else '#8a4458', tgt=EL)          # rim light from the low sun
    if x % 4 == 0: px([(x, top + 3)], '#3e1c36', tgt=EL)
rect(0, 53, DOOR - 1, 56, '#b45a66', tgt=EL)                   # Gulf of Aqaba at sunset
for x in range(2, DOOR, 4): px([(x, 54 + (x // 4) % 2)], R.choice(['#ffb070', '#e88068', '#d06a6a']), tgt=EL)
for x in range(SUNX - 6, SUNX + 7): px([(x, 54 + (x % 2)), (x + 1, 55 - (x % 2))], R.choice(['#fff0b0', '#ffd27a']), tgt=EL)   # sun glitter
sunset_snap = emisL.copy()
rect(0, 57, DOOR - 1, 70, '#d8d2c4', tgt=EL)                   # town
for _ in range(22):
    x, y, w, h = R.randrange(0, DOOR - 6), R.randrange(57, 68), R.randint(5, 10), R.randint(3, 5)
    rect(x, y, min(DOOR - 1, x + w), y + h, R.choice(['#f2efe8', '#e6e0d4', '#ece6da']), tgt=EL)
    rect(min(DOOR - 1, x + w), y, min(DOOR - 1, x + w), y + h, '#b8b0a0', tgt=EL)
    for wx in range(x + 1, min(DOOR - 2, x + w - 1), 3): px([(wx, y + 2)], R.choice(['#6a6a72', '#4a5a6a', '#8a7a5a']), tgt=EL)
    if R.random() < .5: rect(x + 1, y - 2, x + 3, y - 1, '#9aa0a8', tgt=EL)                          # rooftop water tank
    elif R.random() < .4: px([(x + w - 2, y - 1), (x + w - 3, y - 2)], '#c9ccd2', tgt=EL)              # satellite dish
part(lambda d: d.chord((12, 50, 26, 64), 180, 360), '#e0b640', line=False, shade=False, tgt=EL)    # gold dome
rect(12, 57, 26, 62, '#ece6da', tgt=EL)
rect(72, 40, 74, 60, '#f4f2ee', tgt=EL); px([(73, 38), (73, 39)], '#f4f2ee', tgt=EL); rect(71, 45, 75, 46, '#d8d2c4', tgt=EL)   # white minaret
part(lambda d: d.chord((62, 52, 72, 62), 180, 360), '#efe8d8', line=False, shade=False, tgt=EL)
for (x, y) in ((36, 56), (52, 60), (86, 58)):                 # palms
    rect(x, y, x, y + 12, '#6a5040', tgt=EL)
    for dx, dy in ((-3, -1), (-2, -2), (-1, -2), (1, -2), (2, -2), (3, -1), (-4, 0), (4, 0)): px([(x + dx, y + dy)], '#3f6a3a', tgt=EL)
for _ in range(8):
    x, y = R.randrange(0, DOOR - 8), R.randrange(62, 70)
    part(lambda d, x=x, y=y: d.ellipse((x, y, x + 8, y + 5)), '#4f7a3a', line=False, shade=False, tgt=EL)
# white parapet with a lattice band (as on the photo)
rect(0, 68, DOOR - 1, 84, '#f0ece4', tgt=EL); rect(0, 67, DOOR - 1, 68, '#faf8f2', tgt=EL)
for x in range(2, DOOR - 2, 6):
    for k in range(3): px([(x + k, 73 - k), (x + k, 73 + k), (x + 5 - k, 73 - k), (x + 5 - k, 73 + k)], '#cfc8ba', tgt=EL)
rect(0, 84, DOOR - 1, 85, '#c9c2b4', tgt=EL)
# concrete terrace floor
rect(0, 86, DOOR - 1, AH, '#cdc8be', tgt=EL)
for _ in range(120): px([(R.randrange(0, DOOR), R.randrange(86, AH))], R.choice(['#c2bdb2', '#d6d1c8', '#bab4a8']), tgt=EL)
for y in range(96, AH, 20): rect(0, y, DOOR - 1, y, '#bfb9ae', tgt=EL)
# Arabic floor-seating lounge along the parapet: yellow Bedouin mattresses, back cushions, bolsters, rug, brass tray, lantern
lounge_snap = emisL.copy()
YEL = '#ffd02e'
if 'lounge' not in NEW:
    part(lambda d: d.rectangle((4, 95, 74, 101)), '#b8342a', tgt=EL)                              # red Bedouin rug
    for x in range(6, 73, 6):
        px([(x, 97), (x + 1, 98), (x + 2, 97), (x + 1, 96)], '#ffd02e', tgt=EL); px([(x + 3, 98)], '#2a6a7a', tgt=EL)
    for x in range(5, 74, 2): px([(x, 102)], '#f0d8a8', tgt=EL)                                    # fringe
    for (x0, x1) in ((0, 36), (38, 76)):                                                           # floor mattresses
        part(lambda d, x0=x0, x1=x1: d.rectangle((x0, 87, x1, 94)), YEL, tgt=EL)
        rect(x0 + 1, 91, x1 - 1, 91, '#c8342a', tgt=EL); rect(x0 + 1, 92, x1 - 1, 92, '#2a7a8a', tgt=EL)   # woven band
        for x in range(x0 + 2, x1 - 1, 4): px([(x, 91), (x + 1, 92)], '#fff4c0', tgt=EL)
    for i, x0 in enumerate(range(1, 74, 12)):                                                      # back cushions against the parapet
        c = (YEL, '#f0a020', YEL, '#e06a2a', YEL, '#f0a020', YEL)[i]
        part(lambda d, x0=x0: d.rounded_rectangle((x0, 77, x0 + 11, 88), 3), c, tgt=EL)
        for k in range(3): px([(x0 + 5 - k, 81 + k), (x0 + 5 + k, 81 + k), (x0 + 5 - k, 85 - k), (x0 + 5 + k, 85 - k)], '#c8342a', tgt=EL)   # diamond motif
        px([(x0 + 5, 83)], '#2a7a8a', tgt=EL)
    for x0 in (0, 70):                                                                            # bolsters at the ends
        part(lambda d, x0=x0: d.ellipse((x0, 84, x0 + 6, 92)), '#c8342a', tgt=EL)
        px([(x0 + 3, 86), (x0 + 3, 88), (x0 + 3, 90)], YEL, tgt=EL)
if 'tea' not in NEW:
    part(lambda d: d.ellipse((60, 96, 74, 101)), '#d8a040', tgt=EL)                               # low brass tray table between the chairs and the door
    part(lambda d: d.ellipse((62, 97, 72, 100)), '#f0c860', line=False, shade=False, tgt=EL)
    for x in (62, 67, 72): rect(x, 101, x, 105, '#8a6020', tgt=EL)
    for x in (62, 65): box(x, 94, x + 2, 97, '#f4ece0', shade=False, tgt=EL); rect(x + 1, 96, x + 1, 96, '#b8521c', tgt=EL)   # tea glasses
    box(68, 93, 71, 97, '#d8a040', tgt=EL); px([(72, 94), (73, 95)], '#d8a040', tgt=EL); px([(69, 92), (70, 92)], '#8a6020', tgt=EL)   # teapot
    part(lambda d: d.polygon([(74, 90), (80, 90), (81, 102), (73, 102)]), '#b8862e', tgt=EL)      # Moroccan floor lantern
    rect(75, 93, 79, 99, '#ffd890', tgt=EL); [px([(x, y)], '#8a5a1e', tgt=EL) for x in (76, 78) for y in (94, 96, 98)]
    rect(76, 87, 78, 89, '#b8862e', tgt=EL)
lounge_done = emisL.copy()
# wooden folding table + chairs, the spray bottle
WOOD = '#cc9450'
part(lambda d: d.rectangle((14, 98, 44, 104)), WOOD, tgt=EL)
for x in range(15, 44, 3): rect(x, 99, x, 103, '#b07c3c', tgt=EL)
part(lambda d: d.polygon([(18, 104), (21, 104), (40, 122), (37, 122)]), WOOD, tgt=EL); part(lambda d: d.polygon([(37, 104), (40, 104), (21, 122), (18, 122)]), WOOD, tgt=EL)
for (x0, flip) in ((2, 1), (50, -1)):
    part(lambda d, x0=x0: d.rectangle((x0, 88, x0 + 10, 100)), WOOD, tgt=EL)
    for y in (90, 93, 96): rect(x0 + 1, y, x0 + 9, y, '#b07c3c', tgt=EL)
    part(lambda d, x0=x0: d.rectangle((x0, 104, x0 + 10, 107)), WOOD, tgt=EL)
    part(lambda d, x0=x0: d.polygon([(x0, 100), (x0 + 2, 100), (x0 + 10, 122), (x0 + 8, 122)]), WOOD, tgt=EL)
    part(lambda d, x0=x0: d.polygon([(x0 + 8, 100), (x0 + 10, 100), (x0 + 2, 122), (x0, 122)]), WOOD, tgt=EL)
box(34, 91, 37, 98, '#e88a20', tgt=EL); rect(34, 89, 36, 90, '#f4f4f4', tgt=EL)
for (x0, x1, y) in ((12, 46, 123), (0, 14, 123), (48, 62, 123)):
    rect(x0, y, x1, y + 1, '#b4aea2', tgt=EL)
# palm fronds hanging in from the top-left corner (depth)
for (x, y) in ((0, 0), (6, 4), (12, 2), (2, 9), (18, 6), (9, 12)):
    part(lambda d, x=x, y=y: d.ellipse((x - 4, y - 2, x + 8, y + 4)), '#2a2a2e', line=False, shade=False, tgt=EL)
# the doorway: frame + the pine door swung open onto the terrace
rect(DOOR - 3, 4, DOOR, 112, '#d8cfb4', tgt=EL); rect(0, 3, DOOR, 4, '#d8cfb4', tgt=EL)
part(lambda d: d.polygon([(DOOR - 4, 6), (DOOR - 16, 12), (DOOR - 16, 104), (DOOR - 4, 110)]), '#d9a45c', tgt=EL)
part(lambda d: d.polygon([(DOOR - 6, 14), (DOOR - 14, 18), (DOOR - 14, 52), (DOOR - 6, 50)]), '#dcaa64', shade=False, tgt=EL)
part(lambda d: d.polygon([(DOOR - 6, 60), (DOOR - 14, 62), (DOOR - 14, 98), (DOOR - 6, 100)]), '#dcaa64', shade=False, tgt=EL)
px([(DOOR - 13, 58), (DOOR - 13, 59)], '#c9a063', tgt=EL)
if 'bougainvillea' not in NEW:
    for (x, y, r) in ((60, 4, 5), (70, 2, 6), (80, 5, 5), (89, 3, 6), (95, 8, 4), (52, 2, 4), (91, 14, 3), (94, 20, 3)):   # bougainvillea over the door
        part(lambda d, a=(x - r, y - r // 2 - 1, x + r, y + r // 2 + 1): d.ellipse(a), '#2f6a34', line=False, tgt=EL)
        for k in range(r): px([(x - r + 1 + 2 * k % (2 * r), y - 1 + (k % 3)), (x + (k * 3) % r - r // 2, y + (k % 2))], R.choice(['#ff3aa0', '#e8288a', '#ff6ac0']), tgt=EL)
for (x, c) in ((8, '#3f9a4a'), (30, '#4aa05a'), (52, '#3f9a4a')):                                # potted herbs on the parapet
    box(x, 63, x + 5, 67, '#c86a3a', tgt=EL)
    part(lambda d, x=x, c=c: d.ellipse((x - 2, 57, x + 7, 64)), c, tgt=EL)
terrace_done = emisL.copy()                                     # the lounge plus everything standing in front of it
# golden-hour grade on everything in front of the view: warm, with long low-sun contrast
SP, EP = sunset_snap.load(), emisL.load(); LS, LD = lounge_snap.load(), lounge_done.load()
for y in range(AH):
    for x in range(DOOR + 1):
        c = EP[x, y]
        if c[3] and c != SP[x, y]:
            k = 1.0 if y < 90 else .9
            if LS[x, y] != LD[x, y] and c == LD[x, y]:                       # lounge: stays sunny yellow
                EP[x, y] = (min(255, int(c[0] * 1.02 + 6)), int(c[1] * .9), int(c[2] * .74), 255)
            else:
                EP[x, y] = (min(255, int((c[0] * 1.0 + 16) * k)), int(c[1] * .74 * k), int(c[2] * .56 * k), 255)
# heater bars (self-lit)
if 'heater' not in NEW:
    for y in (180, 185, 190): rect(122, y, 144, y + 2, '#ff6a2a', tgt=EL); rect(122, y + 1, 144, y + 1, '#ffb070', tgt=EL)
    for x in range(122, 145, 3): rect(x, 178, x, 194, '#6a6a72', tgt=EL)

# =====================================================================
# FRONT: chairs, characters, the shared desk across the cut
# =====================================================================
front = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); P = front.load()
part(lambda d: d.rounded_rectangle((80, 102, 112, 142), 3), '#d9a45c')        # Gleb: pine slatted folding chair
for y in range(106, 140, 5): rect(83, y, 109, y + 1, '#b8823e')
part(lambda d: d.rounded_rectangle((209, 104, 239, 142), 6), '#26222e')       # Sude: mesh chair
SUDE_EXAM = False  # her everyday look; True for exam days: Graphic Magic's cap-and-Boğaziçi-jacket render
sude = Image.open(HERE / 'sprites/sude-exam.png').convert('RGBA') if SUDE_EXAM else chibi.sude()
front.alpha_composite(chibi.gleb(), (74, 92)); front.alpha_composite(sude, (202, 92)); P = front.load()
TX0, TX1, TT, TF, MID = 34, 286, 140, 166, 160
box(TX0, TT, MID, TF, '#eadfc8')                                # Dahab half: pale white oak, Apple Store style
for y in (147, 154, 161): rect(TX0 + 2, y, MID - 1, y, '#ddcfb2')
for x in range(TX0 + 9, MID, 23): px([(x, 150), (x + 1, 150), (x + 6, 157)], '#d4c4a4')
box(MID, TT, TX1, TF, '#2e2a32'); rect(MID + 1, TT + 2, TX1 - 2, TT + 2, '#4a4452')     # Istanbul half: dark
box(TX0, TF, MID, TF + 6, '#d8c9aa'); box(MID, TF, TX1, TF + 6, '#1e1a22')
box(TX0 + 6, TF + 6, TX0 + 11, TF + 26, '#d8c9aa'); box(TX1 - 12, TF + 6, TX1 - 7, TF + 26, '#1e1a22')
# Gleb's desk (from the photos)
if 'thermos' not in NEW: box(36, 124, 41, 146, '#1a1a20'); rect(37, 129, 40, 134, '#e30a17'); rect(37, 136, 40, 137, '#f4f4f4')     # thermos with Girco stickers
for x0, h, tea in (() if 'glasses' in NEW else ((44, 18, False), (51, 12, True))):                                                      # ribbed glasses
    box(x0, 146 - h, x0 + 5, 146, '#c9ccd2', shade=False)
    for xx in range(x0 + 1, x0 + 5, 2): rect(xx, 147 - h, xx, 145, '#a9aeb8')
    if tea: rect(x0 + 1, 140, x0 + 4, 145, '#6a3418')
if 'airpods' not in NEW: box(60, 141, 74, 149, '#f2a6b8'); box(64, 142, 70, 147, '#f8f8fa')                                     # pink towel + AirPods
if 'gleb-ipad' not in NEW:
    part(lambda d: d.polygon([(78, 124), (96, 124), (98, 140), (80, 140)]), '#2a2a30')                 # iPad on its keyboard
    box(78, 140, 99, 143, '#2a2a30')
if 'macbook' not in NEW: box(100, 126, 120, 140, '#1c1c22'); box(98, 140, 122, 143, '#2a2a30'); px([(109, 132), (110, 132)], '#c9ccd2')   # black MacBook
if 'errrkeeek' not in NEW: rect(113, 129, 118, 132, '#e30a17'); px([(114, 130), (116, 130), (115, 131)], '#fff3dc')                      # ERRRKEEEK! sticker
if 'xr' not in NEW: part(lambda d: d.polygon([(38, 155), (52, 153), (56, 158), (40, 160)]), '#1a1a20')                    # XR glasses + cable
eline([(56, 157), (66, 160), (76, 156)], '#1a1a20', front); P = front.load()
if 'charger' not in NEW: box(62, 151, 67, 156, '#f4f4f6')                                                                       # charger
if 'knife' not in NEW: part(lambda d: d.polygon([(70, 160), (78, 155), (84, 157), (76, 162)]), '#c8e832'); rect(79, 155, 84, 156, '#c9ccd2')   # Spyderco
if 'ssd' not in NEW: box(88, 151, 97, 158, '#e30a17'); [px([(x, y)], '#a80a14') for x in (90, 93, 96) for y in (153, 156)]                  # Samsung SSD
for i, c in enumerate(() if 'pens' in NEW else ('#e0306a', '#ffd03a', '#2b6ed8', '#3f9a3a', '#c9ccd2')): rect(100 + i, 161 - i, 114 + i, 161 - i, c)   # glitter pens
if 'pin' not in NEW: part(lambda d: d.ellipse((116, 151, 124, 159)), '#1a1a20'); px([(118, 154), (120, 154), (119, 156), (121, 155)], '#e30a17')  # Girco pin
# Gleb's green tactical backpack: hi-res sprite (props.tactical_backpack), composited after the bloom
# Sude's desk (Istanbul)
# Sude's iPad + Magic Keyboard: original ChatGPT sprite (ipad_rear), composited after the bloom
if 'sude-tea' not in NEW: part(lambda d: d.polygon([(204, 146), (208, 146), (207, 149), (208, 154), (204, 154), (205, 149)]), '#b8521c', shade=False)
if 'badge' not in NEW: box(224, 141, 236, 150, '#f4f4f4'); rect(224, 141, 236, 143, '#e30a17'); rect(227, 146, 233, 146, '#9a9aa8')
if 'lambo' not in NEW: part(lambda d: d.polygon([(222, 158), (226, 153), (236, 151), (244, 154), (248, 158)]), '#f2c200')                     # Lamborghini
if 'lambo' not in NEW: rect(227, 153, 234, 154, '#2a3a4a'); box(224, 156, 228, 159, '#151018'); box(241, 156, 245, 159, '#151018')
if 'duck' not in NEW: part(lambda d: d.ellipse((252, 148, 260, 156)), '#ffd03a'); part(lambda d: d.ellipse((256, 144, 262, 150)), '#ffd03a'); px([(263, 147)], '#f08a20')
if 'mug' not in NEW: box(266, 146, 273, 155, '#e9e2d6'); px([(274, 149), (274, 150)], '#1a1016')
if 'ipad' not in NEW: part(lambda d: d.polygon([(240, 124), (254, 124), (256, 140), (242, 140)]), '#2a2a30')                        # iPad on a stand
if 'ipad' not in NEW: box(244, 140, 256, 143, '#3a3a44'); rect(258, 128, 258, 141, '#f4f4f6'); px([(258, 127)], '#9a9aa8')           # stylus
if 'phone' not in NEW: box(258, 130, 264, 142, '#1a1a20'); box(257, 142, 265, 144, '#3a3a44')                                        # phone on a stand
if 'partner' not in NEW: box(146, 167, 174, 171, '#e30a17'); [px([(x, 169)], '#fff3dc') for x in range(149, 172, 3)]                     # Girco partner plaque
# flip clock on the cut
CX0, CY0, CX1, CY1 = 126, 108, 192, 142
box(CX0, CY0, CX1, CY1, '#2a2522'); rect(CX0 + 1, CY0 + 1, CX1 - 1, CY0 + 1, '#4a423c')
cards = []
for i in range(4):
    x = CX0 + 3 + i * 16
    box(x, CY0 + 4, x + 14, CY0 + 24, '#2e2826', shade=False)
    rect(x + 1, CY0 + 14, x + 13, CY0 + 23, '#221d1b'); rect(x, CY0 + 14, x + 14, CY0 + 14, '#0d0a09')
    cards.append((x, CY0 + 4, x + 14, CY0 + 24))
box(CX0 + 6, CY1, CX0 + 12, CY1 + 3, '#1a1416'); box(CX1 - 12, CY1, CX1 - 6, CY1 + 3, '#1a1416')
if 'desklamp' not in NEW:
    eline([(282, 150), (282, 112), (276, 106)], '#2a2232', front); eline([(283, 150), (283, 112), (277, 106)], '#2a2232', front); P = front.load()
    box(276, 148, 288, 152, '#2a2232')
    part(lambda d: d.polygon([(264, 104), (276, 102), (278, 110), (266, 114)]), '#2a2232')

# ================= lighting (one light map per panel) =================
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def newL(amb): return [[list(amb) for _ in range(AW)] for _ in range(AH)]
L = None
def light(cx, cy, r, col, k, ry=1.0, cone=None):
    cr, cg, cb = col
    for y in range(max(0, int(cy - r * ry)), min(AH, int(cy + r * ry))):
        for x in range(max(0, int(cx - r)), min(AW, int(cx + r))):
            dx, dy = (x - cx) / r, (y - cy) / (r * ry)
            d = (dx * dx + dy * dy) ** .5
            if d >= 1: continue
            if cone and not cone(x, y): continue
            v = k * (1 - d) ** 1.6
            q = int(v * 14 + BAYER[y % 4][x % 4] / 16) / 14
            if q <= 0: continue
            l = L[y][x]; l[0] += cr * q; l[1] += cg * q; l[2] += cb * q

L = newL((.30, .27, .44))                                      # Istanbul night
light(160, 96, 150, (1.0, .72, .45), .45, ry=.5)
light(160, 100, 110, (.75, .6, 1.0), .35, ry=.35)
for x in (160, 288): light(x, 10, 34, (1.0, .85, .65), .5, ry=2.2)
for x in range(264, 316, 8): light(x, 61, 14, (1.0, .15, .2), .7, ry=1.2)
light(289, 30, 40, (.55, .5, 1.0), .6)
light(220, 116, 40, (.6, .78, 1.0), 1.0)
light(220, 112, 70, (1.0, .82, .86), .42, ry=.6)
light(274, 140, 66, (1.0, .74, .42), 1.0, cone=lambda x, y: y > 112 and abs(x - 272) < (y - 108) * 1.1)
light(159, 128, 34, (1.0, .35, .30), .35)
LR = L
L = newL((.56, .44, .50))                                      # Dahab, golden hour
light(40, 92, 180, (1.0, .58, .26), .62, ry=.75)               # low sun pouring in through the open door
light(112, 72, 34, (1.0, .66, .32), .55, ry=1.6)              # sun patch on the wall beside the door
light(80, 150, 90, (1.0, .62, .30), .4, ry=.5)                 # warm bounce on the desk
light(133, 186, 56, (1.0, .45, .15), 1.0)                      # heater
light(100, 116, 40, (.6, .7, 1.0), .35)
light(159, 128, 34, (1.0, .35, .30), .3)
LL = L
def seam(y): return 170 - 16 * min(y, 112) / 112 if y <= 112 else 154 if y < 140 else 160   # under the desk the gutter lines up with the desk's split
def apply(layer, pick):
    out = layer.load()
    for y in range(AH):
        for x in range(AW):
            c = out[x, y]
            if not c[3]: continue
            l = pick(x, y)[y][x]
            out[x, y] = (min(255, int(c[0] * l[0])), min(255, int(c[1] * l[1])), min(255, int(c[2] * l[2])), c[3])
apply(base, lambda x, y: LR); apply(baseL, lambda x, y: LL); apply(front, lambda x, y: LL if x < 160 else LR)
emis2 = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); E2 = emis2.load()
# ================= emissive (self-lit) =================
# night sky with stars, crescent and star, warm-lit clouds (the Girco-style Istanbul view)
HZ = 62
for y in range(GY0, 72):
    t = (y - GY0) / (72 - GY0)
    c = '#0c0a14' if t < .3 else '#120e1c' if t < .55 else '#1c1520' if t < .8 else '#2a1d18'
    rect(GX0, y, GX1, y, c, tgt=E)
for _ in range(40): px([(R.randrange(GX0, GX1), R.randrange(GY0, 40))], R.choice(['#e9e2d0', '#8a8070', '#8a8070']), tgt=E)
part(lambda d: d.ellipse((92, 12, 106, 26)), '#e8dcc0', line=False, shade=False, tgt=E)
part(lambda d: d.ellipse((96, 10, 110, 24)), '#0c0a14', line=False, shade=False, tgt=E)
for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): px([(113 + dx, 17 + dy)], '#e8dcc0', tgt=E)
for (cx, cy, w) in ((92, 34, 30), (150, 28, 26), (206, 36, 34), (246, 26, 18), (120, 44, 22)):
    for (dx, dy, rx, ry) in ((-w // 2, 2, w // 3, 4), (0, 0, w // 3, 5), (w // 3, 2, w // 4, 4), (-w // 5, -2, w // 4, 4)):
        part(lambda d, a=(cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry): d.ellipse(a), '#1c1612', line=False, shade=False, tgt=E)
    for x in range(cx - w // 2 - 6, cx + w // 2 + 6):
        for y in range(cy + 2, cy + 9):
            if E[x, y][:3] == hexc('#1c1612') and E[x, y + 1][:3] != hexc('#1c1612'):
                E[x, y] = hexc('#7a5530') + (255,)
                if E[x, y - 1][:3] == hexc('#1c1612'): E[x, y - 1] = hexc('#3e2c1e') + (255,)
# hills packed with houses (lit facades, windows)
for x in range(GX0, GX1 + 1):
    top = HZ - int(8 + 6 * max(0, 1 - abs(x - 110) / 50) + 4 * max(0, 1 - abs(x - 220) / 30))
    rect(x, top, x, 72, '#120e0c', tgt=E)
for row in range(7):
    y0 = HZ - 12 + row * 3
    x = GX0 + R.randrange(0, 4)
    while x < GX1:
        w, h = R.randint(3, 6), R.randint(2, 4)
        if R.random() < .75:
            rect(x, y0, x + w - 1, y0 + h, R.choice(['#3a2a1e', '#4a3424', '#2e2218']), tgt=E)
            rect(x, y0 - 1, x + w - 1, y0 - 1, '#1e1612', tgt=E)
            for wx in range(x + 1, x + w - 1, 2):
                if R.random() < .7: px([(wx, y0 + 1)], R.choice(['#ffc46b', '#ffdd99', '#e8913a']), tgt=E)
        x += w + R.randint(0, 2)
# Süleymaniye-like mosque on the left hill, lit warm
mq, bs = 110, HZ - 12
part(lambda d: d.chord((mq - 9, bs - 9, mq + 9, bs + 7), 180, 360), '#a07a45', line=False, shade=False, tgt=E)
part(lambda d: d.chord((mq - 15, bs - 3, mq - 5, bs + 7), 180, 360), '#8a6638', line=False, shade=False, tgt=E)
part(lambda d: d.chord((mq + 5, bs - 3, mq + 15, bs + 7), 180, 360), '#8a6638', line=False, shade=False, tgt=E)
rect(mq - 16, bs + 2, mq + 16, bs + 6, '#6a4c2c', tgt=E)
for dx, h in ((-20, 22), (-15, 17), (15, 17), (20, 22)):
    rect(mq + dx, bs + 4 - h, mq + dx, bs + 6, '#d0a660', tgt=E); px([(mq + dx, bs + 3 - h)], '#e8dcc0', tgt=E); px([(mq + dx - 1, bs + 9 - h), (mq + dx + 1, bs + 9 - h)], '#d0a660', tgt=E)
for i in range(-12, 13, 3): px([(mq + i, bs + 5)], '#ffc46b', tgt=E)
# Galata tower on the right hill
gt = 222
rect(gt - 3, HZ - 30, gt + 3, HZ - 8, '#8a6a40', tgt=E); rect(gt + 1, HZ - 30, gt + 3, HZ - 8, '#6a4e2c', tgt=E)
part(lambda d: d.polygon([(gt - 4, HZ - 30), (gt + 4, HZ - 30), (gt, HZ - 38)]), '#2a1f17', line=False, shade=False, tgt=E)
rect(gt - 3, HZ - 28, gt + 3, HZ - 28, '#ffc46b', tgt=E)
for y in range(HZ - 25, HZ - 9, 4): px([(gt, y)], '#ffc46b', tgt=E)
# Bosphorus bridge across the view + water with reflections
deck = 70
for tx in (74, 244):
    rect(tx - 1, deck - 24, tx + 2, deck + 6, '#e8e2d6', tgt=E); rect(tx + 2, deck - 24, tx + 2, deck + 6, '#a09888', tgt=E)
    rect(tx - 1, deck - 16, tx + 2, deck - 15, '#8a8276', tgt=E); rect(tx - 1, deck - 6, tx + 2, deck - 5, '#8a8276', tgt=E)
for x in range(76, 243):
    t = (x - 76) / 167; cy = int(deck - 23 + 21 * (1 - (2 * t - 1) ** 2))
    px([(x, cy)], '#a09888', tgt=E)
    px([(x, cy + 1)], '#6a6258', tgt=E)
    if (x - 76) % 4 == 0 and cy < deck - 1: rect(x, cy + 2, x, deck - 1, '#3a332d', tgt=E)
rect(GX0, deck, GX1, deck, '#3a2f25', tgt=E)
for x in range(GX0 + 1, GX1, 3): px([(x, deck), (x, deck - 1)], '#ffc46b', tgt=E)
rect(GX0, deck + 1, GX1, 88, '#0c0a10', tgt=E)
for x in range(GX0 + 2, GX1, 6): px([(x, deck + 2)], '#ffdd99', tgt=E)
for x in range(GX0 + 1, GX1, 2):
    if R.random() < .5: continue
    for y in range(deck + 2, 88):
        f = (y - deck) / 18
        if R.random() < .55 - .4 * f: px([(x, y)], R.choice(['#c98a3c', '#ffc46b', '#7a5428']) if f < .4 else '#4a3220', tgt=E)
# glass railing in front of the view + string lights over the terrace
rect(GX0, 80, GX1, 80, '#9ab0c0', tgt=E)
for x in range(GX0 + 8, GX1, 24): rect(x, 80, x, 88, '#6a7a88', tgt=E)
for i, x in enumerate(range(GX0 + 4, GX1, 7)): px([(x, 9 + (2 if i % 2 else 0))], ['#ffd27a', '#ff9d5c', '#fff3c4'][i % 3], tgt=E)
# mullions (on top of the emissive view)
for x in (GX0 - 2, 127, 192, GX1): rect(x, GY0, x + 2, GY1, '#0e0a12', tgt=E)
rect(GX0, GY1 - 1, GX1, GY1, '#0e0a12', tgt=E)
# PLAN: sticky notes stuck on the glass (left pane)
for i, (x, y) in enumerate(((68, 82), (77, 82), (68, 91), (77, 92), (86, 83))):
    c = ['#fff1a8', '#ffd0dc', '#d6f0b0', '#cfe6ff'][i % 4]
    rect(x, y, x + 7, y + 7, c, tgt=E); rect(x + 1, y + 3, x + 5, y + 3, '#8a7a60', tgt=E); rect(x + 1, y + 5, x + 4, y + 5, '#8a7a60', tgt=E)
# evil eye
part(lambda d: d.ellipse((66, 22, 74, 30)), '#2b6ed8', line=False, shade=False, tgt=E); px([(70, 26)], '#0c0a14', tgt=E); px([(69, 25), (71, 25), (69, 27), (71, 27)], '#ffffff', tgt=E)
# globe lamp, spots, LED strips, TV, lamp bulb, laptop rims, table strip
part(lambda d: d.ellipse((44, 58, 56, 70)), '#ffd9a0', line=False, shade=False, tgt=E)
part(lambda d: d.ellipse((47, 60, 53, 66)), '#fff3d8', line=False, shade=False, tgt=E)
for x in (32, 160, 288): rect(x - 2, 6, x + 2, 7, '#fff3dc', tgt=E)
rect(5, 33, 59, 33, '#ff3a4a', tgt=E); rect(263, 61, 315, 61, '#ff3a4a', tgt=E)
# roadmap TV: Girco-style night map of Istanbul with red member pins + progress strip
rect(264, 18, 314, 40, '#06070c', tgt=E)
rr = random.Random(9)
for y in range(19, 34):
    for x in range(265, 314):
        chan = abs((x - 289) - (y - 26) * .6) < 2.2           # the Bosphorus running diagonally
        horn = 276 < x < 286 and 27 < y < 31                   # Golden Horn inlet
        if chan or horn: continue
        if rr.random() < .28: px([(x, y)], rr.choice(['#ffb347', '#e8913a', '#7a4a1a', '#ffdd99']), tgt=E)
for bx in (284, 290): rect(bx - 2, 22 if bx == 284 else 30, bx + 2, 22 if bx == 284 else 30, '#fff3dc', tgt=E)
for (x, y) in ((270, 24), (274, 29), (279, 23), (281, 31), (296, 21), (300, 26), (305, 30), (309, 23), (276, 21), (302, 32)):
    px([(x, y)], '#ff2a3a', tgt=E); px([(x, y - 1)], '#ff8a90', tgt=E)
rect(264, 34, 314, 40, '#100c18', tgt=E)
rect(268, 37, 310, 37, '#6a6a7a', tgt=E); rect(268, 37, 284, 37, '#ffd03a', tgt=E)
for xx in (272, 282): rect(xx, 35, xx, 37, '#fff3dc', tgt=E); px([(xx + 1, 35), (xx + 2, 35)], '#ffd03a', tgt=E)
for dx, dy in ((0, -1), (0, 0), (0, 1), (-1, 0), (1, 0)): px([(307 + dx, 37 + dy)], '#ff3a4a', tgt=E)
# red member pins blinking in the city behind the glass
for (x, y) in ((96, 58), (134, 56), (168, 60), (205, 55), (236, 59), (150, 63)):
    px([(x, y)], '#ff2a3a', tgt=E); px([(x, y - 1)], '#ff9aa0', tgt=E)
if 'desklamp' not in NEW: rect(265, 110, 274, 111, '#fff0c8', tgt=E2)   # old lamp bulb
if 'gleb-ipad' not in NEW:
    for y in range(126, 139):                                                    # iPad screen: photo grid
        for x in range(81, 96):
            if (x - 81) % 4 != 3 and (y - 126) % 4 != 3: px([(x, y)], R.choice(['#e8a0b0', '#7a9ad8', '#f0d080', '#5a5a6a', '#a0d0a0', '#d08060']), tgt=E2)
rect(MID + 1, TF + 6, TX1 - 1, TF + 6, '#ff3a4a', tgt=E2)
if 'ipad' not in NEW:
    for y in range(126, 139):                                                    # Sude's iPad: a sketch in progress
        for x in range(243, 254):
            px([(x, y)], '#f4eef6', tgt=E2)
    for (x, y) in ((245, 129), (246, 130), (247, 130), (248, 131), (249, 131), (250, 132), (246, 134), (247, 135), (248, 135), (249, 134), (251, 136)):
        px([(x, y)], R.choice(['#c0407a', '#7a44b0']), tgt=E2)
if 'phone' not in NEW:
    for y in range(132, 141):                                                    # phone: Instagram gradient, 30K
        for x in range(259, 264): px([(x, y)], ['#f8b04a', '#e8406a', '#b03ab0', '#6a44c8'][min(3, (y - 132) // 2)], tgt=E2)
    rect(260, 136, 262, 136, '#ffffff', tgt=E2)

# ================= the two panels, cut by a comic gutter =================
left = baseL.copy(); left.alpha_composite(emisL)
right = base.copy(); right.alpha_composite(emis)
img = Image.new('RGBA', (AW, AH), (0, 0, 0, 255)); IP = img.load(); LP = left.load(); RP = right.load()
glow = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); GP = glow.load(); ELp = emisL.load(); ERp = emis.load()
for y in range(AH):
    sx = seam(y)
    for x in range(AW):
        if x < sx - 2:
            IP[x, y] = LP[x, y]
            if ('heater' not in NEW and 121 <= x <= 145 and 177 <= y <= 195) or (x - SUNX) ** 2 + (y - SUNY) ** 2 < 100 or (SUNX - 8 <= x <= SUNX + 8 and 53 <= y <= 56) or ('tea' not in NEW and 75 <= x <= 79 and 93 <= y <= 99): GP[x, y] = ELp[x, y]    # heater, sun, sun glitter
        elif x > sx + 1: IP[x, y] = RP[x, y]; GP[x, y] = ERp[x, y]
        else: IP[x, y] = (12, 8, 14, 255) if x in (int(sx - 2), int(sx + 1)) else (250, 244, 228, 255)
img.alpha_composite(front); img.alpha_composite(emis2)
glow.alpha_composite(emis2)
emis = glow

# ================= upscale + bloom =================
big = img.resize((AW * S, AH * S), Image.NEAREST).convert('RGB')
glow_src = emis.resize((AW * S, AH * S), Image.NEAREST).convert('RGB')
for r, k in ((14, .55), (48, .45)):
    b = glow_src.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: int(v * k))
    big = ImageChops.add(big, b)
# hi-res props on top (2.5x the scene's pixel density), lit to match the night studio
import props
car = props.challenger()
cp = car.load()
for y in range(car.height):
    for x in range(car.width):
        r, g, b, a = cp[x, y]
        if a: cp[x, y] = (int(r * .78), int(g * .72), int(b * .86), a)
big = big.convert('RGBA')
if 'challenger' not in NEW: big.alpha_composite(car.resize((car.width * 2, car.height * 2), Image.NEAREST), (263 * S, 46 * S))
def put(sprite, ax, ay, tint=(.78, .72, .86)):
    sp = sprite.copy(); q = sp.load()
    for yy in range(sp.height):
        for xx in range(sp.width):
            r, g, b2, a = q[xx, yy]
            if a: q[xx, yy] = (int(r * tint[0]), int(g * tint[1]), int(b2 * tint[2]), a)
    big.alpha_composite(sp.resize((sp.width * 2, sp.height * 2), Image.NEAREST), (int(ax * S), int(ay * S)))
# sude-interior: kilim -> shadow -> ottoman -> Boğaziçi jacket, then the shelf and desk props
def put_hi(sid, ax, bottom, tint=(.9, .86, .96)):
    """Original ChatGPT sprite (tools/art/sprites, imported from design-assets), composited at full resolution.
    ax: left edge in scene px; bottom: scene y where it stands."""
    sp = Image.open(ROOT / 'tools/art/sprites' / f'{sid}.png').convert('RGBA'); q = sp.load()
    for yy in range(sp.height):
        for xx in range(sp.width):
            r, g, b2, a = q[xx, yy]
            if a: q[xx, yy] = (int(r * tint[0]), int(g * tint[1]), int(b2 * tint[2]), a)
    big.alpha_composite(sp, (int(ax * S), int(bottom * S) - sp.height))
put_hi('kilim_rug', 286.5, 119.5, tint=(.82, .76, .9))
sh = Image.new('RGBA', (120, 10), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, 119, 9), fill=(10, 6, 12, 120)); big.alpha_composite(sh, (int(294 * S), int(114.5 * S)))
if SUDE_EXAM: put_hi('mustard_pouf', 297.5, 117)     # the bare pouf: the Boğaziçi jacket is on Sude
else: put_hi('jacket_on_pouf', 294.5, 117)           # the pouf with the Boğaziçi jacket draped over it
put_hi('tokyo_torii', 304.6, 58.6)
put_hi('redbull_trophy', 308.2, 82.2)
put_hi('study_books', 261.6, 82.4)
put_hi('gleb_notebook', 141.5, 159.5, tint=(1.0, .97, .94))    # the same notebook, small, in silver glitter
put_hi('sude_notebook', 190.6, 160.5, tint=(.94, .92, 1.0))     # in the purple of her knit (recolor_notebook.py)
put_hi('challenger_card', 209.6, 156.5, tint=(.84, .8, .94))
put_hi('ipad_rear', 194.0, 143.6, tint=(.86, .84, .96))      # Sude's iPad + Magic Keyboard, back to the viewer, on the desk
if 'mvp' not in NEW: big.alpha_composite(Image.new('RGBA', (int(4.6 * S), int(4.6 * S)), (255, 224, 102, 255)), (int(209.2 * S), int(130.2 * S)))   # 'Önce MVP' sticky note on its back
if 'mvp' not in NEW: big.alpha_composite(Image.new('RGBA', (int(3.2 * S), int(.6 * S)), (138, 122, 64, 255)), (int(209.9 * S), int(132.2 * S)))
if 'bookstack' not in NEW: put(props.book_stack(), 160.4, 138.6, tint=(1.0, .93, 1.0))
if 'monster' not in NEW: put(props.monster_ultra_white(), 126.6, 139.6, tint=(1.0, .9, .8))                # Gleb's Monster Zero Ultra (white)
if 'redbull-sf' not in NEW: put(props.redbull_sugarfree(), 132.4, 143.6, tint=(1.0, .9, .8))                  # and a Red Bull Sugarfree in front of it
# original object sprites by catalog ID, bottom-centre in their box, lit for their side of the cut
BEHIND = {'creatine', 'creed', 'cap', 'trophy', 'monstera', 'tea', 'yacht', 'coldbrew', 'salep'}
FRONT_A = front.split()[3].resize((AW * S, AH * S), Image.NEAREST)
TERRACE = {'lounge'}                                            # behind the terrace table, chairs, door and the room's front
_furn = ImageChops.difference(terrace_done.convert('RGB'), lounge_done.convert('RGB')).convert('L').point(lambda v: 255 if v else 0)
FURN_A = ImageChops.lighter(_furn.resize((AW * S, AH * S), Image.NEAREST), FRONT_A)
PLACED = {}
FIRST = ['lounge', 'macbook', 'gleb-ipad', 'desklamp']          # big things first, the small ones lie on or in front of them
def put_obj(oid):
    x0, y0, x1, y1 = OBJECTS[oid]['box_scene']
    top = OBJECTS[oid].get('anchor') == 'top'
    sp = Image.open(HERE / 'sprites' / 'objects' / f'{oid}.png').convert('RGBA')
    tint = (1.0, .93, .86) if x1 <= 160 else (.86, .84, .96)
    q = sp.load()
    for yy in range(sp.height):
        for xx in range(sp.width):
            r, g, b2, a = q[xx, yy]
            if a: q[xx, yy] = (int(r * tint[0]), int(g * tint[1]), int(b2 * tint[2]), a)
    pos = (int((x0 + x1) / 2 * S - sp.width / 2), int(y0 * S) if top else int(y1 * S) - sp.height)
    PLACED[oid] = [round(pos[0] / S), round(pos[1] / S), round((pos[0] + sp.width) / S), round((pos[1] + sp.height) / S)]
    if oid in BEHIND or oid in TERRACE:                                           # in the room: chairs, characters and the desk stay in front
        cover = (FRONT_A if oid in BEHIND else FURN_A).crop((pos[0], pos[1], pos[0] + sp.width, pos[1] + sp.height))
        sp.putalpha(ImageChops.subtract(sp.split()[3], cover))
    big.alpha_composite(sp, pos)
for oid in [o for o in FIRST if o in NEW] + sorted(NEW - {'heater'} - set(FIRST)): put_obj(oid)
bag = Image.open(ROOT / 'tools/art/sprites/backpack_closed.png').convert('RGBA')   # original ChatGPT roll-top (design-assets 3e48624)
bag = bag.rotate(-7, resample=Image.NEAREST, expand=True)                          # leaning a little to the right
desk_snap = big.copy()
BAG_CX, BAG_FLOOR = 73.5, 198.6                                                   # bottom-centre anchor under the desk
put(bag, BAG_CX - bag.width * .2, BAG_FLOOR - bag.height * .4, tint=(.80, .66, .60))   # in the desk's shadow
if 'heater' in NEW: put_obj('heater')                                             # under the desk, like the bag
big.paste(desk_snap.crop((34 * S, 166 * S, 161 * S, 173 * S)), (34 * S, 166 * S))  # the desk front stays in front of the bag
big = big.convert('RGB')
if '--site' in sys.argv:
    import json
    site = ROOT / 'src' / 'images'
    big.save(site / 'office.webp', 'WEBP', quality=90, method=6)
    meta = dict(
        size=[AW, AH], cards=[list(c) for c in cards], clock=[CX0, CY0, CX1, CY1],
        chips=dict(gleb=[96, 92], sude=[224, 92]),
        # floor lines on Gleb's side where the agent robots walk: [x from, x to, ground y]
        walkways=dict(parapet=[2, 80, 68], terrace=[2, 88, 124], desk=[46, 110, 199]),
        tags=dict(roadmap=[262, 37]),
        **({'signup': PLACED['sign']} if 'sign' in PLACED else {}),   # the content-creator sandwich board
        captions=dict(gleb=[60, 8, 'Africa/Cairo', 'DAHAB'], sude=[176, 6, 'Europe/Istanbul', 'İSTANBUL']),
        pins=[[205, 55], [236, 59], [270, 24], [279, 23], [296, 21], [305, 30], [309, 23]],
        glitter=[[143, 149], [149, 151], [146, 154.5], [149.5, 157]], stars=[[176, 16], [200, 11], [226, 19], [244, 8], [188, 24], [238, 28]],
        leds=[[263, 61, 315, 61], [MID + 1, TF + 6, TX1 - 1, TF + 6]],
        eggs=[
            dict(id='backpack', r=[60, 166, 88, 199], tr='Gleb\'in sipariş roll-top çantası · iki laptop için', en='Gleb\'s custom roll-top backpack · fits two laptops'),
            dict(id='terrace', r=[0, 103, 64, 124], tr='Dahab terası', en='The Dahab terrace'),
            dict(id='lounge', r=[0, 76, 76, 102], tr='Bedevi oturma köşesi · sarı minderler', en='Bedouin lounge · yellow floor cushions'),
            dict(id='tea', r=[59, 91, 82, 106], tr='Bakır tepside çay', en='Tea on a brass tray'),
            dict(id='monstera', r=[98, 66, 122, 112], tr='Monstera', en='Monstera'),
            dict(id='bougainvillea', r=[48, 0, 98, 22], tr='Begonvil', en='Bougainvillea'),
            dict(id='creatine', r=[103, 15, 113, 24], tr='Kreatin', en='Creatine'),
            dict(id='creed', r=[114, 14, 121, 24], tr='Creed Royal Water', en='Creed Royal Water'),
            dict(id='cap', r=[119, 33, 144, 49], tr='Hackathon kepi · imzalı', en='Hackathon cap · signed'),
            dict(id='trophy', r=[142, 35, 154, 47], tr='Hackathon kupası', en='Hackathon trophy'),
            dict(id='macbook', r=[98, 126, 122, 143], tr='Gleb\'in MacBook\'u', en='Gleb\'s MacBook'),
            dict(id='gleb-ipad', r=[78, 124, 99, 143], tr='Gleb\'in iPad\'i · fotoğraflar', en='Gleb\'s iPad · photos'),
            dict(id='charger', r=[62, 151, 67, 156], tr='Şarj aleti', en='Charger'),
            dict(id='pens', r=[102, 155, 116, 162], tr='Simli jel kalemler', en='Glitter gel pens'),
            dict(id='sunglasses', r=[131, 18, 141, 24], tr='Güneş gözlüğü', en='Sunglasses'),
            dict(id='shelf-bottle', r=[123, 10, 130, 24], tr='Su şişesi', en='Water bottle'),
            dict(id='desklamp', r=[264, 102, 289, 153], tr='Masa lambası', en='Desk lamp'),
            dict(id='sude-tea', r=[203, 145, 209, 155], tr='Sude\'nin çayı', en='Sude\'s tea'),
            dict(id='mug', r=[265, 145, 275, 156], tr='Kupa', en='Mug'),
            dict(id='heater', r=[115, 171, 151, 199], tr='Dahab kışı: kuvars ısıtıcı', en='Dahab winter: quartz heater'),
            dict(id='thermos', r=[35, 123, 42, 147], tr='Girişimciler Co. termosu', en='Girişimciler Co. thermos'),
            dict(id='glasses', r=[43, 127, 57, 147], tr='Çay', en='Tea'),
            dict(id='airpods', r=[59, 140, 75, 150], tr='AirPods', en='AirPods'),
            dict(id='xr', r=[37, 152, 57, 161], tr='XR gözlük', en='XR glasses'),
            dict(id='knife', r=[69, 154, 85, 163], tr='Spyderco', en='Spyderco'),
            dict(id='ssd', r=[87, 150, 98, 159], tr='Samsung SSD', en='Samsung SSD'),
            dict(id='pin', r=[115, 150, 125, 160], tr='Girişimciler Co. rozeti', en='Girişimciler Co. pin'),
            dict(id='challenger', r=[262, 44, 304, 60], tr='Dodge Challenger · Organic Salep giydirmesi', en='Dodge Challenger · Organic Salep wrap'),
            dict(id='yacht', r=[269, 61, 307, 85], tr='Yat modeli', en='Yacht model'),
            dict(id='lambo', r=[221, 150, 249, 160], tr='Lamborghini modeli', en='Lamborghini model'),
            dict(id='badge', r=[223, 140, 237, 151], tr='Hackathon yaka kartı', en='Hackathon badge'),
            dict(id='duck', r=[251, 143, 264, 157], tr='Hata ayıklama ördeği', en='Debugging duck'),
            dict(id='ipad-sude', r=[194, 127, 218, 144], tr='Sude\'nin iPad\'i · Magic Keyboard', en='Sude\'s iPad · Magic Keyboard'),
            dict(id='mvp', r=[209, 130, 214, 135], tr='"Önce MVP, sonra gerisi."', en='"MVP first, the rest later."'),
            dict(id='ipad', r=[239, 123, 259, 144], tr='Sude\'nin iPad\'i · eskiz', en='Sude\'s iPad · a sketch'),
            dict(id='phone', r=[256, 129, 266, 145], tr='Instagram · 30K+ takipçi', en='Instagram · 30K+ followers'),
            dict(id='errrkeeek', r=[112, 128, 119, 133], tr='"ERRRKEEEK!"', en='"ERRRKEEEK!"'),
            dict(id='partner', r=[145, 166, 175, 172], tr='Partner · Girişimciler Company', en='Partner · Girişimciler Company'),
            dict(id='coldbrew', r=[269, 81, 275, 98], tr='Cold brew', en='Cold brew'),
            dict(id='salep', r=[278, 88, 287, 98], tr='Salep', en='Salep'),
            dict(id='jacket', r=[297, 100, 314, 117], tr='Hardal puf · Boğaziçi ceketi bugün Sude\'nin üstünde', en='Mustard ottoman · the Boğaziçi jacket is on Sude today') if SUDE_EXAM else
            dict(id='jacket', r=[294, 89, 317, 117], tr='Boğaziçi Üniversitesi ceketi · hardal puf', en='Boğaziçi University jacket · mustard ottoman'),
            dict(id='kilim', r=[287, 113, 319, 119], tr='Kilim', en='Kilim rug'),
            dict(id='torii', r=[305, 50, 314, 58], tr='Tokyo torii hatırası', en='Tokyo torii souvenir'),
            dict(id='redbull', r=[308, 70, 316, 82], tr='Red Bull Basement · Tokyo kupası', en='Red Bull Basement · Tokyo trophy'),
            dict(id='books', r=[262, 71, 272, 82], tr='Satış, pazarlama, büyüme, ekonomi kitapları', en='Sales, marketing, growth, economics books'),
            dict(id='gleb-notebook', r=[141, 147, 151, 160], tr='Gleb\'in defteri · gümüş simli', en='Gleb\'s notebook · silver glitter'),
            dict(id='girconote', r=[190, 144, 202, 161], tr='Sude\'nin defteri · Girişimciler Co.', en='Sude\'s notebook · Girişimciler Co.'),
            dict(id='bookstack', r=[160, 138, 192, 160], tr='Hamster çay partisi kitapları', en='Hamster tea-party books'),
            dict(id='monster', r=[126, 139, 132, 153], tr='Monster Energy Zero Ultra', en='Monster Energy Zero Ultra'),
            dict(id='redbull-sf', r=[132, 143, 137, 155], tr='Red Bull Sugarfree', en='Red Bull Sugarfree'),
            dict(id='card', r=[210, 150, 218, 156], tr='Challenger kartı', en='Challenger card'),
        ],
    )
    for egg in meta['eggs']:
        if egg['id'] in PLACED: egg['r'] = PLACED[egg['id']]            # the hitbox follows the sprite as placed
    (site / 'office.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')
    print('site export:', (site / 'office.webp').stat().st_size, 'bytes'); sys.exit(0)
OUT.mkdir(parents=True, exist_ok=True)
big.save(OUT / 'office.png'); print('saved', OUT / 'office.png')
