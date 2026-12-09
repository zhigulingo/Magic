"""Pixel-art studio scene: room, props and minimal Gleb/Sude sprites in one style.

Everything (walls, furniture, characters) is drawn on a small pixel canvas with
one palette and a 1px dark outline, then upscaled with nearest-neighbour to a
PNG so no browser (Safari included) ever smooths it. The countdown digits and
name plates are live SVG text laid over the canvas in the same coordinates.
"""
import random
from PIL import Image, ImageDraw

OUT = "#15121c"
PAL = dict(
    bg="#0f0e17", ceil="#1b1e31", back="#2a2f4c", back2="#262a45", lwall="#22263d", rwall="#1f2238",
    floor="#2f2a3c", plank="#27233a", trim="#181a2c",
    wood="#6b4a3a", wood_hi="#8a6048", wood_dk="#4e3529", desk="#1c1a2b", desk2="#232036", red="#e30a17",
    red_dk="#9a0a14", glass="#0b0a10", cream="#efe4cf", paper="#f3ead8", gold="#ffd76a", peach="#ff9566",
    pink="#f16b9a", lav="#9864df", leaf="#3f8f4c", leaf_dk="#2c6a38", pot="#b8653f", grey="#8f8aa8",
    grey_hi="#b8b3cc", sky1="#191b38", sky2="#262760", sky3="#3d3384", sky4="#6a4796", city="#141428",
    water="#12122a",
)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), hexc(PAL["bg"]))
        self.d = ImageDraw.Draw(self.im)

    def c(self, k):
        return hexc(PAL.get(k, k))

    def rect(self, x0, y0, x1, y1, fill, outline=None):
        self.d.rectangle((x0, y0, x1, y1), fill=self.c(fill), outline=self.c(outline) if outline else None)

    def poly(self, pts, fill, outline=None):
        self.d.polygon(pts, fill=self.c(fill), outline=self.c(outline) if outline else None)

    def line(self, pts, col):
        self.d.line(pts, fill=self.c(col), width=1)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), self.c(col))

    def sprite(self, rows, palette, x, y, clip_y=None):
        for j, r in enumerate(rows):
            if clip_y is not None and y + j > clip_y:
                break
            for i, ch in enumerate(r):
                if ch != ".":
                    self.px(x + i, y + j, palette[ch])


# --- minimal character sprites ---------------------------------------------
def mirror(half):
    """Author the left 13 columns; the right side mirrors them."""
    return [r + r[::-1] for r in half]


