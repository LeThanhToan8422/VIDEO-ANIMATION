#!/bin/bash
# Kaggle hay xếp hàng rất lâu → xoá notebook rồi đẩy lại liên tục cho tới khi RUNNING (đã chứng minh hiệu quả: thường vào chạy sau 3–6 lần).
# Dùng: tools/kaggle-xep-hang.sh <slug notebook> <thư mục kernel đã tạo bởi tools/*-kaggle.py>
#   vd: tools/kaggle-xep-hang.sh toon-tranh-sdxl output/kaggle-tranh/kernel      (tranh)
#       tools/kaggle-xep-hang.sh toon-lora-poc output/kaggle-lora/kernel          (huấn luyện LoRA)
#       tools/kaggle-xep-hang.sh toon-lora-tts output/kaggle-lora-tts/kernel      (đọc tập bằng LoRA)
# Sau khi RUNNING: theo dõi bằng  kaggle kernels status minchill/<slug>  (COMPLETE/ERROR); xem lỗi:  kaggle kernels logs minchill/<slug>
SLUG=$1; DIR=$2; cd "$(dirname "$0")/.."
for n in $(seq 1 80); do
  s=""
  for j in 1 2 3; do sleep 3; s=$(kaggle kernels status ${KAGGLE_USERNAME:-minchill}/$SLUG 2>&1 | grep -o 'KernelWorkerStatus\.[A-Z]*'); case "$s" in *RUNNING*|*ERROR*|*COMPLETE*) break;; esac; done
  echo "lần $n: $s"
  case "$s" in *RUNNING*) echo "ĐANG CHẠY"; exit 0;; *ERROR*) echo "lỗi"; exit 1;; esac
  kaggle kernels delete ${KAGGLE_USERNAME:-minchill}/$SLUG -y >/dev/null 2>&1
  PYTHONIOENCODING=utf-8 timeout 120 kaggle kernels push -p "$DIR" 2>&1 | tail -1  # timeout: push từng treo >3 phút (3/12)
done
