# Quy tắc làm việc trong dự án (luôn tuân theo)

## 1. KAGGLE: job QUEUED thì HUỶ và ĐẨY LẠI ngay — không chờ hàng đợi
Người dùng đã nhắc nhiều lần (30/11). Không được để job xếp hàng chờ.

Cách làm bắt buộc mỗi lần đưa job lên Kaggle (FLUX, giọng):
1. Đẩy job: `TRANH_SLUG=<slug> python tools/tranh-kaggle.py push <thư mục có prompts.json>`.
2. **Ngay sau đó** chạy script xếp hàng bằng Bash `run_in_background: true`:
   `bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel`
   (hoặc `TRANH_SLUG=<slug> python tools/tranh-kaggle.py retry <thư mục> [số lần] [giây chờ]`).
   Script tự: xem trạng thái → nếu QUEUED thì `kaggle kernels delete` rồi `push` lại → lặp tới khi **RUNNING**.
3. Kiểm tra file output của script có dòng `lần N: ...` và cuối cùng `ĐANG CHẠY`. KHÔNG dùng `nohup … &` (tiến trình chết ngay, job vẫn QUEUED — đã từng xảy ra).
4. Chỉ sau khi RUNNING mới dựng Monitor chờ `COMPLETE`/`ERROR`, rồi `TRANH_SLUG=<slug> python tools/tranh-kaggle.py pull <thư mục>`.
5. Tối đa 2 phiên GPU cùng lúc: dùng slug khác nhau (`toon-tranh-cb`, `toon-tranh-ref`, …) cho job chạy song song. Nếu cả hai slot bận, vẫn đẩy lại như trên.

6. **Render cả tập theo lô (`tools/tc/kaggle-ep.py`):** mỗi lô kéo về phải KIỂM TRA trước khi đẩy lô mới: `KET-QUA.txt` mọi shot OK, xem vài khung mỗi shot (bảng chữ chồng/che/cắt, chân bị cắt, mặt hỏng). Shot lỗi: đổi tên `frames-<shot>` thành `frames-<shot>-loi`, sửa mã cảnh nếu cần, rồi đưa vào lô mới (`plan` tự thêm shot chưa có). Dùng `KE_SKIP` cho shot đang chạy ở phiên kia.

Chi tiết và lý do: `QUY-TRINH-LAM-TAP.md` mục 1b.

## 2. DỰ ÁN HIỆN TẠI: WEIRD TOWN (Thị trấn kỳ quái) — nhân vật 3D Blender có xương
Kênh hài với 4 nhân vật chính: **BOB** (cảnh sát hậu đậu), **SHADOW** (tên trộm), **MR. GRUMPY** (chủ tiệm), **BEEP** (robot). Đọc theo thứ tự: `WEIRD-TOWN.md` (hồ sơ nhân vật, tính cách, giọng, quan hệ) → `HUONG-3D-BLENDER.md` (môi trường, mã, lệnh, trạng thái) → `HUONG-LAM-NHAN-VAT.md` (quy trình bám mẫu).
**Đã xoá 1/12/2026:** mọi dự án trước (film-submarine 2D và 3D "sub3d", cao bồi, kite, op/op2, coffin, cảnh quán), `tools/rig2/*` (trừ `face.py`), ảnh/video tham chiếu film-submarine (`tham-khao/`, `episodes/sub/`).
**Ảnh mẫu của người dùng (KHÔNG xoá):** `episodes/weird-town/ref/` — 4 bảng nhân vật (`bob-sheet.png`, `shadow-sheet.png`, `grumpy-sheet.png`, `beep-sheet.png`: ảnh lớn tư thế "hero" + 7 góc + biểu cảm + tư thế) và `turnaround-sheet.png` (bảng 7 góc + 6 biểu cảm của cả bốn). Hai tư thế trong mẫu có TỈ LỆ KHÁC NHAU (ảnh lớn chân dài ≈ 2,6 đầu; bảng góc nhìn đầu to chân ngắn ≈ 2,35 đầu) — rig dùng bảng góc nhìn (`POSE = "turn"`).
**Phong cách (người dùng quy định):** đất sét 3D mềm; đầu cầu/hộp to có viền đen dày; thân nhỏ nhiều chi tiết trang phục; tay chân dây đen dày (≈ .12 D tay, .10 D chân), nắm tay và giày to; phong phú nằm ở nón/tóc, mặt, trang phục, vật mang theo.
**Nguyên tắc thiết kế (đã chốt):**
- **KHÔNG dùng ảnh nhân vật toàn thân liền khối từ FLUX** — không rig được (người dùng bác 1/12). Nhân vật là các bộ phận rời trong Blender (`tools/blender/wt_chars.py`).
- Người dùng cung cấp mẫu → bám mẫu ĐẾN TỪNG CHI TIẾT (mục 4 điểm 8). Không đoán bằng mắt.
- Sau mỗi lần đổi chất liệu/ánh sáng phải xem lại viền đen quanh đầu và tỉ lệ ở ảnh (đã có lỗi mất viền Grumpy).

