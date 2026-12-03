"""Turn model caption outputs (JSON) into .srt subtitle files, and optionally
burn them into the downloaded clip so the captions show on the video.

Reads   outputs/<model>/<video_key>_run<k>.json   (any form score.py accepts,
        including a Gemini app reply pasted as is)
Writes  subtitles/<model>/<video_key>_run<k>.srt
Burns   videos/captioned/<video_key>_<model>_run<k>.mp4   (with --burn)

Times:
  By default the .srt keeps the model's times, which are measured from the
  start of the full YouTube video, and drops captions outside the clip window.
  Use --clip-times when playing the downloaded clip (videos/<key>.mp4 from
  download_clips.py starts at clip_start), so subtitles line up with it.
  --burn always uses clip times.

Usage:
  python scripts/to_srt.py                              # every output
  python scripts/to_srt.py --only odi_s01               # one clip
  python scripts/to_srt.py --clip-times                 # times for the cut clip
  python scripts/to_srt.py --only odi_s01 --burn        # needs ffmpeg + the clip
  python scripts/to_srt.py --details                    # add character + confidence

To watch without burning: open videos/<key>.mp4 in VLC and drag the
--clip-times .srt onto it (or use the full YouTube video with the default .srt).
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import parse_output, read_csv, secs  # noqa: E402

LINE = 42  # characters per subtitle line


def srt_time(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def caption_text(seg, details):
    text = (seg.get("caption") or "").strip()
    if details:
        extra = []
        if seg.get("character"):
            extra.append(str(seg["character"]))
        if seg.get("confidence"):
            extra.append(f"confidence: {seg['confidence']}")
        if extra:
            text += " [" + "; ".join(extra) + "]"
    return "\n".join(textwrap.wrap(text, LINE)) or "(no caption)"


def build_srt(parsed, video, clip_times, details):
    w0, w1 = secs(video.get("clip_start")), secs(video.get("clip_end"))
    has_window = w0 is not None and w1 is not None
    entries = []
    for seg in parsed.get("segments", []):
        s, e = secs(seg.get("start")), secs(seg.get("end"))
        if s is None or e is None or e <= s:
            continue
        if has_window:
            if e <= w0 or s >= w1:
                continue  # outside the annotated window
            s, e = max(s, w0), min(e, w1)
            if clip_times:
                s, e = s - w0, e - w0
        entries.append((s, e, caption_text(seg, details)))
    entries.sort(key=lambda x: x[0])
    blocks = [f"{i}\n{srt_time(s)} --> {srt_time(e)}\n{text}\n"
              for i, (s, e, text) in enumerate(entries, 1)]
    return "\n".join(blocks), len(entries)


def burn(srt_path, clip_path, dest):
    if not shutil.which("ffmpeg"):
        print("  ffmpeg not found; install it (winget install Gyan.FFmpeg) to burn captions")
        return
    if not os.path.exists(clip_path):
        print(f"  missing {clip_path}; run download_clips.py first")
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    # ffmpeg's subtitles filter needs forward slashes and an escaped drive colon.
    sub = os.path.abspath(srt_path).replace("\\", "/").replace(":", "\\:")
    style = "FontSize=20,Outline=2,MarginV=30"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", clip_path,
           "-vf", f"subtitles='{sub}':force_style='{style}'",
           "-c:a", "copy", dest]
    if subprocess.run(cmd).returncode == 0:
        print("  burned", dest)
    else:
        print("  ffmpeg failed for", clip_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outputs", default="outputs")
    ap.add_argument("--videos", default="videos")
    ap.add_argument("--subs", default="subtitles")
    ap.add_argument("--only", nargs="*", help="video keys")
    ap.add_argument("--model", help="only this model folder, e.g. gemini")
    ap.add_argument("--clip-times", action="store_true",
                    help="times relative to clip_start (for the downloaded clip)")
    ap.add_argument("--details", action="store_true",
                    help="append character and confidence to each caption")
    ap.add_argument("--burn", action="store_true",
                    help="also burn the captions into videos/<key>.mp4")
    args = ap.parse_args()

    videos = {v["video_key"]: v for v in read_csv("data/videos.csv")}
    paths = sorted(glob.glob(os.path.join(args.outputs, "*", "*_run*.json")))
    done = 0
    for path in paths:
        model = os.path.basename(os.path.dirname(path))
        name = os.path.basename(path)[:-5]
        key, run = name.rsplit("_run", 1)
        if (args.only and key not in args.only) or (args.model and model != args.model):
            continue
        with open(path, encoding="utf-8") as f:
            parsed = parse_output(f.read())
        if not parsed:
            print("skip (could not read captions):", path)
            continue
        clip_times = args.clip_times or args.burn
        srt, n = build_srt(parsed, videos.get(key, {}), clip_times, args.details)
        dest = os.path.join(args.subs, model, f"{name}{'_clip' if clip_times else ''}.srt")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(srt)
        print(f"wrote {dest} ({n} captions)")
        done += 1
        if args.burn:
            burn(dest, os.path.join(args.videos, f"{key}.mp4"),
                 os.path.join(args.videos, "captioned", f"{key}_{model}_run{run}.mp4"))
    if not done:
        print("no outputs found")


if __name__ == "__main__":
    main()
