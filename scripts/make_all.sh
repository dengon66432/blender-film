#!/usr/bin/env bash
# One-click reproducible pipeline for 《成都 · 烟火与雪山》 (Git Bash on Windows).
set -euo pipefail
cd "$(dirname "$0")/.."
BLENDER="${BLENDER:-/d/app/blender/blender.exe}"
echo "== 1/8 Build 16 scenes =="
"$BLENDER" -b --factory-startup -P scripts/build_all.py -- --shots all
echo "== 2/8 Previs stills (960x540, 16 samples) =="
"$BLENDER" -b --factory-startup -P scripts/render_previs.py
python scripts/make_contact_sheet.py --mode previs
echo "== 3/8 Audio (score + SFX + mix) =="
python scripts/make_audio.py
echo "== 4/8 Final render (resumable; 24 samples, 2 motion-blur steps) =="
python scripts/render_all.py --shots all --jobs "${JOBS:-3}" --samples "${SAMPLES:-24}" --mb "${MB:-2}"
echo "== 5/8 Edit + encode =="
python scripts/edit_film.py --encode
echo "== 6/8 Contact sheet =="
python scripts/make_contact_sheet.py --mode final
echo "== 7/8 4K poster =="
"$BLENDER" -b --factory-startup -P scripts/render_poster.py -- --engine "${POSTER_ENGINE:-cycles}" --samples "${POSTER_SAMPLES:-128}" --frame 112
python scripts/make_poster.py
echo "== 8/8 QC =="
python scripts/qc_final.py
python scripts/make_qc_report.py
echo "ALL DONE. See output/ and docs/qc_report.md"
