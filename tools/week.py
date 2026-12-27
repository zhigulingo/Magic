"""The weekly page: /hafta/ (TR) and /en/week/ (EN), in the look of the Telegram preview page (/telegram/).

One page per finished week (Monday to Sunday), built from data/metrics.json, data/posts.json, data/wins.json and git, so a
past week never changes by hand. The latest one also answers at /hafta/ and /en/week/. The share cards (story 1080x1920,
post 1080x1350) are drawn in the visitor's browser by src/scripts/week/card.js from the same numbers."""
import datetime as dt
import json
import pathlib
import re
import subprocess

import dashboard
import karne
from dashboard import esc, fmt, load

ROOT = pathlib.Path(__file__).resolve().parent.parent
PATHS = {"tr": "hafta/", "en": "en/week/"}
MONTHS = {"tr": "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split(),
          "en": "January February March April May June July August September October November December".split()}
T = {
    "tr": dict(
        title="Haftalık karne", kicker="Haftalık karne", h1="Haftanın<br><em>karnesi</em>",
        lead="Gleb ve Sude'nin haftası tek kartta. Seç, indir, paylaş.",
        story="Hikâye", story_sub="Instagram ve LinkedIn · 1080 × 1920", post="Gönderi", post_sub="LinkedIn, Instagram, Telegram · 1080 × 1350",
        how="Paylaşım biçimi", share="Paylaş", download="PNG indir", copy="Metni kopyala", copied="Metin kopyalandı", saved="Kart indirildi", prompt="Metni kopyala",
        dash="Dashboard", nav_card="Kart", nav_sum="Özet", nav_all="Haftalar", chats="Sohbetler", saved_chat="Kayıtlı Mesajlar", message="Mesaj", today="Bugün",
        light="Açık tema", dark="Koyu tema", total="Toplam takipçi", total_sub="4 hesap · Instagram + LinkedIn", linkedin="LinkedIn", instagram="Instagram",
        followers="takipçi", posts="yeni gönderi", commits="site güncellemesi", week="bu hafta", win="Haftanın başarısı", wins="Başarılar",
        sum="Bu hafta ne oldu", numbers="Rakamlar", published="Gönderiler", none="Bu hafta yeni gönderi yok.", all="Bütün haftalar", now="son hafta",
        want="Sen de Karne ister misin?", want_sub="Başkalarına da açtığımızda ilk sana haber verelim.", want_go="Listeye katıl", foot="Karne · Founders Dashboard", up="Karta dön", alt="Haftalık karne kartı", skip="İçeriğe geç"),
    "en": dict(
        title="The week in numbers", kicker="Weekly", h1="The week<br>in <em>numbers</em>",
        lead="Gleb and Sude's week on one card. Pick it, save it, share it.",
        story="Story", story_sub="Instagram and LinkedIn · 1080 × 1920", post="Post", post_sub="LinkedIn, Instagram, Telegram · 1080 × 1350",
        how="Format", share="Share", download="Download PNG", copy="Copy the text", copied="Text copied", saved="Card saved", prompt="Copy the text",
        dash="Dashboard", nav_card="Card", nav_sum="Summary", nav_all="Weeks", chats="Chats", saved_chat="Saved Messages", message="Message", today="Today",
        light="Light theme", dark="Dark theme", total="Total followers", total_sub="4 accounts · Instagram + LinkedIn", linkedin="LinkedIn", instagram="Instagram",
        followers="followers", posts="new posts", commits="site updates", week="this week", win="Win of the week", wins="Achievements",
        sum="What happened this week", numbers="Numbers", published="Posts", none="No new posts this week.", all="All weeks", now="latest",
        want="Want your own Karne?", want_sub="When we open it to others, you'll be the first to know.", want_go="Join the list", foot="Karne · Founders Dashboard", up="Back to the card", alt="Weekly card", skip="Skip to content"),
}


