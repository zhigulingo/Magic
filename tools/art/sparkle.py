"""The ✨ sparkle as 8-bit pixel art: one sprite sheet for the headline and the favicon.

A big four-point star with two small companions (the composition of the ✨ emoji).
The big star rests small and twinkles, then flares like the stars in the reference
reel: it grows from a point into a large concave star with a glow, turns as it
spins (0° to 40° and back), and shrinks back to a point.

    python3 tools/art/sparkle.py     # writes src/images/sparkle.png (FRAMES x 24 px)
"""
import math
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'src' / 'images' / 'sparkle.png'
GRID = 24
FRAME_MS = 100
STATIC_FRAME = 0  # shown with reduced motion and used for the static favicon

CORE = (255, 252, 236)
LIGHT = (255, 236, 150)
BODY = (255, 202, 48)
EDGE = (255, 150, 24)
GLOW = (255, 226, 130)

# big star per frame: (radius, rotation in degrees, glow radius)
BIG = ([(6.5, 0, 0)] * 4 + [(6.0, 0, 0)] * 2 + [(6.5, 0, 0)] * 4
       + [(7.5, 0, 0), (8.5, 10, 9), (9.5, 20, 10.5), (10.0, 30, 11), (10.0, 40, 11),
          (9.0, 25, 10), (8.0, 10, 8.5), (7.0, 0, 0), (5.5, 0, 0), (4.0, 0, 0),
          (3.0, 0, 0), (4.5, 0, 0), (5.5, 0, 0), (6.5, 0, 0)])
FRAMES = len(BIG)
# companions twinkle on their own phase: (centre, radii per frame)
SMALL = ((5.5, 5.5), [2.5, 2.5, 3.0, 3.0, 2.5, 2.0, 1.5, 1.0, 1.5, 2.0, 2.5, 3.0] * 2)
TINY = ((4.5, 18.5), [1.0, 1.5, 2.0, 2.0, 1.5, 1.0, 1.0, 1.5, 2.0, 2.5, 2.0, 1.5] * 2)
BIG_CENTRE = (14.5, 12.5)


def _star(px, cx, cy, r, rot, glow):
    """Concave four-point star with thin rays, a white core and an optional glow."""
    if r <= 0:
        return
    for y in range(GRID):
        for x in range(GRID):
            dx, dy = x + .5 - cx, y + .5 - cy
            ang = math.radians(rot)
            u, v = dx * math.cos(ang) + dy * math.sin(ang), -dx * math.sin(ang) + dy * math.cos(ang)
            au, av = abs(u), abs(v)
            body = (au / r) ** .5 + (av / r) ** .5 <= 1 if r >= 1 else False      # sharply concave star
            ray = (au < .5 and av <= r * 1.1) or (av < .5 and au <= r * 1.1)      # thin rays past the body
            d = math.hypot(dx, dy)
            if body or ray:
                t = d / r
                c = CORE if t < .22 else LIGHT if t < .42 else BODY if t < .75 else EDGE
                px[x, y] = c + (255,)
            elif glow and d <= glow * .8 and px[x, y][3] == 0:
                alpha = 72 if d < glow * .5 else 30       # two hard glow steps: 8-bit, not a gradient
                px[x, y] = GLOW + (alpha,)


def frame(i):
    img = Image.new('RGBA', (GRID, GRID), (0, 0, 0, 0))
    px = img.load()
    (sx, sy), small = SMALL
    (tx, ty), tiny = TINY
    _star(px, sx, sy, small[i % len(small)], False, 0)
    _star(px, tx, ty, tiny[i % len(tiny)], False, 0)
    r, rot, glow = BIG[i]
    _star(px, *BIG_CENTRE, r, rot, glow)
    return img


def sheet():
    out = Image.new('RGBA', (GRID * FRAMES, GRID), (0, 0, 0, 0))
    for i in range(FRAMES):
        out.alpha_composite(frame(i), (i * GRID, 0))
    return out


if __name__ == '__main__':
    sheet().save(OUT, optimize=True)
    print(f'{OUT.relative_to(ROOT)}: {FRAMES} frames x {GRID}px, {FRAME_MS} ms each')
