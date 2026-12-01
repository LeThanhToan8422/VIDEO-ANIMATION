# Tiến độ dự án

## Trạng thái (1/12/2026) — ĐỌC `HUONG-3D-BLENDER.md`
- **Dự án hiện tại: WEIRD TOWN** — 4 nhân vật 3D Blender có xương: BOB, SHADOW, MR. GRUMPY, BEEP (`WEIRD-TOWN.md`).
- **Đã dọn:** mọi dự án cũ đã xoá (film-submarine 2D và 3D "sub3d", cao bồi, kite, op/op2, coffin, cảnh quán), `tools/rig2/*` (trừ `face.py`), ảnh tham chiếu film-submarine (`tham-khao/`, `episodes/sub/`). Còn giữ: giọng/LoRA (`output/lora-*`, `output/kaggle-lora*`), thư viện SFX (`assets/sfx`), mã `src/` cũ, tài liệu.
- **Đã làm:** nhân vật dựng theo số đo mẫu (ảnh lớn + 7 góc), 6 biểu cảm riêng/nhân vật, chất liệu đất sét + Cycles, xương + IK + núm đổi mặt, tư thế (chạy/ngồi/nhảy), chu kỳ chạy/đi/idle, khẩu hình theo âm thanh và theo chữ, giọng thật của kênh cho 4 câu thử.
- **Còn lệch so với mẫu và chưa làm:** xem `HUONG-3D-BLENDER.md` mục 3. Chưa xem được chuyển động thật (chỉ ảnh tĩnh), chưa nghe video bằng tai.
- Mã và tài liệu đã commit/push tới thời điểm này, trừ phần xoá sub3d + cập nhật tài liệu (xem `git status`).

## Bước tiếp theo
1. Người dùng xem video khẩu hình + chu kỳ chạy/đi/idle và nêu chỗ lệch.
2. Phông thị trấn (phố chính, đồn cảnh sát, tiệm Grumpy, hang Shadow, chỗ Beep rơi xuống).
3. Kịch bản tập thử (`CACH-VIET-HAI.md`, `QUY-TRINH-SOAT-NOI-DUNG.md`) + giọng bằng `tools/wt-giong.py`.
4. Dựng cảnh hoàn chỉnh: nhân vật + phông + thoại + khẩu hình + phụ đề.
5. Gom dữ liệu giọng Gemini thật hằng ngày → huấn luyện lại LoRA ở ~15/30 phút (`QUY-TRINH-LAM-TAP.md` mục 3).

## Quy tắc đã chốt
Xem `CLAUDE.md` và `QUY-TRINH-LAM-TAP.md` mục 1.
