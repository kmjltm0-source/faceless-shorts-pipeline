# -*- coding: utf-8 -*-
# en-sample01 KO review copy: identical to build_en_sample01.py final assembly,
# but bottom captions are Korean (for user review). Upload version stays English.
# Reuses band_en.mp4 / topstrip_en.png / narration_en.wav / bgm_loop.wav (loop-extended BGM).
import json, subprocess, os
from PIL import ImageFont

W = "work-en1"
timing = json.load(open(f"{W}/timing_en.json"))
segs = timing["segments"]
starts = [s["start"] for s in segs]
TAIL = 0.15
total = timing["narr_total"] + TAIL
bounds = starts + [total]

CAPS = [
    ("네 혈관에는 말도 안 되는", "비밀이 숨어 있어"),
    ("전부 꺼내서", "한 줄로 이으면"),
    ("과학자들 추정으로", "약 십만 킬로미터가 돼"),
    ("거의 전부가 머리카락 한 가닥보다", "가는 모세혈관이야"),
    ("눈에 보이는 큰 혈관은", "오차 수준밖에 안 돼"),
    ("지구를 두 바퀴 반", "돌 수 있는 길이야"),
    ("그게 전부 지금", "네 몸 안에 접혀 들어 있어"),
    ("네 몸속에 숨은", "십만 킬로미터 고속도로"),
]
os.makedirs(f"{W}/cap-ko", exist_ok=True)
for i, (a, b) in enumerate(CAPS, 1):
    open(f"{W}/cap-ko/c{i}a.txt", "w").write(a)
    open(f"{W}/cap-ko/c{i}b.txt", "w").write(b)

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
_pil = ImageFont.truetype(FONT, 54)
def fit_size(text):
    s = 54
    while s > 36 and _pil.getlength(text) * (s / 54) > 700:
        s -= 2
    return s

def run(cmd):
    subprocess.check_call(cmd)

parts = [f"color=c=white:s=720x1280:r=30:d={total:.3f}[base]",
         "[base][0:v]overlay=0:296:shortest=1[v1]",
         "[v1][1:v]overlay=0:0[v2]"]
draws = []
for i in range(8):
    s, e = bounds[i], bounds[i+1]
    for j, y in (("a", 788), ("b", 858)):
        text = CAPS[i][0] if j == "a" else CAPS[i][1]
        fs = fit_size(text)
        draws.append(f"drawtext=fontfile={FONT}:textfile={W}/cap-ko/c{i+1}{j}.txt:fontsize={fs}:fontcolor=black:x=(w-text_w)/2:y={y}:enable='between(t\\,{s:.3f}\\,{e:.3f})'")
parts.append("[v2]" + ",\n".join(draws) + "[v]")
parts.append("[2:a]volume=1.0[narr]")
parts.append("[3:a]volume=0.32[bgmv]")
parts.append("[narr][bgmv]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,volume=0.9[a]")
open(f"{W}/graph_en_ko.txt", "w").write(";\n".join(parts))

run(["ffmpeg", "-y", "-v", "error", "-i", f"{W}/band_en.mp4", "-loop", "1", "-framerate", "30", "-i", f"{W}/topstrip_en.png",
     "-i", f"{W}/narration_en.wav", "-i", f"{W}/bgm_loop.wav",
     "-filter_complex", ";\n".join(parts),
     "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest", f"{W}/en-sample01-ko.mp4"])
run(["ffmpeg", "-y", "-v", "error", "-i", f"{W}/en-sample01-ko.mp4", "-vf", "scale=480:854", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", f"{W}/en-sample01-ko-play.mp4"])
print("BUILD_KO_DONE", round(total, 2))
