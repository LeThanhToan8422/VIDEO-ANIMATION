# Quy trình SOÁT NỘI DUNG (viết hài) — dùng cho MỌI tập, trước khi tạo tranh/giọng

Người dùng chốt 28/11: **nội dung là nhân tố quan trọng nhất để người xem cười.** Không làm tranh/giọng/xuất video cho một kịch bản chưa qua quy trình này.
Mục tiêu điểm: ≥ 8,5/10 theo người soát; phán quyết cuối cùng luôn là NGƯỜI DÙNG đọc bản đọc (`BAN-DOC-KICH-BAN.md`) rồi nói chỗ nào cười được, chỗ nào không.

## 1. Vòng lặp (làm ít nhất 2–3 vòng)

```
viết nháp  →  kiểm biên dịch  →  SOÁT ĐỘC LẬP (3 agent song song)  →  viết lại theo soát  →  kiểm biên dịch  →  (lặp)  →  bản đọc cho người dùng
```

1. **Chuẩn bị trước khi viết** (ghi vào đầu `script.txt` dạng chú thích `//`): premise "nếu thế này thì sao", **cú lật**, **gag lặp xuyên tập** (khẩu hiệu một nhân vật; chi tiết lặp 3 lần với lần cuối đảo nghĩa), **setup–payoff** (mọi lời hứa phải gài TRƯỚC khi trả), kết cảm động có **đúng một câu đùa cài giữa**.
2. **Viết nháp** theo `CACH-VIET-HAI.md` (mục B, G) và `QUY-TRINH-TRANH.md` (cú pháp).
3. **Kiểm biên dịch**: `node tools/kiem-kich-ban.mjs <tập>` — phải `lỗi: []`; xem tỉ lệ người dẫn (giongke) và số phút ước lượng.
4. **Soát độc lập**: mở 3 agent (loại general-purpose, KHÔNG cho sửa file) mỗi agent đọc 1 tập (hoặc 3 agent cùng một tập nếu muốn nhiều góc nhìn) bằng mẫu lời nhắc ở mục 2. Chạy song song, chờ báo cáo.
5. **Viết lại** theo báo cáo (mục 4). Dùng script Python `re` thay từng câu theo tiền tố (xem mẫu: nhớ sao lưu `script.vN.bak.txt`; khi đổi lời nhớ đổi cue `> @"chữ"` tương ứng). Dòng ngắn khoảng 10–15 chữ, câu chốt ở cuối.
6. **Soát lại** với lời nhắc có "lịch sử chấm" (agent mới, thước đo giống cũ) để biết có tiến bộ thật không. Dừng khi tiến bộ < 0,3 điểm/vòng hoặc điểm ≥ 8,5, rồi sang bước 7.
7. **Bản đọc cho người dùng**: `node tools/ban-doc-kich-ban.mjs tap-1 tap-2 ...` → `BAN-DOC-KICH-BAN.md`. Hỏi: tập/màn nào cười nhất, màn nào không cười, mức thô đã đủ chưa, sửa tiếp hay chuyển sang tranh/giọng.
8. Chỉ sau khi người dùng duyệt mới tạo tranh/giọng (`QUY-TRINH-TRANH.md`).

## 2. Mẫu lời nhắc cho agent soát (copy, thay phần trong ngoặc vuông)

> Bạn là biên kịch/"bác sĩ kịch bản" hài tiếng Việt cho kênh hoạt hình YouTube (khán giả 15–35 tuổi, thích hài thô kiểu mạng xã hội). Hãy ĐỌC và CHẤM kịch bản tập [N] của series "Cổ Tích Chung Cư" ([tóm tắt cốt truyện 1–2 dòng]). [Nếu là vòng ≥ 2: Lịch sử chấm: bản 1 = x/10, bản 2 = y/10; chủ kênh vừa sửa: ... Hãy chấm bản MỚI khắt khe, KHÔNG nể.]
> File (chỉ đọc, KHÔNG sửa file nào): `d:\Projects\VIDEOS-2D-ANIMATION\episodes\<tập>\script.txt`.
> Cách đọc: dòng `tên (biểu cảm, tong±N…): lời thoại` là câu thoại (giongke = người dẫn chuyện; tong/toc là chỉnh giọng, bỏ qua; `nocam` = giọng ngoài khung; `*chữ*` = chữ nhấn); dòng `>` là chỉ đạo hình/âm (`pic … cover` = khung gag toàn màn, `pose` = nhân vật diễn hành động, `text … boom` = chữ to đập vào màn hình); dòng `//` là chú thích.
> Đọc thêm `d:\Projects\VIDEOS-2D-ANIMATION\CACH-VIET-HAI.md` (mục B, G) và 100–150 dòng đầu `d:\Projects\VIDEOS-2D-ANIMATION\tham-khao\mau-khan-do\loi-thoai.txt` (phụ đề video mẫu rất hài của kênh Tủn Tủn — chỉ học kỹ thuật, không chép).
> Yêu cầu của chủ kênh: lời thoại phải THẬT SỰ gây cười, được thô tục kiểu "mày/tao", "ngu", "ngủm", chửi đổng, so sánh bẩn (không chửi nặng quá, không kỳ thị, không tình dục), thoại cộc/dồn/đối đáp nhanh, lời kể phóng đại, đời thường hoá cổ tích, phi logic nghiêm túc, câu chốt ngắn ở cuối câu, mỗi 10–15 giây một cú cười, kết cảm động có đúng MỘT câu đùa cài giữa chỗ xúc động.
> Trả lời tiếng Việt, đúng cấu trúc: (1) ĐIỂM (1–10) + 3 vấn đề lớn nhất + THƯỚC ĐO: đủ để người xem cười thật chưa, hay "đọc thì được mà xem thì thường"? (2) BẢNG CHẤM TỪNG MÀN (1 dòng/màn: điểm, câu hay nhất, câu yếu nhất); (3) 10–20 CÂU YẾU NHẤT (trích 6 chữ đầu) + 2 phương án viết lại mỗi câu + vì sao hài hơn; (4) 5 CÂU HAY NHẤT nên giữ; (5) CÁC CHỖ NGƯỜI DẪN CÒN TẢ CẢNH/GIẢI THÍCH mà hình đã làm (đề nghị cắt); (6) GAG LẶP/CALLBACK: có leo thang và có payoff chưa, lời hứa nào gài mà chưa trả; (7) NẾU CHỈ ĐƯỢC SỬA 5 VIỆC. Đừng khen xã giao; khắt khe như người sắp chi tiền sản xuất.

