"""Rank data/candidates.csv into a short list to check by eye.

Drops obvious non-performances (tutorials, classes, talks, shorts), prefers
videos 2-15 minutes long whose title names the piece type searched for, keeps
at most one video per channel per form and type, and writes the top N per
form and type to data/shortlist.csv.

Usage:
  python scripts/shortlist.py                     # 10 storytelling + 5 pure dance per form
  python scripts/shortlist.py --story 8 --pure 4
"""
import argparse
import csv
import os
import re

SKIP = re.compile(
    r"tutorial|lesson|learn|class\b|classes|workshop|how to|step[s ]|practice|beginner|"
    r"#shorts|\bshorts\b|\breel|lecture|demonstration|demo\b|explain|interview|documentary|"
    r"talk\b|podcast|webinar|audition|online course|exercise|warm ?up|reaction|vlog|cover\b",
    re.I)


def score(row):
    title = row["title"].lower()
    dur = float(row.get("duration_s") or 0)
    s = 0.0
    if 120 <= dur <= 900:
        s += 2
    elif dur <= 1200:
        s += 1
    # the searched piece type appears in the title
    for word in re.findall(r"[a-z]+", (row.get("query") or "").lower()):
        if len(word) > 4 and word not in row["dance_form"].lower() and word in title:
            s += 1
    if "performance" in title or "recital" in title:
        s += 0.5
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="data/candidates.csv")
    ap.add_argument("--out", default="data/shortlist.csv")
    ap.add_argument("--story", type=int, default=10)
    ap.add_argument("--pure", type=int, default=5)
    args = ap.parse_args()

    with open(args.src, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    groups = {}
    for r in rows:
        if SKIP.search(r["title"]):
            continue
        groups.setdefault((r["dance_form"], r["performance_type"]), []).append(r)

    out = []
    for (form, ptype), items in groups.items():
        items.sort(key=score, reverse=True)
        limit = args.story if ptype == "storytelling" else args.pure
        seen_channels, picked = set(), []
        for r in items:
            if r["channel"] in seen_channels:
                continue
            seen_channels.add(r["channel"])
            picked.append(r)
            if len(picked) == limit:
                break
        out.extend(picked)

    forms = list(dict.fromkeys(r["dance_form"] for r in rows))
    out.sort(key=lambda r: (forms.index(r["dance_form"]), r["performance_type"] != "storytelling"))
    fields = ["dance_form", "performance_type", "title", "url", "channel", "duration_s",
              "checked_no_onscreen_text", "keep", "clip_start", "clip_end", "notes"]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in out:
            w.writerow({**r, "clip_start": "", "clip_end": "", "notes": ""})

    counts = {}
    for r in out:
        counts[(r["dance_form"], r["performance_type"])] = counts.get((r["dance_form"], r["performance_type"]), 0) + 1
    for k in sorted(counts):
        print(f"{k[0]:<14} {k[1]:<13} {counts[k]}")
    print(f"wrote {args.out}: {len(out)} videos (from {len(rows)} candidates)")


if __name__ == "__main__":
    main()