## 3. Trung thực khi báo cáo
Chưa xem được video chuyển động (chỉ xem ảnh chụp khung) và chưa nghe được âm thanh — nói rõ điều này. Ước lượng phần trăm phải kèm lý do, không phóng đại. Khi kiểm giọng: chỉ có bản chép chữ của Gemini, không phải nghe bằng tai.

## 4. QUY TẮC DỰNG CẢNH & NHÂN VẬT (người dùng xác nhận 30/11 — kiểm trước khi giao BẤT KỲ video nào)
1. **Cỡ cảnh và dàn dựng.** Dùng cảnh TRUNG và RỘNG: thấy cả thân và chân, người NHỎ trong không gian LỚN. Đặc tả chỉ chen vào ở khoảnh khắc cảm xúc. Dàn cảnh có logic không gian (không xếp chồng nhân vật). Đặt nhân vật theo kích thước đo, không đoán.
2. **Chiều sâu ảnh (tiêu cự nông).** Vật gần máy NHÒE, nền xa nhòe, nhân vật NÉT. Hạt nhiễu phim nhẹ; không bloom làm cháy đầu nhân vật.
3. **Nhân vật phải ăn ánh sáng của cảnh**: có khối, nửa sáng nửa tối, ánh viền, bóng đổ dưới chân (Cycles: `WT_CYC=1`, sàn bắt bóng).
4. **Mặt tinh và có cảm xúc**: mỗi nhân vật có đủ 6 biểu cảm riêng theo mẫu (xem `wt_faces.py`, 15 tên × 2 bố cục); hướng nhìn thay đổi. Cấm mặt trơ.
5. **Diễn xuất và chuyển động**: luôn có chuyển động nền (idle: thở, gật đầu, tay ra hiệu, dồn trọng tâm) cộng cử chỉ theo lời. Không để nhân vật đứng đơ.
6. **Khẩu hình**: khi nhân vật NÓI, miệng đổi theo âm: `tools/wt-lipsync-chu.py` (khớp theo CHỮ, cần văn bản thoại) hoặc `tools/wt-lipsync.py` (theo âm thanh, không cần chữ). 8 viseme: MBP/AI/E/O/U/FV/L/REST.
7a. **CHUẨN RENDER CHO MỌI VIDEO (người dùng chốt 2/12 — áp dụng cho tất cả video sau):** (1) độ phân giải TỐT NHẤT = 1920×1080, 24 mẫu trở lên, CRF ≈ 18, không bao giờ render nháp thấp; (2) camera MƯỢT: nội suy Bézier (`ease()`), shot có máy chạy render đủ 24 fps, không nhân đôi khung; (3) giọng TIẾNG VIỆT (người xem chính là người Việt; lấy từ cột phụ đề VI của dialogue sheet); (4) mục tiêu: mỗi đoạn chỉ render MỘT lần — kiểm giọng (bản chép), khẩu hình, camera, cử chỉ trên vài khung mẫu TRƯỚC khi render đầy đủ; (5) job Kaggle phải có giới hạn giờ (kernel tự dừng sau 90 phút) và đo thời gian khung trước, vì từng có job kẹt 12 giờ ăn hết hạn mức 30 giờ/tuần.
7a-bis. **DUNG LƯỢNG Ổ ĐĨA KHI RENDER (người dùng yêu cầu ghi lại 6/12):** TRƯỚC khi render hàng loạt: (1) `df -h /d` và ước dung lượng = số khung × cỡ khung; (2) KHÔNG ghi chuỗi PNG cho video dài — PNG 1080×1920 ≈ 1,9 MB/khung, tập 12 phút (≈ 16.800 khung) ≈ 32 GB, đã làm đầy ổ D: giữa chừng (shot hỏng, mất ~25 phút). Cách đúng: Blender ghi THẲNG H.264 (`image_settings.file_format="FFMPEG"`, `ffmpeg.codec="H264"`, `constant_rate_factor="PERC_LOSSLESS"`; mã mẫu `video_render()` trong `tools/blender/tc_core.py`) → mỗi shot vài–chục MB; (3) PNG chỉ cho ảnh thử vài khung; (4) chạy theo shot, mỗi shot xong thì kiểm tra kích thước/số khung, shot nào đã ĐỦ thì giữ, dọn khung dở; (5) log bị "No space left on device" nghĩa là shot đó hỏng dù script báo "xong" — phải đếm khung so với kỳ vọng.
7b. **KHUNG DỌC 9:16 CHO TIKTOK/SHORTS (người dùng chốt 2/12):** nội dung và thời lượng tập GIỮ NGUYÊN, chỉ đổi khung hình sang 1080×1920 (`WT_RES=1080x1920`). Vẫn áp dụng đủ 7a (24 mẫu, CRF ≈ 18, camera Bézier 24 fps, giọng Việt, render một lần); 1080×1920 có cùng số điểm ảnh với 1920×1080 nên thời gian mỗi khung tương đương. `sbl.camera` tự giữ góc nhìn DỌC như khung ngang khi khung dọc (nhân vật cùng cỡ, hai bên bị cắt) — mỗi shot phải xem lại bố cục ở khung dọc (nền thừa, nhân vật nhỏ, phụ đề không đè mặt).
7b-ter. **KHÔNG RENDER NGANG (người dùng chốt 7/12 chiều):** kênh SAU ĐỒNG TIỀN chỉ render và đăng bản DỌC 1080×1920 (kể cả YouTube). Không lên kế hoạch/chạy render ngang cho các tập mới trừ khi người dùng yêu cầu lại. Mục 7b-bis bên dưới chỉ dùng khi phải làm khung ngang.
7b-bis. **KHUNG NGANG vs DỌC (bài học 7/12, ngang ep01 render sai ~8 giờ):** camera `tc_core.cam()` đặt theo bề NGANG nhìn thấy W (thiết kế cho khung dọc). Khung ngang 16:9 PHẢI nhân W ×2 (mặc định đã có trong `cam()`, biến `TC_WSCALE`), nếu không hình zoom gần ~3 lần và cắt chân. Trước khi render hàng loạt một khung hình/tỉ lệ mới: render ẢNH THỬ vài shot (cả cảnh có bảng chữ), xem người, chân, mép bối cảnh rồi mới chạy cả tập. Chi tiết: `KINH-NGHIEM-LAM-VIDEO.md`.
7-pre. **KHÔNG PHỤ ĐỀ (người dùng chốt 6/12, áp dụng mọi video khung dọc về sau):** màn hình điện thoại đã nhỏ, phụ đề che nhân vật và chữ trong cảnh. Không đốt phụ đề vào video (`tools/tc/encode.py` chỉ thêm khi gọi `--subs`); thông tin cần đọc phải nằm trong cảnh (bảng/chữ trên nền, vùng chữ phía trên nhân vật). Điều khoản "phụ đề đủ lớn" ở mục 7 chỉ áp dụng khi người dùng yêu cầu phụ đề.
7. **Hoàn thiện**: phụ đề đủ lớn (≈ 47 px trên khung 540 rộng, ≈ 69% chiều cao); xuất 1080×1920 CRF ≈ 21; so sánh với mẫu trước khi báo "xong"; ước lượng % phải dựa trên bảng so sánh và nêu rõ chỗ còn thiếu.
8. **Nhân vật PHẢI bám mẫu của người dùng (bài học 30/11 và 1/12):** (a) ĐO mẫu trước khi dựng: phóng to crop nhân vật, kẻ lưới đỏ, đọc toạ độ từng bộ phận (đầu D, thân, chân, tay, mắt/mày/miệng, phụ kiện) rồi đổi ra mét (`Ch`/`Rig` trong `wt_chars.py`); (b) ghép bảng so sánh cạnh nhau (`wt_compare.py`, `wt_turn_cmp.py`) và sửa tới khi khớp; (c) mặt trong mẫu thường LỆCH khỏi tâm đầu ở tư thế "hero" — bắt chước, không đối xứng hoá; tư thế đứng chuẩn dùng mặt cân giữa; (d) nhân vật cân đối với bối cảnh.