def weeks():
    """The Sundays of the finished weeks that have a count of every account before and at the end, newest first."""
    s, ids = karne.series(), load("team")["followers_total"]["series"]
    if any(not s.get(i) for i in ids):
        return []
    first = dt.date.fromisoformat(max(s[i][0]["date"] for i in ids)) + dt.timedelta(days=7)
    last = dt.date.fromisoformat(max(s[i][-1]["date"] for i in ids))
    day = first + dt.timedelta(days=(6 - first.weekday()) % 7)
    out = []
    while day <= last:
        out.append(day)
        day += dt.timedelta(days=7)
    return out[::-1]


def span(end, lang, year=False):
    a, m = end - dt.timedelta(days=6), MONTHS[lang]
    text = f"{a.day}–{end.day} {m[end.month - 1]}" if a.month == end.month else f"{a.day} {m[a.month - 1]} – {end.day} {m[end.month - 1]}"
    return f"{text} {end.year}" if year else text


def commits(end):
    """Changes of the site in the week, counted like the GitHub card (dashboard.activity), for any past week."""
    days = (dt.date.today() - end).days + 8
    act = dashboard.activity(max(30, days))
    lo, hi = (end - dt.timedelta(days=6)).isoformat(), end.isoformat()
    return sum(d["value"] for d in act["daily"] if lo <= d["date"] <= hi) if act else None


def facts(end, lang):
    t, ids = T[lang], load("team")["followers_total"]["series"]
    lo, hi = (end - dt.timedelta(days=7)).isoformat(), end.isoformat()

    def group(name, only):
        now, diff, approx = karne.week([i for i in ids if only in i], lo, hi)
        if approx:
            diff = round(diff, -2)
        return dict(label=name, value=fmt(now, lang, approx), diff=karne.signed(diff, lang, approx), dir="up" if diff > 0 else "down" if diff < 0 else "flat")

    posts = [p for p in load("posts").get("posts", []) if p.get("status") == "published" and lo < p["date"] <= hi]
    wins = [w for w in karne.wins(lang) if lo < w["date"] <= hi]
    return dict(range=span(end, lang), total=group(t["total"], ""), linkedin=group(t["linkedin"], "_linkedin"), instagram=group(t["instagram"], "_instagram"),
                posts=posts, commits=commits(end), wins=wins)


def caption(f, lang, url):
    t = T[lang]
    line = [f"{t['total']}: {f['total']['value']} ({f['total']['diff']})", f"LinkedIn: {f['linkedin']['diff']}", f"{len(f['posts'])} {t['posts']}"]
    return f"{t['title']} · {f['range']}\n" + "\n".join("• " + x for x in line) + (f"\n★ {f['wins'][0]['title']}" if f["wins"] else "") + f"\n\n{url}"


