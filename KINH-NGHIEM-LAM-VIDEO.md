# SỔ KINH NGHIỆM LÀM VIDEO (cập nhật sau MỖI phần hoàn thiện)

Mục đích: mỗi lần làm xong một phần, ghi lại điều đã học để video sau không lặp lại lỗi cũ. **Quy tắc: xong phần nào, ghi phần đó vào đây ngay (mục ngày, lỗi → nguyên nhân → cách làm đúng).**
Dự án đang làm: dựng lại `tham-khao/film-submarine/video.mp4` bằng 3D Blender (xem `HUONG-3D-BLENDER.md`). Mã nguồn: `tools/blender/sub3d*.py`.

---

## A. CÁCH LÀM VIỆC (áp dụng cho mọi video)

1. **Luôn đối chiếu với bản gốc bằng bảng so sánh cùng thời điểm** (hàng trên = gốc, hàng dưới = mình). Không tự đánh giá bằng cảm giác. Bảng tạo bằng ffmpeg (`-ss t -frames:v 1`) + PIL. Gốc nằm ở `output/rig2/sub3d/org/`.
2. **Khi người dùng nói "chưa đúng ý" mà không nói rõ**: ghép bảng, liệt kê các điểm lệch nhìn thấy được, rồi hỏi điểm nào nặng nhất. Đừng sửa mò. Nhận xét từ bên thứ ba (người dùng dán vào) thường nêu đúng điểm cần sửa, dùng làm danh sách việc.
3. **Làm từng phần, người dùng duyệt từng phần**: nhân vật → mặt → sáng tối → phông từng loại → rồi mới render cả phim. Không render cả phim (10 phút) trước khi các khung thử đạt.
4. **Thử bằng vài khung, không cả phim**: `sub3d_plan.py t1 t2 …` rồi `sub3d_render.py plan-test.json <thư mục> --force --samples 28` (4–6 khung mất 20–60 giây), rồi `sub3d_post.py frames` để có khung đã chỉnh màu + mưa + chữ.
5. **Báo cáo trung thực**: chỉ xem được ảnh tĩnh, chưa xem được chuyển động. Mỗi lần báo: đã làm gì, kết quả ở khung nào, còn lệch ở đâu (liệt kê số), rồi đề xuất bước tiếp. Không nói "xong" khi chỉ mới thử vài khung.
6. **Ước lượng % phải kèm lý do** (dựa trên bảng so sánh), không phóng đại.
7. **Không hỏi lại chuyện đã chốt.** Người dùng đã chốt: 3D Blender thay 2D; nhân vật tay chân màu ĐEN; không có nước mắt/mồ hôi vì gốc không có.

## B. NHÂN VẬT

