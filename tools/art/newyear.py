#!/usr/bin/env python3
"""New Year layer of the office scene, drawn in code at Gleb's request (25.12.2026): python3 tools/art/newyear.py

Writes transparent layers over src/images/office.webp to src/images/newyear/ (the scene itself is not touched):
    tree.png        two frames side by side: the garland lights take turns
    glow.webp       the garland's light on the room, two colour phases side by side; blended with "screen"
    fireworks.png   one volley, FRAMES frames top to bottom, only over the night sky behind the glass
    newyear.json    where the layers sit, in scene pixels
data/newyear.json says until when the page shows them. Run again after the scene changes.
"""
import json
import math
import pathlib
import random
import sys

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import chibi

OUT = ROOT / "src/images/newyear"
U = 5                                     # the scene is 320x200 units, 5 px each
SRC = Image.open(ROOT / "src/images/office.webp").convert("RGB")
SP = SRC.load()
P, K = 3, 1.3                             # tree pixel (px), size of the tree against the first draft
TW, TH = 78, 119
CX, BASE = 258, 126                       # trunk and floor line, in units: on the wooden floor, left of the shelf
BULBS = []


def h(c, a=255):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


GREEN = [h(x) for x in ("#12291f", "#1a3b2a", "#235239", "#30694a", "#4a8a5c")]
BULB = [("#fff3b0", "#c98f35"), ("#ff9a86", "#8f3a34"), ("#9fe8ff", "#3a6f86")]


