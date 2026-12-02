#!/usr/bin/env python3
"""Find recent items in The Token Reporter's last 30 days, by topic.

Downloads https://tokenreporter.ai/recent.json (hundreds of items, too many
to read whole) and prints only the items that match, newest first, as
compact JSON, one item per line. Read-only; it sends nothing but the
download request.

Usage:
  python3 find.py --topic mcp                      # anything on MCP, last 30 days
  python3 find.py --topic "claude code" cursor --days 14
  python3 find.py --persona developer founder --days 7 --limit 15
  python3 find.py --topic ollama --kind repo model

--topic   words or phrases; an item matches if any of them appears in its
          title, summary, topics, the tools/languages/libraries it applies
          to, or its action lines (case-insensitive, whole words).
--days    only items seen in the last N days (default 30).
--persona only items with an action for one of these persona ids.
--kind    story, repo, model, video, short, event.
--limit   at most N items (default 12).
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.request

URL = "https://tokenreporter.ai/recent.json"
# Used when the 30-day file cannot be fetched (it has the same shape).
FALLBACK_URL = "https://tokenreporter.ai/week.json"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "token-reporter-skill"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def text_of(item):
    info = item.get("info") or {}
    sig = info.get("signals") or {}
    app = info.get("applies_to") or {}
    parts = [item.get("title", ""), info.get("summary", ""), " ".join(sig.get("topics") or [])]
    for k in ("tools", "languages", "libraries", "platforms"):
        parts.append(" ".join(app.get(k) or []))
    parts += [f.get("line", "") for f in item.get("for") or []]
    parts += [info.get("update_of") or "", " ".join(info.get("alternative_to") or [])]
    return " ".join(parts).lower().replace("-", " ")


def matches(item, topics):
    if not topics:
        return True
    hay = text_of(item)
    for t in topics:
        t = t.lower().replace("-", " ").strip()
        if t and re.search(r"(?<![a-z0-9])" + re.escape(t) + r"(?![a-z0-9])", hay):
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description="Find recent Token Reporter items by topic.")
    ap.add_argument("--topic", nargs="*", default=[])
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--persona", nargs="*", default=[])
    ap.add_argument("--kind", nargs="*", default=[])
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--url", default=URL)
    a = ap.parse_args()

    fallback = None
    try:
        data = fetch(a.url)
    except Exception as e:  # noqa: BLE001
        if a.url != URL:
            print(json.dumps({"error": f"could not fetch {a.url}: {e}"}))
            return 1
        try:
            data = fetch(FALLBACK_URL)
            fallback = f"{a.url} unavailable ({e}); searched {FALLBACK_URL}, the last 7 days only"
        except Exception as e2:  # noqa: BLE001
            print(json.dumps({"error": f"could not fetch {a.url} ({e}) or {FALLBACK_URL} ({e2})"}))
            return 1

    today = data.get("edition_date") or dt.date.today().isoformat()
    since = (dt.date.fromisoformat(today) - dt.timedelta(days=max(a.days, 1) - 1)).isoformat()
    out = []
    for it in data.get("items", []):
        if it.get("last_seen", "") < since:
            continue
        if a.kind and it.get("kind") not in a.kind:
            continue
        if a.persona and not any(f.get("p") in a.persona for f in it.get("for") or []):
            continue
        if not matches(it, a.topic):
            continue
        out.append(it)
    out.sort(key=lambda i: (i.get("last_seen", ""), i.get("best_rank", 0)), reverse=True)

    head = {"edition_date": today, "since": since, "matched": len(out), "shown": min(len(out), a.limit)}
    if fallback:
        head["fallback"] = fallback
    print(json.dumps(head))
    for it in out[: a.limit]:
        if a.persona:
            it = {**it, "for": [f for f in it.get("for") or [] if f.get("p") in a.persona] or it.get("for")}
        print(json.dumps(it, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
