# -*- coding: utf-8 -*-
"""Build Blender scenes for selected shots.
Usage:
  blender -b --factory-startup -P scripts/build_all.py -- --shots S01,S02 --preview --frames 0,60,119
  blender -b --factory-startup -P scripts/build_all.py -- --shots all
"""
import sys, os, importlib, time, argparse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import bpy
import timeline as T
import cd_lib as L

def load_builder(sid):
    for modname in ("scenes_a", "scenes_b"):
        try:
            mod = importlib.import_module(modname)
        except ModuleNotFoundError:
            continue
        fn = getattr(mod, "build_" + sid, None)
        if fn is not None:
            return fn
    raise RuntimeError("No builder for " + sid)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="all")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--frames", default="")
    ap.add_argument("--save-dir", default="")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--samples", type=int, default=0)
    args = ap.parse_args(argv)
    ids = [s["id"] for s in T.SHOTS] if args.shots == "all" else [x.strip() for x in args.shots.split(",") if x.strip()]
    frames = [int(x) for x in args.frames.split(",") if x.strip() != ""]
    for sid in ids:
        shot = T.shot_by_id(sid)
        t0 = time.time()
        fn = load_builder(sid)
        scene = fn(shot, preview=args.preview)
        if args.samples:
            scene.eevee.taa_render_samples = args.samples
        print(f"[BUILD] {sid} built in {time.time()-t0:.1f}s, objects={len(scene.objects)}", flush=True)
        if not args.no_save:
            if args.save_dir:
                sdir = Path(args.save_dir)
            else:
                sdir = (ROOT / "scenes" / "preview") if args.preview else (ROOT / "scenes")
            sdir.mkdir(parents=True, exist_ok=True)
            L.save_blend(sdir / f"{sid}.blend")
        if frames:
            outdir = ROOT / "renders" / ("preview" if args.preview else "lookdev")
            outdir.mkdir(parents=True, exist_ok=True)
            for f in frames:
                scene.frame_set(L.sf(f))
                scene.render.filepath = str(outdir / f"{sid}_f{f:03d}.png")
                t1 = time.time()
                bpy.ops.render.render(write_still=True)
                print(f"[STILL] {sid} f{f} -> {scene.render.filepath} ({time.time()-t1:.1f}s)", flush=True)

if __name__ == "__main__":
    main()
