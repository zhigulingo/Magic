"""src/fonts/karne-pixel-700.woff2: Pixelify Sans Bold (OFL) with 2, 5 and 7 redrawn, because its own 2 and 5 read as S and 8.

Used by the weekly share card. Run once after a font change (needs fonttools and brotli): python3 tools/art/digits.py"""
import pathlib

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FONTS = pathlib.Path(__file__).resolve().parents[2] / "src" / "fonts"
# rectangles x0, y0, x1, y1 on the font's own grid: strokes 127 wide and 136 high, box 61..542 by -11..638
GLYPHS = {
    "2": [(61, 416, 188, 552), (149, 501, 453, 638), (414, 331, 542, 552), (327, 236, 453, 381), (214, 165, 340, 290),
          (100, 90, 227, 220), (61, -11, 542, 125)],
    "5": [(61, 501, 542, 638), (61, 279, 188, 638), (61, 279, 453, 415), (414, 74, 542, 330), (149, -11, 453, 125), (61, 74, 188, 175)],
    "7": [(61, 501, 542, 638), (414, 365, 542, 638), (327, 236, 453, 415), (240, -11, 367, 290)],
}

font = TTFont(FONTS / "pixelify-700.woff2")
for char, boxes in GLYPHS.items():
    pen = TTGlyphPen(None)
    for x0, y0, x1, y1 in boxes:
        pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
    name = font.getBestCmap()[ord(char)]
    glyph = pen.glyph()
    glyph.recalcBounds(font["glyf"])
    font["glyf"][name] = glyph
for record in font["name"].names:
    if record.nameID in (1, 4, 16):
        record.string = "Karne Pixel"
    elif record.nameID == 6:
        record.string = "KarnePixel-Bold"
font.flavor = "woff2"
font.save(FONTS / "karne-pixel-700.woff2")
