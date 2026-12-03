# SỔ KINH NGHIỆM LÀM VIDEO (cập nhật sau MỖI phần hoàn thiện)

Mục đích: mỗi lần làm xong một phần, ghi lại điều đã học để video sau không lặp lại lỗi cũ. **Quy tắc: xong phần nào, ghi phần đó vào đây ngay (mục ngày, lỗi → nguyên nhân → cách làm đúng).**
Dự án đang làm: **WEIRD TOWN** — 4 nhân vật 3D Blender có xương (xem `HUONG-3D-BLENDER.md`; mã `tools/blender/wt_*.py`). Các mục từ A đến đầu mục E ngày 30/11–1/12 (buổi sáng) viết cho dự án film-submarine 3D ("sub3d") ĐÃ XOÁ: bài học chung (cách đo, ánh sáng, toon, lỗi Blender trên Windows) vẫn đúng; tên file `sub3d*.py`, `bodies.py`, `faces.py`, `so_canh.py`, `tham-khao/…` là lịch sử, không còn.
**Dọn 1/12/2026:** mọi công cụ/dự án 2D đã xoá (chỉ còn `tools/rig2/face.py`), rồi tới sub3d + ảnh tham chiếu film-submarine; các mục cũ trong sổ nhắc những file đó là lịch sử.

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

### B2. Đầu & mặt (nâng cấp 30/11, lượt 2)
- **Duyệt biểu cảm bằng bảng 2D trước** (`python tools/blender/test_faces2d.py [nhân vật…]` → `bang-bieu-cam.jpg`, hàng = nhân vật, cột = 10 cảm xúc): chạy vài giây, không cần Blender. Chỉ khi bảng đạt mới ghép lên đầu 3D (`test_faces.py`).
- **Lông mày**: phải THON (đầu trong dày, đầu ngoài mỏng) và dày hơn nét mặt (`brow_k`), mỗi cảm xúc một góc; kiểu cong (`arch`) cho thợ lặn/văn phòng. Độ cong phải luôn hướng LÊN: pháp tuyến đổi dấu theo bên mắt, nên cần kiểm `ny_ > 0` rồi đảo, nếu không một mày cong lên một mày cong xuống.
- **Mắt nhắm tít/cười** (`squint`, `laugh`): hai dấu `> <` hướng vào trong (mắt trái `>`, mắt phải `<`). Bản đầu bị ngược.
- **Miệng**: thêm `grin` (cười nhe răng + lưỡi), mếu to có nếp cằm, nghiến răng `grit` to có lưới răng (nét viền răng phải mỏng, nếu không chỉ còn một thanh đen). Miệng mặc định theo cảm xúc (`AUTO_MOUTH` trong `faces.py`) khi kịch bản không chỉ định.
- **Râu ria lởm chởm** (`stubble`): ít chấm (≈30), chỉ nửa dưới mặt; nhiều quá nhìn như tàn nhang.
- **Bọng mắt** cho `tired/sad/worry`.
- **`rb`**: mắt chấm đen khi bình thường, mắt vòng có lòng trắng khi kích động (gốc đổi kiểu mắt theo cảm xúc).
- **Ánh viền Fresnel quá rộng** (ngưỡng .36) làm tóc/mép đầu ngả màu da (vành "tai" màu đào). Ngưỡng .52 và tóc không dùng viền (`rim=False`).
- **Tóc**: tóc nâu của thuyền trưởng và `rb` chỉ lộ ra khi cầu tóc đủ lớn (R×1.12, dịch ra sau .2R).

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

- **30/11/2026 — Đầu/mặt lượt 2**: bảng biểu cảm 2D, lông mày thon, mắt `> <`, miệng cười/mếu/nghiến, râu ria, bọng mắt, tóc rõ hơn. Bài học: duyệt bằng bảng 2D trước; chiều cong mày phải cố định hướng lên.

- **30/11/2026 và 1/12/2026 — Tóc (làm lại)**: lần 1 thêm khối tóc 3D hai bên mặt → người dùng chê "chưa được" vì tóc gốc KHÔNG phải khối to: đó là (a) mảng tóc VẼ trên mặt với đường chân tóc răng cưa (`mar3`), dải tối dưới vành mũ (`capt`), lưỡi liềm mỏng một bên (`capt`, `rb`), lọn xoăn nhỏ (`off`), cộng (b) vài lọn nhọn nhô khỏi đường viền đầu. Lần 2 vẽ tóc vào ảnh mặt (`hair=` trong `faces.py` → `face.py`) và thu cầu tóc 3D thành lưỡi liềm lệch sang phải (R×1.04, dịch +.12R). Bài học: PHÓNG TO ảnh gốc từng nhân vật (crop 3×) và mô tả hình khối thật trước khi dựng; tóc 3D chỉ làm phần nhô khỏi viền, phần che trán/mặt vẽ trong ảnh mặt. Màu vẽ phải khớp màu khối 3D sau tô bóng (sáng hơn khối 3D ≈ 20%), nếu không thấy hai tông cam khác nhau.
- **1/12/2026 — Tóc, chỉnh tiếp**: đường chân tóc `mar3` răng cưa NGẪU NHIÊN (hạt giống cố định `RandomState(11)` để khung nào cũng giống nhau — không dùng ngẫu nhiên không hạt giống vì mặt đổi mỗi khung sẽ nhấp nháy); khối tóc sau đầu lệch phải và to hơn để lộ như gốc; kiểm góc nghiêng bằng `YAW=.6 blender … test_faces.py`. Phần vẽ trên mặt xoay theo đầu đúng, lưỡi liềm tóc `rb` thành mảng nâu trên má khi quay (chấp nhận).
- **1/12/2026 — Thân**: so sánh gốc/3D ở 6 thời điểm rồi sửa theo thứ tự: tỉ lệ → cổ áo/túi → áo thuyền trưởng áo xanh → tay → vòng cổ thợ lặn. Bài học:
  - **Đo thân từ khung có cả thân** (thủy thủ áo xanh): rộng ≈ 0.88 D, dài ≈ 1.3 D (`PR tw=.88, tl=1.3`); đầu chồng lên thân ≈ 0.2 D (`hz = tt + .30D`). Lần trước tăng `tw` lên 1.0 là quá tay → thân tròn như quả trứng. Đổi `PR`/`hz` thì đổi cả `HZ` trong `sub3d_plan.py` (nay = (1.7+1.3+.30)·D).
  - **Chi tiết áo là in phẳng, không phải khối 3D**: cổ áo/cà vạt/túi/cúc/thắt lưng/ve áo vẽ vào ảnh RGBA (`tools/blender/bodies.py`, toạ độ theo D, `K = 1/(tl·1.2)` khớp `uvscale`) rồi dán lên thân bằng `mat_toon(tex=…, tex_shade=True)`. Khối 3D nhô (cổ áo, túi) tạo mảnh giấy dán và ô xám nhoè. `tex_shade` nhân màu hoạ tiết với (màu đã tô bóng ÷ màu gốc) để hoạ tiết cũng tối ở nửa bóng.
  - Ảnh hoạ tiết do `sub3d_plan.py` tạo mỗi lần chạy (`bodies.make_all()`), Blender chỉ nạp ảnh (không có PIL).
  - **Tay**: tay buông mặc định có khuỷu cong ra ngoài và bàn tay gần hông; độ cong tăng khi tay co ngắn (`bow = (mx-ln)/mx·1.6·D`).
  - **Vòng cổ thợ lặn**: gốc là vòng phao dày (minor .30R, major 1.34R, tối).