| Lỗi từng gặp | Nguyên nhân | Cách đúng |
|---|---|---|
| Nhân vật "xấu, như đồ chơi nhựa" | Thân gầy (0.84 đầu), chân 3 lần đầu, nét mảnh | Thân rộng ≈ đầu (`PR["tw"]=1.0`, `tl=1.05`), chân ≈ 1.7 D, tay ≈ 1.3 D, nét dày (`OLK=2.2`). Đo từ cảnh thấy cả chân của bản gốc, không lấy số từ cảnh cắt khung |
| Tay chân màu xám | Vật liệu đen có phản chiếu | Phát sáng đen `mat_black` (≈ 0.008). Người dùng yêu cầu ĐEN |
| Dáng "đứng thẳng hàng" / lạc tỉ lệ | Đổi tỉ lệ nhưng quên chiều cao đặt nhân vật | `HZ` trong `sub3d_plan.py` PHẢI khớp `Actor.hz = (leg+tl+.4)*D`. Đổi tỉ lệ ở một nơi là đổi cả hai |
| Thêm nước mắt/mồ hôi mà gốc không có | Tự thêm biểu cảm | Đối chiếu gốc từng giây; bỏ chi tiết gốc không có (`face.py` đã tắt) |
| Mặt kém biểu cảm | Mắt nhỏ, nét mảnh, đồng tử to | Mắt to (`eye_r .25`), viền `lw .075`, đồng tử nhỏ (`.32`), lông mày dày; mắt chấm đen không lòng trắng cho nhân vật đội mũ len (`dot=True`) |
| Râu che mất miệng | Râu là khối 3D phủ lên mặt | Vẽ râu NGAY TRONG ảnh mặt (`beard=True` trong `face.py`), miệng vẽ sáng trên nền râu |
| Ảnh mặt không đổi sau khi sửa code | Bộ nhớ đệm mặt khoá theo THAM SỐ, không theo mã | Sau khi sửa `face.py`/`faces.py` phải xoá `output/rig2/sub3d/faces/*.png` |
| Đầu/mũ phẳng, không có khối | Chỉ có đổ bóng nhẹ theo đèn cảnh | Hai lớp: (1) bóng sâu lạnh ở dải tối (`mat_toon` mặc định), (2) NỬA SÁNG/NỬA TỐI CỨNG theo hướng cố định (`half=`, dùng pháp tuyến thế giới `Geometry.Normal` · hướng, ngưỡng cắt), (3) ánh viền Fresnel chỉ ở phía có đèn (`rim=`) |
| Mũ thợ lặn không thấy đường chia đôi | Nhìn thẳng chỉ thấy cửa kính + vành, vỏ mũ bị che | Nâng vỏ mũ (cao hơn 16%, núm lên) + nghiêng máy nhìn xuống (`pitch`) để lộ vỏ mũ, rồi chia dọc trái sáng/phải tối |

## C. PHÔNG & ÁNH SÁNG

1. **Khối tối bị sương "nuốt"** (thân tàu chìm không hiện): sương thể tích cộng sáng từ đèn lớn. Giảm mật độ sương (0.05→0.03), giảm năng lượng đèn diện tích, đưa vật tới gần máy hơn. Đừng tăng màu vật.
2. **Vật kim loại cháy thành vệt sáng** (ống đồng hành lang): đèn điểm gần + độ kim loại cao. Dùng vật liệu đồng tối ít kim loại (0.45), đèn rọi yếu (16 thay vì 45).
3. **Vật phụ phải đúng cỡ người**: nhân vật cao ≈ 1.8 m khi đầu D = 0.30 m. Bàn 2.2 m là sai — thu còn ≈ 0.9 m. Luôn nghĩ theo mét.
4. **Nửa bề rộng nhìn thấy tại độ sâu d** = `270 / 933 × d` mét (ống kính 35 mm, ảnh 540 rộng). Vật đặt ngoài khoảng này sẽ không vào khung (cửa sổ, bàn, thân tàu từng "biến mất" vì lý do này). Tính trước khi đặt.
5. **Nhòe nền (DOF)**: mặc định kẹp `fstop ≤ 1.3` làm hậu cảnh nhoè hết, dây cáp và vệt sáng mất nét. Cảnh dưới nước dùng `fstop 3.2` (`sub3d_render.py`). Mỗi loại cảnh chọn độ nhòe riêng.
6. **Đường chân trời**: dùng vòm trời gradient phát sáng (`sky()` trong `sub3d_sets.py`): chân trời sáng, đỉnh tối. Biển + sương mờ phía trên.
7. **Vật liệu loang** (thân tàu, cát, bê tông): `_noise_mat(... bump=, plates=)` — nhiễu + mạch tấm thép + bump. Màu rất tối, nếu quá sáng sẽ nhìn như đồ nhựa.
8. **Vệt sáng dưới nước** (`_beams`): nón nửa trong suốt, phát sáng nhạt dần từ trên. Cần đủ độ sáng (14) và độ rộng thì mới thấy.
9. **Dây cáp chéo** (`_ropes_diag`): phải DÀY (0.07–0.17 m) vì nền bị làm mờ và nhỏ trong khung.
10. **Mưa** làm ở hậu kỳ (`sub3d_post.py`): nhiều vệt dài ngắn khác nhau, nghiêng, độ đậm khác nhau; đừng quá đều và đậm (bản đầu 420 vệt quá gắt, dùng 300).
11. **Tắt đèn nhưng giữ bố cục** (phòng tối cuối phim): dựng lại cùng phông rồi nhân năng lượng đèn và độ phát sáng bóng đèn × 0.12 (`_dim_scene`), không dựng phông mới.
12. **Chỉnh màu theo cảnh** quan trọng ngang phông: boong sương, phòng bão, văn phòng dùng `DIM`/`WARM`, không dùng `COLD` (làm xanh hết, lệch gốc xám nâu).

