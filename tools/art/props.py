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


if __name__ == '__main__':
    import sys
    img = challenger()
    bg = Image.new('RGBA', (110, 40), (40, 34, 52, 255)); bg.alpha_composite(img, (5, 5))
    bg.resize((880, 320), Image.NEAREST).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'challenger.png')
