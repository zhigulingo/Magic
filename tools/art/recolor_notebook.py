"""The founders' notebooks, both from one sprite: python3 tools/art/recolor_notebook.py <girco_notebook.png>

The source is the finished ChatGPT sprite (design-assets, chatgpt/office-scene, projects/sude-interior/source/girco_notebook.png).
As Gleb asked, both are plain rectangular books: square corners, no "Girco" label, clasp, tabs or ribbon.
Sude's: the purple of her knit, with an elastic band down the right side. Gleb's: smaller, silver glitter.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

KNIT = (128, 74, 214)                                                             # her knit as it looks in the lit scene
INK = (20, 12, 32, 255)
OUT = Path(__file__).resolve().parent / 'sprites'


def plain(im):
    """The delivered cover without its extras, cut to the body (646x760) and with its corners filled in square."""
    def fill(x0, y0, x1, y1, row):                                                # continue one clean row of the cover over a box
        im.paste(im.crop((x0, row, x1, row + 1)).resize((x1 - x0, y1 - y0)), (x0, y0))
    fill(170, 243, 545, 425, 242)                                                 # label
    fill(440, 424, im.width, 584, 422)                                            # clasp
    fill(430, 160, 575, 235, 240)                                                 # marks on the cover
    fill(430, 600, 575, 740, 596)
    fill(150, 600, 300, 765, 596)
    fill(0, 98, 70, 240, 242); fill(560, 98, 646, 240, 242)                       # corners
    fill(0, 700, 70, 776, 690); fill(560, 700, 646, 776, 690)
    im.paste(im.crop((400, 776, 401, 858)).resize((646, 82)), (0, 776))           # pages edge, without the ribbon
    d = ImageDraw.Draw(im)
    d.rectangle((0, 98, 645, 116), fill=INK)
    d.rectangle((0, 98, 17, 857), fill=INK); d.rectangle((628, 98, 645, 857), fill=INK); d.rectangle((0, 840, 645, 857), fill=INK)
    return im.crop((0, 98, 646, 858))


def save(im, size, name):
    im = im.resize(size, Image.LANCZOS)
    im.putalpha(255)
    im.save(OUT / name)
    print(name, im.size)


def purple(im):
    q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = q[x, y]
            light = max(r, g, b)
            if 34 < light and y < 680:                                            # the cover, not the outline or the pages
                k = min(1.25, .62 + (min(light, 110) - 34) / 90)
                if 112 < x < 140: k = .55                                         # the groove beside the spine
                q[x, y] = tuple(min(255, int(c * k)) for c in KNIT) + (a,)
    d = ImageDraw.Draw(im)                                                        # the elastic band, from the back cover over the front
    d.rectangle((500, 0, 511, 759), fill=(66, 32, 122, 255))                      # its shadow
    d.rectangle((512, 0, 551, 759), fill=(38, 18, 70, 255))
    d.rectangle((524, 0, 535, 759), fill=(98, 62, 156, 255))
    return im


def silver(im):
    q, rnd, cell = im.load(), random.Random(7), im.height / 56                    # one glitter grain = one px of the scene
    grain = [[rnd.random() for _ in range(80)] for _ in range(80)]
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = q[x, y]
            if max(r, g, b) <= 34 or y > 680:                                     # outline and pages stay
                continue
            d = (x + y * .8) / 230 % 1                                            # diagonal sheen of the metal
            v = 150 + 62 * (1 - abs(d - .5) * 2)
            if x < 100: v -= 28                                                   # the spine is darker
            if 112 < x < 140: v = 104                                             # the groove beside it
            n = grain[int(y / cell)][int(x / cell)]
            v = 255 if n > .86 else v + 26 if n > .62 else v - 42 if n < .16 else v
            q[x, y] = (min(255, int(v * .97)), min(255, int(v * .99)), min(255, int(v * 1.05)), a)
    return im


src = Image.open(sys.argv[1]).convert('RGBA')
book = plain(src.crop(src.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()))
book.putalpha(255)
save(purple(book.copy()), (52, 72), 'sude_notebook.png')
save(silver(book.copy()), (40, 56), 'gleb_notebook.png')
