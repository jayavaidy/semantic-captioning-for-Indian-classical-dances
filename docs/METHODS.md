# How the project was done

This document explains what the project did and how each step was carried
out, from finding videos to scoring captions. The code for each step is in
`scripts/`; the commands are listed in [Reproducing the study](#9-reproducing-the-study).

## 1. Goal

People with no training in Indian classical dance often can't follow what a
performance is about: who the dancer is playing, what is happening in the
story, and what is being felt. Captions that explain this would make
performances accessible to more viewers.

The project asks: **how well can a current multimodal model write such
captions zero-shot, from the clip alone?** It measures:

- which key moments of the story the captions explain, against
  human-written reference events
- whether the model tells storytelling from pure dance
- whether it makes up a story when there is none (on pure-dance clips)
- whether the captions are short enough to read as subtitles

## 2. Dance forms and video types

The study covers the eight Indian classical dance forms recognised by the
Sangeet Natak Akademi: Bharatanatyam, Kathak, Kathakali, Kuchipudi, Odissi,
Manipuri, Mohiniattam and Sattriya.

Each form has two kinds of video:

- **Storytelling (abhinaya).** The dancer acts out a song or a story through
  gesture and expression. These clips test whether the model understands
  characters, narrative and emotion.
- **Pure dance (nritta).** Rhythmic dance with no story. These clips test
  whether the model invents a story where none exists.

Video keys have the form `<form>_<type><number>`. The form codes are bha, kat,
kkl, kuc, odi, man, moh and sat. The type is `s` for storytelling and `n` for
pure dance. For example, `odi_s01` is the first Odissi storytelling video.

## 3. Video selection

All videos are public YouTube recordings. Only links and annotations are
stored in this repository; the downloaded clips stay local (`videos/` is
ignored by git).

### 3.1 Search and shortlist
1. **Search.** `scripts/find_videos.py` queried the YouTube Data API v3 with
   form-specific queries for each form and type, for example "Bharatanatyam
   padam abhinaya" or "Kathak tatkar teentaal". This gave 505 candidates in
   `data/candidates.csv`, with title, channel, length and caption-track
   information.
2. **Shortlist.** `scripts/shortlist.py` did the following:
   - dropped obvious non-performances by title: tutorials, classes, lessons,
     workshops, talks, shorts, reactions
   - preferred videos 2–15 minutes long whose title names the piece type
     searched for
   - kept at most one video per channel for each form and type
   - kept the top 10 storytelling and 5 pure-dance videos per form

   This left 120 videos in `data/shortlist.csv`.

### 3.2 Screening
3. **Frame screening with ChatGPT.** ChatGPT received the shortlist and the
   candidate list with a fixed, generic prompt (`prompts/selection_prompt.md`).
   It worked one form at a time:
   - it looked at individual frames about once a minute, with YouTube
     auto-captions off, and checked each video against the rules below
   - it replaced rejects from the candidate list until each form had 5
     storytelling and 2 pure-dance videos
   - it searched the web for published lyrics and English translations of 2
     storytelling pieces per form (`annotations/lyrics.md`)

   Every decision and its reason is logged in `data/screening_log.csv`: 169
   decisions, of which 55 were accepted, 94 rejected and 20 left unknown.

   ChatGPT saw single frames, not continuous video or audio, so it could not
   judge whole passages. Final acceptance was by hand (step 4).
4. **Hand check.** Each video was watched to confirm it is a real performance
   of the form and type, and that nothing on screen gives the story away.

### 3.3 Selection rules

**Rejected:**
- uploaded caption or subtitle tracks
- on-screen subtitles, lyrics, or any text naming the piece, characters or
  story (title cards, cast cards, story explanations)
- classes, rehearsals, demonstrations, talks, and presenter-led features
- videos where the dancer isn't visible

**Allowed:**
- videos with only auto-generated YouTube captions, since the model gets an
  uploaded clip without them
- incidental background text that doesn't name the piece: venue banners,
  event or academy names, website addresses, watermarks

The background-text allowance was added during screening. Under the original
"no on-screen text" rule, 37 of the 44 Kathakali candidates were rejected,
mostly for stage banners, which appear in nearly all recorded Kathakali.
Venue text doesn't reveal the story, so allowing it doesn't defeat the rule's
purpose.

### 3.4 Changes after screening
- **Replacement:** `man_n02` was replaced. The original was a Pung and Dhol
  Cholom drum dance that looked like folk rather than classical Manipuri; the
  new video is a classical Nritta Prabandha solo.
- **Reclassification:** `kat_n02` (a Teental recital) turned out not to be pure
  dance in the chosen minute, so it was renamed `kat_s06` and used as a
  window-only storytelling clip. A new pure-dance clip, `kat_n03` (a Teen Taal
  group performance from the candidate list), was checked by hand and added in
  its place.
- **Reductions:** to fit the time available, the set was cut from 7 to 5 videos
  per form: 3 storytelling and 2 pure dance. The clips dropped first were
  those with an unknown piece, duplicated stories, obstructions, or very short
  footage. Dropped videos and their reasons are in `data/skipped_videos.csv`.
- **Dataset notes:** per-video notes from screening are in the `notes` column
  of `data/videos.csv`, and cautions for each form are in
  `data/selection_notes.md`.

**Final set: 40 videos, 5 per form: 24 storytelling and 16 pure dance.**

| | Storytelling clips with key events | Storytelling clips, window only | Pure dance |
|---|---|---|---|
| Bharatanatyam | bha_s02, bha_s04, bha_s05 | | bha_n01, bha_n02 |
| Kathak | kat_s02, kat_s04 | kat_s06 | kat_n01, kat_n03 |
| Sattriya | sat_s03, sat_s04, sat_s05 | | sat_n01, sat_n02 |
| Manipuri | man_s02, man_s04 | man_s01 | man_n01, man_n02 |
| Kathakali | | kkl_s01, kkl_s02, kkl_s04 | kkl_n01, kkl_n02 |
| Kuchipudi | | kuc_s02, kuc_s03, kuc_s05 | kuc_n01, kuc_n02 |
| Odissi | | odi_s01, odi_s02, odi_s03 | odi_n01, odi_n02 |
| Mohiniattam | | moh_s01, moh_s02, moh_s04 | moh_n01, moh_n02 |

Key events were written for 10 storytelling clips in four forms; the other
14 storytelling clips are window only (see section 5).

## 4. Clip windows

Each video is evaluated on **one continuous 60-second window**
(`clip_start` and `clip_end` in `data/videos.csv`, measured from the start of
the full video). Only that window is captioned, annotated and scored.

- **Storytelling clips with key events (10):** the annotators chose a minute
  in which the dancer clearly acts out the song, together with the key events.
- **All other clips (14 window-only storytelling clips and 16 pure-dance
  clips):** to save time, the windows were proposed by the AI assistant
  (Claude) from each video's length and the times noted during screening,
  without watching. It picked a minute from the middle of the video, avoiding
  intros, credits and end screens. The author had checked that the pure-dance
  videos are pure dance, but not every chosen minute: `kat_n02`'s minute
  turned out to contain storytelling and was reclassified (section 3.4).

`scripts/download_clips.py` downloads just that window of each video as
`videos/<key>.mp4` (720p at most), using yt-dlp and ffmpeg.

## 5. Reference annotation (key events)

For storytelling clips, a reference list of **key events** was written: the
2–5 moments in the window that a good caption should mention. They are in
`annotations/reference_events.csv`, with these columns:

| Column | Meaning |
|---|---|
| `start`, `end` | when the event happens, in full-video time |
| `character` | who the dancer portrays |
| `visible_action` | what the body does, which anyone could see |
| `interpretation` | what it means in the story |
| `alternatives` | other accepted readings; left empty in this study (none were given) |
| `evidence` | what the meaning rests on: lyric or song, piece title, costume, or gesture only |
| `expert_confidence` | `high` (confirmed by lyrics or very clear), `medium` (clear from the gesture), `low` (a guess) |

**How they were written:**
- The annotators were not dance experts. A helper and the author watched each
  clip with captions off and described actions and meanings in plain words.
- The AI assistant (Claude) turned these descriptions into the table: it split
  each one into `visible_action` and `interpretation`, wrote the times in a
  common format, and kept the annotators' wording where it could. The
  author reviewed the formatted events of bha_s02, bha_s04, bha_s05 and
  kat_s04 against the clips (the wording "lover" in place of "someone" is
  theirs).
- Meanings came from the annotators' reading of the gestures, helped by the
  lyrics and translations in `annotations/lyrics.md`, the song, or the piece
  title where available. The `evidence` column records this for each event:
  13 of 37 cite the lyrics or song, 20 rest on the gesture alone, and the rest
  on the music, the piece title or the costume.
- No AI tool interpreted the dance for the reference, because it is used to
  grade an AI. Two AI uses touch it indirectly: ChatGPT found the published
  lyrics and translations in `annotations/lyrics.md` by web search (section
  3.2), and Claude formatted the descriptions (above).
- Events were written **before** any model output was seen. The one later
  change: the `alternatives` column, which held rewordings added while
  formatting the annotators' descriptions, was emptied after scoring, and the
  three coverage labels that relied on it were re-judged.
- Events marked `low` are kept but left out of scoring.
- Clips where the annotators couldn't make out the story are kept as
  **window only**: no events, but they still count for performance-type
  accuracy and readability.

## 6. Captioning with Gemini

- **Model:** Gemini Hydrogen, in the Gemini app on a student account, with
  **high** thinking, on 3 December 2026. The app does not show a fixed version
  number, so a later run may use a different model. The same settings were used for every video. (The newer
  Gemini Neon was tried first, but it returned errors in the app, so no videos
  were captioned with it.)
- **Input:** the downloaded 60-second clip, uploaded directly. The Gemini app
  couldn't open YouTube links, and uploading also hides the video's title,
  description and auto-captions from the model. The clip keeps its sound, so
  the model hears the music and the sung lyrics (in Sanskrit, Tamil, Assamese
  and other languages), and the prompt allows audio cues. It gets no written
  lyrics, translation or program notes.
- **Prompt:** the fixed prompt in `prompts/caption_prompt.md`, with one line
  added giving the clip's length. The model is asked to:
  - first decide whether the clip is storytelling or pure dance
  - then give time-stamped segments, each with a caption (at most 30 words),
    the character, the narrative, the emotion, the visual cues, the audio
    cues, and a confidence level
  - not invent a story for pure dance, and use no outside information about
    the video

  The reply must be JSON.
- **Procedure:** `scripts/gemini_app.py` handles each video in four steps:
  1. `prompt KEY` copies the prompt to the clipboard.
  2. The clip is attached in a **new chat** for each video, so earlier videos
     can't influence the next one.
  3. The reply is copied.
  4. `save KEY` checks the JSON, converts clip times (00:00–01:00) to
     full-video times, and writes `outputs/gemini/KEY_run1.json`.
- **Runs:** one run per video.

### 6.1 Caption format

Each output (`outputs/gemini/<key>_run1.json`) is a JSON object with the
model's guess of the dance form, its storytelling-or-pure-dance decision, and
a list of time-stamped segments:

```json
{
  "dance_form_guess": "Sattriya",
  "performance_type": "storytelling",
  "segments": [
    {
      "start": "03:46",
      "end": "04:02",
      "caption": "One dancer kneels to cradle an invisible baby with maternal warmth, while her companion stands beside her, placing a gentle hand on her shoulder.",
      "character": "Mother Devaki and companion",
      "narrative": "Honoring Krishna as the beloved son of Devaki, one dancer kneels to rock the infant while the other stands beside her in tender support.",
      "emotion": "Maternal tenderness and affection",
      "visual_cues": ["Right dancer kneeling down and rocking her arms as if cradling an infant", "..."],
      "audio_cues": "Male vocalist sings 'Devaki Nandanaya cha' (and to the beloved son of Devaki) with soft flute accompaniment.",
      "confidence": "high"
    }
  ]
}
```

(A real segment from `sat_s05`, with two of its three visual cues left out.)

| Field | Meaning |
|---|---|
| `performance_type` | `storytelling`, `pure_dance` or `unsure`; used for performance-type accuracy |
| `start`, `end` | segment times (mm:ss) in **full-video** time; `gemini_app.py save` converts them from clip time |
| `caption` | the subtitle a viewer reads: one or two sentences, at most 30 words; used for readability |
| `character`, `narrative`, `emotion` | who is portrayed, what happens and what is felt, or `null` (pure dance should leave `character` and `narrative` empty) |
| `visual_cues`, `audio_cues` | what the model says it based the reading on (movements and gestures; music and sung lyrics) |
| `confidence` | `high`, `medium` or `low` for the interpretation; used for the invented-story rate |

Only `caption` is shown on screen: `to_srt.py` turns the segments into an
`.srt` file with one subtitle per segment (`--details` adds the character and
confidence). The other fields were read when judging event coverage and
compute the automatic metrics.

## 7. Scoring

### 7.1 Labelling

The main measure is **event coverage**: for each key event, does
a caption that overlaps it in time describe what happens and what it means?
This is the core question for a viewer who wants to follow the performance.

**Event coverage** (`annotations/event_coverage.csv`, one row per key event,
37 events in 10 clips):

- `scripts/make_label_sheets.py` creates the rows. Next to each event's
  action (`event_action`) and meaning (`event_interpretation`), it lists the
  full text of every Gemini caption whose time span overlaps the event
  (`overlapping_captions`), with its number, times, character and narrative.
- The captions are matched to events by time only and copied exactly as
  Gemini wrote them; nothing is summarised or judged automatically.
- Each event was then labelled. **Because of time, the coverage labels were
  assigned by an AI assistant (Claude, rater `C`), not by a person.** The
  judge was Claude Opus 5.5, working interactively on 3 December 2026 without
  a fixed judging prompt, using the rubric below. It did not see the videos.
  It was not independent: the same assistant had formatted the reference
  events and helped write the scripts and this document. Each label has a
  one-line reason in `judge_note`, so it can be checked.
- `segment` holds the caption that matches the event best. It is pre-filled
  with the caption that overlaps the event most in time, and the judge changed
  it where another overlapping caption matched better (10 of 37 events). It is
  used for the timing score.

**Coverage rubric.** Each key event has two parts, written by the annotators:
the **action** (`visible_action`, what the body does) and the **meaning**
(`interpretation`, what it means in the story).

| Label | Rule |
|---|---|
| `covered` | an overlapping caption gets **both** the action and the meaning right |
| `partial` | it gets **only one** of them right |
| `missed` | it gets **neither**, or no caption overlaps the event |

How "right" was judged:
- **Which text counts:** every caption whose time span overlaps the event,
  even partly, including its `character` and `narrative` fields. Either part
  of the event can come from any of these captions. Captions that don't
  overlap the event are not considered, even if they describe it.
- **Action:** right if the caption describes the same movement in any words
  (for example "mimes playing his flute" for "mimes holding a flute to the
  lips"). A vaguer description that misses the defining movement does not
  count.
- **Meaning:** right if the caption gives the same story meaning, in any
  words. A wrong character makes the meaning wrong, even if the mood fits. An
  opposite reading (pushing away instead of pulling back) is wrong.
- Only the annotators' action and meaning were used. The `alternatives`
  column was left empty (see section 5).

Examples from the data:

| Event | Reference | Overlapping caption (shortened) | Label |
|---|---|---|---|
| sat_s05 E2 | mimes holding a flute to the lips; *depicts Krishna with his flute* | "both dancers mime playing his flute"; character: Lord Krishna | `covered` |
| man_s04 E2 | leaves, walking out; *Radha sets out to meet Krishna* | "the commander … advances"; character: Military commander (Senapati) | `partial`: action right, wrong character |
| kat_s02 E2 | tries to walk away, is blocked, tugs over the pot; *someone blocks her path and tries to take her water* | "executes fast spins and strikes a sharp final pose"; no character or story | `missed` |

**Claim-level labels** (`annotations/claim_labels.csv`) were prepared but not
completed, for lack of time:

- The sheet has one row per claim: each caption's character, narrative and
  emotion, plus its first visual cue. Visual cues were sampled, one per
  caption, about a third of all cues. That gives 256 claims for the 10 clips.
- Each row would be labelled `supported`, `unverifiable`, `contradicted` or
  `invented`.
- `score.py` ignores unlabelled rows. A repeated claim (same clip, type and
  text) takes the label of its first labelled occurrence.
- Claim-level precision and hallucination are therefore left as future work.

### 7.2 Metrics
`scripts/score.py` computes the following from those files and the outputs,
and writes `results/metrics.json`:

| Metric | Clips | Definition |
|---|---|---|
| **Key-event recall** | 10 storytelling clips with key events | covered events ÷ scored events. The 2 events marked `low` confidence are excluded, so 35 of the 37 events are scored. **Partial rate** is partial events ÷ 35 |
| Temporal IoU | same | for each covered or partial event: the overlap between the event's time span and the `segment` caption's span, divided by their union (1 = identical spans). Reported as the mean, and as the share with IoU ≥ 0.5 (*aligned share*) |
| Performance-type accuracy | all 40 | the share of clips where Gemini's `performance_type` equals the type in `data/videos.csv`; `unsure` counts as wrong |
| Invented-story rate | 16 pure-dance clips | the share of pure-dance clips with **at least one** caption that fills `character` or `narrative` at `medium` or `high` confidence. Low-confidence guesses count as hedged, not invented. Computed directly from the outputs |
| Readability pass rate | all 264 captions in the 40 clips | the share of captions that meet **all three** limits: shown for at least 1.5 s, at most 17 characters per second, at most 84 characters (two subtitle lines of 42). The median length and the share meeting each limit are also reported |

`score.py` can also compute visual and interpretive precision and
hallucination, and calibration by confidence level, from claim labels. These
were not computed in this study, because the claim labels were not completed.

**Agreement:** a second label pass (for example a human pass as rater `A`)
can be compared with the AI labels by running `score.py --agreement`, which
gives κ for claim labels, claim types and coverage. This was not done for lack
of time, so all coverage labels come from a single AI pass.

## 8. Captions on video

`scripts/to_srt.py` turns an output into an `.srt` subtitle file. With
`--burn`, it uses ffmpeg to write a copy of the clip with the captions burned
in (`videos/captioned/`). This was used for the demo clips in the
presentation.

## 9. Reproducing the study

```powershell
pip install -r requirements.txt
winget install Gyan.FFmpeg            # yt-dlp needs ffmpeg to cut clips

# video selection (already done; results are in data/)
$env:YOUTUBE_API_KEY = "..."
python scripts/find_videos.py         # -> data/candidates.csv
python scripts/shortlist.py           # -> data/shortlist.csv
# screening: prompts/selection_prompt.md -> data/screening_log.csv, data/videos.csv

# clips and captions
python scripts/download_clips.py      # -> videos/<key>.mp4 (60 s windows)
python scripts/gemini_app.py prompt KEY   # then a new Gemini chat: attach clip, paste, copy reply
python scripts/gemini_app.py save KEY     # -> outputs/gemini/KEY_run1.json
python scripts/gemini_app.py todo         # what is left

# scoring
python scripts/make_label_sheets.py   # pre-fill the label sheets, then fill coverage and judge_note
python scripts/score.py               # -> results/metrics.json (uses the rater with labels, here C)

# demo
python scripts/to_srt.py --only KEY --burn
```

## 10. Limitations

- **Small sample:** 3 storytelling and 2 pure-dance clips per form, one
  60-second window each, and one model run each. Key events cover 10 of the 24
  storytelling clips, in four forms (Bharatanatyam, Kathak, Sattriya,
  Manipuri). Kathakali, Kuchipudi, Odissi and Mohiniattam are scored only on
  the automatic metrics.
- **Non-expert reference:** the key events were written by non-experts,
  mostly from the gestures (20 of 37 events rest on the gesture alone). Confidence is marked for each event, and
  low-confidence events are excluded from scoring. An expert reference is
  future work.
- **Event length varies:** events last from 7 to 38 seconds. This mainly affects the timing score.
- **Narrow story variety in places:** for example, the Kuchipudi storytelling
  clips are all Bhama Kalapam, and the Sattriya clips include several Krishna
  invocations.
- **Caption length set by the prompt:** the prompt allowed up to 30 words per
  caption, more than a subtitle can hold, so the readability result reflects
  the prompt as much as the model.
- **Windows chosen without watching:** 30 of the 40 windows (all pure-dance
  and window-only clips) were proposed by the AI assistant from video lengths
  and screening notes. A minute may not show what the video as a whole is
  known for, which affects performance-type accuracy and the invented-story
  rate.
- **Screening:** it was frame-based and assisted by ChatGPT, then checked by
  hand. Background venue text was allowed.
- **Link rot:** one video (`bha_s05`) was removed from YouTube after its clip
  was downloaded, so it can't be re-downloaded from the link in `videos.csv`.
- **One model:** a planned comparison with Qwen3-Omni and an audio-removal
  ablation, testing whether story claims come from the music or the lyrics,
  were not carried out for lack of time.
- **Scoring:** event coverage was judged by an AI assistant from text (caption
  versus human-written event), not by a person watching the clip, with no
  second rater, no fixed judging prompt, and a judge that had also formatted
  the reference; and no claim-level precision was computed, so wrong or invented
  details outside the key events are not measured.
  A judge model that watches the video would be useful future work.

## 11. Changes from the original plan

| Original plan | What was done | Why |
|---|---|---|
| Gemini 3.1 Pro and Qwen3-Omni compared | Gemini only (Hydrogen, high thinking) | no time to set up a GPU for Qwen; Neon, the newest model, failed in the app |
| Gemini given the YouTube link | the 60 s clip uploaded | the app couldn't open links; uploading also hides the title and auto-captions |
| 56 videos, 7 per form | 40 videos, 5 per form | time |
| 1–2 minute windows | one 60 s window | less to annotate and label; equal-length clips |
| Key events and full rubric on 2 clips per form | key events on 10 clips in 4 forms; window-only elsewhere | time; non-expert annotators couldn't read some forms |
| Three runs per video | one run | time |
| Every claim labelled by hand (precision, hallucination, calibration) | event coverage only, judged by an AI assistant against the human reference; claim labels left for future work | time; coverage answers the main question with far fewer labels |
| Second rater, then self-agreement | single AI labelling pass | no second rater available; no time for human labelling |
| Audio-removal ablation | not done | time |

## 12. Future work

- **Expert reference:** key events written by trained dancers for all 8 forms,
  and more clips per form.
- **Second model:** a comparison with Qwen3-Omni (open weights) on the same
  uploaded clips.
- **Audio-removal ablation:** test whether story claims come from the visuals
  or from the music and lyrics.
- **Several runs per video:** measure how stable the captions are.
- **Claim-level labelling:** precision, hallucination and calibration, using
  the prepared `claim_labels.csv`.
- **Human scoring:** a person labels event coverage for the same 35 events
  (rater `A`), ideally while watching the clips rather than from text alone.
- **AI vs human comparison:** compare the AI (rater `C`) and human (rater `A`)
  labels with `score.py --agreement` (weighted κ and the share of exact
  matches), to see whether an AI judge can be trusted for this task, and on
  which kinds of events the two disagree.
- **Second human rater:** inter-annotator agreement between two people, to
  measure how subjective the coverage labels are.
- **Video-grounded judge:** an LLM judge that watches the clip, not only the
  captions, so labelling can scale.
- **User study:** with viewers new to the form, to see whether the captions
  actually help them follow the performance.

## 13. Results

**Gemini Hydrogen (high thinking), 40 clips, one run each.** Key-event
coverage was judged by an AI assistant (Claude) against the human-written
events (see 7.1).

| Metric | Result |
|---|---|
| Key events fully covered (action and meaning) | **43%** (15 of 35) |
| Key events partly covered | 26% (9 of 35) |
| Key events missed | 31% (11 of 35) |
| Mean temporal IoU of the covering caption | 0.49 |
| Storytelling vs pure dance said correctly | **95%** (38 of 40) |
| Pure-dance clips given an invented story | 12.5% (2 of 16: kkl_n01, man_n02) |
| Captions meeting all readability limits | **0%** (median caption 150 characters; limit 84) |

Coverage by form (fully / partly / missed): Sattriya 7 / 3 / 2,
Bharatanatyam 5 / 2 / 2, Kathak 3 / 0 / 5, Manipuri 0 / 4 / 2.

**What went well**
- Gemini almost always tells storytelling from pure dance (38 of 40), and
  on 14 of 16 pure-dance clips it did not invent a story.
- On 15 events it got both the movement and its meaning; all four events of
  sat_s05 were covered.
- Partly right cases split both ways: 5 had the movement but the wrong
  meaning, 4 had the meaning but not the movement.

**What went wrong**
- *Wrong character:* in man_s04 Radha was described as a "military commander
  (Senapati)".
- *Missed the story start:* in kat_s02 the first three captions describe
  rhythmic dancing with no character or story, so only the last event was
  covered.
- *Right gesture, opposite meaning:* in kat_s04 a pulling-back gesture was read
  as pushing away; in bha_s05 removing jewellery was read as adjusting it.
- *Invented stories:* kkl_n01 (Kathakali pure dance) was described as "noble
  male and female characters", and man_n02 (Manipuri pure dance) as Radha
  and Krishna celebrating Holi.
- *Too long to read:* no caption met the 84-character limit, and fewer than
  half (47%) could be read at 17 characters per second. Gemini kept to the
  prompt's limit of 30 words (median 25, none over 30), so the cause is the
  prompt: 84 characters is only about 14 words.

**Conclusions (what we learned)**
1. A current model can give a useful *rough* idea of a classical dance piece:
   over 40% of key moments are explained fully and over two thirds at
   least partly, from the clip and its sound alone, with no title, written
   lyrics or notes. Gemini does use the song: in man_s04 it picked up the
   word "Senapati" (commander) from the singing and built its wrong reading
   around it.
2. It is not reliable enough to stand alone: almost a third of key moments
   are missed, and some errors (a wrong character, an opposite meaning) would
   actively mislead a new viewer.
3. Results vary by form: better on Sattriya and Bharatanatyam, weaker on
   Kathak and Manipuri (with only 8 to 12 events per form, this is a hint, not
   a firm finding).
4. The captions are explanations, not subtitles. Gemini follows a length
   limit well, so a prompt asking for about 14 words (84 characters), or a
   second shortening step, should fix readability. The 30-word limit used
   here was too loose.
5. Small sample, one run, AI-judged coverage and a non-expert reference: these
   numbers are indicative only (see Limitations).