- **1/12/2026 — Phụ kiện (mũ, nón, kính)**: so sánh mũ/nón/kính gốc với 3D rồi sửa. Bài học:
  - **Mũ len bóng loáng và chia dọc**: gốc mũ len đỏ/đen chia đôi trái sáng/phải tối và có vệt bóng. Dùng `mat_toon(half=SPLIT, shine=SHINE)`: `SPLIT` chia theo pháp tuyến thế giới, `shine` pha trắng cứng nơi pháp tuyến gần hướng sáng. Ngưỡng `shine` .90 ra mảng trắng quá to; .965 là vừa (đừng hạ thấp).
  - **Cục bông (pom-pom) nằm TRONG mũ nên không thấy**: đỉnh mũ len cao ≈ 1.45 R, phải đặt cục bông ở z ≈ 1.52 R (bán kính .21 R), màu be, cũng chia đôi.
  - **Vành mũ nhọn ngả màu đào**: viền Fresnel bắt vào mặt dưới vành → tắt viền cho mũ nhọn (`rim=False`).
  - **Kính**: gốc có gọng kéo từ mép kính ra cạnh đầu (vẽ trong ảnh mặt, `face.py`).
  - Mũ thợ lặn gốc có tấm vuông bên trái và núm bên phải: chưa làm.
- **1/12/2026 — Tấm vuông, núm, huy hiệu**: mũ thợ lặn thêm tấm kim loại vuông có khía bên TRÁI (gốc), vòng nối đồng + đĩa bên PHẢI, núm lục giác (cylinder 6 cạnh) + dây cáp lên đỉnh; mũ nhọn thêm huy hiệu (đĩa vàng + vòng viền + hai cánh nhỏ). Bài học: (a) trái/phải nhìn theo KHUNG HÌNH — đối xứng hai bên là sai, gốc mỗi bên một chi tiết khác nhau; (b) chi tiết nhỏ phải đủ lớn mới sống sót qua độ phân giải 540×960 và nhòe nền (huy hiệu bán kính ≈ .19 R); (c) hai cánh huy hiệu quá rộng trông như cánh máy bay — gốc chỉ nhỏ, giữ ≈ .18 R; (d) kiểm cả cận mặt lẫn khung phim vì ở cỡ khung phim chi tiết gần như chỉ còn là một chấm.
- **1/12/2026 — Khăn và đạo cụ**:
  - **Khăn là hoạ tiết PHẲNG, không phải ống 3D**: gốc là cổ chữ V rộng ngang vai + đuôi khăn rủ giữa ngực có nếp gấp (vàng, `rb`); khăn đỏ `mar3` có viền ren trắng hình vỏ sò. Vẽ trong `bodies.py` (khối 3D ống cũ đã bỏ). Phải vẽ SAU cúc áo (nếu không cúc đè lên đuôi khăn) và TỤT XUỐNG dưới cằm (`NS = NECK − .14`) vì đầu chồng lên thân .2 D — vẽ đúng mép cổ thì bị đầu che mất.
  - **Thân có sọc + hoạ tiết**: `mat_toon(stripes=…, tex=…)` dùng được cùng lúc (sọc làm nền, hoạ tiết phủ lên).
  - **Cờ-lê ống**: cán be + tay nắm ĐỎ phía dưới + đầu xám-be có hàm khía tối. **Búa**: đầu ĐEN (mặt trên có vệt xám) trên cán gỗ nâu (trước đó đầu xám sáng, sai).
  - **Vị trí cầm**: tay nắm GIỮA cán, không nắm đầu dưới cùng (trước đó tay nắm gốc cán nên đầu cờ-lê vọt lên trên đầu nhân vật). Độ lệch `off = (0, −.01, −.15)` cho cờ-lê, −.07 cho búa.
  - **Đạo cụ gồm nhiều khối phải giữ lệch x**: code cũ chỉ lấy z tương đối, làm hàm cờ-lê dính vào cán; nay lấy cả `r[0]`.
