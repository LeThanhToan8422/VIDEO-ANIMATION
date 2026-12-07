# Kênh SAU ĐỒNG TIỀN — bản đồ thư mục và quy trình

Kênh tài chính "Hiểu câu chuyện phía sau mỗi đồng tiền". Nhân vật 3D Blender, giọng Hải Đăng (VieNeu, Kaggle). Mỗi tập làm cả khung dọc 9:16 và khung ngang 16:9.

## Thứ gì nằm ở đâu

```
episodes/tai-chinh/
  kenh/brand/            lời + giọng intro/outro, tiếng xu (dùng chung mọi tập)
  ep01/                  kich-ban.md (kịch bản gốc nguyên văn), loi*.json (lời tách câu), shorts.json (video ngắn)
  ep02/ …                tập sau: cùng cấu trúc, chạy với TC_EP=ep02

tools/tc/                công cụ dựng của kênh (render-all.sh, encode.py, brand.py, shorts.py, …)
tools/blender/tc_*.py    cảnh Blender (nhân vật, bối cảnh, 7 phần tc_p1..tc_p7)

output/tai-chinh/        TRUNG GIAN (không vào git, xoá được nếu chịu dựng lại)
  brand/                 intro, outro, thẻ kết (dọc + ngang)
  ep01/
    doc/p1…p7/           shot khung DỌC  (dur.json + frames-<shot>/…mp4)
    ngang/p1…p7/         shot khung NGANG
    giong/p1, p2-7/      file giọng (voice/*.wav)
    final/               video ghép trung gian (p1…p7.mp4, ep01-full-raw.mp4, ep01-ngang-raw.mp4)
    stills/, logs/, expected.json, jobs*.txt

publish/ep01/            THÀNH PHẨM để đăng (chỉ file .md vào git; video bị .gitignore)
```

## Thành phẩm (`publish/ep01/`)

| Nơi đăng | File | Ghi chú |
|---|---|---|
| YouTube (dài) | `youtube-ngang/ep01-ngang-full.mp4` | 16:9, 1920×1080, có intro/outro |
| Facebook (dài) | `facebook-doc/ep01-doc-full.mp4` | 9:16, 1080×1920, có intro/outro |
| TikTok + YouTube Shorts + Reels | `shorts/short-01…07-*.mp4` | 9:16, 40–75 s, mỗi đoạn tự đứng được, thẻ kết 3 s, KHÔNG phụ đề |
| Mô tả | `mo-ta-youtube.md`, `shorts/dang-bai.md` | tiêu đề, mô tả, thẻ, hashtag |

## Quy trình một tập (lệnh chạy từ gốc dự án; `TC_EP` mặc định `ep01`)

0. **Kịch bản:** lưu NGUYÊN VĂN kịch bản người dùng vào `episodes/tai-chinh/<tập>/kich-ban.md` (đủ mọi phần kể cả CTA), tách câu ra `loi*.json`, rồi `python tools/tc/kiem-kich-ban.py <tập>` phải báo OK trước khi sinh giọng/render.
1. **Giọng:** `python tools/tc/giong-kaggle.py push <loi.json>` → `bash tools/kaggle-xep-hang.sh …` (CLAUDE.md mục 1) → `pull`.
2. **Ảnh thử:** `bash tools/tc/stills.sh [p1…p7]` (dọc); ngang: `TC_RES=960x540 TC_TAG=-ngang TC_STILL="25%,75%" bash tools/tc/stills.sh`; bảng xem: `python tools/tc/sheet.py p3`.
3. **Render:** dọc `bash tools/tc/render-all.sh`; ngang `TC_ORI=ngang bash tools/tc/render-all.sh 2`. Chạy bằng `run_in_background`, KHÔNG dùng `&`. Cần `<tập>/expected.json` (số khung từng shot) — chạy lại được, shot nào đủ khung thì bỏ qua.
4. **Ghép phần:** `python tools/tc/encode.py 1 2 3 4 5 6 7` rồi `python tools/tc/encode.py full` (dọc → `final/ep01-full-raw.mp4`). Ngang: thêm `--ngang` vào cả hai lệnh (→ `final/ep01-ngang-raw.mp4`).
5. **Intro/outro:** `python tools/tc/brand.py build` (+ `--land` cho ngang), rồi `python tools/tc/brand.py attach <raw.mp4> <ra.mp4> [--land]`, đặt ra `publish/ep01/facebook-doc/` hoặc `publish/ep01/youtube-ngang/`.
6. **Video ngắn:** soạn `episodes/tai-chinh/<tập>/shorts.json` (tiêu đề, câu mở, câu chốt, điểm cắt) → `loi-shorts.json` (id H01…, C01…) → giọng Kaggle `giong-kaggle.py push` … `pull output/tai-chinh/<tập>/giong/shorts` → `python tools/tc/brand.py cards` (thẻ mở/kết từng short) → `python tools/tc/shorts.py` (ra `publish/<tập>/shorts/`). Mỗi short = thẻ mở (câu hỏi + "PHẦN n/7") + đoạn cắt + thẻ kết (câu chốt + "Xem tiếp: …").

## Quy tắc đã chốt

- Video dọc **không phụ đề** (người dùng chốt 6/12, nhắc lại 7/12 cho cả bản ngắn).
- Giọng video là giọng chính của kênh: mọi lời (kể cả intro/outro) dùng preset "Hải Đăng". Không dùng LoRA.
- Render ghi thẳng H.264, không ghi PNG hàng loạt; kiểm dung lượng ổ D: trước khi render.
- `.gitignore` chặn `*.mp4`, `*.wav`: video và giọng không lên git, chỉ mã + lời + mô tả.
- Đổi cấu trúc thư mục khi đang render sẽ làm hỏng shot chưa chạy (Blender đọc `episodes/` mỗi lần mở shot).
