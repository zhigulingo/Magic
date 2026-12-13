"""Build the static countdown page (TR at /, EN at /en/).

    npm install          # once: esbuild, html-minifier-terser (pinned in package.json)
    python3 tools/build.py

Sources live in src/ (scripts, styles, fonts, images); everything served lives in
the repository root: index.html, en/, 404.html, robots.txt, sitemap.xml and assets/.
assets/ is fully generated: JS is bundled from ES modules, CSS and HTML are
minified, and every asset name carries a content hash, so caches never go stale.
"""
import base64
import hashlib
import html
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import office  # noqa: E402
sys.path.insert(0, str(ROOT / "tools" / "art"))
import sparkle  # noqa: E402

LAUNCH_MS = 1798750800000  # 1 Jan 2027 00:00 Istanbul (UTC+3) = 31 Dec 2026 21:00 UTC
ASSETS = ROOT / "assets"
SRC = ROOT / "src"
BIN = ROOT / "node_modules" / ".bin"
SITE_URL = "https://" + (ROOT / "CNAME").read_text().strip() + "/"

# Content-Security-Policy, delivered as a <meta> tag (GitHub Pages cannot set headers):
# only our own scripts, styles, fonts, images and data; no plugins, no framing of forms,
# no <base> hijacking. Inline style attributes are allowed: the scene overlay positions
# its labels with CSS custom properties (style="--x:…;--y:…").
CSP = "; ".join([
    "default-src 'none'",
    "script-src 'self'",
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "manifest-src 'self'",
    "base-uri 'none'",
    "form-action 'none'",
    "object-src 'none'",
    "upgrade-insecure-requests",
])

# Public comments (giscus: GitHub Discussions of this repo, rendered in an iframe from giscus.app).
# The section and the extra CSP sources appear only once the giscus app is installed on the repo
# and category_id is filled in (giscus.app shows it, or /api/discussions/categories?repo=...).
GISCUS = {
    "repo": "zhigulingo/Magic",
    "repo_id": "R_kgDOWNPK6w",
    "category": "Announcements",
    "category_id": "DIC_kwDOWNPK684DNX05",
}
CSP_BASE = CSP                                       # pages without comments
if GISCUS["category_id"]:
    CSP = CSP.replace("script-src 'self'", "script-src 'self' https://giscus.app") + "; frame-src https://giscus.app"

LINKS = {
    "project_linkedin": "",  # not public yet -> shown as "soon"
    "project_instagram": "https://www.instagram.com/zhigulingo.zgo.design/",
    "sude_linkedin": "https://www.linkedin.com/in/sudenazsarimese",
    "sude_instagram": "https://www.instagram.com/itssudesarimese/",
}
# Follower counts shown on the buttons (owner-provided, 2026-12-13). Leave a key out to show none.
METRICS = {
    "sude_linkedin": "448",
    "sude_instagram": "30K+",
}

# Copy is taken verbatim from the current public V2.
T = {
    "tr": dict(
        html_lang="tr", title="Yaratıcı Ekip | Yaratıcılar için AI içerik ekibi",
        desc="Yaratıcılar için AI içerik ekibi. Lansmana kalan süre: 01.01.2027.",
        logo=["Yaratıcı", "Ekip"], other="EN", other_label="English", other_href="en/",
        ask="Bize sor", kick="LANSMAN · 01.01.2027",
        h1=[("İnşa ediyoruz… ", None), ("✨", "sparkle"), ("Magic?", "em")],
        hook="Sıradakini merak mı ediyorsun?", hook2="Bizi takip et",
        proj="PROJE", soon="YAKINDA", followers="takipçi",
        talk="Yorumlar", talk_kick="BUILD IN PUBLIC",
        talk_lead="Ofisi birlikte kuruyoruz. Fikrini, sorunu ya da bir selamı bırak, okuyoruz ve cevaplıyoruz.",
        units=["gün", "saat", "dakika", "saniye"],
        timer="1 Ocak 2027'ye geri sayım",
        live="1 Ocak 2027 geldi. Platform yayında.",
        foot="9 Aralık 2026'da hazırlandı. Şimdilik hiçbir şey satmıyor, hiçbir şey bağlamıyoruz.",
        skip="İçeriğe geç",
        prefix="",
    ),
    "en": dict(
        html_lang="en", title="Creator Team | An AI content team for creators",
        desc="An AI content team for creators. Time to launch: 01.01.2027.",
        logo=["Creator", "Team"], other="TR", other_label="Türkçe", other_href="../",
        ask="Ask us", kick="LAUNCH · 01.01.2027",
        h1=[("We are building… ", None), ("✨", "sparkle"), ("Magic?", "em")],
        hook="Want to know what is next?", hook2="Follow us",
        proj="PROJECT", soon="SOON", followers="followers",
        talk="Comments", talk_kick="BUILD IN PUBLIC",
        talk_lead="We are building the office in the open. Leave an idea, a question or just a hello; we read and reply.",
        units=["days", "hours", "minutes", "seconds"],
        timer="Countdown to 1 January 2027",
        live="1 January 2027 is here. The platform is live.",
        foot="Prepared on 9 December 2026. We are not selling anything yet, and not connecting anything yet.",
        skip="Skip to content",
        prefix="../",
    ),
}

