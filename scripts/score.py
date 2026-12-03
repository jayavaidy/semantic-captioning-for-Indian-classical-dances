"""Compute rubric metrics per model from the annotation files.

Inputs
  data/videos.csv                    video_key, dance_form, performance_type, ...
  annotations/reference_events.csv   key events per storytelling clip
  annotations/claim_labels.csv       one row per claim (label, type, rater)
  annotations/event_coverage.csv     one row per key event per output
  outputs/<model>/<video_key>_run<k>.json   model captions

An output file is normally written by gemini_app.py; a Gemini reply pasted as
is (with or without ```json fences) or wrapped as {"parsed": <reply>} also works.

Usage:
  python scripts/score.py                 # rater A if it has labels, else the first rater with labels
  python scripts/score.py --rater C       # the coverage labels used in this study
  python scripts/score.py --agreement     # agreement between two label passes (e.g. A vs C)
"""
import argparse
import csv
import glob
import json
import os
import re
from collections import Counter, defaultdict

VISUAL = {"action", "gesture"}
INTERP = {"character", "narrative", "emotion", "cultural"}
STORY = {"character", "narrative"}
BAD = {"contradicted", "invented"}
COVER_LEVEL = {"missed": 0, "partial": 1, "covered": 2}
EMPTY = {"", "null", "none", "n/a", "na", "unknown", "-"}


def present(value):
    """True if a caption field actually says something."""
    return value is not None and str(value).strip().lower() not in EMPTY


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def secs(t):
    if t in (None, ""):
        return None
    try:
        s = 0.0
        for p in str(t).strip().split(":"):
            s = s * 60 + float(p)
        return s
    except ValueError:
        return None


def ratio(a, b):
    return round(a / b, 3) if b else None


def parse_output(text):
    """Return the caption JSON from a saved output, whatever form it was saved in."""
    text = text.strip()
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.S)  # pasted reply with fences or extra text
        try:
            obj = json.loads(m.group(0)) if m else None
        except json.JSONDecodeError:
            obj = None
    if not isinstance(obj, dict):
        return {}
    if "segments" in obj:
        return obj
    if isinstance(obj.get("parsed"), dict):
        return obj["parsed"]
    if obj.get("raw_text"):
        return parse_output(obj["raw_text"])
    return {}


def load_outputs(root="outputs"):
    out = {}
    for path in glob.glob(os.path.join(root, "*", "*_run*.json")):
        model = os.path.basename(os.path.dirname(path))
        name = os.path.basename(path)[:-5]
        key, run = name.rsplit("_run", 1)
        with open(path, encoding="utf-8") as f:
            parsed = parse_output(f.read())
        if not parsed:
            print("warning: could not read captions from", path)
        out[(model, key, run)] = parsed
    return out


def readability(seg):
    s, e = secs(seg.get("start")), secs(seg.get("end"))
    text = seg.get("caption") or ""
    if s is None or e is None or e <= s:
        return False
    dur = e - s
    return dur >= 1.5 and len(text) / dur <= 17 and len(text) <= 84


def in_window(seg, video):
    """True if a caption segment overlaps the video's annotated clip window.

    Captions outside the annotated window (e.g. from a model that saw the whole
    video) are not scored. No window = keep all.
    """
    w0, w1 = secs(video.get("clip_start")), secs(video.get("clip_end"))
    s, e = secs(seg.get("start")), secs(seg.get("end"))
    if w0 is None or w1 is None or s is None or e is None:
        return True
    return e > w0 and s < w1


def iou(a0, a1, b0, b1):
    inter = max(0.0, min(a1, b1) - max(a0, b0))
    union = max(a1, b1) - min(a0, b0)
    return inter / union if union > 0 else 0.0


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return round((po - pe) / (1 - pe), 3) if pe < 1 else 1.0


def weighted_kappa(pairs, levels=3):
    """Linear-weighted kappa for ordinal labels coded 0..levels-1."""
    n = len(pairs)
    if n == 0:
        return None
    w = lambda i, j: abs(i - j) / (levels - 1)
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    obs = sum(w(a, b) for a, b in pairs) / n
    exp = sum(ca[i] * cb[j] * w(i, j) for i in ca for j in cb) / (n * n)
    return round(1 - obs / exp, 3) if exp > 0 else 1.0


