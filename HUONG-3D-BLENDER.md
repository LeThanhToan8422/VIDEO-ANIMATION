# 3D BLENDER cho WEIRD TOWN — ĐỌC FILE NÀY ĐẦU TIÊN KHI MỞ PHIÊN MỚI (cập nhật 1/12/2026)

Dự án: kênh hài "Thị trấn kỳ quái" với 4 nhân vật 3D đất sét có xương: **BOB, SHADOW, MR. GRUMPY, BEEP**. Hồ sơ nhân vật (tính cách, giọng, quan hệ, gag): `WEIRD-TOWN.md`. Quy trình bám mẫu: `HUONG-LAM-NHAN-VAT.md`. Bài học kỹ thuật chi tiết: `KINH-NGHIEM-LAM-VIDEO.md`.
(Dự án film-submarine "sub3d" và mọi thứ cũ đã xoá 1/12/2026.)

## 1. Môi trường
- Blender 4.2.3 portable: `.tools/blender-4.2.3-windows-x64/blender.exe` (`.tools/` trong `.gitignore`; mất thì tải `https://download.blender.org/release/Blender4.2/blender-4.2.3-windows-x64.zip` giải nén vào `.tools/`).
- Chạy ngầm (Git Bash), đường dẫn ra TUYỆT ĐỐI (tương đối sẽ lưu vào `C:\output`): `.tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/<script>.py -- D:/Projects/VIDEOS-2D-ANIMATION/output/wt [tham số]`. **Blender không có PIL**: ghép ảnh làm bằng Python thường (`wt_compare.py`, `wt_turn_cmp.py`, `wt_pose_sheet.py`, `wt_run_sheet.py`).
- Python hệ thống có numpy/scipy/cv2/PIL (phân tích giọng, ghép bảng). ffmpeg không có trên PATH: dùng `.venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe`; Blender tự ghép tiếng vào mp4 (sequencer `new_sound` + FFMPEG).
- Render: EEVEE (nhanh, phẳng) mặc định; **`WT_CYC=1` = Cycles CPU** (bóng mềm, ánh sáng bật nảy, ~17 s/ảnh 640×900 ở 64 mẫu); `WT_SAMPLES`, `WT_LGAIN` (mặc định .5), `WT_WGAIN` (.35).
- Thư mục `output/` bị `.gitignore`: sản phẩm render chỉ ở máy. `output/wt/` hiện giữ video, GIF, bảng tổng hợp, `*_rig.blend`, `giong/`.

