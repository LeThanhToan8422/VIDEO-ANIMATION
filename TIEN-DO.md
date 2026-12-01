# Tiến độ dự án

## Trạng thái (1/12/2026) — ĐỌC `HUONG-3D-BLENDER.md`
- **Đã dọn dự án:** chỉ giữ film-submarine bản 3D Blender. Đã xoá mọi video/tập 2D khác (cao bồi, kite, op, op2, coffin, cảnh quán, film-submarine 2D), output Kaggle ảnh, và công cụ 2D `tools/rig2/*` (chỉ còn `face.py`).
- **Còn lại:** `tools/blender/` + `episodes/sub3d` + `output/rig2/sub3d` (bản v2 đã xuất: `output/rig2/sub3d/film-submarine-3d-v2.mp4`); tham chiếu `tham-khao/film-submarine` và `episodes/sub/ref`; giọng/LoRA (`output/lora-*`, `output/kaggle-lora*`, `tools/lora-*`, `tools/tao-giong*`); `assets/sfx`, `sfx-nguon`; `src/` cũ; các file hướng dẫn .md.
- Việc còn tồn của bản 3D: mục F `KINH-NGHIEM-LAM-VIDEO.md`. Chưa xem được chuyển động thật, mới xem khung tĩnh.
- Chưa commit các thay đổi (code 3D, dọn dự án, tài liệu).

## Bước tiếp theo
1. Hoàn thiện film-submarine 3D theo mục F sổ kinh nghiệm; người dùng chấp nhận rồi mới tính video mới.
2. Gom dữ liệu giọng Gemini thật hằng ngày → huấn luyện lại LoRA ở ~15/30 phút (`QUY-TRINH-LAM-TAP.md` mục 3). Adapter LoRA hiện chỉ nằm trên Kaggle.
3. Video mới (bằng 3D): viết kịch bản theo `CACH-VIET-HAI.md` và `QUY-TRINH-SOAT-NOI-DUNG.md`.

## Quy tắc đã chốt
Xem `CLAUDE.md` và `QUY-TRINH-LAM-TAP.md` mục 1.
