#!/usr/bin/env python3
"""Parse taodaily.io subnets category pages: title/permalink/date within 7-day window."""
import json, re, html

arts = []
for p in (1, 2, 3):
    raw = open(f"/tmp/taodaily/cat_{p}.html", encoding="utf-8", errors="replace").read()
    for chunk in raw.split("<article")[1:]:
        dt = re.search(r'datetime="(\d{4}-\d{2}-\d{2})T', chunk)
        m = re.search(
            r'<h\d[^>]*class="[^"]*(?:entry-title|post-title)[^"]*"[^>]*>\s*<a[^>]*href="(https://taodaily\.io/[^"]+)"[^>]*>(.*?)</a>',
            chunk, re.S)
        if not m:
            continue
        url, title = m.group(1), html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
        arts.append({"date": dt.group(1) if dt else None, "url": url, "title": title})

seen, uniq = set(), []
for a in arts:
    if a["url"] not in seen:
        seen.add(a["url"])
        uniq.append(a)

win = [a for a in uniq if a["date"] and "2026-12-16" <= a["date"] <= "2026-12-23"]
print(json.dumps(win, indent=1))
print("total unique:", len(uniq), "| in 7d window:", len(win))
