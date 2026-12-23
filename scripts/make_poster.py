# -*- coding: utf-8 -*-
"""Compose final 4K poster typography over the rendered S16 poster source."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "renders" / "poster" / "poster_raw_4k.png"
OUT = ROOT / "output" / "chengdu_poster_4k.png"
W, H = 3840, 2160
SERIF = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Black.ttf")
SERIF_B = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Bold.ttf")
SANS = str(ROOT / "assets" / "fonts" / "NotoSansSC-Regular.ttf")
def tracked(draw, text, fnt, x, y, fill, tracking=0.0):
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x
def tracked_w(draw, text, fnt, tracking=0.0):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * max(0, len(text) - 1)
img = Image.open(SRC).convert("RGB").resize((W, H), Image.LANCZOS)
# cinematic bottom + lower-left gradient (keeps typography legible over the skyline)
import numpy as np
yy = np.arange(H, dtype=np.float32)[:, None] / H
xx = np.arange(W, dtype=np.float32)[None, :] / W
t = np.clip((yy - 0.50) / 0.50, 0.0, 1.0)
a_bottom = 222.0 * (t ** 1.35)
left = np.clip((0.62 - xx) / 0.62, 0.0, 1.0) ** 1.5
a_left = 105.0 * left * np.clip((yy - 0.48) / 0.22, 0.0, 1.0)
alpha = np.clip(a_bottom + a_left * (1.0 - a_bottom / 255.0), 0.0, 255.0).astype(np.uint8)
dark = Image.new("RGBA", (W, H), (8, 12, 22, 255)); dark.putalpha(Image.fromarray(alpha, "L"))
base = Image.alpha_composite(img.convert("RGBA"), dark)
layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
f_title = ImageFont.truetype(SERIF, 176)
f_sub = ImageFont.truetype(SANS, 46)
f_tag = ImageFont.truetype(SERIF_B, 62)
x0, y0 = 190, 1470
d.rectangle([x0, y0 - 36, x0 + 360, y0 - 28], fill=(238, 198, 128, 235))
tracked(d, "成都 · 烟火与雪山", f_title, x0, y0, (250, 240, 222, 255), tracking=10)
y1 = y0 + 248
d.rectangle([x0, y1 - 20, x0 + 1280, y1 - 16], fill=(238, 198, 128, 190))
tracked(d, "CHENGDU", f_sub, x0, y1 + 6, (240, 214, 172, 240), tracking=26)
tracked(d, "A Blender AI Concept Film", f_sub, x0 + 640, y1 + 6, (214, 204, 190, 220), tracking=8)
tracked(d, "雪山下的公园城市  烟火里的幸福成都", f_tag, x0, y1 + 104, (242, 228, 204, 238), tracking=6)
# shadow
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), mask=layer.split()[3])
sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.putalpha(sh.split()[3].point(lambda a: int(a * 0.6)))
sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh2.paste(sh, (0, 8))
base = Image.alpha_composite(base, sh2)
base = Image.alpha_composite(base, layer)
OUT.parent.mkdir(parents=True, exist_ok=True)
base.convert("RGB").save(OUT, compress_level=4)
print("wrote", OUT, base.size)
