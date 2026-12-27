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
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import karne  # noqa: E402
import week
import newyear  # noqa: E402
import office  # noqa: E402
import dashboard  # noqa: E402

LAUNCH_MS = 1798750800000  # 1 Jan 2027 00:00 Istanbul (UTC+3) = 31 Dec 2026 21:00 UTC
ASSETS = ROOT / "assets"
SRC = ROOT / "src"
BIN = ROOT / "node_modules" / ".bin"
SITE_URL = "https://" + (ROOT / "CNAME").read_text().strip() + "/"

# Content-Security-Policy, delivered as a <meta> tag (GitHub Pages cannot set headers):
# only our own scripts, styles, fonts and images; comments API is the only external data host,
# no plugins, no framing of forms,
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

# "Are you a content creator???": the sandwich board in the office opens an e-mail signup form that
# posts to Romeo's endpoint on the comments server (double opt-in there; the site stores nothing).
# The board is clickable whenever Graphic Magic's sprite is in the scene (objects/sign.png); until the
# endpoint answers ("live") it opens a short "the list opens soon" note that points to the comments.
SIGNUP = {"api": "https://comments.zgo.design/subscribe", "live": True,   # Romeo's endpoint is live (Magic #6)
          # GET -> {"total": N} confirmed addresses; the form shows it from count_min on, nothing before that or without an answer
          "count": "https://comments.zgo.design/subscribe/stats", "count_min": 20}
CSP_BASE = CSP                                       # /telegram/ does not call the comments API
# Comments: the GirCo API, plus commenters' public GitHub profiles (api.github.com) and avatars.
CSP = (CSP.replace("connect-src 'self'", "connect-src 'self' https://comments.zgo.design https://api.github.com")
       .replace("img-src 'self' data:", "img-src 'self' data: https://avatars.githubusercontent.com"))

