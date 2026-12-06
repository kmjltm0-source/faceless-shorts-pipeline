# -*- coding: utf-8 -*-
# en-sample01 narration assembly: trim silence per line -> atempo to target rate -> concat.
# English target: ~880 chars/min (no spaces), Zack-style fast mechanism pace (~170 wpm).
import json, subprocess, os, re

W = "work-en1"
GAP = 0.22
LEAD = 0.10
TARGET_RATE = 880.0

def dur(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path])
    return float(out.strip())

def speech_dur(path):
    out = subprocess.run(["ffmpeg","-i",path,"-af","silencedetect=noise=-45dB:d=0.25","-f","null","-"],
                         capture_output=True, text=True).stderr
    total = dur(path)
    sil = 0.0
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    for s, e in zip(starts, ends):
        sil += e - s
    if len(starts) > len(ends):
        sil += total - starts[-1]
    return total - sil

lines = [l.strip() for l in open(f"{W}/narration_script_en.txt", encoding="utf-8") if l.strip()]
chars = sum(len(t.replace(" ", "")) for t in lines)
words = sum(len(t.split()) for t in lines)
raw_speech = sum(speech_dur(f"{W}/tts/line{i}.mp3") for i in range(1, 9))
speed = TARGET_RATE / (chars / (raw_speech / 60))
speed = min(max(speed, 0.9), 1.4)
print(f"chars={chars} words={words} raw_speech={raw_speech:.2f}s -> SPEED={speed:.3f}")

os.makedirs(f"{W}/tts/wav", exist_ok=True)
TRIM = ("silenceremove=start_periods=1:start_silence=0.05:start_threshold=-50dB,"
        "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-50dB,areverse")
durs = []
for i in range(1, 9):
    src = f"{W}/tts/line{i}.mp3"
    dst = f"{W}/tts/wav/line{i}.wav"
    subprocess.check_call(["ffmpeg","-y","-v","error","-i",src,"-af",f"{TRIM},atempo={speed:.3f}","-ar","44100","-ac","1",dst])
    durs.append(dur(dst))
    print(i, round(durs[-1],3))

subprocess.check_call(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=44100:cl=mono","-t",str(GAP),f"{W}/tts/wav/gap.wav"])
subprocess.check_call(["ffmpeg","-y","-v","error","-f","lavfi","-i","anullsrc=r=44100:cl=mono","-t",str(LEAD),f"{W}/tts/wav/lead.wav"])

with open(f"{W}/tts/wav/list.txt","w") as f:
    f.write("file 'lead.wav'\n")
    for i in range(1, 9):
        f.write(f"file 'line{i}.wav'\n")
        if i < 8:
            f.write("file 'gap.wav'\n")
subprocess.check_call(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",f"{W}/tts/wav/list.txt","-c","copy",f"{W}/narration_en.wav"])

segments = []
t = LEAD
for i, d in enumerate(durs, 1):
    segments.append({"line": i, "start": round(t,3), "dur": round(d,3), "end": round(t+d,3)})
    t += d + GAP
total = t - GAP
rate = chars / (sum(durs) / 60)
wpm = words / (sum(durs) / 60)
print("narration total:", round(total,3), "| rate:", round(rate,1), "chars/min |", round(wpm,1), "wpm")
json.dump({"segments": segments, "narr_total": round(total,3), "speed": round(speed,3),
           "chars": chars, "words": words, "speech_rate": round(rate,1), "wpm": round(wpm,1)},
          open(f"{W}/timing_en.json","w"), ensure_ascii=False, indent=1)