## 5. HƯỚNG HIỆN TẠI = 3D THẬT BẰNG BLENDER (chốt 30/11/2026), dự án WEIRD TOWN (1/12/2026)
Blender 4.2.3 portable ở `.tools/blender-4.2.3-windows-x64/blender.exe`. Thư viện chung `tools/blender/sbl.py`; nhân vật `wt_chars.py` + mặt `wt_faces.py` + xương `wt_rig.py` + hoạt ảnh `wt_run.py`/`wt_walk.py`/`wt_idle.py` + tư thế `wt_pose.py` + khẩu hình `wt_lipsync.py` (Blender) và `tools/wt-lipsync*.py` (phân tích giọng) + giọng `tools/wt-giong.py`. Đường dẫn ra của Blender phải TUYỆT ĐỐI (`D:/...`). Chi tiết lệnh và trạng thái: `HUONG-3D-BLENDER.md`.
Giọng: một giọng kênh "bản 3" (Gemini Fenrir hyper-dynamic, ×1.12, +2 nửa cung) cho mọi vai, phân biệt bằng cao độ; mỗi câu một lượt gọi; Gemini 3.8 hết lượt thì dùng model dự phòng CÙNG họ Gemini (một engine cho cả video). Không bao giờ dùng Edge TTS.

## 5b. NODE: dự án này dùng Node 24.15.0 (người dùng nhắc 2/12)
Mọi lệnh cần Node (node, npm, npx, công cụ JS) phải chạy với **Node 24.15.0**: chạy `nvm use 24.15.0` trước, kiểm `node -v` ra `v24.15.0` (chưa có thì `nvm install 24.15.0`). Người dùng hay đổi phiên bản Node bằng nvm cho dự án khác nên không được tin vào Node đang active.

