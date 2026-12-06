# -*- coding: utf-8 -*-
# en-sample01 TTS via Kokoro (local). gTTS=429, edge-tts=SSL proxy error -> local engine.
# Voice: am_michael (US male). Saves line{i}.mp3 to match the sample05 pipeline inputs.
import os, subprocess
import soundfile as sf
from kokoro import KPipeline

W = "work-en1"
lines = [l.strip() for l in open(f"{W}/narration_script_en.txt", encoding="utf-8") if l.strip()]
assert len(lines) == 8
p = KPipeline(lang_code="a")
for i, t in enumerate(lines, 1):
    wav = f"{W}/tts/line{i}.wav"
    mp3 = f"{W}/tts/line{i}.mp3"
    chunks = []
    for gs, ps, audio in p(t, voice="am_michael", speed=1.0):
        chunks.append(audio)
    import numpy as np
    full = np.concatenate(chunks) if len(chunks) > 1 else chunks[0]
    sf.write(wav, full, 24000)
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", wav, mp3])
    print(i, round(len(full) / 24000.0, 2), "s", flush=True)
print("KOKORO_DONE")
