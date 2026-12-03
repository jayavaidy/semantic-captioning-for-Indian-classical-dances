# Video selection notes

> **Status after the final cut (3 Dec 2026):** this file records the screening
> stage (55 accepted videos). The final evaluation set is 40 videos, 5 per form,
> listed in `data/videos.csv` and in `docs/METHODS.md` (section 3.4). Dropped
> videos and reasons are in `data/skipped_videos.csv`.

A record of how the 55 videos in `data/videos.csv` were chosen, the rules
applied, and the cautions noted for each form during screening. Per-video
details (frames checked, text seen) are in the `notes` column of
`videos.csv`; every accept/reject decision and its reason is in
`data/screening_log.csv`.

Selected so far: **55 of 56**, 39 storytelling and 16 pure dance. The open
slot is the fifth Kathakali storytelling clip. Every video still has to be
checked by hand before use.

## 1. Process

1. **Search.** `scripts/find_videos.py` queried the YouTube Data API by form and
   piece type, giving 505 candidates in `data/candidates.csv`.
2. **Shortlist.** `scripts/shortlist.py` removed obvious non-performances
   (tutorials, classes, talks, shorts), preferred 2–15 minute videos and those
   whose title names the piece type, kept one video per channel, and wrote
   120 to `data/shortlist.csv`.
3. **Screening with ChatGPT.** ChatGPT got the shortlist and candidates with a
   generic prompt (`prompts/selection_prompt.md`). It worked one form at a time,
   picking 5 storytelling and 2 pure-dance videos for each, and replaced rejects
   from the candidate list. It also found published lyrics for 2 storytelling
   clips per form (`annotations/lyrics.md`).
4. **Hand check (pending).** Watch each video, confirm it's a real performance
   and that it fits the rules, then pick the 1–2 minute window.

### Disclose in the write-up

- ChatGPT inspected **individual frames** (about one per minute, auto-captions
  off), not continuous video or audio. It could not judge whole passages, so
  it did not pick windows or key events; those are done by hand.
- It also looked up lyrics and translations on the web; the verses actually
  performed in each recording are unverified.
- Final acceptance rests on the hand check.

## 2. Selection rules as applied

**Rejected:**
- Uploaded (human) caption or subtitle tracks.
- On-screen subtitles, lyrics, captions, or any text that names the piece,
  characters or story (title cards, story explanations, cast cards).
- Classes, lessons, rehearsals, demonstrations, talks, news features,
  presenters explaining the piece.
- Videos where the dancer isn't visible (audio only, musicians only, long
  stretches of stills or black frames).

**Allowed:**
- Videos with only **auto-generated** YouTube captions (`has_caption_track` =
  `auto`); frames were checked with CC off.
- **Incidental background text** that doesn't name the piece or story: venue
  banners, event or academy names, website addresses, channel watermarks.

**Rule change during screening.** The background-text allowance was added
after Kathakali: under the original "no on-screen text at all" rule, 37 of
44 Kathakali videos were rejected, mostly for stage banners and venue names,
which are standard in recorded Kathakali. The purpose of the rule is to stop
a model reading the answer off the screen, and venue text doesn't reveal the
story. Videos accepted before the change also pass the new rule. Suggested
wording for the write-up: *background venue text that does not name the
piece was allowed.*

**Caveat for Gemini.** Given a YouTube link, Gemini may read the video's
auto-generated captions or title. Uploading the downloaded clip
(`scripts/download_clips.py`) avoids that, at the cost of a download.

## 3. Screening results

| Form | Accepted | Rejected | Unknown |
|---|---|---|---|
| Bharatanatyam | 7 | 11 | 11 |
| Kathak | 7 | 13 | 7 |
| Kathakali | 6 | 37 | 1 |
| Kuchipudi | 7 | 1 | 1 |
| Odissi | 7 | 5 | 0 |
| Manipuri | 7 | 10 | 0 |
| Mohiniattam | 7 | 12 | 0 |
| Sattriya | 7 | 5 | 0 |
| **Total** | **55** | **94** | **20** |

The most common reasons for rejection were on-screen text: embedded titles,
credits, cast cards, story explanations, lettered backdrops, or promotional
cards. The next most common were classes, rehearsals and presenter-led
features. "Unknown" means a check wasn't finished, usually because the form's
quota was already filled. For six Kathak videos, the first check was done with
captions on.

## 4. Full-rubric clips

These 11 clips have published lyrics, so they get key events and claim-level
labels: `bha_s02`, `bha_s03`, `kat_s01`, `kkl_s01`, `kkl_s02`, `kuc_s03`,
`kuc_s05`, `odi_s01`, `odi_s03`, `moh_s01`, `moh_s02`.

Optional additions, so that every form is covered:
- **`man_s04`** (Radha Abhisar) and **`sat_s04`** (Putana Badh): no lyrics found,
  but both are well-known episodes. Write the key events at scene level from a
  published description of the story, at `medium` confidence.
- **`kat_s04`** (Jane De) has only the refrain published. Use it if the refrain
  covers the window, or else use **`kat_s02`** (Roko Na Dagar), a well-known
  thumri whose lyrics should be easy to find.

With all three added there are 14. Without them, Kathak has one full clip and
Manipuri and Sattriya have none. Those forms then count only toward the
automatic metrics (performance-type accuracy, the automatic invented-story
rate, readability), which should be stated.

## 5. Notes by form

