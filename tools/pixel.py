"""Pixel-art busts of Gleb and Sude in the Girco avatar style:
1px dark outline, banded shading, highlight pixels, simple eyes.

Each portrait is drawn on a small grid with primitives, then outlined
automatically, then exported as SVG paths (one path per color, crisp edges)
so it renders sharp everywhere, Safari included, at any scale.
"""
from PIL import Image, ImageDraw

W, H = 44, 52
OUTLINE = (24, 18, 34, 255)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Canvas:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def ell(self, box, c):
        self.d.ellipse(box, fill=hexc(c))

    def poly(self, pts, c):
        self.d.polygon(pts, fill=hexc(c))

    def rect(self, box, c):
        self.d.rectangle(box, fill=hexc(c))

    def px(self, pts, c):
        for p in pts:
            if 0 <= p[0] < W and 0 <= p[1] < H:
                self.im.putpixel(p, hexc(c))

    def row(self, y, x0, x1, c):
        self.px([(x, y) for x in range(x0, x1 + 1)], c)

    def col(self, x, y0, y1, c):
        self.px([(x, y) for y in range(y0, y1 + 1)], c)

    def recolor_where(self, region, src, dst):
        """Recolor pixels of color src inside region (x0,y0,x1,y1)."""
        x0, y0, x1, y1 = region
        s, t = hexc(src), hexc(dst)
        for y in range(max(0, y0), min(H, y1 + 1)):
            for x in range(max(0, x0), min(W, x1 + 1)):
                if self.im.getpixel((x, y)) == s:
                    self.im.putpixel((x, y), t)

    def outline(self, bottom_open=True):
        src = self.im.copy()
        for y in range(H):
            for x in range(W):
                if src.getpixel((x, y))[3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and src.getpixel((nx, ny))[3]:
                        self.im.putpixel((x, y), OUTLINE)
                        break
        return self


def heart(c, x, y, col="#E30A17", hi="#ff7a82"):
    shape = [".X.X.", "XXXXX", "XXXXX", ".XXX.", "..X.."]
    for j, r in enumerate(shape):
        for i, ch in enumerate(r):
            if ch == "X":
                c.px([(x + i, y + j)], col)
    c.px([(x + 1, y + 1)], hi)


def gleb():
    SK, SKs, SKd = "#f3c6a2", "#dba07f", "#b9776a"
    G, Gs, Gd, Gl = "#6f8a45", "#536a33", "#3c4d25", "#91ad5f"
    CAP, CAPs, CAPl = "#55545d", "#3c3b43", "#75747e"
    HAIR, HAIRs = "#a27a55", "#7a5a3e"
    c = Canvas()
    # hoodie body + shoulders
    c.ell((0, 36, 43, 70), G)
    c.rect((2, 44, 41, 51), G)
    # hood (up), falling onto the shoulders
    c.ell((7, 2, 36, 34), G)
    c.poly([(7, 24), (36, 24), (40, 40), (3, 40)], G)
    # neck + hood opening shadow
    c.rect((17, 30, 26, 39), Gd)
    c.rect((19, 31, 24, 37), SKs)
    # face
    c.ell((12, 10, 31, 34), SK)
    # cap crown and brim
    c.ell((12, 4, 31, 22), CAP)
    c.rect((12, 13, 31, 14), CAP)
    c.rect((11, 14, 32, 16), CAPs)
    c.row(14, 12, 31, CAPl)
    c.rect((12, 17, 31, 17), SKs)  # brim shadow on the forehead
    # wipe crown below brim (face shows there)
    for y in range(17, 23):
        for x in range(12, 32):
            if c.im.getpixel((x, y)) == hexc(CAP):
                c.im.putpixel((x, y), hexc(SK))
    # hood rim around the cap
    for (x0, y0, x1, y1) in [(8, 3, 35, 30)]:
        c.d.arc((x0, y0, x1, y1), 180, 360, fill=hexc(Gl), width=2)
    c.col(9, 14, 31, Gl)
    c.col(10, 14, 31, G)
    c.col(34, 14, 31, Gs)
    c.col(33, 14, 31, G)
    c.col(11, 16, 32, Gd)
    c.col(32, 16, 32, Gd)
    # crown seams, button, red embroidery (unreadable)
    c.px([(21, 4), (22, 4)], CAPs)
    c.col(17, 6, 12, CAPs)
    c.col(26, 6, 12, CAPs)
    c.px([(14, 8), (15, 7), (16, 7)], CAPl)
    c.px([(18, 10), (19, 9), (20, 10), (21, 10), (22, 9), (23, 10), (24, 10), (25, 9)], "#e0303a")
    # hair under the brim
    c.px([(12, 17), (13, 17), (13, 18), (12, 18), (12, 19)], HAIR)
    c.px([(31, 17), (30, 17), (30, 18), (31, 18), (31, 19)], HAIRs)
    c.px([(14, 17), (16, 17), (27, 17), (29, 17)], HAIR)
    # brows (light brown)
    c.row(19, 15, 18, HAIRs)
    c.row(19, 25, 28, HAIRs)
    c.px([(14, 20)], HAIRs)
    # eyes: wink on the left, open on the right
    c.px([(15, 22), (16, 21), (17, 21), (18, 22)], "#2a1c1a")
    c.px([(25, 21), (26, 21), (25, 22), (26, 22)], "#2a1c1a")
    c.px([(26, 21)], "#ffffff")
    c.px([(27, 22)], SKs)
    # nose
    c.px([(22, 23), (22, 24), (21, 25), (22, 25)], SKs)
    c.px([(23, 25)], SKd)
    # cheeks
    c.px([(15, 25), (16, 25), (14, 25)], "#ec9a8c")
    c.px([(27, 25), (28, 25), (29, 25)], "#ec9a8c")
    # wide grin with teeth
    c.px([(16, 26), (28, 26)], SKd)
    c.row(27, 17, 27, "#5a1e26")
    c.row(28, 18, 26, "#ffffff")
    c.px([(17, 28), (27, 28)], "#5a1e26")
    c.row(29, 18, 26, "#8a3040")
    c.row(30, 19, 25, "#5a1e26")
    # face shading: right side + jaw
    for y in range(18, 33):
        for x in range(28, 32):
            if c.im.getpixel((x, y)) == hexc(SK) and x >= 29 - (1 if y > 28 else 0):
                c.im.putpixel((x, y), hexc(SKs))
    c.row(33, 17, 26, SKs)
    # drawstrings
    c.col(18, 36, 45, "#eadbae")
    c.col(25, 36, 45, "#eadbae")
    c.px([(18, 46), (25, 46)], "#c4a86e")
    # hoodie shading + folds + highlight
    for y in range(36, 52):
        for x in range(0, 44):
            px_ = c.im.getpixel((x, y))
            if px_ == hexc(G) and (x > 34 or (x > 31 and y > 44)):
                c.im.putpixel((x, y), hexc(Gs))
    c.col(6, 41, 51, Gl)
    c.col(7, 39, 44, Gl)
    c.col(13, 45, 51, Gs)
    c.col(30, 45, 51, Gs)
    c.row(48, 15, 28, Gs)  # kangaroo pocket top
    return c.outline()


def sude():
    SK, SKs, SKd = "#f2c3a0", "#d79a7c", "#b57066"
    H1, H2, H3, HL = "#2c1b18", "#3e2620", "#8e5234", "#5c3a2c"
    CARAMEL = "#b97a4a"
    COAT, COATs, COATl = "#25212c", "#17141c", "#3d3748"
    KNIT, KNITs = "#6d3aa0", "#4f2877"
    c = Canvas()
    # hair, back mass (long, over the shoulders)
    c.ell((7, 1, 36, 32), H1)
    c.rect((8, 16, 35, 36), H1)
    c.ell((6, 28, 17, 50), H1)
    c.ell((26, 28, 37, 50), H1)
    # coat shoulders
    c.ell((0, 38, 43, 72), COAT)
    c.rect((1, 45, 42, 51), COAT)
    # knit V and skin
    c.poly([(15, 37), (28, 37), (25, 51), (18, 51)], KNIT)
    c.rect((19, 30, 24, 38), SKs)
    c.poly([(18, 37), (25, 37), (21, 43), (22, 43)], SK)
    c.px([(17, 37), (18, 38), (19, 39), (20, 40), (21, 41), (22, 41), (23, 40), (24, 39), (25, 38), (26, 37)], KNITs)
    c.col(20, 44, 51, KNITs)
    c.col(23, 44, 51, KNITs)
    # coat lapels
    c.poly([(9, 39), (15, 37), (18, 51), (12, 51)], COATl)
    c.poly([(34, 39), (28, 37), (25, 51), (31, 51)], COATs)
    # face
    c.ell((13, 9, 30, 33), SK)
    # front hair, middle part
    c.poly([(21, 3), (13, 6), (10, 14), (10, 32), (13, 33), (14, 17), (17, 10), (21, 7)], H2)
    c.poly([(22, 3), (30, 6), (33, 14), (33, 32), (30, 33), (29, 17), (26, 10), (22, 7)], H2)
    c.px([(21, 4), (22, 4), (21, 5), (22, 5)], H1)  # parting
    # strands falling in front of the shoulders
    c.poly([(10, 30), (14, 30), (15, 46), (12, 48), (9, 44)], H2)
    c.poly([(29, 30), (33, 30), (34, 44), (31, 48), (28, 46)], H2)
    # ombre: lower hair turns caramel
    for y in range(34, 52):
        for x in range(W):
            p = c.im.getpixel((x, y))
            if p in (hexc(H1), hexc(H2)):
                if y >= 41:
                    c.im.putpixel((x, y), hexc(H3 if y < 45 else CARAMEL))
    # hair highlights
    c.px([(16, 6), (15, 7), (14, 8), (13, 10), (12, 12)], HL)
    c.px([(27, 6), (28, 7), (29, 8)], HL)
    c.col(11, 18, 26, HL)
    c.col(31, 20, 28, H1)
    # brows
    c.row(18, 15, 18, H1)
    c.px([(14, 19)], H1)
    c.row(18, 25, 28, H1)
    # eyes: open on the left (with lash), wink on the right
    c.px([(16, 21), (17, 21), (16, 22), (17, 22)], "#24161a")
    c.px([(17, 21)], "#ffffff")
    c.px([(15, 20), (18, 20)], "#24161a")
    c.px([(25, 22), (26, 21), (27, 21), (28, 22)], "#24161a")
    # nose + nose ring
    c.px([(22, 23), (22, 24), (21, 25)], SKs)
    c.px([(23, 25)], SKd)
    c.px([(24, 26)], "#e8e8f0")
    # cheeks, lips
    c.px([(15, 25), (16, 25)], "#ea9286")
    c.px([(26, 25), (27, 25)], "#ea9286")
    c.px([(18, 27), (25, 27)], SKd)
    c.row(28, 19, 24, "#b2475a")
    c.row(29, 20, 23, "#8e3446")
    # face shading (right side, jaw)
    for y in range(16, 33):
        for x in range(26, 30):
            if c.im.getpixel((x, y)) == hexc(SK) and x >= 28:
                c.im.putpixel((x, y), hexc(SKs))
    c.row(32, 18, 25, SKs)
    # earring
    c.px([(30, 27), (30, 28)], "#dcdce6")
    # coat shading
    for y in range(38, 52):
        for x in range(W):
            if c.im.getpixel((x, y)) == hexc(COAT) and x > 34:
                c.im.putpixel((x, y), hexc(COATs))
    c.col(4, 44, 51, COATl)
    # hand making a finger heart, and the heart
    c.ell((9, 42, 18, 51), SK)                 # fist
    c.row(45, 10, 17, SKs)
    c.row(48, 10, 17, SKs)
    c.col(17, 43, 50, SKs)
    c.px([(12, 41), (13, 40), (14, 39), (15, 38)], SK)   # index finger
    c.px([(16, 41), (15, 40), (14, 40)], SKs)            # thumb crossing it
    c.px([(16, 40), (17, 39)], SK)
    heart(c, 9, 33)
    return c.outline()


def to_svg_group(canvas, x, y, size, cls):
    """Pixels -> one <path> per color, crisp edges."""
    im = canvas.im
    runs = {}
    for yy in range(H):
        xx = 0
        while xx < W:
            p = im.getpixel((xx, yy))
            if p[3] == 0:
                xx += 1
                continue
            x0 = xx
            while xx < W and im.getpixel((xx, yy)) == p:
                xx += 1
            runs.setdefault(p[:3], []).append(f"M{x0} {yy}h{xx - x0}v1h{x0 - xx}z")
    paths = "".join(
        f'<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(segs)}"/>' for (r, g, b), segs in runs.items())
    return (f'<g class="{cls}" transform="translate({x:.1f} {y:.1f}) scale({size})" shape-rendering="crispEdges">'
            f"{paths}</g>")


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, fn in (("gleb", gleb), ("sude", sude)):
        im = fn().im
        bg = Image.new("RGBA", (W + 8, H + 4), hexc("#2a2e45"))
        bg.alpha_composite(im, (4, 4))
        bg.resize(((W + 8) * 8, (H + 4) * 8), Image.NEAREST).save(f"{out}/px-{name}.png")
