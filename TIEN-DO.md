# Tiến độ dự án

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
