"""Letters and result pages of the sign-up form: python3 tools/mail_signup.py writes mail/signup/.

    <kind>.<lang>.html / .txt   the letters: karne, creator, login, login-news (sign-in that also confirms the news)
    subjects.json               their subjects
    <page>.<lang>.html          where the server redirects after a click: confirmed, unsubscribed, invalid

The server on comments.zgo.design fills {{link}} and, in karne and creator, {{unsubscribe}}, and sends them. No other
placeholder exists. Letter markup: one 600-px table, inline styles, system fonts; pictures are loaded from the site."""
import html
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "mail" / "signup"
SITE = "https://" + (ROOT / "CNAME").read_text().strip() + "/"
BASE = SITE + "mail/signup/"
PAPER, INK, SOFT, LINE, BLUE = "#fafaf8", "#191923", "#636473", "#dfdfe2", "#265af1"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"

# kind: (hero, subject, preheader, headline, blue part of it, text, button, small print)
LETTERS = {
    "en": {
        "karne": ("karne", "One click and you're on the Karne list", "Confirm your email and you'll be the first to know.", "One click", "to go",
                  "You asked us to tell you when Karne opens to other founders. Confirm your email and you'll be the first to know.", "Confirm my email",
                  "Didn't ask for this? Just ignore this email and we won't write to you."),
        "creator": ("creator", "Magic's first news: confirm your email", "One click, and the first news is yours.", "So you are", "a creator",
                    "You stopped at the sign in our pixel office. Confirm your email and we'll send you Magic's first news.", "Confirm my email",
                    "Didn't ask for this? Just ignore this email and we won't write to you."),
        "login": ("office", "Your sign-in link for Karne", "It works once, for 15 minutes.", "Come", "on in",
                  "Press the button and you're signed in: you can write in the office chat.", "Sign in",
                  "The link works once, for 15 minutes. Didn't ask for it? Just ignore this email."),
        "login-news": ("office", "Your sign-in link for Karne", "It works once, for 15 minutes.", "Come", "on in",
                       "Press the button and you're signed in: you can write in the office chat. It also confirms that you want Magic's news by email.", "Sign in",
                       "The link works once, for 15 minutes. Didn't ask for it? Just ignore this email."),
    },
    "tr": {
        "karne": ("karne", "Karne listesine bir tık kaldı", "E-postanı onayla, ilk sana haber verelim.", "Bir tık", "kaldı",
                  "Karne başka kuruculara açıldığında sana haber vermemizi istedin. E-postanı onayla, ilk sana yazalım.", "E-postamı onayla",
                  "Bunu sen istemediysen bu e-postayı görmezden gel, sana yazmayız."),
        "creator": ("creator", "Magic'in ilk haberleri: e-postanı onayla", "Bir tık, ilk haberler senin.", "Demek", "içerik üreticisisin",
                    "Piksel ofisimizdeki tabelanın önünde durdun. E-postanı onayla, Magic'in ilk haberlerini sana gönderelim.", "E-postamı onayla",
                    "Bunu sen istemediysen bu e-postayı görmezden gel, sana yazmayız."),
        "login": ("office", "Karne giriş bağlantın", "Bir kez, 15 dakika boyunca çalışır.", "İçeri", "gel",
                  "Düğmeye bas, girişin tamam: ofis sohbetine yazabilirsin.", "Giriş yap",
                  "Bağlantı bir kez, 15 dakika boyunca çalışır. Sen istemediysen bu e-postayı görmezden gel."),
        "login-news": ("office", "Karne giriş bağlantın", "Bir kez, 15 dakika boyunca çalışır.", "İçeri", "gel",
                       "Düğmeye bas, girişin tamam: ofis sohbetine yazabilirsin. Magic haberlerini e-postayla almak istediğini de onaylamış olursun.", "Giriş yap",
                       "Bağlantı bir kez, 15 dakika boyunca çalışır. Sen istemediysen bu e-postayı görmezden gel."),
    },
}
# a quiet English line under the Turkish text: the site opens in Turkish, so visitors who do not read it get Turkish letters too
ENGLISH = {
    "karne": "Confirm your email and you'll be the first to know when Karne opens to other founders.",
    "creator": "Confirm your email and we'll send you Magic's first news.",
    "login": "Press the button to sign in. The link works once, for 15 minutes.",
    "login-news": "Press the button to sign in and to confirm that you want Magic's news by email. The link works once, for 15 minutes.",
}
PAGES = {
    "en": {"confirmed": ("You're", "in", "Your email is confirmed. We'll write when there is real news."),
           "unsubscribed": ("You're", "out", "We won't write to you any more. You are always welcome back in the office."),
           "invalid": ("This link has", "expired", "It was already used or is too old. Leave your email on the site again and we'll send a new one.")},
    "tr": {"confirmed": ("Listeye", "katıldın", "E-postan onaylandı. Gerçek bir haber olduğunda sana yazacağız."),
           "unsubscribed": ("Listeden", "çıktın", "Artık sana yazmayacağız. Ofise her zaman beklenirsin."),
           "invalid": ("Bu bağlantının", "süresi dolmuş", "Daha önce kullanılmış ya da çok eski. E-postanı sitede yeniden bırak, yenisini gönderelim.")},
}
WORDS = {"en": dict(alt="Karne, the founders' pixel office", why="You got this email because someone entered this address on", out="Unsubscribe", go="To the office", fallback="Button not working? Open this link:"),
         "tr": dict(alt="Karne, kurucuların piksel ofisi", why="Bu e-postayı aldın çünkü bu adres şu sitede yazıldı:", out="Listeden çık", go="Ofise git", fallback="Düğme çalışmıyor mu? Şu bağlantıyı aç:")}
