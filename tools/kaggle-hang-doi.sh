#!/bin/bash
# Hàng đợi đẩy job Kaggle: chờ có phiên GPU trống (<2 đang chạy) rồi đẩy lần lượt.
# Dùng: bash tools/kaggle-hang-doi.sh "<slug đang chạy,...>" "voice:ep04" "anh:ep04-a" "anh:ep04-b" ...
#   voice:epNN -> doc-epNN-kaggle.py (slug toon-doc-epNN) ; anh:epNN-x -> ve-kaggle.py push episodes/epNN/job-anh-x.json (slug toon-epNN-x)
cd "$(dirname "$0")/.." ; source tools/kaggle-key.sh lthkimchung >/dev/null
ACTIVE="$1"; shift
busy() { n=0; for s in $(echo $ACTIVE | tr ',' ' '); do st=$(kaggle kernels status lthkimchung/$s 2>&1 | tail -1); case "$st" in *RUNNING*|*QUEUED*) n=$((n+1));; esac; done; echo $n; }
for job in "$@"; do
  while [ "$(busy)" -ge 2 ]; do sleep 120; done
  case "$job" in
    voice:*) ep=${job#voice:}; slug=toon-doc-$ep; PYTHONUTF8=1 python tools/doc-$ep-kaggle.py push | tail -1 ;;
    anh:*) x=${job#anh:}; ep=${x%-*}; part=${x#*-}; slug=toon-$ep-$part; PYTHONUTF8=1 python tools/ve-kaggle.py push episodes/$ep/job-anh-$part.json | tail -1 ;;
  esac
  PYTHONUTF8=1 bash tools/kaggle-xep-hang.sh $slug output/kaggle-$slug/kernel | tail -2
  ACTIVE="$ACTIVE,$slug"; echo "DA DAY $slug"
done
echo "HANG DOI XONG"
