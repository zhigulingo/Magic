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
    """Black Dodge Challenger model with a red side stripe, on a display base. 100x30, facing left."""
    s = Sprite(100, 30)
    s.poly([(4, 27), (96, 27), (94, 29), (6, 29)], '#2a2228')                     # display base
    s.line([(6, 27), (94, 27)], '#5a4a52')
    body = [(5, 23), (5, 17), (8, 15), (12, 14), (40, 12), (49, 6), (67, 6), (77, 11), (92, 12), (95, 14), (95, 20), (93, 23)]
    s.poly(body, '#17161d')
    # glossy paint: shoulder highlight, hood reflection, darker sill
    s.line([(9, 15), (40, 13)], '#4a4a5c'); s.line([(78, 12), (92, 13)], '#4a4a5c')
    s.line([(12, 14), (38, 13)], '#7a7a90')
    s.line([(7, 21), (93, 21)], '#0d0d12'); s.line([(7, 22), (93, 22)], '#0d0d12')
    # red side stripe (tapers toward the rear)
    s.line([(7, 17), (88, 17)], '#e30a17', 2)
    s.line([(88, 17), (93, 16)], '#e30a17')
    s.px([(x, 17) for x in range(8, 88, 6)], '#ff5a5a')
    # windows: tinted glass with a reflection, B-pillar, mirror
    s.poly([(43, 12), (50, 7), (66, 7), (75, 12)], '#26303e')
    s.line([(52, 8), (48, 11)], '#6a7a92'); s.line([(56, 8), (52, 11)], '#4a5a72')
    s.line([(60, 7), (60, 12)], '#0d0d12')
    s.rect(42, 11, 44, 12, '#17161d')
    # door cut and handle, hood scoop
    s.line([(44, 13), (44, 20)], '#0d0d12'); s.line([(62, 13), (62, 20)], '#0d0d12'); s.rect(55, 15, 57, 15, '#9aa0aa')
    s.poly([(22, 12), (30, 11), (31, 13), (22, 14)], '#17161d')
    # front: grille with halo headlights; rear: tail-light bar
    s.rect(4, 16, 6, 21, '#0a0a0e')
    for y in (17, 19): s.line([(4, y), (6, y)], '#3a3a46')
    s.px([(5, 16), (6, 16)], '#fff6d8'); s.px([(4, 18)], '#cfe0ff')
    s.rect(94, 14, 95, 16, '#ff2a2a'); s.px([(95, 15)], '#ffb0a0')
    # wheels: arches, tyres, chrome rims with spokes, red brake calipers
    for cx in (20, 79):
        s.ell((cx - 7, 16, cx + 7, 30), '#0a0a0e', outline=False)
        s.ell((cx - 6, 17, cx + 6, 29), '#121216')
        s.ell((cx - 4, 19, cx + 4, 27), '#b8bcc6', outline=False)
        s.ell((cx - 2, 21, cx + 2, 25), '#6a6e78', outline=False)
        for dx, dy in ((0, -3), (3, 0), (0, 3), (-3, 0)): s.px([(cx + dx, 23 + dy)], '#2a2a32')
        s.px([(cx - 3, 20), (cx - 2, 19)], '#e8ecf2')
        s.rect(cx + 2, 21, cx + 3, 23, '#e30a17')
    return s.img


if __name__ == '__main__':
    import sys
    img = challenger()
    bg = Image.new('RGBA', (110, 40), (40, 34, 52, 255)); bg.alpha_composite(img, (5, 5))
    bg.resize((880, 320), Image.NEAREST).convert('RGB').save(sys.argv[1] if len(sys.argv) > 1 else 'challenger.png')
