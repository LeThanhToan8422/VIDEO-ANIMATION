#!/bin/bash
# Xuất theo đoạn rồi ghép bằng ffmpeg (an toàn khi bị ngắt): tools/xuat-doan.sh <tập> <tên-không-đuôi> <tổng-giây> [độ-dài-đoạn=110]
EP=$1; OUT=$2; TOTAL=$3; STEP=${4:-110}
cd "$(dirname "$0")/.."
FF="D:/Projects/VIDEOS-2D-ANIMATION/.venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
rm -f output/${OUT}-p*.mp4; : > output/${OUT}-list.txt; i=1; a=0
while [ $a -lt $TOTAL ]; do
  b=$((a+STEP)); END=$b; [ $b -ge $TOTAL ] && END=end
  bash tools/xuat.sh $EP ${OUT}-p$i.mp4 $a $END | tail -1
  echo "file '${OUT}-p$i.mp4'" >> output/${OUT}-list.txt; i=$((i+1)); a=$b
done
"$FF" -y -f concat -safe 0 -i output/${OUT}-list.txt -c copy output/${OUT}.mp4 2>&1 | tail -2
echo "XUẤT XONG $OUT"
