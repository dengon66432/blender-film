# -*- coding: utf-8 -*-
"""Final edit: assemble 1800 frames from shot renders + 12-frame handles, apply 6-frame motivated transitions,
opening title / end card, fades; then encode 1080p24 H.264/AAC MP4.
Pure Python (PIL + numpy + ffmpeg).
"""
import sys, os, math, shutil, time, subprocess, argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import timeline as T

W, H = 1920, 1080
FPS = 24
RENDERS = ROOT / "renders"
FINAL = RENDERS / "final_frames"
FINAL.mkdir(parents=True, exist_ok=True)
FFMPEG = str(ROOT / "tools" / "ffmpeg.exe")
FONT_SERIF = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Black.ttf")
FONT_SERIF_B = str(ROOT / "assets" / "fonts" / "NotoSerifSC-Bold.ttf")
FONT_SANS = str(ROOT / "assets" / "fonts" / "NotoSansSC-Regular.ttf")

# ----------------------------------------------------------------------------- basic helpers
def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def lerp(a, b, m):
    return a * (1.0 - m[..., None]) + b * m[..., None]

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
XN = XX / (W - 1); YN = YY / (H - 1)
ASPECT = W / H

def load_img(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0

def save_img(arr, path, compress=2):
    a = np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a, "RGB").save(path, compress_level=compress)

def shot_file(sid, local):
    idx = int(local) + 7
    return RENDERS / sid / f"f_{idx:04d}.png"

def load_shot(sid, local):
    p = shot_file(sid, local)
    if not p.exists():
        raise FileNotFoundError(f"missing render {p}")
    return load_img(p)

# ----------------------------------------------------------------------------- noise fields
_NOISE = {}
def fractal_noise(seed=1, base=5, octaves=4):
    key = (seed, base, octaves)
    if key in _NOISE:
        return _NOISE[key]
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), dtype=np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        gh = max(2, int(base * (2 ** o)))
        gw = max(2, int(base * (2 ** o) * ASPECT))
        g = (rng.random((gh, gw)) * 255).astype(np.uint8)
        img = Image.fromarray(g, "L").resize((W, H), Image.BICUBIC)
        out += np.asarray(img, dtype=np.float32) / 255.0 * amp
        tot += amp; amp *= 0.5
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    _NOISE[key] = out
    return out

# ----------------------------------------------------------------------------- transitions (6 frames each)
def tr_glow_radial(A, B, p):
    cx, cy = 0.40, 0.46
    dx = (XN - cx) * ASPECT; dy = YN - cy
    dist = np.sqrt(dx * dx + dy * dy) / 1.15
    R = 0.04 + p * 1.42
    m = sstep(0.0, 0.15, R - dist)
    edge = np.exp(-((dist - (R - 0.07)) / 0.11) ** 2)
    out = lerp(A, B, m)
    glow = (0.45 + 0.55 * math.sin(math.pi * p))
    out += np.array([1.0, 0.72, 0.34], np.float32)[None, None, :] * (edge * glow)[..., None] * 0.7
    out = out * (1.0 + 0.10 * math.sin(math.pi * p)) + np.array([1.0, 0.55, 0.22], np.float32) * 0.06 * math.sin(math.pi * p)
    return out

def _wipe(A, B, p, axis, color, width=0.22, reverse=False, glow=0.55, wash=0.08):
    if axis == 'diag':
        c = XN * 0.82 + (1.0 - YN) * 0.18
    elif axis == 'diag2':
        c = XN * 0.78 + YN * 0.22
    else:
        c = XN
    edge_pos = (-0.22 + 1.45 * p) if not reverse else (1.22 - 1.45 * p)
    if not reverse:
        m = sstep(0.0, width, c - edge_pos)
    else:
        m = sstep(0.0, width, edge_pos - c)
    edge = np.exp(-((m - 0.5) / 0.22) ** 2)
    out = lerp(A, B, m)
    out += np.array(color, np.float32)[None, None, :] * edge[..., None] * glow * (0.55 + 0.45 * math.sin(math.pi * p))
    out += np.array(color, np.float32) * wash * math.sin(math.pi * p)
    return out