## 2. Mã nguồn (`tools/blender/`)
- `sbl.py` — thư viện chung (chạy TRONG Blender): reset/render/máy quay/đèn, `mat_black` (viền đen vỏ lộn, tương thích Cycles), `curve_line`… Quy ước: máy quay nhìn +Y, nhân vật quay mặt -Y; X phải, Z lên; mét; D = đường kính đầu = 0,4 m.
- `wt_chars.py` — dựng nhân vật: `build(tên, loc, yaw, emo)`; bộ phận rời dưới Empty `<nv>_root`. `POSE = "hero"` (ảnh lớn của mẫu) hoặc `"turn"` (đứng chuẩn, tỉ lệ bảng góc nhìn, dùng cho rig); `ATLAS = True` (mặt đổi được bằng atlas). Tọa độ dựng theo ẢNH MẪU (`Ch`: `X=(x-ox)*sc`, `Z=(sàn-y)*sc`, `REMAP` co giãn chân/thân khi `turn`). Vật liệu `clay()` (Principled mềm, bump, `ring` (mặt nạ Shadow), `spiral`/`ribs`, atlas mặt + lớp miệng). Lệnh: `... -- <ra> [bob|shadow|grumpy|beep] [turn|expr|big|front]` (mặc định ảnh `front` + `q34`; `turn` 7 góc; `expr` 6 biểu cảm; `big` ảnh lớn).
- `wt_faces.py` (Python thường) — texture mặt PIL: 15 tên biểu cảm (`EMOS`) × bố cục lệch/cân giữa (`-n`), atlas 4×4 `<nv>-atlas.png`, atlas miệng 4×2 `<nv>-mouth-atlas.png` (8 viseme). Chạy: `python tools/blender/wt_faces.py` → `episodes/weird-town/tex/`.
- `wt_rig.py` — gắn xương (20 xương: root, hips, spine, head; tay 3 đoạn, chân 3 đoạn; IK `ik_hand_*`, `ik_foot_*` với núm `ik_arms`/`ik_legs` trên armature). Tay chân gán trọng số mượt, phần còn lại gắn cứng vào xương. **Núm đổi mặt/miệng nằm ở Empty `<nv>_face`**: `face` 0..14 (`EMO_LIST`), `mouth` 0..7, `talk` 0/1 (driver từ Empty; driver đọc thẳng từ armature KHÔNG chạy).
- `wt_pose.py` (chạy/ngồi/nhảy), `wt_run.py` (chu kỳ chạy 8 khung), `wt_walk.py` (đi bộ 8 khung), `wt_idle.py` (đứng nói chuyện 16 khung, có đổi mặt): keyframe thật, lặp. Ghép bảng + GIF: `python tools/blender/wt_run_sheet.py [run|walk|idle]`, `wt_pose_sheet.py`.
- `wt_lipsync.py` — video nói chuyện có tiếng: `... -- <ra> <wav> <json> [nv...]` → `lipsync-<nv>.mp4`.
- So sánh với mẫu: `wt_compare.py <nv>` (mẫu | mặt trước | 3/4), `wt_turn_cmp.py` (7 góc).
- Ngoài Blender: `tools/wt-giong.py` (giọng thoại Gemini Fenrir + cao độ từng vai → `output/wt/giong/<vai>.wav`), `tools/wt-lipsync.py` (viseme theo âm thanh: năng lượng, ZCR, formant LPC), `tools/wt-lipsync-chu.py <wav> "<lời>"` (viseme theo CHỮ: căn âm tiết vào đường năng lượng, chữ Việt → viseme). Cả hai ra JSON `{fps, frames:[[talk, mouth]…]}`.

## 3. Trạng thái (1/12/2026)
**Xong:** 4 nhân vật dựng theo số đo mẫu (ảnh lớn + bảng 7 góc), 6 biểu cảm/nhân vật khớp bảng, chất liệu đất sét + Cycles, xương + núm IK + núm đổi mặt, tư thế chạy/ngồi/nhảy, chu kỳ chạy/đi/idle, khẩu hình theo âm và theo chữ, giọng thật của kênh cho 4 câu thử.
**Còn lệch so với mẫu (so bằng mắt, chưa đo):** tóc xoáy Grumpy giống nón hơn cuộn đất sét; đầu Bob còn trắng phẳng (mẫu ngả lilac); hoodie Shadow chưa mềm; tai/đầu Beep chưa tròn như mẫu; mặt phía bên/sau chỉ có phần dán nửa trước đầu (nhìn ngang không thấy mặt); Grumpy "Thinking" chưa có tay chống cằm; Bob Sad chưa có nước mắt, Beep Confused chưa có dấu hỏi.
**Chưa làm:** tư thế hero chưa có xương; IK chưa dùng cho chân bám sàn; khẩu hình chưa đổi biểu cảm theo cảm xúc lời/độ há theo âm lượng; chưa có phông (thị trấn: phố chính, đồn cảnh sát, tiệm Grumpy, hang Shadow), chưa có kịch bản, chưa dựng cảnh phim hoàn chỉnh; chưa xem chuyển động thật (chỉ ảnh tĩnh) và chưa nghe video bằng tai.

## 4. Việc tiếp theo (gợi ý theo thứ tự)
1. Người dùng xem video khẩu hình + bảng chạy/đi/idle, nêu chỗ lệch → sửa.
2. Phông thị trấn bằng khối cơ bản + texture, cỡ cảnh trung/rộng (CLAUDE.md mục 4).
3. Kịch bản tập thử theo `CACH-VIET-HAI.md` + `QUY-TRINH-SOAT-NOI-DUNG.md`, giọng bằng `wt-giong.py`.
4. Dựng một cảnh hoàn chỉnh: nhân vật + phông + thoại + khẩu hình + phụ đề.
5. Dùng IK cho chân bám sàn; mặt phía bên; các chi tiết còn lệch ở mục 3.

