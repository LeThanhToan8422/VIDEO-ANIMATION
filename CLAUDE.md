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
5. Tối đa 2 phiên GPU cùng lúc: dùng slug khác nhau (`toon-tranh-op2`, `toon-tranh-canh`, `toon-tranh-cb`, …) cho job chạy song song. Nếu cả hai slot bận, vẫn đẩy lại như trên.

Chi tiết và lý do: `QUY-TRINH-LAM-TAP.md` mục 1b.

## 2. LÀM NHÂN VẬT (quy trình đã được người dùng duyệt 30/11 — mẫu: cao bồi `episodes/cb2`)
Chi tiết đầy đủ + lệnh: `HUONG-LAM-NHAN-VAT.md`. Tóm tắt bắt buộc:

**Phong cách chuẩn (người dùng quy định):** đầu to, mắt tròn lớn chấm đen, viền đen đều dày, màu phẳng + đổ bóng nhẹ, thân nhỏ NHIỀU chi tiết trang phục; tay chân = dây cao su đen mảnh vẽ bằng code, bàn tay = chấm tròn đen to, chân kết thúc giày/bốt đen. Sự phong phú nằm ở nón/tóc, mặt, trang phục, vật mang theo — KHÔNG ở tay chân. Ảnh mẫu người dùng là CHUẨN: bảng Luffy/Zoro/Sanji `episodes/op2/ref-sheet.png`, ảnh Coffin, video `tham-khao/film-kite`. KHÔNG áp khuôn "thân đậu" cho nhân vật cần trang phục chi tiết (đã bị chê "xấu, đơn giản"). Luôn giữ ảnh mẫu người dùng gửi trong repo, đừng xoá khi dọn dự án.

**Quy trình (không bỏ bước):**
1. **Hồ sơ nhân vật** (`episodes/<nv>/HO-SO-NHAN-VAT.md`): tính cách, dáng/tỉ lệ, 3 chi tiết đặc trưng, bảng màu 3–5 màu, chất liệu, vật mang theo, tật biểu cảm.
2. **3 hướng thiết kế khác nhau × 3 hạt** (FLUX text→ảnh, KHÔNG tham chiếu để giữ sáng tạo; mẫu `tools/rig2/cb2-prompts.py`) → ghép bảng ý tưởng.
3. **Phê bình độc lập** bằng Agent riêng (không đưa kết luận của mình): chấm 1–10 theo nhận diện khi thu nhỏ, số/chất lượng chi tiết, cá tính, đồng bộ nét với mẫu, tiềm năng hài, dễ animate; kèm 6 điểm cải thiện. **Người dùng duyệt hướng ở bước này, rồi mới làm tiếp** (sửa lúc này rẻ nhất).
4. **Vòng thêm chi tiết**: FLUX SỬA ảnh theo tham chiếu (`ref`) theo các điểm phê bình (`cb2-chi-tiet.py`). FLUX hay không theo đúng yêu cầu số lượng/kích thước (nón to hơn, bỏ tay…) → sửa bằng tách lớp + code, đừng ép prompt nhiều lần.
5. **Tách lớp**: thân KHÔNG nón/không tay/không chân + nón RỜI (`cb2-tach-non.py`); mỏm tay còn sót xoá bằng code (`cb2-ghep.py`); nón phóng ~1.4× và lắc theo chuyển động.
6. **Biểu cảm**: FLUX sửa chỉ khuôn mặt (7 cảm xúc × miệng ngậm/mở, `cb2-mat.py`), ghép RIÊNG vùng mặt lên thân gốc bằng mặt nạ khác biệt (`doi-mat.py`/`cb2-doi-mat.py`) để thân không xê dịch. Mỗi cảm xúc có dáng bộ riêng.
7. **Góc nhìn**: thân NGHIÊNG (mặt hướng phải, lật cho hướng trái) và TỪ SAU + nón các góc (`cb2-goc.py`). Đi ngang → thân nghiêng; đi vào xa → thân từ sau nhỏ dần; tiến lại gần → chính diện. Không để nhân vật luôn quay mặt vào màn hình.
8. **Dựng** bằng `tools/rig2/day-cao-su.py` (`Char`: `fit_anchors` neo vai/hông theo bề rộng THẬT của thân — nếu không tay sẽ lơ lửng ngoài thân; `hand_dot`, `shoe`/`boot`, `limb_w`, `behind`) + `di-bo.py`/`cb2-di.py` (đi bộ), `fx.py` (hiệu ứng chiêu thức), `cb2-dung.py` (cảm xúc). Kiểm bằng bảng khung hình + GIF; bước tách nền xanh dùng `tools/cat_don.py` (`key`), nhân vật/vật màu xanh lá phải dùng `lo=110..150, hi=50..60`.

**Cạm bẫy đã gặp:** (a) bỏ qua ghi chú về mẫu chuẩn rồi làm thân đậu cho Luffy/Zoro/Sanji; (b) neo vai theo khung ảnh thay vì thân thật; (c) FLUX vẫn vẽ dây đạn/mỏm tay dù đã yêu cầu bỏ; (d) tóc/áo xanh lá bị tách nền nhầm.

## 3. Trung thực khi báo cáo
Chưa xem được video chuyển động (chỉ xem ảnh chụp khung) — nói rõ điều này; ước lượng phần trăm phải kèm lý do, không phóng đại.

## 4. QUY TẮC DỰNG CẢNH & NHÂN VẬT (rút từ bài so sánh film-submarine, người dùng xác nhận 30/11 — kiểm trước khi giao BẤT KỲ video nào)
Cách đo: ghép bảng so sánh bản gốc (hàng trên) với bản mình (hàng dưới) cùng thời điểm (`output/rig2/sub/so-sanh.jpg`), rồi tự soát 5 điểm sau. Mỗi điểm có công cụ sẵn.

