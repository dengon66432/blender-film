# -*- coding: utf-8 -*-
"""Render one shot's PNG sequence with per-frame resume.
Run: blender -b scenes/S01.blend -P scripts/render_shot.py -- S01 [--samples 24] [--mb 2] [--max-frames 0]
"""
import bpy, sys, time, json, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("shot"); ap.add_argument("--samples", type=int, default=24); ap.add_argument("--mb", type=int, default=2)
ap.add_argument("--max-frames", type=int, default=0)
args = ap.parse_args(argv)
sid = args.shot
scene = bpy.context.scene
scene.eevee.taa_render_samples = args.samples
scene.eevee.motion_blur_steps = args.mb
scene.render.use_motion_blur = args.mb > 0
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '8'
scene.render.resolution_x = 1920; scene.render.resolution_y = 1080; scene.render.resolution_percentage = 100
outdir = ROOT / "renders" / sid; outdir.mkdir(parents=True, exist_ok=True)
logdir = ROOT / "renders" / "logs"; logdir.mkdir(parents=True, exist_ok=True)
log = open(logdir / f"{sid}.log", "a", encoding="utf-8")
def w(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True); log.write(line + "\n"); log.flush()
total = scene.frame_end - scene.frame_start + 1
w(f"START {sid} frames={total} samples={args.samples} mb_steps={args.mb} blend={bpy.data.filepath}")
t_all = time.time(); done = 0; skipped = 0
for idx, frame in enumerate(range(scene.frame_start, scene.frame_end + 1)):
    if args.max_frames and done >= args.max_frames:
        break
    path = outdir / f"f_{frame:04d}.png"
    if path.exists() and path.stat().st_size > 30000:
        skipped += 1; continue
    scene.frame_set(frame)
    scene.render.filepath = str(path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    done += 1
    w(f"FRAME {frame}/{scene.frame_end} done={done} skipped={skipped} sec={time.time()-t0:.2f}")
w(f"DONE {sid} rendered={done} skipped={skipped} elapsed={time.time()-t_all:.1f}s")
