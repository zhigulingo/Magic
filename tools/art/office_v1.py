"""Office scene v1: Gleb & Sude at the shared desk with the countdown clock.

Hilltop glass studio at night with the Istanbul view (Girco-style), lofi lighting
(each light source has its own colour, stepped pixel light + bloom) and hackathon
easter eggs on the shelves. Static mockup; the site version will animate it.

    python3 tools/art/office_v1.py        # writes docs/design/v1/office.png and shelves.png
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
OUT = ROOT / "docs" / "design" / "v1"
sys.path.insert(0, str(HERE))
import chibi  # noqa: E402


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
part(lambda d: d.polygon([(270, 78), (306, 78), (302, 82), (274, 82)]), '#f4f2ee')                 # yacht hull
rect(274, 76, 300, 77, '#a0704a'); box(280, 72, 292, 76, '#f4f2ee'); rect(283, 73, 290, 74, '#2b4d6e')
rect(287, 54, 287, 71, '#c9a063') if False else None
rect(286, 62, 286, 75, '#8a6a4a'); part(lambda d: d.polygon([(287, 62), (296, 73), (287, 73)]), '#efe8da', shade=False)
box(278, 82, 296, 84, '#6a4a36')
part(lambda d: d.ellipse((302, 86, 316, 100)), '#151018'); px([(309, 93)], '#e30a17')                # vinyl on the floor shelf
box(262, 86, 300, 110, '#2e2632'); rect(281, 88, 281, 108, '#1e1826')
# evil-eye charm hanging by the glass
rect(70, 6, 70, 22, '#c9c2b6')
# chairs + characters (front layer)
front = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); P = front.load()
for cx in (100, 212):
    part(lambda d, cx=cx: d.rounded_rectangle((cx - 15, 104, cx + 15, 142), 6), '#26222e')
front.alpha_composite(chibi.gleb(), (78, 92)); front.alpha_composite(chibi.sude(), (190, 92)); P = front.load()
# the shared table (darker, tech)
TX0, TX1, TT, TF = 58, 262, 140, 166
box(TX0, TT, TX1, TF, '#2e2a32')
rect(TX0 + 2, TT + 2, TX1 - 2, TT + 2, '#4a4452')
box(TX0, TF, TX1, TF + 6, '#1e1a22')
for x in (TX0 + 6, TX1 - 12): box(x, TF + 6, x + 5, TF + 26, '#1e1a22')
# laptops with stickers
for x in (104, 194):
    box(x, 126, x + 20, 140, '#a4a8b0'); box(x - 2, 140, x + 22, 143, '#7a808a')
    px([(x + 4, 129), (x + 5, 129), (x + 4, 130), (x + 5, 130)], '#e30a17'); px([(x + 14, 132), (x + 15, 132), (x + 15, 133)], '#ffd03a'); px([(x + 9, 135), (x + 10, 135)], '#5fae55')
# flip clock (centre)
CX0, CY0, CX1, CY1 = 126, 108, 192, 142
box(CX0, CY0, CX1, CY1, '#2a2522'); rect(CX0 + 1, CY0 + 1, CX1 - 1, CY0 + 1, '#4a423c')
cards = []
for i in range(4):
    x = CX0 + 3 + i * 16
    box(x, CY0 + 4, x + 14, CY0 + 24, '#2e2826', shade=False)
    rect(x + 1, CY0 + 14, x + 13, CY0 + 23, '#221d1b'); rect(x, CY0 + 14, x + 14, CY0 + 14, '#0d0a09')
    cards.append((x, CY0 + 4, x + 14, CY0 + 24))
box(CX0 + 6, CY1, CX0 + 12, CY1 + 3, '#1a1416'); box(CX1 - 12, CY1, CX1 - 6, CY1 + 3, '#1a1416')
# hackathon table: pizza box, energy cans, tea glass, badge, rubber duck, sketchbook
box(62, 146, 84, 162, '#c9a063'); rect(64, 148, 82, 160, '#e8c070')                               # open pizza box
part(lambda d: d.polygon([(66, 150), (76, 150), (71, 158)]), '#f0c040', line=False); px([(69, 152), (72, 153), (71, 155)], '#c0392b')
box(88, 146, 92, 155, '#e30a17'); rect(89, 148, 89, 153, '#ff8a8a'); box(94, 148, 98, 157, '#1a1a22'); rect(95, 150, 95, 155, '#5fae55')   # cans
part(lambda d: d.polygon([(178, 148), (182, 148), (181, 151), (182, 156), (178, 156), (179, 151)]), '#b8521c', shade=False)   # tea glass
box(134, 150, 158, 160, '#efe8da'); rect(146, 150, 146, 160, '#c9bfae'); rect(136, 153, 143, 153, '#9a8e80'); rect(149, 153, 156, 153, '#9a8e80')
box(162, 150, 174, 160, '#f4f4f4'); rect(162, 150, 174, 152, '#e30a17'); rect(165, 155, 171, 155, '#9a9aa8'); rect(168, 144, 168, 149, '#e30a17')  # hackathon badge + lanyard
part(lambda d: d.ellipse((228, 148, 236, 156)), '#ffd03a'); part(lambda d: d.ellipse((232, 144, 238, 150)), '#ffd03a'); px([(239, 147)], '#f08a20')   # rubber duck
box(244, 146, 251, 155, '#e9e2d6'); px([(252, 149), (252, 150)], '#1a1016')                       # mug
# desk lamp (right end)
eline([(256, 150), (256, 112), (250, 106)], '#2a2232', front); eline([(257, 150), (257, 112), (251, 106)], '#2a2232', front); P = front.load()
box(250, 148, 262, 152, '#2a2232')
part(lambda d: d.polygon([(238, 104), (250, 102), (252, 110), (240, 114)]), '#2a2232')

# ================= lighting =================
AMB = (.30, .27, .44)
L = [[list(AMB) for _ in range(AW)] for _ in range(AH)]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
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
light(160, 96, 150, (1.0, .72, .45), .45, ry=.5)                   # city glow through the glass (warm)
light(160, 100, 110, (.75, .6, 1.0), .35, ry=.35)                  # night-blue spill on the terrace
light(52, 66, 44, (1.0, .70, .35), .9)                              # globe lamp (shelf 3)
for x in (32, 160, 288): light(x, 10, 34, (1.0, .85, .65), .5, ry=2.2)   # ceiling spots
for x in range(6, 60, 8): light(x, 33, 14, (1.0, .15, .2), .7, ry=1.2)   # red LED under shelf 1
for x in range(264, 316, 8): light(x, 61, 14, (1.0, .15, .2), .7, ry=1.2) # red LED under right shelf
light(289, 30, 40, (.55, .5, 1.0), .6)                              # roadmap TV
for x in (106, 212): light(x, 116, 40, (.6, .78, 1.0), 1.0)        # laptops on faces
light(156, 112, 100, (1.0, .82, .86), .42, ry=.6)                  # soft key light
light(250, 140, 66, (1.0, .74, .42), 1.0, cone=lambda x, y: y > 112 and abs(x - 248) < (y - 108) * 1.1)
light(159, 128, 34, (1.0, .35, .30), .35)                          # clock
for layer in (base, front):
    out = layer.load()
    for y in range(AH):
        for x in range(AW):
            c = out[x, y]
            if not c[3]: continue
            l = L[y][x]
            out[x, y] = (min(255, int(c[0] * l[0])), min(255, int(c[1] * l[1])), min(255, int(c[2] * l[2])), c[3])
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
rect(241, 110, 250, 111, '#fff0c8', tgt=E2)
for x in (106, 196): rect(x, 126, x + 16, 126, '#cfe0ff', tgt=E2)
rect(TX0 + 1, TF + 6, TX1 - 1, TF + 6, '#ff3a4a', tgt=E2)
# foreground silhouettes (depth): big leaves bottom-left, dark
fg = Image.new('RGBA', (AW, AH), (0, 0, 0, 0)); FG = fg.load()
for (x0, y0, x1, y1) in ((-10, 150, 26, 186), (6, 168, 44, 204), (-6, 178, 22, 212), (20, 186, 56, 214)):
    part(lambda d, a=(x0, y0, x1, y1): d.ellipse(a), '#140e18', line=False, shade=False, tgt=FG)
img = base.copy(); img.alpha_composite(emis); img.alpha_composite(front); img.alpha_composite(emis2); img.alpha_composite(fg)
emis.alpha_composite(emis2)

# ================= upscale + bloom + live text =================
big = img.resize((AW * S, AH * S), Image.NEAREST).convert('RGB')
glow_src = emis.resize((AW * S, AH * S), Image.NEAREST).convert('RGB')
for r, k in ((14, .55), (48, .45)):
    b = glow_src.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: int(v * k))
    big = ImageChops.add(big, b)
if '--site' in sys.argv:
    # site export: the lit scene without any text; live text and motion are added by the page
    import json
    site = ROOT / 'src' / 'images'
    big.save(site / 'office-v1.webp', 'WEBP', quality=90, method=6)
    meta = dict(
        size=[AW, AH],
        cards=[list(c) for c in cards], clock=[CX0, CY0, CX1, CY1],
        chips=dict(gleb=[100, 92], sude=[212, 92]),
        tags=dict(plan=[68, 101], archive=[6, 113], roadmap=[262, 44]),
        pins=[[96, 58], [134, 56], [168, 60], [205, 55], [236, 59], [150, 63], [270, 24], [279, 23], [296, 21], [305, 30], [309, 23]],
        stars=[[x, y] for x, y in ((80, 12), (130, 20), (150, 9), (176, 16), (200, 11), (226, 19), (244, 8), (118, 30), (188, 24), (238, 28))],
        leds=[[5, 33, 59, 33], [263, 61, 315, 61], [TX0 + 1, TF + 6, TX1 - 1, TF + 6]],
        eggs=[
            dict(id='cap', r=[30, 14, 58, 30], tr='Hackathon kepi · imzalı', en='Hackathon cap · signed'),
            dict(id='lambo', r=[8, 42, 35, 52], tr='Lamborghini modeli', en='Lamborghini model'),
            dict(id='trophy', r=[40, 37, 56, 52], tr='Hackathon kupası', en='Hackathon trophy'),
            dict(id='challenger', r=[265, 47, 301, 60], tr='Dodge Challenger · siyah-kırmızı', en='Dodge Challenger · black and red'),
            dict(id='yacht', r=[269, 61, 307, 85], tr='Yat modeli', en='Yacht model'),
            dict(id='pizza', r=[62, 146, 84, 162], tr='Gece yarısı pizzası', en='Midnight pizza'),
            dict(id='cans', r=[88, 146, 98, 157], tr='Enerji içecekleri', en='Energy drinks'),
            dict(id='badge', r=[162, 144, 174, 160], tr='Hackathon yaka kartı', en='Hackathon badge'),
            dict(id='duck', r=[228, 144, 240, 156], tr='Hata ayıklama ördeği', en='Debugging duck'),
            dict(id='tea', r=[177, 147, 183, 157], tr='İnce belli çay bardağı', en='Turkish tea glass'),
            dict(id='nazar', r=[65, 20, 75, 31], tr='Nazar boncuğu', en='Evil eye charm'),
            dict(id='vinyl', r=[301, 85, 317, 101], tr='Plak', en='Vinyl record'),
            dict(id='lamp', r=[43, 57, 57, 71], tr='Küre lamba', en='Globe lamp'),
        ],
    )
    (site / 'office-v1.json').write_text(json.dumps(meta, ensure_ascii=False), encoding='utf-8')
    print('site export:', (site / 'office-v1.webp').stat().st_size, 'bytes')
    sys.exit(0)
D = ImageDraw.Draw(big)
F7 = lambda n: font('pixelify-700.woff2', n)
secs = int((dt.datetime(2026, 12, 31, 21, tzinfo=dt.timezone.utc) - dt.datetime.now(dt.timezone.utc)).total_seconds())
vals = [secs // 86400, secs % 86400 // 3600, secs % 3600 // 60, secs % 60]
digits = Image.new('RGB', big.size, (0, 0, 0)); DG = ImageDraw.Draw(digits)
for (x0, y0, x1, y1), v, lab in zip(cards, vals, ['GÜN', 'SAAT', 'DAKİKA', 'SANİYE']):
    t = f'{v:02d}'; f = F7(48); w = D.textlength(t, font=f)
    for dd in (DG, D): dd.text(((x0 + x1 + 1) * S / 2 - w / 2, y0 * S + 20), t, font=f, fill='#fff4e6')
    f2 = F7(16); w2 = D.textlength(lab, font=f2); D.text(((x0 + x1 + 1) * S / 2 - w2 / 2, (CY1 - 8) * S + 6), lab, font=f2, fill='#ff6a72')
for i in range(3):
    x = (cards[i][2] + 1) * S
    for y in (CY0 + 10, CY0 + 18):
        for dd in (DG, D): dd.rectangle((x + 1, y * S, x + 5, y * S + 4), fill='#ff3a4a')
big = ImageChops.add(big, digits.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .5)))
D = ImageDraw.Draw(big)
def chip(cx, y, t, col):
    f = F7(24); w = D.textlength(t, font=f)
    D.rectangle((cx - w / 2 - 10, y, cx + w / 2 + 10, y + 36), fill='#16101e')
    D.polygon([(cx - 7, y + 36), (cx + 7, y + 36), (cx, y + 45)], fill='#16101e'); D.text((cx - w / 2, y + 5), t, font=f, fill=col)
chip(100 * S, 92 * S - 50, 'GLEB', '#a8e07a'); chip(212 * S, 92 * S - 50, 'SUDE', '#d0aaf8')
def tag(x, y, t, n):
    f = F7(20); D.text((x, y), t, font=f, fill='#ffd03a'); D.text((x + D.textlength(t, font=f), y), n, font=f, fill='#b9b3c9')
tag(68 * S, 100 * S + 2, 'PLAN', ' · 8'); tag(6 * S, 112 * S + 6, 'ARŞİV', ' · 24'); tag(262 * S, 43 * S + 4, 'YOL HARİTASI', ' · 2/3')
OUT.mkdir(parents=True, exist_ok=True)
big.save(OUT / 'office.png')
Lc, Rc = big.crop((0, 60, 330, 560)), big.crop((1290, 60, 1600, 560))
sh = Image.new('RGB', (1280, 1000), (10, 8, 14))
sh.paste(Lc.resize((660, 1000), Image.NEAREST), (0, 0)); sh.paste(Rc.resize((620, 1000), Image.NEAREST), (660, 0))
sh.save(OUT / 'shelves.png')
print('countdown at render:', vals)
