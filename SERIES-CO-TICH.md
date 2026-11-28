# Series "CỔ TÍCH CHUNG CƯ" (kế hoạch, 28/11)

**Ý tưởng một dòng:** cổ tích ai cũng thuộc, nhưng xảy ra ở đời thường Việt Nam hôm nay (chung cư, shipper, Shopee, họp tổ dân phố, livestream, lừa đảo mạng).
Người dùng chọn hướng **2 (chế tiểu phẩm từ cốt truyện)** làm trục chính; hướng **3 (gộp truyện)** cho tập đặc biệt; hướng **1 (kể lại)** chỉ làm đoạn mở ngắn.

## Công thức mỗi tập: **8–15 phút**, 16:9 (người dùng chốt 28/11: ngắn hơn là quá ngắn)
Một tập = **một cốt truyện lớn chia thành 5–8 màn tiểu phẩm nối nhau** (mỗi màn 60–120 giây, mỗi màn một ý "nếu thế này thì sao"). Theo cấu trúc 3 hồi của `CACH-VIET-HAI.md`:
1. **Mở nhại (0:00–0:45):** bản tin giả hoặc "Ngày xửa ngày xưa…" kể trang trọng rồi bẻ lệch (kỹ thuật 12 + 8). Giới thiệu dàn nhân vật và câu khẩu hiệu của tập.
2. **Thân (0:45 → khoảng 80% thời lượng):** 5–8 màn, mỗi màn:
   - một tình huống leo thang ba nhịp (kỹ thuật 2) với khung gag và đồ vật riêng;
   - cuối màn là một cú chốt lạnh tanh + callback khẩu hiệu;
   - xen kẽ: màn phân loại kiểu game ("sát thương vật lý/phép", kỹ thuật 14), màn "mẹo thực chiến" (15), màn người kể bị nhân vật phá (13).
3. **Kết cảm động (2 phút cuối):** đổi giọng chậm, có nhạc, cài đúng một câu đùa giữa chỗ xúc động, chốt thông điệp thật (kỹ thuật 18).
4. **Tag chung cuối tập:** Mầm (tiên tập sự) vẫy đũa phép, hết pin: "Bà tiên: hết phép rồi." + cameo con chó Bơ "GÂU!".

**Khối lượng mỗi tập 10 phút (ước):** 1.500–2.000 chữ lời thoại ≈ 120–180 câu, 6–8 màn, 30–50 lệnh camera/cảnh, 40+ hiệu ứng âm thanh. Một tập tương đương làm 4–5 "Họp phụ huynh" nối lại.

**Hệ quả sản xuất:**
- Giọng: ~150 câu/tập. **Mỗi video CHỈ MỘT engine: hoặc toàn Gemini, hoặc toàn VieNeu, không trộn** (người dùng chốt 28/11; VieNeu "chưa hoàn hảo 100% nhưng khá ổn"). Gemini hết lượt giữa chừng → bỏ phần Gemini, đọc lại CẢ tập bằng `tao-giong.py <tập> --vieneu`. Không chờ hạn mức, không chia tập qua nhiều ngày. Tập dài (~150 câu) mà không chắc đủ lượt Gemini thì chọn thẳng VieNeu từ đầu.
- Xuất video: 10 phút ≈ 18.000 khung hình, tốn khoảng 20–30 phút dựng trong Chrome. Xuất **theo từng màn** (`from=…&to=…`) rồi ghép bằng ffmpeg, tránh Chrome tắt giữa chừng.
- Viết kịch bản chia **theo màn** (mỗi màn một thư mục con hoặc một khối có chú thích `// M03 · tên màn`), kiểm lỗi từng màn.
- Mỗi tập cần ≥ 6 bối cảnh/khung gag khác nhau để không lặp hình.

## Dàn diễn viên cố định (dựng từ cục bột + thú cưng; mọi tập dùng lại)
| Vai | Thiết kế | Tính cách / câu khẩu hiệu |
|---|---|---|
| **Mầm** (người dẫn + tiên tập sự) | cục bột trắng, mầm cây, khăn cam | Bà tiên thất nghiệp, phép luôn "hết pin" |
| **Sói** | `animal=wolf` cục bột, xám, tai nhọn | Làm đủ nghề (chủ nhà, shipper, bảo vệ). "Tôi chỉ làm đúng quy trình." |
| **Ba chú heo** (Cả, Hai, Út) | `animal=pig`, áo ba màu | Cả: tiết kiệm; Hai: lười; Út: chăm. |
| **Khăn Đỏ** | cục bột + áo choàng đỏ | Shipper 5 sao, nói chuyện bằng tin nhắn thoại |
| **Bà ngoại** | cục bột tóc búi bạc, kính | "Bà đang đợi đơn." |
| **Lọ Lem, hoàng tử, mẹ kế** | cục bột + váy / vương miện | Lọ Lem làm trực tổng đài, hoàng tử làm shipper giày |
| **Thỏ, Rùa** | `build=pet` rabbit + rùa | Thỏ chạy marathon bằng đam mê, Rùa chạy bằng thuật toán |
| **Cáo, Quạ** | `animal=fox` / quạ | Cáo là "chuyên gia an ninh mạng" |
| **Bơ** (corgi) | `build=pet pet=corgi` | Cameo cuối mọi tập: "GÂU!" |

