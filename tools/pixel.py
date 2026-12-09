"""Pixel-art busts of Gleb and Sude in the Girco avatar style.

Girco grammar (from the reference sheet): realistic bust proportions, small
calm features, 4-5 tone ramps with light from the upper left, volumetric hair
with highlight strands, dark 1px silhouette outline, flat tile background.

Each region is drawn as a mask, shaded with its ramp by position inside the
mask, then the face details are placed by hand. Exported as SVG paths (one per
color, crisp edges) for the scene, and as PNG tiles for avatars.
"""
from PIL import Image, ImageDraw

W, H = 64, 72
OUTLINE = (21, 18, 28, 255)

SKIN = ["#8f5446", "#be7a60", "#e2a283", "#f3c3a1", "#fcdcbf"]


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def mask(*shapes):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for kind, arg in shapes:
        if kind == "ell":
            d.ellipse(arg, fill=255)
        elif kind == "poly":
            d.polygon(arg, fill=255)
        elif kind == "rect":
            d.rectangle(arg, fill=255)
    return m


def minus(a, b):
    out = a.copy()
    pa, pb = out.load(), b.load()
    for y in range(H):
        for x in range(W):
            if pb[x, y]:
                pa[x, y] = 0
    return out


class Portrait:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.p = self.im.load()

    def shade(self, m, ramp, base=None, wu=.72, wv=.28, hi=.82, rim=True):
        """Fill mask with a ramp (dark -> light) lit from the upper left."""
        n = len(ramp)
        base = n - 2 if base is None else base
        cols = [hexc(c) for c in ramp]
        mp = m.load()
        rows, colsp = {}, {}
        for y in range(H):
            xs = [x for x in range(W) if mp[x, y]]
            if xs:
                rows[y] = (xs[0], xs[-1])
        for x in range(W):
            ys = [y for y in range(H) if mp[x, y]]
            if ys:
                colsp[x] = (ys[0], ys[-1])
        for y, (xa, xb) in rows.items():
            for x in range(xa, xb + 1):
                if not mp[x, y]:
                    continue
                u = (x - xa) / max(1, xb - xa)
                ya, yb = colsp[x]
                v = (y - ya) / max(1, yb - ya)
                val = 1 - (wu * u + wv * v)
                if val > hi:
                    i = base + 1
                elif val > .45:
                    i = base
                elif val > .26:
                    i = base - 1
                else:
                    i = base - 2
                if rim:
                    edge = any(not (0 <= x + dx < W and 0 <= y + dy < H and mp[x + dx, y + dy])
                               for dx, dy in ((1, 0), (0, 1)))
                    if edge and (u > .5 or v > .75):
                        i = min(i, base - 2)
                self.p[x, y] = cols[max(0, min(n - 1, i))]

    def px(self, pts, c):
        col = hexc(c)
        for x, y in pts:
            if 0 <= x < W and 0 <= y < H:
                self.p[x, y] = col

    def row(self, y, x0, x1, c):
        self.px([(x, y) for x in range(x0, x1 + 1)], c)

    def col(self, x, y0, y1, c):
        self.px([(x, y) for y in range(y0, y1 + 1)], c)

    def strands(self, m, ramp, lines):
        """Hair/cloth strands inside a mask: list of (points, ramp_index)."""
        mp = m.load()
        for pts, idx in lines:
            for x, y in pts:
                if 0 <= x < W and 0 <= y < H and mp[x, y]:
                    self.p[x, y] = hexc(ramp[idx])

    def outline(self):
        src = self.im.copy()
        sp = src.load()
        for y in range(H):
            for x in range(W):
                if sp[x, y][3]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and sp[nx, ny][3]:
                        self.p[x, y] = OUTLINE
                        break
        return self


