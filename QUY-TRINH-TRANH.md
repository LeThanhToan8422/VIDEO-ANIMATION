# Quy trình làm một tập "Cổ Tích Chung Cư" (kiểu TRANH) — đọc trước khi làm tập mới

Cập nhật 28/11/2026. Tập 1 làm lại theo quy trình này: `episodes/tap-1` (7 phút 41 giây). Lịch sử và lý do nằm ở cuối file và ở `TIEN-DO.md`.

## 0. Quyết định của người dùng (đã chốt, đừng hỏi lại)

1. **Hình đẹp như tranh minh hoạ** (mẫu: video "Chú bé quàng khăn đỏ" của Tủn Tủn, chỉ học kỹ thuật, không chép). Chủ yếu **ảnh tĩnh + động nhẹ 1–2 chi tiết**; không cần nhân vật cử động toàn thân. Bản dựng bằng code vẽ hình khối (puppet canvas) bị chê xấu, đã bỏ hướng đó (code còn ở `src/engine2d/puppet.js`, không dùng nữa).
2. **Hình khớp lời**: mỗi cụm ý một hình; hành động kể phải THẤY được (đánh = chạy tới, ra đòn, "BỐP!", nạn nhân bay và ngã), không chỉ kết quả.
3. **Lời thoại hài, được thô tục** như video mẫu ("mày/tao", "ngu", "ngủm"…), không chửi nặng, không kỳ thị. Đọc `CACH-VIET-HAI.md` mục G (có checklist G5) trước khi viết.
4. **Một giọng duy nhất** (giọng kênh); các nhân vật khác nhau bằng **lên/xuống tông + tốc độ** (`tong+N`, `tocX`). Không dùng nhiều giọng khác nhau.
5. **Không bao giờ dùng Edge TTS.** Mỗi video chỉ MỘT engine giọng (không trộn).
6. Mỗi tập 8–15 phút (5–8 màn, kết cảm động có một câu đùa cài giữa).

## 1. Sơ đồ làm một tập

```
kịch bản (script.txt) ──► giọng (LoRA trên Kaggle) ──► cat-lang ──► tong-cau
        │                                                              │
        └─► danh sách tranh cần ──► Kaggle (FLUX.2-klein) ──► cắt nền ──┤
                                                                       ▼
                                  tranh.json ──► chụp soát ──► xuất theo đoạn ──► ghép
```

Các bước và lệnh (chạy trong thư mục dự án; `PY=.venv-tts/Scripts/python`, luôn đặt `PYTHONIOENCODING=utf-8`):

0. **TRAU CHUỐT NỘI DUNG TRƯỚC — làm theo `QUY-TRINH-SOAT-NOI-DUNG.md` (mẫu lời nhắc cho agent soát, thước chấm, công cụ `kiem-kich-ban.mjs`, `ban-doc-kich-ban.mjs`) (quan trọng nhất, người dùng nhấn mạnh 28/11):** xác định premise, cú lật, 3 callback lặp xuyên tập, leo thang ba nhịp; viết nháp; **soát độc lập** bằng agent "bác sĩ kịch bản" (chấm từng màn, 20 câu yếu nhất + 2 phương án viết lại, ý callback, kiểm kết cảm động); viết lại; chạy checklist G5. Chỉ khi kịch bản hài rồi mới tạo tranh/giọng. **Kinh nghiệm 28/11:** bản nháp đầu chỉ được 5–5,5/10; sau 1 vòng viết lại theo soát lên 6,5–7/10; cần ≥ 2 vòng. Lỗi hay gặp: người dẫn chiếm > 35% số câu và giải thích gag; nhân vật lịch sự (thiếu mày/tao); màn mẹo/họp thành bài giảng (biến thành tiểu phẩm đối đáp, có callback); gag lặp "hứa" mà không gài trước; kết có nhiều hơn MỘT câu đùa; cue/số liệu sai (soát lại). Mẹo: để nhân vật "ngoài khung" (`nocam`) bình luận thay người dẫn; mỗi nhân vật một "tật miệng" lặp 3 lần.
1. **Viết kịch bản** `episodes/<tập>/script.txt` + `giong.json` (copy từ `episodes/tap-1/giong.json`). Kiểm lỗi: `node` + `compile` (xem mục 3). Tập 1 là mẫu để bắt chước.
2. **Danh sách tranh** — CHỐT NỘI DUNG TRƯỚC rồi mới tạo ảnh. Sau mỗi lần sửa chữ chạy `node tools/kiem-tai-nguyen.mjs <tập>` để biết ảnh nào thiếu; nhân vật/phông dùng lại được, chỉ khung gag (`cover`) và `pose` phụ thuộc lời mới phải tạo lại khi lời đổi. (mục 4): phông cho mỗi `@set`, bảng biểu cảm nhân vật mới, tư thế hành động (`pose`), khung gag toàn màn (`pic … cover`), hình chèn (`pic`).
3. **Tạo tranh trên Kaggle** (mục 4) rồi `tools/cat-nhanvat.py`/`tools/cat-don.py` cắt nền xanh; chép vào `episodes/<tập>/tranh/` + viết `tranh.json`.
4. **Giọng** (mục 5): `tools/lora-tts-kaggle.py push <tập>` → `pull <tập>` → `tools/cat-lang.py <tập>` → `tools/tong-cau.py <tập>`.
5. **Chụp soát**: chạy Vite (`npx vite --port 5180`, nền) rồi `tools/chup-soat.sh <tập> 80,160,…` → xem `output/snap-<tập>-<giây>.png`. Ghép nhiều ảnh thành bảng bằng PIL để xem một lượt.
6. **Xuất**: `tools/xuat-doan.sh <tập> <tên> <tổng giây> 110` (chia đoạn, ghép bằng ffmpeg). ~6 giây xử lý cho mỗi giây phim; luôn đợi dòng `AUTOTEST OK` (đừng dựa vào kích thước file).