def shade_right(rows, pairs, keep=2):
    """Darken the last `keep` pixels of each colour run on the right half."""
    out = []
    for r in rows:
        r = list(r)
        n = len(r)
        for base, dark in pairs:
            idx = [i for i in range(n // 2, n) if r[i] == base]
            for i in idx[-keep:]:
                r[i] = dark
        out.append("".join(r))
    return out


def light_left(rows, pairs):
    out = []
    for r in rows:
        r = list(r)
        for base, light in pairs:
            for i in range(len(r) // 2):
                if r[i] == base:
                    r[i] = light
                    break
        out.append("".join(r))
    return out


def setpx(rows, pts, ch):
    rows = [list(r) for r in rows]
    for x, y in pts:
        rows[y][x] = ch
    return ["".join(r) for r in rows]


GLEB_HALF = [
    "..........ooo",
    "........ooGGG",
    ".......oGGooo",
    "......oGGoCCC",
    "......oGoCCCC",
    ".....oGGoCCCC",
    ".....oGocccco",
    ".....oGcccccc",
    ".....oGohhSSS",
    ".....oGohSSSS",
    ".....oGoSSeSS",
    ".....oGoSSSSS",
    ".....oGoSSmww",
    ".....oGooSSSS",
    "....oGGGGoSSS",
    "...oGGGGGGoss",
    "..oGGGGGGGGgg",
    ".oGGGGGGGGGGG",
    ".oGGGGGGGGGTG",
    "oGGGGGGGGGGTG",
    "oGGGGGGGGGGTG",
    "oGGGGGGGGGGGG",
    "oGGGGGGGGGGGG",
    "oGGGGGGGGGGGG",
]
GLEB_PAL = {"o": OUT, "G": "#6f8a45", "g": "#4b5f2e", "L": "#8fab5f", "C": "#55545d", "c": "#3c3b43",
            "r": "#d8323d", "S": "#f0c09e", "s": "#cf9476", "h": "#9a7452", "e": "#241816",
            "m": "#7a3034", "w": "#f4ece2", "T": "#e4d3a3"}

SUDE_HALF = [
    ".........oooo",
    ".......ooHHHH",
    "......oHHHHHk",
    ".....oHHHHHHk",
    ".....oHHHHSSS",
    "....oHHHHSSSS",
    "....oHHHSSSSS",
    "....oHHHSSeSS",
    "....oHHHSSSSS",
    "....oHHHSSSSS",
    "....oHHHSSSmm",
    "....oHHHoSSSS",
    "...oHHHHHoSSS",
    "...oHHHHHHoss",
    "...oHHHHHHoSS",
    "..oHHHHHHHKPS",
    ".oKKHHHHHKKPS",
    ".oKKKAAAAKKPP",
    "oKKKKKAAKKKKP",
    "oKKKKKKKKKKKP",
    "oKKKKKKKKKKKP",
    "oKKKKKKKKKKKP",
    "oKKKKKKKKKKKP",
    "oKKKKKKKKKKKP",
]
SUDE_PAL = {"o": OUT, "H": "#3a2420", "h": "#5c3a2c", "d": "#24161a", "k": "#1c1113", "S": "#f0c09e",
            "s": "#cf9476", "e": "#1e1214", "m": "#b2475a", "K": "#25212c", "q": "#17141c", "j": "#3a3546",
            "P": "#6d3aa0", "A": "#b97a4a", "a": "#8e5234", "i": "#e8e8f0"}


def gleb_sprite():
    rows = mirror(GLEB_HALF)
    rows = shade_right(rows, [("G", "g"), ("S", "s"), ("C", "c")], keep=2)
    rows = light_left(rows, [("G", "L")])
    rows = setpx(rows, [(11, 4), (12, 4), (13, 4), (14, 4)], "r")    # cap embroidery
    rows = setpx(rows, [(10, 12), (15, 12)], "m")                      # grin corners
    return rows


def sude_sprite():
    rows = mirror(SUDE_HALF)
    rows = shade_right(rows, [("H", "d"), ("S", "s"), ("K", "q"), ("A", "a")], keep=2)
    rows = light_left(rows, [("H", "h"), ("K", "j")])
    return rows


# --- room -------------------------------------------------------------------
def scene(L):
    W, Hh = L["size"]
    c = Canvas(W, Hh)
    fx0, fy0, fx1, fy1 = L["front"]
    bx0, by0, bx1, by1 = L["back"]
    rnd = random.Random(L.get("seed", 3))
    # shell
    c.poly([(fx0, fy0), (fx1, fy0), (bx1, by0), (bx0, by0)], "ceil")
    c.poly([(fx0, fy0), (bx0, by0), (bx0, by1), (fx0, fy1)], "lwall")
    c.poly([(fx1, fy0), (bx1, by0), (bx1, by1), (fx1, fy1)], "rwall")
    c.poly([(fx0, fy1), (fx1, fy1), (bx1, by1), (bx0, by1)], "floor")
    c.rect(bx0, by0, bx1, by1, "back")
    c.rect(bx0, by1 - 3, bx1, by1, "trim")
    # planks converging to the back wall
    for k in range(1, 9):
        t = k / 9
        c.line([(round(fx0 + (fx1 - fx0) * t), fy1), (round(bx0 + (bx1 - bx0) * t), by1)], "plank")
    # ceiling beams
    for t in (.35, .7):
        y = round(fy0 + (by0 - fy0) * t)
        x0 = round(fx0 + (bx0 - fx0) * t)
        x1 = round(fx1 + (bx1 - fx1) * t)
        c.line([(x0, y), (x1, y)], "trim")
    # room edges
    for a, b in [((fx0, fy0), (bx0, by0)), ((fx1, fy0), (bx1, by0)), ((fx0, fy1), (bx0, by1)), ((fx1, fy1), (bx1, by1))]:
        c.line([a, b], OUT)
    c.d.rectangle((bx0, by0, bx1, by1), outline=c.c(OUT))

    # window with the night city
    wx0, wy0, wx1, wy1 = L["window"]
    bands = ["sky1", "sky2", "sky3", "sky4"]
    hgt = wy1 - wy0
    for y in range(wy0, wy1 + 1):
        k = min(3, int((y - wy0) / hgt * 4.2))
        c.rect(wx0, y, wx1, y, bands[k])
    for _ in range((wx1 - wx0) * hgt // 40):
        c.px(rnd.randint(wx0 + 1, wx1 - 1), rnd.randint(wy0 + 1, wy0 + hgt // 2), rnd.choice(["#f6eaff", "gold", "#c9c3ff"]))
    hz = wy1 - hgt // 4
    x = wx0
    while x < wx1:
        bw = rnd.randint(3, 6)
        bh = rnd.randint(2, hgt // 4)
        c.rect(x, hz - bh, min(wx1, x + bw - 1), hz, "city")
        for _ in range(rnd.randint(0, 2)):
            c.px(rnd.randint(x, min(wx1, x + bw - 1)), rnd.randint(hz - bh + 1, hz), rnd.choice(["gold", "peach"]))
        x += bw
    dome = wx0 + (wx1 - wx0) * 2 // 3
    c.d.ellipse((dome - 4, hz - hgt // 4 - 3, dome + 4, hz - hgt // 4 + 5), fill=c.c("city"))
    c.rect(dome - 4, hz - hgt // 4 + 1, dome + 4, hz, "city")
    for mx in (dome - 7, dome + 7):
        c.rect(mx, hz - hgt // 4 - 6, mx, hz, "city")
    c.rect(wx0, hz + 1, wx1, wy1, "water")
    for i in range(wx0 + 1, wx1, 3):
        c.px(i, hz + 2, "gold")
    for _ in range(6):
        rx = rnd.randint(wx0 + 1, wx1 - 4)
        ry = rnd.randint(hz + 4, wy1 - 1)
        c.rect(rx, ry, rx + 2, ry, rnd.choice(["pink", "lav"]))
    c.d.rectangle((wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1), outline=c.c(OUT))
    mx = (wx0 + wx1) // 2
    c.rect(mx, wy0, mx, wy1, "trim")
    c.rect(wx0, wy0 + hgt // 3, wx1, wy0 + hgt // 3, "trim")
    c.rect(wx0 - 2, wy1 + 2, wx1 + 2, wy1 + 3, "#3a2f5e")

    # shelf with books
    if L.get("shelf"):
        sx0, sy0, sx1, sy1 = L["shelf"]
        c.rect(sx0, sy0, sx1, sy1, "back2", OUT)
        rows = 3
        step = (sy1 - sy0) // rows
        for r in range(rows):
            yb = sy0 + (r + 1) * step
            c.rect(sx0 - 1, yb - 1, sx1 + 1, yb, "wood")
            x = sx0 + 1
            while x < sx1 - 1:
                if r == 1 and rnd.random() < .18:
                    c.rect(x, yb - 4, x + 2, yb - 2, "pot")
                    c.px(x, yb - 5, "leaf")
                    c.px(x + 2, yb - 5, "leaf")
                    c.px(x + 1, yb - 6, "leaf")
                    x += 4
                    continue
                bw = rnd.choice([1, 2])
                bh = rnd.randint(step - 4, step - 2)
                c.rect(x, yb - 1 - bh, x + bw - 1, yb - 2, rnd.choice(["#7a2a3a", "#2b4d6e", "#c98a3c", "#4b5f2e", "#5d4a86", "#d9c7a4", "red"]))
                x += bw + (1 if rnd.random() < .2 else 0)

    # neon speech bubble (no text)
    if L.get("neon"):
        nx, ny = L["neon"]
        pts = [(nx, ny), (nx + 12, ny), (nx + 12, ny + 7), (nx + 4, ny + 7), (nx + 2, ny + 9), (nx + 2, ny + 7), (nx, ny + 7)]
        c.d.polygon(pts, outline=c.c("#ff4a55"))
        for i in (3, 6, 9):
            c.px(nx + i, ny + 4, "#ffd2d5")

    # left wall: content board with cards
    bx_a, bx_b, top_a, top_b, bot_a, bot_b = L["board"]
    c.poly([(bx_a, top_a), (bx_b, top_b), (bx_b, bot_b), (bx_a, bot_a)], "cream", OUT)
    cols = ["#5fa35a", "#4a8fd8", "#e2a03a", "red"]
    ncol = 4
    for k in range(ncol):
        xa = bx_a + 2 + k * (bx_b - bx_a - 3) // ncol
        xb = xa + (bx_b - bx_a - 3) // ncol - 2
        ty = round(top_a + (top_b - top_a) * (xa - bx_a) / (bx_b - bx_a)) + 2
        c.rect(xa, ty, xb, ty + 1, cols[k])
        for j in range(rnd.randint(2, 3)):
            cy = ty + 4 + j * 6
            c.rect(xa, cy, xb, cy + 4, rnd.choice(["#fff7e6", "#ffe9a8", "#ffd6dc", "#d8ecff"]), "#a39ab3")

    # right wall: door + poster
    if L.get("door"):
        dxa, dxb, dta, dtb, dba, dbb = L["door"]
        c.poly([(dxa, dta), (dxb, dtb), (dxb, dbb), (dxa, dba)], "#2f2546", OUT)
        c.px(dxa + 2, (dta + dba) // 2, "gold")
    if L.get("poster"):
        pxa, pxb, pta, ptb, pba, pbb = L["poster"]
        c.poly([(pxa, pta), (pxb, ptb), (pxb, pbb), (pxa, pba)], "paper", OUT)
        c.poly([(pxa + 1, pta + 2), (pxb - 1, ptb + 2), (pxb - 1, pbb - 2), (pxa + 1, pba - 2)], "#5835a6")

    # string lights along the top of both side walls
    for (a, b) in [((fx0, fy0), (bx0, by0)), ((fx1, fy0), (bx1, by0))]:
        n = 12
        for i in range(1, n):
            t = i / n
            x = round(a[0] + (b[0] - a[0]) * t)
            y = round(a[1] + (b[1] - a[1]) * t) + 3 + (i % 2)
            c.px(x, y, ["gold", "peach", "pink"][i % 3])

    # pendant lamp
    lx, ly = L["lamp"]
    c.rect(lx, fy0, lx, ly - 3, OUT)
    c.poly([(lx - 2, ly - 3), (lx + 2, ly - 3), (lx + 6, ly + 1), (lx - 6, ly + 1)], "red", OUT)
    c.rect(lx - 4, ly + 2, lx + 4, ly + 2, "#fff1c9")
    # warm light dither on the back wall behind the desk
    gx0, gy0, gx1, gy1 = L["glow"]
    for y in range(gy0, gy1):
        for x in range(gx0, gx1):
            if (x + y) % 2 == 0 and c.im.getpixel((x, y)) == c.c("back"):
                c.px(x, y, "#3a3352")

    # plant in the corner
    if L.get("plant"):
        px0, py0 = L["plant"]
        c.rect(px0, py0, px0 + 7, py0 + 8, "pot", OUT)
        for (dx, dy) in [(-3, -6), (1, -9), (5, -7), (8, -4), (-2, -2), (3, -4)]:
            c.d.ellipse((px0 + dx, py0 + dy - 3, px0 + dx + 5, py0 + dy + 2), fill=c.c("leaf"), outline=c.c(OUT))
            c.px(px0 + dx + 2, py0 + dy, "leaf_dk")

    # characters behind the desk
    dtop = L["desk_top"]
    for (cx, rows, pal) in ((L["gleb"], gleb_sprite(), GLEB_PAL), (L["sude"], sude_sprite(), SUDE_PAL)):
        c.sprite(rows, pal, cx - len(rows[0]) // 2, dtop - len(rows) + L["hide"], clip_y=dtop)

    # desk: top surface, red edge, front panel with the display window
    dx0, dx1 = L["desk_x"]
    c.rect(dx0, dtop, dx1, dtop + 3, "wood", OUT)
    c.rect(dx0 + 1, dtop + 1, dx1 - 1, dtop + 1, "wood_hi")
    c.rect(dx0, dtop + 4, dx1, dtop + 4, "red")
    c.rect(dx0 + 1, dtop + 5, dx1 - 1, L["desk_bottom"], "desk", OUT)
    c.rect(dx0 + 1, dtop + 5, dx1 - 1, dtop + 5, "desk2")
    ex0, ey0, ex1, ey1 = L["display"]
    c.rect(ex0 - 2, ey0 - 2, ex1 + 2, ey1 + 2, "glass", "red")
    c.rect(ex0, ey0, ex1, ey1, "glass")
    for y in range(ey0 + 1, ey1, 3):
        c.rect(ex0 + 1, y, ex1 - 1, y, "#120f1a")
    # speakers on the panel sides
    for sx in (dx0 + (ex0 - dx0) // 2, dx1 - (dx1 - ex1) // 2):
        sy = (ey0 + ey1) // 2
        r = max(2, min(5, (ex0 - dx0) // 2 - 2))
        c.d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=c.c("#171226"), outline=c.c(OUT))
        c.px(sx, sy, "#4a4070")
    # props on the desk
    lpx = L["laptop"]
    c.poly([(lpx, dtop - 1), (lpx + 1, dtop - 10), (lpx + 13, dtop - 11), (lpx + 13, dtop - 1)], "grey_hi", OUT)
    c.rect(lpx - 1, dtop - 1, lpx + 15, dtop, "grey", OUT)
    c.px(lpx + 6, dtop - 6, "red")
    c.px(lpx + 7, dtop - 6, "red")
    c.px(lpx + 6, dtop - 5, "red")
    c.px(lpx + 7, dtop - 5, "red")
    c.rect(lpx + 9, dtop - 9, lpx + 11, dtop - 8, "gold")
    for (mx_, col) in L["mugs"]:
        c.rect(mx_, dtop - 4, mx_ + 3, dtop - 1, col, OUT)
        c.px(mx_ + 4, dtop - 3, OUT)
    if L.get("mic"):
        mx_ = L["mic"]
        c.line([(mx_, dtop - 1), (mx_ - 2, dtop - 8), (mx_ - 6, dtop - 11)], OUT)
        c.rect(mx_ - 8, dtop - 15, mx_ - 6, dtop - 11, "#2a2540", OUT)
        c.px(mx_ - 7, dtop - 10, "red")
    # name plates (text added as live SVG)
    for (px_, w_) in L["plates"]:
        c.rect(px_ - w_ // 2, dtop - 5, px_ + w_ // 2, dtop - 1, "#110d1d", OUT)
        c.rect(px_ - w_ // 2 + 1, dtop - 5, px_ + w_ // 2 - 1, dtop - 5, "red")

    # front cut of the diorama
    c.d.rectangle((fx0, fy0, fx1, fy1), outline=c.c(OUT))
    c.rect(fx0 - 2, fy0 - 2, fx1 + 2, fy0 - 2, "red")
    return c


DESKTOP = dict(
    size=(200, 166), front=(3, 4, 196, 162), back=(58, 36, 141, 104), seed=3, scale=6,
    window=(64, 42, 100, 80), shelf=(110, 52, 135, 86), neon=(116, 40),
    board=(14, 40, 26, 33, 74, 72), door=(170, 184, 52, 44, 140, 120), poster=(152, 164, 44, 38, 70, 66),
    lamp=(100, 34), glow=(62, 82, 138, 104), plant=(9, 148),
    desk_top=108, desk_x=(28, 171), desk_bottom=160, display=(46, 120, 153, 151),
    gleb=74, sude=126, hide=2, laptop=93, mugs=[(31, "#efe4cf"), (165, "red")], mic=None,
    plates=[(48, 18), (152, 18)],
    digits_fs=19, label_fs=4.2, plate_fs=4.4,
)

MOBILE = dict(
    size=(120, 158), front=(2, 3, 117, 154), back=(30, 34, 89, 96), seed=4, scale=7,
    window=(34, 40, 64, 74), shelf=None, neon=(70, 46),
    board=(6, 22, 26, 34, 70, 62), door=None, poster=(100, 112, 36, 40, 66, 62),
    lamp=(60, 30), glow=(34, 76, 88, 96), plant=None,
    desk_top=106, desk_x=(5, 114), desk_bottom=152, display=(14, 117, 105, 146),
    gleb=36, sude=84, hide=2, laptop=53, mugs=[], mic=None,
    plates=[(14, 14), (106, 14)],
    digits_fs=16.5, label_fs=4.4, plate_fs=4.6,
)

LABELS = {"tr": ["GÜN", "SAAT", "DAKİKA", "SANİYE"], "en": ["DAYS", "HOURS", "MINUTES", "SECONDS"]}
TITLES = {"tr": "Gleb ve Sude, geri sayımın masaya gömülü olduğu stüdyoda birlikte çalışıyor.",
          "en": "Gleb and Sude working together in their studio, with the countdown built into the desk."}


def render_png(L, path):
    c = scene(L)
    s = L["scale"]
    c.im.convert("RGB").resize((c.w * s, c.h * s), Image.NEAREST).save(path, optimize=True)


def svg(sid, lang, L, href):
    W, Hh = L["size"]
    ex0, ey0, ex1, ey1 = L["display"]
    dw, dh = ex1 - ex0, ey1 - ey0
    fs = L["digits_fs"]
    parts = [f'<image href="{href}" x="0" y="0" width="{W}" height="{Hh}" preserveAspectRatio="none"/>']
    cy = ey0 + dh * .62
    for i in range(4):
        cx = ex0 + dw * (i + .5) / 4
        parts.append(f'<text class="cd-num" data-cd="{i}" x="{cx:.1f}" y="{cy:.1f}" font-size="{fs}" text-anchor="middle">--</text>')
        parts.append(f'<text class="cd-label" x="{cx:.1f}" y="{ey1 - 2.2:.1f}" font-size="{L["label_fs"]}" text-anchor="middle">{LABELS[lang][i]}</text>')
        if i < 3:
            sx = ex0 + dw * (i + 1) / 4
            for yy in (cy - fs * .5, cy - fs * .2):
                parts.append(f'<rect class="cd-colon" x="{sx - 1:.1f}" y="{yy:.1f}" width="2" height="2" fill="#e30a17"/>')
    dtop = L["desk_top"]
    for (px_, w_), name in zip(L["plates"], ["Gleb", "Sude"]):
        parts.append(f'<text class="plate-name" x="{px_ + .5}" y="{dtop - 1.4}" font-size="{L["plate_fs"]}" text-anchor="middle">{name}</text>')
    # invisible boxes marking the characters (used by tests and hit-testing)
    for cls, cx in (("ch-gleb", L["gleb"]), ("ch-sude", L["sude"])):
        top = dtop - 24 + L["hide"]
        parts.append(f'<rect class="ch {cls}" x="{cx - 13}" y="{top}" width="26" height="{24 - L["hide"]}" fill="none"/>')
    return (f'<svg class="scene scene-{sid}" viewBox="0 0 {W} {Hh}" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="{sid}-t"><title id="{sid}-t">{TITLES[lang]}</title>' + "".join(parts) + "</svg>")
