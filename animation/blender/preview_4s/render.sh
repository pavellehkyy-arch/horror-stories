#!/usr/bin/env bash
# Celý řetěz: scéna (Blender/bpy) → snímky → titulky + vinětace + zvuk → preview_4s.mp4
# Potřeba: Python s bpy (pip install bpy==5.2.5, Python 3.13) nebo Blender 5.x, ffmpeg, Pillow, numpy.
# Volby: SCALE=67 (% z 1080×1920, zbytek dopočítá upscale), SAMPLES=12
set -euo pipefail
cd "$(dirname "$0")"
PY=${BPY:-python3}
$PY build_scene.py --frames 1-120 --scale "${SCALE:-67}" --samples "${SAMPLES:-12}" --out frames
python3 compose.py frames preview_4s.mp4