## 1b. LÀM THEO LÔ (người dùng đề xuất 28/11 — dùng cho mọi đợt nhiều tập)

1. **Chốt nội dung của cả lô** (soát xong, `kiem-kich-ban.mjs` sạch).
2. **Tranh — gom cả lô vào MỘT job** (`tranh-kaggle.py`, items đặt tên có tiền tố tập, vd `lip-khando-3c`): 2 lượt vì có phụ thuộc: lượt 1 = bảng nhân vật + phông + cover + props (text→ảnh); cắt bảng nhân vật; lượt 2 = ảnh miệng đóng + tư thế (sửa ảnh theo ảnh gốc đã cắt). Chạy `kiem-tai-nguyen.mjs <tập>` cho từng tập để biết còn thiếu gì.
3. **Giọng — MỘT job cho nhiều tập**: `python tools/lora-tts-kaggle.py push tap-1 tap-2 tap-3` → `pull tap-1 tap-2 tap-3` (tự chia về `episodes/<tập>/voice/`) → với từng tập: `cat-lang.py`, `tong-cau.py`.
4. Kaggle chạy tối đa 2 phiên GPU cùng lúc: tranh và giọng chạy song song. Dùng `tools/kaggle-xep-hang.sh <slug> <thư mục kernel>` khi xếp hàng lâu.
5. Sau khi kéo về: ghép tài nguyên từng tập, chụp soát, xuất theo đoạn (`xuat-doan.sh`).

## 2. Công cụ (thư mục `tools/`)

