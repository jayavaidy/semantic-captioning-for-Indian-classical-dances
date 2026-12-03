"""Search YouTube for candidate videos per dance form and performance type.

Uses the YouTube Data API v3 (free key from Google Cloud Console; each search
costs 100 of the 10,000 daily quota units). Writes data/candidates.csv, sorted
by dance form, then storytelling before pure_dance. Videos that have a caption
track are dropped automatically. Burned-in on-screen text cannot be detected
here, so every candidate must still be checked by eye.

Usage:
    set YOUTUBE_API_KEY=...        (PowerShell: $env:YOUTUBE_API_KEY="...")
    python scripts/find_videos.py --per-query 15
"""
import argparse
import csv
import os
import re
import sys

import requests

API = "https://www.googleapis.com/youtube/v3"

# Search terms use piece types that are conventionally storytelling (abhinaya)
# or pure rhythmic dance (nritta) in each form.
QUERIES = {
    "Bharatanatyam": {
        "storytelling": ["Bharatanatyam padam abhinaya", "Bharatanatyam javali abhinaya", "Bharatanatyam varnam abhinaya"],
        "pure_dance": ["Bharatanatyam alarippu", "Bharatanatyam jathiswaram", "Bharatanatyam thillana"],
    },
    "Kathak": {
        "storytelling": ["Kathak thumri bhav", "Kathak abhinaya kavitt", "Kathak gat bhav"],
        "pure_dance": ["Kathak tatkar tukda", "Kathak teentaal nritta", "Kathak chakkar tihai"],
    },
    "Kathakali": {
        "storytelling": ["Kathakali padam Nalacharitham", "Kathakali Kalyanasougandhikam", "Kathakali Duryodhana vadham"],
        "pure_dance": ["Kathakali kalasam", "Kathakali purappadu", "Kathakali thodayam"],
    },
    "Kuchipudi": {
        "storytelling": ["Kuchipudi Bhama Kalapam", "Kuchipudi abhinaya padam", "Kuchipudi Krishna Shabdam"],
        "pure_dance": ["Kuchipudi tarangam", "Kuchipudi jathiswaram", "Kuchipudi thillana"],
    },
    "Odissi": {
        "storytelling": ["Odissi ashtapadi abhinaya Gita Govinda", "Odissi abhinaya Kelucharan", "Odissi Dashavatar"],
        "pure_dance": ["Odissi pallavi", "Odissi batu nritya", "Odissi mangalacharan"],
    },
    "Manipuri": {
        "storytelling": ["Manipuri Ras Leela dance", "Manipuri abhinaya Radha Krishna", "Manipuri Vasanta Ras"],
        "pure_dance": ["Manipuri Pung Cholom", "Manipuri Dhol Cholom", "Manipuri nritta"],
    },
    "Mohiniattam": {
        "storytelling": ["Mohiniattam padam", "Mohiniattam varnam abhinaya", "Mohiniattam ashtapadi"],
        "pure_dance": ["Mohiniattam cholkettu", "Mohiniattam jathiswaram", "Mohiniattam thillana"],
    },
    "Sattriya": {
        "storytelling": ["Sattriya Krishna abhinaya", "Sattriya Ankiya Nat dance", "Sattriya Gosai Prabesh"],
        "pure_dance": ["Sattriya Chali Nach", "Sattriya Jhumura", "Sattriya Ramdani"],
    },
}


def iso_duration_to_s(d):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return None
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def search(key, q, n):
    r = requests.get(f"{API}/search", params={
        "key": key, "q": q, "part": "snippet", "type": "video",
        "maxResults": min(n, 50), "videoEmbeddable": "true",
    }, timeout=30)
    r.raise_for_status()
    return [it["id"]["videoId"] for it in r.json().get("items", [])]


def details(key, ids):
    out = {}
    for i in range(0, len(ids), 50):
        r = requests.get(f"{API}/videos", params={
            "key": key, "id": ",".join(ids[i:i + 50]),
            "part": "snippet,contentDetails,status",
        }, timeout=30)
        r.raise_for_status()
        for it in r.json().get("items", []):
            out[it["id"]] = it
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-query", type=int, default=15)
    ap.add_argument("--min-seconds", type=int, default=60)
    ap.add_argument("--max-seconds", type=int, default=1800)
    ap.add_argument("--out", default="data/candidates.csv")
    args = ap.parse_args()

    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY first.")

    rows, seen = [], set()
    for form, types in QUERIES.items():
        for ptype in ("storytelling", "pure_dance"):
            for q in types[ptype]:
                ids = [v for v in search(key, q, args.per_query) if v not in seen]
                for vid, it in details(key, ids).items():
                    cd, sn = it["contentDetails"], it["snippet"]
                    dur = iso_duration_to_s(cd.get("duration"))
                    if cd.get("caption") == "true":
                        continue  # has a caption track: excluded by design
                    if it["status"].get("privacyStatus") != "public":
                        continue
                    if dur is None or not (args.min_seconds <= dur <= args.max_seconds):
                        continue
                    seen.add(vid)
                    rows.append({
                        "dance_form": form, "performance_type": ptype, "query": q,
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "title": sn["title"], "channel": sn["channelTitle"],
                        "duration_s": dur, "has_caption_track": "false",
                        "checked_no_onscreen_text": "", "keep": "",
                    })

    order = {f: i for i, f in enumerate(QUERIES)}
    rows.sort(key=lambda r: (order[r["dance_form"]], r["performance_type"] != "storytelling"))
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["url"])
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} candidates to {args.out}")


if __name__ == "__main__":
    main()
