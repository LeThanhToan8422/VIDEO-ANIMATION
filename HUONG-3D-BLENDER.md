# HƯỚNG CHÍNH THỨC: 3D THẬT BẰNG BLENDER (chốt 30/11/2026) — ĐỌC FILE NÀY ĐẦU TIÊN KHI MỞ PHIÊN MỚI

**Quyết định của người dùng:** hướng 2D (ảnh FLUX + bản đồ độ sâu) là SAI; chuyển hẳn sang 3D thật. Lý do: video mẫu của người dùng (film-kite, film-submarine) là cảnh 3D thật + nhân vật rất đơn giản (đầu cầu, thân viên thuốc, tay chân dây); 3D cho miễn phí máy quay tự do, nhòe nét, ánh sáng/bóng đổ, che khuất đúng, nhân vật xoay mọi góc, đi vào nhà/ngồi bàn/cưỡi ngựa. (Người dùng cũng hỏi về creatorize.io — app dựng video "3D Cartoon Shorts"; không dùng nó, chỉ là gợi ý hướng.)
**Mục tiêu hiện tại:** dựng lại `tham-khao/film-submarine/video.mp4` (37,8 s, 9:16) bằng 3D, đạt giống bản gốc nhất có thể. Người dùng nói: khi bản này "hoàn hảo" thì mới tính tiếp (làm lại video cao bồi bằng 3D, rồi làm series).

## 1. Môi trường
- Blender 4.2.3 portable: `.tools/blender-4.2.3-windows-x64/blender.exe` (thư mục `.tools/` nằm trong `.gitignore`; nếu mất thì tải `https://download.blender.org/release/Blender4.2/blender-4.2.3-windows-x64.zip` và giải nén vào `.tools/`).
- Chạy ngầm: `.tools/blender-4.2.3-windows-x64/blender.exe -b -P tools/blender/<script>.py -- <ra.png> <w> <h>` (Git Bash; dùng đường dẫn tuyệt đối `D:/Projects/VIDEOS-2D-ANIMATION/...` cho tham số ra).
- GPU: RTX 3050 Laptop 4 GB; render EEVEE Next chạy được ở chế độ nền. Khung đầu ~44 s (chủ yếu biên dịch shader) — CHƯA đo tốc độ khi dựng hàng loạt: phải dựng cả chuỗi khung trong MỘT phiên Blender (vòng lặp `scene.frame_set` + `render`) để không trả giá biên dịch mỗi khung.
- Python hệ thống (cho PIL/face.py): `.venv-tts/Scripts/python`. ffmpeg: `.venv-tts/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe`.

## 2. Code đã có
- `tools/blender/sbl.py` — thư viện (chạy TRONG Blender): `reset`, `setup_render`, `world(fog…)`, `mat_pbr`, `mat_toon` (toon 3 bậc bằng Shader-to-RGB + ColorRamp; tham số `tex`+`uvscale` dán texture mặt phẳng lên mặt trước -Y của quả cầu), `outline` (viền = vỏ lộn Solidify lật pháp tuyến + vật liệu đen cull mặt sau), `sphere/pill/box/cyl`, `curve_line` (dây Bezier có độ dày), `class Character` (đầu cầu D≈0.30 m + thân viên thuốc dài 1,7 D + chân 2,9 D + tay 1,6 D; `.limbs(pose)`, `.add_cap()`, `.add_detail_front()`), `camera(..., focus, fstop)` (DOF thật), `light`, `render`.
  Quy ước: máy quay nhìn +Y; nhân vật quay mặt về -Y; X phải, Z lên; mét.
- `tools/blender/make_face_tex.py` — tạo texture mặt RGBA 1024² bằng `tools/rig2/face.py` (đầu = tròn tâm (512,512) r=400). Có sẵn `episodes/sub3d/tex/mat-capt-serious.png`.
- `tools/blender/sub_pilot.py` — hành lang tàu ngầm + thuyền trưởng (bài thử). Kết quả: `output/rig2/sub3d/pilot3.png`; so với khung gốc: `output/rig2/sub3d/so-sanh-0.png`.
- Tái dùng được từ phần 2D: `tools/rig2/face.py` (mặt: mắt/mí/lông mày/miệng theo viseme/nước mắt/kính/quay mặt), `tools/rig2/viseme.py` (hình miệng từ âm), `tools/rig2/sub-dung.py` hàm `caption()`/`groups()` (phụ đề theo từng từ), `tham-khao/film-submarine/tu.json` (thời điểm từng từ), kế hoạch cảnh + vị trí đầu trong `tools/rig2/sub-canh.py` (20 cảnh: giờ, nhân vật, cảm xúc, phông, vị trí đầu hx/hy/hd), giọng/âm thanh gốc `tham-khao/film-submarine/video.mp4`.
- Phần 2D `tools/rig2/{stage,sub-*,cbc-*,kite-*,cb2-*,day-cao-su,...}` giữ để tham khảo, KHÔNG phát triển thêm.

