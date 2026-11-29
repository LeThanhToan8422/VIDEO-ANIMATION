# Hướng làm nhân vật hiện tại (chốt 29/11): thư viện dáng + đổi mặt + hiệu ứng code

**Ý chính:** nhân vật không cử động tay chân liên tục. Sức sống đến từ (1) đổi nhanh giữa các DÁNG do FLUX vẽ, (2) đổi MẶT theo cảm xúc/miệng nói, (3) hiệu ứng bằng code (lấy đà, co giãn, rung, loé, bụi, vệt tốc độ, chữ nhấn), (4) SFX dày. Mọi điểm ảnh nhân vật là của FLUX; code không vẽ nhân vật.

## Quy trình
1. **Nhân vật gốc**: một tranh chuẩn (Tex: `episodes/cao-boi/hero-s1.png`).
2. **Dáng** (`tools/dang-prompts.py` → Kaggle job `toon-tranh-dang` → `episodes/cao-boi/dang/dang-<tên>-s<hạt>.png`): FLUX.2-klein SỬA ẢNH GỐC sang dáng khác (đứng, chống hông, bắn, nắm đấm, rút súng, nhảy, ngã; "chỉ tay" hỏng, cần làm lại). Giữ nguyên mũ/khăn/nét vẽ rất tốt.
3. **Mặt** (`tools/mat-prompts.py` → job `toon-tranh-mat` → `episodes/cao-boi/mat/`): 8 cảm xúc × (ngậm/mở miệng) + chớp mắt; `tools/doi-mat-tex.py xep` ghép riêng vùng mặt (mặt nạ mềm viền) lên tranh gốc, độ lệch 0 px. Hiện CHỈ khớp dáng gốc (chào mũ).
4. **Dựng**: `tools/doi-mat-tex.py clip` (thân nhún + đổi mặt + zoom/lắc) và `tools/dung-dang-tex.py` (đổi dáng + hiệu ứng + SFX) → `output/*.mp4`.
5. Kaggle xếp hàng: `bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel` (đẩy lại tới khi RUNNING), rồi `TRANH_SLUG=<slug> python tools/tranh-kaggle.py pull <thư mục>`.

## Việc tiếp theo (theo thứ tự)
- Đổi mặt cho TỪNG dáng: mỗi dáng sinh vài mặt (ngậm/mở) trực tiếp từ ảnh dáng, hoặc dò vị trí đầu rồi ghép; gộp vào một bộ dựng.
- Miệng khớp giọng thật: lấy độ to giọng LoRA (`hoat-hinh-khung.py` có `envelope`) để mở/ngậm miệng.
- Luật nhịp: kiểm timeline, mỗi 2,5–4 s phải có một thay đổi thị giác (đổi mặt/dáng, zoom, lắc, chữ nhấn).
- Thêm dáng (làm lại "chỉ tay", ngồi, chạy, hoảng, cười ngất), thêm hiệu ứng, thêm nhân vật.
- Ghép vào kịch bản tập thật: bảng cảnh theo mốc giọng, phông (`thu-vien`), SFX (`assets/sfx`).

## Đã bỏ
Rig tay chân bằng lớp bộ phận (rách khi xoay), Krita (đã gỡ cài đặt), dựng bằng đổi khung chạy/vẽ. `tools/hoat-hinh-khung.py` còn giữ vì dùng làm hàm cắt nền + envelope.