def tr_red_wipe(A, B, p):
    return _wipe(A, B, p, 'diag', (1.0, 0.22, 0.10), 0.24, reverse=True, glow=0.55, wash=0.08)

def tr_gold_red_wipe(A, B, p):
    return _wipe(A, B, p, 'diag2', (1.0, 0.72, 0.30), 0.25, reverse=False, glow=0.6, wash=0.08)

def tr_leaf_wipe(A, B, p):
    c = XN * 0.80 + (1.0 - YN) * 0.25
    w = 0.05 * np.sin(YN * 14.0 + p * 6.0) + 0.03 * np.sin(YN * 29.0 + 1.3)
    edge_pos = -0.25 + 1.5 * p
    m = sstep(0.0, 0.17, c + w - edge_pos)
    edge = np.exp(-((m - 0.5) / 0.22) ** 2)
    out = lerp(A, B, m)
    out += np.array([0.55, 0.92, 0.45], np.float32)[None, None, :] * edge[..., None] * 0.55 * (0.6 + 0.4 * math.sin(math.pi * p))
    return out

def tr_steam_noise(A, B, p, seed=11, warm=(1.0, 0.92, 0.80), glow=0.55):
    N = fractal_noise(seed, 4, 4)
    N2 = fractal_noise(seed + 7, 7, 3)
    val = 0.52 * N + 0.18 * N2 + 0.25 * (1.0 - YN) + 0.88 * (p - 0.5) + 0.10
    m = sstep(0.42, 0.60, val)
    edge = 4.0 * m * (1.0 - m)
    out = lerp(A, B, m)
    out += np.array(warm, np.float32)[None, None, :] * edge[..., None] * glow
    out = out * (1.0 + 0.08 * edge[..., None])
    return out

def tr_steam_warm(A, B, p):
    return tr_steam_noise(A, B, p, seed=23, warm=(1.0, 0.86, 0.68), glow=0.55)

def tr_mist_wipe(A, B, p):
    return tr_steam_noise(A, B, p, seed=37, warm=(0.82, 0.94, 1.0), glow=0.50)

def tr_warm_dissolve(A, B, p):
    N = fractal_noise(41, 4, 3)
    val = 0.55 * N + 0.25 * (1.0 - YN) + 0.9 * (p - 0.5) + 0.12
    m = sstep(0.40, 0.62, val)
    edge = 4.0 * m * (1.0 - m)
    out = lerp(A, B, m)
    dx = (XN - 0.5) * ASPECT; dy = YN - 0.45
    bloom = np.exp(-((dx * dx + dy * dy) / 0.32)) * math.sin(math.pi * p)
    out += np.array([1.0, 0.78, 0.42], np.float32)[None, None, :] * (edge[..., None] * 0.42 + bloom[..., None] * 0.42)
    return out

def tr_circular_swirl(A, B, p):
    if p > 0.05:
        im = Image.fromarray((np.clip(B, 0, 1) * 255).astype(np.uint8), "RGB")
        ang = -(1.0 - p) * 26.0
        im = im.rotate(ang, resample=Image.BICUBIC, center=(W * 0.5, H * 0.46))
        B = np.asarray(im, dtype=np.float32) / 255.0
    dx = (XN - 0.5) * ASPECT; dy = YN - 0.46
    rho = np.sqrt(dx * dx + dy * dy)
    theta = np.arctan2(dy, dx)
    R = 0.015 + p * 1.28
    wav = 0.055 * np.sin(5.0 * theta + p * 6.5) + 0.025 * np.sin(9.0 * theta - p * 4.0)
    m = sstep(0.0, 0.065, R + wav - rho)
    edge = np.exp(-((rho - R - wav) / 0.05) ** 2)
    out = lerp(A, B, m)
    out += np.array([1.0, 0.76, 0.36], np.float32)[None, None, :] * edge[..., None] * (0.55 + 0.35 * math.sin(math.pi * p))
    return out

