"""The ✨ sparkle as 8-bit pixel art: one sprite sheet for the headline and the favicon.

A big four-point star with two small companions (the composition of the ✨ emoji).
The big star rests small and twinkles, then flares like the stars in the reference
reel: it grows from a point into a large concave star with a glow, turns as it
spins (0° to 40° and back), and shrinks back to a point.

Two variants, one per sheet row, both 24 frames x 100 ms (2.4 s):
  row 0 "flare"   - the flare described above;
  row 1 "twinkle" - the first favicon: a 16 px star whose core glints while a
                    small red spark hops between corners.
The page picks a variant at random for every cycle (src/scripts/sparkle.js).

    python3 tools/art/sparkle.py     # writes src/images/sparkle.png (FRAMES x 24 px, 2 rows)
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


# --- row 1: the classic twinkle (the first favicon), 4 poses held 6 frames each ---
TWINKLE_STAR = [
    '................',
    '.......YY.......',
    '.......YY.......',
    '......YWWY......',
    '......YWWY......',
    '.....YYWWYY.....',
    '..YYYYWWWWYYYY..',
    'YYWWWWWWWWWWWWYY',
    'YYWWWWWWWWWWWWYY',
    '..YYYYWWWWYYYY..',
    '.....YYWWYY.....',
    '......YWWY......',
    '......YWWY......',
    '.......YY.......',
    '.......YY.......',
    '................',
]
TWINKLE_POSES = [
    {'Y': (255, 196, 40), 'W': (255, 240, 170), 'spark': (13, 11)},
    {'Y': (255, 214, 80), 'W': (255, 251, 230), 'spark': (13, 11), 'glint': True},
    {'Y': (255, 196, 40), 'W': (255, 240, 170), 'spark': (2, 3)},
    {'Y': (232, 168, 24), 'W': (255, 224, 138), 'spark': None},
]
SPARK_CROSS = ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1))


def twinkle_frame(i):
    pose = TWINKLE_POSES[(i // (FRAMES // len(TWINKLE_POSES))) % len(TWINKLE_POSES)]
    img = Image.new('RGBA', (GRID, GRID), (0, 0, 0, 0))
    px, off = img.load(), (GRID - 16) // 2
    for y, row in enumerate(TWINKLE_STAR):
        for x, cell in enumerate(row):
            if cell in pose:
                px[x + off, y + off] = pose[cell] + (255,)
    if pose.get('glint'):
        for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)):
            px[x + off, y + off] = (255, 255, 255, 255)
    if pose['spark']:
        sx, sy = pose['spark']
        for dx, dy in SPARK_CROSS:
            px[sx + dx + off, sy + dy + off] = (227, 10, 23, 255)
    return img


def sheet():
    out = Image.new('RGBA', (GRID * FRAMES, GRID * 2), (0, 0, 0, 0))
    for i in range(FRAMES):
        out.alpha_composite(frame(i), (i * GRID, 0))
        out.alpha_composite(twinkle_frame(i), (i * GRID, GRID))
    return out


if __name__ == '__main__':
    sheet().save(OUT, optimize=True)
    print(f'{OUT.relative_to(ROOT)}: 2 variants x {FRAMES} frames x {GRID}px, {FRAME_MS} ms each')