CHAT = {
    "tr": dict(title="Bize sor", status="Yapay zekâ asistanı yakında burada.",
               body="Henüz bağlı bir asistan yok, bu yüzden sana cevap uyduramayız. Bağlandığında soruların burada cevaplanacak.",
               input="Asistan bağlanınca burası açılacak", contact="Kurucuya yaz",
               contactSoon="İletişim bağlantısı yakında eklenecek.", close="Kapat"),
    "en": dict(title="Ask us", status="The AI assistant is coming soon.",
               body="No assistant is connected yet, so we will not make up answers. Once it is connected, your questions will be answered here.",
               input="This field opens once the assistant is connected", contact="Write to a founder",
               contactSoon="The contact link will be added soon.", close="Close"),
    "ru": dict(title="Спросить", status="AI-ассистент скоро будет здесь.",
               body="Ассистент пока не подключён, поэтому мы не придумываем ответы. Когда он подключится, ответы на вопросы появятся здесь.",
               input="Поле откроется, когда подключим ассистента", contact="Написать основателю",
               contactSoon="Контактная ссылка скоро появится.", close="Закрыть"),
}

ICON_IN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h14v14H1z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 7h2v5H4zM4 4h2v2H4zM8 7h2v1h1V7h2v5h-2V9h-1v3H8z" fill="currentColor"/></svg>'
ICON_IG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h14v14H1z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M5 5h6v6H5z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M11 3h2v2h-2z" fill="currentColor"/></svg>'
ICON_CHAT = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 2h14v9H7l-3 3v-3H1z" fill="currentColor"/><path d="M4 6h2v2H4zM7 6h2v2H7zM10 6h2v2h-2z" fill="#E30A17"/></svg>'


# headline parts: plain text, the red accent word, and the animated 8-bit ✨ (tools/art/sparkle.py)
HEADLINE_PART = {
    None: lambda x: esc(x),
    "em": lambda x: f"<em>{esc(x)}</em>",
    "sparkle": lambda x: '<span class="sparkle" aria-hidden="true"></span>',
}


def esc(s):
    return html.escape(s, quote=True)


def social(t):
    items = [
        (f'{t["proj"]} LINKEDIN', "project_linkedin", ICON_IN),
        (f'{t["proj"]} INSTAGRAM', "project_instagram", ICON_IG),
        ("SUDE LINKEDIN", "sude_linkedin", ICON_IN),
        ("SUDE INSTAGRAM", "sude_instagram", ICON_IG),
    ]
    out = []
    for label, key, icon in items:
        href = LINKS[key]
        n = METRICS.get(key)
        count = f'<em class="soc-n">{esc(n)}<small>{esc(t["followers"])}</small></em>' if n else ""
        if href:
            out.append(f'<li><a class="soc" href="{href}" target="_blank" rel="noopener noreferrer">{icon}<span>{label}</span>{count}</a></li>')
        else:
            out.append(f'<li><span class="soc is-soon" aria-disabled="true">{icon}<span>{label}</span><em>{t["soon"]}</em></span></li>')
    return "".join(out)