esc = lambda s: html.escape(s, quote=True)
home = lambda lang: SITE if lang == "tr" else SITE + "en/"


def pictures():
    office = Image.open(ROOT / "src/images/office.webp").convert("RGB")
    cover = Image.open(ROOT / "src/images/share/karne.jpg").convert("RGB")
    cover.save(OUT / "karne.jpg", quality=88, optimize=True)
    for name, box in {"creator": (850, 465, 1600, 1000), "office": (300, 440, 1380, 1000)}.items():
        part = office.crop(box)
        part.resize((1200, round(1200 * part.height / part.width)), Image.LANCZOS if part.width > 1000 else Image.NEAREST).save(OUT / f"{name}.jpg", quality=88, optimize=True)
    Image.open(ROOT / "mail/sude-gunaydin/logo.png").save(OUT / "logo.png")


def letter(lang, kind):
    hero, subject, pre, head, blue, text, button, small = LETTERS[lang][kind]
    w = WORDS[lang]
    size = Image.open(OUT / f"{hero}.jpg").size
    p = f"margin:0;font-family:{FONT};"
    leave = f'<br><a href="{{{{unsubscribe}}}}" style="color:{SOFT};">{esc(w["out"])}</a>' if kind in ("karne", "creator") else ""
    english = f'<p lang="en" style="{p}padding:0 0 26px;font-size:13px;line-height:1.5;color:#737480;">{esc(ENGLISH[kind])}</p>\n' if lang != "en" else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(subject)}</title>
