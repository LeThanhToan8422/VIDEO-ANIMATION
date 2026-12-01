# Quy trình làm một tập (cập nhật 30/11/2026)

Dự án đã dọn (1/12/2026): hiện làm **WEIRD TOWN** (4 nhân vật 3D Blender có xương, `WEIRD-TOWN.md`, `tools/blender/wt_*.py`), giọng (LoRA + giọng kênh Gemini), thư viện SFX, `src/` cũ và tài liệu. Mọi tập/video cũ (kể cả film-submarine 2D/3D) đã xoá. Hướng làm hình: `HUONG-3D-BLENDER.md`.

## 1. Quyết định đã chốt (đừng hỏi lại)
1. Lời thoại hài, được thô tục ("mày/tao"…), không chửi nặng, không kỳ thị. Đọc `CACH-VIET-HAI.md` (mục G + checklist G5) trước khi viết.
2. **Hình khớp lời**: hành động kể phải THẤY được ngay lúc đó.
3. **Một giọng duy nhất** (giọng kênh LoRA); các vai khác nhau bằng lên/xuống tông và tốc độ. **Không bao giờ dùng Edge TTS**; mỗi video chỉ một engine giọng.
4. Mỗi tập thật 8–15 phút (5–8 màn, kết cảm động có một câu đùa cài giữa).
5. **Nội dung trước, hình sau**: viết nháp → soát độc lập → viết lại (≥ 2 vòng) theo `QUY-TRINH-SOAT-NOI-DUNG.md`; chạy `tools/kiem-kich-ban.mjs`, `tools/ban-doc-kich-ban.mjs`.
6. Thước đo thật: 1 đơn vị ≈ 1 mét; thú cưng/đồ vật/xe đúng tỉ lệ cạnh người.
7. Không thể xem video → dùng ảnh chụp khung và `tools/phan-tich-chuyen-dong.py` để kiểm chuyển động.

## 1b. QUY TẮC KAGGLE (bắt buộc)
Job đang QUEUED thì HUỶ và ĐẨY LẠI ngay, lặp tới khi RUNNING — không chờ hàng đợi. Luôn dùng `TRANH_SLUG=<slug> python tools/tranh-kaggle.py retry <thư mục> [số lần] [giây chờ]` thay cho `push` thường (hoặc `tools/kaggle-xep-hang.sh`). Chạy nó bằng Bash `run_in_background` (không dùng `nohup &`, tiến trình sẽ chết), rồi xem log có dòng `lần N: ...`. Chỉ khi RUNNING mới chờ COMPLETE rồi `pull`.

## 2. Các bước
```
kịch bản ──► giọng (LoRA trên Kaggle) ──► cat-lang ──► tong-cau
   └─► hình: nhân vật + phông 3D Blender (`tools/blender/`) ──► render ──► hậu kỳ ──► xuất
```
- **Hình**: 3D Blender theo `HUONG-3D-BLENDER.md` (nhân vật có xương `wt_chars.py` + `wt_rig.py`, hoạt ảnh `wt_run/walk/idle.py`, khẩu hình `wt_lipsync.py`); FLUX chỉ còn làm tham khảo ý tưởng/texture, KHÔNG làm nhân vật toàn thân (không rig được). Tạo ảnh trên Kaggle bằng FLUX.2-klein-4B (`tools/tranh-kaggle.py push|retry|status|pull <thư mục có prompts.json>`; item có `ref` = sửa ảnh theo tham chiếu).
- **Giọng**: `python tools/lora-tts-kaggle.py push <tập…>` → `pull` → `tools/cat-lang.py <tập>` → `tools/tong-cau.py <tập>` (chỉnh tông/tốc độ từng câu; chạy lại thoải mái). `tools/tang-toc.py` là bản cũ. Giọng thoại thử của WEIRD TOWN: `tools/wt-giong.py` (Gemini Fenrir bản 3, cao độ riêng từng vai).
- **Dựng/xuất**: video nói chuyện có khẩu hình: `tools/wt-giong.py` (giọng) → `tools/wt-lipsync-chu.py <wav> "<lời>"` (viseme khớp chữ) → `blender -b -P tools/blender/wt_lipsync.py -- <ra> <wav> <json> <nv>` (mp4 có tiếng). Các công cụ xuất cũ `tools/xuat.sh`, `tools/xuat-doan.sh`, `tools/chup-soat.sh` thuộc bộ máy web `src/` cũ.
- **SFX**: thư viện CC0 ở `assets/sfx` (xem `assets/sfx/NGUON.md`), dùng dày trong mọi video.

## 3. Giọng (chi tiết)
- Giọng chính = LoRA VieNeu v3 Turbo học từ giọng Gemini. Adapter hiện chỉ nằm trên Kaggle (kernel `lora-kaggle`); huấn luyện lại bằng `tools/lora-kaggle.py push|status|pull` (~1,5 phút).
- Dữ liệu huấn luyện: CHỈ giọng Gemini THẬT kèm lời (`output/lora-data/`, xem README ở đó); không dùng câu do LoRA/VieNeu tạo. Clip 3–15 giây, một người nói, cùng một mô hình Gemini. Đa cảm xúc + nhấn khác nhau: `tools/tao-du-lieu-cam-xuc.py`. Thu gom: `tools/kho-lora.py`, `tools/gom-giong-ngay.ps1`. Mốc huấn luyện lại: ~15 phút (v2), ~30 phút (v3).
- Gemini TTS: `tools/tao-giong.py` (một engine cả tập; hết lượt thì DỪNG, VieNeu clone là phương án dự phòng đã tích hợp). Lưu ý: câu ghi chú tiếng Anh dài sẽ bị đọc to — mỗi yêu cầu một câu, ghi chú ngắn; cờ "hết hạn mức" có thể sai, thử trực tiếp từng key.
- ElevenLabs: khoá miễn phí trong `.elevenlabs/key`, chỉ giọng premade (`tools/tao-giong-eleven.py`), không dùng làm giọng kênh.

## 4. Bài học còn dùng
- Prompt ảnh: 2–3 hạt rồi chọn; "sửa ảnh theo tham chiếu" giữ nhân vật nhất quán hơn tạo từ chữ; nhiều đối tượng trong một prompt dễ sai.
- Ảnh tham chiếu nhúng vào notebook > ~2 MB bị Kaggle từ chối → tool tự tách ra dataset `toon-tranh-refs-*`.
- Câu thoại ≥ 8 giây nên chẻ nhỏ để đổi hình; thoại nhân vật cộc, dồn.
- Phụ đề dài che nhân vật → chia cụm ~7 chữ.
- Hai lỗi kịch bản hay gặp: người dẫn chiếm > 35% số câu và giải thích gag; kết có nhiều hơn MỘT câu đùa.