- **1/12/2026 — Trang phục + độ BÓNG (người dùng nhận xét "nhân vật gốc nhìn cứ bóng bóng")**:
  - **Độ bóng là đặc điểm nhận diện**: gốc nhìn như nhựa bóng — chuyển sáng-tối MỀM (không 3 bậc cứng), có quầng sáng mềm ở phía đèn trên đầu và thân. Làm bằng `mat_toon(smooth=True, gloss=GLOSS)`: `smooth` đổi ramp CONSTANT → LINEAR (e[1]=.34, e3=.78); `gloss` = smoothstep theo (pháp tuyến · hướng sáng) pha ấm trắng (`GLOSS=((−.5,−.62,.6), .55, .96, .60)`). Áp cho da đầu và thân; mũ vẫn dùng `shine` + chia đôi cứng (gốc mũ len chia đôi dọc, còn đầu/thân thì mềm). Phải bỏ `half` khỏi đầu/thân khi dùng `smooth`.
  - **Viền ấm (`rim`) trên thân** làm các mảnh trắng (cổ áo) ngả hồng như "nanh" → tắt `rim` cho thân (`rim=False`), gloss đã đủ.
  - **Vai/tay áo**: gốc KHÔNG có vai áo hay tay áo (tay là dây đen mọc thẳng từ cạnh thân) → không thêm; ghi lại để khỏi tốn công lần sau.
  - **Giày**: gốc chân kết thúc bằng đầu tròn đen, không giày → khối đen nhỏ hiện tại đã khớp.
  - **Áo blazer** của `rb` (xám) và `off` (xanh lá): thêm ve áo kẻ viền + nắp túi (`lapel`, `pockets`); phần sơ-mi trắng chỉ vẽ khi có `collar_w` (nếu không, ve áo hở ra màu da).
  - **Không lấy màu áo từ khung gốc tối** (khung thiếu sáng làm màu thấp hơn thật nhiều); so bằng mắt cạnh nhau cùng độ sáng.
- **1/12/2026 — Màu bị nhạt (người dùng nhận xét)**: ĐO trước khi sửa (`HSV` trên mặt nạ màu của từng áo/mũ ở cùng khung gốc và 3D). Kết quả: 3D SÁNG hơn gốc 30–60% (V trung bình .26–.37 so với .18–.21) và màu nhân vật ít bão hoà ở cảnh ấm; da gốc ấm kem còn da 3D xám lạnh. Cách sửa:
  - Giảm sáng toàn khung ở hậu kỳ (`EXPO=.80`), tăng tương phản (1.16) và bão hoà theo từng loại màu cảnh (`SAT`: warm 1.22, dim 1.16, cold 1.10, teal 1.06). Gốc tối hơn nhiều so với cảm giác ban đầu.
  - Màu vật liệu nhân vật sâu hơn: `_rich(c, s=1.0, v=.92)` (bản đầu `s=1.20` làm quá đà: bão hoà .98 so với gốc .89 → phải hạ). Cảnh báo: tăng bão hoà ở cả vật liệu LẪN hậu kỳ thì cộng dồn, chỉnh một nơi rồi đo lại.
  - Da ấm: ramp da `shadow=(.84,.72,.62)·màu`, `mid=(.96,.90,.80)`, vùng sáng rộng `ramp_pos=(.14,.46)`; quầng bóng giảm (`GLOSS` .60 → .36) vì pha trắng làm nhạt.
  - **Lỗi ngả hồng của hoạ tiết trắng** (cổ áo `off`): hệ số tối của hoạ tiết (`tex_shade`) phải tính từ màu SAU ramp nhưng TRƯỚC khi pha trắng/bóng (`shade_src`); nếu lấy sau gloss thì kênh đỏ thấp của áo xanh lá bị chia cho giá trị nhỏ → hoạ tiết trắng nhân lên và ngả hồng.
  - **Đo cho từng khung cùng thời điểm**; không so màu áo giữa các cảnh tối khác nhau.
- **1/12/2026 — Hạ màu từng áo + cảnh văn phòng "BACK," (người dùng so khung gốc/3D)**:
  - Bước 2 của "màu nhạt": chỉnh bão hoà TỪNG nhân vật bằng `sat` trong `SPEC` (mar2 .80, div2 .68, off .74, div1 1.06) sau khi đo lại: bão hoà mar2 .50 (gốc .48), rb .88 (.89), độ sáng khung lệch ±.03 (trước lệch +.1). Đo xong mới chỉnh, không đoán.
  - **Khung "BACK," lệch gốc ở NHIỀU thứ, không chỉ màu**: (1) cỡ và vị trí đầu (đo hd ≈ 245 px, tâm ≈ (.40, .36)); (2) bàn: gốc là bàn NHỎ ở góc dưới phải, đỉnh bàn thấp hơn đầu ≈ .56 m — mình đặt bàn gấp 3 cỡ nên che hết thân; (3) độ nhoè: `fstop` kẹp 1.3 làm mặt nhân vật nhoè nát trong khi gốc nét → thêm `vanphong` vào nhóm cảnh cần nét (`fstop` 3.2); (4) thân nhân viên văn phòng gốc HẸP hơn (≈ .68 D, so với .88) → `wf=.80` riêng; (5) cảnh tối hơn → thêm tham số `expo` cho từng cảnh (`shot(expo=.74)`), hậu kỳ nhân với `EXPO`; (6) tay đưa ra sau bàn thay vì cong ra ngoài (`arm_l/arm_r`).
  - **Cách tính vị trí vật theo khung gốc**: nửa rộng khung tại độ sâu d = .579·d mét; độ lệch dọc từ tâm đầu = (Δ phần khung) × 960/933 × d. Tính xong mới đặt, không thử-sai.
  - Người dùng gửi ảnh ghép gốc/3D là cách phản hồi nhanh nhất: ưu tiên làm theo đúng khung họ chỉ, rồi mới tổng quát.
