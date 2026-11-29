# Kho giọng gốc cho LoRA (Gemini 3.8, bản 3 + nâng tông)
- `raw_audio/<nhóm>_<cảm xúc>_<số>.wav`: các clip huấn luyện (24 kHz, mono). `metadata.csv`: `tên tệp|lời` (bắt buộc đi cùng).
- Nhóm: `ke` = giọng kể (kho giọng kể, 17 clip), `dotpha` = bộ đột phá (11 clip).
- Cảm xúc: het (hét), thi-tham (thì thầm), gian (giận), chan (chán), khoc (khóc), quyet-tam, giai-thich, vui, cuoi (cười), binh-thuong, tu-hao, buon, so (sợ), dac-y, ngac-nhien, nghi (suy nghĩ).
- Thêm clip mới: chỉ tập đọc bằng gemini-3.8, có `voice/da-kiem.txt`; chạy `tools/kho-lora.py`. Huấn luyện: `tools/lora-kaggle.py push output/lora-data --epochs N`.
