"""Fails when the repository holds a file that is not part of the Karne site: python3 tools/guard.py

The repository is public; this catches work of other projects and chat attachments (AGENTS.md).
A new top-level file or folder of the site has to be added here on purpose."""
import re
import subprocess
import sys

FOLDERS = {".github", "assets", "data", "drift", "en", "hafta", "mail", "src", "telegram", "tools", "wa"}
FILES = {".editorconfig", ".gitignore", ".prettierrc.json", "404.html", "AGENTS.md", "CLAUDE.md", "CNAME", "README.md",
         "_config.yml", "apple-touch-icon.png", "favicon.ico", "index.html", "package-lock.json", "package.json",
         "robots.txt", "sitemap.xml"}
NEVER = re.compile(r"(^|/)(\.env[^/]*|id_(rsa|ed25519)[^/]*|(inbound|outbound)/.*|[^/]+\.(service|caddy|pem|key|p12|sqlite3?|db|sqlite-(wal|shm)))$")


def main():
    files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True, check=True).stdout.split("\0")
    bad = [f for f in files if f and (NEVER.search(f) or (f.split("/")[0] not in FOLDERS if "/" in f else f not in FILES))]
    for f in bad:
        print("not part of the site:", f)
    if bad:
        sys.exit("Public repository: move this work to its own private repository and tell Gleb (AGENTS.md).")
    print("guard: only site files")


if __name__ == "__main__":
    main()
