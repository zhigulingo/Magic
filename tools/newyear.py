"""The New Year layer on the page: data/newyear.json switches it on by date; art from tools/art/newyear.py."""
import datetime as dt
import html
import json
import pathlib
from zoneinfo import ZoneInfo

import dashboard

ART = pathlib.Path(__file__).resolve().parent.parent / "src" / "images" / "newyear"
FILES = ("tree.png", "shadow.png", "glow.webp", "fireworks.png")
T = {"tr": dict(tree="Yılbaşı ağacı · Sude'nin gönderisini aç", kick="LINKEDIN", close="Kapat", go="LinkedIn'de gönderiyi aç →"),
     "en": dict(tree="New Year tree · open Sude's post", kick="LINKEDIN", close="Close", go="Open the post on LinkedIn →")}
esc = lambda s: html.escape(s, quote=True)


def config():
    d = dashboard.load("newyear")
    today = dt.datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    known = any(x.get("url") == d.get("post") for x in dashboard.load("posts").get("posts", []))
    return d if d and known and today <= d["until"] and (ART / "newyear.json").exists() else None


def _box(b):
    return f"--x:{b[0]:g};--y:{b[1]:g};--w:{b[2] - b[0]:g};--h:{b[3] - b[1]:g}"


def under(urls):
    """Light and fireworks: on the picture, below the live text."""
    if not config(): return ""
    m = json.loads((ART / "newyear.json").read_text())
    p = urls["_base"]
    return (f'<i class="ny ny-shadow" aria-hidden="true" style="{_box(m["glow"])};background-image:url({p}{urls["ny-shadow.png"]})"></i>'
            f'<i class="ny ny-glow" aria-hidden="true" style="{_box(m["glow"])};background-image:url({p}{urls["ny-glow.webp"]})"></i>'
            f'<i class="ny ny-fire" aria-hidden="true" style="{_box(m["sky"])};background-image:url({p}{urls["ny-fireworks.png"]})"></i>')


def tree(lang, urls):
    if not config(): return ""
    m = json.loads((ART / "newyear.json").read_text())
    return (f'<button type="button" class="ny ny-tree" data-newyear aria-haspopup="dialog" aria-label="{esc(T[lang]["tree"])}" title="{esc(T[lang]["tree"])}" '
            f'style="{_box(m["tree"])};background-image:url({urls["_base"]}{urls["ny-tree.png"]})"></button>')


def dialog(lang):
    d, t = config(), T[lang]
    if not d: return ""
    post = next(x for x in dashboard.load("posts")["posts"] if x.get("url") == d["post"])
    who, ev, day = "Sude Naz Sarımeşe", d["event"], post["date"]
    program = "".join(f'<li><b>{esc(x["time"])}</b> {esc(x[lang])}</li>' for x in ev["program"])
    return f"""<dialog class="signup ny-post" aria-labelledby="ny-title">
  <div class="signup-box">
    <button type="button" class="signup-x" data-ny-close aria-label="{esc(t['close'])}">×</button>
    <p class="ny-by"><b>{who}</b><span>{t['kick']} · <time datetime="{day}">{day[8:]}.{day[5:7]}.{day[:4]}</time></span></p>
    <h2 id="ny-title" class="signup-title">{esc(post['title'][lang])}</h2>
    <div class="ny-event"><b>{esc(ev['name'])}</b><span>{esc(ev['when'][lang])}</span><ul>{program}</ul></div>
    <a class="signup-send signup-go" href="{esc(d['post'])}" target="_blank" rel="noopener noreferrer">{esc(t['go'])}</a>
  </div>
</dialog>"""