def page(end, lang, a, site, csp, latest, every):
    t, f, other = T[lang], facts(end, lang), "en" if lang == "tr" else "tr"
    slug = f"{end.isoformat()}/"
    url = site + PATHS[lang] + slug
    home = "/" if lang == "tr" else "/en/"
    people = load("team")["people"]
    symbols = re.search(r"<svg[^>]*>\s*<symbol.*?</svg>", (ROOT / "src/telegram/index.html").read_text(encoding="utf-8"), re.S).group(0)
    use = lambda i: f'<svg aria-hidden="true"><use href="#{i}"/></svg>'
    card = dict(lang=lang, slug=end.isoformat(), range=f["range"], title=t["title"], url=site.split("//")[1].strip("/"),
                total=dict(f["total"], sub=t["total_sub"]),
                tiles=[dict(f["linkedin"], unit=t["followers"], brand=True), dict(f["instagram"], unit=t["followers"], brand=True),
                       dict(label=t["published"], value=str(len(f["posts"])), unit=t["posts"]),
                       dict(label="Karne", value=str(f["commits"] or 0), unit=t["commits"])],
                win=dict(label=t["win"], text=f["wins"][0]["title"], who=people[f["wins"][0]["who"]][lang]) if f["wins"] else None,
                week=t["week"], caption=caption(f, lang, url),
                images=dict(office="/" + a["office.webp"], name="/" + a["wordmark-xl.png"]),
                text={k: t[k] for k in ("share", "download", "copied", "saved", "prompt", "light", "dark")})
    config = json.dumps(card, ensure_ascii=False).replace("<", "\\u003c")
    row = lambda g: f'<li><span>{esc(g["label"])}<small>{esc(g["value"])} {esc(t["followers"])}</small></span><b data-dir="{g["dir"]}">{esc(g["diff"])}</b></li>'
    numbers = row(f["total"]) + row(f["linkedin"]) + row(f["instagram"])
    if f["commits"] is not None:
        numbers += f'<li><span>Karne<small>GitHub</small></span><b>{f["commits"]} {esc(t["commits"])}</b></li>'
    link = lambda x, text: f'<a href="{esc(x)}" target="_blank" rel="noopener noreferrer">{esc(text)} <i aria-hidden="true">↗</i></a>' if x else esc(text)
    items = lambda rows: "".join(f'<li><time datetime="{r["date"]}">{karne.day(r["date"])}</time><span><b>{esc(people[r["who"]][lang])}</b> {link(r.get("url"), r["title"][lang] if isinstance(r["title"], dict) else r["title"])}</span></li>' for r in rows)
    posts = f'<ol class="wk-list">{items(f["posts"][::-1])}</ol>' if f["posts"] else f'<p class="wk-none">{esc(t["none"])}</p>'
    wins = f'<h3 class="wk-wins">{esc(t["wins"])}</h3><ol class="wk-list">{items(f["wins"])}</ol>' if f["wins"] else ""
    archive = "".join(f'<li><a href="/{PATHS[lang]}{d.isoformat()}/"{" aria-current=page" if d == end else ""}><b>{esc(span(d, lang, True))}</b><small>{esc(t["now"]) if d == every[0] else "&nbsp;"}</small></a></li>' for d in every)
    title = f"{t['title']} · {f['range']} | Karne"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)}</title>
