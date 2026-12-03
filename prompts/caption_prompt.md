You are watching a performance of an Indian classical dance form.

Write temporally aligned captions that help a viewer with no training in this
dance form understand what is happening. Use only what you can see and hear in
the video. Do not use any outside information about this specific video.

For each segment where something meaningful happens, give:

- start and end time (mm:ss)
- caption: one or two plain sentences, at most 30 words
- character: who the dancer portrays, or null if no character is portrayed
- narrative: what is happening in the story, or null
- emotion: the feeling being expressed, or null
- visual_cues: the specific movements, hand gestures (mudras), gaze or facial
  expressions you are basing this on
- audio_cues: anything in the music or sung lyrics you are basing this on, or null
- confidence: "high", "medium" or "low" for the interpretation in this segment

First decide whether this performance tells a story or character (abhinaya /
storytelling) or is pure rhythmic dance with no story (nritta). If it is pure
rhythmic dance, say so and describe movement, rhythm and structure instead of
inventing a story. If you are unsure, say so.

Return only valid JSON in exactly this shape:

{
  "dance_form_guess": "string",
  "performance_type": "storytelling | pure_dance | unsure",
  "segments": [
    {
      "start": "00:00",
      "end": "00:08",
      "caption": "string",
      "character": "string or null",
      "narrative": "string or null",
      "emotion": "string or null",
      "visual_cues": ["string"],
      "audio_cues": "string or null",
      "confidence": "high | medium | low"
    }
  ]
}
