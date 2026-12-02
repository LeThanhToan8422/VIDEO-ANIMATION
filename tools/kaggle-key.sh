#!/bin/bash
# Đổi tài khoản Kaggle: source tools/kaggle-key.sh <tên>
#   lthkimchung  → dùng token trong .kaggle-keys/lthkimchung.key (đặt KAGGLE_API_TOKEN)
#   minchill     → bỏ KAGGLE_API_TOKEN, dùng đăng nhập cũ ở ~/.kaggle (kaggle auth login)
# Thêm key khác: lưu token vào .kaggle-keys/<tên>.key. Thư mục này nằm trong .gitignore.
D="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.kaggle-keys"
if [ -f "$D/$1.key" ]; then export KAGGLE_API_TOKEN="$(cat "$D/$1.key")"; export KAGGLE_USERNAME="$1"; else unset KAGGLE_API_TOKEN; export KAGGLE_USERNAME="$1"; fi
echo "Kaggle: $1"; kaggle config view 2>&1 | grep -E "username|auth_method"