Times are from the start of the full YouTube video. "Avoid" means keep the
window clear of that point.

### Bharatanatyam
- `bha_s02` and `bha_s03` are the full clips: a javali and a padam, both with
  lyrics and translations.
- `bha_s03`: opening text at 0:04, so start the window later.
- `bha_s04`: end screen at 3:43.
- `bha_n01`: uploaded by a vlog channel, with an opening title at 0:05. Start
  after the title and confirm it's a proper performance.
- `bha_n02`: the description mentions learning, though the sampled frames show
  a solo rendition. Confirm it's a performance, not a class.
- `bha_s01`: piece unknown. That's fine, since it isn't a full clip.

### Kathak
- `kat_s01` is the only full clip with complete lyrics. See section 4 for a
  second one.
- `kat_n01` is a duet: fine for pure dance, but worth noting.
- `kat_n02` was later reclassified as storytelling and renamed `kat_s06` (the
  chosen minute was not pure dance); `kat_s01` was then dropped.
- `kat_n02`: start after 1:10, past the name card at 0:05 and the presenter at
  0:13.
- `kat_s05`: piece unknown, which is fine.

### Kathakali (6 of 7)
- One storytelling slot is open. Leave it at 6 and note the imbalance.
- `kkl_s01` and `kkl_s03` are the same Doothu scene (Duryodhana Vadham) by
  different troupes. That narrows story variety, but lets you check whether
  the model reads the same character consistently across performers.
- `kkl_n01`: start after 10:04, when all the dancers are fully visible.
- `kkl_s03`: venue banner throughout. Avoid around 6:05, which wasn't checked.
- `kkl_s04`: a foreground lamp partly hides one performer at 4:05.
- `kkl_n02`: website shown throughout, and a festival banner at 0:13.
- `kkl_s02`: close-ups of face and hands, which suit gesture claims.

### Kuchipudi
- All 5 storytelling clips are **Bhama Kalapam** (Satyabhama). Note this as a
  limitation on story variety; it also allows a consistency check across
  performers.
- `kuc_s01`: avoid 0:05 and 7:56 (credits).
- `kuc_s02`: start after 0:11, when the title clears.
- `kuc_s03`: raga and guru credit at 0:05.
- `kuc_s04`: soft archival picture and a dissolve at 9:04.
- `kuc_n01`: start after 2:05. The ensemble is waiting at 1:05 and dancing by
  2:05.
- `kuc_n02`: a Tarangam set to an electronic (EDM) arrangement. It's still pure
  dance, but the music is unusual; note it.

### Odissi
- `odi_s01` (Yahi Madhav) and `odi_s03` (Hari iha mughda) are the full clips:
  Gita Govinda songs with good published translations.
- `odi_s05` is a vertical temple recording, **about 1 minute long**. The
  window is the whole video, slightly under the 60-second minimum. Keep it as
  a noted exception.
- `odi_s03`: audience heads sometimes hide the feet.
- `odi_s04`: avoid around 7:04, where the lighting drops. Production watermark
  throughout.
- `odi_n01`: start after 0:11 (credits) and end before 6:05.
- `odi_n02`: start after 0:11 and end before 7:05 (channel promotion).

### Manipuri
- No full clip (no lyrics matched). See section 4 for `man_s04`.
- Four of the five storytelling clips are **group Raas Lila**, not solos. That
  is normal for Manipuri, but harder to caption; note it.
- `man_s03`: a center pole partly blocks the stage.
- `man_s04`: dark until 0:12.
- `man_n01`: the opening wasn't checked, so start after 0:12.
- `man_n02`: background lettering at 0:12.

### Mohiniattam
- `moh_s01` (Karuna Cheyvan, an ensemble) and `moh_s02` (Panimathi Mukhi Bale,
  a solo against a plain curtain) are the full clips. `moh_s02` is the easiest
  to annotate.
- `moh_s01`: start after 0:05 (opening graphic).
- `moh_n01`: start after the dark opening.
- `moh_n02`: start after 0:04, once the title clears.

### Sattriya
- No full clip (no lyrics matched). See section 4 for `sat_s04`.
- `sat_s02` is a mixed programme, and `sat_s03` includes Gopi Naach, which the
  uploader labels pure dance. For both, set the window on the abhinaya
  (storytelling) section.
- `sat_s02`: uneven lighting.
- `sat_s05`: credits at 0:04, and musicians only at 0:12 and 1:05. Start
  after those.
- `sat_n01`: the stage darkens at the end.

## 6. Limitations to report

- Kathakali has 6 videos instead of 7, so the dataset has 55.
- Story variety is narrow in places: all Kuchipudi storytelling clips are
  Bhama Kalapam, and two Kathakali clips are the same scene.
- The full rubric covers 11–14 clips. Manipuri and Sattriya rest on
  scene-level references, or are left out.
- `odi_s05` is shorter than the 1-minute window minimum.
- Manipuri storytelling clips are mostly group performances.
- Screening was frame-based and assisted by ChatGPT, then checked by hand.
- Background venue text was allowed after the rule change.

## 7. Open items

- Hand-check all 55 videos. For any rejected, draw a replacement from
  `data/candidates.csv`, skipping those already rejected in the screening log.
- Fill in `clip_start` and `clip_end`, avoiding the times above. Do the full
  clips first.
- Decide on `man_s04`, `sat_s04` and a second Kathak full clip.
- Optional: fill the fifth Kathakali storytelling slot.
