#!/bin/bash
# Render toàn bộ tập 01 (1080x1920, EEVEE nâng cấp, 12 mẫu, 24 fps): bash tools/tc-render-all.sh [số tiến trình, mặc định 3]
# Chạy lại được: shot nào đã đủ khung (so với output/tc/expected.json) thì bỏ qua. Ghi thẳng H.264 (không PNG).
cd "$(dirname "$0")/.."; R=$(pwd -W 2>/dev/null || pwd); export WT_ROOT=$R TC_RES=1080x1920 TC_SAMPLES=${TC_SAMPLES:-12}; mkdir -p output/tc/logs
job() { s=$1; sh=$2; o=$3; exp=$(python tools/tc-expected.py $o $sh); have=$(ls output/tc/$o/frames-$sh/f_*.mp4 2>/dev/null | head -1); have=${have##*-}; have=${have%.mp4}; have=$((10#${have:-0})); [ "$have" = 0 ] && have=""
  if [ -n "$have" ] && [ "$have" = "$exp" ]; then echo "$s $sh đã đủ $have khung"; return 0; fi
  rm -rf output/tc/$o/frames-$sh; T0=$(date +%s)
  TC_SHOT=$sh .tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/$s -- $R/output/tc/$o > output/tc/logs/$o-$sh.log 2>&1
  got=$(ls output/tc/$o/frames-$sh/f_*.mp4 2>/dev/null | head -1); got=${got##*-}; got=${got%.mp4}; got=$((10#${got:-0}))
  echo "$s $sh xong: $got/$exp khung, $(( $(date +%s) - T0 )) s, trống $(df -h /d | tail -1 | awk '{print $4}')$([ "$got" != "$exp" ] && echo '  *** THIẾU KHUNG ***')"; }
export -f job; export R
python tools/tc-jobs.py > output/tc/jobs-run.txt
cat output/tc/jobs-run.txt | xargs -P ${1:-3} -L 1 bash -c 'job $0 $1 $2'
echo HET