def _shift_x(arr, dx):
    out = np.zeros_like(arr)
    dx = int(round(dx))
    if dx >= W or dx <= -W:
        return out
    if dx > 0:
        out[:, dx:] = arr[:, :W - dx]
    elif dx < 0:
        out[:, :W + dx] = arr[:, -dx:]
    else:
        out[:] = arr
    return out

def _blur_x(arr, r):
    r = int(r)
    if r < 1:
        return arr
    pad = np.pad(arr, ((0, 0), (r, r), (0, 0)), mode='edge')
    cs = np.cumsum(pad, axis=1, dtype=np.float32)
    cs = np.concatenate([np.zeros((H, 1, 3), np.float32), cs], axis=1)
    return (cs[:, 2 * r + 1:2 * r + 1 + W] - cs[:, :W]) / (2 * r + 1)

def tr_whip_pan(A, B, p):
    offA = -p * W * 0.92
    offB = (1.0 - p) * W * 0.92
    As = _shift_x(A, offA); Bs = _shift_x(B, offB)
    # overlap blend around center
    m = sstep(0.42, 0.58, XN + 0.25 * (p - 0.5))
    out = As * (1.0 - m[..., None]) + Bs * m[..., None]
    out = _blur_x(out, int(4 + 95 * math.sin(math.pi * p) ** 1.4))
    # slight warm/cool streak boost
    out = out * (1.0 + 0.08 * math.sin(math.pi * p))
    return out

def tr_ripple(A, B, p):
    amp = 0.035 * (0.4 + 0.6 * math.sin(math.pi * p))
    yy2 = YN + 0.022 * np.sin(XN * 22.0 + p * 14.0) + 0.012 * np.sin(XN * 47.0 - p * 9.0)
    edge_line = 0.98 - p * 1.28
    m = sstep(0.0, 0.13, yy2 - edge_line)
    edge = np.exp(-((yy2 - edge_line) / 0.055) ** 2)
    out = lerp(A, B, m)
    out += np.array([0.42, 0.84, 0.96], np.float32)[None, None, :] * edge[..., None] * 0.42 * (0.6 + 0.4 * math.sin(math.pi * p))
    # ripple distortion near edge: slight brightness modulation
    out *= (1.0 + 0.10 * edge[..., None] * np.sin(XN * 38.0 + p * 20.0)[..., None])
    return out

def tr_flash(A, B, p):
    s = sstep(0.0, 1.0, p)
    out = lerp(A, B, s)
    fl = math.exp(-((p - 0.5) / 0.27) ** 2)
    out = out * (1.0 - 0.72 * fl) + np.array([1.0, 0.97, 0.93], np.float32) * 0.72 * fl
    # cyan / magenta fringe
    out[..., 0] += (XN - 0.5) * fl * 0.22
    out[..., 2] -= (XN - 0.5) * fl * 0.22
    # chromatic shift
    sh = int(round(fl * 10))
    if sh > 0:
        out[..., 0] = np.roll(out[..., 0], sh, axis=1)
        out[..., 2] = np.roll(out[..., 2], -sh, axis=1)
    return out

def tr_rect_expand(A, B, p):
    cx, cy = 0.56, 0.50
    dx = (XN - cx) * ASPECT; dy = YN - cy
    bx = 0.05 + p * 1.34; by = 0.04 + p * 1.04
    r = 0.055
    qx = np.abs(dx) - bx + r; qy = np.abs(dy) - by + r
    sd = np.sqrt(np.maximum(qx, 0.0) ** 2 + np.maximum(qy, 0.0) ** 2) + np.minimum(np.maximum(qx, qy), 0.0) - r
    m = sstep(0.015, -0.015, sd)
    edge = np.exp(-(sd / 0.035) ** 2)
    out = lerp(A, B, m)
    neon_c = np.array([0.22, 0.85, 1.0], np.float32); neon_m = np.array([1.0, 0.22, 0.72], np.float32)
    k = np.clip(0.5 + 0.5 * np.sin(XN * 5.0 + YN * 4.0 + p * 3.0), 0, 1)
    neon = neon_c[None, None, :] * k[..., None] + neon_m[None, None, :] * (1 - k[..., None])
    out += neon * edge[..., None] * 0.75
    return out

