# Quy tắc làm việc trong dự án (luôn tuân theo)

## 1. KAGGLE: job QUEUED thì HUỶ và ĐẨY LẠI ngay — không chờ hàng đợi
Người dùng đã nhắc nhiều lần (30/11). Không được để job xếp hàng chờ.

Cách làm bắt buộc mỗi lần đưa job lên Kaggle (FLUX, giọng, LoRA):
1. Đẩy job: `TRANH_SLUG=<slug> python tools/tranh-kaggle.py push <thư mục có prompts.json>`.
2. **Ngay sau đó** chạy script xếp hàng bằng Bash `run_in_background: true`:
   `bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel`
   (hoặc `TRANH_SLUG=<slug> python tools/tranh-kaggle.py retry <thư mục> [số lần] [giây chờ]`).
   Script tự: xem trạng thái → nếu QUEUED thì `kaggle kernels delete` rồi `push` lại → lặp tới khi **RUNNING**.
3. Kiểm tra file output của script có dòng `lần N: ...` và cuối cùng `ĐANG CHẠY`. KHÔNG dùng `nohup … &` (tiến trình chết ngay, job vẫn QUEUED — đã từng xảy ra).
4. Chỉ sau khi RUNNING mới dựng Monitor chờ `COMPLETE`/`ERROR`, rồi `TRANH_SLUG=<slug> python tools/tranh-kaggle.py pull <thư mục>`.
5. Tối đa 2 phiên GPU cùng lúc: dùng slug khác nhau (`toon-tranh-cb`, `toon-tranh-ref`, …) cho job chạy song song. Nếu cả hai slot bận, vẫn đẩy lại như trên.

Chi tiết và lý do: `QUY-TRINH-LAM-TAP.md` mục 1b.

## 2. NHÂN VẬT (2D đã bỏ; dọn dự án 1/12/2026)
Các dự án 2D (cao bồi, kite, op/op2, coffin, cảnh quán, film-submarine 2D) và công cụ `tools/rig2/*` (trừ `face.py`) ĐÃ XOÁ. Chỉ còn bản 3D film-submarine. Quy trình nhân vật hiện hành: `HUONG-LAM-NHAN-VAT.md` (tóm tắt) và `HUONG-3D-BLENDER.md` (chi tiết).
**Phong cách người dùng quy định (vẫn đúng):** đầu to, mắt tròn lớn, viền đen đều dày, màu phẳng + đổ bóng nhẹ, thân nhỏ nhiều chi tiết trang phục, tay chân = dây đen mảnh, chân kết thúc giày/bốt. Phong phú nằm ở nón/tóc, mặt, trang phục, vật mang theo — không ở tay chân.
**Ảnh mẫu còn lại trong repo:** crop nhân vật gốc `episodes/sub/ref/*.png` và video `tham-khao/film-submarine`. Các ảnh mẫu cũ (bảng Luffy/Zoro/Sanji, Coffin, film-kite) đã bị xoá khi dọn dự án. Đừng xoá `episodes/sub/ref` và `tham-khao/film-submarine`.
**Nguyên tắc thiết kế:** hồ sơ nhân vật → thử nhiều hướng → phê bình độc lập bằng Agent riêng → người dùng duyệt hướng TRƯỚC khi làm tiếp → thêm chi tiết → biểu cảm → các góc nhìn. FLUX hay không theo yêu cầu số lượng/kích thước → sửa bằng code, đừng ép prompt nhiều lần. Nhân vật/vật màu xanh lá dễ bị tách nền xanh nhầm (`tools/cat_don.py`, `lo=110..150, hi=50..60`).

## 3. Trung thực khi báo cáo
Chưa xem được video chuyển động (chỉ xem ảnh chụp khung) — nói rõ điều này; ước lượng phần trăm phải kèm lý do, không phóng đại.

## 4. QUY TẮC DỰNG CẢNH & NHÂN VẬT (rút từ bài so sánh film-submarine, người dùng xác nhận 30/11 — kiểm trước khi giao BẤT KỲ video nào)
Cách đo: ghép bảng so sánh bản gốc (hàng trên) với bản mình (hàng dưới) cùng thời điểm (`tools/blender/so_canh.py` → ảnh trong `output/rig2/sub3d/`), rồi tự soát 5 điểm sau. Mỗi điểm có công cụ sẵn.

