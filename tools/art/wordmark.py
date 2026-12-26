#!/usr/bin/env python3
"""The name "Karne" in the lettering of the Creator Team cover: python3 tools/art/wordmark.py

a, r and e are that cover's own letters, n is cut from its m, K is built on the same grid (strokes two cells wide).
Colours are sampled from the word "Team". Writes src/images/identity/wordmark.png (header) and wordmark-xl.png (cover)."""
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "src/images/identity"
LETTERS = {
    "K": ["XX.XX", "XX.XX", "XXXX.", "XXX..", "XXXX.", "XX.XX", "XX.XX"],
    "a": ["", "", ".XXX.", "...XX", ".XXXX", "XX.XX", ".XXXX"],
    "r": ["", "", "XX.X", "XXXX", "XX..", "XX..", "XX.."],
    "n": ["", "", "XXXX.", "XX.XX", "XX.XX", "XX.XX", "XX.XX"],
    "e": ["", "", ".XXX.", "XX.XX", "XXXXX", "XX...", ".XXXX"],
}


def draw(cell, side, line, src):
    """cell: px per grid cell; side: height of the red underside; line: width of each of the two outlines."""
    at = lambda x, y: src.getpixel((395 + x // 4, 205 + y // 4))
    face = [at(100, y) for y in (460, 520)] + [at(220, y) for y in (590, 650, 710, 770, 830)]
    red, inner, outer = at(220, 880), at(30, 500), at(135, 930)
    width = sum(max(map(len, LETTERS[c])) + 1 for c in "Karne") - 1
    pad = line * 2; w, h = width * cell + pad * 2, 7 * cell + side + pad * 2 + line
    top, x0 = {}, 0
    for c in "Karne":
        for r, row in enumerate(LETTERS[c]):
            for i, v in enumerate(row):
                if v == "X":
                    for y in range(cell):
                        for x in range(cell): top[pad + (x0 + i) * cell + x, pad + r * cell + y] = face[r]
        x0 += max(map(len, LETTERS[c])) + 1
    low = {(x, y + d) for x, y in top for d in range(1, side + 1)} - set(top)
    body = set(top) | low
    grow = lambda s, n: {(x + a, y + b) for x, y in s for a in range(-n, n + 1) for b in range(-n, n + 1)}
    ring = grow(body, line); far = grow(ring, line); far |= {(x, y + line) for x, y in far}
    im = Image.new("RGBA", (w, h)); p = im.load()
    for s, col in ((far, outer), (ring, inner), (low, red)):
        for x, y in s:
            if 0 <= x < w and 0 <= y < h: p[x, y] = col + (255,)
    for q, col in top.items(): p[q] = col + (255,)
    return im


if __name__ == "__main__":
    src = Image.open(ROOT / "tools/art/sprites/creator-team-cover.png").convert("RGB")
    for name, args in (("wordmark.png", (4, 2, 1)), ("wordmark-xl.png", (18, 12, 6))):
        im = draw(*args, src); im.save(OUT / name, optimize=True); print(name, im.size)
