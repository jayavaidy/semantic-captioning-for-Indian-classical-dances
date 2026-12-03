"""Download the evaluation clip of each video in data/videos.csv.

Only the 60-second window of each video that has one is downloaded; the clip
is what gets uploaded to Gemini (gemini_app.py) and used for the demo videos
(to_srt.py --burn). Requires yt-dlp and ffmpeg:
    pip install yt-dlp
    winget install Gyan.FFmpeg

Usage:
    python scripts/download_clips.py                 # all rows
    python scripts/download_clips.py --only bha_s01  # one clip
Clips are saved as videos/<video_key>.mp4 (720p max).
"""
import argparse
import csv
import os
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="data/videos.csv")
    ap.add_argument("--out", default="videos")
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        # only videos with a window: the rest would download in full
        rows = [r for r in csv.DictReader(f) if r["url"] and r.get("clip_start") and r.get("clip_end")]
    if args.only:
        rows = [r for r in rows if r["video_key"] in args.only]

    for r in rows:
        dest = os.path.join(args.out, f"{r['video_key']}.mp4")
        if os.path.exists(dest):
            print("skip (exists)", dest)
            continue
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "-f", "bv*[height<=720]+ba/b[height<=720]",
            "--merge-output-format", "mp4",
            "-o", dest,
        ]
        if r.get("clip_start") and r.get("clip_end"):
            cmd += ["--download-sections", f"*{r['clip_start']}-{r['clip_end']}",
                    "--force-keyframes-at-cuts"]
        cmd.append(r["url"])
        print(" ".join(cmd))
        subprocess.run(cmd, check=False)


if __name__ == "__main__":
    main()
