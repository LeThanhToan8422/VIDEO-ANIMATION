# Hướng làm nhân vật (cập nhật 1/12/2026)

**Hướng 2D đã bỏ và xoá.** Các cách từng thử đều không còn trong repo: thân đậu FLUX + dây cao su (`day-cao-su.py`), bản chibi Luffy/Zoro/Sanji, cao bồi `cb2`, rig bộ phận rời, rig da liền. Nhân vật hiện làm bằng **3D Blender**: chi tiết ở `HUONG-3D-BLENDER.md` (lớp `Actor` trong `tools/blender/sub3d.py`, bảng `SPEC` 9 nhân vật, mặt bằng `tools/rig2/face.py` qua `tools/blender/faces.py`, hoạ tiết áo `tools/blender/bodies.py`).

## Phong cách chuẩn (người dùng quy định, vẫn đúng)
- Đầu to, mắt tròn lớn, viền đen đều dày, màu phẳng + đổ bóng nhẹ.
- Thân nhỏ nhiều chi tiết trang phục; tay chân = dây đen mảnh, chân kết thúc giày/bốt.
- Phong phú nằm ở nón/tóc, mặt, trang phục, vật mang theo — KHÔNG ở tay chân.
- Tỉ lệ bám bản gốc đã đo (film-submarine): xem `CLAUDE.md` mục 4 điểm 8 và `HUONG-3D-BLENDER.md` mục 7.

## Quy trình thiết kế nhân vật mới
1. Hồ sơ nhân vật: tính cách, dáng/tỉ lệ, 3 chi tiết đặc trưng, bảng màu 3–5 màu, vật mang theo, tật biểu cảm.
2. Có ảnh/video gốc: cắt nhân vật từ khung gốc làm tham chiếu và ĐO tỉ lệ trước (không vẽ theo mô tả chữ). Không có: thử 3 hướng khác nhau (FLUX text→ảnh), cho Agent riêng phê bình độc lập; người dùng duyệt hướng TRƯỚC khi làm tiếp.
3. Dựng 3D, ghép bảng so sánh với tham chiếu cùng cỡ đầu, sửa tới khi khớp.
4. Biểu cảm (mặt theo cảm xúc × miệng) và các góc nhìn; kiểm bằng `tools/blender/test_faces2d.py`, `test_lineup.py`.
Lưu ý: FLUX hay không theo đúng yêu cầu số lượng/kích thước → sửa bằng code, đừng ép prompt nhiều lần.
