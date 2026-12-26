"""Sude's notebook in the purple of her knit: python3 tools/art/recolor_notebook.py <girco_notebook.png>

The source is the finished ChatGPT sprite (design-assets, chatgpt/office-scene, projects/sude-interior/source/girco_notebook.png).
Only the dark cover changes colour; the outline, label, tabs, clasp, pages and bookmark stay as delivered.
"""
import sys
from pathlib import Path

from PIL import Image

KNIT = (128, 74, 214)                                                             # her knit as it looks in the lit scene
HEIGHT = 80                                                                       # px in the 1600-px scene

src = Image.open(sys.argv[1]).convert('RGBA')
src = src.crop(src.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox())
q = src.load()
for y in range(src.height):
    for x in range(src.width):
        r, g, b, a = q[x, y]
        light = max(r, g, b)
        if a and 34 < light < 135 and b >= r and b > g:                           # the navy cover, not the outline or the bright parts
            k = min(1.25, .62 + (light - 34) / 90)
            q[x, y] = tuple(min(255, int(c * k)) for c in KNIT) + (a,)
out = src.resize((round(src.width * HEIGHT / src.height), HEIGHT), Image.LANCZOS)
out.putalpha(out.split()[3].point(lambda v: 255 if v > 127 else 0))
out.save(Path(__file__).resolve().parent / 'sprites/sude_notebook.png')
print(out.size)
