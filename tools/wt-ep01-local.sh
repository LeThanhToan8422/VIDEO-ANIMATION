#!/bin/bash
# Render cục bộ (CPU) một shot EP01 rồi ghép video + trộn âm thanh. Mặc định 1920x1080, 24 fps (máy chạy mượt), 24 mẫu.
#   bash tools/wt-ep01-local.sh s01-03          (WT_RES, WT_SAMPLES, WT_STEP=2 để render 12 fps nhân đôi cho shot máy đứng yên)
SH=$1; cd "$(dirname "$0")/.."; OUT=output/wt/ep01-local/$SH; mkdir -p "$OUT"
FF=$(ls .venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg*.exe | head -1)
STEP=${WT_STEP:-1}; FPSR=$((24/STEP))
WT_SHOT=$SH WT_STEP=$STEP WT_ANIM=1 WT_CYC=1 WT_SAMPLES=${WT_SAMPLES:-24} WT_RES=${WT_RES:-1920x1080} ./.tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/wt_ep01_s01.py -- "D:/Projects/VIDEOS-2D-ANIMATION/$OUT" > "$OUT/_log.txt" 2>&1
python tools/wt-ep01-encode.py "$OUT" "$OUT/$SH.mp4" $FPSR
python tools/wt-ep01-mix.py episodes/weird-town/ep01/cues/$SH.json "$OUT/$SH.mp4" "$OUT/$SH-am.mp4"
echo "XONG $SH"