- **1/12/2026 — Cảnh văn phòng, phần còn lệch**: (1) da xám vì chỉnh màu `COLD` (nhân 215,230,250) bóp kênh đỏ — cảnh mưa của gốc vẫn có da ấm → dùng `DIM`; đổi màu cảnh ảnh hưởng da nhiều hơn đèn; (2) mưa quá đậm: thêm loại `rainl` (110 vệt, nhẹ) cho cảnh gần, `rain` (300 vệt) chỉ cho cảnh xa/rộng; (3) nghiêng đầu: plan chưa truyền `head_roll` → thêm vào `finish()` và `sub3d_render.py` (`head_roll=.13` ≈ 7°). Mỗi tham số cử chỉ mới phải đi đủ đường: plan → `plan.json` → render → `Actor.pose`; thiếu một khâu là tham số bị bỏ qua mà không báo lỗi.
- **1/12/2026 — Bụng phình**: người dùng thấy thân quá thẳng, gốc bụng to hơn. Thân không còn là viên thuốc đều: bóp lại các đỉnh lưới theo độ cao (`BELLY=(1.08, .96)`: đáy bụng ×1.08, vai ×.96) — dáng quả lê nhẹ. Bản đầu (1.14, .92) làm vai quá nhỏ, nhìn như quả lê thật → hạ. Bóp lưới thân (`t.data.vertices`) trước khi gắn vật liệu/viền thì viền dày tự theo; hoạ tiết dán vẫn đúng vì dùng toạ độ vật thể.
- **1/12/2026 — Đáy bụng dẹt**: người dùng thấy đáy bụng quá tròn. Gốc: đáy gần phẳng, góc bo nhỏ (như hộp bo tròn), không phải bán cầu. Nén nửa cầu dưới của thân theo chiều dọc (`FLAT=.55`: các đỉnh lưới có z < đáy + bán kính được co về phía đáy). Cùng chỗ với `BELLY` trong `Actor._build_torso`. Bài học: dáng "viên thuốc" có hai đầu bán cầu là sai cho gốc — mỗi đầu cần hệ số riêng; đầu trên bị đầu che nên không cần.
- **1/12/2026 — Chân theo đáy bụng**: đổi hình thân thì PHẢI dời điểm gắn tay/chân theo. Chân gắn ở `±tw·.30`, cao `tb + tw·.05` (trước `±.22`, `+.18` — nằm vào trong thân dẹt, nên hai chân gần nhau và chui lên); bàn chân mặc định ở `±tw·.31` (trước `.25`). Quy tắc: sau mỗi lần đổi dáng thân, soi lại ba điểm nối: vai–tay, hông–chân, cổ–đầu.
- **1/12/2026 — Xuất v2 + phụ đề**: render cả phim (907 khung, 2 tiến trình, ≈ 12 phút) rồi `sub3d_post.py frames` (≈ 1 phút) + `mp4`. Khi so khung phim cuối cùng với gốc mới phát hiện **phụ đề nhóm 3 từ** ("IS THERE ANY") trong khi gốc nhóm **tối đa 2 từ** ("TAPPED IS", "THERE ANY"): sửa `groups()` còn `len(cur) >= 2`. Bài học: sau khi xuất bản đầy đủ, so ÍT NHẤT 10 khung cùng thời điểm với gốc kể cả CHỮ, không chỉ hình; cắt cảnh tại 15.0 s lệch ≈ .3–.5 s so với gốc (gốc còn cận thợ lặn "HULL," còn 3D đã sang cảnh thuyền trưởng) — chưa chỉnh mốc cắt từng cảnh theo khung gốc.

- **1/12/2026 — WEIRD TOWN: dựng 4 nhân vật 3D theo bảng mẫu người dùng gửi** (`tools/blender/wt_chars.py`, `wt_faces.py`, mẫu ở `episodes/weird-town/ref/`):
  - FLUX ra ảnh toàn thân liền khối → người dùng bác vì KHÔNG RIG được. Nhân vật phải là các bộ phận riêng (đầu, thân, tay, chân, nón, phụ kiện) dưới một Empty gốc.
  - Lần 1 đoán tỉ lệ → chân quá dài, thân quá rộng, tay chân mảnh xám. Cách đúng: ĐO bảng mẫu (Bob: đầu Ø1, thân .48×.68, chân .95, tay chân dày ≈ .06 D, nắm tay Ø.2, giày dài .45 D, tổng ≈ 2.5 D) rồi ghép ảnh render cạnh crop mẫu.
  - Lỗi lặp: vật nhỏ đặt BÊN TRONG quả cầu đầu (tóc Grumpy) thì không thấy → đặt tâm ở ~0.9–1.0 R. Tay chân đen bị xám vì ramp toon: dùng màu ≈ (.02,.017,.026).
  - Đường dẫn ra của Blender phải tuyệt đối (`D:/...`), tương đối bị lưu vào `C:\output`.

- **1/12/2026 — WEIRD TOWN: chất liệu đất sét + chi tiết nhỏ**: (1) đổi toon → Principled (SSS nhẹ, coat mỏng, noise bump) + ánh sáng chính lớn ấm/bù lạnh/viền sau, bóng chân bằng đĩa gradient PNG (Blender KHÔNG có PIL: tạo PNG bằng python ngoài). (2) Nền trắng mà ánh sáng dịu: world = Mix(Is Camera Ray: trắng, môi trường xám xanh). (3) Màu toon cũ phải hạ `c**1.6` khi chuyển sang ánh sáng thật, nếu không bị lạt. (4) Gán `obj.scale = (...)` GHI ĐÈ kích thước hộp (box dùng scale làm size) → phóng to 1 m; muốn to thêm phải NHÂN scale cũ.

