"""The founders' notebooks, both from one sprite: python3 tools/art/recolor_notebook.py <girco_notebook.png>

The source is the finished ChatGPT sprite (design-assets, chatgpt/office-scene, projects/sude-interior/source/girco_notebook.png).
Both lose the "Girco" label (Gleb's request). Sude's: the cover in the purple of her knit. Gleb's: smaller, a plain little book
(no clasp, no tabs) with a silver glitter cover.
"""
import random
import sys
from pathlib import Path

from PIL import Image

KNIT = (128, 74, 214)                                                             # her knit as it looks in the lit scene
OUT = Path(__file__).resolve().parent / 'sprites'

src = Image.open(sys.argv[1]).convert('RGBA')
src = src.crop(src.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox())
src.paste(src.crop((170, 242, 545, 243)).resize((375, 182)), (170, 243))               # no "Girco" label: plain cover instead


def save(im, height, name):
    im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    im.putalpha(im.split()[3].point(lambda v: 255 if v > 127 else 0))
    im.save(OUT / name)
    print(name, im.size)


def purple(im):
    q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = q[x, y]
            light = max(r, g, b)
            if a and 34 < light < 135 and b >= r and b > g:                       # the navy cover, not the outline or the bright parts
                k = min(1.25, .62 + (light - 34) / 90)
                q[x, y] = tuple(min(255, int(c * k)) for c in KNIT) + (a,)
    return im


def silver(im):
    row = im.crop((440, 422, im.width, 423))                                      # the plain cover right above the clasp
    im.paste(row.resize((row.width, 160)), (440, 424))                            # ... continued down over it
    im = im.crop((0, 98, 646, im.height))                                         # no tabs on top
    q, rnd, cell = im.load(), random.Random(7), im.height / 60                    # one glitter grain = one px of the scene
    grain = [[rnd.random() for _ in range(80)] for _ in range(80)]
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = q[x, y]
            if not a or max(r, g, b) <= 34 or y > 684:                   # outline, pages and bookmark stay
                continue
            d = (x + y * .8) / 230 % 1                                            # diagonal sheen of the metal
            v = 150 + 62 * (1 - abs(d - .5) * 2)
            if x < 100: v -= 28                                                   # the spine is darker
            if 112 < x < 140: v = 104                                             # the groove beside it
            n = grain[int(y / cell)][int(x / cell)]
            v = 255 if n > .86 else v + 26 if n > .62 else v - 42 if n < .16 else v
            q[x, y] = (min(255, int(v * .97)), min(255, int(v * .99)), min(255, int(v * 1.05)), a)
    return im


save(purple(src.copy()), 80, 'sude_notebook.png')
save(silver(src.copy()), 60, 'gleb_notebook.png')
