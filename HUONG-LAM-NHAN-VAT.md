# Hướng làm nhân vật (chốt 30/11/2026): thân đậu FLUX nhiều góc nhìn + tay chân dây cao su vẽ bằng code

Mẫu của người dùng ("COFFIN"): thân và đầu là MỘT khối đậu, tay chân chỉ là nét nâu đen mảnh như dây thun, uốn cong tự nhiên theo chuyển động. Đã thử và BỎ: rig bộ phận rời (như con rối), rig da liền kéo lưới ảnh (méo, xấu), thư viện dáng + đổi mặt.

## Cách làm
1. **Thân + đầu = ảnh FLUX** (không tay, không chân), nền xanh #00FF00, tách nền bằng `tools/cat_don.py`. Làm từ ảnh mẫu bằng "sửa ảnh theo tham chiếu" (`tools/rig2/than-coffin-prompts.py`, job Kaggle slug `toon-tranh-rig`, đẩy bằng `tools/tranh-kaggle.py`). Đã có: thân chính diện + 2 biến thể mặt + đèn lồng (`episodes/rig-coffin/`).
2. **Mỗi hướng nhìn một ảnh thân** (`tools/rig2/than-goc-nhin-prompts.py` → `episodes/rig-coffin-goc/`): chính diện, NGHIÊNG (mặt hướng phải, lật cho hướng trái), TỪ SAU. Đi ngang → thân nghiêng; đi vào xa → thân từ sau, nhỏ dần; tiến lại gần → chính diện. Không để nhân vật luôn quay mặt vào màn hình.
3. **Tay chân = dây cao su bằng code** (`tools/rig2/day-cao-su.py`): đường Bézier từ vai/hông tới bàn tay/bàn chân, giữ độ dài (gần thì cong, xa thì căng thẳng), điểm cuối đi theo mục tiêu qua lò xo (có độ nảy, trễ như dây thun). Tham số `leg_stiff`, `leg_k`, `leg_c` chỉnh độ thẳng/cứng của chân.
4. **Đi bộ** (`tools/rig2/di-bo.py`): chu kỳ chân đứng-vung đúng nhịp (chân chống đất trượt lùi so với thân, chân vung nhấc lên), thân nhún và nghiêng; cảnh tiến/lùi dùng `zoom` + toạ độ đất theo phối cảnh.
5. Mặt: thay thân biến thể mặt (ngậm/há miệng/mắt tròn…) do FLUX sinh; đèn lồng và đồ vật là ảnh riêng gắn vào đầu dây tay.

