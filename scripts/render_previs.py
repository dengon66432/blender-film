# -*- coding: utf-8 -*-
"""Render 16 previs stills (960x540, 16 samples) from final scene blends and log timings."""
import bpy, sys, time, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import timeline as T
FRAMES = {"S01":30,"S02":48,"S03":50,"S04":50,"S05":60,"S06":60,"S07":60,"S08":60,"S09":50,"S10":50,"S11":70,"S12":50,"S13":60,"S14":50,"S15":60,"S16":90}
out = ROOT / "renders" / "previs"; out.mkdir(parents=True, exist_ok=True)
rows = []
for s in T.SHOTS:
    sid = s["id"]; lf = FRAMES[sid]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / "scenes" / f"{sid}.blend"))
    sc = bpy.context.scene
    sc.render.resolution_x = 960; sc.render.resolution_y = 540; sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = 16
    sc.eevee.motion_blur_steps = 2
    sc.frame_set(lf + 7)
    sc.render.filepath = str(out / f"{sid}.png")
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    rows.append({"shot": sid, "local_frame": lf, "seconds": round(dt, 2)})
    print(f"[PREVIS] {sid} f{lf} {dt:.2f}s", flush=True)
(ROOT / "renders" / "previs" / "previs_times.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print("PREVIS_DONE")