def tr_oil_flow(A, B, p):
    N = fractal_noise(53, 3, 4)
    val = YN * 0.74 + (1.0 - XN) * 0.26 + 0.20 * np.sin(XN * 9.0 + YN * 7.0 + p * 5.5) + 0.22 * (N - 0.5)
    thr = 1.16 - 1.62 * p
    m = sstep(0.0, 0.17, val - thr)
    edge = np.exp(-((val - thr - 0.08) / 0.06) ** 2)
    out = lerp(A, B, m)
    out += np.array([1.0, 0.32, 0.07], np.float32)[None, None, :] * edge[..., None] * 0.58 * (0.6 + 0.4 * math.sin(math.pi * p))
    out = out * (1.0 - 0.12 * math.sin(math.pi * p)) + np.array([0.55, 0.05, 0.01], np.float32) * 0.10 * math.sin(math.pi * p)
    return out

_BOKEH = None
def _bokeh_list():
    global _BOKEH
    if _BOKEH is None:
        rng = np.random.default_rng(77)
        _BOKEH = []
        cols = [(1.0, 0.72, 0.35), (1.0, 0.52, 0.24), (1.0, 0.84, 0.58), (1.0, 0.42, 0.30), (1.0, 0.62, 0.28)]
        for i in range(30):
            _BOKEH.append(dict(cx=rng.uniform(0.05, 0.95) * ASPECT, cy=rng.uniform(0.08, 0.92), ang=rng.uniform(0, 6.28),
                               r=rng.uniform(0.025, 0.07), spd=rng.uniform(0.02, 0.10), col=cols[i % 5], ph=rng.uniform(0, 6.28)))
    return _BOKEH

def tr_bokeh(A, B, p):
    N = fractal_noise(61, 5, 3)
    val = 0.55 * N + 0.22 * (1.0 - YN) + 0.82 * (p - 0.5) + 0.12
    m = sstep(0.40, 0.62, val)
    edge = 4.0 * m * (1.0 - m)
    out = lerp(A, B, m * 0.75 + 0.25 * sstep(0, 1, p))
    # additive bokeh discs growing from sparks
    grow = math.sin(math.pi * min(1.0, p * 1.15)) ** 0.8
    for b in _bokeh_list():
        dx = (XN - (b['cx'] / ASPECT)) * ASPECT; dy = YN - b['cy']
        cx = (b['cx'] / ASPECT) + 0.02 * math.cos(b['ang']) * p
        cy = b['cy'] + 0.02 * math.sin(b['ang']) * p
        d = np.sqrt(((XN - cx) * ASPECT) ** 2 + (YN - cy) ** 2)
        rad = b['r'] * (0.25 + 0.95 * grow)
        disc = sstep(rad, rad * 0.72, d)
        ring = np.exp(-((d - rad) / (rad * 0.16 + 1e-4)) ** 2) * 0.35
        inten = (disc * 0.55 + ring) * (0.55 + 0.45 * math.sin(b['ph'] + p * 6.0) ** 2) * grow
        out += np.array(b['col'], np.float32)[None, None, :] * inten[..., None] * 0.62
    out += np.array([1.0, 0.74, 0.42], np.float32)[None, None, :] * edge[..., None] * 0.30
    return out

TRANS = {
    'glow_radial': tr_glow_radial, 'gold_red_wipe': tr_gold_red_wipe, 'red_wipe': tr_red_wipe,
    'circular_swirl': tr_circular_swirl, 'steam_noise': tr_steam_noise, 'whip_pan': tr_whip_pan,
    'ripple': tr_ripple, 'leaf_wipe': tr_leaf_wipe, 'mist_wipe': tr_mist_wipe, 'flash': tr_flash,
    'rect_expand': tr_rect_expand, 'oil_flow': tr_oil_flow, 'steam_warm': tr_steam_warm,
    'bokeh': tr_bokeh, 'warm_dissolve': tr_warm_dissolve,
}

