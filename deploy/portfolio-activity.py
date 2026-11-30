#!/usr/bin/env python3
"""portfolio-activity.py : writes /var/www/portfolio/shared/activity.json

Reads the PUBLIC GitHub events of the account (no token, public data only) and keeps
the latest commits of an allowlist of repositories, so the "Now" page can show what
changed recently without being rebuilt by hand. Run by portfolio-activity.timer.

Only repositories listed in ALLOWED_REPOS can appear: a public repository that is not
meant to be presented on the portfolio never shows up. The page renders the text with
textContent, never as HTML.
"""
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

USER = "Bastien-Gaffet"
OUT = os.environ.get("ACTIVITY_OUT", "/var/www/portfolio/shared/activity.json")
ALLOWED_REPOS = {
    "portfolio-bastien-gaffet", "equiliz", "krino", "kairoo", "tourny", "glacify",
    "PrepaTrack", "Robot_J4", "cdp-scraper", "toolbox-py",
}
MAX_ITEMS = 8


def fetch(url, tries=3):
    """GET a GitHub API URL, retrying transient errors (5xx, timeouts) with backoff."""
    req = urllib.request.Request(url, headers={
        "User-Agent": "bastiengaffet.fr-activity/1.0",
        "Accept": "application/vnd.github+json",
    })
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == tries - 1:
                raise
        time.sleep(5 * (attempt + 1))


def clean(msg):
    first = (msg or "").strip().split("\n")[0]
    first = re.sub(r"\s+", " ", first)
    return first[:110]


def main():
    # The events API tells which allowed repositories were pushed to recently. Since
    # late 2025 GitHub no longer includes the commit list in PushEvent payloads (only
    # head/before), so the messages come from each repository's commits endpoint:
    # at most 1 + len(ALLOWED_REPOS) unauthenticated calls per run (limit: 60/hour).
    events = fetch(f"https://api.github.com/users/{USER}/events/public?per_page=100")
    repos = []
    for ev in events:
        if ev.get("type") != "PushEvent":
            continue
        repo = ev["repo"]["name"].split("/", 1)[-1]
        if repo in ALLOWED_REPOS and repo not in repos:
            repos.append(repo)
    items = []
    for repo in repos:
        try:
            commits = fetch(f"https://api.github.com/repos/{USER}/{repo}/commits?per_page={MAX_ITEMS}")
        except Exception as e:  # one unreachable repository must not empty the feed
            print(f"skip {repo}: {e}", file=sys.stderr)
            continue
        for c in commits:
            if len(c.get("parents", [])) > 1:
                continue
            msg = clean(c["commit"].get("message"))
            if not msg or msg.lower().startswith("merge"):
                continue
            items.append({
                "repo": repo,
                "message": msg,
                "date": c["commit"]["committer"]["date"],
                "url": f"https://github.com/{USER}/{repo}/commit/{c['sha']}",
            })
    items.sort(key=lambda i: i["date"], reverse=True)
    data = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": f"https://github.com/{USER}",
        "items": items[:MAX_ITEMS],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(OUT), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o644)
    os.replace(tmp, OUT)  # atomic: the old file stays if anything above fails
    print(f"wrote {len(data['items'])} items")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the previous file on any network or API error
        print("activity update failed:", e, file=sys.stderr)
        sys.exit(1)
