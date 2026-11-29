# Tiến độ dự án

> **ĐỌC TRƯỚC (28/11 tối): `QUY-TRINH-TRANH.md`** — quy trình làm tập kiểu TRANH (ảnh AI trên Kaggle + dựng bằng code + giọng LoRA), công cụ, cú pháp, bài học, việc còn lại. Các mục "Hiện trạng/Bước tiếp theo" cũ bên dưới (bản 3D/puppet) đã LỖI THỜI; phần "28/11" ở cuối file là nhật ký theo thứ tự thời gian.
> **Mọi kịch bản mới phải qua `QUY-TRINH-SOAT-NOI-DUNG.md` (soát độc lập ≥ 2–3 vòng, người dùng duyệt bản đọc) trước khi tạo tranh/giọng.**
> Trạng thái nhanh: tập 1 viết lại xong `episodes/tap-1` (đang xuất `output/tap-1-1080p.mp4`). Tập 2 chưa làm lại. LoRA giọng: bản thử OK, đang gom dữ liệu.

Cập nhật 27/11/2026, khoảng 23:00. **Phiên sau đọc file này trước.**

## Hiện trạng: đã dọn về core (27/11)

Người dùng thấy nhân vật hiện tại không còn hợp với video hài, nên dự án đã được dọn sạch để chuyển hướng.

- **Đã xoá:**
  - mọi tập phim và tập thử;
  - toàn bộ video và ảnh chụp trong `output/`;
  - kho giọng nhân vật cũ, `.tts-train`, `.cache/giong`, `docs/`.
- **Còn giữ (core):**

| Phần | Vị trí |
|---|---|
| Engine Studio (Vite + three.js): nhân vật bold, biểu cảm + dáng người, khung gag, đồ vật cầm tay, động tác việc nhà, hẹn giờ theo chữ `> @"chữ"` | `src/`, `index.html`, `package.json` |
| Công cụ giọng và âm thanh | `tools/` |
| Giọng kênh bản 3: cấu hình chuẩn, kho mẫu VieNeu, 569 câu dữ liệu LoRA | `episodes/kho-giong-ke`, `episodes/kho-giong/giongke3`, `episodes/du-lieu-giongke3` |
| Thư viện âm thanh thật CC0 (290 file, 52 loại) và gói gốc | `assets/sfx` (xem `NGUON.md`), `sfx-nguon/` |
| Khoá Gemini, môi trường Python (VieNeu, yt-dlp, ffmpeg) | `.gemini/`, `.venv-tts/` |
| Sổ tay viết kịch bản hài | `CACH-VIET-HAI.md` |

Chạy Studio: `npx vite --port 5180`.

## Bước tiếp theo

1. ✅ **Xem được video mẫu** (27/11): `tools/xem-video.py <link|file> --ten <tên> [--hoi "..."] [--tu s --den s] [--khong-ai] [--chi-ai]`.
   - Kết quả nằm ở `tham-khao/<tên>/`: video, bảng ảnh theo cảnh có mốc giờ, lời thoại từ phụ đề, `phan-tich.md` (Gemini xem cả hình lẫn tiếng).
   - Cần Node.js và gói `yt-dlp-ejs` (đã cài trong `.venv-tts`).
   - Video tải về chỉ để phân tích nội bộ, không đăng lại.
   - Đã xem `mau-1` (video 1 của Monsieur Tuna). Nhận xét chính: "nhân vật" của họ cực đơn giản (sprite pixel, linh vật vẽ nguệch ngoạc), dán đè lên ảnh hoặc meme. Cái hài nằm ở ghép ảnh, cắt cảnh 1–2,5 giây, zoom giật, chữ vàng viền đen, tiếng "boom", giọng trang trọng nói chuyện tầm thường.