# ----------------------------------------------------------------------------- typography overlays
_FONTS = {}
def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]

def draw_tracked(draw, text, fnt, cx, y, fill, tracking=0.0, anchor_center=True, stroke=0, stroke_fill=None):
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total / 2 if anchor_center else cx
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
        x += w + tracking
    return total

def overlay_layer(img_u8, layer_rgba, shadow=False):
    base = Image.fromarray(img_u8, "RGB").convert("RGBA")
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 255), mask=layer_rgba.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        sh.putalpha(sh.split()[3].point(lambda a: int(a * 0.55)))
        # offset shadow
        sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh2.paste(sh, (0, 4))
        base = Image.alpha_composite(base, sh2)
    base = Image.alpha_composite(base, layer_rgba)
    return np.asarray(base.convert("RGB"), dtype=np.float32) / 255.0

def apply_s01_title(img_f, local):
    if local < 24 or local > 119:
        return img_f
    # fade in 24..38, fade out 105..119
    if local <= 38:
        op = (local - 24) / 14.0
    elif local >= 105:
        op = max(0.0, (119 - local) / 14.0)
    else:
        op = 1.0
    op = float(sstep(0, 1, op))
    if op <= 0.001:
        return img_f
    img_u8 = (np.clip(img_f, 0, 1) * 255).astype(np.uint8)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    # soft bottom gradient for legibility
    grad = Image.new("L", (1, H), 0)
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        v = max(0.0, (y - 560) / (H - 560)) ** 1.5 * 110 * op
        gd.point((0, y), fill=int(v))
    grad = grad.resize((W, H))
    dark = Image.new("RGBA", (W, H), (10, 14, 22, 255)); dark.putalpha(grad)
    layer = Image.alpha_composite(layer, dark); d = ImageDraw.Draw(layer)
    a_main = int(248 * op); a_sub = int(238 * op); a_line = int(220 * op)
    f_main = font(FONT_SERIF, 206)
    # thin gold line above
    d.rectangle([W // 2 - 120, 612, W // 2 + 120, 615], fill=(236, 198, 128, a_line))
    draw_tracked(d, "成都", f_main, W / 2, 628, (250, 238, 216, a_main), tracking=58)
    f_sub = font(FONT_SANS, 36)
    draw_tracked(d, "CHENGDU", f_sub, W / 2, 878, (240, 216, 174, a_sub), tracking=18)
    d.rectangle([W // 2 - 150, 944, W // 2 + 150, 946], fill=(236, 198, 128, int(a_line * 0.8)))
    return overlay_layer(img_u8, layer, shadow=True)

def apply_s16_endcard(img_f, local):
    if local < 72:
        return img_f
    # card fade in 72..84; global fade to black 132..143
    if local <= 84:
        op = sstep(0, 1, (local - 72) / 12.0)
    else:
        op = 1.0
    img_u8 = (np.clip(img_f, 0, 1) * 255).astype(np.uint8)
    if op > 0.001:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        # bottom dark gradient
        grad = Image.new("L", (1, H), 0); gd = ImageDraw.Draw(grad)
        for y in range(H):
            v = max(0.0, (y - 620) / (H - 620)) ** 1.35 * 165 * op
            gd.point((0, y), fill=int(v))
        grad = grad.resize((W, H))
        dark = Image.new("RGBA", (W, H), (8, 12, 22, 255)); dark.putalpha(grad)
        layer = Image.alpha_composite(layer, dark); d = ImageDraw.Draw(layer)
        f_main = font(FONT_SERIF_B, 52)
        a = int(250 * op)
        d.rectangle([W // 2 - 90, 786, W // 2 + 90, 789], fill=(236, 198, 128, int(220 * op)))
        draw_tracked(d, "成都 · 雪山下的公园城市 烟火里的幸福成都", f_main, W / 2, 812, (250, 240, 222, a), tracking=3)
        f_sub = font(FONT_SANS, 26)
        draw_tracked(d, "CHENGDU / A Blender AI Concept Film", f_sub, W / 2, 902, (238, 218, 184, int(235 * op)), tracking=5)
        img_f = overlay_layer(img_u8, layer, shadow=True)
    # fade to black over last 12 frames (0.5s)
    if local >= 132:
        k = 1.0 - sstep(0, 1, (local - 132) / 11.0)
        img_f = img_f * max(0.0, k)
    return img_f

# ----------------------------------------------------------------------------- build frames
def build_frames(start=0, end=1800, force=False):
    shots = T.SHOTS
    boundaries = {}
    for i, s in enumerate(shots[:-1]):
        b = shots[i + 1]['start']
        boundaries[b] = (s, shots[i + 1], s['transition_out'])
    t0 = time.time(); made = 0
    for t in range(start, end):
        outp = FINAL / f"frame_{t:04d}.png"
        if not force and outp.exists() and outp.stat().st_size > 20000:
            continue
        # transition window b-3 .. b+2 (6 frames)
        handled = False
        for b, (A, B, tname) in boundaries.items():
            if b - 3 <= t <= b + 2:
                p = (t - (b - 3) + 0.5) / 6.0
                A_local = t - A['start']; B_local = t - B['start']
                Aimg = load_shot(A['id'], A_local)
                if A['id'] == 'S01':
                    Aimg = apply_s01_title(Aimg, A_local)
                Bimg = load_shot(B['id'], B_local)
                fn = TRANS[tname]
                out = fn(Aimg, Bimg, p)
                save_img(out, outp)
                made += 1; handled = True
                break
        if handled:
            if made % 10 == 0:
                print(f"[EDIT] transition frame {t} done ({made} processed, {time.time()-t0:.1f}s)", flush=True)
            continue
        # find core shot
        sid = None
        for s in shots:
            if s['start'] <= t < s['end']:
                sid = s['id']; local = t - s['start']; break
        if sid is None:
            continue
        if sid == 'S01' and 24 <= local <= 119:
            img = load_shot(sid, local); img = apply_s01_title(img, local); save_img(img, outp); made += 1
        elif sid == 'S16' and local >= 72:
            img = load_shot(sid, local); img = apply_s16_endcard(img, local); save_img(img, outp); made += 1
        elif sid == 'S01' and local < 8:
            img = load_shot(sid, local) * sstep(0.0, 1.0, local / 7.0); save_img(img, outp); made += 1
        else:
            shutil.copyfile(shot_file(sid, local), outp)
        if made and made % 25 == 0:
            print(f"[EDIT] processed {made} frames, at t={t}, {time.time()-t0:.1f}s", flush=True)
    print(f"[EDIT] frames {start}-{end} complete, processed={made}, elapsed={time.time()-t0:.1f}s", flush=True)

def encode():
    out = ROOT / "output" / "chengdu_75s_1080p24.mp4"
    audio = ROOT / "output" / "audio_mix.wav"
    cmd = [FFMPEG, "-y", "-hide_banner", "-nostats", "-framerate", "24", "-start_number", "0",
           "-i", str(FINAL / "frame_%04d.png"), "-i", str(audio),
           "-vf", "vignette=angle=PI/5.2:mode=forward,noise=alls=5:allf=t+u,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high", "-level:v", "4.1",
           "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709",
           "-r", "24", "-g", "48", "-keyint_min", "24", "-sc_threshold", "0", "-bf", "2",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
           "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
           "-t", "75.000", "-frames:v", "1800", "-movflags", "+faststart",
           "-metadata", "title=成都 · 烟火与雪山", "-metadata", "comment=CHENGDU / A Blender AI Concept Film",
           str(out)]
    print("ENCODE", " ".join(cmd), flush=True)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    print("ffmpeg rc", p.returncode, p.stderr[-1200:], flush=True)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=""); ap.add_argument("--force", action="store_true"); ap.add_argument("--encode", action="store_true")
    args = ap.parse_args()
    if args.frames:
        a, b = [int(x) for x in args.frames.split("-")]
        build_frames(a, b + 1, force=args.force)
    else:
        build_frames(0, 1800, force=args.force)
    if args.encode:
        encode()
