# Quy tắc làm việc trong dự án (luôn tuân theo)

## 0. Trạng thái dự án (reset 4/12/2026)
Đã xoá sạch các tập cũ, giọng, tài liệu và bộ nhớ cũ để làm lại hoàn toàn. **Hướng nội dung (người dùng đưa kịch bản 4/12): "What If" hài lãng mạn, kể chuyện, 13–16 phút/tập, tiếng Việt. Tập 1: "What if your crush suddenly moved in with you?" (9 cảnh + outro; nhân vật: Main Character, The Crush, The Bestie, người dẫn chuyện). Giọng (VieNeu v3 Turbo dựng sẵn): người dẫn Hải Đăng, Main Đức Trí, Crush Trúc Ly, Bestie Thùy Dung. Nhân vật chốt ở `nhan-vat-moi/chuan/`.**
**Ảnh tham khảo nhân vật (người dùng chốt 4/12): 6 bảng riêng `nhan-vat-moi/ref-bang-{main,crush,bestie,rival,side,gamer}.png` (mỗi bảng: toàn thân, turnaround, biểu cảm, bảng màu); bảng gộp cũ `ref-bang-nhan-vat-chung.png`** — bảng 6 nhân vật (Main Character = đầu đen nhẵn + hoodie xanh lá + quần đen; The Crush, The Bestie, The Rival, The Side Character, The Gamer Girl) kèm bảng biểu cảm. Dùng làm tham chiếu cho thiết kế (kiểu tóc, màu, phụ kiện, bảng màu, biểu cảm, phong cách sticker viền trắng). **Cập nhật 4/12 (người dùng yêu cầu, từ tập 5): nhân vật nữ vẽ gợi cảm hơn, pha chút 18+ — trang phục thời trang/fan-service (áo crop, váy ngắn, tất cao quá gối, vai trần), luôn là phụ nữ trưởng thành; KHÔNG khoả thân/đồ lót/tư thế tình dục lộ liễu, KHÔNG đồng phục học sinh. Ảnh tham chiếu bản gợi cảm ở `nhan-vat-moi/chuan2/`. Tập 1–4 giữ trang phục cũ (kín đáo).**
Còn lại: `tools/` (mã dùng lại được), `assets/sfx` (SFX CC0, nguồn ở `assets/sfx/NGUON.md`), `episodes/chuyen-toi-ke/brand` (avatar/intro/outro). Không dùng lại tông giọng kênh cũ.

**Giọng (từ tập 5, người dùng yêu cầu): Main dùng giọng người kể chuyện (preset "Hải Đăng") — Main chính là người kể; áp dụng cho mọi video sau.**

## 1. Kaggle: job QUEUED thì HUỶ và ĐẨY LẠI ngay
Không để job xếp hàng chờ. Sau mỗi lần đẩy job, chạy NGAY (Bash `run_in_background: true`):
`bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel`
Script tự xem trạng thái → nếu QUEUED thì `kaggle kernels delete` rồi `push` lại → lặp tới khi RUNNING. Kiểm tra file output có dòng `ĐANG CHẠY`. Không dùng `nohup … &`.
Chỉ sau khi RUNNING mới chờ COMPLETE/ERROR rồi pull. Tối đa 2 phiên GPU cùng lúc (slug khác nhau). Kernel phải có giới hạn giờ tự dừng (≤ 80–90 phút).
Trạng thái Kaggle có thể báo COMPLETE của lần chạy cũ ngay sau khi push — kiểm tra nội dung output đã đúng lần chạy mới trước khi dùng.

## 2. Node: dùng Node 24.15.0
Trước mọi lệnh node/npm/npx: `nvm use 24.15.0`, kiểm `node -v` ra `v24.15.0`. Không tin Node đang active.

## 3. Trung thực khi báo cáo
Không xem được video chuyển động (chỉ xem ảnh chụp khung) và không nghe được âm thanh — nói rõ điều này. Kiểm giọng chỉ có bản chép chữ (Whisper/Gemini), không phải nghe bằng tai. Ước lượng phần trăm phải kèm lý do. Máy kiểm ảnh/giọng chỉ là cổng đầu: phải xem ảnh bằng mắt trước khi báo "xong".

## 4. Chuẩn render (mọi video)
1920×1080 (hoặc 1080×1920 cho TikTok/Shorts), 24 fps, CRF ≈ 18; camera nội suy mượt; mỗi đoạn render MỘT lần — kiểm khung mẫu, giọng, phụ đề trước khi render đầy đủ. Phụ đề đủ lớn, không đè mặt. Giọng theo ngôn ngữ người xem chính (tiếng Việt).

## 5. Quy trình làm việc
- Gom TẤT CẢ lỗi rồi đẩy MỘT job sửa chung, không đẩy lẻ từng ảnh/câu.
- **Tiết kiệm tài nguyên (từ tập 5, người dùng yêu cầu): mỗi thoại đọc 1 clip (TAKES=1), mỗi cảnh vẽ 1 ảnh (1 seed). Chỉ render lại phần sai/thiếu, gom vào một job sửa.**
- Ảnh/clip lỗi xoá ngay, không lưu (đỡ đầy ổ).
- Lệnh xoá hàng loạt, ghi đè, commit/push: chỉ làm khi người dùng yêu cầu rõ; không commit file lớn/chưa theo dõi nếu không được bảo.
- Python script dài trong Bash dễ lỗi heredoc: ghi file bằng công cụ ghi file rồi chạy.

