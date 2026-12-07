#!/bin/bash
# Ảnh thử (540x960, 4 mẫu) 4 mốc mỗi shot để kiểm bố cục/chữ/mặt TRƯỚC khi render: bash tools/tc-stills.sh [p1|p2|...|p7]  (không tham số = tất cả)
cd "$(dirname "$0")/.."; R=$(pwd -W 2>/dev/null || pwd); export WT_ROOT=$R TC_RES=540x960 TC_SAMPLES=4 TC_STILL=${TC_STILL:-"10%,35%,62%,90%"}; mkdir -p output/tc/logs
job() { s=$1; sh=$2; o=$3; TC_STILLDIR=$R/output/tc/stills/$s TC_SHOT=$sh .tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/$s -- $R/output/tc/$o > output/tc/logs/still-$s-$sh.log 2>&1; echo "$s $sh ảnh thử xong"; }
export -f job; export R
F=${1:-p}; grep "^tc_$F" output/tc/jobs.txt | xargs -P 2 -L 1 bash -c 'job $0 $1 $2'
echo HET-STILLS
