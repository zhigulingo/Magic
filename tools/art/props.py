"""Hi-res props for the office scene (drawn at 2.5x the scene's pixel density).

Each prop is an RGBA sprite composited onto the final render after the bloom.
"""
from PIL import Image, ImageDraw

OUTL = (20, 14, 20)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Sprite:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        self.P = self.img.load()
        self.d = ImageDraw.Draw(self.img)

    def poly(self, pts, c, outline=True):
        self.d.polygon(pts, fill=hexc(c) + (255,), outline=OUTL + (255,) if outline else None)

    def ell(self, box, c, outline=True):
        self.d.ellipse(box, fill=hexc(c) + (255,), outline=OUTL + (255,) if outline else None)

    def rect(self, x0, y0, x1, y1, c):
        self.d.rectangle((x0, y0, x1, y1), fill=hexc(c) + (255,))

    def line(self, pts, c, w=1):
        self.d.line(pts, fill=hexc(c) + (255,), width=w)

    def px(self, pts, c):
        for x, y in pts:
            if 0 <= x < self.w and 0 <= y < self.h:
                self.P[x, y] = hexc(c) + (255,)


def challenger():
    """Red Dodge Challenger (2015+ body) in the 'Organic Salep with Protein' wrap, on a display base. 100x30, facing left.

    Proportions follow the real car (5.0 m long, 2.95 m wheelbase, 1.45 m tall): long flat hood,
    tall slab sides with a shoulder crease, short black roof, high flat deck with a lip spoiler.
    """
    import math
    s = Sprite(100, 30)
    P = s.P
    GROUND, FX, RX, CY = 27, 20, 77, 20          # tyre contact line, front/rear axle x, wheel centre y
    # display base + soft contact shadow
    s.poly([(2, 27), (98, 27), (96, 29), (4, 29)], '#2a2228')
    s.line([(4, 27), (96, 27)], '#5a4a52')
    s.d.ellipse((8, 25, 92, 28), fill=(14, 10, 16, 255))
    # ---- body silhouette (outline drawn last) ----
    body = [(3, 22), (2, 19), (2, 13), (4, 11), (8, 10.5), (36, 9), (38, 9), (49, 3), (52, 1.5), (63, 1.5),
            (67, 3), (79, 7.5), (95, 7.5), (97.5, 6.5), (98, 8), (98.5, 19), (97, 22.5), (4, 23)]
    mask = Image.new('L', (100, 30), 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    M = mask.load()
    def band(y):                                 # vertical shading of the glossy red paint
        if y <= 9: return '#f04a4e'              # top surfaces catching the studio light
        if y == 10: return '#e02a32'
        if y == 11: return '#ff8a86'             # shoulder crease highlight
        if y <= 16: return '#c8141e'
        if y <= 18: return '#a80f18'
        if y <= 20: return '#860b12'
        return '#4a070c'                         # rocker in shadow
    for y in range(30):
        for x in range(100):
            if M[x, y]: P[x, y] = hexc(band(y)) + (255,)
    # rear haunch: the crease kicks up over the rear wheel, lighter flank behind it
    s.line([(64, 11), (80, 10), (97, 10)], '#ff8a86')
    s.line([(66, 12), (96, 11)], '#e02a32')
    # ---- 'Organic Salep with Protein' wrap: cream panel along the door and rear quarter ----
    wrap = [(41, 12), (90, 11), (93, 13), (93, 18), (41, 19)]
    s.poly(wrap, '#f2e2c4', outline=False)
    s.line([(41, 18), (93, 18)], '#d8c09a'); s.line([(41, 19), (93, 19)], '#b89870')
    s.line([(42, 12), (89, 11)], '#fff4dc')
    s.ell((43, 12, 50, 19), '#5a3220', outline=False)                            # portrait: curly hair
    for (x, y) in ((43, 13), (44, 12), (49, 13), (50, 15), (43, 17), (45, 18)): s.px([(x, y)], '#7a4a2a')
    s.px([(46, 14), (47, 14), (46, 15), (47, 15), (46, 16), (47, 16)], '#e8b090')   # face
    s.px([(49, 17), (50, 17), (49, 18)], '#f4f2ee')                                 # cup
    for i, x in enumerate(range(53, 67, 3)):                                       # 'Salep' in script
        s.px([(x, 14), (x + 1, 13 + (i % 2)), (x + 1, 15), (x + 2, 14)], '#6a2418')
    s.line([(53, 17), (66, 17)], '#8a2a1e'); s.px([(57, 17), (62, 17)], '#f2e2c4')  # 'with Protein' ribbon
    s.px([(88, 14), (89, 13), (90, 14), (89, 15)], '#4a8a3a'); s.px([(91, 15), (92, 14)], '#c89a5a')
    # hood: cream wrap panel with the salep cup, raised power bulge with a black scoop
    s.poly([(9, 10.5), (33, 9.2), (33, 10), (9, 11.5)], '#f2e2c4', outline=False)
    s.px([(19, 10), (20, 10)], '#7a3a1e'); s.px([(22, 10)], '#a0602a')
    s.line([(15, 9), (27, 8.5)], '#ff8a86')                                        # power-bulge ridge
    s.line([(15, 10), (17, 10)], '#0a0a0e'); s.px([(15, 9)], '#0a0a0e')             # scoop opening
    # ---- black roof, pillars and glass ----
    s.poly([(37, 9), (49, 3), (52, 1.5), (63, 1.5), (67, 3), (79, 7.5), (76, 9), (40, 9.5)], '#141318', outline=False)
    glass = [(41, 9), (50, 3.5), (63, 3), (66, 4), (75, 8.5)]
    s.poly(glass, '#2a3446', outline=False)
    s.line([(46, 7), (50, 4)], '#7a8aa6'); s.line([(50, 8), (53, 4)], '#4a5a76')   # reflections
    s.line([(64, 3), (64, 8)], '#0d0d12')                                           # door frame / quarter glass split
    s.line([(66, 5), (73, 8)], '#3a465e')
    s.line([(38, 9), (79, 8)], '#0a0a0e')                                           # window belt trim
    s.poly([(40, 8), (43, 7.5), (44, 9.5), (41, 10)], '#141318', outline=False)     # mirror
    s.px([(41, 8)], '#4a4a56')
    s.line([(48, 1.5), (64, 1.2)], '#3a3a46')                                       # roof sheen
    # ---- panel lines, handle, markers ----
    s.line([(38, 10), (38, 21)], '#5a080c')                                         # door front gap
    s.line([(65, 10), (66, 21)], '#5a080c')                                         # door rear gap
    s.rect(59, 12, 61, 12, '#2a0608'); s.px([(59, 11)], '#ffb0a8')                  # door handle
    s.px([(5, 15), (6, 15)], '#ff9a1a')                                             # amber side marker
    s.px([(95, 12), (96, 12)], '#ff2a2a')                                           # red side marker
    # front: recessed black grille with the quad halo headlamps, splitter; rear: racetrack tail lamp, lip, exhaust
    s.poly([(1, 12), (4, 12), (4, 17), (1, 17)], '#0a0a0e', outline=False)
    s.px([(2, 13), (3, 14), (2, 15)], '#d8ecff'); s.px([(3, 13)], '#ffffff')
    s.line([(1, 22), (12, 22.5)], '#0a0a0e'); s.px([(2, 20), (3, 20)], '#2a2a30')
    s.rect(97, 9, 98, 11, '#ff2a2a'); s.px([(98, 10)], '#ffc0b0')
    s.line([(93, 7), (97, 6)], '#0a0a0e')
    s.rect(93, 22, 96, 22, '#c8ccd4'); s.px([(96, 22)], '#3a3a44')
    # outline of the whole car
    s.d.polygon(body, outline=OUTL + (255,))
    # ---- wheels: deep arches, low-profile tyres, 5 split-spoke black rims, red Brembo calipers ----
    for cx in (FX, RX):
        s.d.ellipse((cx - 8, CY - 8, cx + 8, CY + 8), fill=(10, 6, 10, 255))      # wheel well
        s.d.ellipse((cx - 7, CY - 7, cx + 7, GROUND), fill=hexc('#141216') + (255,), outline=OUTL + (255,))
        s.d.ellipse((cx - 5, CY - 5, cx + 5, CY + 5), fill=hexc('#2a2a32') + (255,))
        s.px([(cx - 3, CY - 4), (cx - 4, CY - 3)], '#c8141e'); s.px([(cx - 4, CY - 4)], '#ff4a4a')  # caliper
        for k in range(5):
            a = math.radians(-90 + 72 * k)
            for r in (2, 3, 4):
                s.px([(round(cx + r * math.cos(a)), round(CY + r * math.sin(a)))], '#6a6a78')
        s.px([(cx, CY)], '#c8ccd4'); s.px([(cx - 4, CY - 1), (cx - 3, CY - 3)], '#8a8a98')   # hub, rim lip sheen
        s.line([(cx - 6, CY + 4), (cx - 4, CY + 6)], '#2a2a32')                   # tyre sidewall sheen
    # arch lips over the tyres (body colour)
    for cx in (FX, RX):
        s.d.arc((cx - 8, CY - 8, cx + 8, CY + 8), 190, 350, fill=hexc('#3a060a') + (255,))
    return s.img


# ---------- sude-interior (zhigulingo/design-assets): separate layers, 2.5x the scene density ----------
def kilim_rug():
    """Compact kilim rug lying on the floor, seen at a low angle. 80x14."""
    s = Sprite(80, 14)
    s.poly([(4, 1), (76, 1), (79, 12), (1, 12)], '#a8322a')
    s.poly([(8, 3), (72, 3), (74, 10), (6, 10)], '#7a1e1e', outline=False)
    for x in range(12, 70, 10):                                   # diamond motifs
        for k in range(3):
            s.px([(x - k, 6 - k + 1), (x + k, 6 - k + 1), (x - k, 6 + k), (x + k, 6 + k)], '#f0d8a8')
        s.px([(x, 6), (x, 7)], '#2a4a7a')
    for x in range(3, 78, 3): s.px([(x, 13)], '#e8d0a0')          # fringe
    return s.img


def ottoman():
    """Mustard-yellow cube ottoman with a lighter top face and piping. 52x42."""
    s = Sprite(52, 42)
    s.poly([(4, 8), (48, 8), (48, 40), (4, 40)], '#d8a028')        # front face
    s.poly([(8, 2), (51, 2), (48, 8), (4, 8)], '#ecbe48')          # top face
    s.poly([(48, 8), (51, 2), (51, 34), (48, 40)], '#a8781a')     # side face
    s.line([(5, 9), (47, 9)], '#f4cc5a'); s.line([(9, 3), (49, 3)], '#fadc7a')
    for y in (16, 24, 32): s.line([(6, y), (46, y)], '#c08e20')   # stitched panels
    for x in (18, 32): s.line([(x, 10), (x, 38)], '#c08e20')
    s.line([(4, 40), (48, 40)], '#6a4a10', 2)                      # contact shadow edge
    return s.img


def bogazici_jacket():
    """Navy Boğaziçi University jacket draped over the ottoman, one sleeve hanging down. 52x40."""
    s = Sprite(52, 40)
    NAVY, NAVY_HI, NAVY_DK = '#1e2a4a', '#3a4a72', '#121a30'
    s.poly([(6, 3), (50, 2), (49, 9), (30, 11), (8, 10)], NAVY)                   # body folded over the top
    s.poly([(9, 9), (30, 11), (28, 18), (12, 17)], NAVY)                         # front flap over the edge
    s.poly([(30, 10), (37, 10), (36, 36), (30, 36)], NAVY)                       # hanging sleeve
    s.rect(30, 33, 36, 35, '#f4f2ee'); s.rect(30, 34, 36, 34, '#c81e2a')         # striped cuff
    s.line([(8, 4), (48, 3)], NAVY_HI); s.line([(31, 12), (31, 32)], NAVY_HI)    # folds catching light
    s.line([(12, 16), (27, 17)], NAVY_DK); s.line([(35, 12), (35, 32)], NAVY_DK)
    s.rect(42, 3, 47, 6, '#f4f2ee'); s.rect(43, 4, 46, 5, '#1e2a4a')              # collar ribbing
    for i, x in enumerate(range(13, 27, 3)):                                     # 'BOĞAZİÇİ' chest letters
        s.px([(x, 12), (x, 13), (x + 1, 12 + (i % 2)), (x, 14)], '#f4f2ee')
    s.px([(20, 15), (21, 15)], '#c81e2a')                                         # small red emblem
    return s.img


def torii():
    """Tokyo torii souvenir on a little stand. 22x18."""
    s = Sprite(22, 18)
    s.poly([(1, 2), (21, 1), (20, 4), (2, 5)], '#d8302a')
    s.line([(1, 2), (21, 1)], '#1a1418')
    s.rect(3, 7, 19, 8, '#d8302a')
    s.rect(5, 4, 7, 15, '#c02820'); s.rect(15, 4, 17, 15, '#c02820')
    s.px([(5, 5), (15, 5)], '#ff6a5a')
    s.rect(2, 15, 20, 17, '#2a2228')
    return s.img


def redbull_trophy():
    """Red Bull Basement (Tokyo) trophy: silver can-like cup on a dark plinth. 20x30."""
    s = Sprite(20, 30)
    s.rect(3, 24, 17, 29, '#1e1a22'); s.rect(5, 26, 15, 27, '#c9a043')           # plinth + plaque
    s.rect(8, 18, 12, 24, '#9aa0aa')
    s.poly([(4, 3), (16, 3), (14, 18), (6, 18)], '#c9ccd4')
    s.line([(6, 4), (7, 16)], '#f4f6fa')
    s.rect(6, 8, 14, 11, '#1e3a8a'); s.rect(9, 9, 11, 10, '#e30a17'); s.px([(7, 9), (13, 9)], '#f2c200')   # blue/red/yellow badge
    return s.img


def study_books():
    """Upright books: sales, marketing, growth, economics. 24x26."""
    s = Sprite(24, 26)
    x = 1
    for w, h, c in ((4, 24, '#2a4a7a'), (5, 22, '#d8a028'), (4, 25, '#a8322a'), (5, 21, '#3f7a4a'), (4, 23, '#e8e0d0')):
        s.poly([(x, 25 - h), (x + w, 25 - h), (x + w, 25), (x, 25)], c)
        s.line([(x + 1, 28 - h), (x + w - 1, 28 - h)], '#f4f0e6')
        x += w + 1
    return s.img


def girco_notebook():
    """Girişimciler Co. notebook lying on the desk. 26x10."""
    s = Sprite(26, 10)
    s.poly([(2, 2), (24, 1), (25, 8), (1, 9)], '#16141a')
    s.line([(20, 1), (21, 9)], '#e30a17', 2)                       # elastic band
    for x in range(5, 16, 2): s.px([(x, 4), (x, 5)], '#e30a17')   # 'Girco' wordmark
    s.px([(5, 7), (8, 7), (11, 7)], '#e30a17')
    return s.img


def challenger_card():
    """Small card with the red Challenger, propped on the desk. 18x14."""
    s = Sprite(18, 14)
    s.poly([(2, 1), (16, 1), (17, 13), (1, 13)], '#f2e8d8')
    s.poly([(4, 7), (6, 5), (11, 4), (14, 6), (14, 9), (4, 9)], '#c8141e')
    s.px([(6, 10), (12, 10)], '#16141a'); s.rect(8, 5, 10, 5, '#26303e')
    return s.img



def tactical_backpack():
    """Gleb's custom roll-top backpack for two laptops, made from truck tarpaulin: yellow front with a magenta
    diagonal block, rolled top with a black strap and buckle, navy binding and straps, orange side gusset,
    side zip. Standing on the floor, 3/4 front view. 56x80, lit from the left."""
    s = Sprite(56, 80)
    NAVY, NAVY_HI = '#1c2244', '#343e6a'
    YEL, YEL_HI, YEL_SH = '#f6c81e', '#ffe46a', '#d8a412'
    MAG, MAG_HI, MAG_SH = '#e0307a', '#f46aa2', '#b81e5e'
    ORG, ORG_SH = '#f06a2a', '#c84a18'
    # navy shoulder straps behind, a small grab loop
    for (x0, x1) in ((3, 9), (45, 51)):
        s.d.rounded_rectangle((x0, 10, x1, 62), 3, fill=hexc(NAVY) + (255,), outline=OUTL + (255,))
        s.line([(x0 + 1, 12), (x0 + 1, 60)], NAVY_HI)
    s.d.arc((22, 0, 34, 10), 180, 360, fill=hexc(NAVY) + (255,), width=2)
    # orange side gusset: slouchy and baggy, bulging out with soft folds
    s.d.polygon([(46, 17), (51, 19), (55, 26), (56, 38), (55, 50), (56, 62), (54, 72), (50, 78), (46, 78)], fill=hexc(ORG) + (255,), outline=OUTL + (255,))
    for (pts, c) in (([(48, 22), (52, 30), (53, 40)], ORG_SH), ([(48, 44), (53, 52), (54, 60)], ORG_SH), ([(48, 64), (52, 70), (51, 76)], ORG_SH),
                     ([(49, 20), (53, 27)], '#ff9a5a'), ([(49, 41), (54, 47)], '#ff9a5a'), ([(49, 61), (54, 66)], '#ff9a5a')):
        s.line(pts, c)
    s.px([(55, 37), (55, 38), (55, 61), (55, 62)], ORG_SH)                                  # sag at the bulges
    # main body: yellow tarp with navy binding
    s.d.rounded_rectangle((8, 16, 48, 78), 4, fill=hexc(YEL) + (255,), outline=OUTL + (255,))
    # magenta block: horizontal top edge, diagonal cut to the lower right (yellow wedge stays bottom-right)
    s.d.polygon([(9, 41), (47, 41), (47, 47), (27, 77), (9, 77)], fill=hexc(MAG) + (255,))
    s.line([(9, 41), (47, 41)], MAG_SH); s.line([(47, 47), (27, 77)], MAG_SH)
    # tarp sheen and shading: lit left edge, darker right, glossy streaks
    s.rect(9, 18, 10, 40, YEL_HI); s.rect(9, 42, 10, 76, MAG_HI)
    s.rect(45, 18, 47, 40, YEL_SH); s.rect(45, 42, 47, 46, MAG_SH)
    for (x0, y0, x1, y1, c) in ((14, 22, 22, 20, YEL_HI), (13, 47, 20, 45, MAG_HI), (16, 60, 26, 56, MAG_HI), (36, 72, 42, 63, YEL_HI)):
        s.line([(x0, y0), (x1, y1)], c)
    # navy binding along the edges and the base
    s.d.rounded_rectangle((8, 16, 48, 78), 4, outline=hexc(NAVY) + (255,), width=2)
    s.d.rectangle((9, 74, 47, 77), fill=hexc(NAVY) + (255,))
    s.line([(8, 78), (48, 78)], '#141014')
    # side zip on the right with a pull
    s.line([(44, 22), (44, 72)], '#2a2a30'); s.rect(43, 30, 45, 33, '#1a1a1c'); s.px([(44, 34), (44, 35)], '#c9ccd2')
    # roll-top: the yellow top rolled down twice
    s.d.rounded_rectangle((7, 7, 49, 19), 5, fill=hexc(YEL) + (255,), outline=OUTL + (255,))
    for y in (11, 15): s.line([(9, y), (47, y)], YEL_SH)
    s.line([(10, 8), (46, 8)], YEL_HI); s.line([(9, 12), (47, 12)], YEL_HI)
    s.d.rounded_rectangle((7, 7, 49, 19), 5, outline=hexc(NAVY) + (255,))
    # black closure strap from the roll down to a buckle on the front
    s.rect(25, 4, 30, 30, '#1a1a1c'); s.line([(26, 5), (26, 29)], '#3a3a42')
    s.d.rounded_rectangle((23, 23, 32, 31), 1, fill=hexc('#1a1a1c') + (255,), outline=hexc('#4a4a52') + (255,))
    s.rect(25, 25, 30, 26, '#5a5a64'); s.px([(24, 24)], '#8a8a96')
    s.rect(25, 31, 30, 35, '#1a1a1c'); s.rect(24, 35, 31, 36, '#2a2a30')                   # strap anchor stitched to the front
    return s.img


def redbull_sugarfree():
    """Slim Red Bull Sugarfree can: silver/light-blue checkers on top, blue body, red bulls and a yellow sun. 11x27."""
    s = Sprite(11, 27)
    s.d.rounded_rectangle((0, 2, 10, 26), 2, fill=hexc('#1d3f8f') + (255,), outline=OUTL + (255,))
    for y in range(3, 13):                                           # checker pattern
        for x in range(1, 10):
            s.px([(x, y)], '#dfe8f2' if (x // 2 + y // 2) % 2 else '#8ec0ea')
    s.line([(1, 13), (9, 13)], '#a8d8f8')                            # 'Sugarfree' light-blue band
    s.line([(1, 14), (9, 14)], '#5aa8e8')
    s.d.ellipse((3, 16, 7, 20), fill=hexc('#ffd21e') + (255,))       # yellow sun
    s.px([(2, 19), (3, 18), (1, 20)], '#e3182d'); s.px([(8, 19), (7, 18), (9, 20)], '#e3182d')   # two red bulls
    s.line([(2, 22), (8, 22)], '#c9ccd2')                            # 'Red Bull' lettering
    s.rect(1, 3, 1, 25, '#ffffff'); s.rect(9, 3, 9, 25, '#0e2250')   # cylinder light and shade
    for y in range(3, 13): s.px([(9, y)], '#6a8aaa')
    s.d.rectangle((1, 0, 9, 2), fill=hexc('#c9ccd2') + (255,), outline=OUTL + (255,))   # silver lid
    s.px([(2, 1), (3, 1)], '#ffffff'); s.line([(1, 25), (9, 25)], '#8a8e96')
    return s.img


def monster_ultra_white():
    """Monster Energy Zero Ultra: white can with the silver claw mark. 14x33."""
    s = Sprite(14, 33)
    s.d.rounded_rectangle((0, 2, 13, 32), 2, fill=hexc('#f4f4f2') + (255,), outline=OUTL + (255,))
    s.rect(1, 3, 2, 31, '#ffffff'); s.rect(10, 3, 12, 31, '#d4d6da'); s.rect(12, 3, 12, 31, '#b4b8c0')   # cylinder shading
    jag = (0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1)
    for (x0, top, bot) in ((3, 7, 23), (6, 5, 25), (9, 7, 23)):           # the claw: three thin ragged strokes
        for i, y in enumerate(range(top, bot)):
            s.px([(x0 + jag[(i + x0) % len(jag)], y)], '#6e7682')
        s.px([(x0, top - 1), (x0 + 1, bot)], '#b4bac4')                     # tapered tips
    s.line([(2, 27), (11, 27)], '#3a3a40')                           # 'ZERO ULTRA' text band
    s.px([(4, 29), (6, 29), (8, 29)], '#9aa0aa')
    s.d.rectangle((1, 0, 12, 2), fill=hexc('#c9ccd2') + (255,), outline=OUTL + (255,))   # silver lid
    s.px([(3, 1), (4, 1)], '#ffffff')
    return s.img


def hamster_face(s, cx, cy):
    """Tiny hamster face (7x5) for spine labels."""
    s.px([(cx - 3, cy - 2), (cx + 3, cy - 2)], '#f0a8b0')
    for x in range(cx - 2, cx + 3): s.px([(x, cy - 1)], '#e8a050')
    for x in range(cx - 3, cx + 4): s.px([(x, cy), (x, cy + 1)], '#e8a050')
    for x in range(cx - 1, cx + 2): s.px([(x, cy + 1)], '#fff6ea')
    s.px([(cx - 2, cy), (cx + 2, cy)], '#1a1418'); s.px([(cx, cy + 1)], '#d0607a')

def book_stack(k=1.45):
    """Cosy 'tea party' stack of books for Sude's desk: pastel covers, gold bands, a ribbon bookmark, a teacup on top.

    Drawn from a 36x38 layout scaled by k (vector shapes, so the pixels stay crisp)."""
    f = lambda v: int(round(v * k))
    s = Sprite(f(36) + 26, f(38))
    books = ((1, 34, 30, 37, '#d97a8e', '#f2c45a', False, '#f8e4ea'),     # dusty rose, spine out
             (4, 32, 24, 30, '#8fb89a', '#f2c45a', True, '#d8ecdc'),       # sage, page edges out
             (2, 30, 18, 24, '#f0e2c4', '#a8643a', False, '#ffffff'),      # cream with brown bands
             (6, 29, 12, 18, '#b9a0d8', '#f2c45a', True, '#e4d8f4'))       # lavender, page edges out
    for (x0, x1, y0, y1, c, band, pages, hi) in books:
        X0, X1, Y0, Y1 = f(x0), f(x1), f(y0), f(y1)
        s.d.rounded_rectangle((X0, Y0, X1, Y1), 2, fill=hexc(c) + (255,), outline=OUTL + (255,))
        s.line([(X0 + 2, Y0 + 1), (X1 - 2, Y0 + 1)], hi)
        s.line([(X0 + 2, Y1 - 1), (X1 - 2, Y1 - 1)], '#5a3a4a')
        if pages:                                             # cream page block with fine lines
            s.rect(X0 + 3, Y0 + 2, X1 - 2, Y1 - 2, '#fbf2dc')
            for yy in range(Y0 + 3, Y1 - 1, 2): s.line([(X0 + 4, yy), (X1 - 3, yy)], '#e6d6b4')
        else:                                                 # spine: gold bands and a title label
            for bx in (X0 + f(4), X1 - f(5)): s.rect(bx, Y0 + 1, bx + 1, Y1 - 1, band); s.px([(bx, Y0 + 2)], '#fff0b0')
            mx, my = (X0 + X1) // 2, (Y0 + Y1) // 2
            s.rect(mx - f(4), Y0 + 2, mx + f(4), Y1 - 2, '#fbf2dc')
            hamster_face(s, mx, my + 1)                       # little hamster on the spine label
    s.rect(f(24), f(30), f(24) + 1, f(35), '#c8323c'); s.px([(f(24), f(35) + 1), (f(24) + 1, f(35) + 2)], '#c8323c')   # ribbon bookmark
    # teacup on a saucer, with steam
    s.d.ellipse((f(9), f(10), f(27), f(12.5)), fill=hexc('#fbf6f0') + (255,), outline=OUTL + (255,))
    s.d.chord((f(12), f(0), f(24), f(11)), 0, 180, fill=hexc('#fbf6f0') + (255,), outline=OUTL + (255,))
    s.d.rectangle((f(12), f(5), f(24), f(6)), fill=hexc('#fbf6f0') + (255,))
    s.d.polygon([(f(12), f(5)), (f(24), f(5)), (f(24), f(6)), (f(12), f(6))], outline=OUTL + (255,))
    s.rect(f(12) + 1, f(5) + 1, f(24) - 1, f(5) + 1, '#b8703a')                                 # tea
    for x in (14, 17, 20): s.px([(f(x), f(8)), (f(x) + 1, f(8)), (f(x), f(8) + 1)], '#e88aa0')   # little pink flowers
    s.d.arc((f(23), f(5.5), f(28), f(10)), 270, 90, fill=OUTL + (255,), width=1)               # handle
    for (x, y) in ((16, 2), (17, 1), (19, 2), (20, 0)): s.px([(f(x), f(y))], '#ffffff')
    # a hamster picture book standing beside the stack, cover facing out
    bx0, by1 = f(36) - 1, f(38) - 1
    bx1, by0 = bx0 + 25, by1 - 33
    s.d.rounded_rectangle((bx0, by0, bx1, by1), 2, fill=hexc('#f6d27a') + (255,), outline=OUTL + (255,))
    s.rect(bx0 + 1, by0 + 1, bx0 + 3, by1 - 1, '#d8a040')                                # spine edge
    s.d.rectangle((bx0 + 5, by0 + 3, bx1 - 2, by0 + 7), fill=hexc('#fbf2dc') + (255,))   # title plate
    for x in range(bx0 + 7, bx1 - 3, 3): s.px([(x, by0 + 5), (x + 1, by0 + 5)], '#8a4a3a')
    s.d.rectangle((bx0 + 5, by0 + 9, bx1 - 2, by1 - 3), fill=hexc('#fbe8ee') + (255,))   # illustration panel
    cx, cy = (bx0 + bx1) // 2 + 2, by1 - 13
    s.d.ellipse((cx - 8, cy - 4, cx + 8, cy + 9), fill=hexc('#e8a050') + (255,), outline=OUTL + (255,))    # body
    s.d.ellipse((cx - 5, cy, cx + 5, cy + 8), fill=hexc('#fff6ea') + (255,))                              # belly
    s.d.ellipse((cx - 7, cy - 11, cx + 7, cy + 1), fill=hexc('#e8a050') + (255,), outline=OUTL + (255,))  # head
    s.d.ellipse((cx - 5, cy - 7, cx + 5, cy + 1), fill=hexc('#fff6ea') + (255,))                          # face
    for ex in (cx - 6, cx + 4):                                                                          # ears
        s.d.ellipse((ex - 1, cy - 13, ex + 3, cy - 9), fill=hexc('#f0a8b0') + (255,), outline=OUTL + (255,))
    s.px([(cx - 3, cy - 5), (cx + 3, cy - 5)], '#1a1418'); s.px([(cx - 3, cy - 6), (cx + 3, cy - 6)], '#1a1418')   # eyes
    s.px([(cx - 2, cy - 6), (cx + 4, cy - 6)], '#ffffff')
    s.px([(cx, cy - 3)], '#d0607a')                                                                      # nose
    s.px([(cx - 5, cy - 3), (cx - 4, cy - 3), (cx + 4, cy - 3), (cx + 5, cy - 3)], '#f08aa0')             # cheeks
    s.d.rectangle((cx - 3, cy + 2, cx + 3, cy + 5), fill=hexc('#ffffff') + (255,), outline=OUTL + (255,))  # tiny teacup in its paws
    s.px([(cx - 2, cy + 3), (cx + 2, cy + 3)], '#e88aa0'); s.px([(cx + 4, cy + 3)], '#1a1418')
    s.px([(cx - 4, cy + 4), (cx + 4, cy + 4)], '#e8a050')                                                 # paws
    for (x, y) in ((bx0 + 7, by0 + 11), (bx1 - 4, by0 + 12), (bx0 + 6, by1 - 6)): s.px([(x, y), (x + 1, y), (x, y + 1)], '#f2c45a')   # little stars
    return s.img

if __name__ == '__main__':
    import sys
    img = challenger()
    bg = Image.new('RGBA', (110, 40), (40, 34, 52, 255)); bg.alpha_composite(img, (5, 5))
    bg.resize((880, 320), Image.NEAREST).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'challenger.png')
