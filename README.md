# Accessible semantic captioning for Indian classical dance

Can a current multimodal model explain an Indian classical dance performance to
someone with no training in it? This project tests **Gemini Hydrogen** (high thinking) zero-shot on
one 60-second clip from each of a set of public YouTube performances across the
eight classical forms (Bharatanatyam, Kathak, Kathakali, Kuchipudi, Odissi,
Manipuri, Mohiniattam, Sattriya). The model gets only the clip, with its sound (so it
hears the music and the sung lyrics), but no title, written lyrics,
translation or program notes. It writes time-stamped captions saying who the dancer
portrays, what happens in the story, and what is felt. Captions are then scored
against human-written key events. The caption format is shown in
[docs/METHODS.md, section 6.1](docs/METHODS.md#61-caption-format).

Each form has 3 **storytelling** (abhinaya) clips and 2 **pure-dance** (nritta)
clips. Storytelling clips test understanding of characters, narrative and
emotion. Pure-dance clips test whether the model invents a story where there is
none.

**Full method:** [docs/METHODS.md](docs/METHODS.md) explains how the videos were
selected, how the key events were written, how Gemini was run, and how each
metric is computed.

## Results

| Metric | Result |
|---|---|
| Key events fully covered (action and meaning) | **43%** (15 of 35); 26% partly; 31% missed |
| Storytelling vs pure dance said correctly | **95%** (38 of 40) |
| Pure-dance clips given an invented story | 12.5% (2 of 16) |
| Captions meeting all readability limits | **0%** (median 150 characters; limit 84) |

Gemini gives a useful rough idea of a piece without any title or written lyrics, but
misses almost a third of key moments, sometimes names the wrong character or
reverses a gesture's meaning. Its captions kept to the prompt's 30-word limit,
but that limit is far too long for subtitles. Coverage was judged by an AI assistant (Claude) against
human-written key events. Full results, examples and conclusions:
[docs/METHODS.md, section 13](docs/METHODS.md#13-results).

## Repository structure

```
README.md
requirements.txt
docs/
  METHODS.md                     step-by-step description of the whole project
prompts/
  caption_prompt.md              the fixed captioning prompt given to Gemini
  selection_prompt.md            the prompt used for frame-based video screening
data/
  candidates.csv                 505 YouTube search results (find_videos.py)
  shortlist.csv                  120 ranked candidates (shortlist.py)
  screening_log.csv              every accept/reject decision during screening, with reasons
  videos.csv                     the evaluation set: one row per video, with its 60 s window
  skipped_videos.csv             videos dropped after screening, with reasons
  selection_notes.md             selection rules, counts and per-form cautions
annotations/
  lyrics.md                      published lyrics and English translations used as evidence
  reference_events.csv           key events per storytelling clip (the reference)
  dropped_events.csv             key events of clips that were later dropped
  claim_labels.csv               one row per caption claim: type and label
  event_coverage.csv             one row per key event: covered / partial / missed
outputs/gemini/<key>_run1.json   Gemini's captions (times in full-video seconds)
results/metrics.json             written by score.py
subtitles/gemini/                captions as .srt files (to_srt.py)
scripts/
  find_videos.py                 YouTube Data API search -> data/candidates.csv
  shortlist.py                   filter and rank candidates -> data/shortlist.csv
  download_clips.py              download each video's 60 s window -> videos/<key>.mp4
  gemini_app.py                  copy the prompt / save Gemini's reply (Gemini app, uploaded clip)
  make_label_sheets.py           pre-fill claim_labels.csv and event_coverage.csv from outputs
  score.py                       compute all metrics (and agreement kappa between two label passes)
  to_srt.py                      captions -> .srt, optionally burned into the clip
```

The downloaded clips (`videos/`) are not stored in the repository. The videos
are used for private, non-commercial class research; only links and
annotations are shared here.

## Running it

Requirements: Python 3.10+, `pip install -r requirements.txt`, and ffmpeg
(`winget install Gyan.FFmpeg`). Run every command from this folder.

```powershell
# 1. Video selection (done; outputs are in data/)
$env:YOUTUBE_API_KEY = "..."
python scripts/find_videos.py
python scripts/shortlist.py

# 2. Download the 60 s clips
python scripts/download_clips.py

# 3. Caption each clip in the Gemini app (Gemini Hydrogen, high thinking, a new chat per clip)
python scripts/gemini_app.py prompt bha_s02   # copies the prompt; attach videos/bha_s02.mp4 and paste
python scripts/gemini_app.py save bha_s02     # after copying Gemini's reply
python scripts/gemini_app.py todo             # clips still to do

# 4. Label and score
python scripts/make_label_sheets.py           # then fill coverage in annotations/event_coverage.csv
python scripts/score.py                       # -> results/metrics.json (rater C: AI-judged coverage)

# 5. Captions on video (demo)
python scripts/to_srt.py --only bha_s02 --burn
```

Optional human check of the AI labels: create a human label pass
(`make_label_sheets.py --rater A`), fill in `coverage`, then run
`score.py --agreement` to compare it with the AI labels (rater `C`).

## Metrics

| Metric | What it measures |
|---|---|
| **Key-event recall** (coverage judged by an AI assistant against human-written events) | share of reference key events (35 scored) that an overlapping caption covers fully: both the action and its meaning. The partial rate (only one of the two) is reported separately |
| Temporal IoU | how well the covering caption's time span matches the event |
| Performance-type accuracy | whether the model correctly says storytelling or pure dance |
| Invented-story rate | on pure-dance clips, share where the model names a character or story at medium or high confidence |
| Readability | captions at least 1.5 s long, at most 17 characters per second, at most 84 characters |

Claim-level precision, hallucination and calibration are supported by
`score.py`, but weren't computed: the claim labels were left as future work.

The coverage rubric with examples, exact metric definitions and limitations are in
[docs/METHODS.md, section 7](docs/METHODS.md#7-scoring).
