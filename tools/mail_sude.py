"""A morning e-mail to Sude: the Girişimciler digest format in the Creator Team (Magic) style.

Look and type follow the /telegram/ report page: paper background, white rounded cards,
blue accents, monospace kickers, a big tight headline with a blue word, the pixel star.

Two looks of the same e-mail:
  mail/sude-gunaydin/          Magic look (the one to send)
  mail/sude-gunaydin/legacy/   the first look, Girişimciler-red, kept as an easter egg: the
                               animated star in the Magic signature links to it, and a small
                               star at the end of the legacy one links back.
Each is the e-mail and its "view in browser" page; images are served by the site so mail
clients load them over https. E-mail markup: one 600-px table, inline styles, system fonts.

    python3 tools/mail_sude.py /path/to/pixel-sunset.png

The picture is design-assets main projects/pixel-sunset/source/pixel-sunset.png, cropped top
and bottom (the sunset in the middle and the tips of both pairs of sneakers stay). In the
Magic look the first card rides over the bottom of the picture; that edge is baked into the
image, since mail clients do not overlap blocks reliably. Tiles reuse the chibis (tools/art/chibi.py) and the office sprites.
"""
import html
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "mail" / "sude-gunaydin"
SITE = "https://" + (ROOT / "CNAME").read_text().strip() + "/"
BASE = SITE + "mail/sude-gunaydin/"
sys.path.insert(0, str(ROOT / "tools" / "art"))
import chibi  # noqa: E402

# the /telegram/ page palette (src/styles/telegram.css)
PAPER, INK, SOFT, LINE, BLUE = "#fafaf8", "#191923", "#636473", "#dfdfe2", "#265af1"
FONT = "-apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, Menlo, Consolas, monospace"
# the Creator Team pixel star (#logo in src/telegram/index.html): rectilinear paths on a 32x32 grid
LOGO = (("#201b39", "M14 0h4v5h3v5h5v3h5v6h-5v3h-5v5h-3v5h-5v-5h-3v-5H5v-3H0v-6h6v-3h5V5h3z"),
        ("#ff932e", "M15 3h2v4h2v5h5v3h5v2h-5v3h-5v5h-2v4h-2v-4h-3v-5H7v-3H3v-2h5v-3h5V7h2z"),
        ("#ffe765", "M15 5h2v6h2v2h4v3h-5v3h-2v4h-2v-6H9v-3h4v-2h2z"))
TILE = 128  # px; shown at 64 for sharp retina screens
LEGACY = OUT / "legacy"
LEGACY_BASE = BASE + "legacy/"
RED, DARK, MUTED = "#E30A17", "#1c1c22", "#5f5f6b"           # the first, Girişimciler-red look
LEGACY_FONT = "Helvetica, Arial, sans-serif"
CROP = (380, 1300)          # rows of the 1086x1448 picture kept in both looks
OVERLAP = 56                # extra rows under the Magic look's first card (its edge is drawn on them)
CARD_RADIUS = 22            # CSS px, as the cards


def hero_with_card_edge(img):
    """The first card's top edge drawn over the picture's last OVERLAP rows: white, rounded
    top corners, a hairline border, all scaled from the 600-px layout to the picture."""
    from PIL import ImageDraw
    k = img.width / 600
    r, line = round(CARD_RADIUS * k), max(1, round(k))
    y0 = img.height - OVERLAP
    sheet = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sheet)
    d.rounded_rectangle((0, y0, img.width - 1, img.height + r), r, fill=LINE)
    d.rounded_rectangle((line, y0 + line, img.width - 1 - line, img.height + r), r - line, fill="#ffffff")
    out = img.convert("RGBA")
    out.alpha_composite(sheet)
    return out.convert("RGB")