## 5c. KÊNH HIỆN TẠI: SAU ĐỒNG TIỀN (người dùng chốt 7/12/2026)
Nhánh master làm video cho kênh tài chính **SAU ĐỒNG TIỀN** (tập EP01 xong). Bản đồ thư mục, quy trình và thành phẩm đăng (YouTube ngang, Facebook dọc, video ngắn TikTok/Shorts/Reels): `SAU-DONG-TIEN.md`. Công cụ ở `tools/tc/`, thành phẩm ở `publish/`. Mọi video dọc KHÔNG phụ đề; giọng Hải Đăng cho mọi lời, kể cả intro/outro.
**KỊCH BẢN (bài học 7/12: ep01 thiếu PHẦN 8 – CTA mà không ai biết tới khi xem lại):** (1) người dùng đưa kịch bản → lưu NGUYÊN VĂN, đủ mọi phần (mở, thân, kết, CTA), vào `episodes/tai-chinh/<tập>/kich-ban.md` TRƯỚC KHI tách câu; (2) tách lời đọc từ file đó, KHÔNG tách từ trí nhớ hay bản tóm tắt; (3) trước khi sinh giọng và trước khi render chạy `python tools/tc/kiem-kich-ban.py <tập>` — phải báo OK (mọi phần đều có trong lời đọc); (4) giao video: báo rõ video gồm những phần nào so với kịch bản gốc.

## 6. SỔ KINH NGHIỆM — GHI SAU MỖI PHẦN HOÀN THIỆN (người dùng yêu cầu 30/11)
Đọc `KINH-NGHIEM-LAM-VIDEO.md` trước khi làm phần mới. Mỗi khi xong một phần (nhân vật, mặt, rig, hoạt ảnh, giọng, render…), THÊM ngay vào sổ: lỗi → nguyên nhân → cách làm đúng (mục E nhật ký) và cập nhật mục F (việc còn tồn). Không đợi cuối dự án.
