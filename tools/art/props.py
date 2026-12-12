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
    """Red Dodge Challenger model in the 'Organic Salep with Protein' wrap, on a display base. 100x30, facing left."""
    s = Sprite(100, 30)
    s.poly([(4, 27), (96, 27), (94, 29), (6, 29)], '#2a2228')                     # display base
    s.line([(6, 27), (94, 27)], '#5a4a52')
    body = [(5, 23), (5, 17), (8, 15), (12, 14), (40, 12), (49, 6), (67, 6), (77, 11), (92, 12), (95, 14), (95, 20), (93, 23)]
    s.poly(body, '#c8141e')
    s.poly([(43, 12), (49, 6), (67, 6), (76, 11), (76, 12)], '#141318')           # black roof
    # glossy red: shoulder highlight, darker sill
    s.line([(9, 15), (40, 13)], '#ff5a5a'); s.line([(78, 12), (92, 13)], '#ff5a5a')
    s.line([(7, 21), (93, 21)], '#8a0c12'); s.line([(7, 22), (93, 22)], '#5a080c')
    # hood wrap: cream oval with the salep cup and cinnamon
    s.poly([(12, 13), (34, 12), (36, 14), (14, 15)], '#f2e2c4', outline=False)
    s.px([(22, 13), (23, 13), (24, 13)], '#7a3a1e'); s.px([(26, 13), (27, 13)], '#a0602a')
    # side wrap: cream panel, portrait with curly hair and a cup, 'Salep' lettering, ribbon, leaves
    s.poly([(45, 13), (86, 13), (88, 20), (47, 20)], '#f2e2c4', outline=False)
    s.line([(45, 13), (86, 13)], '#d8c09a'); s.line([(47, 20), (88, 20)], '#c8a880')
    s.ell((46, 13, 53, 20), '#5a3220', outline=False)                            # curly hair
    for (x, y) in ((46, 14), (47, 13), (52, 14), (53, 16), (46, 18)): s.px([(x, y)], '#7a4a2a')
    s.px([(49, 15), (50, 15), (49, 16), (50, 16), (49, 17), (50, 17)], '#e8b090')   # face
    s.px([(52, 18), (53, 18), (52, 19)], '#f4f2ee')                                 # cup
    for i, x in enumerate(range(57, 75, 3)):                                        # 'Salep' in script
        s.px([(x, 15), (x + 1, 14 + (i % 2)), (x + 1, 16), (x + 2, 15)], '#6a2418')
    s.line([(57, 18), (75, 18)], '#8a2a1e'); s.px([(62, 18), (68, 18)], '#f2e2c4')  # 'with Protein' ribbon
    s.px([(78, 15), (79, 14), (80, 15), (79, 16)], '#4a8a3a'); s.px([(82, 16), (83, 15)], '#c89a5a')   # leaf, cinnamon
    # windows: tinted glass with a reflection, B-pillar, mirror
    s.poly([(44, 12), (50, 7), (66, 7), (74, 11)], '#26303e')
    s.line([(52, 8), (48, 11)], '#6a7a92'); s.line([(56, 8), (52, 11)], '#4a5a72')
    s.line([(60, 7), (60, 11)], '#0d0d12')
    s.rect(42, 11, 44, 12, '#c8141e')
    s.line([(44, 13), (44, 20)], '#8a0c12')
    s.poly([(22, 12), (30, 11), (31, 13), (22, 14)], '#141318')                    # black hood scoop
    # front: black grille, amber halo headlight, '34 SLP 34' plate; rear: tail-light bar
    s.rect(4, 16, 6, 21, '#0a0a0e')
    s.px([(5, 16), (6, 16), (4, 17)], '#ffb030'); s.px([(5, 17)], '#fff0c0')
    s.rect(3, 19, 5, 20, '#f4f4f6'); s.px([(3, 19)], '#2a5ac8')
    s.rect(94, 14, 95, 16, '#ff2a2a'); s.px([(95, 15)], '#ffb0a0')
    # wheels: arches, tyres, black rims with dark spokes
    for cx in (20, 79):
        s.ell((cx - 7, 16, cx + 7, 30), '#0a0a0e', outline=False)
        s.ell((cx - 6, 17, cx + 6, 29), '#121216')
        s.ell((cx - 4, 19, cx + 4, 27), '#24242c', outline=False)
        s.ell((cx - 2, 21, cx + 2, 25), '#3a3a44', outline=False)
        for dx, dy in ((0, -3), (3, 0), (0, 3), (-3, 0)): s.px([(cx + dx, 23 + dy)], '#5a5a66')
        s.px([(cx - 3, 20), (cx - 2, 19)], '#6a6a78')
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


if __name__ == '__main__':
    import sys
    img = challenger()
    bg = Image.new('RGBA', (110, 40), (40, 34, 52, 255)); bg.alpha_composite(img, (5, 5))
    bg.resize((880, 320), Image.NEAREST).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'challenger.png')
