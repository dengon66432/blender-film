# -*- coding: utf-8 -*-
"""Automated QC for final deliverables; writes renders/qc_metrics.json and prints summary."""
import sys, os, json, re, subprocess, wave, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import timeline as T
FFMPEG = str(ROOT / "tools" / "ffmpeg.exe")
MP4 = ROOT / "output" / "chengdu_75s_1080p24.mp4"
FINAL = ROOT / "renders" / "final_frames"
out = {"shots": {}, "final_frames": {}, "video": {}, "audio": {}, "brightness": {}}

# 1) renders completeness
for s in T.SHOTS:
    d = ROOT / "renders" / s["id"]
    need = s["n"] + 2 * T.HANDLE
    files = sorted(d.glob("f_*.png")) if d.exists() else []
    sizes = [f.stat().st_size for f in files]
    missing = [i for i in range(1, need + 1) if not (d / f"f_{i:04d}.png").exists()]
    out["shots"][s["id"]] = {"need": need, "have": len(files), "missing": missing[:5], "min_kb": round(min(sizes) / 1024, 1) if sizes else 0}
# 2) final frames
ff = sorted(FINAL.glob("frame_*.png"))
out["final_frames"] = {"count": len(ff), "missing": [i for i in range(1800) if not (FINAL / f"frame_{i:04d}.png").exists()][:10]}
# 3) video probe
p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(MP4)], capture_output=True, text=True, encoding="utf-8", errors="ignore")
info = p.stderr
out["video"]["probe"] = info
def grab(pat):
    m = re.search(pat, info)
    return m.group(1).strip() if m else None
out["video"]["duration"] = grab(r"Duration:\s*([0-9:.]+)")
out["video"]["bitrate"] = grab(r"Duration:.*?bitrate:\s*([0-9]+ kb/s)")
out["video"]["video_stream"] = grab(r"(Stream #0:0.*)")
out["video"]["audio_stream"] = grab(r"(Stream #0:1.*)")
out["video"]["size_mb"] = round(MP4.stat().st_size / 1024 / 1024, 2) if MP4.exists() else 0
# count frames
p2 = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(MP4), "-map", "0:v:0", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore")
frames = re.findall(r"frame=\s*(\d+)", p2.stderr)
out["video"]["decoded_frames"] = int(frames[-1]) if frames else None
# 4) loudness of final mp4
p3 = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(MP4), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="ignore")
txt = p3.stderr; idx = txt.rfind("Summary:")
summ = txt[idx:idx + 700] if idx >= 0 else txt[-700:]
out["audio"]["summary"] = summ
def grab_num(pat):
    m = re.search(pat, summ)
    return float(m.group(1)) if m else None
out["audio"]["integrated_lufs"] = grab_num(r"I:\s*(-?[0-9.]+)\s*LUFS")
out["audio"]["true_peak_dbtp"] = grab_num(r"Peak:\s*(-?[0-9.]+)\s*dBFS")
out["audio"]["lra_lu"] = grab_num(r"LRA:\s*(-?[0-9.]+)\s*LU")
# 5) brightness / freeze scan on final frames (every 2 frames for speed)
means = []; prev = None; diffs = []
for f in range(0, 1800, 2):
    fp = FINAL / f"frame_{f:04d}.png"
    if not fp.exists():
        continue
    im = np.asarray(Image.open(fp).convert("RGB").resize((160, 90)), dtype=np.float32) / 255.0
    m = float(im.mean())
    means.append((f, round(m, 4)))
    if prev is not None:
        diffs.append((f, round(float(np.abs(im - prev).mean()), 5)))
    prev = im
out["brightness"]["min_mean"] = min(means, key=lambda x: x[1]) if means else None
out["brightness"]["max_mean"] = max(means, key=lambda x: x[1]) if means else None
out["brightness"]["dark_frames_below_0.03"] = [x for x in means if x[1] < 0.03][:12]
out["brightness"]["lowest_diffs"] = sorted(diffs, key=lambda x: x[1])[:8]
out["brightness"]["mean_samples"] = means[::15]
(ROOT / "renders" / "qc_metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("=== QC SUMMARY ===")
print("shots:", {k: (v["have"], v["need"]) for k, v in out["shots"].items()})
print("final_frames:", out["final_frames"])
print("video:", out["video"]["duration"], out["video"]["bitrate"], out["video"]["decoded_frames"], out["video"]["video_stream"], out["video"]["audio_stream"], out["video"]["size_mb"])
print("audio:", out["audio"]["integrated_lufs"], out["audio"]["true_peak_dbtp"], out["audio"]["lra_lu"])
print("brightness min/max:", out["brightness"]["min_mean"], out["brightness"]["max_mean"])
print("dark<0.03:", out["brightness"]["dark_frames_below_0.03"])
print("lowest diffs:", out["brightness"]["lowest_diffs"])
