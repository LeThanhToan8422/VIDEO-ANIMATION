#!/bin/bash
# Xuất MP4 1080p: tools/xuat.sh <tập> <tên-file.mp4> [từ-giây=0] [đến-giây|end]  → output/<tên>. Chờ dòng "AUTOTEST OK". Cần Vite đang chạy. ~6 giây xử lý cho mỗi giây phim.
EP=$1; OUT=$2; FROM=${3:-0}; TO=${4:-end}; TAG="chrome-exp-$$"; PROF="$TEMP/$TAG"; LOG=/tmp/chrome-exp.log; rm -f $LOG
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --autoplay-policy=no-user-gesture-required --user-data-dir="$PROF" --enable-logging=stderr --v=0 --window-size=1280,720 "http://localhost:5180/?ep=$EP&autotest=1&from=$FROM&to=$TO&h=1080&out=$OUT" > $LOG 2>&1 &
for i in $(seq 1 1500); do grep -qE "AUTOTEST (OK|FAIL)" $LOG && break; sleep 1; done
grep -E "AUTOTEST (OK|FAIL)" $LOG | head -3
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { \$_.CommandLine -like '*$TAG*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }"