| Công cụ | Việc |
|---|---|
| `tranh-kaggle.py push\|retry\|status\|pull <thư mục có prompts.json>` | tạo ảnh bằng FLUX.2-klein-4B trên Kaggle (hỗ trợ ảnh tham chiếu để sửa ảnh) |
| `kaggle-xep-hang.sh <slug> <thư mục kernel>` | Kaggle xếp hàng lâu → xoá + đẩy lại liên tục tới khi RUNNING (người dùng yêu cầu làm vậy) |
| `cat-nhanvat.py <bảng> <thư mục> <tên>` | cắt bảng 6 biểu cảm nền xanh #00FF00 → `<tên>-1..6.png` (RGBA) |
| `cat-don.py` (module `cat_don.py`) | tách nền một ảnh đơn (giữ khối lớn nhất), `fit_height` chuẩn hoá chiều cao |
| `lora-kaggle.py push\|status\|pull` | huấn luyện LoRA VieNeu v3 Turbo từ `metadata.csv`+`raw_audio` |
| `lora-tts-kaggle.py push\|status\|pull <tập>` | đọc cả tập bằng giọng LoRA trên Kaggle → `episodes/<tập>/voice/NNN.wav` |
| `kho-lora.py` | thu gom clip Gemini THẬT + lời vào `output/lora-data` (kho dữ liệu LoRA) |
| `gom-giong-ngay.ps1` | quy trình hằng ngày tạo giọng Gemini 3.8 làm dữ liệu rồi thu gom |
| `tao-giong.py` | tạo giọng Gemini / VieNeu (xem mục 5) |
| `cat-lang.py`, `tong-cau.py`, `tang-toc.py` | cắt lặng; chỉnh tông/tốc độ từng câu (tong-cau thay cho tang-toc theo vai) |
| `chup-soat.sh`, `xuat.sh`, `xuat-doan.sh` | chụp khung soát; xuất MP4 |
| `kiem-tai-nguyen.mjs <tập>` | so khớp kịch bản với ảnh đã có: liệt kê phông/cover/pic/pose còn thiếu |
| `kiem-kich-ban.mjs <tập>`, `ban-doc-kich-ban.mjs <tập…>` | kiểm biên dịch kịch bản (số câu, % người dẫn, phút ước, lỗi cue) / tạo bản đọc chỉ lời thoại |
| `xem-video.py` | tải + phân tích video mẫu (lời thoại có mốc giờ, bảng ảnh) → `tham-khao/<tên>/` |

## 3. Cú pháp kịch bản kiểu tranh (thêm so với README)

- Đầu file: `@style tranh`, `@captions tun` (phụ đề vàng viền đen, chia cụm ~7 chữ), `@cam manual`.
- `@char id animal=wolf|pig height=… name="…"` (ở kiểu tranh, hình thật lấy từ `tranh.json`, thông số chỉ để đặt tên/chiều cao).
- Tông giọng từng câu, trong ngoặc: `soi (smug, shout, tong-4, toc0.9): …`. `tong±N` = nửa cung, `tocX` = hệ số tốc độ. Mức nền theo vai ở `BASE` trong `tong-cau.py`.
- `<vai> pose <tên>` / `pose off`: đổi sang ảnh tư thế hành động (khai ở `tranh.json` → `chars.<vai>.poses`). **Tự tắt khi `set` đổi cảnh hoặc `hide`.** Tư thế `fly` tự xoay.
- `pic <tên> <giây> cover` = ảnh gag phủ cả khung (`tranh.json` → `covers`); `pic <tên> <giây> pop x=.. y=.. scale=..` = hình chèn (`pics`); `full bg=#màu` = nền màu + hình giữa. Hiệu ứng: `fx zoom|shake|snap|flash`, `text "…" boom <giây>`.
- Cue hẹn giờ theo chữ: `> @"cụm chữ" lệnh` đặt TRƯỚC câu thoại chứa cụm đó (cụm phải có đúng trong câu, bỏ dấu `*`).
- Bối cảnh: mỗi `@set` (tên có sẵn trong `src/engine/sets.js`: park, office, hometown, flat, apartment, room, night, dining…) ánh xạ sang một ảnh trong `tranh.json` → `bgs`; `ground` = toạ độ y đường chân nhân vật (px trong khung 1920×1080).
- Camera: `cam wide|medium <vai>|close <vai>|xclose <vai>|two <a> <b>`. Mức zoom của kiểu tranh nhân bởi `zoomK` (0.7).
- `<vai> at x z` đặt vị trí (x trong khoảng −6.8…6.8; nhân vật rộng ~540px nên cách nhau ≥ 2 đơn vị; đừng đặt sát mép), `run to <vai>`, `walk to x z`, `lift` (nâng lên rồi hạ xuống = ngã từ trên cao xuống), `hit`/`heal` (chỉ dùng cho kiểu puppet).
- Kiểm lỗi nhanh: `node` import `src/engine/screenplay.js` rồi `compile(text, {voices})` → in `ep.errors` (phải rỗng).

## 4. Làm tranh (Kaggle)

**Vì sao Kaggle**: Gemini API KHÔNG tạo được ảnh (gói miễn phí hạn mức 0). FLUX.1-schnell bị khoá (401). Dùng **FLUX.2-klein-4B** (Apache 2.0, không khoá) trên GPU T4 miễn phí của tài khoản `minchill`. Tối đa 2 phiên GPU cùng lúc, ~30 giờ/tuần.