## 3. Kết quả bài thử và việc cần sửa cho nhân vật 3D (so với khung gốc f_0.2)
Đã khớp: hình dạng (đầu cầu + thân viên thuốc cao + chân dây dài), phối cảnh/ống/đèn/sương, nhòe nét thật, mặt dán lên đầu có khối.
Còn thiếu (làm theo thứ tự):
1. **Ánh sáng**: bản gốc TỐI, tương phản mạnh, đèn chiếu nghiêng làm đầu nửa sáng nửa tối rõ; của mình sáng nâu phẳng → giảm exposure, đèn nhỏ mạnh, tường tối, thêm đèn nghiêng + rim; tăng độ tương phản bậc toon.
2. **Chi tiết áo**: cổ áo, cà vạt, túi, thắt lưng có khoá; màu kem ấm (đang xám). In phẳng lên thân (texture/decals hoặc khối mỏng).
3. **Nón**: vành phẳng rộng + dải vàng (đang tròn như mũ nồi).
4. **Nét viền** dày/đậm hơn; thêm **vật tiền cảnh** nhòe (cột/ống), bokeh bóng đèn.
5. Thân đang xám nhạt do bậc toon + sương: chỉnh màu bậc sáng.
**Cập nhật cuối phiên (pilot4, `output/rig2/sub3d/so-sanh-1.png`):** ĐÃ làm: nón vành phẳng + dải vàng, cổ áo chữ V, cà vạt, túi, viền dày hơn. CHƯA ĐẠT: (a) ảnh vẫn sáng nâu phẳng — giảm exposure không đủ, nguyên nhân có thể là bóng đèn phát sáng + sương thể tích + màu world; cần thử tắt/giảm sương (`fog`), đổi `view_transform`/exposure mạnh hơn (-1.5), giảm năng lượng đèn điểm, thêm tường tối/đèn nghiêng một phía; (b) thân vẫn xám-ô-liu thay vì kem ấm (bậc toon `shadow/mid` nhân .5/.78 và tỉ lệ chiếu sáng thấp) — tăng bậc sáng, đổi `steps`; (c) đầu chưa có nửa sáng-nửa tối rõ như gốc: đặt đèn nghiêng mạnh ở một bên.

Tỉ lệ bản gốc (đã đo, ghi trong CLAUDE.md mục 4 điểm 8): đầu cầu, thân viên thuốc rộng ≈ đầu & dài ≈ 1,5–2 D, không vai/tay áo/bàn tay; chân ≈ 2,9 D; tay ≈ 1,6 D; nét ≈ 0,05 D; tổng ≈ 6 đầu.