def logo(scale=4):
    """Rasterise the star's three paths (M, h, v, H, V, z only) into a crisp PNG."""
    import re
    from PIL import ImageDraw
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for color, path in LOGO:
        tokens = re.findall(r"[MhvHVz]|-?\d+(?:\.\d+)?", path)
        x = y = 0.0
        pts, i = [], 0
        while i < len(tokens):
            cmd = tokens[i]
            if cmd == "M":
                x, y = float(tokens[i + 1]), float(tokens[i + 2])
                i += 3
            elif cmd == "z":
                i += 1
                continue
            else:
                n = float(tokens[i + 1])
                i += 2
                if cmd == "h":
                    x += n
                elif cmd == "H":
                    x = n
                elif cmd == "v":
                    y += n
                elif cmd == "V":
                    y = n
            pts.append((x, y))
        d.polygon(pts, fill=color)
    im.resize((32 * scale, 32 * scale), Image.NEAREST).save(OUT / "logo.png", optimize=True)


def sparkle_gif(scale=3):
    """The site's animated 8-bit ✨ (src/images/sparkle.png, the favicon's frames) as a GIF:
    mail clients drop SVG and CSS animation, but play GIFs. Flare row, then twinkle row,
    100 ms a frame, on the paper colour so the soft glow has no halo."""
    sheet = Image.open(ROOT / "src" / "images" / "sparkle.png").convert("RGBA")
    grid = sheet.height // 2
    frames = []
    for row in range(2):
        for i in range(sheet.width // grid):
            f = Image.new("RGBA", (grid, grid), PAPER)
            f.alpha_composite(sheet.crop((i * grid, row * grid, (i + 1) * grid, (row + 1) * grid)))
            frames.append(f.convert("RGB").resize((grid * scale, grid * scale), Image.NEAREST))
    frames[0].save(OUT / "sparkle.gif", save_all=True, append_images=frames[1:], duration=100, loop=0,
                   optimize=True, disposal=1)


def tile(name, img, bg, pixel=True, out=OUT):
    t = Image.new("RGB", (TILE, TILE), bg)
    w, h = img.size
    k = min(104 / w, 104 / h)
    img = img.resize((max(1, round(w * k)), max(1, round(h * k))), Image.NEAREST if pixel and k >= 1 else Image.LANCZOS)
    t.paste(img, ((TILE - img.width) // 2, TILE - img.height - 6 if pixel else (TILE - img.height) // 2), img)
    t.save(out / f"{name}.png", optimize=True)
    return name


def head(fig):
    """Head and shoulders of a 44x64 chibi, square."""
    return fig.crop((0, 0, 44, 44))


def assets(picture):
    OUT.mkdir(parents=True, exist_ok=True)
    LEGACY.mkdir(parents=True, exist_ok=True)
    pic = Image.open(picture).convert("RGB")
    top, bottom = CROP
    pic.crop((0, top, pic.width, bottom)).save(LEGACY / "hero.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    hero_with_card_edge(pic.crop((0, top, pic.width, bottom + OVERLAP))).save(
        OUT / "hero.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    logo()
    sparkle_gif()
    objs = ROOT / "tools" / "art" / "sprites" / "objects"
    sprite = lambda n: Image.open(objs / f"{n}.png").convert("RGBA")
    # soft tints of the /telegram/ page (its option cards, the sunset, the night sky)
    return [
        (tile("gleb", head(chibi.gleb()), "#ffe3c2"), "Gleb"),
        (tile("sude", head(chibi.sude()), "#e6defa"), "Sude"),
        (tile("challenger", sprite("challenger"), "#eef2ff", pixel=False), "Challenger"),
        (tile("duck", sprite("duck"), "#fff6d6", pixel=False), "Ördek"),
        (tile("bookstack", sprite("bookstack"), "#fdeef3", pixel=False), "Kitaplar"),
        (tile("lambo", sprite("lambo"), "#f0f1f5", pixel=False), "Lamborghini"),
    ]


def legacy_assets():
    objs = ROOT / "tools" / "art" / "sprites" / "objects"
    sprite = lambda n: Image.open(objs / f"{n}.png").convert("RGBA")
    return [
        (tile("gleb", head(chibi.gleb()), "#f3a35c", out=LEGACY), "Gleb"),
        (tile("sude", head(chibi.sude()), "#6a4c9c", out=LEGACY), "Sude"),
        (tile("challenger", sprite("challenger"), "#2a1f33", pixel=False, out=LEGACY), "Challenger"),
        (tile("duck", sprite("duck"), RED, pixel=False, out=LEGACY), "Ördek"),
        (tile("bookstack", sprite("bookstack"), "#f2e8d8", pixel=False, out=LEGACY), "Kitaplar"),
        (tile("lambo", sprite("lambo"), "#2a1f33", pixel=False, out=LEGACY), "Lamborghini"),
    ]


def esc(s):
    return html.escape(s, quote=True)


def kicker(text, color=BLUE):
    return f'<p style="margin:0 0 12px;font:600 11px/1.4 {MONO};letter-spacing:1.3px;text-transform:uppercase;color:{color}">{text}</p>'


def card(inner, first=False):
    edge = (f"border:1px solid {LINE};border-top:0;border-radius:0 0 {CARD_RADIUS}px {CARD_RADIUS}px" if first
            else f"border:1px solid {LINE};border-radius:{CARD_RADIUS}px")
    pad = "4px 28px 26px" if first else "28px 28px 26px"
    return (f'<tr><td style="padding:0 0 16px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'style="background:#ffffff;{edge}"><tr><td style="padding:{pad}">{inner}</td></tr></table></td></tr>')


def step(n, text):
    """A numbered row like the /telegram/ instructions: grey circle, then the text."""
    return (f'<tr><td width="36" valign="top" style="padding:0 0 14px"><div style="width:24px;height:24px;border-radius:12px;'
            f'background:#f0f1f5;color:#444554;font:600 13px/24px {FONT};text-align:center">{n}</div></td>'
            f'<td style="padding:2px 0 14px;font:15px/1.55 {FONT};color:#3d3e4a">{text}</td></tr>')


def page(tiles):
    # inline blocks, not table cells, so the row wraps on narrow phones
    cells = "".join(f'<img src="{BASE}{n}.png" width="64" height="64" alt="{esc(alt)}" '
                    f'style="display:inline-block;margin:0 6px 8px 0;border:1px solid {LINE};border-radius:14px">' for n, alt in tiles)
    steps = "".join(step(i, t) for i, t in enumerate((
        "Hackathon 4.lüğümüz loga girdi: Bilge ile birlikte, ödül OpenAI'dan <b style=\"color:#191923\">2.500 $ kredi</b>.",
        "Panel yayında: takipçiler, GitHub ve gündem artık kendiliğinden güncelleniyor.",
        "Yorumlar açık: ziyaretçiler sayfada bize yazabiliyor. Build in public!",
        f'Sana küçük bir <a href="{SITE}telegram/" style="color:{BLUE};font-weight:600;text-decoration:none">kurucu ortak testi</a> hazırladım. Dürüst ol.',
    ), 1))
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="color-scheme" content="light only">
<title>Günaydın Sude · Creator Team</title>
</head>
<body style="margin:0;padding:0;background:{PAPER}">
<div style="display:none;max-height:0;overflow:hidden">Sen sınavdayken ofise 49 yeni eşya geldi. Masan seni bekliyor.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{PAPER}">
<tr><td align="center" style="padding:26px 14px 34px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">

<tr><td style="padding:0 4px 22px;border-bottom:1px solid {LINE}">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
    <td><a href="{SITE}" style="text-decoration:none;color:{INK};font:800 21px/31px {FONT};letter-spacing:-0.6px">
      <img src="{BASE}logo.png" width="31" height="31" alt="" style="vertical-align:top;margin-right:9px;border:0">Creator Team</a></td>
    <td align="right" style="font:600 11px/1.4 {MONO};letter-spacing:1.3px;color:#676574">14.12.2026</td>
  </tr></table>
</td></tr>

<tr><td style="padding:30px 4px 22px">
  <p style="margin:0;font:600 11px/1.4 {MONO};letter-spacing:1.3px;text-transform:uppercase;color:#676574">
    <span style="display:inline-block;width:9px;height:9px;border-radius:5px;background:#ed8d26;box-shadow:0 0 0 4px #fff0d9;margin:0 10px 0 4px"></span>Günaydın <span style="color:#b6b7c0">/</span> Ofis raporu</p>
  <h1 style="margin:18px 0 14px;font:750 46px/1.02 {FONT};letter-spacing:-2px;color:{INK}">Günaydın,<br><span style="color:{BLUE}">Sude</span></h1>
  <p style="margin:0;font:18px/1.42 {FONT};letter-spacing:-0.3px;color:#5f606d">Sen sınavdayken ofiste neler oldu: kısa bir rapor.</p>
</td></tr>

<tr><td><img src="{BASE}hero.jpg" width="600" alt="Gün batımında Boğaz: tel çit, şehir ışıkları ve iki çift spor ayakkabı."
  style="display:block;width:100%;max-width:600px;height:auto;border:0;border-radius:28px 28px 0 0"></td></tr>

{card(first=True, inner=kicker("Ofise yeni gelenler")
      + f'<h2 style="margin:0 0 16px;font:750 26px/1.1 {FONT};letter-spacing:-1px;color:{INK}">49 yeni eşya</h2>'
      + f'<div style="font-size:0;line-height:0">{cells}</div>'
      + f'<p style="margin:8px 0 0;font:15px/1.6 {FONT};color:{SOFT}">Siyah-kırmızı Challenger, hata ayıklama ördeği, Lamborghini, '
        f'hamsterlı kitapların ve diğerleri. Masana bir uğra.</p>')}

{card(kicker("Bu hafta")
      + f'<h2 style="margin:0 0 18px;font:750 26px/1.1 {FONT};letter-spacing:-1px;color:{INK}">Neler değişti</h2>'
      + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{steps}</table>')}

{card(kicker("Sıra sende", "#ed8d26")
      + f'<p style="margin:0 0 10px;font:17px/1.5 {FONT};color:{INK}">Sınavın nasıl geçti? Döndüysen kahveni al, masan seni bekliyor. ☕</p>'
      + f'<p style="margin:0 0 22px;font:15px/1.55 {FONT};color:{SOFT}">Bir şey mi eksik ya da bir fikrin mi var? Bu e-postayı yanıtla, okuyan benim.</p>'
      + f'<table role="presentation" cellpadding="0" cellspacing="0"><tr><td style="background:{BLUE};border-radius:12px">'
        f'<a href="{SITE}" style="display:inline-block;padding:15px 22px;font:600 15px/1 {FONT};color:#ffffff;text-decoration:none">Ofise git →</a>'
        f'</td><td style="padding-left:20px"><a href="{SITE}#dash-h" style="font:600 15px/1 {FONT};color:{INK};text-decoration:none">Paneli aç</a></td></tr></table>')}

<tr><td style="padding:10px 4px 24px">
  <p style="margin:0;font:700 16px/1.4 {FONT};color:{INK}">Gleb</p>
  <p style="margin:0;font:13px/18px {FONT};color:#8a8a96">Kurucu ortak, <a href="{LEGACY_BASE}" title="legacy" style="text-decoration:none"><img src="{BASE}sparkle.gif" width="18" height="18" alt="✨"
    style="display:inline-block;vertical-align:-4px;border:0;margin:0 2px 0 1px"></a>Magic team</p>
</td></tr>
<tr><td style="padding:0 4px;border-top:1px solid {LINE}">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:18px"><tr>
    <td style="font:13px/1.4 {FONT};color:#8a8a96">Creator Team · Ofis raporu</td>
    <td align="right" style="font:13px/1.4 {FONT}"><a href="{BASE}" style="color:#8a8a96;text-decoration:none">Tarayıcıda aç</a></td>
  </tr></table>
</td></tr>

</table>
</td></tr>
</table>
</body>
</html>
"""


# plain-text part of the e-mail (sent next to the HTML, e.g. Resend's "text" field)
TEXT = f"""Günaydın Sude,

Sen sınavdayken ofiste neler oldu: kısa bir rapor.

OFİSE YENİ GELENLER: 49 yeni eşya
Siyah-kırmızı Challenger, hata ayıklama ördeği, Lamborghini, hamsterlı kitapların ve diğerleri. Masana bir uğra.

BU HAFTA
1. Hackathon 4.lüğümüz loga girdi: Bilge ile birlikte, ödül OpenAI'dan 2.500 $ kredi.
2. Panel yayında: takipçiler, GitHub ve gündem artık kendiliğinden güncelleniyor.
3. Yorumlar açık: ziyaretçiler sayfada bize yazabiliyor. Build in public!
4. Sana küçük bir kurucu ortak testi hazırladım. Dürüst ol: {SITE}telegram/

Sınavın nasıl geçti? Döndüysen kahveni al, masan seni bekliyor.
Bir şey mi eksik ya da bir fikrin mi var? Bu e-postayı yanıtla, okuyan benim.

Ofise git: {SITE}

Gleb
Kurucu ortak, Magic team

Tarayıcıda aç: {BASE}
"""


# --- the legacy look -------------------------------------------------------
def legacy_bullet(text):
    return (f'<tr><td width="18" valign="top" style="padding:7px 0 0"><div style="width:8px;height:8px;background:{RED}"></div></td>'
            f'<td style="font:15px/1.55 {LEGACY_FONT};color:{DARK};padding:0 0 8px">{text}</td></tr>')


def legacy_label(text):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:26px 0 12px"><tr>'
            f'<td width="16"><div style="width:10px;height:10px;background:{RED}"></div></td>'
            f'<td style="font:700 12px/1 {LEGACY_FONT};letter-spacing:2.5px;color:{DARK}">{text}</td></tr></table>')


def page_legacy(tiles):
    """The first look, kept as it was (only its images and links point to legacy/)."""
    cells = "".join(f'<td style="padding:0 8px 0 0"><img src="{LEGACY_BASE}{n}.png" width="64" height="64" alt="{esc(alt)}" '
                    f'style="display:block;border:2px solid {DARK};border-radius:4px"></td>' for n, alt in tiles)
    news = "".join(legacy_bullet(t) for t in (
        "Hackathon 4.lüğümüz loga girdi: Bilge ile birlikte, ödül OpenAI'dan <b>2.500 $ kredi</b>.",
        "Panel yayında: takipçiler, GitHub ve gündem artık kendiliğinden güncelleniyor.",
        "Yorumlar açık: ziyaretçiler sayfada bize yazabiliyor. Build in public!",
        f'Sana küçük bir <a href="{SITE}telegram/" style="color:{RED};font-weight:700">kurucu ortak testi</a> hazırladım. Dürüst ol.',
    ))
    foot = " &nbsp;·&nbsp; ".join(f'<a href="{SITE}{h}" style="color:#ffffff;text-decoration:none;font-weight:700">{t}</a>'
                                  for t, h in (("Ofis", ""), ("Panel", "#dash-h"), ("Telegram", "telegram/"), ("Yorumlar", "#talk-h")))
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta name="color-scheme" content="light only">
<title>Günaydın Sude · Yaratıcı Ekip</title>
</head>
<body style="margin:0;padding:0;background:#e9e9ee">
<div style="display:none;max-height:0;overflow:hidden">Sen sınavdayken ofise 49 yeni eşya geldi. Masan seni bekliyor.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#e9e9ee">
<tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#ffffff;border-radius:14px;overflow:hidden">
<tr><td style="background:#0f0b16;padding:22px 30px 18px">
  <a href="{SITE}" style="font:900 28px/1 'Arial Black', {LEGACY_FONT};color:{RED};text-decoration:none;letter-spacing:-0.5px">YaratıcıEkip</a>
</td></tr>
<tr><td><img src="{LEGACY_BASE}hero.jpg" width="600" alt="Gün batımında Boğaz: tel çit, şehir ışıkları ve iki çift spor ayakkabı."
  style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>
<tr><td style="padding:30px 34px 8px">
  <span style="display:inline-block;background:{RED};color:#ffffff;font:700 12px/1 {LEGACY_FONT};letter-spacing:2.5px;padding:9px 14px;border-radius:4px">GÜNAYDIN</span>
  <p style="margin:22px 0 0;font:17px/1.5 {LEGACY_FONT};color:{DARK}"><b>Günaydın Sude,</b> <span style="color:{MUTED}">ofiste bugün bunlar var.</span></p>
  {legacy_label("OFİSE YENİ GELENLER")}
  <table role="presentation" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>
  <p style="margin:14px 0 0;font:15px/1.6 {LEGACY_FONT};color:{MUTED}">Sen sınavdayken ofise <b style="color:{DARK}">49 yeni eşya</b> geldi:
  siyah-kırmızı Challenger, hata ayıklama ördeği, Lamborghini, hamsterlı kitapların ve diğerleri. Masana bir uğra.</p>
  {legacy_label("BU HAFTA")}
  <table role="presentation" cellpadding="0" cellspacing="0" width="100%">{news}</table>
  <p style="margin:18px 0 0;font:15px/1.6 {LEGACY_FONT};color:{MUTED}">Sınavın nasıl geçti? Döndüysen kahveni al, masan seni bekliyor. ☕</p>
  <p style="margin:12px 0 0;font:15px/1.6 {LEGACY_FONT};color:{MUTED}">Bir şey mi eksik ya da bir fikrin mi var? Bu e-postayı yanıtla, okuyan benim.</p>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:26px 0 0"><tr>
    <td style="background:{RED};border-radius:6px;box-shadow:0 3px 0 #9c0710">
      <a href="{SITE}" style="display:inline-block;padding:15px 28px;font:700 16px/1 {LEGACY_FONT};color:#ffffff;text-decoration:none">Ofise git ▶</a>
    </td></tr></table>
  <p style="margin:30px 0 2px;font:700 16px/1.4 {LEGACY_FONT};color:{DARK}">Gleb</p>
  <p style="margin:0 0 28px;font:13px/1.4 {LEGACY_FONT};color:#8a8a96">Kurucu ortak, Yaratıcı Ekip</p>
</td></tr>
<tr><td style="background:#0f0b16;border-top:4px solid {RED};padding:18px 34px;font:13px/1.4 {LEGACY_FONT}">{foot}</td></tr>
</table>
<p style="margin:14px 0 0;font:12px/1.4 {LEGACY_FONT};color:#8a8a96">Yaratıcı Ekip · Dahab ve İstanbul arasında bir ofis ·
<a href="{LEGACY_BASE}" style="color:#8a8a96">Tarayıcıda aç</a>
<a href="{BASE}" title="Magic" style="color:#8a8a96;text-decoration:none">&nbsp;✨</a></p>
</td></tr>
</table>
</body>
</html>
"""


if __name__ == "__main__":
    tiles = assets(sys.argv[1])
    (OUT / "index.html").write_text(page(tiles), encoding="utf-8")
    (LEGACY / "index.html").write_text(page_legacy(legacy_assets()), encoding="utf-8")
    (OUT / "index.txt").write_text(TEXT, encoding="utf-8")
    print("wrote", OUT / "index.html", "and", LEGACY / "index.html")
