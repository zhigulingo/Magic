"""Gleb and Sude as Girco-style busts: realistic proportions, soft 4-5 tone volume, warm outline.

Drawn on an 88x96 canvas at twice the scene's pixel density (one bust pixel is half a scene
pixel), so faces read like the Girco avatar sheet while sitting in the scene.

    python3 tools/art/girco.py docs/design/v3     # writes busts.png (preview sheet)
"""
import sys
from PIL import Image, ImageDraw

W, H = 88, 96
OUTL = (44, 26, 26)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tones(base):
    """Five tones from highlight to deep shadow, hue-shifted warm in the lights and cool in the shadows."""
    r, g, b = hexc(base)
    hi = (min(255, int(r + (255 - r) * .32)), min(255, int(g + (255 - g) * .28)), min(255, int(b + (255 - b) * .18)))
    li = (min(255, int(r + (255 - r) * .14)), min(255, int(g + (255 - g) * .12)), min(255, int(b + (255 - b) * .08)))
    sh = (int(r * .80), int(g * .76), int(b * .84))
    dp = (int(r * .62), int(g * .56), int(b * .70))
    return hi, li, (r, g, b), sh, dp


class Pen:
    def __init__(self, m, v):
        self.d, self.v = ImageDraw.Draw(m), v

    def __getattr__(self, n):
        fn = getattr(self.d, n)

        def call(*a, **k):
            k.setdefault('fill', self.v)
            return fn(*a, **k)
        return call