## 4. Kế hoạch tiếp theo (theo thứ tự)
1. Sửa thuyền trưởng cho khớp (mục 3) rồi so lại với `f_0.2` (khung gốc trích sẵn ở `tham-khao/film-submarine/full/`, crop nhân vật ở `episodes/sub/ref/*.png`).
2. **Thư viện nhân vật 3D** theo bảng thông số: capt (đồng phục kem, nón đen), mar1 (băng đỏ, áo xanh nhạt), mar2 (mũ len đen, áo khoác xanh đậm), mar3 (tóc cam, áo sọc, khăn đỏ), cg (nón trắng vàng, râu đen, áo xanh đậm cúc vàng), rb (mũ len đỏ có chỏm, khăn vàng), off (hói, kính tròn, áo xanh lá), div1 (mũ lặn vàng, đồ xanh xám), div2 (mũ lặn đồng, đồ đỏ). Tham chiếu hình: crop gốc `episodes/sub/ref/`; job Kaggle thiết kế lại từ crop gốc (slug `toon-tranh-cb`, thư mục `episodes/sub/nv2`, tên `sb2-<nv>-s<hạt>.png`) đang chạy — khi xong `TRANH_SLUG=toon-tranh-cb python tools/tranh-kaggle.py pull episodes/sub/nv2` rồi chỉ DÙNG LÀM THAM CHIẾU màu/chi tiết trang phục (không dùng làm sprite).
3. **Thư viện cảnh 3D** bằng khối cơ bản + texture (FLUX làm texture/họa tiết): hành lang tàu ngầm (đã có bản thử), boong đêm sương + lan can, dưới nước (tia sáng, bụi, thân tàu, đáy cát), boong bão mưa, văn phòng (bàn, đèn xanh, cửa sổ mưa), phòng tối.
4. **Hoạt ảnh**: keyframe cho điểm điều khiển tay/chân (Bezier), chu kỳ đi, quay đầu (xoay quả cầu), chớp mắt, hình miệng theo âm (đổi texture mặt theo khung: tạo sẵn texture cho mỗi (cảm xúc, hình miệng, mở) hoặc nối viseme.py), cử chỉ phụ, máy quay chuyển động (dolly/pan/handheld), thở/đung đưa nền.
5. **Dựng phim**: một phiên Blender dựng toàn bộ chuỗi khung (540×960 hoặc 1080×1920) → PNG → ffmpeg ghép âm thanh gốc; phụ đề bằng PIL hoặc Blender. Đo thời gian/khung.
6. So sánh từng cảnh với bản gốc (bảng ghép) + tự soát 5 quy tắc CLAUDE.md mục 4; báo % trung thực.
7. Sau khi người dùng chấp nhận film-submarine: làm lại video cao bồi bằng 3D (kịch bản + giọng đã có ở `episodes/cao-boi-chien`: script.txt bản 2, voice/*.wav đã cắt lặng + chỉnh tông; con ngựa cần rig bốn chân; nhân vật Tex/bà Tám/lão quan/bà cố/chó/gà; cảnh thị trấn + quán rượu có cửa vào + nội thất). Rồi mới tính series.

## 5. Quy tắc không đổi (CLAUDE.md)
Kaggle: job QUEUED → huỷ và đẩy lại bằng `tools/kaggle-xep-hang.sh` chạy nền (mục 1); quy trình thiết kế nhân vật + bám ảnh gốc, đo tỉ lệ (mục 2, 4); báo cáo trung thực, chưa xem được video chuyển động chỉ xem khung hình (mục 3). Giọng kênh: LoRA qua `tools/lora-tts-kaggle.py` (mô tả ở QUY-TRINH-LAM-TAP.md); không dùng Edge TTS.
Chưa commit/push các thay đổi sau lần push 366470e (code 3D, sub-*, cbc-*, face/viseme/stage, HUONG-3D-BLENDER.md…): hãy commit + push khi người dùng yêu cầu (loại `.tools/`, `output/`, `episodes/*` ảnh sinh ra; giữ ảnh mẫu của người dùng).

## 6. CẬP NHẬT 30/11 (tối): BẢN 3D ĐẦY ĐỦ v1 ĐÃ CHẠY ĐƯỢC
Người dùng duyệt nhân vật 3D (so với crop gốc `episodes/sub/ref`) rồi yêu cầu làm phông + dàn 20 cảnh. Kết quả: `output/rig2/sub3d/film-submarine-3d-v1.mp4` (907 khung, 24 fps, âm thanh gốc). Render 2 tiến trình Blender song song ≈ 10 phút cho cả phim (≈0,9–3,6 s/khung ở 540×960, 28 mẫu).
Pipeline (đều ở `tools/blender/`):
1. `sub3d.py` — `Actor` (9 nhân vật theo bảng `SPEC`: mũ/tóc/râu/mũ lặn/áo sọc; tay chân dây đen phát sáng; `.pose(...)`, `.set_face(png)`).
2. `faces.py` — ảnh mặt theo (nhân vật, cảm xúc, miệng, nhìn, chớp) bằng `tools/rig2/face.py`, có cache; kiểu mặt riêng mỗi nhân vật.
3. `sub3d_sets.py` — phông: hanhlang, bongdem, bienvacham, duoinuoc, votau, bao, vanphong, toi.
4. `sub3d_plan.py` — LỊCH 20 cảnh (thuần Python): đặt nhân vật theo (hx,hy,hd px) → toạ độ 3D bằng máy quay cơ sở; xuất `output/rig2/sub3d/plan.json` (hoặc `plan-test.json` nếu truyền giây). `python sub3d_plan.py 0.3 2.5` để dựng thử vài khung.
5. `sub3d_render.py` — Blender: `blender -b -P tools/blender/sub3d_render.py -- plan.json <thư mục khung> --samples 28 --range a b` (khung tồn tại thì bỏ qua; `--force`).
6. `sub3d_post.py` — hậu kỳ (màu, bloom, vignette, hạt, mưa/bụi/bọt/vòng gõ/ống thở, phụ đề, fade) rồi `mp4` ghép âm thanh gốc.
7. `so_canh.py` — bảng so sánh (trên: gốc, dưới: 3D): `python so_canh.py output/rig2/sub3d/post out.jpg t1 t2 …`.
Quy ước đã chốt: hd = đường kính ĐẦU (mũ lặn = 1,55× hd); máy quay nhìn +Y, thấp theo nhân vật chính; ánh sáng key = 0,30×keyE.
CÒN THIẾU so với bản gốc: (a) đầu/thân phẳng, thiếu nửa sáng–nửa tối + ánh viền rõ như gốc; (b) phông còn "khối hộp", thiếu chi tiết (đường ống, thân tàu chìm, xác tàu, boong bão có cabin); (c) mặt ít biểu cảm (nghiến răng, nhăn mặt); (d) cử chỉ tay còn ít; (e) tàu đâm cảnh 7 chưa kiểm; (f) chưa xem được chuyển động, chỉ xem khung/bảng chuỗi.


## 7. CẬP NHẬT 1/12/2026: NHÂN VẬT + PHÔNG ĐÃ NÂNG CẤP (đọc cùng `KINH-NGHIEM-LAM-VIDEO.md`)
**Đừng đọc mục 6 như hiện trạng**: nhiều chỗ "CÒN THIẾU" ở mục 6 đã làm xong. Hiện trạng:
- **Tỉ lệ thân** (`sub3d.py`): `PR = tw .88, tl 1.3, leg 1.7, arm 1.3` (theo D); `BELLY=(1.08,.96)` bụng phình, `FLAT=.55` đáy dẹt; đầu chồng thân .3 D (`hz = tt + .30D`); đổi `PR`/`hz` thì đổi cả `HZ` trong `sub3d_plan.py`. Chân gắn ở ±.30 tw, tay buông có khuỷu cong ra ngoài.
- **Hoạ tiết áo vẽ PHẲNG** (`bodies.py`, chạy bằng Python thường; `sub3d_plan.py` gọi `bodies.make_all()` mỗi lần): cổ áo, cà vạt, túi, cúc, thắt lưng, ve áo, khăn (có nếp) → `output/rig2/sub3d/bodies/<nv>.png`, dán lên thân bằng `mat_toon(tex=…, tex_shade=True)`.
- **Mặt** (`faces.py` + `tools/rig2/face.py`): 10 cảm xúc, lông mày thon (`brow_k`, `arch`), miệng `grin/grit/mếu`, râu ria, tóc VẼ trên mặt (`hair=`), kính có gọng; xem nhanh bằng `python tools/blender/test_faces2d.py` (bảng 9×10). Xoá `output/rig2/sub3d/faces/*.png` sau khi sửa `face.py`.
- **Vật liệu** (`sbl.mat_toon`): `smooth` (chuyển sáng-tối mềm), `gloss` (quầng bóng mềm — gốc nhìn như nhựa bóng), `half` (nửa tối cứng), `rim` (viền Fresnel), `shine` (vệt bóng mũ), `tex_shade`, `ramp_pos`. Da: `ramp_pos=(.14,.46)`; thân/đầu dùng `smooth`+`gloss`; mũ len dùng `half=SPLIT`+`shine`.
- **Mũ/phụ kiện**: mũ thợ lặn (tấm vuông trái, vòng nối phải, núm lục giác + cáp, vòng cổ phao dày), mũ nhọn có huy hiệu, mũ len + cục bông, đạo cụ cờ-lê/búa theo gốc (`sub3d_render.make_prop`).
- **Phông** (`sub3d_sets.py`): hành lang vòm, `sky()` có đường chân trời, `_sunken_scene` (thân tàu chìm, cáp, vệt sáng, cát), phòng bão, văn phòng (bàn nhỏ theo cỡ người), phòng tối = hành lang giảm đèn (`_dim_scene`).
- **Hậu kỳ** (`sub3d_post.py`): `EXPO=.80`, tương phản 1.16, bão hoà theo cảnh (`SAT`), `expo` riêng từng cảnh (`shot(expo=…)`), mưa `rain`/`rainl`.
- **Máy/plan**: `pitch` nghiêng xuống (nâng máy bù), `head_roll` nghiêng đầu; `fstop` 3.2 cho cảnh dưới nước + văn phòng (cảnh khác kẹp ≤ 1.3).
**Quy trình sửa chuẩn** (đã dùng ~30 lần): ghép bảng gốc/3D cùng thời điểm → ĐO (HSV, px) → sửa → render vài khung (`sub3d_plan.py t1 t2…` → `sub3d_render.py plan-test.json <thư mục> --force --samples 28` → `sub3d_post.py frames`) → so lại → ghi sổ. Cả phim: `sub3d_plan.py` (không đối số), hai tiến trình `sub3d_render.py --range 0 454` và `--range 454 907` chạy nền, rồi `sub3d_post.py frames` + `mp4`.
