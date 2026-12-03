"""Run the captioning by hand in the Gemini app (no API key needed).

The Gemini app cannot open YouTube links, so each 60-second clip is uploaded:
  0. python scripts/download_clips.py            # once: videos/<key>.mp4 for every window
For each video:
  1. python scripts/gemini_app.py prompt bha_s01
       copies the caption prompt to the clipboard and prints the clip's path
  2. open a NEW Gemini chat, attach videos/bha_s01.mp4, paste the prompt, send
  3. click Gemini's copy button on the reply
  4. python scripts/gemini_app.py save bha_s01
       reads the clipboard, checks the JSON, shifts the clip times (00:00-01:00)
       to full-video times, writes outputs/gemini/bha_s01_run1.json

  python scripts/gemini_app.py todo     # videos with a window but no saved output

Use a new chat for every video so earlier videos don't influence the next one.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import parse_output, read_csv, secs  # noqa: E402

PS = ["powershell", "-NoProfile", "-Command"]


def mmss(t):
    s = int(round(secs(t)))
    return f"{s // 60:02d}:{s % 60:02d}"


def build_prompt(v):
    base = open("prompts/caption_prompt.md", encoding="utf-8").read().strip()
    length = int(secs(v["clip_end"]) - secs(v["clip_start"]))
    return (f"{base}\n\nThe attached video is a {length}-second clip. Give all start "
            f"and end times measured from the start of this clip (00:00 to {mmss(length)}).")


def to_clipboard(text):
    subprocess.run(PS + ["[Console]::InputEncoding=[Text.Encoding]::UTF8; "
                         "Set-Clipboard -Value ([Console]::In.ReadToEnd())"],
                   input=text.encode("utf-8"), check=True)


def from_clipboard():
    out = subprocess.run(PS + ["[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"],
                         capture_output=True, check=True).stdout
    return out.decode("utf-8", errors="replace")


def shift_to_full_video(parsed, v):
    """Clip-relative times -> full-video times, unless they already look full-video."""
    w0, w1 = secs(v["clip_start"]), secs(v["clip_end"])
    ends = [secs(s.get("end")) for s in parsed["segments"] if secs(s.get("end")) is not None]
    if w0 and ends and max(ends) <= (w1 - w0) + 5:
        for s in parsed["segments"]:
            for k in ("start", "end"):
                if secs(s.get(k)) is not None:
                    s[k] = mmss(secs(s[k]) + w0)
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["prompt", "save", "todo"])
    ap.add_argument("key", nargs="?")
    ap.add_argument("--run", default="1")
    ap.add_argument("--model", default="gemini", help="output folder under outputs/")
    ap.add_argument("--file", help="save: read the reply from this file instead of the clipboard")
    args = ap.parse_args()

    videos = {v["video_key"]: v for v in read_csv("data/videos.csv")}
    windowed = [k for k, v in videos.items() if secs(v.get("clip_start")) is not None
                and secs(v.get("clip_end")) is not None]
    out_dir = os.path.join("outputs", args.model)

    if args.action == "todo":
        left = [k for k in windowed
                if not os.path.exists(os.path.join(out_dir, f"{k}_run{args.run}.json"))]
        print(f"{len(windowed)} videos have a window; {len(left)} still need a Gemini reply:")
        print(" ".join(left))
        return

    if not args.key or args.key not in videos:
        sys.exit(f"unknown video key: {args.key}")
    v = videos[args.key]
    if args.key not in windowed:
        sys.exit(f"{args.key} has no clip_start/clip_end in data/videos.csv yet")

    if args.action == "prompt":
        clip = os.path.abspath(os.path.join("videos", f"{args.key}.mp4"))
        if not os.path.exists(clip):
            sys.exit(f"{clip} not found: run  python scripts/download_clips.py --only {args.key}")
        to_clipboard(build_prompt(v))
        print(f"Prompt for {args.key} copied. In a new Gemini chat, attach\n  {clip}\nthen paste the prompt.")
        return

    text = open(args.file, encoding="utf-8").read() if args.file else from_clipboard()
    parsed = parse_output(text)
    if not parsed.get("segments"):
        sys.exit("Could not find caption JSON in the clipboard. Copy Gemini's whole reply and try again.")
    shifted = shift_to_full_video(parsed, v)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, f"{args.key}_run{args.run}.json")
    if os.path.exists(dest):
        print("overwriting", dest)
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(parsed, f, indent=2, ensure_ascii=False)
    segs = parsed["segments"]
    print(f"saved {dest}: {len(segs)} captions ({segs[0].get('start')}-{segs[-1].get('end')}"
          f"{', shifted from clip times' if shifted else ''}), "
          f"type={parsed.get('performance_type')}, form guess={parsed.get('dance_form_guess')}")


if __name__ == "__main__":
    main()