class Bust:
    def __init__(self):
        self.img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        self.P = self.img.load()

    def part(self, fn, color, line=True, light=(-.55, -.45), soft=1.0, erase=None):
        """Fill a shape with banded volume: lit from the top-left, darker toward the far edges."""
        m = Image.new('1', (W, H), 0)
        fn(Pen(m, 1))
        if erase:
            erase(Pen(m, 0))
        M = m.load()
        pts = [(x, y) for y in range(H) for x in range(W) if M[x, y]]
        if not pts:
            return
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(1, (x1 - x0) / 2), max(1, (y1 - y0) / 2)
        T = tones(color)
        ins = lambda x, y: 0 <= x < W and 0 <= y < H and M[x, y]
        for x, y in pts:
            edge = not (ins(x - 1, y) and ins(x + 1, y) and ins(x, y - 1) and ins(x, y + 1))
            if line and edge:
                self.P[x, y] = OUTL + (255,)
                continue
            u, v = (x - cx) / rx, (y - cy) / ry
            t = (u * -light[0] + v * -light[1]) * .5 * soft + .5      # 0 = facing the light, 1 = away
            rim = not (ins(x + 2, y) and ins(x, y + 2))                  # occlusion near the far edges
            if rim: t = max(t, .78)
            k = 0 if t < .18 else 1 if t < .40 else 2 if t < .64 else 3 if t < .84 else 4
            self.P[x, y] = T[k] + (255,)

    def px(self, pts, c):
        cc = hexc(c) + (255,)
        for x, y in pts:
            if 0 <= x < W and 0 <= y < H:
                self.P[x, y] = cc

    def rect(self, x0, y0, x1, y1, c):
        self.px([(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], c)

    def line(self, pts, c, w=1):
        ImageDraw.Draw(self.img).line(pts, fill=hexc(c) + (255,), width=w)


def eyes(b, ly, iris, lash=False, gap=18, cx=44):
    for ex in (cx - gap // 2 - 4, cx + gap // 2 - 2):
        b.rect(ex, ly, ex + 6, ly + 2, '#f6efe6')                    # sclera
        b.rect(ex + 2, ly, ex + 4, ly + 2, iris)                     # iris
        b.rect(ex + 3, ly + 1, ex + 3, ly + 2, '#1c1214')            # pupil
        b.px([(ex + 2, ly)], '#ffffff')                             # catchlight
        b.line([(ex - 1, ly - 1), (ex + 7, ly - 1)], '#3a2420')      # upper lid
        b.px([(ex - 1, ly), (ex + 7, ly)], '#3a2420')
        b.line([(ex + 1, ly + 3), (ex + 5, ly + 3)], '#b88870')      # lower lid crease
        if lash:
            outer = ex - 2 if ex < cx else ex + 8
            b.px([(outer, ly - 1), (outer, ly - 2)], '#1c1214')
            b.line([(ex - 1, ly - 2), (ex + 7, ly - 2)], '#1c1214')


def gleb():
    b = Bust()
    G = '#5f8a3e'
    # hoodie: shoulders, hood up around the head
    b.part(lambda d: d.polygon([(2, 96), (8, 78), (24, 66), (64, 66), (80, 78), (86, 96)]), G)
    b.part(lambda d: d.ellipse((16, 6, 72, 72)), G, soft=.8)
    b.part(lambda d: d.ellipse((22, 14, 66, 66)), '#3e5a2a', line=False, soft=.6)   # hood opening (shadow)
    b.part(lambda d: d.rectangle((36, 56, 52, 70)), '#d4a284', line=False)          # neck
    # head: skull + jaw, ears
    b.part(lambda d: d.ellipse((21, 34, 29, 50)), '#ecbc9c')
    b.part(lambda d: d.ellipse((59, 34, 67, 50)), '#ecbc9c')
    b.part(lambda d: (d.ellipse((25, 16, 63, 60)), d.polygon([(27, 44), (61, 44), (56, 60), (48, 66), (40, 66), (32, 60)])), '#f0c4a4', light=(-.35, -.6), soft=.55)
    # stubble on the jaw and chin (31)
    for y in range(50, 66):
        for x in range(28, 61):
            c = b.P[x, y]
            if c[3] and c[:3] != OUTL and (x + y) % 2 == 0 and (y > 56 or x < 33 or x > 55):
                b.P[x, y] = hexc('#c99a7e') + (255,)
    # light-brown hair under the cap
    b.part(lambda d: d.polygon([(25, 30), (33, 30), (30, 42), (26, 40)]), '#9a6e48')
    b.part(lambda d: d.polygon([(55, 30), (63, 30), (62, 40), (58, 42)]), '#9a6e48')
    # washed grey cap with red embroidery, brim
    b.part(lambda d: d.chord((22, 6, 66, 44), 180, 360), '#6e6d76')
    b.part(lambda d: d.polygon([(19, 26), (69, 26), (72, 31), (16, 31)]), '#5a5962', soft=.6)
    b.rect(30, 17, 41, 18, '#c8323c'); b.rect(32, 19, 38, 20, '#c8323c'); b.px([(50, 18), (51, 18), (50, 19)], '#c8323c')
    b.line([(44, 7), (44, 25)], '#5a5962')
    # face: brows, eyes, nose, smile
    b.part(lambda d: d.polygon([(30, 35), (41, 34), (41, 36), (31, 37)]), '#6e4e34', line=False)
    b.part(lambda d: d.polygon([(47, 34), (58, 35), (57, 37), (47, 36)]), '#6e4e34', line=False)
    eyes(b, 39, '#7c98a8')
    b.line([(45, 41), (46, 48)], '#d8a486'); b.px([(43, 50), (47, 50)], '#b88068'); b.line([(44, 51), (46, 51)], '#d8a486')
    b.line([(36, 55), (52, 55)], '#7a2c30'); b.px([(35, 54), (53, 54)], '#7a2c30')
    b.rect(37, 56, 51, 56, '#f8f2ea'); b.line([(38, 57), (50, 57)], '#b86a66')
    b.px([(32, 53), (56, 53)], '#e0a88c')                                           # smile lines
    # drawstrings with brass bullet casings, prints on the hoodie
    for x, y1 in ((39, 80), (49, 82)):
        b.line([(x, 66), (x, y1)], '#eee6cc')
        b.rect(x - 1, y1 + 1, x + 1, y1 + 6, '#c9962e'); b.px([(x - 1, y1 + 1), (x - 1, y1 + 2), (x - 1, y1 + 3)], '#f2d27a'); b.rect(x - 1, y1 + 6, x + 1, y1 + 6, '#7a5820')
    web = '#dcdce2'
    b.line([(14, 80), (26, 80)], web); b.line([(14, 80), (14, 94)], web); b.line([(14, 80), (25, 91)], web)
    for r in (4, 8):
        b.line([(14 + r, 80), (14 + int(r * .8), 80 + int(r * .6)), (14 + int(r * .6), 80 + int(r * .8)), (14, 80 + r)], web)
    b.part(lambda d: d.rectangle((60, 82, 74, 94)), '#9096a0', soft=.7)
    for hx, hy in ((63, 85), (69, 88), (65, 91)):
        b.px([(hx, hy)], '#1c1c22'); b.px([(hx - 1, hy), (hx, hy - 1)], '#e4e8ee'); b.px([(hx + 1, hy), (hx, hy + 1)], '#5a5e68')
    return b.img


def sude():
    b = Bust()
    HAIR, ENDS, SKIN = '#3c2420', '#b77a4a', '#d29a70'
    # long hair behind, caramel ends
    b.part(lambda d: d.rounded_rectangle((14, 8, 74, 96), 18), HAIR, soft=.8)
    P = b.P
    for y in range(76, 96):
        for x in range(W):
            c = P[x, y]
            if c[3] and c[:3] != OUTL and ((y - 76) > 6 or (x + y) % 2 == 0):
                t = tones(ENDS)
                P[x, y] = (t[1] if x < 44 else t[3]) + (255,)
    # black quilted puffer, purple knit
    b.part(lambda d: d.polygon([(2, 96), (8, 76), (22, 66), (66, 66), (80, 76), (86, 96)]), '#2e2d38')
    for y in (76, 84, 92):
        b.line([(8, y), (34, y)], '#1c1b24'); b.line([(54, y), (82, y)], '#1c1b24')
    b.part(lambda d: d.polygon([(34, 66), (54, 66), (52, 96), (36, 96)]), '#7c46b4', soft=.6)
    for x in range(37, 52, 3): b.line([(x, 70), (x, 95)], '#6a3a9e')
    b.part(lambda d: d.polygon([(38, 62), (50, 62), (48, 72), (40, 72)]), '#c48a62', line=False)   # neck
    # head
    b.part(lambda d: (d.ellipse((26, 16, 62, 60)), d.polygon([(28, 44), (60, 44), (55, 58), (48, 64), (40, 64), (33, 58)])), SKIN, light=(-.35, -.6), soft=.55)
    # front hair: centre part, curtains down both sides
    b.part(lambda d: (d.polygon([(22, 34), (24, 18), (32, 10), (44, 7), (56, 10), (64, 18), (66, 34),      # hair cap with a centre part:
                                 (60, 32), (55, 22), (48, 16), (44, 15), (40, 16), (33, 22), (28, 32)]),       # the hairline rises to the part
                      d.polygon([(22, 30), (30, 30), (31, 50), (29, 84), (18, 84), (18, 44)]),
                      d.polygon([(66, 30), (58, 30), (57, 50), (59, 84), (70, 84), (70, 44)])), HAIR, soft=.8)
    b.line([(44, 9), (44, 15)], '#5a3a2c')                                          # the part
    for x0 in (26, 58):                                                             # glossy strands
        b.line([(x0, 26), (x0 - 1 if x0 < 44 else x0 + 1, 60)], '#5a3a2c')
    # brows, eyes with lashes, nose, lips, blush, gold hoops
    b.line([(31, 34), (35, 32), (40, 33)], '#3a2420'); b.line([(48, 33), (53, 32), (57, 34)], '#3a2420')
    eyes(b, 38, '#7a4220', lash=True)
    b.line([(44, 41), (45, 47)], '#b67c58'); b.px([(42, 48), (46, 48)], '#a06848')
    b.rect(39, 52, 49, 52, '#a8405a'); b.rect(40, 53, 48, 54, '#c4566e'); b.px([(43, 53), (44, 53)], '#e88ea0')
    b.px([(38, 51), (50, 51)], '#a8405a')
    for (x, y) in ((31, 47), (32, 47), (56, 47), (57, 47)): b.px([(x, y)], '#d88474')
    for x in (26, 62):
        b.px([(x, 50), (x - 1, 51), (x - 1, 52), (x, 53), (x + 1, 52), (x + 1, 51)], '#f0c040')
    return b.img


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    import pathlib
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    g, s = gleb(), sude()
    sheet = Image.new('RGBA', (200, 108), (30, 26, 44, 255))
    sheet.alpha_composite(g, (8, 6)); sheet.alpha_composite(s, (104, 6))
    sheet.resize((1000, 540), Image.NEAREST).convert('RGB').save(f'{out}/busts.png')
    g.save(f'{out}/gleb-bust.png'); s.save(f'{out}/sude-bust.png')
    print('ok')
