# -*- coding: utf-8 -*-
# en-sample01 TTS: narration_script_en.txt (spoken form, numbers spelled out).
# gTTS returned HTTP 429, so voice engine swapped to edge-tts (same per-line procedure).
import re, subprocess, sys, os

W = "work-en1"
VOICE = "en-US-ChristopherNeural"
lines = [l.strip() for l in open(f"{W}/narration_script_en.txt", encoding="utf-8") if l.strip()]
assert len(lines) == 8, len(lines)
for t in lines:
    assert not re.search(r"[0-9]", t), f"digit in narration: {t}"
chars = sum(len(t.replace(" ", "")) for t in lines)
words = sum(len(t.split()) for t in lines)
print("lines:", len(lines), "chars(no spaces):", chars, "words:", words)
EDGE = os.path.expanduser("~/workspace/venvs/edge-tts/bin/edge-tts")
for i, t in enumerate(lines, 1):
    out = f"{W}/tts/line{i}.mp3"
    r = subprocess.run([EDGE, "--voice", VOICE, "--text", t, "--write-media", out],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("edge-tts failed line", i, r.stderr[-300:]); sys.exit(1)
print("saved with", VOICE)
