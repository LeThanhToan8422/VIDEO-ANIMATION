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
