# Chuyện Tôi Kể — ghi nhớ phiên 3/12/2026 (đọc đầu phiên sau)

Nhánh `chuyen-toi-ke`. Commit đã đẩy: `b5e5352`. Từ đó đến giờ CHƯA commit: các tool mới (`ctk-lora-giong-31.py`, `ctk-nhan-nha.py`, `ctk-so-sanh-31-38.py`, `ctk-lora-hau-ky.py`, `ctk-qa-anh.py`, `lora-ep-kaggle.py`, `lora-ep2-kaggle.py`, `lora-ref-thu.py`, `lora-data-tn.py`), sửa `lora-kaggle.py`/`kaggle-xep-hang.sh`, `KINH-NGHIEM-LAM-VIDEO.md`, `emotions/giong-cam-xuc.json` (84 câu), `output/lora-data/*` (166 clip). Wav của `episodes/*/voice*` bị .gitignore.

## Quyết định của người dùng (đừng hỏi lại)
- ep01 GIỮ NHIỀU GIỌNG Gemini, mỗi vai một giọng (`voice/voices.json`: ke Charon, ti Puck, soi Algenib, ba Gacrux, me Sulafat). LoRA là hướng "giọng kênh" thử nghiệm, chưa thay giọng ep01.
- Người dùng thích Gemini **3.1 (có chỉ dẫn cảm xúc)** hơn 3.8; clip 3.8 theo thư viện biểu cảm chấm ≥ 8/10; LoRA v2 ~6/10. Cho dùng cả 3.8 lẫn 3.1 và mọi key để thu dữ liệu LoRA; cùng công thức xử lý cũ (Fenrir) cho bản "kênh".
- Giờ muốn LoRA nhịp TỰ NHIÊN + thêm cảm xúc/nhấn nhá ("đang thua bản gốc").
- Ảnh: người dùng muốn xem có đưa thư viện biểu cảm (`emotions/EMOTIONS.md`) vào không; ĐÃ đề xuất làm có chọn lọc (xem mục Ảnh), CHỜ người dùng đồng ý.
- `voice_hk/` (hậu kỳ nhấn nhá bằng code) người dùng nghe ≈ bản gốc 100% → không dùng.

## Giọng: trạng thái và số đo
- VieNeu v3 Turbo: cảm xúc đi theo audio THAM CHIẾU (`infer(text, ref_audio=…)`), không có nhãn `[giận]`; chỉ 3 nhãn không lời `[cười]/[thở dài]/[hắng giọng]` (chưa biết checkpoint nền có hỗ trợ không — mẫu thử ở `voice_lora_tn_raw/voice_tag/` 003/028/057, cần nghe).
- Dữ liệu: `output/lora-data` (166 clip, ĐÃ ×1.12 +2st; cũ ~3,9 chữ/giây) và **`output/lora-data-tn`** (tự nhiên, 96 clip gốc + cm_/c31_ nhân đôi; dựng bằng `tools/lora-data-tn.py` từ `.cache/lora-ck/raw`, CHỈ CÓ Ở MÁY NÀY — mọi clip mới phải lưu thô vào đó, các script `ctk-lora-giong*.py` đã làm).
- Các job Kaggle (tài khoản `lthkimchung`, `source tools/kaggle-key.sh lthkimchung`), tất cả COMPLETE:
  - `toon-lora-poc` (v2) → `output/kaggle-lora/out-3-12b`; `toon-lora-ref` (8 tham chiếu) → `output/kaggle-lora-ref/out/samples` (tốc độ 3,0–4,4 chữ/giây, F0 167–256 Hz đổi theo tham chiếu).
  - `toon-lora-ep` (data đã ×1.12) → `episodes/chuyen-toi-ke/ep01/voice_lora_raw/voice/` + `voice_lora/` (đã đổi tông vai: ke 0, ti +4, soi −1.5, ba +3, me +5): khớp whisper LoRA 0,75 vs Gemini 0,78 (câu dài 0,81 vs 0,86); tốc độ 3,64 vs 2,77 chữ/giây; ước ~70–75% mong đợi (chưa tính cảm xúc, người dùng chưa chấm bản này).
  - `toon-lora-ep2` (TỰ NHIÊN, 157 dòng/14 phút, eval 4,528, acc 0,255) → `voice_lora_tn_raw/voice/` (91) + `voice_tag/` (3). Hậu kỳ đang chạy: `.venv-tts/Scripts/python tools/ctk-lora-hau-ky.py ep01 voice_lora_tn_raw/ voice_lora_tn` (log `.cache/lora-hau-ky-tn.log`, ~43/91 lúc 15:08) → `voice_lora_tn/bao-cao.json`. NẾU tiến trình chết thì chạy lại. VIỆC KẾ: tính lại tốc độ (đích ≈2,8 chữ/giây), độ khớp, so 3 bản (Gemini / LoRA nhanh / LoRA tự nhiên), nhờ người dùng nghe `voice_lora_tn/` (ưu tiên 032, 067, 071, 039, 061, 026, 083).