## 6. Kiểm ảnh: 5 lỗi hay gặp (người dùng chốt 5/12) — soi TỪNG ảnh, không chỉ bảng thu nhỏ
1) mắt thiếu/lỗi/dư (một mắt không có nét vẽ); 2) tay thiếu/dư/sai chỗ/sai ngón; 3) chân giống tay; 4) double nhân vật; 5) nhân vật khác xuất hiện ngoài prompt. Prompt luôn ghi: hai mắt có đồng tử, đúng 2 tay 5 ngón, đúng 2 chân, đúng N người và không ai khác.

**Bổ sung các lỗi đã lọt qua kiểm (người dùng yêu cầu 6/12: mỗi lần lọt lỗi nào thì thêm vào đây, lần sau soi đúng lỗi đó):**
6) Tay chụm/áp sát miệng hoặc mặt (cười che miệng, vuốt tóc, chống cằm, khoanh tay có tay lên cằm) hay dính ngón/sai ngón → soi PHÓNG TO từng bàn tay; ưu tiên đổi tư thế (tay buông, tay sau lưng) thay vì cố vẽ tư thế khó. KHÔNG chọn ảnh "ít lỗi nhất" cho qua: nếu cả mẻ đều lỗi thì vẽ lại bằng tư thế đơn giản hơn, nhiều seed hơn.
7) Găng đen của Main rò sang tay nhân vật khác (Crush/Bestie…) → kiểm màu tay của MỌI nhân vật nữ, tay họ phải là da trần.
8) Nhân vật mặc/đeo đồ của nhân vật khác (Crush mặc áo khoác vàng của Bestie; Crush đeo băng đô thay nơ hồng; giày hồng rò) → đối chiếu bộ đồ + phụ kiện từng nhân vật với ảnh chuẩn, prompt ghi rõ "chỉ X mặc/đeo Y".
9) Mắt Main: thiếu đồng tử / mắt lệch / một mắt trống ở cảnh mặt to → phóng to mắt từng ảnh Main, cả hai mắt phải có đồng tử rõ.
10) Nhân vật bị nhân đôi khi chỉ có một người (hai Main nằm cạnh nhau) → đếm đầu người từng ảnh; hai đầu tròn đen = lỗi.
11) Vật cầm bị nhân đôi (cầm hai điện thoại khi chỉ cần một) → đếm vật trong tay.
12) Soi từng ảnh ở độ phân giải lớn rồi mới báo xong; bảng thu nhỏ chỉ là cổng đầu. Người dùng xem video thật và bắt được các lỗi trên → chất lượng chọn ảnh phải ngang mức đó.
13) (ep09, 6/12) Tay chỉ ngón/chỉ tay hai bên, tay nắm tay nắm cửa, tay chống cằm cận mặt, chân khi nhảy (giày thừa/thiếu) → cũng phải soi phóng to; đổi tư thế đơn giản: chỉ MỘT tay, tay kia buông; cận mặt thì giấu tay ngoài khung; nhảy thì ghi rõ "đúng hai chân, hai giày".
14) (ep10, 6/12) Cảnh Crush cười/che miệng bằng hai tay (s2d) và nằm gối đầu lên tay (s5b) cũng lỗi tay → các tư thế "tay áp miệng", "tay gối đầu", "tay chạm tóc" đều là vùng nguy cơ cao: mặc định vẽ tay ra sau lưng / giấu dưới gối / buông; chỉ cho tay lộ khi cần thiết và phải phóng to kiểm từng ngón.
15) (ep11, 6/12, người dùng xem video) Main có ngực/khe ngực do hoodie mở (s1d) → prompt Main luôn ghi "hoodie zipped flat, flat chest, no cleavage"; tay Main chụm/đan vào nhau trên bàn (nhiều ngón thừa) → để tay dưới bàn hoặc buông, không vẽ hai tay chụm.
16) Nhân vật nữ ngồi bắt chéo chân (Rival s1g, s10e) → lỗi chân/đùi dính nhau: prompt ghi "both feet flat on the floor, legs not crossed". Áo cầm trên tay cùng màu áo nhân vật (Crush giữ áo hồng) → trộn áo, đổi màu áo cầm sang màu khác hẳn.
17) Cảnh 3 người cầm tay: Crush nắm tay Rival thay vì Main → ghi rõ vị trí trái/phải, "[B] holds only [A]'s hand", "[C]'s arms crossed", "[B] and [C] do not touch". Nằm úp mặt vào gối / chui chăn (s7c, s10l) hay lỗi tay/thân → giấu tay hoàn toàn, chỉ lộ đầu.
18) (ep12, 6/12, người dùng xem video) Main nằm ôm gối (mắt hai bên khác cỡ/lệch, s3c) → cảnh ôm gối vẽ ngồi quay mặt vào camera, prompt "hai mắt cùng cỡ, đối xứng". Tay chạm/vịn bảng (s4b) → để tay buông, không chạm vật. Leo "cầm bóng dưới tay" (s5b/d/f/g/i/k/m/o…) bàn tay bị che sau bóng, nhìn như tay lỗi → mặc định đặt bóng DƯỚI ĐẤT cạnh chân, hai tay buông thấy rõ. Bestie giơ ngón cái nghiêng người (o1c) đầu/búi tóc lỗi → đứng thẳng nhìn camera, "đúng một đầu, hai búi đối xứng, một kẹp X".