def talk(lang, t):
    """Public comments under the office, via giscus (see GISCUS); nothing until it is configured."""
    if not GISCUS["category_id"]:
        return ""
    g = GISCUS
    attrs = {
        "src": "https://giscus.app/client.js", "data-repo": g["repo"], "data-repo-id": g["repo_id"],
        "data-category": g["category"], "data-category-id": g["category_id"], "data-mapping": "specific",
        "data-term": "Yaratıcı Ekip · build in public", "data-strict": "1", "data-reactions-enabled": "1",
        "data-emit-metadata": "0", "data-input-position": "top", "data-theme": "transparent_dark",
        "data-lang": lang, "data-loading": "lazy", "crossorigin": "anonymous",
    }
    script = "<script " + " ".join(f'{k}="{esc(v)}"' for k, v in attrs.items()) + " async></script>"
    return (f'<section class="talk" aria-labelledby="talk-h"><p class="kick">{esc(t["talk_kick"])}</p>'
            f'<h2 id="talk-h">{esc(t["talk"])}</h2><p class="talk-lead">{esc(t["talk_lead"])}</p>'
            f'<div class="talk-thread">{script}</div></section>')


def page(lang, a, data):
    """One language version of the page. `a` maps logical asset names to hashed URLs."""
    t = T[lang]
    p = t["prefix"]
    url = SITE_URL + ("en/" if lang == "en" else "")
    h1 = "".join(HEADLINE_PART[kind](x) for x, kind in t["h1"])
    chat = CHAT[lang]
    scene = office.scene(lang, p + a["office.webp"])
    cfg = json.dumps({"launch": LAUNCH_MS, "units": t["units"], "timer": t["timer"], "chat": CHAT, "base": p,
                      "office": data}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['desc'])}">
<meta name="theme-color" content="#0a0908">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="tr" href="{SITE_URL}">
<link rel="alternate" hreflang="en" href="{SITE_URL}en/">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}">
<link rel="icon" type="image/png" sizes="48x48" href="{p}{a['favicon.png']}">
<link rel="apple-touch-icon" href="{p}{a['apple-touch-icon.png']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(' '.join(t['logo']))}">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}{a['og.jpg']}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{'tr_TR' if lang == 'tr' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{p}{a['pixelify-700.woff2']}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p}{a['office.webp']}" as="image" type="image/webp">
<link rel="stylesheet" href="{p}{a['site.css']}">
<script src="{p}{a['app.js']}" defer></script>
</head>
<body>
<a class="skip" href="#main">{esc(t['skip'])}</a>
<header class="top">
  <a class="logo" href="./" aria-label="{esc(' '.join(t['logo']))}"><span>{esc(t['logo'][0])}</span><span>{esc(t['logo'][1])}</span></a>
  <nav class="top-actions">
    <a class="lang" href="{t['other_href']}" hreflang="{t['other'].lower()}" lang="{t['other'].lower()}" aria-label="{esc(t['other_label'])}">{t['other']}</a>
    <button class="ask" type="button" data-open-chat aria-haspopup="dialog" aria-label="{esc(t['ask'])}">{ICON_CHAT}</button>
  </nav>
</header>
<main id="main" class="hero">
  <div class="copy">
    <p class="kick">{esc(t['kick'])}</p>
    <h1>{h1}<span class="caret" aria-hidden="true"></span></h1>
    <p class="live" hidden>{esc(t['live'])}</p>
  </div>
  <figure class="stage">
    {scene}
    {office.feed(lang, data)}
    <figcaption class="sr-only"><span role="timer" aria-live="off" data-timer-text>{esc(t['timer'])}</span></figcaption>
  </figure>
  <div class="follow">
    <p class="hook">{esc(t['hook'])} <em>{esc(t['hook2'])}</em></p>
    <ul class="socials">{social(t)}</ul>
  </div>
