# -*- coding: utf-8 -*-
"""Parallel/resumable final render driver (system Python)."""
import subprocess, sys, time, argparse, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import timeline as T
BLENDER = r"D:/app/blender/blender.exe"
ap = argparse.ArgumentParser()
ap.add_argument("--shots", default="all"); ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--samples", type=int, default=24); ap.add_argument("--mb", type=int, default=2)
ap.add_argument("--max-frames", type=int, default=0)
args = ap.parse_args()
ids = [s["id"] for s in T.SHOTS] if args.shots == "all" else args.shots.split(",")
# heavy shots first for better load balancing
order = {"S07": 0, "S12": 1, "S11": 2, "S05": 3, "S15": 4, "S01": 5, "S06": 6, "S10": 7, "S16": 8, "S03": 9, "S04": 10, "S14": 11, "S09": 12, "S08": 13, "S02": 14, "S13": 15}
ids.sort(key=lambda x: order.get(x, 99))
logdir = ROOT / "renders" / "logs"; logdir.mkdir(parents=True, exist_ok=True)
running = []; done = []
t0 = time.time()
while ids or running:
    while ids and len(running) < args.jobs:
        sid = ids.pop(0)
        cmd = [BLENDER, "-b", str(ROOT / "scenes" / f"{sid}.blend"), "-P", str(ROOT / "scripts" / "render_shot.py"), "--", sid,
               "--samples", str(args.samples), "--mb", str(args.mb)]
        if args.max_frames: cmd += ["--max-frames", str(args.max_frames)]
        out = open(logdir / f"{sid}_stdout.log", "w", encoding="utf-8")
        p = subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT)
        running.append((sid, p, out))
        print(f"[LAUNCH] {sid} pid={p.pid} at {time.strftime('%H:%M:%S')}", flush=True)
    time.sleep(3)
    for item in list(running):
        sid, p, out = item
        rc = p.poll()
        if rc is not None:
            out.close(); running.remove(item); done.append((sid, rc))
            print(f"[EXIT] {sid} rc={rc} elapsed={time.time()-t0:.0f}s at {time.strftime('%H:%M:%S')}", flush=True)
print("ALL_DONE", done, f"total={time.time()-t0:.0f}s", flush=True)
