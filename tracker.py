"""Steam Arabic Tracker.

Counts how many games on Steam support Arabic, how that changes week to week,
and which popular games still don't have it. Standard library only.

Run:  python tracker.py
Writes data/ (csv + json), README numbers and docs/data.json.
"""

import csv
import datetime as dt
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
SEARCH = "https://store.steampowered.com/search/results/"
UA = "Mozilla/5.0 (steam-arabic-tracker; +https://github.com/huroofloc/steam-arabic-tracker)"
PAGE = 100
PAUSE = 2.5  # seconds between requests, keeps us polite

# Steam store tag ids
TAGS = {
    "Action": 19, "Adventure": 21, "RPG": 122, "Strategy": 9,
    "Simulation": 599, "Casual": 597, "Puzzle": 1664, "Horror": 1667,
    "Sports": 701, "Racing": 699, "Visual Novel": 3799, "Indie": 492,
}

ITEM_RE = re.compile(
    r'data-ds-appid="(\d+)".*?<span class="title">([^<]*)</span>.*?'
    r'search_released[^>]*>\s*([^<]*?)\s*<', re.S)


def search(start=0, count=PAGE, retries=4, **params):
    q = {"query": "", "start": start, "count": count, "category1": 998,
         "infinite": 1, "ndl": 1, "cc": "us", "l": "english",
         "sort_by": "Released_DESC"}
    q.update(params)
    url = SEARCH + "?" + urllib.parse.urlencode(q)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.loads(r.read().decode("utf-8"))
            time.sleep(PAUSE)
            items = [(int(a), html.unescape(n).strip(), rel.strip())
                     for a, n, rel in ITEM_RE.findall(d.get("results_html", ""))]
            return int(d.get("total_count") or 0), items
        except Exception as e:  # network hiccup or rate limit
            wait = 10 * (attempt + 1)
            print(f"  retry in {wait}s ({e})", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Steam search failed: " + url)


def total(**params):
    return search(count=1, **params)[0]


def parse_date(s):
    for fmt in ("%b %d, %Y", "%d %b, %Y", "%b %Y", "%Y"):
        try:
            return dt.datetime.strptime(" ".join(s.split()), fmt).date()
        except ValueError:
            pass
    return None


def all_items(**params):
    n, first = search(start=0, **params)
    items = list(first)
    for start in range(PAGE, n, PAGE):
        items += search(start=start, **params)[1]
        print(f"  {len(items)}/{n}", file=sys.stderr)
    seen, out = set(), []
    for it in items:
        if it[0] not in seen:
            seen.add(it[0])
            out.append(it)
    return out


def recent_share(days=30):
    """Share of games released in the last `days` days that support Arabic."""
    cutoff = dt.date.today() - dt.timedelta(days=days)
    counts = {}
    for key, extra in (("all", {}), ("arabic", {"supportedlang": "arabic"})):
        n, start = 0, 0
        while True:
            _, items = search(start=start, **extra)
            if not items:
                break
            dates = [parse_date(r) for _, _, r in items]
            n += sum(1 for d in dates if d and cutoff <= d <= dt.date.today())
            known = [d for d in dates if d]
            if known and min(known) < cutoff:
                break
            start += PAGE
        counts[key] = n
    return counts["all"], counts["arabic"]


def read_ids(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8", newline="") as f:
        return {int(r["appid"]): r for r in csv.DictReader(f)}


def main():
    os.makedirs(DATA, exist_ok=True)
    today = dt.date.today().isoformat()
    print("totals...", file=sys.stderr)
    released = total()
    released_ar = total(supportedlang="arabic")
    top_total = total(filter="globaltopsellers")
    top_ar = total(filter="globaltopsellers", supportedlang="arabic")

    print("last 30 days...", file=sys.stderr)
    r30, r30_ar = recent_share(30)

    print("genres...", file=sys.stderr)
    genres = []
    for name, tag in TAGS.items():
        t = total(tags=tag)
        a = total(tags=tag, supportedlang="arabic")
        genres.append({"genre": name, "games": t, "arabic": a,
                       "share": round(100 * a / t, 2) if t else 0})
    genres.sort(key=lambda g: -g["share"])

    print("top sellers without Arabic...", file=sys.stderr)
    top_ar_ids = {i[0] for i in all_items(filter="globaltopsellers",
                                          supportedlang="arabic", sort_by="")}
    top_list = []
    start = 0
    while len(top_list) < 50 and start < 1000:
        _, items = search(start=start, filter="globaltopsellers", sort_by="")
        if not items:
            break
        for rank, (appid, name, _) in enumerate(items, start + 1):
            if appid not in top_ar_ids and len(top_list) < 50:
                top_list.append({"rank": rank, "appid": appid, "name": name})
        start += PAGE
    top100_ar = 0
    _, first100 = search(start=0, filter="globaltopsellers", sort_by="")
    top100_ar = sum(1 for a, _, _ in first100 if a in top_ar_ids)

    print("full Arabic list...", file=sys.stderr)
    games_path = os.path.join(DATA, "arabic_games.csv")
    before = read_ids(games_path)
    games = all_items(supportedlang="arabic")
    new_games = [g for g in games if before and g[0] not in before]
    with open(games_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["appid", "name", "release_date", "first_seen"])
        for appid, name, rel in games:
            seen = before.get(appid, {}).get("first_seen", today)
            w.writerow([appid, name, rel, seen])

    per_year = {}
    for _, _, rel in games:
        d = parse_date(rel)
        if d:
            per_year[d.year] = per_year.get(d.year, 0) + 1

    hist_path = os.path.join(DATA, "history.csv")
    fields = ["date", "released_games", "arabic_games", "arabic_share",
              "top_sellers", "top_sellers_arabic", "top100_arabic",
              "last30_released", "last30_arabic"]
    row = {"date": today, "released_games": released, "arabic_games": released_ar,
           "arabic_share": round(100 * released_ar / released, 2),
           "top_sellers": top_total, "top_sellers_arabic": top_ar,
           "top100_arabic": top100_ar,
           "last30_released": r30, "last30_arabic": r30_ar}
    rows = []
    if os.path.exists(hist_path):
        with open(hist_path, encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != today]
    rows.append(row)
    with open(hist_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    summary = {
        "updated": today,
        "current": row,
        "genres": genres,
        "per_year": dict(sorted(per_year.items())),
        "top_sellers_without_arabic": top_list,
        "new_this_run": [{"appid": a, "name": n, "release_date": r}
                         for a, n, r in new_games][:200],
        "history": rows,
    }
    with open(os.path.join(DATA, "latest.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "data.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, separators=(",", ":"))
    update_readme(summary)
    print(json.dumps(row), file=sys.stderr)


def update_readme(s):
    path = os.path.join(ROOT, "README.md")
    if not os.path.exists(path):
        return
    c = s["current"]
    lines = [
        f"_Last update: {s['updated']}_",
        "",
        "| | Games | With Arabic | Share |",
        "|---|---:|---:|---:|",
        f"| All released games | {int(c['released_games']):,} | {int(c['arabic_games']):,} | {float(c['arabic_share']):.1f}% |",
        f"| Global top sellers | {int(c['top_sellers']):,} | {int(c['top_sellers_arabic']):,} | {100*int(c['top_sellers_arabic'])/max(1,int(c['top_sellers'])):.1f}% |",
        f"| Top 100 sellers | 100 | {int(c['top100_arabic'])} | {int(c['top100_arabic'])}% |",
        f"| Released in the last 30 days | {int(c['last30_released']):,} | {int(c['last30_arabic']):,} | {100*int(c['last30_arabic'])/max(1,int(c['last30_released'])):.1f}% |",
        "",
        "**Arabic share by genre**",
        "",
        "| Genre | Games | With Arabic | Share |",
        "|---|---:|---:|---:|",
    ] + [f"| {g['genre']} | {g['games']:,} | {g['arabic']:,} | {g['share']:.1f}% |" for g in s["genres"]] + [
        "",
        "**Best sellers that still don't support Arabic** (top 10)",
        "",
    ] + [f"{i}. [{t['name']}](https://store.steampowered.com/app/{t['appid']}/) (#{t['rank']} in global top sellers)"
         for i, t in enumerate(s["top_sellers_without_arabic"][:10], 1)]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"(<!-- STATS:START -->).*?(<!-- STATS:END -->)",
                  lambda m: m.group(1) + "\n" + "\n".join(lines) + "\n" + m.group(2),
                  text, flags=re.S)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