- Tạo `prompts.json`: `{"_flux": {"style": "...", "items": {"tên": {"w":..,"h":..,"seeds":[1,2],"p":"..."}}}}`; item có `"ref"` (JPEG base64) thì là **sửa ảnh theo tham chiếu** (dùng để tạo biến thể từ một sprite có sẵn). Đẩy: `python tools/tranh-kaggle.py push <thư mục>`; nếu xếp hàng: `bash tools/kaggle-xep-hang.sh toon-tranh-sdxl output/kaggle-tranh/kernel`; xong: `pull`.
- **Nhân vật = bảng biểu cảm**: một ảnh 1536×1024 có 6 ô cùng nhân vật trên nền xanh lá #00FF00 (rất nhất quán trong một ảnh). Cắt bằng `cat-nhanvat.py` → `<tên>-1..6.png`. Ghi vào `tranh.json` → `chars.<vai>`: `prefix`, `n`, `def`, `map` (tên biểu cảm → số ô), `loud` (ô dùng khi hét), `swollen`.
- **Mở miệng theo giọng**: tạo thêm `<tên>-<k>c.png` (miệng ĐÓNG; sửa ảnh từ ô k) và `<tên>-<k>o.png` (miệng MỞ) bằng item có `ref`. Engine luân phiên đóng / gốc / mở theo âm lượng. Chuẩn hoá chiều cao bằng `cat_don.fit_height` cho khớp ảnh gốc.
- **Tư thế hành động**: sửa ảnh từ sprite gốc ("the same character … now throwing a huge punch…"), 2 seed rồi chọn. Hệ số chiều cao khi chuẩn hoá: tư thế đứng 1.0, bay 0.8, nằm 0.6–0.9.
- **Phông** (1344×768, "no characters"), **khung gag toàn màn** (có nhân vật/cảnh hài), **hình chèn** (vật trên nền xanh): mô tả ngắn, cụ thể, nói rõ chi tiết gây cười (vd mối đội mũ bảo hộ reo hò). Prompt nhiều đối tượng/hành động có thể sai (SDXL từng cho 6 con heo thay vì 3); FLUX.2 theo prompt tốt hơn nhiều.
- Lỗi đã gặp: dataset/ảnh tham chiếu nhúng thẳng vào notebook > ~2 MB thì Kaggle từ chối (HTTP 400) → tool đã tách ra dataset `toon-tranh-refs`; `ValueError … outside the working directory` khi chạy finetune → đặt dataset trong `finetune/dataset` của repo; `torchao` cũ → `pip uninstall torchao`; `--no-bf16` cho T4.

## 5. Giọng

- **Giọng chính = LoRA VieNeu v3 Turbo** học từ giọng Gemini (người dùng nghe thấy "khá ổn" từ bản thử 3,7 phút). Adapter: `output/lora-poc/ket-qua/adapter/`. Đọc cả tập trên Kaggle (không bị hạn mức): `lora-tts-kaggle.py`. **Chỉ có một adapter hiện tại; khi huấn luyện lại v2, đổi `--adapter`.**
- **Dữ liệu huấn luyện**: chỉ giọng Gemini THẬT kèm lời (`output/lora-data/`, hiện 54 clip ≈ 4,8 phút). KHÔNG dùng câu do LoRA/VieNeu tạo. Clip 3–15 giây, một người nói, cùng một mô hình Gemini (đừng trộn 3.8 và 3.1 nếu tránh được).
- **Hằng ngày**: các key Gemini (6 key, `D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/key` + `.gemini/keys`) dùng 3.8 tạo giọng cho kịch bản (`episodes/du-lieu-tap1`, `du-lieu-giongke3`) bằng `tools/gom-giong-ngay.ps1` (hạn mức làm mới ~15:00, mỗi key chỉ vài chục câu/ngày) → `kho-lora.py` thu gom. **Mốc huấn luyện lại**: ~15 phút (v2, `--epochs` ~10–15), ~30 phút (v3). Huấn luyện chỉ ~1,5 phút trên Kaggle. Khi nghe tập mới thấy câu nào đọc dở, đưa đúng loại câu đó vào dữ liệu.
- Gemini TTS: `tao-giong.py <tập>` (một engine cho cả tập; hết lượt thì DỪNG, không trộn). Công cụ có thể đánh dấu "hết lượt hôm nay" sai (nhầm giới hạn theo phút) → file trạng thái `D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/quota.json` (đã sao lưu `quota.json.bak-28-11`); thử trực tiếp từng key trước khi kết luận. Mô hình ghim cho mỗi tập ở `episodes/<tập>/voice/model.txt`.
- Chỉnh tông: sau `cat-lang.py` chạy `tong-cau.py` (luôn xuất phát từ bản gốc, chạy lại thoải mái). Chia vai: giongke ~0, soi thấp (−2 nền, câu mỉa −4…−7) và chậm, heoca cao (+2 nền, hét +5…+8) và nhanh, heohai/heout cao nhẹ.

