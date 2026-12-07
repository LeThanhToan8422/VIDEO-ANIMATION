#!/bin/bash
# Render một tập TÀI CHÍNH (EEVEE nâng cấp, 12 mẫu, 24 fps), ghi thẳng H.264 (không PNG).
#   bash tools/tc/render-all.sh [số tiến trình, mặc định 3]
#   Biến: TC_EP (tập, mặc định ep01) · TC_ORI = doc (dọc 1080x1920, mặc định) | ngang (1920x1080) · TC_SAMPLES (mặc định 12)
#   Bản NGANG:  TC_ORI=ngang bash tools/tc/render-all.sh 2     (chạy bằng run_in_background, KHÔNG dùng &)
# Ra: output/tai-chinh/<tập>/<doc|ngang>/p<N>/frames-<shot>/f_0001-<số khung>.mp4 ; log ở <tập>/logs.
# Chạy lại được: shot nào đã đủ khung (so với <tập>/expected.json) thì bỏ qua.
cd "$(dirname "$0")/../.."; R=$(pwd -W 2>/dev/null || pwd); EP=${TC_EP:-ep02}; ORI=${TC_ORI:-doc}
case $ORI in ngang) RES=1920x1080;; *) RES=1080x1920;; esac
export TC_WSCALE=${TC_WSCALE:-$([ "$ORI" = ngang ] && echo 2 || echo 1)}
export WT_ROOT=$R TC_EP=$EP TC_RES=${TC_RES:-$RES} TC_SAMPLES=${TC_SAMPLES:-12}
D=output/tai-chinh/$EP; B=$D/$ORI; mkdir -p $D/logs
job() { s=$1; sh=$2; o=$3; exp=$(python tools/tc/expected.py $o $sh); have=$(ls $B/$o/frames-$sh/f_*.mp4 2>/dev/null | head -1); have=${have##*-}; have=${have%.mp4}; have=$((10#${have:-0})); [ "$have" = 0 ] && have=""
  if [ -n "$have" ] && [ "$have" = "$exp" ]; then echo "$s $sh đã đủ $have khung"; return 0; fi
  mkdir -p $B/$o; [ -f $B/$o/dur.json ] || cp $D/doc/$o/dur.json $B/$o/dur.json
  rm -rf $B/$o/frames-$sh; T0=$(date +%s)
  TC_SHOT=$sh .tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/$s -- $R/$B/$o > $D/logs/$ORI-$o-$sh.log 2>&1
  got=$(ls $B/$o/frames-$sh/f_*.mp4 2>/dev/null | head -1); got=${got##*-}; got=${got%.mp4}; got=$((10#${got:-0}))
  echo "$s $sh xong: $got/$exp khung, $(( $(date +%s) - T0 )) s, trống $(df -h /d | tail -1 | awk '{print $4}')$([ "$got" != "$exp" ] && echo '  *** THIẾU KHUNG ***')"; }
export -f job; export B D ORI R
python tools/tc/jobs-ep.py > $D/jobs-run.txt
cat $D/jobs-run.txt | xargs -P ${1:-3} -L 1 bash -c 'job $0 $1 $2'
echo HET