</main>
{talk(lang, t)}
<footer class="foot"><p>{esc(t['foot'])}</p></footer>
<dialog class="chat" aria-labelledby="chat-title">
  <div class="chat-box">
    <div class="chat-head">
      <span class="chat-dot" aria-hidden="true"></span>
      <b id="chat-title" data-chat="title">{esc(chat['title'])}</b>
      <span class="chat-lang" role="group" aria-label="Dil / Language / Язык">
        <button type="button" data-chat-lang="tr" aria-pressed="{str(lang == 'tr').lower()}">TR</button><button type="button" data-chat-lang="en" aria-pressed="{str(lang == 'en').lower()}">EN</button><button type="button" data-chat-lang="ru" aria-pressed="false">RU</button>
      </span>
      <button type="button" class="chat-x" data-close-chat><span class="sr-only" data-chat="close">{esc(chat['close'])}</span><span aria-hidden="true">×</span></button>
    </div>
    <p class="chat-status" data-chat="status">{esc(chat['status'])}</p>
    <p class="chat-body" data-chat="body">{esc(chat['body'])}</p>
    <input class="chat-input" type="text" disabled data-chat-ph="input" placeholder="{esc(chat['input'])}" aria-label="{esc(chat['input'])}">
    <div class="chat-foot">
      <button type="button" class="chat-contact" disabled aria-describedby="chat-soon" data-chat="contact">{esc(chat['contact'])}</button>
      <small id="chat-soon" data-chat="contactSoon">{esc(chat['contactSoon'])}</small>
    </div>
  </div>
</dialog>
<script type="application/json" id="app-config">{cfg}</script>
</body>
</html>
"""


def not_found(a):
    """A small 404 in the page's own style (TR + EN), served by GitHub Pages for unknown paths."""
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="noindex">
<title>404 · Yaratıcı Ekip</title>
<link rel="icon" type="image/png" sizes="48x48" href="/{a['favicon.png']}">
<link rel="stylesheet" href="/{a['site.css']}">
</head>
<body>
<main class="hero notfound">
  <div class="copy">
    <p class="kick">404</p>
    <h1>Bu sayfa yok. <em>This page does not exist.</em></h1>
    <p class="hook"><a href="/">← Ana sayfa</a> · <a href="/en/">Home page →</a></p>
  </div>
