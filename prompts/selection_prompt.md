You are helping me screen Indian classical dance videos for a class research project. You can inspect individual frames of a YouTube video but cannot watch or hear it continuously, so this task only asks for things you can check from frames, the title and description, and web sources. I will watch every video myself and choose the clip windows and key events. If you are not sure about anything, write UNKNOWN instead of guessing.

I have attached two CSV files of public YouTube videos:

- **shortlist.csv**: 120 videos to check first, 10 storytelling and 5 pure dance per form. Columns include dance_form, performance_type, title, url and duration_s.
- **candidates.csv**: all 505 search results, the backup pool. Use it only to replace rejected shortlist videos.

## Task

For each of the 8 forms (Bharatanatyam, Kathak, Kathakali, Kuchipudi, Odissi, Manipuri, Mohiniattam, Sattriya) I need **5 storytelling** videos (abhinaya: the dancer portrays a character and a story) and **2 pure dance** videos (nritta: rhythmic dance with no character or story).

**Work on one form per reply**, in the order above. After each form, wait for me to say "next".

For the current form, go through its shortlist rows in order. For each video, inspect frames spread across the whole video (about one every 60 seconds) and decide ACCEPT or REJECT. Reject a video if any of these is true:

- it is not actually that dance form (search results sometimes include other forms)
- any inspected frame after the first 10 seconds shows on-screen text: titles, captions, subtitles or lyric overlays
- it looks like a class, lesson, demonstration, talk or interview rather than a performance
- the title or description shows it is not the type listed (for example a "tillana" listed as storytelling)
- the dancer is hard to see in most frames (very dark, far away, or heavily edited)

When a video is rejected, replace it with the next suitable video of the same form and type from candidates.csv that is not in shortlist.csv. Stop when the form has 5 storytelling and 2 pure-dance videos.

For each ACCEPTED video, give:

1. The piece name if the title or description states it (for example "Krishna nee begane baro, padam"); otherwise UNKNOWN.
2. The frame times you inspected, and any frame times where you saw text (for example a name card at 0:05).
3. Choose 2 storytelling videos per form whose piece is named and likely to have published lyrics, and mark them `full` in notes.
4. For those 2 `full` videos only: the lyrics of the piece with an English translation, and the URL of each page where you found them. Search the web for these; do not translate or reconstruct lyrics yourself. If you cannot find a source for one, say so and mark a different storytelling video `full` instead.

## Video keys

Use these form codes: Bharatanatyam `bha`, Kathak `kat`, Kathakali `kkl`, Kuchipudi `kuc`, Odissi `odi`, Manipuri `man`, Mohiniattam `moh`, Sattriya `sat`. Storytelling videos are `<code>_s01` to `<code>_s05`; pure-dance videos are `<code>_n01` and `<code>_n02` (for example `odi_s03`, `kat_n01`).

## Output for each form

1. A short list of every video you checked, with ACCEPT or REJECT and a one-line reason.
2. One CSV code block of the 7 accepted videos. Leave clip_start and clip_end blank; I fill those in.

```csv
video_key,dance_form,performance_type,url,title,piece,clip_start,clip_end,has_caption_track,notes
```

performance_type is exactly `storytelling` or `pure_dance`; has_caption_track is `no`; notes holds `full` where it applies, any frame times with text, and anything I should double-check. Put any value containing a comma in double quotes.

3. For the 2 `full` videos, their lyrics, translation and source URLs, under their video_keys.

## Final files, after all 8 forms

When I say "final", combine every form into downloadable files:

1. **videos.csv**: all 56 accepted videos (7 per form) in the format above, ordered by form as listed, storytelling before pure dance.
2. **screening_log.csv**: every video you checked, accepted or rejected, with columns `dance_form,performance_type,url,title,source,decision,reason,video_key` (source is `shortlist` or `candidates`; video_key is blank for rejected videos).
3. **lyrics.md**: the lyrics, translations and source URLs for the 16 `full` videos, under their video_keys.

Use exactly the rows you gave in the per-form replies, including any corrections I asked for. Keep every reply concise: no summaries or explanations beyond what is asked.

Start with Bharatanatyam.
