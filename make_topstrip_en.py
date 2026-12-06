# -*- coding: utf-8 -*-
# en-sample01 top strip: same measured layout/colors as sample05 strip.
# Brand: WhyBox (confirmed). Title: "Your Blood Vessels Stretch" / "100,000 km 😮"
# (emoji restored 2026-12-05, placed after line-2 text with a gap so it never covers letters).
from PIL import Image, ImageDraw, ImageFont

BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
ORANGE = (254, 122, 25)
BLUE = (49, 108, 188)
GRAY = (120, 120, 120)
BLACK = (17, 17, 17)

img = Image.new("RGB", (720, 296), "white")
d = ImageDraw.Draw(img)

# logo circle (measured bbox x38-129, y34-125)
d.ellipse([38, 34, 130, 126], fill=ORANGE)
fq = ImageFont.truetype(BOLD, 62)
d.text((84, 79), "?", font=fq, fill="white", anchor="mm")

# brand / handle
fb = ImageFont.truetype(BOLD, 41)
d.text((150, 38), "WhyBox", font=fb, fill=BLUE)
fh = ImageFont.truetype(REG, 33)
d.text((150, 86), "@WhyBox", font=fh, fill=GRAY)

def fit(text, start_size, max_w=668):
    s = start_size
    while s > 30:
        f = ImageFont.truetype(REG, s)
        if d.textlength(text, font=f) <= max_w:
            return f, s
        s -= 2
    return ImageFont.truetype(REG, s), s

f1, s1 = fit("Your Blood Vessels Stretch", 60)
d.text((26, 126), "Your Blood Vessels Stretch", font=f1, fill=BLACK)

# Line 2 + trailing emoji: reserve emoji width + gap in the fit so nothing overlaps or clips.
GAP = 16
LINE2 = "100,000 km"
s2 = 60
while s2 > 30:
    f2 = ImageFont.truetype(REG, s2)
    if d.textlength(LINE2, font=f2) + GAP + s2 <= 668:
        break
    s2 -= 2
print("title sizes:", s1, s2)
d.text((26, 192), LINE2, font=f2, fill=BLACK)

# Render the emoji on its own layer (NotoColorEmoji is a bitmap font, native size 109 here),
# crop to content, scale to ~text height, and paste after the line-2 text with a gap.
tmp = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
td = ImageDraw.Draw(tmp)
td.text((16, 16), "\U0001F62E", font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
bbox = tmp.getbbox()
emoji_img = tmp.crop(bbox)
emoji_img = emoji_img.resize((s2, s2), Image.LANCZOS)
text_right = 26 + d.textlength(LINE2, font=f2)
tb = d.textbbox((26, 192), LINE2, font=f2)
text_cy = (tb[1] + tb[3]) // 2
img.paste(emoji_img, (int(text_right) + GAP, text_cy - s2 // 2), emoji_img)
print("emoji at x:", int(text_right) + GAP, "size:", s2)

img.save("work-en1/topstrip_en.png")
print("saved work-en1/topstrip_en.png")