## 3. Thước chấm (người soát dùng, người viết tự kiểm)

| Tiêu chí | Đạt khi |
|---|---|
| Mật độ cười | ≥ 1 cú cười thật / 10–15 giây (tập 8 phút ≈ 35–40 cú). Đếm cú cười thật, không đếm "mỉm cười" |
| Người dẫn | < 30% số câu (lý tưởng 20–25%); mỗi dòng ≤ 2 câu / ≤ 15 chữ; chỉ nói câu có cú cười; KHÔNG tả cảnh hình đã chiếu, KHÔNG giải thích gag, KHÔNG dán nhãn ("bộ ba leo thang:", "đây là bí kíp…") |
| Đối đáp | các màn chính là 2 nhân vật cãi nhau cộc/dồn nhiều lượt (kiểu sói–hoàng tử của video mẫu); không có nhân vật "đứng thuyết trình với camera" |
| Giọng nhân vật | mày/tao đúng chỗ; mỗi nhân vật có "tật miệng" lặp ≥ 3 lần (VD Hai "Hả?", Út "Để em soi") |
| Setup–payoff | mọi lời hứa/gag lặp được gài trước, leo thang ở lần 2, đảo nghĩa ở lần cuối |
| Cú lật | không bị báo trước; để lộ muộn nhất có thể |
| Màn "mẹo/giảng" | không được là bài giảng: biến thành tiểu phẩm có người diễn + gag, hoặc cắt |
| Kết cảm động | một câu đùa cài giữa chỗ xúc động (không nhiều hơn); đùa phụ chuyển ra sau (tag) |
| Số liệu/cue | số tiền, số lần, tên nhất quán; cue `@"chữ"` khớp lời; kiểm bằng `kiem-kich-ban.mjs` |

## 4. Lỗi hay gặp trong bản nháp (rút từ 28/11; đã gặp ở cả 3 tập)

- Bản nháp đầu thường chỉ ~5–5,5/10: **đúng cấu trúc, câu chữ phẳng**, người dẫn kể lể.
- Mỗi vòng soát + sửa tăng ~0,5–1 điểm; từ ~7 lên ~9 cần **tăng mật độ cười** (câu chốt bất ngờ, cãi nhau dồn) chứ không chỉ gọt chữ.
- Gag "hứa mà không trả" (tặng tim, share người yêu cũ, block) → chết. Gài trước hoặc bỏ.
- Hai câu cùng ý ("chữ nhỏ", "điều khoản") → cắt một.
- Cú chốt bị người dẫn giải thích lại ("Điều đó giải thích tại sao…") → cắt.
- Ting/pop-up/chữ boom giải thích gag → để chữ tự hiện, người dẫn im.
- Màn nhẹ thường là: giới thiệu nhân vật/nhà, mẹo thực chiến, tóm tắt kết luận.
- Tập sau viết xong ≥ 8 phút ước lượng (trước khi có giọng); thiếu thì thêm tiểu phẩm mới (không kéo dài câu).

## 5. Lịch sử điểm (28/11, tham khảo)

| Tập | bản 1 | bản 2 | bản 3 | ghi chú |
|---|---|---|---|---|
| 1 Ba chú heo | 5,5 | 7,0 | 7,6 | sau đó viết lại tiểu phẩm nhà gạch/thu tiền (chưa chấm lại) |
| 2 Khăn Đỏ shipper | 5,5 | 6,5 | 7,0 | sau đó thêm cuộc gọi "tới đâu rồi", vá mồi–chốt |
| 3 Thỏ và Rùa | 5,0 | 6,5 | 7,0 | sau đó gài chữ nhỏ/tim, Thỏ–Rùa cãi nhau |

Công cụ: `tools/kiem-kich-ban.mjs`, `tools/ban-doc-kich-ban.mjs`. Bản đọc hiện tại: `BAN-DOC-KICH-BAN.md`.
