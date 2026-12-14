"""Collect follower counts and latest posts from the team's own social accounts.

Instagram: every account in data/team.json with "auto": {"instagram_token": "<ENV NAME>"}
is read through the Instagram API with Instagram Login (a professional account and its
long-lived token, stored as a repository secret under that name). Each run adds today's
follower count to data/metrics.json and new posts to data/posts.json. Accounts without a
token are skipped, so the script is safe to run anywhere.

    IG_TOKEN_SUDE=… python3 tools/social.py

GitHub: accounts with "auto": {"github": ["login", ...]} get the number of public
repositories across those logins, read from the GitHub API (in Actions with the
workflow's own token).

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
GITHUB = "https://api.github.com"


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
    unit = acc.get("metric_unit") or {"tr": "takipçi", "en": "followers"}
    s = {"id": acc["id"], "account": acc["id"], "label": label, "unit": unit, "points": []}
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


def github(acc, logins, metrics):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "build-in-public-dashboard"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    total, repos = 0, 0
    for login in logins:
        req = urllib.request.Request(f"{GITHUB}/users/{urllib.parse.quote(login)}", headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                user = json.load(r)
        except (urllib.error.URLError, OSError) as e:
            raise RuntimeError(f"GitHub {login}: {e}") from None
        total += int(user.get("followers", 0))
        repos += int(user.get("public_repos", 0))
    s = series_for(metrics, acc)
    today = dashboard.today()
    s["points"] = [p for p in s["points"] if p["date"] != today] + [{"date": today, "value": repos}]
    print(f"{acc['id']}: {'+'.join(logins)} {repos} public repos, {total} followers")


def main():
    team = dashboard.load("team")
    metrics, posts = dashboard.load("metrics"), dashboard.load("posts")
    ran = False
    for acc in team.get("accounts", []):
        auto = acc.get("auto", {})
        token = os.environ.get(auto.get("instagram_token") or "", "")
        try:                                            # one broken account must not stop the others
            if token:
                instagram(acc, token, metrics, posts)
                ran = True
            if auto.get("github") and os.environ.get("GITHUB_ACTIONS"):
                github(acc, auto["github"], metrics)
                ran = True
        except RuntimeError as e:
            print(f"{acc['id']}: skipped, {e}")
    if ran:
        dashboard.save("metrics", metrics)
        dashboard.save("posts", posts)
    else:
        print("no social tokens set: nothing collected")


if __name__ == "__main__":
    main()