</head>
<body style="margin:0;padding:0;background:{PAPER};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{esc(pre)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{PAPER}"><tr><td align="center" style="padding:28px 14px;">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:100%;max-width:600px;">
<tr><td style="padding:0 4px 18px;"><a href="{home(lang)}" style="{p}font-size:20px;font-weight:800;color:{INK};text-decoration:none;"><img src="{BASE}logo.png" width="28" height="28" alt="" border="0" style="vertical-align:middle;margin-right:9px;">Karne</a></td></tr>
<tr><td bgcolor="#ffffff" style="background:#ffffff;border:1px solid {LINE};border-radius:22px;overflow:hidden;">
<a href="{home(lang)}"><img src="{BASE}{hero}.jpg" width="598" height="{round(598 * size[1] / size[0])}" alt="{esc(w['alt'])}" border="0" style="display:block;width:100%;height:auto;border-radius:21px 21px 0 0;"></a>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td style="padding:32px 30px 34px;">
<h1 style="{p}font-size:40px;line-height:1.05;letter-spacing:-1.5px;font-weight:800;color:{INK};">{esc(head)} <span style="color:{BLUE};">{esc(blue)}</span></h1>
<p style="{p}padding:16px 0 {8 if english else 26}px;font-size:17px;line-height:1.5;color:{INK};">{esc(text)}</p>
{english}<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{BLUE}" style="background:{BLUE};border-radius:12px;"><a href="{{{{link}}}}" style="display:inline-block;padding:15px 26px;font-family:{FONT};font-size:16px;font-weight:700;color:#ffffff;text-decoration:none;">{esc(button)}</a></td></tr></table>
<p style="{p}padding:26px 0 0;font-size:14px;line-height:1.5;color:{SOFT};">{esc(small)}</p>
<p style="{p}padding:14px 0 0;font-size:12px;line-height:1.5;color:{SOFT};word-break:break-all;">{esc(w['fallback'])}<br><a href="{{{{link}}}}" style="color:{SOFT};">{{{{link}}}}</a></p>
</td></tr></table>
</td></tr>
<tr><td style="{p}padding:20px 6px 0;font-size:12px;line-height:1.6;color:{SOFT};">{esc(w['why'])} <a href="{home(lang)}" style="color:{SOFT};">{SITE.split('//')[1].strip('/')}</a>{leave}</td></tr>
</table>
</td></tr></table>
</body>
</html>
"""


def plain(lang, kind):
    _, _, _, head, blue, text, button, small = LETTERS[lang][kind]
    w = WORDS[lang]
    english = f"{ENGLISH[kind]}\n\n" if lang != "en" else ""
    out = f"{head} {blue}\n\n{text}\n\n{english}{button}:\n{{{{link}}}}\n\n{small}\n\nKarne\n{home(lang)}\n"
    return out + (f"\n{w['out']}: {{{{unsubscribe}}}}\n" if kind in ("karne", "creator") else "")


def page(lang, kind):
    head, blue, text = PAGES[lang][kind]
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="referrer" content="no-referrer">
<title>{esc(head)} {esc(blue)} | Karne</title>
<link rel="icon" href="logo.png">
</head>
<body style="margin:0;background:{PAPER};font-family:{FONT};color:{INK};">
<main style="box-sizing:border-box;max-width:640px;margin:0 auto;padding:28px 16px;">
<div style="background:#fff;border:1px solid {LINE};border-radius:22px;overflow:hidden;">
<img src="office.jpg" alt="{esc(WORDS[lang]['alt'])}" style="display:block;width:100%;height:auto;">
<div style="padding:32px 30px 36px;">
<h1 style="margin:0;font-size:clamp(36px,9vw,54px);line-height:1.05;letter-spacing:-.04em;">{esc(head)} <span style="color:{BLUE};">{esc(blue)}</span></h1>
<p style="margin:16px 0 28px;font-size:18px;line-height:1.5;color:{SOFT};">{esc(text)}</p>
<a href="{home(lang)}" style="display:inline-block;padding:15px 26px;border-radius:12px;background:{BLUE};color:#fff;font-weight:700;text-decoration:none;">{esc(WORDS[lang]['go'])}</a>
</div></div></main>
</body>
</html>
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pictures()
    for lang in LETTERS:
        for kind in LETTERS[lang]:
            files = {"html": letter(lang, kind), "txt": plain(lang, kind)}
            allowed = {"link", "unsubscribe"} if kind in ("karne", "creator") else {"link"}
            for ext, text in files.items():
                assert set(re.findall(r"\{\{(.*?)\}\}", text)) == allowed, (kind, lang, ext)
                (OUT / f"{kind}.{lang}.{ext}").write_text(text, encoding="utf-8")
        for kind in PAGES[lang]:
            (OUT / f"{kind}.{lang}.html").write_text(page(lang, kind), encoding="utf-8")
    subjects = {f"{k}.{lang}": v[1] for lang in LETTERS for k, v in LETTERS[lang].items()}
    (OUT / "subjects.json").write_text(json.dumps(subjects, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