2. **Phân tích các video hài người dùng gửi.** Chỉ học kỹ thuật (thiết kế nhân vật, dựng gag, nhịp, âm thanh), không chép và không lưu giọng người khác.
3. **Thiết kế lại nhân vật: ĐANG LÀM, hướng A "cục bột 3D giả 2D"** (người dùng chọn 27/11, sau khi xem 4 video mẫu `tham-khao/mau-v1..v4`).
   - Code: `src/engine/bean.js`, khai báo `build=bean`.
     - Thân hạt đậu trắng liền đầu, tay chân dây bún, nét viền dày, màu gần phẳng.
     - Mặt: mắt chấm phóng to (`zoom`, `eyeSpread`, `faceUp` trong `face.js`), không mũi.
     - Phụ kiện: `hair=bowl|short|curly|bun|spiky|long|side|tuft`, `hairColor`, `outfit=shirt|dress` + `color`, `tie`, `scarf`, `cape`, `bowtie`, `bow`, `hat`, `glasses`, `mustache`, `sprout` (mầm cây = dấu hiệu nhân vật dẫn chuyện "Mầm"), `bodyColor` (con vật).
   - **Vòng nâng cấp chi tiết (27/11 tối, người dùng bảo "làm đến giới hạn"):**
     - Shader `toon()` có `fx:[sáng bóng, bóng lõi, tối sát đất]`; viền `outlineBeanMat` (đều, mịn) và `outlineFineMat` (nét mảnh cho chi tiết nhỏ).
     - Áo dựng bằng `makeShell()` (có cổ khoét `v`/`round`): `outfit=shirt|tee|dress|cardigan`, `pattern=stripes|dots|plaid|floral|knit`, `accent`, `trim`. Có cánh cổ áo, viền cổ, cúc, túi hình thật, cà vạt, tay áo, bo gấu, đai eo + nơ (váy). Shader riêng KHÔNG tự lặp texture: phải nhân UV trong `makeShell(tile)`.
     - Tóc: mái là lọn thon (`lockGeo`), đường chia lọn, vệt bóng; `hairTie` cho búi. Tóc phải nằm cao hơn lớp mặt (`HB = 0.06`, lớp mặt bán kính ×1.055).
     - Mặt: mắt chấm có điểm sáng, lông mày mặc định, má hồng, mũi nhỏ (`nose=none` để tắt), tai. Khăn quàng (`scarf=`) có nút + đuôi.
     - Giày có đế + mũi; bàn tay có ngón cái.
     - Phông `studio` (sets.js) dựng lại thành căn phòng ấm: giấy dán tường, lambri, cửa sổ rèm, tranh, kệ cây, sàn gỗ + thảm tròn.
     - Bài học lỗi: lưới tự dựng/`LatheGeometry` phải có điểm ĐI LÊN theo y, nếu không mặt bị quay ngược và chỉ thấy nét viền đen.
   - Cách kiểm nhanh: `episodes/thu-chi-tiet` (cận cảnh từng nhân vật) + `snap=` bằng Chrome; xuất video bằng Chrome với `autotest=1` (nhớ đợi file ngừng tăng, bản đủ ~17 MB).
   - Mẫu: `episodes/mau-cuc-bot` → `output/mau-cuc-bot-1080p.mp4` (bản chi tiết mới 23:51). **Chờ người dùng duyệt.**
   - Bước tiếp, nếu được duyệt:
     - bộ biến hình lố (hướng C): cơ bắp, mặt truyện tranh, mặt meme tự vẽ, vệt tốc độ;
     - nhân vật con vật;
     - preset cho dàn nhân vật cố định.
4. **Làm lại tập "Họp phụ huynh"** (kịch bản đã mất, viết lại theo `CACH-VIET-HAI.md`) với nhân vật mới.

## Quy tắc đã chốt (áp dụng cho mọi tập)

- **Một giọng cho mọi vai.** Mọi nhân vật dùng giọng kênh bản 3, chỉ đổi tông và tốc độ bằng `tools/tang-toc.py <tập> <vai> <tốc độ> <nửa cung>`.
  - Giọng kể: ×1.12, +2.
  - Mức đã thử: trẻ con +5, mẹ +4, bà +3, phụ nữ trẻ +6, bố −1, thầy giáo 0, đàn ông trầm −2 đến −3.
- **Tạo giọng:** dùng Gemini 3.8 (`CHUNK_CHARS=1`, có bước `verify`).
  - Gemini hết lượt thì dùng VieNeu nhái theo `@giongke3`.
  - Không bao giờ dùng Edge.
  - Lượt Gemini miễn phí làm mới lúc 15:00.
- **Kể gì diễn nấy:**
  - Hẹn giờ hành động theo chữ: `> @"cụm chữ" lệnh`, hoặc `@40%`, `@+1.2`.
  - Động tác có sẵn đồ vật: `mop`, `sweep`, `water`, `washdish`, `massage`, `read`, `write`, `eat`, `fanning`.
  - Cầm đồ vật: `hold <đồ> [a|b]`.
  - Câu liệt kê đọc quá nhanh thì giãn chỗ ngừng bằng `tools/gian-cau.py`.