1. **Cỡ cảnh và dàn dựng (quan trọng nhất).** Dùng cảnh TRUNG và RỘNG: thấy cả thân và chân, người NHỎ trong không gian LỚN. Không dùng toàn đặc tả đầu cắt hết thân; đặc tả chỉ chen vào ở khoảnh khắc cảm xúc. Dàn cảnh phải có logic không gian (không xếp chồng hai nhân vật lên nhau). Đặt nhân vật theo VỊ TRÍ + ĐƯỜNG KÍNH ĐẦU đo từ ảnh gốc (`sub-dung.py`: `A(name, hx, hy, hd)`), không đoán cỡ.
2. **Chiều sâu ảnh (tiêu cự nông).** Vật gần máy NHÒE (cột, ống, lan can tiền cảnh), nền xa nhòe, nhân vật NÉT. Dùng bản đồ độ sâu cho cả nhòe nét (`stage.dof`), thị sai và che khuất (`stage.Plate`). Hạt nhiễu phim nhẹ (≤2), không để ảnh "bẩn"; không bloom làm cháy đầu nhân vật (chỉ bloom lên phông).
3. **Nhân vật phải ăn ánh sáng của cảnh.** Đầu cầu có KHỐI: nửa sáng nửa tối theo hướng đèn của cảnh, ánh viền, bóng đổ dưới chân (`sub-dung.shade`, hướng sáng theo từng cảnh; đổi màu ánh sáng theo cảnh). Không chỉ nhuộm màu phẳng.
4. **Mặt tinh và có cảm xúc.** Mắt có lòng trắng, đồng tử, điểm sáng, mí mắt (chớp, buồn ngủ, giận cắt mí); lông mày theo cảm xúc; nhe răng/nghiến răng khi giận, nước mắt khi buồn, mồ hôi khi sợ; KÍNH phải có mắt thật bên trong; hướng nhìn thay đổi; quay mặt (`face.draw(turn=…)`). Cấm: mắt chấm nhỏ nhìn một hướng, mặt trơ.
5. **Diễn xuất và chuyển động.** Luôn có chuyển động nền (thở, đung đưa, liếc mắt, quay đầu: `Cast.idle`) cộng cử chỉ phụ theo lời (tay đưa ra, ngoái đầu, chuyển trọng tâm, phản ứng cơ thể). Không để nhân vật đứng đơ chỉ vì không có hành động chính.
6. **Khẩu hình.** Khi nhân vật NÓI: miệng đổi hình theo âm (`tools/rig2/face.py`, `face.draw(mouth=(shape, open))`; `viseme.py` đã xoá, cần thì viết lại), không dùng nhún theo độ to. Khi chỉ có người dẫn: nhân vật chỉ biểu cảm.
7. **Hoàn thiện.** Chữ phụ đề đủ lớn (≈47px trên khung 540 rộng, đặt ≈ 69% chiều cao); xuất 1080×1920 với CRF ≈ 21; so sánh từng cảnh với bản gốc trước khi báo "xong"; ước lượng % phải dựa trên bảng so sánh và nêu rõ chỗ còn thiếu (xem mục 3).
8. **Nhân vật PHẢI bám ảnh/video gốc (bài học 30/11: có gốc mà vẫn thiết kế khác xa → bị chê).** Khi có ảnh/video gốc: (a) cắt nhân vật từ chính khung gốc làm ảnh tham chiếu cho FLUX (`sub-nv2-prompts.py`, `ref` = crop gốc ×2), KHÔNG tự vẽ theo mô tả chữ; (b) ĐO tỉ lệ trước khi dựng: đường kính đầu D, độ rộng/dài thân, dài chân, dài tay, độ dày nét — bản gốc film-submarine: đầu cầu + thân viên thuốc CAO HẸP liền đầu (rộng ≈ đầu, dài ≈ 1,5–2 D, không vai/tay áo/bàn tay, chi tiết áo in phẳng), chân dài ≈ 2,9 D, tay ≈ 1,6 D, nét ≈ 0,05 D, tổng ≈ 6 lần đầu; (c) ghép bảng so sánh từng nhân vật (gốc vs mình, cùng cỡ đầu) và sửa tới khi tỉ lệ khớp; (d) nhân vật phải CÂN ĐỐI với bối cảnh: người nhỏ so với không gian, không to lấn cảnh. Thân "búp bê lùn" (rộng, ngắn, có vai) là SAI.

## 5. HƯỚNG HIỆN TẠI = 3D THẬT BẰNG BLENDER (chốt 30/11/2026)
Người dùng đã chốt bỏ hướng 2D (ảnh FLUX + độ sâu giả) để làm 3D thật. **Đọc `HUONG-3D-BLENDER.md` đầu tiên** (môi trường, code đã có, việc cần sửa, kế hoạch từng bước). Mục tiêu: dựng lại `tham-khao/film-submarine/video.mp4` bằng 3D cho thật giống bản gốc; khi người dùng chấp nhận mới tính video mới bằng 3D rồi series (kịch bản + giọng cao bồi cũ đã bị xoá khi dọn dự án). Blender portable ở `.tools/blender-4.2.3-windows-x64/blender.exe`, thư viện `tools/blender/sbl.py`. Các quy tắc mục 1–4 vẫn áp dụng.

## 6. SỔ KINH NGHIỆM — GHI SAU MỖI PHẦN HOÀN THIỆN (người dùng yêu cầu 30/11)
Đọc `KINH-NGHIEM-LAM-VIDEO.md` trước khi làm video mới. Mỗi khi xong một phần (nhân vật, mặt, phông, cảnh, render…), THÊM ngay vào sổ: lỗi → nguyên nhân → cách làm đúng (mục E nhật ký + bảng liên quan) và cập nhật mục F (việc còn tồn). Không đợi cuối dự án.