<meta name="description" content="{esc(t['lead'])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="{lang}" href="{url}">
<link rel="alternate" hreflang="{other}" href="{site}{PATHS[other]}{slug}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Karne">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(t['lead'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}{a['karne.jpg']}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/{a['favicon.png']}">
<link rel="stylesheet" href="/{a['telegram.css']}">
<link rel="stylesheet" href="/{a['week.css']}">
<script src="/{a['week.js']}" defer></script>
</head>
<body class="week">
<a class="wk-skip" href="#card">{esc(t['skip'])}</a>
{symbols}
<header><div class="wrap head">
<a href="{home}" class="brand"><svg aria-hidden="true"><use href="#logo"/></svg>Karne</a>
<nav><a href="#card">{esc(t['nav_card'])}</a><a href="#sum">{esc(t['nav_sum'])}</a><a href="#weeks">{esc(t['nav_all'])}</a></nav>
<div class="headright"><a class="wk-lang" href="/{PATHS[other]}{'' if latest else slug}" hreflang="{other}" lang="{other}" aria-label="{'English' if other == 'en' else 'Türkçe'}">{other.upper()}</a>
<a class="btn ink" href="{home}">{esc(t['dash'])}</a></div>
</div></header>
<main class="wrap">
<section id="card" class="hero">
<div class="intro">
<div class="eyebrow"><i></i> {esc(t['kicker'])} <span> / </span> {esc(span(end, lang, True))}</div>
<h1>{t['h1']}</h1>
<p class="lead">{esc(t['lead'])}</p>
</div>
<div class="choices">
<div class="options" role="group" aria-label="{esc(t['how'])}">
<button type="button" class="opt" data-format="story" aria-pressed="true">{use('movie')}<span><b>{esc(t['story'])}</b><small>{esc(t['story_sub'])}</small></span><i></i></button>
<button type="button" class="opt" data-format="post" aria-pressed="false">{use('link')}<span><b>{esc(t['post'])}</b><small>{esc(t['post_sub'])}</small></span><i></i></button>
</div>
<div class="primary"><button type="button" class="btn blue" data-save>{use('down')}<span>{esc(t['download'])}</span></button>
<button type="button" class="textlink" data-copy>{use('copy')}<span>{esc(t['copy'])}</span></button></div>
</div>
<div class="stage" id="stage" data-format="story">
<canvas width="280" height="280" id="land" aria-hidden="true"></canvas>
<button type="button" class="theme" data-theme aria-label="{esc(t['light'])}" title="{esc(t['light'])}">{use('sun')}</button>
<img class="heroSprite g" src="/{a['gleb-base.png']}" alt=""><img class="heroSprite s" src="/{a['sude-base.png']}" alt="">
<div class="phone"><div class="glass">
<canvas class="wk-story" data-card="story" width="1080" height="1920" role="img" aria-label="{esc(t['alt'])}: {esc(f['range'])}, {esc(f['total']['value'])} {esc(t['followers'])}"></canvas>
<div class="wk-bar" aria-hidden="true"><i></i><span><img src="/{a['favicon.png']}" alt="">karne</span></div>
<div class="status" aria-hidden="true">9:41<i></i></div>
<div class="chatbar" aria-hidden="true"><span>‹ {esc(t['chats'])}</span><b>{esc(t['saved_chat'])}</b><i>{use('bookmark')}</i></div>
<div class="thread"><div class="date">{esc(t['today'])}</div>
<div class="msg"><canvas class="wk-post" data-card="post" width="1080" height="1350" role="img" aria-label="{esc(t['alt'])}: {esc(f['range'])}, {esc(f['total']['value'])} {esc(t['followers'])}"></canvas>
<p>{esc(t['title'])} · {esc(f['range'])}</p><div class="sent" aria-hidden="true">9:41</div></div></div>
<div class="composer" aria-hidden="true">{use('clip')}<span>{esc(t['message'])}</span>{use('mic')}</div>
<div class="gesture" aria-hidden="true"></div>
</div></div>
</div>
</section>
<section id="sum" class="block">
<div class="sectionhead"><h2>{esc(t['sum'])}</h2><a class="textlink" href="{home}">{esc(t['dash'])} →</a></div>
<div class="instructions">
<article><span class="kicker">{esc(f['range'])}</span><h3>{esc(t['numbers'])}</h3><ul class="wk-num">{numbers}</ul></article>
<article><span class="kicker" lang="en">LinkedIn · {len(f['posts'])}</span><h3>{esc(t['published'])}</h3>{posts}{wins}</article>
</div>
</section>
<section id="weeks" class="block">
<div class="sectionhead"><h2>{esc(t['all'])}</h2></div>
<ul class="wk-weeks">{archive}</ul>
</section>
<section class="wk-want"><div><h2>{esc(t['want'])}</h2><p>{esc(t['want_sub'])}</p></div><a class="btn blue" href="{home}#karne">{esc(t['want_go'])}</a></section>
<footer><span>{esc(t['foot'])}</span><a href="#card">{esc(t['up'])}</a></footer>
</main>
<div class="toast" role="status"></div>
<script type="application/json" id="week-data">{config}</script>
</body>
</html>
"""


def build(a, site, csp, write):
    """Writes every page; returns the public paths of the latest week for the sitemap."""
    every = weeks()
    for end in every:
        for lang in ("tr", "en"):
            write(f"{PATHS[lang]}{end.isoformat()}/index.html", page(end, lang, a, site, csp, False, every))
            if end == every[0]:
                write(f"{PATHS[lang]}index.html", page(end, lang, a, site, csp, True, every))
    return list(PATHS.values()) if every else []