def tree(on):
    im = Image.new("RGBA", (TW, TH)); p = im.load(); d = ImageDraw.Draw(im); cx = TW // 2
    k = lambda v: round(v * K)
    d.rectangle((cx - 3, k(72), cx + 3, k(80)), fill=h("#4a2c1f")); d.rectangle((cx + 1, k(72), cx + 3, k(80)), fill=h("#6b4028"))
    for ty, by, w in ((50, 75, 27), (36, 61, 23), (22, 46, 18), (10, 30, 12)):
        ty, by, w = k(ty), k(by), w * K
        for y in range(ty, by + 1):
            f = (y - ty) / (by - ty); half = 1 + f * w
            for x in range(1, TW - 1):
                edge = half + ((x * 7) % 5 - 2) * .4 * (f > .2)
                drop = by - abs(x - cx) * .16 - (x % 4 in (0, 1)) * 2
                if abs(x - cx) <= edge and y <= drop:
                    s = 2 + (x - cx) / (half + 1) * 1.5 - f * .9 + (.8 if (x * 3 + y * 5 + y // 3 * 2) % 7 < 2 else 0) - (1.2 if y > drop - 3 else 0)
                    p[x, y] = GREEN[max(0, min(4, round(s)))]
    b = TH - 2
    d.polygon([(cx - 13, b - 13), (cx + 13, b - 13), (cx + 10, b), (cx - 10, b)], fill=h("#7a1f2b"))
    d.rectangle((cx - 14, b - 15, cx + 14, b - 11), fill=h("#a32c37")); d.rectangle((cx + 4, b - 10, cx + 7, b - 1), fill=h("#a32c37"))
    n = 0
    for by, w in ((26, 9), (35, 11), (43, 16), (52, 17), (60, 21), (71, 25)):
        by, w = k(by), k(w)
        for x in range(cx - w, cx + w + 1):
            t = (x - cx) / w; y = round(by - 7 + 6 * (1 - t * t) + t * 2)
            if not (0 < x < TW - 1) or p[x, y] not in GREEN:
                continue
            if (x - cx + w) % 7 != 3:
                p[x, y] = h("#16301f"); continue
            n += 1; lit = (n % 2 == 0) == on; c = BULB[n % 3 if n % 4 else 0]
            if len(BULBS) < 200 and lit: BULBS.append((x, y, c[0], on))
            p[x, y] = h("#fffbe6") if lit else h(c[1])
            for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if lit: p[x + a, y + e] = h(c[0])
            for a, e in ((1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                q = (x + a, y + e)
                if lit and 0 < q[0] < TW - 1 and p[q] in GREEN: p[q] = tuple(round(u * .55 + v * .45) for u, v in zip(p[q], h(c[0])))
    for i, (x, y) in enumerate([(-5, 29), (5, 33), (-11, 45), (2, 41), (12, 47), (-18, 60), (-6, 56), (8, 61), (18, 59), (-21, 72), (-12, 69), (0, 72), (12, 71), (21, 72)]):
        c = [("#c22f3a", "#ff7a72", "#7d1b2b"), ("#e0a437", "#ffe08a", "#93611f"), ("#7c46b4", "#b98ae6", "#4d2a78")][i % 3]; x = k(x) + cx; y = k(y)
        d.rectangle((x - 1, y - 2, x + 1, y + 2), fill=h(c[0])); d.rectangle((x - 2, y - 1, x + 2, y + 1), fill=h(c[0]))
        d.line((x - 1, y + 2, x + 1, y + 2), fill=h(c[2])); d.rectangle((x, y - 1, x + 1, y - 1), fill=h(c[1]))
    d.polygon([(cx, 1), (cx + 2, 5), (cx + 6, 6), (cx + 3, 9), (cx + 4, 14), (cx, 11), (cx - 4, 14), (cx - 3, 9), (cx - 6, 6), (cx - 2, 5)], fill=h("#ffd34d"))
    d.line((cx, 3, cx, 10), fill=h("#fff6c2")); d.line((cx - 3, 7, cx + 3, 7), fill=h("#fff6c2"))
    out = Image.new("RGBA", (TW, TH)); q = out.load()
    for y in range(TH):
        for x in range(TW):
            if p[x, y][3]:
                q[x, y] = p[x, y]
            elif any(0 <= x + a < TW and 0 <= y + e < TH and p[x + a, y + e][3] for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                q[x, y] = h("#120f1e")
    return out.resize((TW * P, TH * P), Image.NEAREST)


def find(node, key):
    if isinstance(node, dict):
        if isinstance(node.get(key), dict) and "box_scene" in node[key]: return node[key]
        return next((r for r in (find(v, key) for v in node.values()) if r), None)


def front():
    """What stands before the tree: Sude and the things on her desk."""
    m = Image.new("L", (1600, 1000)); slots = json.loads((HERE / "sprites/slots.json").read_text())
    s = chibi.sude(); s = s.resize((s.width * U, s.height * U), Image.NEAREST).split()[3]; m.paste(255, (202 * U, 92 * U), s)
    for oid in ("ipad", "phone", "desklamp", "duck", "mug"):
        x0, _, x1, y1 = find(slots, oid)["box_scene"]
        a = Image.open(HERE / f"sprites/objects/{oid}.png").convert("RGBA").split()[3]
        m.paste(255, (int((x0 + x1) / 2 * U - a.width / 2), int(y1 * U) - a.height), a)
    m.paste(255, (160 * U, 128 * U, 1600, 1000))     # and the desk itself
    return m


X0, Y0 = round(CX * U - TW * P / 2), BASE * U - (TH - 1) * P
GLOW = (160, 40, 320, 200)


def glow(phase, trees, mask):
    """Light of the lit bulbs on every surface of the room (tinted by the surface), dithered in steps like the scene's
    own light."""
    gx0, gy0, gx1, gy1 = GLOW; w, hh = gx1 - gx0, gy1 - gy0
    im = Image.new("RGB", (w * U, hh * U)); q = im.load()
    bulbs = [((X0 + x * P) / U, (Y0 + y * P) / U, h(c)) for x, y, c, on in BULBS if on == phase]
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    tr = trees[phase].split()[3]
    for uy in range(gy0, gy1):
        for ux in range(gx0, gx1):
            glass = ux < 256 and uy < 89
            light = [0, 0, 0]
            for bx, by, c in bulbs:
                f = 1 / (1 + ((ux - bx) ** 2 + ((uy - by) * 1.1) ** 2) / 420)
                for i in range(3): light[i] += c[i] / 255 * f * f
            n = len(bulbs) / 5
            light = [min(1, v / n) for v in light]
            step = 12; t = (bayer[uy % 4][ux % 4] + .5) / 16
            light = [math.floor(v * step + t) / step for v in light]
            if glass: light = [v * .12 for v in light]
            if not any(light): continue
            for y in range(uy * U, uy * U + U):
                for x in range(ux * U, ux * U + U):
                    r = SP[x, y]; tx, ty = x - X0, y - Y0
                    if 0 <= tx < tr.width and 0 <= ty < tr.height and tr.getpixel((tx, ty)) and not mask.getpixel((x, y)): continue
                    q[x - gx0 * U, y - gy0 * U] = tuple(min(255, int(light[i] ** 1.4 * (r[i] * 1.5 + (94, 58, 26)[i]))) for i in range(3))
    return im


FRAMES, SKY = 84, (163, 4, 256, 44)
PAL = {"gold": ["#fffbe0", "#ffd75e", "#e08a2c", "#7a4524"], "red": ["#ffe3dc", "#ff6b5e", "#c22f3a", "#64202f"],
       "violet": ["#f6eaff", "#c79aff", "#8a52c8", "#46306e"], "teal": ["#e6fffb", "#7fe0d2", "#3a9aa0", "#234e60"]}
SHOTS = [(214, 22, 0, "gold", 13), (243, 14, 14, "red", 12), (180, 24, 26, "violet", 12), (226, 14, 40, "teal", 11), (203, 17, 52, "red", 12)]


def fireworks():
    x0, y0, x1, y1 = SKY; w, hh = x1 - x0, y1 - y0
    sheet = Image.new("RGBA", (w, hh * FRAMES)); q = sheet.load()

    def sky(x, y):
        if not (x0 <= x < x1 and y0 <= y < y1) or 191 <= x <= 195: return False
        r, g, b = SP[x * U + 2, y * U + 2]
        return r + g + b < 150 and b >= r
    for f in range(FRAMES):
        for cx, cy, t0, col, R in SHOTS:
            t, c = f - t0, [h(v) for v in PAL[col]]; dots = {}
            if 0 <= t < 7:
                y = 44 - (44 - cy) * (1 - (1 - t / 7) ** 2)
                for k in range(3): dots[cx, round(y) + k] = c[min(3, k + 1)]
            elif 7 <= t < 30:
                a = (t - 7) / 22; r = R * (1 - (1 - min(1, a * 1.6)) ** 2.4)
                for ring, (m, cnt) in enumerate(((1, 16), (.6, 10), (.28, 6))):
                    for i in range(cnt):
                        an = 2 * math.pi * (i + .5 * ring) / cnt
                        for k in range(3 if a < .55 else 1):
                            rr, s = r * m - k * 1.3, int(a * 3.2) + k
                            if rr < 0 or s > 3 or (a > .65 and (i * 5 + f + ring) % 3 == 0): continue
                            dots[round(cx + math.cos(an) * rr), round(cy + math.sin(an) * rr * .9 + a * a * 6)] = c[s]
            for (x, y), v in dots.items():
                if sky(x, y): q[x - x0, y - y0 + f * hh] = v
    return sheet


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    trees = {on: tree(on) for on in (False, True)}; mask = front()
    pair = Image.new("RGBA", (TW * P * 2, TH * P)); m = mask.crop((X0, Y0, X0 + TW * P, Y0 + TH * P))
    light = Image.new("RGB", ((GLOW[2] - GLOW[0]) * U * 2, (GLOW[3] - GLOW[1]) * U))
    for i, on in enumerate((False, True)):
        t = trees[on].copy(); t.putalpha(Image.composite(Image.new("L", t.size, 0), t.split()[3], m)); pair.paste(t, (i * t.width, 0))
        light.paste(glow(on, trees, mask), (i * light.width // 2, 0))
    pair.quantize(128, method=Image.Quantize.FASTOCTREE).save(OUT / "tree.png", optimize=True)
    light.save(OUT / "glow.webp", quality=82, method=6)
    fireworks().save(OUT / "fireworks.png", optimize=True)
    (OUT / "newyear.json").write_text(json.dumps(dict(
        tree=[X0 / U, Y0 / U, (X0 + TW * P) / U, (Y0 + TH * P) / U], glow=GLOW, sky=SKY, frames=FRAMES)) + "\n")
    # the same composition as the page, for a quick look: python3 tools/art/newyear.py preview.png
    if len(sys.argv) > 1:
        from PIL import ImageChops
        im = SRC.copy(); box = [v * U for v in GLOW]; half = light.width // 2
        im.paste(ImageChops.screen(im.crop(box), light.crop((half, 0, half * 2, light.height))), box[:2])
        t = pair.crop((TW * P, 0, TW * P * 2, TH * P)); im.paste(t, (X0, Y0), t); im.save(sys.argv[1])
    print({f.name: f.stat().st_size for f in sorted(OUT.iterdir())})


if __name__ == "__main__":
    main()
