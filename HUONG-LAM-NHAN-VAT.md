# Hướng làm nhân vật (cập nhật 1/12/2026)

Nhân vật hiện làm bằng **3D Blender có xương** (chi tiết lệnh và mã: `HUONG-3D-BLENDER.md`). Hướng 2D (FLUX toàn thân, thân đậu + dây cao su, rig bộ phận rời 2D, rig da liền) đã bỏ và xoá. Nhân vật hiện hành: BOB, SHADOW, MR. GRUMPY, BEEP (hồ sơ ở `WEIRD-TOWN.md`).

## Phong cách chuẩn (người dùng quy định, bám đúng mẫu)
- Đất sét 3D mềm; đầu cầu/hộp to + viền đen dày; thân nhỏ nhiều chi tiết trang phục; tay chân dây đen dày, nắm tay và giày to.
- Phong phú nằm ở nón/tóc, mặt, trang phục, vật mang theo.
- Mỗi nhân vật nhận ra ngay bằng hình khối + một màu chủ đạo: Bob tròn–xanh dương, Shadow nhọn–tím sẫm, Grumpy vuông–nâu đỏ, Beep hộp màn hình–vàng.

## Quy trình khi người dùng đưa MẪU (đã dùng cho cả 4 nhân vật)
1. Lưu mẫu vào `episodes/weird-town/ref/` (không xoá).
2. **ĐO, không đoán:** cắt crop nhân vật, phóng 2–3×, kẻ lưới đỏ, đọc toạ độ sheet (px) của từng bộ phận: đầu, thân, chân, tay, mắt/mày/mí/miệng, nón/tóc, phụ kiện, giày. Chia cho đường kính đầu → đơn vị D; đổi ra mét (`Ch`: `X=(x-ox)*sc`, `Z=(sàn-y)*sc`).
3. Dựng theo số đo (`tools/blender/wt_chars.py`), ghép bảng so sánh cạnh nhau (`wt_compare.py`, `wt_turn_cmp.py`), sửa tới khi khớp. Làm từng nhân vật một: xong Bob mới nhân ra ba người còn lại.
4. Mẫu có thể chứa HAI tư thế với tỉ lệ khác nhau (ảnh lớn "hero" vs bảng 7 góc đứng chuẩn): dựng cả hai (`POSE`), rig dùng tư thế đứng chuẩn.
5. Mặt: vẽ theo mẫu từng biểu cảm (`wt_faces.py`); mặt ở tư thế hero lệch khỏi tâm đầu, mặt ở tư thế chuẩn cân giữa. Đối chiếu bảng biểu cảm của mẫu.
6. Chất liệu và ánh sáng (đất sét, Cycles, bóng dưới chân) rồi chi tiết nhỏ (nếp áo, cổ áo, gân len, chỉ khâu…).
7. Xương + đổi mặt + khẩu hình, thử tư thế (chạy/ngồi/nhảy) và chu kỳ (chạy/đi/idle) để phát hiện lỗi rig sớm.

## Khi KHÔNG có mẫu
Hồ sơ nhân vật (tính cách, dáng/tỉ lệ, 3 chi tiết đặc trưng, bảng màu 3–5 màu, vật mang theo, tật biểu cảm) → thử vài hướng → Agent riêng phê bình độc lập → người dùng duyệt hướng TRƯỚC khi làm tiếp. Nếu dùng FLUX chỉ để làm hình tham khảo ý tưởng (không dùng làm nhân vật vì không rig được); FLUX hay không theo yêu cầu số lượng/kích thước → sửa bằng code, đừng ép prompt nhiều lần.

## Lỗi hay gặp (xem `KINH-NGHIEM-LAM-VIDEO.md`)
Đổi vật liệu bằng `materials.clear()` làm mất viền đen; gán `scale` ghi đè kích thước hộp; xoay quanh trục sai (mặt phẳng x–z cần xoay quanh Y); `bevel` quá lớn làm đầu hộp thành elip; điểm xoay cổ lấy từ `location` thay vì khung bao; driver đọc thẳng từ armature không chạy; viền Solidify che sáng trong Cycles.