- **Âm thanh phụ:** mọi hành động và cú chốt đều có âm. Cú pháp `sfx <tên> [âm lượng] [xN cách-nhau]`; tên âm xem `assets/sfx/NGUON.md`.
- **Mỗi cú chốt có một khung gag "lố"**: `> gag ...`, góc máy cực đoan, mặt biến dạng.
- **Quy trình một tập:**
  1. Viết kịch bản kèm cue và sfx.
  2. Tạo giọng.
  3. Chạy `cat-lang.py`.
  4. Chạy `tang-toc.py` cho từng vai.
  5. Chụp soát (`?snap=t1,t2,…`).
  6. Xuất 1080p: `?ep=X&autotest=1&from=0&to=end&h=1080&out=X-1080p.mp4`.

## Việc chạy nền / chờ người dùng

- **Dữ liệu LoRA:** mỗi ngày sau 15:00 chạy `CHUNK_CHARS=1 PYTHONIOENCODING=utf-8 .venv-tts/Scripts/python tools/tao-giong.py du-lieu-giongke3 --chi-gemini`.
  - Đủ 60–90 phút thì huấn luyện LoRA cho VieNeu (bản PyTorch, RTX 3050 4 GB).
  - Chỉ chuyển sang LoRA khi người dùng thấy giọng đạt như Gemini.
  - Cần viết thêm khoảng 300–500 câu mới cho bộ dữ liệu.
- **Âm còn thiếu** (sấm, chim, súng, piano, guitar, tiếng cười, gà gáy, trống trường, mưa): chờ người dùng tạo khoá API Freesound, lưu ở `.freesound/key`. Chỉ lấy âm CC0.

## Lưu ý kỹ thuật

- **Bản sao lưu giọng nằm ở `.cache/giong/<tập>/`, mỗi công cụ một thư mục riêng.** Không dùng chung thư mục, nếu không công cụ sau sẽ lấy nhầm bản của công cụ trước.
  - `goc/`: bản gốc trước khi `cat-lang` cắt.
  - `cham/`: bản trước khi `tang-toc` tăng tốc.
  - `gian/`: bản trước khi `gian-cau` chèn ngừng.
- In tiếng Việt trong Python trên Windows: đặt `PYTHONIOENCODING=utf-8`.
- Lệnh `rm` có ký tự đại diện bị Claude Code chặn. Cần xoá hàng loạt thì nhờ người dùng chạy.
- Kaspersky chặn chứng chỉ HTTPS khi Python tải từ Hugging Face, nên môi trường cần pip-system-certs.

## Con vật (27/11 đêm) — đang chờ người dùng duyệt

- Code: `src/engine/animal.js` + phần mặt trong `face.js` (`style.animal`). Dùng `build=bean animal=cat|dog|rabbit|bear|panda|pig|fox` (+ `bodyColor`, `limbColor`, `earColor`, `tailColor`, `bellyColor` để ghi đè). Vẫn mặc áo/khăn/nơ như người.
- Mẫu: `episodes/thu-con-vat` → `output/thu-con-vat-1080p.mp4` (7 con: mèo, chó, thỏ, gấu, gấu trúc, heo, cáo).
- Lưu ý: id nhân vật trong kịch bản KHÔNG được trùng từ khoá tiếng Việt (`cho` làm hỏng kịch bản → dùng `cun`).

## Thú cưng + đồ vật + phương tiện + tập hài (28/11)

- **Thú cưng thật** (`build=pet`, `src/engine/pet.js`): thân 4 chân, đầu chibi, tai/đuôi/vòng cổ đúng loài, đuôi vẫy (`ch.wag`). Loài: `pet=corgi|tabby|tuxedo|rabbit|hamster|pug`. Tay A/B = chân trước, chân A/B = chân sau.
- **Kích thước thật**: 1 đơn vị ≈ 1 m (xem bộ nhớ `real-scale-convention`). Thú cưng tự lấy cỡ thật theo loài.
- **Đồ vật** (`src/engine/objects.js`): cầm tay `hold dep|roi|thuoc|dao|chen|batcom|dia|thia` (phóng ×1,5); đặt sàn `prop depdoi|xemay|xedap|oto|xebuyt at x z rot r scale s`.
- **Tập thử tỷ lệ**: `episodes/thu-ty-le` → `output/thu-ty-le-1080p.mp4`; soi đồ vật: `episodes/thu-do-vat`; thú cưng: `episodes/thu-thu-cung` (script cần chỉnh camera cho cỡ thật).
- **Tập hài trình diễn: `episodes/hop-phu-huynh`** ("vụ án tờ giấy mời"). Đang ở bước: tạo giọng (`CHUNK_CHARS=1 … tao-giong.py hop-phu-huynh`) → `cat-lang.py` → `tang-toc.py` từng vai (giongke 1.12 +2, ti 1.12 +5, me 1.12 +4, bo 1.12 −1, thay 1.12 0) → chụp soát → xuất.
- Cue `> @"chữ" lệnh` phải đặt TRƯỚC câu thoại chứa cụm chữ. Kiểm kịch bản: `node <scratchpad>/chk.mjs <tập>` (compile + in lỗi) hoặc `node tools/timeline.mjs <tập>`.
- Xuất video bằng Chrome: chờ dòng `AUTOTEST OK` trong log Chrome (`--enable-logging --log-file=…`), KHÔNG dựa vào kích thước file (file dừng ở 8 MiB trong lúc vẫn đang dựng).