## CÔNG THỨC ĐÃ DUYỆT (30/11 — người dùng: "rất tốt, đúng ý")
**Tạo nhân vật mới (làm lại cho nhân vật khác):**
1. Một ảnh mẫu của nhân vật → `episodes/<nv>/ref.png`.
2. Viết prompts sửa-ảnh-theo-mẫu (copy `tools/rig2/than-coffin-prompts.py`): giữ nguyên đầu/mũ/mặt/áo/nét viền; XOÁ nền (xanh #00FF00), chữ, vật cầm, tay, chân → thân đậu không chi. 3 hạt, chọn hạt sạch nhất (không bóng đổ, chỏm/phụ kiện dính liền, không thừa tay).
3. Các góc nhìn: copy `tools/rig2/than-goc-nhin-prompts.py` (ref = thân chính diện đã chọn): NGHIÊNG (mặt hướng phải; lật ảnh cho hướng trái) và TỪ SAU. Tách nền bằng `tools/cat_don.py` (`key`).
4. Đẩy lên Kaggle: `TRANH_SLUG=toon-tranh-rig python tools/tranh-kaggle.py push <thư mục>` → chờ `kaggle kernels status` = COMPLETE → `pull`. (Chạy GPU T4 ~10–40 phút/job tuỳ hàng chờ.)

**Chuyển động (code, `tools/rig2/`):**
- `day-cao-su.py`: lớp `Char(body, shoulder_y, shoulder_x, hip_x, line_w)`; `render(size, root, tilt, squash, tg, bend, t, zoom)`. `tg` = mục tiêu bàn tay/bàn chân so với neo (`arm_l, arm_r, leg_l, leg_r`) → lò xo → dây Bézier giữ độ dài. Thuộc tính: `leg_k/leg_c` (độ cứng/giảm chấn chân; đi bộ dùng 700/42), `leg_stiff` 0.35 và `arm_stiff` 0.4 (nhỏ = thẳng hơn), `behind` (tập tay/chân vẽ SAU thân), `anch` (ghi đè neo). Dây đi chân luôn sau thân; tay trước thân trừ khi nằm trong `behind`.
- `di-bo.py`: chu kỳ đi theo hướng nhìn — `ngang(d)` thân NGHIÊNG (một vai, hai chân sát nhau, tay xa vẽ sau thân, gối cong về phía trước, thân nghiêng 3° theo hướng đi); `vao_xa` thân TỪ SAU nhỏ dần, chân đang tiến nằm CAO hơn trên màn hình; `lai_gan` CHÍNH DIỆN to dần, chân đang tiến nằm THẤP hơn. `gait(ph)`: chân chống đất trượt lùi đều so với thân, chân vung bước tới + nhấc lên. Thân luôn có nhún (|sin|) và nghiêng nhẹ. Chạy: `python tools/rig2/di-bo.py` → `output/rig2/di-bo/*.gif` + bảng khung.
- Khi thêm chuyển động mới: viết hàm `(t, ch, L, A) → dict(root, tilt, tg, bend, zoom)`; để lò xo "khởi động" 24 khung trước khi lưu; kiểm bằng bảng 8 khung (`bang-*.png`) + GIF.

## Biểu cảm (30/11, đã chạy)
- `tools/rig2/mat-coffin-prompts.py` → job Kaggle: FLUX sửa thân chính diện, CHỈ đổi mặt, 8 cảm xúc (vui, buon, gian, so, soc, nghi-ngo, dac-y, chan) × ngậm/mở miệng × 2 hạt.
- `tools/rig2/doi-mat.py [hạt] [tên=hạt…]`: tính mặt nạ vùng mặt từ độ khác biệt với thân gốc, ghép CHỈ mặt lên thân gốc → thân không xê dịch → `episodes/rig-coffin-mat/final/<cảm xúc>-<dong|mo>.png` (cùng cỡ `than.png`); bảng xem `output/rig2/mat-sheet.png`.
- `tools/rig2/cam-xuc.py`: mỗi cảm xúc = mặt + DÁNG BỘ riêng (vui nhảy + giơ tay; buồn gục + tay buông; giận rung + nắm tay; sợ run + tay che; sốc bật nhảy + dang tay; nghi ngờ nghiêng + tay chống cằm; đắc ý ưỡn ngực + chống hông; chán lả + thở dài). Miệng đổi ngậm/mở theo lời (hiện giả lập; sau nối `tools/rig2/lipsync.py` với giọng thật).
- Mặt `nghi-ngo` và `dac-y` còn giống "giận" → nên sinh lại với prompt khác nếu cần.

## Bối cảnh theo LỚP (cách 1, 30/11)
- `tools/rig2/canh-quan-prompts.py` → job Kaggle `toon-tranh-canh`: nền phòng (dọc 832×1472, giữa sàn để trống), bàn, ghế, ly cà phê (vật nền xanh, tách bằng `cat_don.key`).
- `tools/rig2/canh-quan.py`: thứ tự lớp = nền → ghế → THÂN+CHÂN nhân vật → BÀN → TAY + ly (tay đặt lên bàn nên phải nằm TRƯỚC bàn). Dùng `Char.render(part='body'|'arms', advance=False)` để chèn bàn giữa hai lớp. Ngồi = hạ hông xuống ghế, chân gập dưới bàn; uống = tay tới ly → nâng lên miệng (ly đi theo bàn tay) → đặt xuống; ra cửa = thân từ sau, nhỏ dần theo phối cảnh (`zf(y)`), ánh sáng cửa + loé trắng. Hiệu ứng code: viền tối, bụi bay, hơi nóng, bóng dưới bàn/chân, phủ màu ấm lên nhân vật (`tint`).
- Giới hạn: mỗi góc máy cần ảnh nền riêng (FLUX không giữ cùng một phòng khi đổi góc). Cần đổi góc liên tục → cân nhắc Blender cho riêng cảnh đó.

## Bản chibi theo bảng mẫu người dùng (30/11, thay thân đậu cho Luffy/Zoro/Sanji)
- Ảnh mẫu: `episodes/op2/ref-sheet.png` (đầu to, mắt tròn chấm đen, trang phục đầy đủ, tay chân = nét đen, bàn tay = chấm tròn đen LỚN, chân kết thúc giày đen bầu).
- `tools/rig2/op2-prompts.py` (cắt từng nhân vật từ bảng làm tham chiếu → thân chính diện, bỏ tay/chân/giày) → `op2-mat-prompts.py` (thân NGHIÊNG + 4 cảm xúc × ngậm/mở) → `op2-doi-mat.py` (ghép riêng mặt). Tách nền: tóc xanh của Zoro phải dùng `key(lo=150, hi=50)`; thân/xe màu xanh lá cũng vậy.
- Code: `Char.hand_dot` (chấm tay, 1.55 cho bản chibi), `Char.shoe`/`shoe_dir` (giày đen), `limb_w` (chân dày hơn, Sanji 1.5× thay quần). `M.INK` đổi sang đen thuần.
- Chiêu thức: `tools/rig2/chieu-thuc.py luffy|zoro|sanji|all` (biến môi trường `OP_SET=op2` mặc định; `op` = thân đậu cũ), hiệu ứng ở `tools/rig2/fx.py`; kết quả `output/rig2/chieu-thuc/*.gif`. Mỗi cảnh: mở đầu chính diện + mặt biểu cảm → thân nghiêng tung chiêu → kết chính diện zoom mặt.
- Thân nghiêng của Luffy còn chân/giày nên cắt 20% phía dưới (`body_img`, `cb`).

## Quy trình thiết kế nhân vật mới (mẫu: CAO BỒI, 30/11) — dùng cho mọi nhân vật từ đây
1. Hồ sơ nhân vật (`episodes/cb2/HO-SO-NHAN-VAT.md`): tính cách, 3 chi tiết đặc trưng, màu, vật mang theo.
2. 3 hướng thiết kế × 3 hạt (`tools/rig2/cb2-prompts.py`, không tham chiếu để giữ sáng tạo) → người dùng duyệt + agent độc lập chấm theo thang (nhận diện khi thu nhỏ, chi tiết, cá tính, đồng bộ nét, tiềm năng gag, dễ animate).
3. Vòng thêm chi tiết (`cb2-chi-tiet.py`, FLUX sửa ảnh theo điểm phê bình) → TÁCH NÓN thành lớp riêng + thân không nón (`cb2-tach-non.py`); mỏm tay màu da còn sót xoá bằng code (`cb2-ghep.py`); nón phóng 1.4× lắc được.
4. Biểu cảm 7 × ngậm/mở (`cb2-mat.py` → `cb2-doi-mat.py`), góc nghiêng + từ sau + nón các góc + súng (`cb2-goc.py`).
5. Dựng: `cb2-dung.py` (7 cảm xúc), `cb2-di.py` (đi ngang, đi xa, gag rút súng, nón bay). Bốt cao bồi: `Char.boot` (đinh thúc ngựa vàng).
Giới hạn đã biết: FLUX không theo đúng yêu cầu "nón to hơn 35%", "bao súng buộc dây trên thân", "không mỏm tay" → xử lý bằng tách lớp + code; mép vest bị cắt thẳng sau khi xoá mỏm tay.

## Việc tiếp theo
- ✅ Đã xong: đi ngang trái/phải (thân nghiêng), đi vào xa (thân từ sau), đi lại gần (chính diện).
- Dây tay chui ra sau thân khi vắt ngang mặt; cầm đèn lồng. (✅ Bàn tay = chấm tròn đặc ở đầu dây tay, `hand_dot` mặc định 0.75, đặt 0 để tắt.)
- Đổi mặt theo lời thoại (độ to giọng → miệng; có sẵn `tools/rig2/lipsync.py`), ghép vào dựng cảnh + giọng + SFX.

## Giới hạn đã biết
Thân chỉ xoay nhẹ trong một góc nhìn; đổi góc = đổi ảnh. Dây tay chân là nét đơn giản, không có ngón tay.