</main>
</body>
</html>
"""


# --- assets -------------------------------------------------------------------
def woff2_to_ttf(path):
    """PIL reads TrueType, not WOFF2: decompress in memory."""
    font = TTFont(path)
    font.flavor = None
    buf = io.BytesIO()
    font.save(buf)
    buf.seek(0)
    return buf



def hashed(path, data):
    """Write `data` as assets/<stem>.<hash><suffix> and return the site-relative URL."""
    digest = base64.b32encode(hashlib.sha256(data).digest()).decode()[:8]   # same style as esbuild
    out = ASSETS / f"{path.stem}.{digest}{path.suffix}"
    out.write_bytes(data)
    return f"assets/{out.name}"


ENTRIES = {
    "src/scripts/main.js": "app.js", "src/styles/site.css": "site.css",
    "src/scripts/telegram/main.js": "telegram.js", "src/scripts/telegram/boot.js": "telegram-boot.js",
    "src/styles/telegram.css": "telegram.css",
}


def bundle():
    """Bundle and minify JS (ES modules -> one file) and CSS with esbuild; fonts and
    images referenced from CSS are copied with hashed names. Returns logical -> URL."""
    meta = ASSETS / ".meta.json"
    subprocess.run([
        str(BIN / "esbuild"), "app=src/scripts/main.js", "site=src/styles/site.css",
        "telegram=src/scripts/telegram/main.js", "telegram-boot=src/scripts/telegram/boot.js",
        "telegram=src/styles/telegram.css",
        "--bundle", "--minify", "--legal-comments=none", "--target=es2019,safari13",
        "--outdir=assets", "--entry-names=[name].[hash]", "--asset-names=[name].[hash]",
        "--loader:.woff2=file", "--loader:.png=file", f"--metafile={meta}", "--log-level=warning",
    ], cwd=ROOT, check=True)
    outputs = json.loads(meta.read_text())["outputs"]
    meta.unlink()
    urls = {}
    for out, info in outputs.items():
        name = pathlib.Path(out).name
        if info.get("entryPoint"):
            urls[ENTRIES[info["entryPoint"]]] = out
        else:
            stem = name.split(".")[0]
            urls[f"{stem}{pathlib.Path(name).suffix}"] = out
    return urls


def images(urls):
    """Scene image, favicon, touch icon and the social share card, all hashed."""
    scene = SRC / "images" / "office.webp"
    urls["office.webp"] = hashed(scene, scene.read_bytes())
    art = Image.open(scene).convert("RGB")
    S = art.width // 320  # output pixels per scene pixel

    def png(img, name):
        tmp = ASSETS / name
        img.save(tmp, "PNG", optimize=True)
        data = tmp.read_bytes()
        tmp.unlink()
        return hashed(pathlib.Path(name), data)

    # favicon and touch icon: the rest frame of the 8-bit ✨ (the page animates the tab icon itself)
    rest = sparkle.frame(sparkle.STATIC_FRAME)
    urls["favicon.png"] = png(rest.resize((48, 48), Image.NEAREST), "favicon.png")
    touch = Image.new("RGBA", (180, 180), (10, 9, 8, 255))
    touch.alpha_composite(rest.resize((168, 168), Image.NEAREST), (6, 6))
    urls["apple-touch-icon.png"] = png(touch.convert("RGB"), "apple-touch-icon.png")
    # share card 1200x630: the whole split scene with the launch date on the flip clock
    meta = json.loads((SRC / "images" / "office.json").read_text(encoding="utf-8"))
    draw = ImageDraw.Draw(art)
    digits = ImageFont.truetype(woff2_to_ttf(SRC / "fonts" / "pixelify-700.woff2"), 10 * S)
    for (x0, y0, x1, y1), text in zip(meta["cards"], ("01", "01", "20", "27")):
        draw.text(((x0 + x1) / 2 * S, (y0 + y1) / 2 * S), text, font=digits, fill=(255, 243, 220), anchor="mm")
    card = Image.new("RGB", (1200, 630), (10, 9, 8))
    w = 1008
    card.paste(art.resize((w, w * art.height // art.width), Image.LANCZOS), ((1200 - w) // 2, 0))
    buf = io.BytesIO()
    card.save(buf, "JPEG", quality=86, optimize=True, progressive=True)
    urls["og.jpg"] = hashed(pathlib.Path("og.jpg"), buf.getvalue())
    return urls


def telegram(a):
    """/telegram/: the Creator Team Telegram preview with its joke entry gate (ru/en/tr).

    An internal, unlisted review page (noindex, not in the sitemap). The template
    src/telegram/index.html names files as {{name}}; they are served from assets/ with
    hashed names, the page's own script and styles come from the esbuild bundle above."""
    for f in sorted((SRC / "telegram" / "media").iterdir()):
        a[f.name] = hashed(f, f.read_bytes())
    csp = CSP_BASE.replace("img-src 'self' data:", "img-src 'self' data:; media-src 'self'")
    values = {"csp": csp, "page-url": SITE_URL + "telegram/"}

    def fill(m):
        key = m.group(1)
        if key in values:
            return values[key]
        if key.startswith("abs:"):
            return SITE_URL + a[key[4:]]
        return "/" + a[key]

    return re.sub(r"\{\{([^}]+)\}\}", fill, (SRC / "telegram" / "index.html").read_text(encoding="utf-8"))


def minify_html(text):
    return subprocess.run([
        str(BIN / "html-minifier-terser"), "--collapse-whitespace",
        "--remove-comments", "--collapse-boolean-attributes", "--remove-redundant-attributes",
        "--remove-script-type-attributes", "--use-short-doctype",
    ], input=text, capture_output=True, text=True, check=True).stdout


def write(rel, text, minify=True):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(minify_html(text) if minify else text, encoding="utf-8")


def main():
    if not (BIN / "esbuild").exists():
        sys.exit("Run `npm install` first (esbuild, html-minifier-terser).")
    shutil.rmtree(ASSETS, ignore_errors=True)
    ASSETS.mkdir()
    a = images(bundle())
    data = office.load()
    write("index.html", page("tr", a, data))
    write("en/index.html", page("en", a, data))
    write("404.html", not_found(a))
    write("telegram/index.html", telegram(a))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", minify=False)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(f'  <url><loc>{SITE_URL}{path}</loc>'
                    f'<xhtml:link rel="alternate" hreflang="tr" href="{SITE_URL}"/>'
                    f'<xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}en/"/></url>\n' for path in ("", "en/"))
          + "</urlset>\n", minify=False)
    for name in sorted(a):
        print(f"{name:24} {a[name]}")


if __name__ == "__main__":
    main()
