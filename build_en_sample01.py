# -*- coding: utf-8 -*-
# en-sample01 build: sample05 pipeline inherited (white 3-band letterbox, top strip,
# drawtext captions, fixed BGM track). All footage is real video downloaded from YouTube.
import json, subprocess, os
from PIL import ImageFont

W = "work-en1"
timing = json.load(open(f"{W}/timing_en.json"))
segs = timing["segments"]
starts = [s["start"] for s in segs]
TAIL = 0.15
total = timing["narr_total"] + TAIL
bounds = starts + [total]
frames = [round((bounds[i+1] - bounds[i]) * 30) for i in range(8)]
print("card frames:", frames, "sum:", sum(frames), "total:", round(total, 2))

ENC = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-an"]
def run(cmd):
    subprocess.check_call(cmd)

A = f"{W}/assets"
def seg(out, src, ss, nframes, vf):
    run(["ffmpeg","-y","-v","error","-ss",str(ss),"-i",src,"-t",str(nframes/30),
         "-vf",vf]+ENC+[out])

# S1 claim: real beating heart close-up (Visible Heart Lab) 1280x720 -> crop 1080x720
seg(f"{W}/seg/s1.mp4", f"{A}/heart.mp4", 18.0, frames[0], "crop=1080:720:100:0,scale=720:480,fps=30")
# S2 lay them out: capillary network with flowing cells (480x360 -> upscale)
# NOTE: capflow.mp4 opens with a title card until ~4s; real flow starts after.
seg(f"{W}/seg/s2.mp4", f"{A}/capflow.mp4", 6.0, frames[1], "scale=720:540,crop=720:480:0:30,fps=30")
# S3 the number: same capillary flow, different stretch
seg(f"{W}/seg/s3.mp4", f"{A}/capflow.mp4", 28.0, frames[2], "scale=720:540,crop=720:480:0:30,fps=30")
# S4 thinner than a hair: human hair under microscope x340 (640x480)
seg(f"{W}/seg/s4.mp4", f"{A}/hair.mp4", 1.5, frames[3], "scale=720:540,crop=720:480:0:30,fps=30")
# S5 big vessels: real coronary angiography (480x360, crop skips top annotation)
seg(f"{W}/seg/s5.mp4", f"{A}/angio.mp4", 0.8, frames[4], "crop=480:320:0:28,scale=720:480,fps=30")
# S6 twist: Earth from ISS, real footage (640x360)
seg(f"{W}/seg/s6.mp4", f"{A}/iss.mp4", 8.0, frames[5], "crop=540:360:50:0,scale=720:480,fps=30")
# S7 inside you: man running, full body real footage (640x360)
seg(f"{W}/seg/s7.mp4", f"{A}/run.mp4", 4.5, frames[6], "crop=540:360:50:0,scale=720:480,fps=30")
# S8 verdict: heart on the rig — close-up (44.4~45.9) cutting to the wide lab shot (~46+).
# (42s+ and 25.5s windows land on talking-head interview shots; verified by frame probes.)
seg(f"{W}/seg/s8.mp4", f"{A}/heart.mp4", 44.4, frames[7], "crop=1080:720:100:0,scale=720:480,fps=30")

with open(f"{W}/seg/list.txt","w") as f:
    for i in range(1, 9):
        f.write(f"file 's{i}.mp4'\n")
run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{W}/seg/list.txt","-c","copy",f"{W}/band_en.mp4"])

CAPS = [
    ("Your blood vessels are hiding", "a ridiculous secret"),
    ("Pull them all out and", "lay them in one line"),
    ("They would stretch about", "100,000 kilometers"),
    ("Almost all of it is capillaries,", "thinner than a single hair"),
    ("The big vessels you can see?", "Barely a rounding error"),
    ("Enough to circle the Earth", "about 2.5 times"),
    ("And all of it is folded up", "inside you right now"),
    ("A 100,000 km highway", "hidden inside your body"),
]
os.makedirs(f"{W}/cap", exist_ok=True)
for i, (a, b) in enumerate(CAPS, 1):
    open(f"{W}/cap/c{i}a.txt","w").write(a)
    open(f"{W}/cap/c{i}b.txt","w").write(b)

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
_pil = ImageFont.truetype(FONT, 54)
def fit_size(text):
    s = 54
    while s > 36 and _pil.getlength(text) * (s / 54) > 700:
        s -= 2
    return s

parts = [f"color=c=white:s=720x1280:r=30:d={total:.3f}[base]",
         "[base][0:v]overlay=0:296:shortest=1[v1]",
         "[v1][1:v]overlay=0:0[v2]"]
draws = []
for i in range(8):
    s, e = bounds[i], bounds[i+1]
    for j, y in (("a", 788), ("b", 858)):
        text = CAPS[i][0] if j == "a" else CAPS[i][1]
        fs = fit_size(text)
        draws.append(f"drawtext=fontfile={FONT}:textfile={W}/cap/c{i+1}{j}.txt:fontsize={fs}:fontcolor=black:x=(w-text_w)/2:y={y}:enable='between(t\\,{s:.3f}\\,{e:.3f})'")
parts.append("[v2]" + ",\n".join(draws) + "[v]")
parts.append("[2:a]volume=1.0[narr]")
parts.append("[3:a]volume=0.32[bgmv]")
parts.append("[narr][bgmv]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,volume=0.9[a]")
open(f"{W}/graph_en.txt","w").write(";\n".join(parts))

run(["ffmpeg","-y","-v","error","-i",f"{W}/band_en.mp4","-loop","1","-framerate","30","-i",f"{W}/topstrip_en.png",
     "-i",f"{W}/narration_en.wav","-i",f"{W}/bgm_loop.wav",
     "-filter_complex", ";\n".join(parts),
     "-map","[v]","-map","[a]","-t",f"{total:.3f}",
     "-c:v","libx264","-pix_fmt","yuv420p","-r","30","-c:a","aac","-shortest",f"{W}/en-sample01.mp4"])
run(["ffmpeg","-y","-v","error","-i",f"{W}/en-sample01.mp4","-vf","scale=480:854","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac",f"{W}/en-sample01-play.mp4"])
print("BUILD_DONE", round(total, 2))