## D. CÔNG CỤ & LỖI KỸ THUẬT (Windows + Blender)

1. **Đường dẫn ra của Blender phải là TUYỆT ĐỐI** (`D:/Projects/...`). Đường dẫn tương đối bị hiểu từ `C:\` và ghi nhầm vào `C:\output` (đã xảy ra; hệ thống chặn xoá, nhờ người dùng xoá tay).
2. **Blender không có PIL**: ảnh mặt tạo ngoài Blender (`faces.py` chạy bằng `.venv-tts`), Blender chỉ nạp ảnh. Quy trình hai bước: Python thường → `plan.json` + PNG mặt → Blender render.
3. **In tiếng Việt ra console gây lỗi `charmap` (cp1252)** trong `sub3d_post.py`. Ảnh vẫn ghi xong; khi cần chạy sạch thì đặt `PYTHONIOENCODING=utf-8` hoặc bỏ `print` có dấu.
4. **`sbl.reset()` phải đặt `OUTLINE=None`** (vật liệu nét viền cũ bị giữ lại → mất nét).
5. **Sửa file bằng `replace` có `assert`** (đoạn Python nhỏ) thay vì `sed` nhiều dòng: tránh sửa trượt mà không biết.
6. **Pitch máy**: nghiêng xuống `p` thì nâng máy `focus × tan(p)` để chủ thể giữ nguyên vị trí trên khung (đã đo từ bản gốc).
7. **Khung chỉ số ≠ thời gian**: khung = `round(t × 24)`; plan-test dùng đúng t để so với gốc.
8. **Hiệu năng**: 4–6 khung thử 20–60 giây; cả phim 907 khung ≈ 10 phút với 2 tiến trình Blender chạy song song (540×960, 28 mẫu).
9. **Không chạy `rm -rf` vào thư mục hệ thống**; nếu bị chặn thì báo người dùng, đừng tìm cách lách.

## E. NHẬT KÝ TỪNG PHẦN (thêm mục mới ở cuối, ghi ngày)

- **30/11/2026 — Nhân vật**: làm lại tỉ lệ, nét, bỏ nước mắt, tay chân đen. Bài học: đối chiếu số đo từ cảnh thấy cả chân; đổi `PR` thì phải đổi `HZ`.
- **30/11/2026 — Mặt**: vẽ lại 9 mặt, râu trong ảnh, mắt chấm cho `rb`. Bài học: xoá bộ nhớ đệm mặt sau khi sửa code.
- **30/11/2026 — Sáng tối + mũ**: bóng sâu, nửa cứng, ánh viền Fresnel, mũ thợ lặn nâng cao + nghiêng máy + chia đôi dọc. Bài học: cần thấy vỏ mũ mới thấy đường chia.
- **30/11/2026 — Phông**: hành lang vòm, chân trời, thân tàu chìm, phòng bão, đáy biển thợ lặn (vệt sáng, cáp chéo, giảm nhòe), boong sương, hành lang cảnh gần, văn phòng, phòng tối. Bài học: sương nuốt khối tối; cỡ vật phụ theo mét; tính nửa bề rộng nhìn thấy.

## F. VIỆC CÒN TỒN (cập nhật khi xong)
- Quầng đèn boong sương còn cứng; cabin cảnh tàu đâm chưa kiểm.
- Bình đồng/đồng hồ hành lang cảnh gần còn mờ; mặt thuyền trưởng cảnh cuối ngả xanh (gốc xám tối).
- Mưa cảnh 31.8 s quá mạnh; vệt sáng/dây cáp dưới nước còn đều đặn.
- Chưa render lại cả phim sau đợt sửa nhân vật + phông (v2). Chưa xem chuyển động thật.