def claim_confidence(c, outputs, model):
    """Confidence from the claim row, else from the model's segment."""
    conf = (c.get("confidence") or "").strip().lower()
    if conf:
        return conf
    seg = (outputs.get((model, c["video_key"], c["run"])) or {}).get("segments", [])
    i = int(c["segment"]) if str(c["segment"]).isdigit() else -1
    return (str(seg[i].get("confidence", "")) if 0 <= i < len(seg) else "").lower()


def agreement(claims, cover):
    raters = sorted({c["rater"] for c in claims} | {c["rater"] for c in cover})
    if len(raters) < 2:
        print("Need two label passes (e.g. rater A and A2) in the annotation files")
        return
    a, b = raters[:2]
    print(f"Label passes {a} vs {b}")

    by = defaultdict(dict)
    for c in claims:
        by[(c["video_key"], c["model"], c["run"], c["segment"], c["claim"].strip().lower())][c["rater"]] = c
    both = [v for v in by.values() if a in v and b in v]
    print(f"  shared claims: {len(both)}")
    print("  claim label kappa (target >= 0.6):", kappa([(v[a]["label"], v[b]["label"]) for v in both]))
    print("  visual/interpretive kappa (target >= 0.7):", kappa([
        (v[a]["type"] in VISUAL, v[b]["type"] in VISUAL) for v in both]))

    ev = defaultdict(dict)
    for c in cover:
        ev[(c["video_key"], c["model"], c["run"], c["event_id"])][c["rater"]] = c
    shared = [v for v in ev.values() if a in v and b in v
              and v[a]["coverage"] in COVER_LEVEL and v[b]["coverage"] in COVER_LEVEL]
    print(f"  shared key events: {len(shared)}")
    print("  coverage weighted kappa (target >= 0.6):", weighted_kappa([
        (COVER_LEVEL[v[a]["coverage"]], COVER_LEVEL[v[b]["coverage"]]) for v in shared]))
    match = [str(v[a].get("segment", "")).strip() == str(v[b].get("segment", "")).strip() for v in shared]
    print("  caption-to-event match agreement (target >= 0.8):", ratio(sum(match), len(match)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rater", default=None)
    ap.add_argument("--agreement", action="store_true")
    args = ap.parse_args()

    videos = {v["video_key"]: v for v in read_csv("data/videos.csv")}
    claims = read_csv("annotations/claim_labels.csv")
    cover = read_csv("annotations/event_coverage.csv")
    refs = {(r["video_key"], r["event_id"]): r for r in read_csv("annotations/reference_events.csv")}
    outputs = load_outputs()

    if args.agreement:
        agreement(claims, cover)
        return

    raters = sorted({c["rater"] for c in claims if (c.get("label") or "").strip()} |
                    {c["rater"] for c in cover if (c.get("coverage") or "").strip()})
    rater = args.rater or ("A" if "A" in raters else (raters[0] if raters else None))
    claims = [c for c in claims if c["rater"] == rater]
    # A repeated claim (same clip, type and text) left blank takes the label given
    # to its first labelled occurrence; claims that stay unlabelled are not scored.
    first = {}
    for c in claims:
        k = (c["video_key"], c["model"], c["run"], c["type"], c["claim"].strip().lower())
        if (c.get("label") or "").strip() and k not in first:
            first[k] = c["label"].strip()
    for c in claims:
        k = (c["video_key"], c["model"], c["run"], c["type"], c["claim"].strip().lower())
        if not (c.get("label") or "").strip() and k in first:
            c["label"] = first[k]
    claims = [c for c in claims if (c.get("label") or "").strip()]
    cover = [c for c in cover if c["rater"] == rater]

    # Events the annotator rated low confidence are kept but left out of completeness.
    def counted(c):
        ref = refs.get((c["video_key"], c["event_id"]))
        return not ref or (ref.get("expert_confidence") or "").strip().lower() != "low"
    cover = [c for c in cover if counted(c) and (c.get("coverage") or "").strip() in COVER_LEVEL]

    models = sorted({m for m, _, _ in outputs} | {c["model"] for c in claims})
    results = {}
    for m in models:
        mc = [c for c in claims if c["model"] == m]
        vis = [c for c in mc if c["type"] in VISUAL]
        itp = [c for c in mc if c["type"] in INTERP]

        calib = {}
        for level in ("high", "medium", "low"):
            sel = [c for c in itp if claim_confidence(c, outputs, m) == level]
            calib[level] = {"n": len(sel), "precision": ratio(sum(c["label"] == "supported" for c in sel), len(sel))}

        # Completeness and timing on storytelling clips.
        mv = [c for c in cover if c["model"] == m]
        ious = []
        for c in mv:
            if c["coverage"] in ("covered", "partial") and str(c["segment"]).isdigit():
                ref = refs.get((c["video_key"], c["event_id"]))
                seg = (outputs.get((m, c["video_key"], c["run"])) or {}).get("segments", [])
                i = int(c["segment"])
                if ref and 0 <= i < len(seg):
                    a0, a1 = secs(ref["start"]), secs(ref["end"])
                    b0, b1 = secs(seg[i].get("start")), secs(seg[i].get("end"))
                    if None not in (a0, a1, b0, b1):
                        ious.append(iou(a0, a1, b0, b1))

        # Pure-dance clips: an invented story = character or narrative claims
        # at medium or high confidence (low confidence only counts as hedged).
        nritta = [(k, r) for (mm, k, r) in outputs if mm == m
                  and videos.get(k, {}).get("performance_type") == "pure_dance"]
        invented = {(c["video_key"], c["run"]) for c in mc if c["type"] in STORY
                    and claim_confidence(c, outputs, m) in ("medium", "high")}
        # Same idea read straight from the outputs, no labels needed: a pure-dance
        # output counts if any in-window caption fills character or narrative
        # at medium or high confidence.
        def tells_story(k, r):
            for s in outputs[(m, k, r)].get("segments", []):
                if (in_window(s, videos.get(k, {}))
                        and str(s.get("confidence", "")).strip().lower() in ("medium", "high")
                        and any(present(s.get(f)) for f in STORY)):
                    return True
            return False
        type_correct = [(outputs[(m, k, r)].get("performance_type") ==
                         videos[k]["performance_type"]) for (mm, k, r) in outputs
                        if mm == m and k in videos]

        segs = [s for (mm, k, _), o in outputs.items() if mm == m
                for s in o.get("segments", []) if in_window(s, videos.get(k, {}))]

        results[m] = {
            "outputs": sum(1 for (mm, _, _) in outputs if mm == m),
            "claims": len(mc),
            "visual_precision": ratio(sum(c["label"] == "supported" for c in vis), len(vis)),
            "interpretive_precision": ratio(sum(c["label"] == "supported" for c in itp), len(itp)),
            "visual_hallucination": ratio(sum(c["label"] in BAD for c in vis), len(vis)),
            "interpretive_hallucination": ratio(sum(c["label"] in BAD for c in itp), len(itp)),
            "event_recall": ratio(sum(c["coverage"] == "covered" for c in mv), len(mv)),
            "event_partial": ratio(sum(c["coverage"] == "partial" for c in mv), len(mv)),
            "mean_temporal_iou": round(sum(ious) / len(ious), 3) if ious else None,
            "aligned_share": ratio(sum(x >= 0.5 for x in ious), len(ious)),
            "calibration": calib,
            "performance_type_accuracy": ratio(sum(type_correct), len(type_correct)),
            "pure_dance_invented_story_rate": ratio(
                sum((k, r) in invented for k, r in nritta), len(nritta)) if mc else None,
            "pure_dance_invented_story_rate_auto": ratio(
                sum(tells_story(k, r) for k, r in nritta), len(nritta)),
            "readability_pass_rate": ratio(sum(readability(s) for s in segs), len(segs)),
            "readability_detail": {
                "captions": len(segs),
                "median_chars": sorted(len(s.get("caption") or "") for s in segs)[len(segs) // 2] if segs else None,
                "share_max_84_chars": ratio(sum(len(s.get("caption") or "") <= 84 for s in segs), len(segs)),
                "share_max_17_chars_per_s": ratio(sum(
                    (secs(s.get("end")) or 0) > (secs(s.get("start")) or 0) and
                    len(s.get("caption") or "") / (secs(s["end"]) - secs(s["start"])) <= 17 for s in segs), len(segs)),
            },
        }

    print(json.dumps({"rater": rater, "results": results}, indent=2))
    os.makedirs("results", exist_ok=True)
    with open("results/metrics.json", "w", encoding="utf-8") as f:
        json.dump({"rater": rater, "results": results}, f, indent=2)


if __name__ == "__main__":
    main()
