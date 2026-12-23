# -*- coding: utf-8 -*-
"""Render 4K hero poster source from S16 (Cycles 128 samples OIDN if available, fallback EEVEE)."""
import bpy, sys, time, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser(); ap.add_argument("--engine", default="cycles"); ap.add_argument("--samples", type=int, default=128); ap.add_argument("--frame", type=int, default=112)
args = ap.parse_args(argv)
bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / "S16.blend"))
sc = bpy.context.scene
sc.render.resolution_x = 3840; sc.render.resolution_y = 2160; sc.render.resolution_percentage = 100
sc.frame_set(args.frame + 7)
out = ROOT / "renders" / "poster" / "poster_raw_4k.png"; out.parent.mkdir(parents=True, exist_ok=True)
sc.render.filepath = str(out)
t0 = time.time()
if args.engine == "cycles":
    try:
        sc.render.engine = 'CYCLES'
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        optix = [d for d in prefs.devices if d.type == 'OPTIX']
        use_type = 'OPTIX' if optix else 'CUDA'
        if use_type == 'CUDA':
            prefs.compute_device_type = 'CUDA'; prefs.get_devices()
        for d in prefs.devices:
            d.use = (d.type == use_type)
        sc.cycles.device = 'GPU'
        sc.cycles.samples = args.samples
        sc.cycles.use_denoising = True
        try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 4; sc.cycles.volume_bounces = 0
        sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
        sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
        print("POSTER engine=CYCLES samples=", args.samples, flush=True)
        bpy.ops.render.render(write_still=True)
    except Exception as e:
        print("CYCLES_FAILED", e, flush=True)
        sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 64
        bpy.ops.render.render(write_still=True)
else:
    sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 64; sc.eevee.motion_blur_steps = 1
    bpy.ops.render.render(write_still=True)
print("POSTER_DONE", round(time.time() - t0, 1), out, flush=True)