- **1/12/2026 — WEIRD TOWN: dựng bám mẫu TỪNG CHI TIẾT** (người dùng: "giống đến từng chi tiết, vì là nhân vật chính cả mạch"): (1) KHÔNG đoán tỉ lệ bằng mắt: cắt crop mẫu, kẻ lưới đỏ phóng 2–3 lần, đọc toạ độ sheet (px) của từng bộ phận rồi đổi sang mét `X=(x-ox)*sc, Z=(sàn-y)*sc` (`Ch` trong `wt_chars.py`). (2) Mặt trong mẫu LỆCH PHẢI tâm đầu (~+.14 D, mắt trái ngay tâm, mắt phải +.28 D) — phải bắt chước, không đối xứng. (3) Tay dày ≈ .07 D, chân ≈ .05 D, nắm tay Ø.2 D, giày dài .3 D chĩa ngang, nửa trứng đáy phẳng (`shoe_dome`, cắt bằng bmesh bisect). (4) Xoay hộp/quai trong mặt phẳng x-z phải quanh trục **Y**, không phải Z. (5) `bevel` trên hộp mỏng bị kẹp theo bề dày → màn hình Beep phải dựng bằng mesh chữ nhật bo góc (`screen_mesh`). (6) So từng nhân vật bằng `python tools/blender/wt_compare.py <nv>` (mẫu | mặt trước | 3/4).

- **1/12/2026 — WEIRD TOWN: bảng các góc nhìn người dùng gửi (`episodes/weird-town/ref/turnaround-sheet.png`)**: mẫu có HAI tư thế khác nhau — ảnh lớn (tư thế "hero": chống hông/khoanh tay, mặt lệch) và bảng 7 góc (Front, 3/4 Front, Left, Back, 3/4 Back, Right, 3/4 Right: đứng chuẩn, tay buông, mặt cân giữa). Dựng cả hai: `POSE="hero"|"turn"` trong `wt_chars.py`, texture mặt trung tính `<nv>-<cảm xúc>-n.png` (`NEUTRAL` trong `wt_faces.py`). Chạy `blender -b -P tools/blender/wt_chars.py -- D:/.../output/wt turn` rồi `python tools/blender/wt_turn_cmp.py` (hàng trên mẫu, hàng dưới bản dựng). Lỗi gặp: decal mặt chỉ phủ nửa trước nên mặt nạ Shadow/gọng kính Grumpy phải có phần sau/bên bằng `band_shell` và càng kính; dải mặt nạ phải bắt đầu từ y>0 để nối liền với decal.

- **1/12/2026 — WEIRD TOWN: mặt nạ liền + hoodie + tóc + Beep**: (1) Mặt nạ/dải màu quanh đầu: đừng dựng hình học riêng + decal (luôn có khe nối ở rìa 90°); nhuộm bằng nút vật liệu theo toạ độ z của vật thể (`clay(ring=(z_dưới, z_trên, màu))`) rồi mới dán decal mắt/miệng lên trên. (2) Hoodie: hình thang loe (`cone` + bevel) + gấu gân (`ribs`) + vòng mũ trùm (torus) + tay áo (ống) + cổ tay (torus) tốt hơn hộp bo. (3) Tóc xoáy: các lớp elip dẹt chồng, mỗi lớp xoay/lệch dần, chóp cong. (4) `bevel` quá lớn (≥ .36 D) làm đầu hộp thành elip + vệt nhăn; giữ ≤ .30 D. (5) Màn hình Beep: mép tấm nhô ra ở góc bên vì phần phẳng của đầu hẹp hơn tấm — lùi tấm vào sát mặt đầu.

- **1/12/2026 — WEIRD TOWN: bộ biểu cảm theo mẫu**: mỗi nhân vật có 6 biểu cảm riêng trong bảng (Bob: Normal/Serious/Happy/Surprised/Angry/Sad; Shadow: Normal/Smirk/Suspicious/Surprised/Angry/Laughing; Grumpy: Normal/Angry/Annoyed/Surprised/Thinking/Tired; Beep: Happy/Excited/Sad/Surprised/Angry/Confused). `wt_faces.py` sinh 15 tên × 2 (lệch/cân giữa), tên lạ rơi về normal. Xem: `blender -b -P tools/blender/wt_chars.py -- D:/.../output/wt expr` -> `output/wt/<nv>-ex-<tên>.png`. Shadow cười: bỏ vòng mặt nạ (`ring=None`). Tóc xoáy: metaball cho ra khối nón nhọn (sai), dùng elip dẹt chồng lớp tốt hơn.

- **1/12/2026 — Grumpy mất viền đen quanh đầu (người dùng phát hiện, đầu nhìn chói)**: nguyên nhân: đổi chất liệu đầu bằng `materials.clear()` rồi `append` làm mất khe vật liệu thứ 2 mà viền (Solidify, `material_offset`) cần. Cách đúng: gán `materials[0] = chất liệu mới`, KHÔNG xoá cả danh sách. Sau mỗi lần đổi vật liệu phải xem lại viền ở ảnh.

- **1/12/2026 — WEIRD TOWN: rig + núm đổi mặt**: (1) `wt_rig.py`: 20 xương/nhân vật, tay chân gán trọng số mượt theo đường ống, phần còn lại gắn cứng vào xương (`parent_type=BONE` cần `matrix_parent_inverse` = nghịch đảo (bone.matrix_local · dịch theo length)). Điểm xoay cổ phải lấy từ KHUNG BAO của đầu, KHÔNG từ `location` (hộp bị bake vị trí vào mesh → Beep rớt đầu). (2) Đổi mặt: atlas 4x4 (15 ô theo `EMO_LIST`) + nút Attribute (OBJECT, `["face"]`) đọc thuộc tính của chính đối tượng; thuộc tính được driver từ Empty `<nv>_face`. Driver đọc thẳng từ đối tượng ARMATURE không chạy (cây phụ thuộc, đầu là con của xương) → dùng Empty riêng, đặt keyframe cho `<nv>_face["face"]`. Driver trên Value node trong node tree cũng không áp dụng.  (3) Cycles: viền Solidify phải trong suốt với mọi tia trừ tia máy quay, và `use_backface_culling` không có tác dụng; SSS bán kính lớn làm vật đen.

