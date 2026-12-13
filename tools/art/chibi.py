"""Chibi pixel characters Gleb and Sude (v1), 44x64 sprites.

Drawn from owner-supplied reference photos that are not stored in this repo.
    python3 tools/art/chibi.py docs/design/v1     # writes gleb.png, sude.png, characters.png
"""
from PIL import Image, ImageDraw
import sys

W, H = 44, 64
OUTL = (26, 16, 22)

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def ramp(base):
    r, g, b = hexc(base)
    hi = tuple(min(255, int(c + (255 - c) * .28)) for c in (r, g, b))
    sh = (int(r * .68), int(g * .62), int(b * .72))
    return hi, (r, g, b), sh

class Pen:
    def __init__(self, m, v):
        self.d, self.v = ImageDraw.Draw(m), v
    def __getattr__(self, name):
        fn = getattr(self.d, name)
        def call(*a, **k):
            k.setdefault('fill', self.v)
            if name == 'chord':
                k.setdefault('outline', self.v)
            return fn(*a, **k)
        return call

class Fig:
    def __init__(self):
        self.img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def part(self, draw_fn, color, line=True, shade=True, erase=None):
        m = Image.new('1', (W, H), 0); draw_fn(Pen(m, 1))
        if erase:
            erase(Pen(m, 0))
        M = m.load(); P = self.img.load()
        hi, mid, sh = ramp(color)
        inside = lambda x, y: 0 <= x < W and 0 <= y < H and M[x, y]
        for y in range(H):
            for x in range(W):
                if not M[x, y]: continue
                edge = not (inside(x-1, y) and inside(x+1, y) and inside(x, y-1) and inside(x, y+1))
                if line and edge: c = OUTL
                elif shade and (not inside(x+2, y) or not inside(x, y+2)): c = sh
                elif shade and (not inside(x-2, y) or not inside(x, y-2)) and (x + y) % 1 == 0: c = hi
                else: c = mid
                P[x, y] = c + (255,)
    def px(self, pts, color):
        P = self.img.load(); c = hexc(color) + (255,) if isinstance(color, str) else color + (255,)
        for x, y in pts: P[x, y] = c
    def rect(self, x0, y0, x1, y1, color):
        self.px([(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], color)

SKIN = '#f3c6a2'

EYE = [".DD.", "DWWD", "DWDD", "DIID", ".DD."]

GEYE = ["DDDD", "DWDI", "DDII"]          # adult, calmer eyes for Gleb
SEYE = ["DDDDD", "DWWDD", "DWDID", "DIIII", ".III."]   # big sparkly eyes for Sude

def eyes(f, lx, rx, y, iris, lashes=False, pat=None):
    pal = {'D': '#24141a', 'W': '#fffaf0', 'I': iris}
    pat = pat or EYE
    for ex in (lx, rx):
        for j, row in enumerate(pat):
            for i, ch in enumerate(row):
                if ch != '.':
                    f.px([(ex + i, y + j)], pal[ch])
    if lashes:
        f.px([(lx - 1, y), (lx - 1, y - 1), (rx + 4, y), (rx + 4, y - 1)], '#24141a')

def gleb():
    f = Fig()
    cx = 22
    # legs + sneakers
    # sneakers first: baggy pants stack over them, only the toes show
    f.part(lambda d: d.rectangle((10, 56, 20, 61)), '#ece4d6')
    f.part(lambda d: d.rectangle((23, 56, 33, 61)), '#ece4d6')
    f.px([(x, 61) for x in list(range(11, 20)) + list(range(24, 33))], '#9a9286')
    # baggy beige cargo pants: wide legs flaring to the floor
    f.part(lambda d: d.polygon([(13, 46), (21, 46), (21, 59), (9, 59)]), '#c9b089')
    f.part(lambda d: d.polygon([(22, 46), (30, 46), (34, 59), (22, 59)]), '#c9b089')
    for x0 in (12, 28):                                                                             # side cargo pockets
        f.rect(x0, 51, x0 + 2, 54, '#9c8058'); f.rect(x0, 51, x0 + 2, 51, '#6e5638'); f.px([(x0 + 1, 52)], '#d8c29c')
    for y in (55, 57):                                                                              # stacked folds at the hem
        f.rect(11, y, 19, y, '#a68c64'); f.rect(24, y, 32, y, '#a68c64')
    f.px([(16, 50), (17, 51), (25, 50), (26, 51), (18, 53), (24, 53)], '#a68c64')                   # creases
    # hoodie body + arms
    f.part(lambda d: d.rounded_rectangle((11, 31, 32, 49), 4), '#5f8f3e')
    f.part(lambda d: d.rounded_rectangle((7, 33, 13, 47), 3), '#5f8f3e')
    f.part(lambda d: d.rounded_rectangle((30, 33, 36, 47), 3), '#5f8f3e')
    f.part(lambda d: d.ellipse((7, 45, 12, 50)), SKIN)
    f.part(lambda d: d.ellipse((31, 45, 36, 50)), SKIN)
    # hood behind the head
    f.part(lambda d: d.ellipse((5, 3, 38, 36)), '#5f8f3e')
    # head
    f.part(lambda d: d.ellipse((9, 8, 34, 33)), SKIN)
    # hair tufts under the cap
    f.part(lambda d: (d.polygon([(10, 17), (15, 17), (12, 24)]), d.polygon([(28, 17), (33, 17), (32, 24)]), d.polygon([(15, 17), (21, 17), (17, 21)])), '#a5774c')
    # cap dome + brim
    f.part(lambda d: d.chord((9, 4, 34, 28), 180, 360), '#6f6e78')
    f.part(lambda d: d.rounded_rectangle((7, 15, 36, 19), 2), '#5a5962')
    f.rect(12, 10, 19, 10, '#d8323d'); f.rect(13, 11, 15, 11, '#d8323d'); f.px([(27, 11), (28, 11), (27, 12)], '#d8323d')  # embroidery
    f.rect(21, 5, 22, 5, '#5a5962')
    # drawstrings ending in two bullet casings
    f.px([(19, 33), (19, 34), (19, 35), (19, 36), (24, 33), (24, 34), (24, 35), (24, 36), (24, 37)], '#efe6c8')
    for x0, y0 in ((18, 37), (23, 38)):
        f.rect(x0, y0, x0 + 2, y0 + 3, '#c9962e')       # brass body
        f.px([(x0, y0), (x0, y0 + 1), (x0, y0 + 2)], '#f0cf6e')  # shine
        f.rect(x0, y0 + 3, x0 + 2, y0 + 3, '#8a6420')   # rim
        f.px([(x0 + 1, y0 + 3)], '#5a3e14')             # primer
    # print: spider web in the left chest corner
    web = '#d8d8de'
    f.px([(x, 41) for x in range(15, 20)] + [(15, y) for y in range(41, 48)] + [(16, 42), (17, 43), (18, 44), (19, 45)], web)
    f.px([(18, 42), (16, 44), (19, 43), (17, 46)], web)
    # print: bullet holes punched in a steel plate on the right chest
    f.rect(23, 43, 29, 48, '#8d929c'); f.rect(23, 43, 29, 43, '#b9bec8'); f.rect(29, 43, 29, 48, '#6a6f79'); f.rect(23, 48, 29, 48, '#6a6f79')
    for hx, hy in ((25, 45), (28, 44), (27, 47)):
        f.px([(hx, hy)], '#1c1c22')
        f.px([(hx - 1, hy), (hx, hy - 1)], '#dfe3ea')
        f.px([(hx + 1, hy), (hx, hy + 1)], '#5a5e68')
    # face: 31, calmer eyes, thicker brows, stubble, confident smile
    P = f.img.load()
    for y in range(26, 34):
        for x in range(10, 34):
            if P[x, y][3] and P[x, y][:3] in ramp(SKIN) and (x + y) % 2 == 0 and (y >= 30 or (y >= 28 and (x < 13 or x > 30))):
                P[x, y] = hexc('#d7a282') + (255,)
    eyes(f, 13, 26, 22, '#7f99a8', pat=GEYE)
    f.rect(12, 19, 17, 19, '#7a5636'); f.rect(13, 20, 16, 20, '#7a5636')
    f.rect(26, 19, 31, 19, '#7a5636'); f.rect(27, 20, 30, 20, '#7a5636')
    f.px([(21, 25), (21, 26)], '#d99a7a')                                   # nose
    f.rect(19, 29, 24, 29, '#7a2c30'); f.px([(18, 28), (25, 28)], '#7a2c30')  # smile
    f.rect(19, 30, 24, 30, '#f4ece2')                                        # a hint of teeth
    f.rect(19, 31, 24, 31, '#c98f73')
    return f.img

def sude():
    f = Fig()
    # long hair behind (with caramel ends)
    f.part(lambda d: d.rounded_rectangle((6, 8, 37, 50), 10), '#3c2420')
    P = f.img.load()
    for y in range(42, 51):
        for x in range(W):
            if P[x, y][3] and P[x, y][:3] in ramp('#3c2420') and ((y - 42) > 3 or (x + y) % 2 == 0):
                P[x, y] = hexc('#b77a4a') + (255,)
    # legs: patterned tights + boots, short dark skirt
    f.part(lambda d: (d.rectangle((16, 48, 20, 57)), d.rectangle((23, 48, 27, 57))), '#2c2329')
    for y in range(49, 57):
        for x in (17, 19, 24, 26):
            if (x + y) % 3 == 0: f.px([(x, y)], '#5a4a55')
    f.part(lambda d: (d.rectangle((14, 55, 20, 61)), d.rectangle((23, 55, 29, 61))), '#5c3626')
    f.part(lambda d: d.polygon([(13, 44), (30, 44), (32, 50), (11, 50)]), '#33272b')
    # exam day: the navy Boğaziçi varsity jacket from the pouf, open over the purple knit
    NAVY = '#24306e'
    f.part(lambda d: d.rounded_rectangle((10, 31, 33, 47), 5), NAVY)
    f.part(lambda d: d.rectangle((19, 32, 24, 46)), '#7c46b4')
    f.rect(18, 32, 18, 46, '#f4f2ee'); f.rect(25, 32, 25, 46, '#f4f2ee')     # knit trim along the opening
    f.part(lambda d: d.rounded_rectangle((6, 33, 13, 47), 4), NAVY)
    f.part(lambda d: d.rounded_rectangle((30, 33, 37, 47), 4), NAVY)
    for x0 in (7, 31):                                                       # striped knit cuffs
        f.rect(x0, 43, x0 + 5, 43, '#f4f2ee'); f.rect(x0, 44, x0 + 5, 44, NAVY); f.rect(x0, 45, x0 + 5, 45, '#f4f2ee')
    f.rect(12, 37, 15, 39, '#f4f2ee'); f.px([(13, 38), (14, 38)], '#3a7ad8')   # crest on the chest
    f.part(lambda d: d.ellipse((7, 45, 12, 50)), SKIN)                       # hands
    f.part(lambda d: d.ellipse((31, 45, 36, 50)), SKIN)
    # head
    f.part(lambda d: d.ellipse((10, 8, 33, 33)), '#d29a70')
    # front hair: centre part, curtains, side locks
    def hair(d):
        d.ellipse((7, 5, 36, 30)); d.rectangle((8, 17, 12, 44)); d.rectangle((31, 17, 35, 44))
    def window(d):
        d.polygon([(21, 11), (22, 11), (30, 17), (31, 23), (31, 44), (29, 44), (29, 33), (14, 33), (14, 44), (12, 44), (12, 23), (13, 17)])
    f.part(hair, '#3c2420', erase=window)
    for y in range(38, 45):
        for x in list(range(8, 14)) + list(range(30, 36)):
            if P[x, y][3] and P[x, y][:3] in ramp('#3c2420') and ((y - 38) > 2 or (x + y) % 2 == 0):
                P[x, y] = hexc('#b77a4a') + (255,)
    f.px([(21, 9), (21, 10), (22, 10)], '#5a3a2c')                          # part highlight
    # glossy hair highlight + a gold earring
    for x, y in [(15, 9), (16, 9), (17, 8), (18, 8), (19, 8), (25, 8), (26, 8), (27, 9), (28, 9)]:
        f.px([(x, y)], '#7a4a36')
    f.px([(12, 28), (31, 28)], '#ffd03a')
    # face: big sparkly eyes, arched brows, soft blush, glossy lips
    eyes(f, 12, 26, 20, '#a8642e', pat=SEYE)
    f.px([(11, 20), (10, 19), (31, 20), (32, 19)], '#24141a')                # lashes
    f.px([(13, 18), (14, 17), (15, 17), (16, 18)], '#3c2420')                # arched brows
    f.px([(27, 18), (28, 17), (29, 17), (30, 18)], '#3c2420')
    f.px([(21, 25)], '#b57d56')                                             # nose
    f.px([(19, 28), (23, 28)], '#b84a64'); f.rect(20, 29, 22, 29, '#c9566e'); f.px([(21, 29)], '#e88095')   # soft smile
    f.rect(12, 26, 14, 26, '#d9847a'); f.rect(29, 26, 31, 26, '#d9847a')     # blush
    # graduation cap: a flat board over a snug skull cap, gold tassel to the right
    f.part(lambda d: d.rounded_rectangle((11, 5, 32, 12), 3), '#26263a')               # skull cap over the hair
    f.part(lambda d: d.polygon([(21, 0), (38, 5), (21, 10), (4, 5)]), '#34345a')       # the board, seen a little from above
    f.px([(x, 5 + (x - 4) * 5 // 17 + 1) for x in range(5, 21)] + [(x, 10 - (x - 21) * 5 // 17 + 1) for x in range(22, 38)], '#14141e')   # board edge
    f.px([(x, 5 - (x - 4) * 5 // 17 + 1) for x in range(8, 20)], '#5a5a86')          # lit back edge
    f.px([(21, 4)], '#ffd03a')
    for y in range(4, 13): f.px([(30 + (y - 4) // 3, y)], '#ffd03a')         # tassel cord
    f.rect(31, 12, 33, 15, '#ffd03a'); f.px([(32, 16)], '#e0a020')
    return f.img

if __name__ == '__main__':
    out = sys.argv[1]
    g, s = gleb(), sude()
    for name, im in (('gleb', g), ('sude', s)):
        im.save(f'{out}/{name}.png')
    sheet = Image.new('RGBA', (100, 68), (30, 23, 41, 255))
    sheet.alpha_composite(g, (4, 2)); sheet.alpha_composite(s, (52, 2))
    sheet.resize((1000, 680), Image.NEAREST).convert('RGB').save(f'{out}/characters.png')