1. **Cỡ cảnh và dàn dựng (quan trọng nhất).** Dùng cảnh TRUNG và RỘNG: thấy cả thân và chân, người NHỎ trong không gian LỚN. Không dùng toàn đặc tả đầu cắt hết thân; đặc tả chỉ chen vào ở khoảnh khắc cảm xúc. Dàn cảnh phải có logic không gian (không xếp chồng hai nhân vật lên nhau). Đặt nhân vật theo VỊ TRÍ + ĐƯỜNG KÍNH ĐẦU đo từ ảnh gốc (`sub-dung.py`: `A(name, hx, hy, hd)`), không đoán cỡ.
2. **Chiều sâu ảnh (tiêu cự nông).** Vật gần máy NHÒE (cột, ống, lan can tiền cảnh), nền xa nhòe, nhân vật NÉT. Dùng bản đồ độ sâu cho cả nhòe nét (`stage.dof`), thị sai và che khuất (`stage.Plate`). Hạt nhiễu phim nhẹ (≤2), không để ảnh "bẩn"; không bloom làm cháy đầu nhân vật (chỉ bloom lên phông).
3. **Nhân vật phải ăn ánh sáng của cảnh.** Đầu cầu có KHỐI: nửa sáng nửa tối theo hướng đèn của cảnh, ánh viền, bóng đổ dưới chân (`sub-dung.shade`, hướng sáng theo từng cảnh; đổi màu ánh sáng theo cảnh). Không chỉ nhuộm màu phẳng.
4. **Mặt tinh và có cảm xúc.** Mắt có lòng trắng, đồng tử, điểm sáng, mí mắt (chớp, buồn ngủ, giận cắt mí); lông mày theo cảm xúc; nhe răng/nghiến răng khi giận, nước mắt khi buồn, mồ hôi khi sợ; KÍNH phải có mắt thật bên trong; hướng nhìn thay đổi; quay mặt (`face.draw(turn=…)`). Cấm: mắt chấm nhỏ nhìn một hướng, mặt trơ.
5. **Diễn xuất và chuyển động.** Luôn có chuyển động nền (thở, đung đưa, liếc mắt, quay đầu: `Cast.idle`) cộng cử chỉ phụ theo lời (tay đưa ra, ngoái đầu, chuyển trọng tâm, phản ứng cơ thể). Không để nhân vật đứng đơ chỉ vì không có hành động chính.
6. **Khẩu hình.** Khi nhân vật NÓI: miệng đổi hình theo âm (`tools/rig2/viseme.py` → `face.draw(mouth=(shape, open))`), không dùng nhún theo độ to. Khi chỉ có người dẫn: nhân vật chỉ biểu cảm.
7. **Hoàn thiện.** Chữ phụ đề đủ lớn (≈47px trên khung 540 rộng, đặt ≈ 69% chiều cao); xuất 1080×1920 với CRF ≈ 21; so sánh từng cảnh với bản gốc trước khi báo "xong"; ước lượng % phải dựa trên bảng so sánh và nêu rõ chỗ còn thiếu (xem mục 3).
8. **Nhân vật PHẢI bám ảnh/video gốc (bài học 30/11: có gốc mà vẫn thiết kế khác xa → bị chê).** Khi có ảnh/video gốc: (a) cắt nhân vật từ chính khung gốc làm ảnh tham chiếu cho FLUX (`sub-nv2-prompts.py`, `ref` = crop gốc ×2), KHÔNG tự vẽ theo mô tả chữ; (b) ĐO tỉ lệ trước khi dựng: đường kính đầu D, độ rộng/dài thân, dài chân, dài tay, độ dày nét — bản gốc film-submarine: đầu cầu + thân viên thuốc CAO HẸP liền đầu (rộng ≈ đầu, dài ≈ 1,5–2 D, không vai/tay áo/bàn tay, chi tiết áo in phẳng), chân dài ≈ 2,9 D, tay ≈ 1,6 D, nét ≈ 0,05 D, tổng ≈ 6 lần đầu; (c) ghép bảng so sánh từng nhân vật (gốc vs mình, cùng cỡ đầu) và sửa tới khi tỉ lệ khớp; (d) nhân vật phải CÂN ĐỐI với bối cảnh: người nhỏ so với không gian, không to lấn cảnh. Thân "búp bê lùn" (rộng, ngắn, có vai) là SAI.

## 5. HƯỚNG HIỆN TẠI = 3D THẬT BẰNG BLENDER (chốt 30/11/2026)
Người dùng đã chốt bỏ hướng 2D (ảnh FLUX + độ sâu giả) để làm 3D thật. **Đọc `HUONG-3D-BLENDER.md` đầu tiên** (môi trường, code đã có, việc cần sửa, kế hoạch từng bước). Mục tiêu: dựng lại `tham-khao/film-submarine/video.mp4` bằng 3D cho thật giống bản gốc; khi người dùng chấp nhận mới làm lại video cao bồi bằng 3D rồi series. Blender portable ở `.tools/blender-4.2.3-windows-x64/blender.exe`, thư viện `tools/blender/sbl.py`. Các quy tắc mục 1–4 vẫn áp dụng.

## 6. SỔ KINH NGHIỆM — GHI SAU MỖI PHẦN HOÀN THIỆN (người dùng yêu cầu 30/11)
Đọc `KINH-NGHIEM-LAM-VIDEO.md` trước khi làm video mới. Mỗi khi xong một phần (nhân vật, mặt, phông, cảnh, render…), THÊM ngay vào sổ: lỗi → nguyên nhân → cách làm đúng (mục E nhật ký + bảng liên quan) và cập nhật mục F (việc còn tồn). Không đợi cuối dự án.