- **1/12/2026 — WEIRD TOWN: khẩu hình (lip-sync)**: (1) Miệng là LỚP riêng trong chất liệu đầu (atlas 4x2 ô = 8 viseme MBP/AI/E/O/U/FV/L/REST, mỗi ô gồm miếng da che miệng của biểu cảm nền + hình miệng), hiện khi `<nv>_face["talk"]=1`, ô chọn bằng `["mouth"]`; miếng da phải đúng màu da (sRGB của màu đầu). Beep: miệng là dải sáng trên màn hình (độ sáng phát = 1 + 1.8·độ chói). (2) `tools/wt-lipsync.py` (numpy/scipy, không cần văn bản): năng lượng + ZCR + formant F1/F2 bằng LPC -> viseme từng khung; năng lượng tụt giữa lời -> MBP; ma sát -> FV; làm mượt giữ ≥2 khung. (3) `wt_lipsync.py`: keyframe `mouth`/`talk` CONSTANT mỗi khung + idle chạy song song (`key_cycle(step=2)`), Blender tự ghép tiếng vào mp4 (sequencer `new_sound` + FFMPEG, không cần ffmpeg ngoài). (4) Không có ffmpeg trên PATH: dùng `.venv-tts/.../imageio_ffmpeg` để xem thông tin video; cv2 đọc khung để kiểm.
- **2/12/2026 — EP01 khung dọc 9:16 + thử ghép nền tĩnh (s01-03, CPU Ryzen 7 7445HS, 1080×1920, 24 mẫu)**: (1) Khung dọc: `sbl.camera` đặt `sensor_fit="VERTICAL"`, `sensor_height=36·9/16` để giữ góc nhìn DỌC như khung ngang (không thì nhân vật nhỏ đi một nửa); phải chỉnh lại camera từng shot (máy gần hơn, ngắm thấp, chừa ~25% đáy cho phụ đề) — đã làm s01-02/03 (`PORTRAIT` trong `wt_ep01_s01.py`). 1080×1920 có cùng số điểm ảnh với 1920×1080 nên KHÔNG nhanh hơn. (2) Thời gian đo: render đầy đủ ≈ 106–125 s/khung (shot cận Bob); Bob riêng + nền ẩn ≈ 85 s; Bob riêng + nền `holdout` ≈ 106–118 s → ghép nền tĩnh chỉ nhanh hơn ~30%, không đáng. (3) Lỗi shadow catcher: ánh sáng sảnh đồn đến từ vật PHÁT SÁNG đã bị che mặt nạ → sàn/bậc thềm quanh Bob ra ĐEN đặc trong lớp ghép; ngoài ra có viền sáng mảnh quanh nhân vật. Kết luận: bỏ hướng ghép nền tĩnh ở cảnh này; thử GPU (RTX 3050 4 GB) trước. (4) Ước tính CPU: 840 khung scene 01 ≈ 28 giờ; cả tập (9.360 khung) ≈ 300+ giờ → không thực tế. Mã thử còn lại: `WT_LAYER=plate|char`, `WT_MASK`, `tools/wt-ep01-compose.py`.

## F. VIỆC CÒN TỒN (cập nhật 1/12/2026 — WEIRD TOWN; xoá mục khi xong)
**Nhân vật (so với mẫu, đo bằng mắt)**
- Tóc xoáy Grumpy: giống nón hơn cuộn đất sét; chưa có nếp xoắn lớn, chân tóc còn ranh giới với đầu.
- Đầu Bob còn trắng phẳng (mẫu ngả lilac hồng); nón Bob chưa mềm như bê-rê của mẫu; vai áo còn khối.
- Hoodie Shadow chưa có nếp vải mềm và mũ trùm phồng như mẫu; mặt nạ đã liền nhưng mỏng hơn mẫu ở góc bên.
- Beep: đầu/tai chưa tròn mềm như mẫu; màn hình nhô nhẹ ở góc bên.
- Mặt chỉ dán nửa trước đầu: nhìn ngang/sau không có mặt (mắt, miệng).
- Biểu cảm còn thiếu chi tiết: Grumpy "Thinking" chưa có tay chống cằm; Bob "Sad" chưa có nước mắt; Beep "Confused" chưa có dấu hỏi.
- Chất liệu: bóng/mềm còn kém mẫu; hạt nhiễu ở vùng tối trong Cycles.
**Rig / hoạt ảnh**
- Tư thế hero (chống hông, khoanh tay) chưa có xương.
- IK chưa dùng: chân trượt khi chạy/đi tại chỗ; chưa có chu kỳ chạy/đi tịnh tiến theo nền.
- Chưa xem chuyển động thật, chỉ ảnh tĩnh; chưa nghe video bằng tai.
**Giọng / khẩu hình**
- Khẩu hình theo chữ căn âm tiết bằng năng lượng nên có thể lệch vài khung; âm "l" và "ô" ít xuất hiện; độ há miệng chưa theo âm lượng; biểu cảm chưa đổi theo cảm xúc lời nói.
- Bob đọc "Ơ khoan" thay "À khoan"; chưa có ASR độc lập ngoài Gemini để kiểm lời.
**Chung**
- Chưa có phông thị trấn, kịch bản, cảnh phim hoàn chỉnh.
- Cần tránh: gán `obj.scale` ghi đè kích thước hộp; `materials.clear()` làm mất viền đen; driver đọc thẳng từ armature không chạy (dùng Empty `<nv>_face`).

