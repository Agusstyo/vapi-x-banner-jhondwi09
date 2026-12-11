#!/usr/bin/env python3
"""Original X banner for @jhondwi09 — airdrop hunter theme. 1500x500, dark.
All artwork is drawn programmatically (no external/copyrighted images).
Rendered at 2x and downscaled for smoothness."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W, H = 1500 * S, 500 * S
random.seed(1279)

BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
XBOLD = "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf"
SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

CYAN = (56, 224, 255)
VIOLET = (150, 92, 255)
GOLD = (255, 196, 64)
WHITE = (245, 248, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- background ----------
img = Image.new("RGB", (W, H))
px = img.load()
top = (4, 6, 18)
mid = (9, 14, 38)
bot = (16, 10, 34)
for y in range(H):
    t = y / H
    c = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, bot, (t - 0.5) * 2)
    for x in range(0, W, 4):
        px[x, y] = c
        px[min(x + 1, W - 1), y] = c
        px[min(x + 2, W - 1), y] = c
        px[min(x + 3, W - 1), y] = c

# radial glows
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([-500 * S, -320 * S, 700 * S, 300 * S], fill=(10, 60, 90))      # cyan TL
gd.ellipse([950 * S, -260 * S, 1900 * S, 320 * S], fill=(52, 22, 92))     # violet TR
gd.ellipse([500 * S, 300 * S, 1050 * S, 640 * S], fill=(26, 30, 70))      # center low
glow = glow.filter(ImageFilter.GaussianBlur(90 * S))
img = Image.blend(img, Image.blend(img, glow, 0.85), 0.55)

d = ImageDraw.Draw(img, "RGBA")

# faint perspective grid (floor)
horizon = 400 * S
for i in range(-14, 15):
    x_top = W // 2 + i * 46 * S
    x_bot = W // 2 + i * 150 * S
    d.line([(x_top, horizon), (x_bot, H)], fill=(56, 224, 255, 26), width=2)
for j in range(6):
    y = horizon + int((j / 5) ** 1.7 * (H - horizon))
    d.line([(0, y), (W, y)], fill=(56, 224, 255, 30), width=2)
d.line([(0, horizon), (W, horizon)], fill=(56, 224, 255, 90), width=3)

# stars / particles
for _ in range(240):
    x, y = random.randrange(W), random.randrange(int(H * 0.82))
    if 380 * S < x < 1120 * S and 90 * S < y < 350 * S:
        continue  # keep text zone clean
    r = random.choice([1, 1, 2, 2, 3]) * S // 2 + 1
    a = random.randrange(40, 190)
    col = random.choice([WHITE, CYAN, GOLD])
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))


def coin(cx, cy, r, alpha=255):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 190, 60, alpha),
              outline=(255, 226, 140, alpha), width=max(2, r // 7))
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72],
              outline=(214, 148, 20, alpha), width=max(2, r // 9))
    f = ImageFont.truetype(BLACK, int(r * 1.05))
    d.text((cx, cy), "$", font=f, fill=(150, 96, 8, alpha), anchor="mm")


def parachute(cx, cy, scale, canopy, alpha=255):
    """cy = top of canopy. Crate hangs below."""
    w = 92 * S * scale
    h = 34 * S * scale
    # canopy (segmented dome)
    d.pieslice([cx - w / 2, cy, cx + w / 2, cy + h * 2], 180, 360,
               fill=canopy + (alpha,), outline=(255, 255, 255, alpha), width=max(2, int(2 * S * scale)))
    for t in (-0.33, 0.0, 0.33):
        d.line([(cx + t * w, cy + h * (0.32 if t else 0.12)), (cx + t * w * 0.55, cy + h * 1.02)],
               fill=(255, 255, 255, int(alpha * 0.65)), width=max(1, int(1.6 * S * scale)))
    crate_w = 40 * S * scale
    crate_y = cy + h * 1.55
    for sx in (-w / 2 + 4 * S * scale, w / 2 - 4 * S * scale):
        d.line([(cx + sx, cy + h), (cx + math.copysign(crate_w / 2, sx), crate_y)],
               fill=(230, 240, 255, int(alpha * 0.85)), width=max(1, int(1.8 * S * scale)))
    # crate
    d.rounded_rectangle([cx - crate_w / 2, crate_y, cx + crate_w / 2, crate_y + crate_w * 0.82],
                        radius=int(5 * S * scale), fill=(24, 34, 66, alpha),
                        outline=(120, 220, 255, alpha), width=max(2, int(2.2 * S * scale)))
    d.line([(cx - crate_w / 2, crate_y + crate_w * 0.41), (cx + crate_w / 2, crate_y + crate_w * 0.41)],
           fill=(120, 220, 255, int(alpha * 0.7)), width=max(1, int(1.6 * S * scale)))
    d.line([(cx, crate_y), (cx, crate_y + crate_w * 0.82)],
           fill=(120, 220, 255, int(alpha * 0.7)), width=max(1, int(1.6 * S * scale)))
    return crate_y + crate_w * 0.82


# airdrops (keep bottom-left profile-pic zone clear of key art)
parachute(215 * S, 52 * S, 1.05, (255, 122, 64))
parachute(1310 * S, 66 * S, 0.92, (56, 224, 255))
parachute(1175 * S, 150 * S, 0.55, (150, 92, 255), alpha=210)
parachute(330 * S, 168 * S, 0.5, (255, 196, 64), alpha=200)

# coins scattered (avoid center text block x 430-1070, y 150-340)
for (cx, cy, r) in [(140, 330, 26), (420, 96, 18), (1090, 84, 20), (1395, 300, 28),
                    (1255, 385, 17), (565, 392, 15), (930, 398, 16), (95, 150, 15),
                    (1440, 130, 16), (700, 70, 13), (820, 62, 11)]:
    coin(cx * S, cy * S, r * S)

# small chain/link rings top center-right
for (cx, cy, r, col) in [(1020, 130, 13, CYAN), (1052, 118, 13, VIOLET)]:
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
              outline=col + (220,), width=4 * S)

# ---------- text ----------
img = img.convert("RGBA")

def text_w(txt, font):
    b = d.textbbox((0, 0), txt, font=font)
    return b[2] - b[0]


def gradient_text(cx, cy, txt, font, c1, c2, tracking=0):
    tw = sum(text_w(ch, font) + tracking for ch in txt) - tracking
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    x = cx - tw / 2
    for i, ch in enumerate(txt):
        t = i / max(1, len(txt) - 1)
        ld.text((x, cy), ch, font=font, fill=lerp(c1, c2, t) + (255,), anchor="lm")
        x += text_w(ch, font) + tracking
    return layer


# main handle with glow
f_main = ImageFont.truetype(BLACK, 118 * S)
handle = "@jhondwi09"
main_layer = gradient_text(W // 2, 205 * S, handle, f_main, (255, 255, 255), (170, 235, 255))
glow_txt = main_layer.filter(ImageFilter.GaussianBlur(10 * S))
img.alpha_composite(glow_txt)
img.alpha_composite(glow_txt)
img.alpha_composite(main_layer)

d = ImageDraw.Draw(img, "RGBA")

# accent rule with center diamond
rule_y = 272 * S
rw = 300 * S
for i in range(rw):
    t = i / rw
    col = lerp(CYAN, GOLD, t)
    d.line([(W // 2 - rw // 2 + i, rule_y), (W // 2 - rw // 2 + i, rule_y + 3 * S)], fill=col + (255,))
cx = W // 2
d.polygon([(cx, rule_y - 7 * S), (cx + 9 * S, rule_y + 1 * S), (cx, rule_y + 10 * S), (cx - 9 * S, rule_y + 1 * S)],
          fill=GOLD + (255,))

# subtitle
f_sub = ImageFont.truetype(XBOLD, 43 * S)
sub_layer = gradient_text(W // 2, 318 * S, "Airdrop Hunter | Web3 Grind", f_sub, CYAN, GOLD, tracking=2 * S)
img.alpha_composite(sub_layer)

# small top-center tag
f_tag = ImageFont.truetype(SEMI, 21 * S)
tag = "CRYPTO  ·  AIRDROPS  ·  WEB3"
tag_layer = gradient_text(W // 2, 118 * S, tag, f_tag, (160, 200, 235), (160, 200, 235), tracking=6 * S)
img.alpha_composite(tag_layer)

# vignette
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
vd.ellipse([-W * 0.18, -H * 0.55, W * 1.18, H * 1.35], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(120 * S))
black = Image.new("RGB", (W, H), (0, 0, 0))
img = Image.composite(img.convert("RGB"), black, vig)

out = img.resize((1500, 500), Image.LANCZOS)
out.save("/home/hatch/workspace/vapi-agent/banner-task-127a/banner.png")
img.save("/home/hatch/workspace/vapi-agent/banner-task-127a/banner-2x.png")
print("saved", out.size)
