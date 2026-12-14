"""A morning e-mail to Sude in the style of the Girişimciler Co. digests, with our own picture.

Writes mail/sude-gunaydin/: index.html (the e-mail, also its "view in browser" page) and
its images, served by the site so mail clients can load them over https. E-mail markup:
one 600-px table, inline styles, system fonts, absolute image URLs.

    python3 tools/mail_sude.py /path/to/pixel-sunset.png

The picture is design-assets main projects/pixel-sunset/source/pixel-sunset.png (used whole,
as its README asks). Tiles reuse the chibis (tools/art/chibi.py) and the office sprites.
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

RED, INK, PAPER, MUTED = "#E30A17", "#1c1c22", "#ffffff", "#5f5f6b"
FONT = "Helvetica, Arial, sans-serif"
TILE = 128  # px; shown at 64 for sharp retina screens


def tile(name, img, bg, pixel=True):
    t = Image.new("RGB", (TILE, TILE), bg)
    w, h = img.size
    k = min(104 / w, 104 / h)
    img = img.resize((max(1, round(w * k)), max(1, round(h * k))), Image.NEAREST if pixel and k >= 1 else Image.LANCZOS)
    t.paste(img, ((TILE - img.width) // 2, TILE - img.height - 6 if pixel else (TILE - img.height) // 2), img)
    t.save(OUT / f"{name}.png", optimize=True)
    return name


def head(fig):
    """Head and shoulders of a 44x64 chibi, square."""
    return fig.crop((0, 0, 44, 44))


def assets(picture):
    OUT.mkdir(parents=True, exist_ok=True)
    hero = Image.open(picture).convert("RGB")
    hero.save(OUT / "hero.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    objs = ROOT / "tools" / "art" / "sprites" / "objects"
    sprite = lambda n: Image.open(objs / f"{n}.png").convert("RGBA")
    return [
        (tile("gleb", head(chibi.gleb()), "#f3a35c"), "Gleb"),
        (tile("sude", head(chibi.sude()), "#6a4c9c"), "Sude"),
        (tile("challenger", sprite("challenger"), "#2a1f33", pixel=False), "Challenger"),
        (tile("duck", sprite("duck"), RED, pixel=False), "Ördek"),
        (tile("bookstack", sprite("bookstack"), "#f2e8d8", pixel=False), "Kitaplar"),
        (tile("lambo", sprite("lambo"), "#2a1f33", pixel=False), "Lamborghini"),
    ]


def esc(s):
    return html.escape(s, quote=True)


def bullet(text):
    return (f'<tr><td width="18" valign="top" style="padding:7px 0 0"><div style="width:8px;height:8px;background:{RED}"></div></td>'
            f'<td style="font:15px/1.55 {FONT};color:{INK};padding:0 0 8px">{text}</td></tr>')


def label(text):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:26px 0 12px"><tr>'
            f'<td width="16"><div style="width:10px;height:10px;background:{RED}"></div></td>'
            f'<td style="font:700 12px/1 {FONT};letter-spacing:2.5px;color:{INK}">{text}</td></tr></table>')


def page(tiles):
    cells = "".join(f'<td style="padding:0 8px 0 0"><img src="{BASE}{n}.png" width="64" height="64" alt="{esc(alt)}" '
                    f'style="display:block;border:2px solid {INK};border-radius:4px"></td>' for n, alt in tiles)
    news = "".join(bullet(t) for t in (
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
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:{PAPER};border-radius:14px;overflow:hidden">
<tr><td style="background:#0f0b16;padding:22px 30px 18px">
  <a href="{SITE}" style="font:900 28px/1 'Arial Black', {FONT};color:{RED};text-decoration:none;letter-spacing:-0.5px">YaratıcıEkip</a>
</td></tr>
<tr><td><img src="{BASE}hero.jpg" width="600" alt="Gün batımında Boğaz: tel çit, şehir ışıkları ve iki çift spor ayakkabı."
  style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>
<tr><td style="padding:30px 34px 8px">
  <span style="display:inline-block;background:{RED};color:#ffffff;font:700 12px/1 {FONT};letter-spacing:2.5px;padding:9px 14px;border-radius:4px">GÜNAYDIN</span>
  <p style="margin:22px 0 0;font:17px/1.5 {FONT};color:{INK}"><b>Günaydın Sude,</b> <span style="color:{MUTED}">ofiste bugün bunlar var.</span></p>
  {label("OFİSE YENİ GELENLER")}
  <table role="presentation" cellpadding="0" cellspacing="0"><tr>{cells}</tr></table>
  <p style="margin:14px 0 0;font:15px/1.6 {FONT};color:{MUTED}">Sen sınavdayken ofise <b style="color:{INK}">49 yeni eşya</b> geldi:
  siyah-kırmızı Challenger, hata ayıklama ördeği, Lamborghini, hamsterlı kitapların ve diğerleri. Masana bir uğra.</p>
  {label("BU HAFTA")}
  <table role="presentation" cellpadding="0" cellspacing="0" width="100%">{news}</table>
  <p style="margin:18px 0 0;font:15px/1.6 {FONT};color:{MUTED}">Sınavın nasıl geçti? Döndüysen kahveni al, masan seni bekliyor. ☕</p>
  <p style="margin:12px 0 0;font:15px/1.6 {FONT};color:{MUTED}">Bir şey mi eksik ya da bir fikrin mi var? Bu e-postayı yanıtla, okuyan benim.</p>
  <table role="presentation" cellpadding="0" cellspacing="0" style="margin:26px 0 0"><tr>
    <td style="background:{RED};border-radius:6px;box-shadow:0 3px 0 #9c0710">
      <a href="{SITE}" style="display:inline-block;padding:15px 28px;font:700 16px/1 {FONT};color:#ffffff;text-decoration:none">Ofise git ▶</a>
    </td></tr></table>
  <p style="margin:30px 0 2px;font:700 16px/1.4 {FONT};color:{INK}">Gleb</p>
  <p style="margin:0 0 28px;font:13px/1.4 {FONT};color:#8a8a96">Kurucu ortak, Yaratıcı Ekip</p>
</td></tr>
<tr><td style="background:#0f0b16;border-top:4px solid {RED};padding:18px 34px;font:13px/1.4 {FONT}">{foot}</td></tr>
</table>
<p style="margin:14px 0 0;font:12px/1.4 {FONT};color:#8a8a96">Yaratıcı Ekip · Dahab ve İstanbul arasında bir ofis ·
<a href="{BASE}" style="color:#8a8a96">Tarayıcıda aç</a></p>
</td></tr>
</table>
</body>
</html>
"""


if __name__ == "__main__":
    tiles = assets(sys.argv[1])
    (OUT / "index.html").write_text(page(tiles), encoding="utf-8")
    print("wrote", OUT / "index.html")