### Thị trấn Blender (1/12/2026)
- Hàng nghìn vật dựng bằng `bpy.ops` primitive: >10 phút → dùng `bmesh.ops.create_*` (15 s).
- Gạch tường sọc dọc: texture phải dùng toạ độ 2D (x+y, z).
- Camera bị cây chắn: thêm vùng cấm cây quanh tầm nhìn; khoảng cách máy cho công trình ≈ 25 m, tiêu cự 30.
- Nội thất (1/12): máy quay đặt ngoài phòng hở mặt → thấy trời phía trên: kéo dài sàn/trần/tường bên. Ghi chú/ghim đặt trùng mặt bảng → đen (z-fight): đặt trước mặt bảng ≥ 0,03 m. Đèn Cycles 700 W/phòng cháy sáng → ~260 W + trời 0,45.
- Sửa mã Blender bằng sed/python mà thiếu dấu ngoặc → Blender báo SyntaxError nhưng ảnh cũ vẫn nằm đó: luôn kiểm giờ sửa ảnh/đọc lỗi `SyntaxError` trước khi tin ảnh. Hai hộp đường chồng cùng độ cao gây ô đen → lệch độ cao hoặc tách đoạn.
- Thị trấn (1/12): đặt camera bằng toạ độ thế giới ước chừng sai nhiều lần; dùng hàm đổi toạ độ cục bộ→thế giới (`L2W`). Vật dựng bằng hàm trả G ngoài công trình phải được gắn cha vào nhóm công trình. So sánh với mẫu của người dùng: mẫu là tranh AI dày chi tiết, khối đơn giản chỉ đạt ~40–55%.
- EP01 Scene 01 (1/12): Gemini TTS đọc LẶP câu 4–5 lần liền nhau (22 s cho câu 3 s) dù bản chép chữ chỉ ra một câu → cắt theo khoảng im lặng > 0,4 s, lấy lần đầu khi các đoạn dài gần bằng nhau. `re.sub` với `[^)]*` hỏng khi có ngoặc lồng (VIEWS không đổi) → thay chuỗi chính xác. Thêm cửa bản lề phải kèm ô cửa rỗng phía sau, không thì cánh mở ra thấy tường.

### Chuyện Tôi Kể, dây chuyền ảnh tĩnh qua đêm (3/12/2026)
- Gemini gói miễn phí: model ảnh có hạn mức 0 (limit: 0) nên không tạo được ảnh; TTS dùng được nhưng hạn mức NGÀY chỉ cỡ vài chục lượt/khoá/model (hết sau ~165 câu trên 9 khoá, reset ~12 giờ). Đừng giao cả loạt 10 tập cho Gemini TTS; chuẩn bị VieNeu dự phòng từ đầu (clip mẫu mỗi giọng).
- Ảnh: FLUX schnell fp8 qua ComfyUI ở C:\AI (RTX 3050 4GB, ~37 giây/ảnh 1344x768, `--lowvram`). Không có ảnh tham chiếu nên giữ nhân vật bằng khoá `desc_en` chép nguyên văn vào mọi prompt; vẫn lỗi lẻ (cảnh có hai Bạch Tuyết ở tập 4).
- `pip install` trong shell này chạy vào `.venv-tts` (PATH có venv trước): cài diffusers nâng huggingface-hub lên 2.x làm hỏng VieNeu. Khắc phục: `huggingface-hub>=0.34,<1.0`. Lần sau dùng `python -m pip` có chủ đích hoặc venv riêng.
- Dây chuyền: `tools/ctk-all.py` (ảnh | giọng | dựng song song), dữ liệu `episodes/chuyen-toi-ke/epNN/spec.json` (`SPEC-FORMAT.md`, `tools/ctk-validate.py`), dựng `tools/ctk-render.py` (1080p 24fps CRF18, phụ đề, nhạc tổng hợp `ctk_sfx.py`). Tập 1 giọng Gemini; tập 2-10 giọng VieNeu nhân bản clip mẫu Gemini (`episodes/chuyen-toi-ke/_voices/`, thiếu thì đổi cao độ từ giọng cùng giới).
- CHƯA nghe được giọng, CHƯA xem chuyển động: chỉ kiểm khung mẫu, thời lượng, mức âm lượng.

### Chuyện Tôi Kể EP01: làm lại hình cho hài (3/12/2026)
- Lỗi cũ: 16 ảnh cho 51 shot (một ảnh lặp 3–6 lần), mặt dễ thương bình thường nên đọc như truyện thường. Cách đúng: mỗi câu/cụm câu một ảnh diễn đúng lời (83 ảnh/83 shot), prompt nêu gag cụ thể (mắt lồi, hàm rơi, mồ hôi bắn, mũi Pinocchio, Bà phỏng vấn Sói), thêm chuyển động `punch` cho câu chốt. Bảng ảnh và prompt: `episodes/chuyen-toi-ke/ep01/build-spec.py`.
- FLUX schnell hay lỗi: hai đầu/hai mõm/hai chổi khi prompt nhắc "bức tranh có Sói" mơ hồ → thêm "only one wolf", "single"; chữ lộn xộn khi có bảng/biển → "no signs, no text, plain wall"; dấu bản quyền ("©…") lọt vào ảnh khi nền trơn → "no watermark, no logo"; mặt méo khi cầm vật giơ cao → "upright head, normal anatomy, medium full shot". Mỗi lần tạo lại chỉ cần xoá PNG lỗi rồi chạy `ctk-images.py ep01 --seed <mới>` (bỏ qua ảnh đã có). Luôn xem bảng ghép TOÀN BỘ ảnh, không chỉ vài ảnh đầu.
- Giọng tập 1 là Gemini (Charon/Puck/Algenib/Gacrux/Sulafat; 47 câu model 3.1 + 44 câu model 2.5), lệch quy tắc "một giọng kênh".
- Nhân vật vẫn lệch giữa các cảnh (mũ trùm lên/xuống, áo choàng đỏ/cam, lông Sói) vì FLUX không có ảnh tham chiếu. Chuẩn bị LoRA SDXL: `tools/ctk-lora-data.py` (cắt 4 bảng chuan/ + đầu cận mặt → 118 ảnh, từ khoá ctkti/ctksoi/ctkba/ctkme) và `tools/ctk-lora-kaggle.py` (huấn luyện + tạo 83 cảnh bằng LoRA). Đẩy lên Kaggle bị từ chối: HẾT 30 GIỜ GPU/TUẦN → chờ reset rồi chạy `push` + `kaggle-xep-hang.sh toon-ctk-lora output/ctk-lora/kernel`. CHƯA có kết quả LoRA nào.

