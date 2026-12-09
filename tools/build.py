"""Build the static countdown page (TR at /, EN at /en/).

    python3 tools/build.py

Writes index.html, en/index.html and stamps asset URLs with a content hash
so browsers (iPhone Safari included) never keep a stale CSS/JS.
"""
import hashlib
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import pixelscene  # noqa: E402

LAUNCH_UTC = "Date.UTC(2026, 11, 31, 21, 0, 0)"  # 1 Jan 2027 00:00, Istanbul

LINKS = {
    "project_linkedin": "",  # not public yet -> shown as "soon"
    "project_instagram": "https://www.instagram.com/zhigulingo.zgo.design/",
    "sude_linkedin": "https://www.linkedin.com/in/sudenazsarimese",
    "sude_instagram": "https://www.instagram.com/itssudesarimese/",
}

# Copy is taken verbatim from the current public V2.
T = {
    "tr": dict(
        html_lang="tr", title="Yaratıcı Ekip | Yaratıcılar için AI içerik ekibi",
        desc="Yaratıcılar için AI içerik ekibi. Lansmana kalan süre: 01.01.2027.",
        logo=["Yaratıcı", "Ekip"], other="EN", other_label="English", other_href="en/",
        ask="Bize sor", kick="LANSMAN · 01.01.2027",
        h1=[("Yaratıcılar için ", False), ("AI içerik ekibi.", True), (" Planla, yaz, çek, ", False), ("paylaş.", True)],
        hook="Sıradakini merak mı ediyorsun?", hook2="Bizi takip et",
        proj="PROJE", soon="YAKINDA",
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
        h1=[("An ", False), ("AI content team", True), (" for creators. Plan, write, shoot, ", False), ("share.", True)],
        hook="Want to know what is next?", hook2="Follow us",
        proj="PROJECT", soon="SOON",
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


def esc(s):
    return html.escape(s, quote=True)


def stamp(rel):
    data = (ROOT / rel).read_bytes()
    return f"{rel}?v={hashlib.sha256(data).hexdigest()[:10]}"


def social(t):
    items = [
        (f'{t["proj"]} LINKEDIN', LINKS["project_linkedin"], ICON_IN),
        (f'{t["proj"]} INSTAGRAM', LINKS["project_instagram"], ICON_IG),
        ("SUDE LINKEDIN", LINKS["sude_linkedin"], ICON_IN),
        ("SUDE INSTAGRAM", LINKS["sude_instagram"], ICON_IG),
    ]
    out = []
    for label, href, icon in items:
        if href:
            out.append(f'<li><a class="soc" href="{href}" target="_blank" rel="noopener noreferrer">{icon}<span>{label}</span></a></li>')
        else:
            out.append(f'<li><span class="soc is-soon" aria-disabled="true">{icon}<span>{label}</span><em>{t["soon"]}</em></span></li>')
    return "".join(out)


def page(lang, css_url, js_url, img):
    t = T[lang]
    p = t["prefix"]
    h1 = "".join(f"<em>{esc(x)}</em>" if em else esc(x) for x, em in t["h1"])
    chat = CHAT[lang]
    desktop = pixelscene.svg("d", lang, pixelscene.DESKTOP, p + img["d"])
    mobile = pixelscene.svg("m", lang, pixelscene.MOBILE, p + img["m"])
    cfg = json.dumps({"units": t["units"], "timer": t["timer"], "chat": CHAT}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(t['title'])}</title>
<meta name="description" content="{esc(t['desc'])}">
<meta name="theme-color" content="#0a0908">
<link rel="alternate" hreflang="tr" href="{p}./">
<link rel="alternate" hreflang="en" href="{p}en/">
<link rel="preload" href="{p}assets/fonts/pixelify-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p}{img['d']}" as="image" media="(min-width: 700px)">
<link rel="preload" href="{p}{img['m']}" as="image" media="(max-width: 699.98px)">
<link rel="stylesheet" href="{p}{css_url}">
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
    {desktop}
    {mobile}
    <figcaption class="sr-only"><span role="timer" aria-live="off" data-timer-text>{esc(t['timer'])}</span></figcaption>
  </figure>
  <div class="follow">
    <p class="hook">{esc(t['hook'])} <em>{esc(t['hook2'])}</em></p>
    <ul class="socials">{social(t)}</ul>
  </div>
</main>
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
<script>window.__YE=Object.assign({{launch:{LAUNCH_UTC}}},{cfg});</script>
<script src="{p}{js_url}" defer></script>
</body>
</html>
"""


def main():
    css_url = stamp("assets/site.css")
    js_url = stamp("assets/site.js")
    pixelscene.render_png(pixelscene.DESKTOP, ROOT / "assets/scene-desktop.png")
    pixelscene.render_png(pixelscene.MOBILE, ROOT / "assets/scene-mobile.png")
    img = {"d": stamp("assets/scene-desktop.png"), "m": stamp("assets/scene-mobile.png")}
    (ROOT / "index.html").write_text(page("tr", css_url, js_url, img), encoding="utf-8")
    (ROOT / "en").mkdir(exist_ok=True)
    (ROOT / "en" / "index.html").write_text(page("en", css_url, js_url, img), encoding="utf-8")
    print("built", css_url, js_url)


if __name__ == "__main__":
    main()