## 6. Xuất & kiểm

- Xuất 1080p chậm (~6 s/giây phim). Dùng `xuat-doan.sh` để bị ngắt không mất hết. Đã từng bị dừng giữa chừng khi tôi ngắt lệnh (file dừng ở bội 8 MiB, không có `AUTOTEST OK`): xuất lại.
- Sau khi xuất: `ffmpeg -i file` (imageio-ffmpeg trong `.venv-tts`) kiểm thời lượng 1920×1080/30 fps/AAC.

## 7. Bài học (tránh lặp lại)

- Tư thế `pose` phải tự tắt khi đổi cảnh (đã sửa trong `screenplay.js`).
- Phụ đề cả câu dài che nhân vật → kiểu `tun` chia cụm ~7 chữ.
- Nhân vật ở `x` quá sát mép bị cắt; ba nhân vật cần cách nhau; camera `close` trên sprite nền thấp cắt đầu (xem `zoomK`, `camK`).
- `shadowBlur` mỗi sprite làm xuất chậm — đã bỏ.
- Khi viết lời: câu dài ≥ 8 giây giọng đọc nên chẻ nhỏ để có thể đổi hình; thoại nhân vật cộc, dồn.
- Prompt ảnh: 2 seed rồi chọn; phông phải "no characters"; ảnh sửa theo ref giữ nhân vật nhất quán hơn tạo từ chữ.

## 8. Việc còn lại / hướng cải tiến

1. Tập 1: xem lại bản xuất, ghi các câu đọc dở / cảnh chưa khớp để sửa. (Đang xuất `output/tap-1-1080p.mp4`.)
2. **Tập 2 "Khăn Đỏ làm shipper"** viết lại theo quy trình này (cần: Khăn Đỏ (nhân vật mới), Sói, bà ngoại, xe máy giao hàng, điện thoại đánh giá sao…). Tập 3 Thỏ và Rùa livestream. Xem `SERIES-CO-TICH.md`.
3. Gom dữ liệu giọng mỗi ngày → LoRA v2/v3; có thể đăng ký Windows Task Scheduler chạy `gom-giong-ngay.ps1` lúc 15:05 (chưa làm, cần người dùng đồng ý).
4. Nâng độ phân giải ảnh nhân vật (hiện ~400 px/nhân vật, phóng ×1.4: hơi mềm) — tạo lớn hơn hoặc dùng upscaler trên Kaggle.
5. Chuyển động nhẹ thêm: mây trôi, rèm/cỏ đung đưa bằng vùng `sway` (đã có cho đuôi sói trong `tranh.json` → `chars.<vai>.sway`).
6. Đoạn mở đầu `thu-4` (87 s, giọng Gemini 3.1) và tập 1 dùng giọng khác nhau; tập 1 là bản chính.

## 9. Lịch sử ngắn (28/11)

- Người dùng chê tập 1–2 cũ (3D): hình không khớp lời, biểu cảm chưa lố, lời kể bình thường → phân tích video mẫu (`tham-khao/mau-khan-do/`) → quy tắc `CACH-VIET-HAI.md` mục G.
- Thử nghiệm puppet 2D bằng canvas (`episodes/thu-2d`): bị chê xấu → bỏ.
- Đổi sang tranh AI (FLUX trên Kaggle) + dựng bằng code: `episodes/thu-3`, `thu-4` (mở đầu hài thô), rồi `tap-1`.
- LoRA giọng: POC 42 clip OK; đọc cả tập 1 bằng LoRA trên Kaggle.