## SERIES "CỔ TÍCH CHUNG CƯ" — đang làm TẬP 1 (28/11)

- Kế hoạch: `SERIES-CO-TICH.md` (mỗi tập 8–15 phút, 5–8 màn). Người dùng bỏ tập thử "Họp phụ huynh"; bài học ở bộ nhớ `production-lessons-pilot`.
- **Tập 1 "Ba chú heo thuê nhà"**: `episodes/co-tich-01/script.txt` (98 câu, ước ~10,8 phút). Dàn nhân vật: sói (`animal=wolf`), 3 heo (`animal=pig`), Mầm, Bơ; nhà rơm/gỗ/gạch (`prop nharom|nhago|nhagach`), `prop fly|fall|hide <loại>` (nhà bay/đổ/biến mất, mới thêm ở screenplay.js + runtime.js).
- Bối cảnh dùng: park (ngoài nhà), office (môi giới), classroom (họp cư dân), night (nhà sói, đêm mưa), dining (bữa cơm), park (tag cuối).
- Giọng: **VieNeu cả tập** (Gemini 3.8 hết lượt đến 15:00). Sau `tao-giong.py co-tich-01 --vieneu` chạy `cat-lang.py`, rồi `tang-toc.py` lệch tương đối: soi −5, heoca −3, heohai −1, heout +3, mam +2, giongke 0 (tốc độ 1.0).
- Việc còn lại: chụp soát từng màn (`snap.ps1 co-tich-01 "t1,t2,…"`), sửa hình, xuất theo đoạn (`from`/`to`) rồi ghép ffmpeg (concat).
- Quy trình kiểm: `node <scratchpad>/chk.mjs co-tich-01`; mở Vite: `npx vite --port 5180` (nền).

### ✅ Tập 1 "Ba chú heo thuê nhà" XONG (28/11, 01:26)
- `output/co-tich-01-1080p.mp4` — 8 phút 54 giây, 1920×1080, 30 fps, âm thanh AAC (giọng VieNeu cả tập + sfx). Xuất 4 đoạn (`co-tich-01-p1..p4.mp4`, có thể xoá) rồi ghép ffmpeg concat bằng `scratchpad/exportchunks.ps1 <tập> <tổng giây> 4`.
- Sửa camera: `cam medium|close <vai>` trong `src/engine/camera.js` đã chỉnh theo chiều cao thật của nhân vật (trước đó quá sát).
- Bài học thêm: `lift` của nhân vật KHÔNG tự reset khi `hide`/`show` lại → luôn `> <vai> lift 0 0.05` khi đưa lại vào cảnh; `prop hide <loại>` để bỏ đạo cụ không còn dùng.
- Tiếp theo (theo `SERIES-CO-TICH.md`): Tập 2 "Khăn Đỏ làm shipper".

- ✅ **Tập 2 "Khăn Đỏ làm shipper" XONG (28/11)**: `output/co-tich-02-1080p.mp4`, 8:39, 1080p, VieNeu cả tập (76 câu; soi −5, khando +3, ba −2, mam +2, lolem +4). Thêm `phone order|rate`, mũ bean nâng cao để lộ mắt. Tiếp theo: Tập 3 "Thỏ và Rùa livestream" (cần rùa, vạch đích, màn hình livestream).

## 28/11 — Người dùng chê tập 1–2, cần LÀM LẠI theo mẫu Tủn Tủn
- Lý do: hình không khớp lời, nhân vật đứng im, biểu cảm chưa lố, lời kể chưa hài. Video mẫu đã phân tích ở `tham-khao/mau-khan-do/`; quy tắc mới ở `CACH-VIET-HAI.md` mục G (có checklist G5).
- Số đo tập 1 hiện tại: 93 lần đổi camera/8:54, nhưng chỉ ~10 khung gag; phần lớn là `cam medium <vai>` + thoại dài ~5 giây.
- Việc tiếp: viết lại kịch bản tập 1 rồi tập 2 (chẻ câu, cue `@"…"` mỗi cụm, phản ứng toàn thân, thoại cộc, đời thường hoá), tạo lại giọng, soát, xuất.

