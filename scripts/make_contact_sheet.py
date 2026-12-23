# -*- coding: utf-8 -*-
"""Build contact sheets. Modes: previs (4x4 previs stills) or final (every 5s from final frames)."""
import sys, argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import timeline as T

SERIF = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Bold.ttf")
SANS = str(ROOT / "assets" / "fonts" / "NotoSansSC-Regular.ttf")

def fit_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def make_sheet(items, out_path, cols=4, tile_w=480, tile_h=270, title="《成都 · 烟火与雪山》预演 CONTACT SHEET", sub="", header_h=84, label_h=34, bg=(12,16,24)):
    rows = (len(items) + cols - 1) // cols
    W = cols * tile_w; H = header_h + rows * (tile_h + label_h) + 12
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    f_title = fit_font(SERIF, 30); f_sub = fit_font(SANS, 15); f_lab = fit_font(SANS, 15); f_tc = fit_font(SANS, 13)
    d.text((20, 14), title, font=f_title, fill=(244, 232, 210))
    if sub:
        d.text((22, 54), sub, font=f_sub, fill=(170, 186, 204))
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x = c * tile_w; y = header_h + r * (tile_h + label_h)
        im = Image.open(it["path"]).convert("RGB")
        im = im.resize((tile_w, tile_h), Image.LANCZOS)
        img.paste(im, (x, y))
        # subtle border
        d.rectangle([x, y, x + tile_w - 1, y + tile_h - 1], outline=(40, 52, 68), width=1)
        # label bar
        d.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(18, 24, 34))
        d.text((x + 12, y + tile_h + 7), it["label"], font=f_lab, fill=(245, 226, 190))
        tw = d.textlength(it.get("sub", ""), font=f_tc)
        d.text((x + tile_w - tw - 12, y + tile_h + 9), it.get("sub", ""), font=f_tc, fill=(150, 172, 196))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, quality=92)
    print("wrote", out_path, img.size)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="previs"); ap.add_argument("--out", default="")
    args = ap.parse_args()
    if args.mode == "previs":
        fr = {"S01":30,"S02":48,"S03":50,"S04":50,"S05":60,"S06":60,"S07":60,"S08":60,"S09":50,"S10":50,"S11":70,"S12":50,"S13":60,"S14":50,"S15":60,"S16":90}
        items = []
        for s in T.SHOTS:
            items.append({"path": ROOT / "renders" / "previs" / f"{s['id']}.png", "label": f"{s['id']} · {s['title']}", "sub": f"{T.tc_short(s['start'])}  {s['dur']:.0f}s"})
        make_sheet(items, args.out or ROOT / "output" / "previs_contact_sheet.jpg",
                   title="《成都 · 烟火与雪山》 16 镜预演 CONTACT SHEET",
                   sub="960×540 · 16 samples · EEVEE Next  |  75s / 24fps / 16 shots / 1800 frames")
    else:
        items = []
        # every 5 seconds from 0:00 to 1:10, plus 1:14 end-card frame -> 16 tiles
        secs = list(range(0, 75, 5)) + [74]
        for sec in secs:
            f = min(sec * T.FPS + 6, 1799)
            items.append({"path": ROOT / "renders" / "final_frames" / f"frame_{f:04d}.png", "label": f"{sec//60}:{sec%60:02d}", "sub": f"frame {f}"})
        make_sheet(items, args.out or ROOT / "output" / "contact_sheet.jpg", cols=4,
                   title="《成都 · 烟火与雪山》 成片 CONTACT SHEET",
                   sub="每 5 秒一格 + 片尾 1:14  |  1920×1080 · 24fps · 1800 frames · 1:15.000")
if __name__ == "__main__":
    main()