def line(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


# --- shared face -------------------------------------------------------------
def face_mask(x0, x1, top, chin):
    cx = (x0 + x1) / 2
    return mask(("ell", (x0, top, x1, chin - 8)),
                ("poly", [(x0 + 1, chin - 18), (x1 - 1, chin - 18), (x1 - 4, chin - 4),
                          (cx + 2, chin), (cx - 2, chin), (x0 + 4, chin - 4)]))


def eyes(P, y, lx, rx, lid="#3a2622", lash=False):
    for x in (lx, rx):
        P.row(y - 1, x, x + 3, lid)
        P.px([(x, y)], "#efe3d8")
        P.px([(x + 1, y)], "#1b110f")
        P.px([(x + 2, y)], "#3d2a22")
        P.px([(x + 3, y)], SKIN[2])
        P.row(y + 1, x, x + 3, SKIN[2])   # soft lower-lid shadow
    P.px([(lx + 2, y - 1), (rx + 2, y - 1)], "#efe3d8")  # tiny catchlight
    if lash:
        P.px([(lx - 1, y - 2), (rx + 4, y - 2)], lid)
        P.px([(lx - 1, y - 1), (rx + 4, y - 1)], lid)


def nose(P, cx, y):
    P.col(cx + 2, y, y + 5, SKIN[2])          # shadow side of the bridge
    P.px([(cx, y + 5)], SKIN[4])              # tip highlight
    P.px([(cx - 2, y + 6), (cx + 2, y + 6)], SKIN[1])
    P.row(y + 7, cx - 1, cx + 2, SKIN[2])     # under-nose shadow


# --- Gleb -------------------------------------------------------------------
def gleb():
    G = ["#27331a", "#3e4f26", "#5d7539", "#7b974d", "#9ab86a"]
    CAP = ["#232229", "#34333b", "#4b4a53", "#6a6973"]
    HAIR = ["#4a3424", "#6e4e34", "#9a7452", "#bf9670"]
    P = Portrait()
    body = mask(("ell", (1, 54, 62, 108)), ("rect", (1, 64, 62, 71)))
    P.shade(body, G, base=2, wu=.6, wv=.2)
    hood = mask(("ell", (10, 2, 53, 52)), ("poly", [(11, 30), (52, 30), (58, 60), (5, 60)]))
    P.shade(hood, G, base=3, wu=.7, wv=.15)
    inner = mask(("ell", (16, 9, 47, 54)))           # hood opening, in shadow
    P.shade(inner, G, base=2, wu=.8, wv=.1, hi=2)
    neck = mask(("rect", (26, 44, 37, 58)))
    P.shade(neck, SKIN, base=2, wu=.8, wv=.3, hi=2)
    P.row(57, 25, 38, G[1])
    P.row(58, 24, 39, G[0])
    face = face_mask(19, 44, 13, 50)
    P.shade(face, SKIN, base=3, wu=.78, wv=.22)
    P.row(48, 27, 36, SKIN[1])
    P.row(49, 28, 35, SKIN[1])
    # cap: crown + front-facing brim
    crown = minus(mask(("ell", (18, 5, 45, 30))), mask(("rect", (0, 20, W - 1, H - 1))))
    P.shade(crown, CAP, base=2, wu=.6, wv=.4)
    brim = mask(("poly", [(15, 19), (48, 19), (47, 22), (40, 24), (31, 25), (23, 24), (16, 22)]))
    P.shade(brim, CAP, base=1, wu=.5, wv=.5, hi=2)
    P.row(19, 16, 47, CAP[3])
    P.row(20, 17, 46, CAP[2])
    # embroidery (unreadable), seams, button, wash texture
    P.px([(24, 14), (25, 13), (26, 14), (27, 14), (28, 13), (29, 14), (30, 14), (31, 13), (32, 14), (33, 14), (34, 13), (35, 14)], "#d8323d")
    P.px([(25, 15), (28, 15), (31, 15), (34, 15)], "#a1222b")
    P.col(31, 6, 11, CAP[1])
    P.col(23, 9, 17, CAP[1])
    P.col(40, 9, 17, CAP[1])
    P.px([(31, 5), (32, 5)], CAP[3])
    P.px([(21, 10), (22, 9), (23, 8), (27, 7), (36, 8)], CAP[3])
    # brim shadow on the forehead, light-brown hair at the temples
    P.row(25, 21, 42, SKIN[2])
    P.row(26, 22, 41, SKIN[3])
    P.strands(face, HAIR, [(line(20, 23, 20, 29), 2), (line(21, 23, 21, 27), 3), (line(22, 24, 22, 26), 2),
                           (line(43, 23, 43, 29), 1), (line(42, 23, 42, 27), 1), (line(41, 24, 41, 25), 0)])
    # hood rim over the cap
    rim = minus(minus(mask(("ell", (13, 3, 50, 46))), mask(("ell", (16, 6, 47, 44)))), mask(("rect", (0, 24, W - 1, H - 1))))
    P.shade(rim, G, base=3, wu=.7, wv=.1)
    # brows, eyes (smiling), nose, smile with teeth
    P.row(27, 23, 28, HAIR[1])
    P.px([(22, 28)], HAIR[1])
    P.row(27, 35, 40, HAIR[0])
    P.px([(41, 28)], HAIR[0])
    eyes(P, 30, 24, 36)
    P.px([(24, 31), (27, 31), (36, 31), (39, 31)], SKIN[2])
    nose(P, 31, 31)
    P.px([(26, 39), (37, 39)], SKIN[1])
    P.row(40, 27, 36, "#6e2a2c")
    P.row(41, 28, 35, "#f4ece2")
    P.px([(28, 41), (35, 41)], "#d9cfc4")
    P.row(42, 28, 35, "#7a3034")
    P.row(43, 29, 34, "#c06a66")
    P.px([(25, 37), (24, 38), (38, 37), (39, 38)], SKIN[2])
    # drawstrings + folds
    P.col(26, 58, 68, "#e4d3a3")
    P.col(37, 58, 68, "#c9b684")
    P.px([(26, 69), (37, 69)], "#a88f58")
    P.strands(body, G, [(line(12, 62, 9, 71), 4), (line(50, 62, 54, 71), 1), (line(31, 62, 31, 71), 1)])
    return P.outline()


# --- Sude -------------------------------------------------------------------
def sude():
    HAIR = ["#140c0b", "#24161a", "#3a2420", "#56352a", "#74493a"]
    OMB = ["#4e2a1a", "#7a4428", "#a1623a", "#c98a56", "#e0aa74"]
    COAT = ["#0f0e13", "#1a1820", "#27242e", "#38343f"]
    KNIT = ["#351a55", "#4c2774", "#6a389e", "#8756bf"]
    LEFT = [(31, 5), (22, 8), (17, 17), (16, 40), (17, 56), (21, 58), (21, 32), (23, 21), (27, 15), (31, 12)]
    RIGHT = [(32, 5), (41, 8), (46, 17), (47, 40), (46, 56), (42, 58), (42, 32), (40, 21), (36, 15), (32, 12)]
    BACK = [("ell", (11, 3, 52, 50)), ("rect", (12, 26, 51, 58)), ("ell", (8, 46, 24, 71)), ("ell", (39, 46, 55, 71))]
    P = Portrait()
    P.shade(mask(*BACK), HAIR, base=2, wu=.7, wv=.2)
    body = mask(("ell", (1, 55, 62, 110)), ("rect", (1, 64, 62, 71)))
    P.shade(body, COAT, base=2, wu=.6, wv=.2)
    knit = mask(("poly", [(22, 55), (41, 55), (37, 71), (26, 71)]))
    P.shade(knit, KNIT, base=2, wu=.6, wv=.3)
    P.shade(mask(("rect", (27, 44, 36, 58))), SKIN, base=2, wu=.8, wv=.3, hi=2)
    P.shade(mask(("poly", [(26, 55), (37, 55), (32, 63), (31, 63)])), SKIN, base=3, wu=.7, wv=.3)
    P.strands(knit, KNIT, [(line(26, 55, 31, 64), 0), (line(37, 55, 32, 64), 0), (line(29, 66, 28, 71), 1), (line(34, 66, 35, 71), 1)])
    P.shade(mask(("poly", [(12, 57), (22, 55), (27, 71), (18, 71)])), COAT, base=3, wu=.4, wv=.3)
    P.shade(mask(("poly", [(51, 57), (41, 55), (36, 71), (45, 71)])), COAT, base=1, wu=.4, wv=.3, hi=2)
    face = face_mask(20, 43, 13, 49)
    P.shade(face, SKIN, base=3, wu=.78, wv=.22)
    P.row(47, 28, 35, SKIN[1])
    P.row(48, 29, 34, SKIN[1])
    # front hair, middle part
    P.shade(mask(("poly", LEFT)), HAIR, base=3, wu=.5, wv=.3)
    P.shade(mask(("poly", RIGHT)), HAIR, base=2, wu=.5, wv=.3)
    hair_all = minus(mask(*BACK, ("poly", LEFT), ("poly", RIGHT)), minus(face, mask(("rect", (0, 0, W - 1, 12)))))
    P.strands(hair_all, HAIR, [
        (line(30, 6, 24, 10), 4), (line(26, 9, 20, 18), 4), (line(20, 18, 19, 32), 3), (line(18, 30, 18, 44), 3),
        (line(33, 6, 39, 9), 3), (line(41, 11, 44, 20), 3), (line(45, 22, 45, 36), 2),
        (line(31, 4, 31, 9), 0), (line(32, 4, 32, 9), 1),
        (line(14, 30, 13, 46), 3), (line(50, 30, 51, 46), 1)])
    # caramel ombre on the ends
    hp = hair_all.load()
    hair_cols = [hexc(c) for c in HAIR]
    for y in range(50, H):
        for x in range(W):
            if hp[x, y] and P.p[x, y] in hair_cols:
                i = hair_cols.index(P.p[x, y])
                if y >= 58:
                    P.p[x, y] = hexc(OMB[min(4, i + (1 if y >= 63 else 0))])
                elif y >= 54:
                    P.p[x, y] = hexc(OMB[max(0, i - 1)])
    # brows, lashes, nose + ring, closed soft smile, earring
    P.row(27, 24, 28, HAIR[1])
    P.px([(23, 28), (29, 27)], HAIR[2])
    P.row(27, 35, 39, HAIR[1])
    P.px([(40, 28), (34, 27)], HAIR[2])
    eyes(P, 30, 24, 36, lid="#1e1214", lash=True)
    nose(P, 31, 31)
    P.px([(34, 37)], "#e9e9f2")
    P.px([(34, 38)], "#a9a9b8")
    P.px([(27, 41), (36, 41)], SKIN[1])
    P.row(41, 28, 35, "#9c3f4f")
    P.row(42, 28, 35, "#c45f6c")
    P.px([(30, 42), (31, 42)], "#de8790")
    P.row(43, 29, 34, SKIN[2])
    P.px([(43, 40), (43, 41)], "#dcdce6")
    return P.outline()


BG = {"navy": "#262b45", "blue": "#a3b8cf", "paper": "#ece8e2"}


def tile(portrait, bg, scale=8):
    t = Image.new("RGBA", (W, H), hexc(bg))
    t.alpha_composite(portrait.im)
    return t.resize((W * scale, H * scale), Image.NEAREST)


def to_svg_group(portrait, x, y, size, cls):
    """Pixels -> one <path> per color, crisp edges."""
    px = portrait.im.load()
    runs = {}
    for yy in range(H):
        xx = 0
        while xx < W:
            p = px[xx, yy]
            if p[3] == 0:
                xx += 1
                continue
            x0 = xx
            while xx < W and px[xx, yy] == p:
                xx += 1
            runs.setdefault(p[:3], []).append(f"M{x0} {yy}h{xx - x0}v1h{x0 - xx}z")
    paths = "".join(f'<path fill="#{r:02x}{g:02x}{b:02x}" d="{"".join(segs)}"/>' for (r, g, b), segs in runs.items())
    return (f'<g class="{cls}" transform="translate({x:.1f} {y:.1f}) scale({size})" shape-rendering="crispEdges">'
            f"{paths}</g>")


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    for name, fn, bg in (("gleb", gleb, "navy"), ("sude", sude, "navy")):
        tile(fn(), BG[bg]).save(f"{out}/avatar-{name}.png")