## 28/11 chiều — HƯỚNG MỚI: "TRANH" (ảnh AI tách nền + dựng bằng code)
Người dùng chê bản 2D canvas (`engine2d/puppet.js`) là xấu; muốn tranh minh hoạ đẹp như mẫu Tủn Tủn, chủ yếu ảnh tĩnh + động nhẹ 1–2 chi tiết (xem bộ nhớ `art-direction-illustrated-stills`).
- **Tạo ảnh**: Gemini API KHÔNG tạo được ảnh (free tier limit=0). Dùng **FLUX.2-klein-4B (Apache, không gated) trên Kaggle GPU**: `tools/tranh-kaggle.py push|retry|status|pull <thư-mục có prompts.json>` (`{"_flux":{"style":..,"items":{tên:{p,w,h,seeds}}}}`). `retry` = xoá + đẩy lại liên tục tới khi RUNNING (queue lâu). Notebook tên `toon-tranh-sdxl` (tài khoản minchill). FLUX.1-schnell bị gated (401) nên đừng dùng.
- **Bảng biểu cảm** (6 ô/nhân vật nền xanh lá #00FF00, cùng nhân vật rất nhất quán) → `tools/cat-nhanvat.py <bảng> <thư mục> <tên>` cắt thành `<tên>-1..6.png` RGBA.
- **Dựng**: `@style tranh` → `src/engine2d/showtranh.js` (kế thừa `show2d.js`). Tài nguyên ở `episodes/<tập>/tranh/` + `tranh.json` (bgs, ground, pics, covers, chars{prefix,n,def,swollen,loud,map biểu cảm→số ô}). Lệnh mới: `pic <tên> <giây> pop|full|cover|fly`, `<vai> hit [left|right]` (bay văng + mặt sưng), `<vai> heal`.
- **Demo 36 giây**: `episodes/thu-3` (kịch bản + giọng VieNeu đã có sẵn). Đã chụp soát OK (hình đẹp hơn hẳn bản canvas). Chờ lượt Kaggle 2 (`episodes/thu-tranh3`: prop-contract/calendar/tea/money + gag-blow/gag-slam) → cắt nền xanh các prop, chép vào `episodes/thu-3/tranh/` (tên `prop-*.png`, `gag-*.png`; tranh.json đã trỏ sẵn) rồi xuất video.
- Chưa làm: chuyển động nhẹ 1 chi tiết (đuôi sói, mây, cỏ), mở miệng theo giọng bằng 2 ảnh, nâng độ phân giải ảnh (hiện ~400px/nhân vật, phóng 1.4×).

## 28/11 chiều muộn — `episodes/thu-4` (bản hài thô, một giọng) — đang dở
- Tài nguyên Kaggle lượt 3 đã tải (`episodes/thu-tranh4`) và ghép vào `episodes/thu-4/tranh/`: ảnh miệng đóng/mở (`<ten>-<k>c|o.png`) → mở miệng theo giọng; tư thế hành động (`wolf-pose-hit|fly|floor`, `heoca-pose-punch`, `heohai-pose-sign`) dùng lệnh `<vai> pose <tên>` / `pose off`; đuôi sói gợn (`sway` trong tranh.json).
- **Giọng Gemini mới tạo 10/13 câu** (hết lượt giữa chừng, model 3.1-tts-preview đã ghim). **Sau 15:00 chạy tiếp**: `CHUNK_CHARS=1 PYTHONIOENCODING=utf-8 .venv-tts/Scripts/python tools/tao-giong.py thu-4` (chỉ tạo câu thiếu: 008, 010, 013) → `tools/cat-lang.py thu-4` → `tools/tong-cau.py thu-4` (tông từng câu) → xuất 1080p (`scratchpad/export.sh thu-4 thu-4-1080p.mp4 [từ] [đến]`; nhớ đợi dòng AUTOTEST OK).
- Công cụ mới: `tools/tong-cau.py` (tong±N, tocX trong ngoặc), `tools/cat-don.py` (tách nền ảnh đơn), `tools/tranh-kaggle.py` hỗ trợ ảnh tham chiếu (dataset `toon-tranh-refs`).

## 28/11 tối — TẬP 1 viết lại: `episodes/tap-1` (đang làm)
- Kịch bản xong: `episodes/tap-1/script.txt` (81 câu, ~8–9 phút): mở nhại + văn phòng (giữ từ thu-4, đã có đoạn đấm/bay) → 3 căn nhà → M2 nhà rơm (thổi bay) → M3 nhà gỗ (mối + quạt) → M4 nhà gạch (hiệu ứng gió) → M5 thu tiền leo thang (+ ống khói) → M6 họp cư dân (3 mẹo) → M7 nhà sói đêm mưa + bữa cơm (kết). Bộ ba `pose`: soi blow/sad/eat/bill/hit/fly/floor, heoca punch/read, heohai sleep/sign.
- Tranh mới đang tạo trên Kaggle (`episodes/tranh5`): bảng heout, 6 phông (bg-rom/go/gach/hop/thung/com), 5 cover (cover-rom-bay, go-do, ong-khoi, hoadon, thung), 6 pose. Sau đó: `cat-nhanvat.py` cắt heout; job lip (miệng đóng) cho heout; ghép vào `episodes/tap-1/tranh/` + `tranh.json` (bgs map: hometown=bg-rom, flat=bg-go, apartment=bg-gach, room=bg-hop, night=bg-thung, dining=bg-com).
- GIỌNG: 81 câu Gemini cần nhiều ngày (hạn mức ~13 câu/ngày với 3.1, 3.8 gần như 0) → chờ người dùng chọn: gom nhiều ngày / bật billing / VieNeu cả tập.
- LoRA thử (`tools/lora-kaggle.py`, 42 clip, 3,7 phút): lần 3 đang chạy trên Kaggle (`minchill/toon-lora-poc`); lần 1–2 lỗi (đường dẫn dataset, thiếu sentencepiece) đã sửa.
- Bản mở đầu `thu-4` đã xuất: `output/thu-4-1080p.mp4` (87 s, giọng Gemini 3.1 + tong-cau).

## 28/11 — LoRA giọng kênh (VieNeu v3 Turbo) đã chạy được
- POC OK (42 clip → adapter ở `output/lora-poc/ket-qua/adapter`, người dùng nghe thấy "khá ổn"). Huấn luyện chỉ ~1,5 phút trên Kaggle T4.
- Công cụ: `tools/lora-kaggle.py push <dataset> --epochs N` (huấn luyện; cờ `--no-bf16`, gỡ `torchao` trên Kaggle), `tools/lora-tts-kaggle.py push <tập>` / `pull <tập>` (đọc cả tập bằng giọng LoRA trên Kaggle → `episodes/<tập>/voice/NNN.wav`; rồi `cat-lang.py` + `tong-cau.py`), `tools/kho-lora.py` (thu gom clip Gemini thật + lời vào `output/lora-data`), `tools/gom-giong-ngay.ps1` (quy trình hằng ngày).
- **Quy trình dài hạn (người dùng chốt)**: mỗi ngày dùng các key Gemini 3.8 tạo giọng → `kho-lora.py` thu gom → đủ ~15 phút huấn luyện lại v2, ~30 phút v3. KHÔNG đưa câu do LoRA/VieNeu tạo vào dữ liệu (chỉ Gemini thật). Hiện kho: 54 clip, 4,8 phút.
- Tập 1 (`tap-1`) đọc bằng LoRA trên Kaggle (job `toon-lora-tts`); `episodes/du-lieu-tap1` = bản sao kịch bản tập 1 để Gemini tạo dữ liệu hằng ngày (model.txt ghim 3.8).

## 28/11 tối muộn — NỘI DUNG tập 1–3 viết lại (3 vòng soát)
- Kịch bản: `episodes/tap-1` (94 câu), `tap-2` (88 câu), `tap-3` (77 câu); sao lưu các bản cũ `script.vN.bak.txt`. Điểm người soát vòng 3: 7,6 / 7,0 / 7,0 (trước khi sửa vòng 3). Bản đọc: `BAN-DOC-KICH-BAN.md` — ĐANG CHỜ NGƯỜI DÙNG ĐỌC VÀ CHO Ý KIẾN trước khi tạo tranh/giọng tập 2–3 và làm lại giọng tập 1.
- Quy trình soát đã ghi: `QUY-TRINH-SOAT-NOI-DUNG.md`. Tranh tập 2 đã tạo xong trên Kaggle (`episodes/tranh7`, chưa tải/ghép; cần thêm popup-1sao/popup-xanh); tập 3 chưa tạo tranh. `episodes/tap-1/tranh` + giọng LoRA (`tap-1/voice`) là của bản CŨ: phải đọc lại giọng + xuất lại sau khi duyệt nội dung (đổi 40+ câu).
- Tập 3 mới cần: Thỏ (rabbit), Rùa (turtle) bảng biểu cảm; phông studio/hồ/hẻm; cover-live/rua-app/binh/poll/donate/hem/ba-cu/cuoi/sanbay/dich/nguoi-xem/tim.

## 29/11 — Dữ liệu LoRA đa cảm xúc (Gemini 3.8, Fenrir, nâng tông ×1.12 +2st)
- Công cụ mới: `tools/tao-du-lieu-cam-xuc.py` (20 cảm xúc × 5 câu + 12 cảm xúc × 2 câu có nhấn `*chữ*`; mỗi câu 1 lượt gọi, nghe lại đối chiếu lời, lệch/đọc lặp thì đọc lại; hết lượt mọi key thì dừng, chạy lại là tự làm tiếp, không trùng). Ra `output/lora-data/raw_audio/cx_<cảm xúc>_<nn>.wav` + `metadata.csv`; bản chưa nâng tông ở `.cache/lora-cx/raw/`.
- **ĐÃ XONG 8 clip (người dùng nghe: "khá ổn")**: binh-thuong_01, vui_01, cuoi_01, het_01, thi-tham_01, gian_01, chan_01, buon_01. Kho tổng 36 clip, 2,8 phút. Chưa huấn luyện lại (chờ ~15 phút dữ liệu).
- **CHƯA LÀM (lần sau chạy tiếp, tự làm theo thứ tự xen kẽ)**: câu 1 của khoc, so, ngac-nhien, tu-hao, dac-y, nghi, boi-roi, run-ray, buon-ngu, quyet-tam, giai-thich, gat-gong; rồi câu 2–5 của cả 20 cảm xúc; rồi các câu NHẤN NHÁ (`cx_<cảm xúc>_06/07`, 12 cảm xúc). Tổng còn ~100 clip.
- Chạy: `PYTHONIOENCODING=utf-8 .venv-tts/Scripts/python.exe tools/tao-du-lieu-cam-xuc.py` sau 15:00 (hạn mức làm mới). Có thể chạy riêng cảm xúc: thêm tên (vd `khoc so`) hoặc `--toi-da N`.
- Hạn mức: 3.8 chỉ ~8–10 lượt/key/ngày (6 key). Đừng chạy thử lãng phí; câu hay bị đọc lặp nên tốn lượt đọc lại. Muốn nhanh: thêm key, hoặc dùng 3.1 (cần người dùng đồng ý vì khác model). Cờ hạn mức ở `D:/Projects/VIDEOS-GENERATE/video-studio/.gemini/quota.json` (đã sao lưu `.bak-29-11`), có thể lệch so với thực tế.
- Chưa đăng ký Task Scheduler (chờ người dùng đồng ý).
- (29/11 chiều) Thêm nhóm **chui** (giọng chửi hài buột miệng, mẫu người dùng: "Ối giời ơi, mẹ thằng khùng này, tao làm gì mà mày đánh tao!") — 5 câu, xếp ĐẦU danh sách nên lần chạy sau làm trước. Chưa có clip nào; nếu Gemini từ chối/đọc lệch thì hạ mức thô. Còn 1 key hỏng 403 (dự án không có gói miễn phí) đã gỡ.
- (29/11 chiều, hết lượt) **Tiến độ mới nhất: 23 clip cảm xúc** — xong câu 1 của đủ 20 cảm xúc + câu 2 của binh-thuong, vui, cuoi. Kho tổng 51 clip, 3,9 phút. Còn: nhóm chui (5 câu, chưa làm, làm trước), câu 2–5 của các cảm xúc còn lại, câu nhấn nhá. Hết lượt mọi key 3.8 → chạy tiếp sau 15:00 ngày mai.
- (29/11 tối) Chạy lại sau khi xoá cờ: 0 clip mới. Các key vừa "còn lượt" thật ra chỉ còn đúng lượt cuối (bị lượt test của tôi dùng hết) → hết lượt mọi key, cờ giờ đúng. **chui_01 hỏng 2 lần: Gemini đọc dài ~52 s (lan man/đọc lặp) trong khi dự kiến 5,5 s** → ngày mai thử `--toi-da 1 chui` và nếu vẫn lan man thì đổi prompt chửi (bỏ "fast and loud", thêm "read exactly once"). ĐỪNG test từng key bằng lượt TTS thật nữa.
- (29/11) `output/lora-data` (clip giọng + metadata) giờ được commit lên git để đổi máy không mất; mỗi lần có clip mới nhớ `git add output/lora-data`. Key Gemini (`.gemini/keys`) KHÔNG lên git — chép tay khi đổi máy. Adapter LoRA nằm ở Kaggle.

## 29/11 tối — Thử RIG BỘ PHẬN cho Tex (thay hoạt hình đổi khung)
- Lý do: hoạt hình luân phiên khung FLUX giống ảnh tĩnh; người dùng muốn nhân vật tự di chuyển mượt. Hướng thử: tách tranh thành lớp rồi xoay quanh khớp (code không vẽ gì, mọi điểm ảnh là của FLUX).
- `tools/rig-tex.py`: `cat` (cắt 8 lớp từ `episodes/cao-boi/hero-s1.png` → `episodes/cao-boi/rig/`: than, dau, mu, tay_trai, tay_phai, chan_trai, chan_phai, khan_duoi), `xem` (tấm xem trước `output/rig-tex-xem.png`), `clip` (`output/rig-tex.mp4`: thở, chào mũ, đi bộ tại chỗ; render ~3 phút).
- Đa giác cắt vẽ tay theo toạ độ của hero-s1 (tư thế chào mũ, tay chống hông) → chỉ dùng được cho đúng tranh này. Muốn rig đẹp/tổng quát: tạo tranh **tư thế chuẩn dang tay (A-pose)** bằng FLUX, thêm lớp bù phần bị che (inpaint), bộ mắt/miệng thay được cho nói chuyện + chớp mắt, tay cầm súng riêng.
- Còn thiếu: miệng nói theo giọng, chớp mắt, rút súng, hiệu ứng; vài vệt hở nhỏ ở hông/mép mũ khi xoay.

## 29/11 đêm — Nhân vật lắp ghép: thân đứng + ĐỔI MẶT (hướng đang đi, thay rig tay chân)
- Người dùng chốt bỏ Krita; chuyển động chính = thân nhún theo nhịp + đổi mặt theo lời + zoom/lắc/chữ nhấn + SFX (không cử động tay chân phức tạp). Rig bộ phận (`tools/rig-tex.py`) còn lại làm tham khảo; vẫn rách nhẹ khi xoay lớn.
- `tools/mat-prompts.py` → job Kaggle `toon-tranh-mat` (FLUX.2-klein sửa ảnh theo `hero-s1.png`): 8 cảm xúc × (ngậm/mở miệng) + chớp mắt = 17 ảnh ở `episodes/cao-boi/mat/`. Đã chạy xong, độ lệch so với ảnh gốc = 0 px.
- `tools/doi-mat-tex.py xep` ghép vùng mặt (mặt nạ làm mờ viền) lên tranh gốc → `episodes/cao-boi/mat/ghep/`; `clip` dựng clip thử `output/doi-mat-tex.mp4` (nhịp miệng MÔ PHỎNG, chưa gắn giọng thật). Tấm xem `output/doi-mat-xem.png`.
- Việc tiếp: gắn miệng theo âm lượng giọng thật (`hk.envelope`), luật nhịp 2,5–4 s bằng code kiểm timeline, thêm cảm xúc/tư thế thân (1–2 dáng), áp cho nhân vật khác, thêm SFX. Kaggle xếp hàng: dùng `tools/kaggle-xep-hang.sh <slug> <thư mục kernel>`.
- (29/11 đêm) Đã BỎ Krita khỏi quy trình: xoá episodes/cao-boi/krita và các thư mục rig-krita*. Mọi thứ chạy bằng Python.
- (29/11 đêm) **DỌN LẠI + CHỐT HƯỚNG**: xem `HUONG-LAM-NHAN-VAT.md`. Đã xoá rig-tex, bộ dựng cũ (`dung-cao-boi*.py`), lớp rig. Giữ: dang-prompts, mat-prompts, doi-mat-tex, dung-dang-tex, hoat-hinh-khung (tiện ích).
- (30/11) Xây xong hệ thống dựng `tools/tex/` + `tools/tex-dung.py` (xem cuối HUONG-LAM-NHAN-VAT.md). Demo: `episodes/tex-demo/scene.json` → `output/tex-demo-draft.mp4` (QC đạt). Đang chờ job Kaggle `toon-tranh-mat2` (111 ảnh mặt cho hero/dung/chong-hong × 12 cảm xúc × 3 độ mở miệng) rồi dựng lại demo để xem mặt từng dáng.