- Lỗi chuẩn bị dữ liệu: VieNeu mới từ chối kho có >50% dòng cùng mã cuối (482) → `tools/lora-kaggle.py` đã vá (bỏ khung cuối). Chưa chắc 482 là lỗi thật; v1/v2 cũ có thể đã học khung lạ ở cuối câu (6 câu thừa chữ cuối).
- Thu thêm dữ liệu: hạn mức Gemini 3.8 và 3.1 reset 15:00 giờ VN (cờ ở `D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/quota.json`); mỗi lần chỉ ra vài chục clip (3.8: 52 clip/2 đợt; 3.1: 14 clip). Còn: 32 câu 3.8 (`ctk-lora-giong.py --ngan-hang`), ~70 câu 3.1 (`ctk-lora-giong-31.py --ngan-hang`) + 60 câu thoại tập (`ctk-lora-giong-31.py`). 3.8 chỉ gửi LỜI TRƠN (đọc to mọi chỉ dẫn); 3.1 nghe chỉ dẫn "Say in a lively deep male Vietnamese comedy storyteller voice, <emo>: <text>". Sao lưu metadata trước khi chạy.
- Kiểm giọng ep01: `tools/ctk-qa-giong.py ep01` → `qa-giong.md` (Gemini 3.5 nghe + số đo, KHÔNG phải tai người). Câu nên nghe lại: 055, 014, 049, 050, 020, 028, 082, 022.

## Ảnh ep01 (83 ảnh FLUX schnell, `ep01/img/G01..G83.png`, sinh bằng `build-spec.py` + `tools/ctk-images.py --seed N`)
- Chưa hết lỗi (xem `ep01/qa-anh.json` do `tools/ctk-qa-anh.py`, + mắt): chữ/watermark giả ở góc G19 G25 G27 G30 G40 G43 G51; chữ lạ G28, G79 (nghi logo táo); hình thể G12 G16 G56 G69; lạ G10 (mũ sừng quỷ), G67 (giấy che miệng); nền trơn ~8–12 ảnh (G03 G06 G08 G15 G16 G29 G52 G73…); mũ Tí lúc đỏ lúc cam.
- KẾ HOẠCH CHỜ DUYỆT: (1) lập bảng gán mỗi câu chốt hài → nhóm biểu cảm + mức (từ `emotions/EMOTIONS.md`) để người dùng duyệt; (2) chỉ vẽ lại ảnh biểu cảm lệch bảng + ~14 ảnh lỗi (tổng ~20–30, ~37 s/ảnh); KHÔNG render lại cả 83 (rủi ro nhân vật lệch).
- LoRA ảnh SDXL (`toon-ctk-lora`) THẤT BẠI: 13.600 s, 6 ảnh thử `output/ctk-lora/out/test` không ra đúng nhân vật (Sói thành người). Không dùng. Ý tưởng chưa thử: SDXL + IP-Adapter bằng sheet nhân vật chuẩn (`ep01/nhan-vat/chuan`) trên Kaggle.
- Gemini ảnh (3-pro/3.1-flash/2.5-flash-image): key gói miễn phí hạn mức ảnh = 0. Kaggle "AI quota" ($10/ngày) là Model Proxy cho Kaggle Benchmarks (đầu vào chữ/ảnh/âm thanh, không sinh ảnh/giọng); chưa chạy `kaggle benchmarks auth` (cần người dùng đồng ý).
- Video: `ep01/ep01.mp4` (8,1 phút, giọng Gemini). Chưa ghép giọng LoRA vào video.

## Kaggle / vận hành
- Quy tắc CLAUDE.md mục 1: QUEUED thì huỷ+đẩy lại bằng `bash tools/kaggle-xep-hang.sh <slug> <thư mục kernel>` (chạy nền; đã thêm `timeout 120` cho push vì từng treo). Tối đa 2 phiên GPU. GPU đã dùng 4,43/30 giờ (làm mới 5/12 00:00 UTC).
- Xem log đang chạy: `PYTHONIOENCODING=utf-8 PYTHONUTF8=1 kaggle kernels logs -f <owner>/<slug>` (không có `-f` thì rỗng; thiếu UTF-8 sẽ lỗi charmap cắt log). `kernels output` chỉ lấy được sau COMPLETE. Lệnh train đừng pipe `| tail`.
- Máy: dùng `.venv-tts/Scripts/python.exe` (có soundfile/librosa/faster-whisper; python hệ thống không có soundfile), `HF_HUB_OFFLINE=1 PYTHONIOENCODING=utf-8`. Whisper "small" cục bộ để nghe lại. Monitor hết hạn sau ~5 phút → dựng lại, hoặc kiểm `kaggle kernels status`.
- Key Gemini: 11 (`.gemini/keys` + key chính). `gemini-2.5-flash` đã 404; dùng `gemini-3.5-flash-lite` cho việc "nghe/xem" miễn phí.
