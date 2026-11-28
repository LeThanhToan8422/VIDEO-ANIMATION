#!/bin/bash
# Chụp khung hình soát một tập bằng Chrome ẩn: tools/chup-soat.sh <tập> <giây1,giây2,...>  → output/snap-<tập>-<giây>.png
# Cần Vite đang chạy:  npx vite --port 5180   (nền). Chỉ tắt đúng Chrome do script này mở (profile riêng).
EP=$1; TS=$2; TAG="chrome-snap-$$"; PROF="$TEMP/$TAG"; LOG=/tmp/chrome-snap.log; rm -f $LOG
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --user-data-dir="$PROF" --enable-logging=stderr --v=0 --window-size=1280,720 "http://localhost:5180/?ep=$EP&snap=$TS" > $LOG 2>&1 &
for i in $(seq 1 100); do grep -q "SNAP DONE" $LOG && break; sleep 1; done
grep -E "SNAP DONE|\[compile\]|rror" $LOG | head -8
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { \$_.CommandLine -like '*$TAG*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }"