# Copy is taken verbatim from the current public V2.
T = {
    "tr": dict(
        html_lang="tr", title="Karne | Gleb ve Sude'nin founders dashboard'u",
        desc="İki kurucunun ortak dashboard'u: takipçiler, gönderiler, başarılar ve Magic'in yapımı, her gün güncel.",
        logo=["Karne", "Founders Dashboard"], other="EN", other_label="English", other_href="en/",
        ask="Bize sor", kick="LANSMAN · 01.01.2027", kick_live="KARNE YAYINDA",
        h1=[("İnşa ediyoruz… ", None), ("✨", "sparkle"), ("Magic?", "em")],
        h1_alt=("Hedefimiz… ", "Büyük rakamlar"),
        hook="Sıradakini merak mı ediyorsun?", hook2="Bizi takip et",
        soon="YAKINDA", followers="takipçi", follow_cta="takip et →",
        total_note="Her hesabın bilinen son değerlerinin toplamı",
        att_wait="ilk veri Instinct'ten bekleniyor",
        talk="Yorumlar", talk_kick="BUILD IN PUBLIC",
        talk_lead="Ofisi birlikte kuruyoruz. Fikrini, sorunu ya da bir selamı bırak, okuyoruz ve cevaplıyoruz.",
        live_sub="Ofisten haberler ve yorumların, tek akışta",
        units=["gün", "saat", "dakika", "saniye"],
        timer="1 Ocak 2027'ye geri sayım", timer_live="Karne yayında",
        live="1 Ocak 2027 geldi. Karne yayında.",
        foot="Karne: okul karnesi gibi, ama kurucular için. Rakamlar herkese açık hesaplarımızdan, her gün güncelleniyor.",
        skip="İçeriğe geç",
        cover_alt="Karne: Gleb ve Sude ortak masada; solda Dahab'da gün batımı, sağda gece İstanbul.",
        prefix="",
    ),
    "en": dict(
        html_lang="en", title="Karne | Gleb and Sude's founders dashboard",
        desc="Two founders, one dashboard: followers, posts, achievements and the making of Magic, updated daily.",
        logo=["Karne", "Founders Dashboard"], other="TR", other_label="Türkçe", other_href="../",
        ask="Ask us", kick="LAUNCH · 01.01.2027", kick_live="KARNE IS LIVE",
        h1=[("We are building… ", None), ("✨", "sparkle"), ("Magic?", "em")],
        h1_alt=("We are making… ", "Big numbers"),
        hook="Want to know what is next?", hook2="Follow us",
        soon="SOON", followers="followers", follow_cta="follow →",
        total_note="Sum of each account's last known value",
        att_wait="first count expected from Instinct",
        talk="Comments", talk_kick="BUILD IN PUBLIC",
        talk_lead="We are building the office in the open. Leave an idea, a question or just a hello; we read and reply.",
        live_sub="News from the office and your comments, in one stream",
        units=["days", "hours", "minutes", "seconds"],
        timer="Countdown to 1 January 2027", timer_live="Karne has been live for",
        live="1 January 2027 is here. Karne is live.",
        foot="Karne is a dashboard for founders: numbers from our public accounts, updated daily.",
        skip="Skip to content",
        cover_alt="Karne: Gleb and Sude at their shared desk, the Dahab sunset on the left, Istanbul at night on the right.",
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
    None: lambda x: f'<span class="h1-lead">{esc(x)}</span>',
    "em": lambda x: f'<em class="h1-em">{esc(x)}</em>',
    "sparkle": lambda x: '<span class="sparkle" aria-hidden="true"></span>',
}


def esc(s):
    return html.escape(s, quote=True)


ICON_GH = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 1h14v14H1z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 5 3 8l3 3M10 5l3 3-3 3" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
ICONS = {"linkedin": ICON_IN, "instagram": ICON_IG, "github": ICON_GH}


def follow_grid(lang, t, data):
    """One grid beside the office: every account of the team as a card that links to it and carries
    its latest number, change over 7 days and sparkline (data/team.json, data/metrics.json), then the
    project's own numbers (commits, plan, roadmap)."""
    series = {s.get("account", s["id"]): s for s in dashboard.load("metrics").get("series", [])}
    out = []
    total, cfg = dashboard.total_points(), dashboard.load("team").get("followers_total") or {}
    if total:                                    # the founders' combined followers lead the grid
        last = total[-1]
        att = series.get("post_engagement") or {}
        apts = att.get("points") or []
        # right half: attention (reactions + comments on the founders' posts), next to the followers
        if att:
            alast = apts[-1] if apts else None
            attention = (f'<div class="total-half total-att"><span class="dash-label">{esc(att["label"][lang])}</span>'
                         f'<span class="acct-num"><b class="dash-value{"" if alast else " is-empty"}">'
                         f'{esc(dashboard.fmt(alast["value"], lang, alast.get("approx"))) if alast else "—"}</b>'
                         f'<span class="dash-sub">{esc(att["unit"][lang])}</span></span>'
                         + (dashboard.growth(lang, apts) + dashboard.spark(apts, w=200) if apts
                            else f'<span class="dash-delta" data-dir="none">{esc(t["att_wait"])}</span>')
                         + '</div>')
        else:
            attention = ""
        out.append(f'<li class="dash-tile acct-total{" has-att" if attention else ""}" title="{esc(t["total_note"])}">'
                   f'<div class="total-half"><span class="dash-label">{esc(cfg["label"][lang])}</span>'
                   f'<b class="dash-value">{esc(dashboard.fmt(last["value"], lang, last.get("approx")))}</b>'
                   f'<span class="dash-sub">{esc(cfg["sub"][lang])}</span>'
                   f'{dashboard.growth(lang, total)}{dashboard.spark(total, w=200)}</div>{attention}{karne.button(lang)}</li>')
    for acc in dashboard.load("team").get("accounts", []):
        icon, label, href = ICONS.get(acc["platform"], ICON_IG), esc(acc["label"][lang]), acc.get("url", "")
        s = series.get(acc["id"]) or {}
        pts = s.get("points") or []
        head = f'<span class="acct-head">{icon}<span class="dash-label">{label}</span></span>'
        if not href:
            out.append(f'<li class="dash-tile acct is-soon" aria-disabled="true">{head}'
                       f'<b class="dash-value is-empty">{esc(t["soon"])}</b></li>')
            continue
        if pts:
            last = pts[-1]
            body = (f'<span class="acct-num"><b class="dash-value">{esc(dashboard.fmt(last["value"], lang, last.get("approx")))}</b>'
                    f'<span class="dash-sub">{esc(s["unit"][lang])}</span></span>'
                    f'{dashboard.growth(lang, pts)}{dashboard.spark(pts)}')
        else:
            body = f'<b class="dash-value is-empty">—</b><span class="dash-sub">{esc(t["follow_cta"])}</span>'
        out.append(f'<li class="dash-tile acct"><a class="acct-link" href="{esc(href)}" target="_blank" '
                   f'rel="noopener noreferrer">{head}{body}</a></li>')
    out += dashboard.project_tiles(lang, data)
    return f'<ul class="dash-tiles acct-grid">{"".join(out)}</ul>'


def social(lang, t):
    """The team's accounts as plain links (kept for reference; the page uses follow_grid)."""
    out = []
    for acc in dashboard.load("team").get("accounts", []):
        icon, label, href = ICONS.get(acc["platform"], ICON_IG), esc(acc["label"][lang]), acc.get("url", "")
        if href:
            out.append(f'<li><a class="soc" href="{esc(href)}" target="_blank" rel="noopener noreferrer">{icon}<span>{label}</span></a></li>')
        else:
            out.append(f'<li><span class="soc is-soon" aria-disabled="true">{icon}<span>{label}</span><em>{t["soon"]}</em></span></li>')
    return "".join(out)


def live(lang, t, data):
    """"In the office now": the office log and the GirCo comments in one stream (comments.js draws
    both; the office hands over its events). Without JavaScript the latest log lines stay."""
    head = office.FEED_HEAD[lang][0]
    return (f'<section class="stream" aria-labelledby="talk-h">'
            f'<h2 id="talk-h" class="feed-head"><span class="feed-dot" aria-hidden="true"></span>{esc(head)}'
            f'<small class="live-sub">{esc(t["live_sub"])}</small></h2>'
            f'<div id="girco-comments" class="girco" data-lang="{lang}" aria-label="{esc(head)}">'
            f'{office.feed_list(lang, data)}'
            f'<p class="girco-status" role="status" aria-live="polite">'
            f'{"Yorumlar yükleniyor…" if lang == "tr" else "Loading comments…"}</p>'
            f'<noscript>JavaScript is required to load comments.</noscript></div></section>')


SIGNUP_T = {
    "tr": dict(title="İçerik üreticisi misin?", lead="Magic'in ilk haberlerini sana e-postayla gönderelim.",
               email="E-posta", ph="sen@ornek.com", send="Haber ver", close="Kapat",
               consent="Magic'in ilk haberleri için bana e-posta gönderilmesini kabul ediyorum. İstediğim zaman tek tıkla çıkabilirim.",
               note="E-postan yalnızca bu haberler için kullanılır, kimseyle paylaşılmaz.",
               sending="Gönderiliyor…", done="Teşekkürler! Onaylaman için sana bir e-posta gönderdik.",
               badEmail="Geçerli bir e-posta yaz.", needConsent="Devam etmek için onay kutusunu işaretle.",
               tooFast="Çok hızlı denedin, biraz bekle.", failed="Şu an gönderilemedi. Biraz sonra tekrar dene.",
               soon="Haber listesi çok yakında açılıyor. O zamana kadar yorumlara bir selam bırak, ilk sana yazalım.",
               toComments="Yorumlara git", want="Sen de Karne ister misin?", karne_title="Kendi Karne'n olsun mu?",
               perks=["Bütün rakamların tek yerde", "Her gün kendiliğinden güncellenir", "Kendi odan ve kendi piksel karakterin"],
               count="{n} kişi şimdiden sırada",
               karne_lead="Şimdilik yalnızca kendi panelimizi yapıyoruz. Başkalarına da açtığımızda ilk sana haber verelim.",
               karne_consent="Karne ve Magic haberleri için bana e-posta gönderilmesini kabul ediyorum. İstediğim zaman tek tıkla çıkabilirim."),
    "en": dict(title="Are you a content creator?", lead="We'll email you Magic's first news.",
               email="Email", ph="you@example.com", send="Keep me posted", close="Close",
               consent="I agree to receive emails with Magic's first news. I can unsubscribe at any time with one click.",
               note="Your email is used only for this news and is never shared.",
               sending="Sending…", done="Thanks! We sent you an email to confirm.",
               badEmail="Enter a valid email.", needConsent="Tick the consent box to continue.",
               tooFast="Too fast, wait a moment.", failed="Couldn't send right now. Please try again in a bit.",
               soon="The news list opens soon. Until then, say hi in the comments and we'll write to you first.",
               toComments="Go to comments", want="Want your own Karne?", karne_title="A Karne of your own?",
               perks=["All your numbers in one place", "Updated every day by itself", "Your own room and your own pixel character"],
               count="{n} people are already waiting",
               karne_lead="For now we are building only our own dashboard. When we open it to others, you'll be the first to know.",
               karne_consent="I agree to receive emails with Karne and Magic news. I can unsubscribe at any time with one click."),
}


def signup(lang, on_scene):
    """The dialog behind the office sandwich board (see SIGNUP): the form once live, else a short note."""
    if not on_scene:
        return ""
    t = SIGNUP_T[lang]
    if not SIGNUP["live"]:
        return f"""<dialog class="signup" aria-labelledby="signup-title">
  <div class="signup-box">
    <button type="button" class="signup-x" data-signup-close aria-label="{esc(t['close'])}">×</button>
    <h2 id="signup-title" class="signup-title">{esc(t['title'])}</h2>
    <p class="signup-lead">{esc(t['soon'])}</p>
    <a class="signup-send signup-go" href="#talk-h" data-signup-close>{esc(t['toComments'])}</a>
  </div>
</dialog>"""
    attr = {"sending": "sending", "done": "done", "badEmail": "bad-email", "needConsent": "need-consent",
            "tooFast": "too-fast", "failed": "failed"}           # read in signup.js as form.dataset.<key>
    attr |= {"karne_title": "karne-title", "karne_lead": "karne-lead", "karne_consent": "karne-consent"}   # opened from the header
    msgs = " ".join(f'data-{v}="{esc(t[k])}"' for k, v in attr.items())
    return f"""<dialog class="signup" aria-labelledby="signup-title">
  <form class="signup-box" novalidate data-api="{esc(SIGNUP['api'])}" {msgs}>
    <button type="button" class="signup-x" data-signup-close aria-label="{esc(t['close'])}">×</button>
    <h2 id="signup-title" class="signup-title">{esc(t['title'])}</h2>
    <p class="signup-lead">{esc(t['lead'])}</p>
    <ul class="signup-perks" hidden>{''.join(f'<li>{esc(x)}</li>' for x in t['perks'])}</ul>
    <p class="signup-count" data-count-api="{esc(SIGNUP['count'])}" data-min="{SIGNUP['count_min']}" data-text="{esc(t['count'])}" hidden></p>
    <label class="signup-label" for="signup-email">{esc(t['email'])}</label>
    <input class="signup-input" id="signup-email" name="email" type="email" required autocomplete="email" inputmode="email" maxlength="254" placeholder="{esc(t['ph'])}">
    <label class="signup-consent"><input type="checkbox" name="consent" required> <span>{esc(t['consent'])}</span></label>
    <input class="signup-hp" name="company" type="text" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button class="signup-send" type="submit">{esc(t['send'])}</button>
    <p class="signup-status" role="status" aria-live="polite" data-signup-status></p>
    <p class="signup-note">{esc(t['note'])}</p>
  </form>
</dialog>"""


def page(lang, a, data, *, static_card=False):
    """One language version of the page. `a` maps logical asset names to hashed URLs."""
    t = T[lang]
    p = "/" if static_card else t["prefix"]
    url = SITE_URL + ("en/" if lang == "en" else "")
    other = ("/en/" if lang == "tr" else "/") if static_card else t["other_href"]
    card_url = url + "wa/" if static_card else url
    robots = '<meta name="robots" content="noindex,follow">' if static_card else ""
    h1 = "".join(HEADLINE_PART[kind](x) for x, kind in t["h1"])
    # the headline now and then retypes itself as its second line (src/scripts/headline.js);
    # screen readers keep the first one
    h1_label = esc("".join(x for x, kind in t["h1"] if kind != "sparkle"))
    h1_attrs = f'aria-label="{h1_label}" data-alt-lead="{esc(t["h1_alt"][0])}" data-alt-em="{esc(t["h1_alt"][1])}"'
    chat = CHAT[lang]
    scene = office.scene(lang, p + a["office.webp"], {**a, "_base": p}, launch=t["kick"], launched=t["kick_live"])
    cfg = json.dumps({"launch": LAUNCH_MS, "units": t["units"], "timer": t["timer"], "timerLive": t["timer_live"], "chat": CHAT, "base": p,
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
{robots}
<link rel="alternate" hreflang="tr" href="{SITE_URL}">
<link rel="alternate" hreflang="en" href="{SITE_URL}en/">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}">
<link rel="icon" type="image/png" sizes="48x48" href="{p}{a['favicon.png']}">
<link rel="icon" type="image/png" sizes="32x32" href="/{a['star-32.png']}">
<link rel="icon" type="image/png" sizes="16x16" href="/{a['star-16.png']}">
<link rel="apple-touch-icon" sizes="180x180" href="/{a['star-180.png']}">
<meta name="apple-mobile-web-app-title" content="{esc(t['logo'][0])}">
<link rel="manifest" href="/{a[lang + '.webmanifest']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(t['logo'][0])}">
<meta property="og:title" content="{esc(t['title'])}">
<meta property="og:description" content="{esc(t['desc'])}">
<meta property="og:url" content="{card_url}">
<meta property="og:locale" content="{'tr_TR' if lang == 'tr' else 'en_US'}">
<meta property="og:image" content="{SITE_URL}{a['karne.jpg']}">
<meta property="og:image:secure_url" content="{SITE_URL}{a['karne.jpg']}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t['cover_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE_URL}{a['karne.jpg']}">
<meta name="twitter:image:alt" content="{esc(t['cover_alt'])}">
<link rel="preload" href="{p}{a['pixelify-700.woff2']}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{p}{a['office.webp']}" as="image" type="image/webp">
<link rel="stylesheet" href="{p}{a['site.css']}">
<script src="{p}{a['app.js']}" defer></script>
</head>
<body>
<a class="skip" href="#main">{esc(t['skip'])}</a>
<header class="top">
  <a class="logo" href="{url if static_card else './'}" aria-label="{esc(' · '.join(t['logo']))}"><img class="logo-name" src="{p}{a['wordmark.png']}" width="116" height="35" alt=""><span class="logo-sub">{esc(t['logo'][1])}</span></a>
  <div class="top-mid">
    {dashboard.visits_bar(lang)}
    <button class="want" type="button" data-signup="karne" aria-haspopup="dialog">{esc(SIGNUP_T[lang]['want'])}</button>
  </div>
  <nav class="top-actions">
    <a class="lang" href="{other}" hreflang="{t['other'].lower()}" lang="{t['other'].lower()}" aria-label="{esc(t['other_label'])}">{t['other']}</a>
    <button class="ask" type="button" data-open-chat aria-haspopup="dialog" aria-label="{esc(t['ask'])}">{ICON_CHAT}</button>
  </nav>
</header>
<main id="main" class="hero">
  <div class="copy">
    <h1 {h1_attrs}><span class="h1-text" aria-hidden="true">{h1}</span><span class="caret" aria-hidden="true"></span></h1>
    <p class="live" hidden>{esc(t['live'])}</p>
  </div>
  <figure class="stage">
    {scene}
    <figcaption class="sr-only"><span role="timer" aria-live="off" data-timer-text>{esc(t['timer'])}</span></figcaption>
  </figure>
  <div class="follow">
    <p class="hook">{esc(t['hook'])} <em>{esc(t['hook2'])}</em></p>
    {follow_grid(lang, t, data)}
  </div>
  {live(lang, t, data)}
</main>
{dashboard.section(lang, data, a)}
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
{signup(lang, bool(office.meta().get("signup")))}
{karne.dialog(lang, "/" + week.PATHS[lang] if week.weeks() else "")}
{newyear.dialog(lang)}
<script type="module" data-girco-drift src="/drift/drift.js"></script>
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
<meta http-equiv="Content-Security-Policy" content="{CSP_BASE}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="noindex">
<title>404 · Karne</title>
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
    "src/scripts/week/main.js": "week.js", "src/styles/week.css": "week.css",
}


def bundle():
    """Bundle and minify JS (ES modules -> one file) and CSS with esbuild; fonts and
    images referenced from CSS are copied with hashed names. Returns logical -> URL."""
    meta = ASSETS / ".meta.json"
    subprocess.run([
        str(BIN / "esbuild"), "app=src/scripts/main.js", "site=src/styles/site.css",
        "telegram=src/scripts/telegram/main.js", "telegram-boot=src/scripts/telegram/boot.js",
        "telegram=src/styles/telegram.css",
        "week=src/scripts/week/main.js", "week=src/styles/week.css",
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
    """Scene image, favicon, touch icon and the link-preview cover and clip, all hashed."""
    scene = SRC / "images" / "office.webp"
    urls["office.webp"] = hashed(scene, scene.read_bytes())
    for name in newyear.FILES if newyear.config() else ():     # New Year layer, by date (tools/newyear.py)
        urls[f"ny-{name}"] = hashed(pathlib.Path(f"ny-{name}"), (newyear.ART / name).read_bytes())
    identity = SRC / "images" / "identity"
    for f in sorted(identity.glob("star-*.png")):
        urls[f.name] = hashed(f, f.read_bytes())
    urls["wordmark.png"] = hashed(identity / "wordmark.png", (identity / "wordmark.png").read_bytes())
    urls["wordmark-xl.png"] = hashed(identity / "wordmark-xl.png", (identity / "wordmark-xl.png").read_bytes())   # the weekly card
    urls["favicon.png"] = urls["star-48.png"]
    shutil.copyfile(identity / "favicon.ico", ROOT / "favicon.ico")
    shutil.copyfile(identity / "star-180.png", ROOT / "apple-touch-icon.png")
    for lang in ("tr", "en"):
        title = T[lang]["logo"][0]
        manifest = {
            "name": title, "short_name": title, "lang": lang,
            "start_url": "/en/" if lang == "en" else "/", "scope": "/", "display": "browser",
            "theme_color": "#0a0908", "background_color": "#150b28",
            "icons": [
                {"src": "/" + urls[name], "sizes": size, "type": "image/png", "purpose": purpose}
                for name, size, purpose in (("star-192.png", "192x192", "any"),
                                            ("star-512.png", "512x512", "any"),
                                            ("star-safe.png", "512x512", "maskable"))
            ],
        }
        key = lang + ".webmanifest"
        urls[key] = hashed(pathlib.Path(key), json.dumps(manifest).encode("utf-8"))
    # link preview: the Karne cover (tools/art/cover.js)
    for f in sorted((SRC / "images" / "share").iterdir()):
        urls[f.name] = hashed(f, f.read_bytes())
    # agent sprites from Graphic Magic (4-frame sheets), once delivered
    agents = ROOT / "tools" / "art" / "sprites" / "agents"
    for f in sorted(agents.glob("*.png")) if agents.exists() else ():
        urls[f"agent-{f.name}"] = hashed(pathlib.Path(f"agent-{f.name}"), f.read_bytes())
    return urls


def telegram(a):
    """/telegram/: the Karne Telegram preview with its joke entry gate (ru/en/tr).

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
    # Separate media-free Open Graph URLs, with the full dashboard and no redirect.
    write("wa/index.html", page("tr", a, data, static_card=True))
    write("en/wa/index.html", page("en", a, data, static_card=True))
    write("404.html", not_found(a))
    write("telegram/index.html", telegram(a))
    for lang in week.PATHS.values():                            # finished weeks only; leftovers of a changed list go
        shutil.rmtree(ROOT / lang, ignore_errors=True)
    public = ["", "en/", *week.build(a, SITE_URL, CSP_BASE, write)]
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", minify=False)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(f'  <url><loc>{SITE_URL}{path}</loc>'
                    f'<xhtml:link rel="alternate" hreflang="tr" href="{SITE_URL}{pair[0]}"/>'
                    f'<xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}{pair[1]}"/></url>\n'
                    for pair in zip(public[::2], public[1::2]) for path in pair)
          + "</urlset>\n", minify=False)
    for name in sorted(a):
        print(f"{name:24} {a[name]}")


if __name__ == "__main__":
    main()
