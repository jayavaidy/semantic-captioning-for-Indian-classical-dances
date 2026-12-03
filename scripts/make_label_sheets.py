"""Pre-fill the hand-labelling sheets from model outputs, so you only type labels.

For every output of a clip that has key events (the full-rubric clips), it adds:
  annotations/claim_labels.csv    one row per claim, taken from each in-window
                                  caption's fields: character -> character,
                                  narrative -> narrative, emotion -> emotion,
                                  the first visual cue -> gesture (a sample; change
                                  to action if it is body movement or footwork;
                                  --visual-per-caption 0 adds every cue)
  annotations/event_coverage.csv  one row per key event, with the event's action
                                  and meaning, the full text of every caption
                                  that overlaps it in time (`overlapping_captions`),
                                  and the caption that overlaps it most
                                  pre-filled as `segment`

You then fill `label` (supported / unverifiable / contradicted / invented),
`event_id` where a claim matches a key event, and `coverage` (covered /
partial / missed) with a short reason in `judge_note`. If a caption says
something its fields do not, add a row.

Existing rows are kept; rows already present are not added twice, so it is
safe to run again after new outputs arrive. Pure-dance clips need no sheets:
score.py measures invented stories on them automatically.

Usage:
  python scripts/make_label_sheets.py                  # run 1 of every model, rater A
  python scripts/make_label_sheets.py --model gemini
  python scripts/make_label_sheets.py --rater A2 --only bha_s02 odi_s01   # self-agreement pass
"""
import argparse
import csv
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import in_window, iou, parse_output, present, read_csv, secs  # noqa: E402

CLAIM_COLS = ["video_key", "model", "run", "rater", "segment", "start", "end", "caption",
              "claim", "type", "label", "event_id", "confidence"]
COVER_COLS = ["video_key", "model", "run", "rater", "event_id", "event_start", "event_end",
              "event_interpretation", "event_action", "overlapping_captions", "coverage",
              "segment", "judge_note"]


def describe(i, s):
    """One caption as text for the coverage sheet: number, times, caption, fields."""
    fields = "; ".join(f"{f}: {s[f]}" for f in ("character", "narrative") if present(s.get(f)))
    return f"[{i}] {s.get('start', '')}-{s.get('end', '')}: {s.get('caption', '')}" + (
        f" ({fields})" if fields else "")

def merge(path, cols, new_rows, key):
    old = read_csv(path)
    have = {key(r) for r in old}
    added = [r for r in new_rows if key(r) not in have]
    cols = cols + [c for c in (old[0].keys() if old else []) if c not in cols]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(old + added)
    return len(added)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="only this model folder, e.g. gemini")
    ap.add_argument("--run", default="1", help="which run to label (default 1)")
    ap.add_argument("--rater", default="A")
    ap.add_argument("--only", nargs="*", help="video keys")
    ap.add_argument("--visual-per-caption", type=int, default=1,
                    help="visual cues to label per caption (default 1 = sample the first; 0 = all)")
    args = ap.parse_args()

    videos = {v["video_key"]: v for v in read_csv("data/videos.csv")}
    events = {}
    for e in read_csv("annotations/reference_events.csv"):
        events.setdefault(e["video_key"], []).append(e)

    claims, cover, skipped = [], [], set()
    for path in sorted(glob.glob(os.path.join("outputs", "*", f"*_run{args.run}.json"))):
        model = os.path.basename(os.path.dirname(path))
        key = os.path.basename(path)[:-5].rsplit("_run", 1)[0]
        if (args.model and model != args.model) or (args.only and key not in args.only):
            continue
        if key not in events:
            skipped.add(key)
            continue
        with open(path, encoding="utf-8") as f:
            parsed = parse_output(f.read())
        segs = parsed.get("segments", [])
        base = {"video_key": key, "model": model, "run": args.run, "rater": args.rater}

        for i, s in enumerate(segs):
            if not in_window(s, videos.get(key, {})):
                continue
            seg = {**base, "segment": i, "start": s.get("start", ""), "end": s.get("end", ""),
                   "caption": s.get("caption", ""), "confidence": s.get("confidence", "")}
            for field in ("character", "narrative", "emotion"):
                if present(s.get(field)):
                    claims.append({**seg, "claim": str(s[field]).strip(), "type": field})
            cues = s.get("visual_cues") or []
            if isinstance(cues, str):
                cues = [c.strip() for c in cues.split(";")]
            cues = [c for c in cues if present(c)]
            if args.visual_per_caption > 0:
                cues = cues[:args.visual_per_caption]
            for cue in cues:
                if present(cue):
                    claims.append({**seg, "claim": str(cue).strip(), "type": "gesture"})

        for e in events[key]:
            a0, a1 = secs(e["start"]), secs(e["end"])
            best, best_iou, overlapping = "", 0.0, []
            for i, s in enumerate(segs):
                b0, b1 = secs(s.get("start")), secs(s.get("end"))
                if None not in (a0, a1, b0, b1):
                    x = iou(a0, a1, b0, b1)
                    if x > 0:
                        overlapping.append(describe(i, s))
                    if x > best_iou:
                        best, best_iou = i, x
            cover.append({**base, "event_id": e["event_id"], "event_start": e["start"],
                          "event_end": e["end"], "event_interpretation": e["interpretation"],
                          "event_action": e.get("visible_action", ""),
                          "overlapping_captions": " || ".join(overlapping), "segment": best})

    n1 = merge("annotations/claim_labels.csv", CLAIM_COLS, claims,
               lambda r: (r["video_key"], r["model"], str(r["run"]), r["rater"],
                          str(r["segment"]), r["claim"].strip().lower()))
    n2 = merge("annotations/event_coverage.csv", COVER_COLS, cover,
               lambda r: (r["video_key"], r["model"], str(r["run"]), r["rater"], r["event_id"]))
    print(f"added {n1} claim rows to annotations/claim_labels.csv")
    print(f"added {n2} key-event rows to annotations/event_coverage.csv")
    if skipped:
        print(f"no key events yet (skipped): {', '.join(sorted(skipped))}")


if __name__ == "__main__":
    main()
