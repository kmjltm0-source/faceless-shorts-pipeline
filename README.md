# faceless-shorts-pipeline

An automated production pipeline for faceless YouTube Shorts — curiosity/fact
shorts built end to end from scripts: TTS narration, title top-strips,
subtitle compositing and final assembly, with no on-camera footage.

## What's inside

| File | Purpose |
| --- | --- |
| `gen_tts_en.py` | Generate English narration audio from a script with edge-tts |
| `gen_tts_kokoro.py` | Generate narration audio with the Kokoro TTS engine |
| `build_narration_en.py` | Assemble per-line narration clips into one timed track |
| `make_topstrip_en.py` | Render the branded title top-strip (channel mark + hook title) |
| `build_en_sample01.py` | Composite a full 9:16 Short: footage, top-strip, subtitles, BGM |
| `build_en_sample01_ko.py` | Korean variant of the compositing step |

## Pipeline

1. Write a short script (hook in the first 3 seconds, one mid-video twist,
   abrupt ending).
2. Generate narration per line and assemble it into a timed track.
3. Render the title top-strip for the episode.
4. Composite everything into a vertical 1080×1920 MP4 with burned-in
   subtitles and a looped BGM bed.

## Requirements

- Python 3.10+
- FFmpeg
- edge-tts (and optionally Kokoro) for narration

## Status

Actively used to produce and publish daily Shorts. Scripts are shared as-is
so other creators can adapt the workflow.
