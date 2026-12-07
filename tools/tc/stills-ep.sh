#!/bin/bash
# Ảnh thử (mặc định 540x960, 4 mẫu, 4 mốc mỗi shot) để kiểm bố cục/chữ/mặt TRƯỚC khi render: bash tools/tc/stills.sh [p1|p2|...|p7]  (không tham số = tất cả)
#   Bản ngang: TC_RES=960x540 TC_TAG=-ngang TC_STILL="25%,75%" bash tools/tc/stills.sh
# Ra: output/tai-chinh/<tập>/stills<TC_TAG>/<file cảnh>/still-<shot>-<giây>.png ; xem bảng: python tools/tc/sheet.py <pN>
cd "$(dirname "$0")/../.."; R=$(pwd -W 2>/dev/null || pwd); EP=${TC_EP:-ep02}; export WT_ROOT=$R TC_EP=$EP TC_RES=${TC_RES:-540x960} TC_SAMPLES=4 TC_STILL=${TC_STILL:-"10%,35%,62%,90%"}
D=output/tai-chinh/$EP; mkdir -p $D/logs
job() { s=$1; sh=$2; o=$3; TC_STILLDIR=$R/$D/stills${TC_TAG}/$s TC_SHOT=$sh .tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/$s -- $R/$D/doc/$o > $D/logs/still-$s-$sh.log 2>&1; echo "$s $sh ảnh thử xong"; }
export -f job; export R D
F=${1:-p}; python tools/tc/jobs-ep.py | grep "^$TC_EP/$F" | xargs -P 2 -L 1 bash -c 'job $0 $1 $2'
echo HET-STILLS