## 5. Quy tắc không đổi (CLAUDE.md)
Kaggle: QUEUED → huỷ và đẩy lại (mục 1). Bám mẫu và đo bằng lưới (mục 4.8). Báo cáo trung thực (mục 3). Ghi sổ kinh nghiệm ngay khi xong từng phần (mục 6). Khi người dùng yêu cầu commit/push: loại `.tools/`, `output/`; giữ ảnh mẫu `episodes/weird-town/ref/`.

## 6. Thị trấn (`tools/blender/wt_town.py`, 1/12/2026)
- Mẫu của người dùng: `assets/weird-town/` (weirn-town, square, square-3d, police, crazy-shop). Chạy: `WT_CYC=1 WT_SAMPLES=40 .tools/.../blender.exe -b -P tools/blender/wt_town.py -- D:/Projects/VIDEOS-2D-ANIMATION/output/wt/town police shop plaza wide` (view: wide, aerial, plaza, police, shop) → `town-<view>.png`. So mẫu: ghép `_ref-*.png | town-*.png` bằng Python thường.
- Bố cục: quảng trường + đài phun (0,0), vòng xuyến, toà thị chính + tháp đồng hồ (0,40), đồn cảnh sát (-34,8), Crazy Shop (32,8), tháp nước, nhà phố phía sau.
- Còn thiếu so với mẫu: bậc thang đồn, bụi tỉa, đĩa vệ tinh, xe cảnh sát chi tiết, biển Crazy Shop hình quả táo + giỏ hàng, mái toà thị chính chồng lấn, ánh sáng/trời chưa bão hoà như mẫu; chưa làm nội thất.
- **Nội thất đồn (`tools/blender/wt_interior.py`):** `WT_CYC=1 ... -P tools/blender/wt_interior.py -- D:/.../output/wt/interior [lobby|office|cell|evidence|all]` → `in-<phòng>.png`. Phòng là hộp hở mặt trước, sàn/trần/tường bên kéo dài `ext` về phía máy (máy quay đứng ngoài phòng ~4,7 m). Mẫu: bảng `assets/weird-town/police.png`. Chưa làm: tầng 2, nội thất Crazy Shop, phòng sau tiệm.
- Crazy Shop trong: `wt_interior.py ... shop` (khu bán hàng: quầy đỏ, kệ hàng, tủ lạnh đỏ, thảm đỏ, bảng SALE, đèn treo đỏ) và `back` (phòng sau: kệ thép + thùng, cửa xám, thang vàng, xe đẩy). Mẫu: `assets/weird-town/crazy-shop.png`.
- Toàn cảnh chuẩn = `assets/weird-town/square-3d.png` (người dùng chốt 1/12). View `aerial` (máy (0,-80,60) nhìn (0,-2,0), tiêu cự 25). Đã thêm: phố ngang y=-44 + hai hàng nhà quay mặt ra phố, mái ngói có hàng (`tile()`), rải cây/bụi ngẫu nhiên tránh đường và nhà (`PLACED`), núi xa, tương phản "Medium High Contrast".
- Hậu kỳ thị trấn: `python tools/wt-grade.py output/wt/town/town-*.png` → `-grade.png` (ấm, bão hoà, S-curve, tối góc, hạt). Đặt máy theo công trình: `L2W(P, yaw, x, y, z)` (toạ độ cục bộ → thế giới). Đạo cụ dựng trong hàm công trình phải gắn `.e.parent = g.e` (nếu không rơi ra toạ độ thế giới: lỗi rào giữa vòng xuyến).
- **Dán ảnh từ mẫu (người dùng đồng ý 1/12):** `python tools/wt-town-tex.py` cắt chi tiết từ `assets/weird-town/police.png` + `crazy-shop.png` → `episodes/weird-town/tex-town/` (khiên, biển POLICE, cửa sổ, cửa, đèn tường; biển táo CRAZY SHOP có alpha, cửa, cửa sổ, bảng SALE, hộp thư, đèn). Trong `wt_town.py` dán bằng `decal(g, tên, w, h, vị trí, alpha=False)` (tấm phẳng hướng -Y). Đã dán: đồn (5 chi tiết), tiệm (6 chi tiết). Chưa: tường, mái hiên, cây/bụi, xe, đèn đường, đài phun, toà thị chính.
- Lỗi hay gặp: `re.sub` với mẫu `[^)]*` hỏng khi tuple lồng ngoặc (cập nhật VIEWS im lặng không đổi) → sửa bằng thay chuỗi chính xác.
- **Vật rời cắt từ mẫu (tấm hướng máy quay):** `tools/wt-town-tex.py` + các lệnh cắt trong phiên 1/12 (xe: đa giác thủ công; đèn: ngưỡng tối + vùng sáng; cây/bụi/cọc/trụ nước/ghế: khoá màu xanh/đỏ/cam/trắng, không dùng GrabCut vì hỏng với vật đen trên nền tối). Đặt theo toạ độ màn hình ảnh mẫu bằng `put_plates(view, cam, lens)` + `PLATES[view] = [(tên, hộp trong ảnh mẫu, độ sâu)]` (độ sâu nhỏ hơn thì ở gần máy; tránh đặt sau bậc thang/khối khác kẻo bị che). Chỉ đúng với góc máy của ảnh mẫu.
- **Hướng 1 (chốt 1/12): vật thể dựng 3D thật, ảnh dán chỉ cho mặt phẳng.** Tấm dán vật rời (`PLATES`) mặc định TẮT (bật bằng `WT_PLATES=1` cho cảnh góc mẫu). Xe cảnh sát dựng 3D đầy đủ (`car()` ép từ hình bên bằng `extrude_poly`; kiểm 4 góc: `tools/blender/wt_car_test.py`). `pin_cars()` đặt xe 3D theo màn hình ảnh mẫu cho khung `police` (đồng thời xoay đầu xe theo hướng mẫu). Đèn đường, cây (lá dải màu theo độ cao), bụi tỉa, trụ nước, cọc, ghế đều là 3D.
- **QUYẾT ĐỊNH CUỐI (1/12): thị trấn 3D HẾT, KHÔNG DÁN ẢNH.** `decal()` và `PLATES` tắt mặc định (`WT_DECALS=1` / `WT_PLATES=1` mới bật; chỉ còn để thử). Biển POLICE/CRAZY SHOP là chữ 3D; mái hiên 9 sọc to; xe cảnh sát 3D. Mức đạt (so bằng mắt): đồn ~50–55%, tiệm ~50%, toàn cảnh ~45%. Đã gần giới hạn của cách dựng khối bằng mã; nâng thêm cần mô hình hoá chi tiết thủ công từng vật (nhiều giờ/vật).

