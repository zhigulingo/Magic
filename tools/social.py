"""Collect follower counts and latest posts from the team's own social accounts.

Instagram: every account in data/team.json with "auto": {"instagram_token": "<ENV NAME>"}
is read through the Instagram API with Instagram Login (a professional account and its
long-lived token, stored as a repository secret under that name). Each run adds today's
follower count to data/metrics.json and new posts to data/posts.json. Accounts without a
token are skipped, so the script is safe to run anywhere.

    IG_TOKEN_SUDE=… python3 tools/social.py

LinkedIn offers no API for personal profile followers, and X charges for search, so those
come in through the ingest hook (tools/ingest.py) from whatever agent watches them.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import dashboard  # noqa: E402

GRAPH = "https://graph.instagram.com/v21.0"


def get(path, token, **params):
    query = urllib.parse.urlencode({**params, "access_token": token})
    try:
        with urllib.request.urlopen(f"{GRAPH}/{path}?{query}", timeout=20) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:200].replace(token, "…")
        raise RuntimeError(f"Instagram {path}: {e.code} {detail}") from None


def series_for(metrics, acc):
    for s in metrics["series"]:
        if s.get("account") == acc["id"]:
            return s
    label = acc.get("metric_label") or {k: v.title() for k, v in acc["label"].items()}
    s = {"id": acc["id"], "account": acc["id"], "label": label,
         "unit": {"tr": "takipçi", "en": "followers"}, "points": []}
    metrics["series"].append(s)
    return s


def instagram(acc, token, metrics, posts):
    me = get("me", token, fields="user_id,username,followers_count,media_count")
    s = series_for(metrics, acc)
    today = dashboard.today()
    s["points"] = [p for p in s["points"] if p["date"] != today] + [{"date": today, "value": int(me["followers_count"])}]
    known = {p.get("url") for p in posts["posts"]}
    media = get("me/media", token, fields="id,caption,permalink,timestamp,media_type", limit=6).get("data", [])
    added = 0
    for m in media:
        url = m.get("permalink", "")
        if not url.startswith("https://") or url in known:
            continue
        first = (m.get("caption") or "").strip().split("\n")[0][:90]
        title = {"tr": first or "Instagram gönderisi", "en": first or "Instagram post"}
        posts["posts"].append({"who": acc.get("who", "team"), "platform": "instagram", "date": m["timestamp"][:10],
                               "url": url, "status": "published", "title": title, "source": "instagram"})
        added += 1
    print(f"{acc['id']}: @{me.get('username')} {me['followers_count']} followers, {added} new posts")


def main():
    team = dashboard.load("team")
    metrics, posts = dashboard.load("metrics"), dashboard.load("posts")
    ran = False
    for acc in team.get("accounts", []):
        env = acc.get("auto", {}).get("instagram_token")
        token = os.environ.get(env or "", "")
        if not token:
            continue
        try:
            instagram(acc, token, metrics, posts)
            ran = True
        except RuntimeError as e:                       # one broken token must not stop the others
            print(f"{acc['id']}: skipped, {e}")
    if ran:
        dashboard.save("metrics", metrics)
        dashboard.save("posts", posts)
    else:
        print("no social tokens set: nothing collected")


if __name__ == "__main__":
    main()
