#!/bin/bash
# Render NHÁP cục bộ (CPU, 640x360, 12 mẫu, 12 fps nhân đôi) một shot EP01 rồi ghép video + trộn âm thanh. Dùng khi Kaggle không có.
#   bash tools/wt-ep01-local.sh s01-03
SH=$1; cd "$(dirname "$0")/.."; OUT=output/wt/ep01-local/$SH; mkdir -p "$OUT"
FF=$(ls .venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg*.exe | head -1)
WT_SHOT=$SH WT_STEP=2 WT_ANIM=1 WT_CYC=1 WT_SAMPLES=${WT_SAMPLES:-12} WT_RES=${WT_RES:-640x360} ./.tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/wt_ep01_s01.py -- "D:/Projects/VIDEOS-2D-ANIMATION/$OUT" > "$OUT/_log.txt" 2>&1
python tools/wt-ep01-encode.py "$OUT" "$OUT/$SH.mp4" 12
python tools/wt-ep01-mix.py episodes/weird-town/ep01/cues/$SH.json "$OUT/$SH.mp4" "$OUT/$SH-am.mp4"
echo "XONG $SH"
