# Tiến độ dự án

## >>> TRẠNG THÁI MỚI NHẤT (30/11/2026 cuối ngày) — ĐỌC `HUONG-3D-BLENDER.md` <<<
- Chốt chuyển sang **3D thật bằng Blender**. Đã cài Blender 4.2.3 portable (`.tools/`), viết `tools/blender/sbl.py`, dựng bài thử hành lang tàu ngầm + thuyền trưởng (`output/rig2/sub3d/`): hình dạng nhân vật/không gian đã khớp hơn bản 2D; còn cần chỉnh ánh sáng tối tương phản, chi tiết áo, nón, nét viền.
- Việc dở: job Kaggle `toon-tranh-cb` (thiết kế lại 9 nhân vật từ khung gốc → `episodes/sub/nv2`) có thể đã xong, `pull` về chỉ để làm THAM CHIẾU trang phục.
- Phần 2D (tools/rig2/*, bản v2 `output/rig2/sub/film-submarine-lam-lai-v2.mp4` dùng nhân vật cũ) giữ để tham khảo, không phát triển thêm. Chưa commit sau 366470e.
- Video cao bồi cũ `output/rig2/cbc/cao-boi-chien.mp4` (2D) bị chê: miệng không khớp, nhân vật như đứng trước bức tranh → sẽ làm lại bằng 3D sau khi film-submarine đạt.


## Hiện trạng (30/11/2026): reset về core, chốt hướng nhân vật mới
- **Còn lại**: `src/` (bộ máy 3D/2D cũ, chưa dùng cho hướng mới), `tools/` (giọng LoRA, Kaggle, kiểm kịch bản, rig dây cao su `tools/rig2/`), `assets/sfx`, `sfx-nguon`, giọng (`output/lora-data`, `kaggle-lora*`, `lora-poc`), tài liệu .md, `episodes/rig-coffin*` (thân nhân vật mới).
- **Đã xoá**: mọi tập, video, ảnh nhân vật/biểu cảm/dáng cũ, thư viện 100 nhân vật đời thường, hệ dựng Tex (code `tools/tex*` cũng đã xoá; chỉ giữ `tools/rig2/lipsync.py` để khớp miệng theo giọng).
- **Hướng nhân vật**: xem `HUONG-LAM-NHAN-VAT.md` (thân đậu FLUX nhiều góc nhìn + tay chân dây cao su vẽ bằng code).

## Đang chạy / chờ
- Job Kaggle `minchill/toon-tranh-rig`: thân NGHIÊNG và TỪ SAU (`episodes/rig-coffin-goc`). Khi xong: `TRANH_SLUG=toon-tranh-rig python tools/tranh-kaggle.py pull episodes/rig-coffin-goc`.

## Bước tiếp theo
1. Gắn dây tay chân vào thân nghiêng/sau; clip đi ngang và đi vào xa (`tools/rig2/di-bo.py`).
2. Sửa: dây tay đè lên mặt, bàn tay nhỏ, cầm đèn lồng, đổi mặt theo giọng.
3. Dựng cảnh (phông FLUX + nhân vật + giọng + SFX) cho tập thử; viết kịch bản theo `CACH-VIET-HAI.md` và `QUY-TRINH-SOAT-NOI-DUNG.md`.
4. Gom dữ liệu giọng Gemini thật hằng ngày → huấn luyện lại LoRA ở ~15/30 phút (`QUY-TRINH-LAM-TAP.md` mục 3). Adapter LoRA hiện chỉ nằm trên Kaggle.

## Quy tắc đã chốt
Xem `QUY-TRINH-LAM-TAP.md` mục 1 và các ghi chú trong bộ nhớ trợ lý.