> **Lưu ý:** bảng dưới liệt kê *ý chủ đạo* của từng tập. Khi viết, mỗi ý được **mở rộng thành 5–8 màn** để đủ 8–15 phút (ví dụ tập 1: màn "gói nhà rơm", "gói nhà gỗ", "gói nhà gạch", "sói đi thu tiền", "họp cư dân", "mẹo thuê nhà không bị thổi", "kết cảm động: nhà đầu tiên của heo Út"). "Họp phụ huynh" (1–2 phút) chỉ là **bản thử** để kiểm tra dây chuyền, không phải tập chính thức.

## Danh sách tập (thứ tự làm)
| # | Tên | Ý tưởng "nếu thế này thì sao" | Cú lật |
|---|---|---|---|
| 1 | **Ba chú heo thuê nhà** | Sói là chủ nhà cho thuê: nhà rơm, nhà gỗ, nhà gạch là ba gói giá. Heo Út thuê gói gạch trả góp 30 năm | "Sói thổi không đổ. Nhưng thổi được cái giá." |
| 2 | **Khăn Đỏ làm shipper** | Giao bánh cho bà, khách hàng là sói đòi 5 sao, bà ngoại chấm 1 sao vì "bánh nguội" | Sói bị khoá tài khoản |
| 3 | **Thỏ và Rùa livestream** | Cuộc thi chạy, Thỏ ngủ quên vì "đang tăng tương tác" | Rùa thắng vì đi đường tắt trên bản đồ |
| 4 | **Lọ Lem trả hàng** | Giày thuỷ tinh mua online, hoàng tử đi giao khắp nước, ai cũng "size không vừa, xin trả hàng" | Hoàng tử phải hoàn tiền bằng cả vương quốc |
| 5 | **Cáo & Quạ: lừa đảo mạng** | Cáo giả danh ngân hàng dụ Quạ đọc mã OTP (miếng pho mát) | Quạ chặn số, cáo gọi lại bằng số khác |
| 6 | **Bảy chú lùn họp tổ dân phố** | Bạch Tuyết thuê trọ, nội quy nhà 7 người, họp vì "bà hàng xóm cho táo" | Táo được báo là hàng cấm |
| 7 | **Tấm Cám: đại chiến Shopee** | Cám tố Tấm "bán hàng giả" | Bụt hiện lên đòi giải trình |
| 8 | **ĐẶC BIỆT: họp tổ dân phố cổ tích** (hướng 3) | Cả dàn nhân vật họp khu chung cư: sói, heo, Khăn Đỏ, Lọ Lem… cãi nhau về tiền điện | Thánh Gióng đến thu tiền vệ sinh |

## Quy trình sản xuất mỗi tập (tự động)
1. Viết `script.txt` + `giong.json` (một giọng kênh bản 3, đổi cao độ từng vai).
2. `CHUNK_CHARS=1 … tools/tao-giong.py <tập>` → `cat-lang.py` → `tang-toc.py` từng vai.
3. Kiểm lỗi: `node <scratchpad>/chk.mjs <tập>`; sửa cue `@"chữ"` (phải đặt TRƯỚC câu thoại).
4. Chụp soát (`snap.ps1`), sửa nhân vật / camera / đồ vật.
5. Xuất 1080p (`export.ps1`, chờ `AUTOTEST OK`), kiểm độ dài + khung hình bằng ffmpeg.
6. Ghi tiến độ vào `TIEN-DO.md`.

## Tài sản cần dựng thêm (theo thứ tự cần dùng)
- Tập 1: loài `wolf`, nhà rơm / gỗ / gạch (đạo cụ), biển "CHO THUÊ", hợp đồng (`hold paper`), búa gõ (đã có sfx).
- Tập 2: áo choàng đỏ + mũ trùm, giỏ bánh, điện thoại hiển thị sao đánh giá, xe máy (đã có).
- Tập 3: rùa, vạch đích, màn hình livestream.
- Tập 4: giày thuỷ tinh, hộp hàng, váy hoàng gia, vương miện.
- Tập 5+: điện thoại tin nhắn OTP, nón phù thủy, bảy chiếc giường lùn, đạo cụ họp.