### Giọng LoRA từ Gemini 3.8 (3/12/2026)
- **Gemini 3.8 TTS đọc to MỌI chỉ dẫn/tiền tố** ("Say …:") và trả HTTP 400 với `systemInstruction` → chỉ gửi LỜI TRƠN; cảm xúc điều khiển bằng cách viết câu + dấu câu. Thử prompt ở model khác (3.1 nghe lời "Say…"), không thử trên 3.8 (hạn mức mỗi key có hạn, reset 15:00 giờ VN).
- Kiểm clip bằng faster-whisper "small" chạy máy (`local_files_only=True`, HF_HUB_OFFLINE=1, đưa mảng numpy 16 kHz), vì model chép chữ của Gemini hay 503. Bỏ clip lệch lời/độ dài; 2 clip hỏng liên tiếp thì dừng.
- Dữ liệu: `tools/ctk-lora-giong.py` (câu từ spec tập, hoặc `--ngan-hang` theo `emotions/giong-cam-xuc.json`, 36 câu/12 nhóm cảm xúc). Kho 100 → 136 clip (9,6 phút), đợt cuối 36/36 clip đạt.
- Huấn luyện: eval loss thấp nhất quanh epoch ~10; v2 dùng 12 epoch, 121 clip hợp lệ (15 bị bỏ), eval 4,455. Độ khớp whisper 5 mẫu v1 → v2: 0,79/0,73/0,93/0,67/0,67 → 0,88/0,91/0,87/0,81/0,67 (TB 0,76 → 0,83). Còn sai "căn hậu", "xói", "nhà heo". Chưa nghe bằng tai: cần người nghe chấm nhấn nhá/cảm xúc.
- Kaggle: job cần `os.makedirs("/kaggle/tmp")`; train SDXL fp16 cần `--mixed_precision=fp16` truyền cho train.py.

### Giọng: tham chiếu cảm xúc, 3.1 vs 3.8, hậu kỳ nhấn nhá (3/12/2026)
- VieNeu v3 Turbo: `style` bị bỏ, cảm xúc đi theo audio THAM CHIẾU (`infer(text, ref_audio=…)`); chỉ có 3 nhãn không lời `[cười]/[thở dài]/[hắng giọng]`, nhãn kiểu `[giận]` không hoạt động. Mặc định `make_voice` lấy file đầu theo tên (không phải file mình nghĩ) → chỉ định tham chiếu rõ ràng.
- Thử 8 tham chiếu cảm xúc (`tools/lora-ref-thu.py`): tốc độ 3,0–4,4 chữ/giây, F0 giữa 167–256 Hz đổi theo; người dùng chấm LoRA ~6/10, clip Gemini 3.8 theo thư viện biểu cảm ≥ 8/10, và thích 3.1 (có chỉ dẫn cảm xúc, `tools/ctk-so-sanh-31-38.py`) hơn 3.8. Hạn mức 3.1 cũng thấp (~14 clip/ngày/11 key), cờ khoá cả hai model reset 15:00.
- Gemini ảnh: key chỉ gói miễn phí, hạn mức ảnh = 0 (HTTP 429, `FreeTier limit: 0`).
- `tools/ctk-nhan-nha.py` (thêm nghỉ + nhấn từ theo dấu câu/tone): người dùng nghe `voice_hk` ≈ bản gốc gần 100% → luật thô, tác động nhỏ, KHÔNG áp dụng cho cả tập; muốn nhấn nhá thật thì làm ở dữ liệu/LoRA.
- Kaggle: `kaggle kernels logs -f <slug>` xem log trực tiếp khi RUNNING (không có `-f` thì rỗng); `| tail -N` sau lệnh train che mất tiến độ; `kernels output` không lấy được gì khi đang chạy.

### LoRA ảnh nhân vật SDXL (Kaggle T4) — thất bại (3/12/2026)
- 1500 bước × tích luỹ 4 ở 768px trên T4 mất 13.600 s (≈3,8 giờ) — không phải 2,5 giờ như ước; mốc dừng 80 phút tính từ đầu job nên bước sinh 83 cảnh bị bỏ (chỉ có 6 ảnh thử). Lệnh train có `| tail -40` nên không thấy tiến độ. Lần sau: đo tốc độ trước, đặt hạn giờ cho BƯỚC TRAIN, bỏ `tail`, tách train/sinh ảnh thành hai kernel.
- Kết quả: từ khoá ctkti/ctksoi/ctkba/ctkme KHÔNG tạo đúng nhân vật (Sói ra thành người đàn ông mặc tạp dề, Bà/Mẹ ra đầu bếp, đám đông mặt người) → 118 ảnh crop quá ít/không đủ đa dạng để học 4 nhân vật; không dùng cho ep01, giữ ảnh FLUX.
- Gemini ảnh: key gói miễn phí có hạn mức ảnh = 0.
- Kaggle CLI trên Windows: đặt `PYTHONIOENCODING=utf-8 PYTHONUTF8=1` khi `kernels logs/output`, nếu không lỗi `charmap` cắt cụt log; `kaggle kernels push` có thể treo → `timeout 120` trong xếp hàng.