## 7. THƯ VIỆN CHUYỂN ĐỘNG + BIỂU CẢM (`tools/blender/wt_lib.py`, 1/12/2026)
- Nền (7): idle, talk, walk, run, sneak (Shadow), stomp (Grumpy), sit. Cử chỉ phủ (22): nod, shake_head, look_left/right, lean_in, bow, shrug, point_fwd/side, wave, think, facepalm, cross_arms, scratch_head, salute, clap, startle, laugh, cry, angry, hop, beep_scan. Biểu cảm (15): mặt + dáng thân + đạo cụ (nước mắt, ?, !), chuyển mặt có nháy mắt 2 khung, tự nháy định kỳ.
- API: `p = L.Perf(nv, arm, ctrl); p.base("walk", 1, 72); p.gesture("point_side", 80); p.emotion("surprised", 90); p.bake(nf)`; hoặc `L.perform(chars, cues, nf)` với cue giây (JSON) + chỉ mục tâm trạng tiếng Việt. Phong cách riêng: `L.STYLE`. `L.catalog()` liệt kê.
- Xem trước: `blender -b -P tools/blender/wt_lib_sheet.py -- D:/.../output/wt [nv...]` (EEVEE, góc 3/4) rồi `python tools/wt-lib-sheet.py` → `output/wt/lib/_<nv>-{cu-chi,bieu-cam,nen}.jpg`.
- **Giới hạn đã biết:** Grumpy có tay RẤT NGẮN theo mẫu (tay trên .14 D + tay dưới .12 D; Bob .69) nên không với tới đầu; các cử chỉ đưa tay lên đầu (think, facepalm, scratch_head, salute) dùng bản "tay ngắn" (`SHORT_ARM`, cúi đầu bù). Cử chỉ chỉnh theo Bob; Shadow/Beep cần chỉnh thêm. Dấu ? / ! / nước mắt gắn gốc nhân vật.
