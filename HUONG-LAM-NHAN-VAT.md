# Hướng làm nhân vật hiện tại (chốt 29/11): thư viện dáng + đổi mặt + hiệu ứng code

**Ý chính:** nhân vật không cử động tay chân liên tục. Sức sống đến từ (1) đổi nhanh giữa các DÁNG do FLUX vẽ, (2) đổi MẶT theo cảm xúc/miệng nói, (3) hiệu ứng bằng code (lấy đà, co giãn, rung, loé, bụi, vệt tốc độ, chữ nhấn), (4) SFX dày. Mọi điểm ảnh nhân vật là của FLUX; code không vẽ nhân vật.

## Quy trình
1. **Nhân vật gốc**: một tranh chuẩn (Tex: `episodes/cao-boi/hero-s1.png`).
2. **Dáng** (`tools/dang-prompts.py` → Kaggle job `toon-tranh-dang` → `episodes/cao-boi/dang/dang-<tên>-s<hạt>.png`): FLUX.2-klein SỬA ẢNH GỐC sang dáng khác (đứng, chống hông, bắn, nắm đấm, rút súng, nhảy, ngã; "chỉ tay" hỏng, cần làm lại). Giữ nguyên mũ/khăn/nét vẽ rất tốt.
3. **Mặt** (`tools/mat-prompts.py` → job `toon-tranh-mat` → `episodes/cao-boi/mat/`): 8 cảm xúc × (ngậm/mở miệng) + chớp mắt; `tools/doi-mat-tex.py xep` ghép riêng vùng mặt (mặt nạ mềm viền) lên tranh gốc, độ lệch 0 px. Hiện CHỈ khớp dáng gốc (chào mũ).
4. **Dựng**: `tools/doi-mat-tex.py clip` (thân nhún + đổi mặt + zoom/lắc) và `tools/dung-dang-tex.py` (đổi dáng + hiệu ứng + SFX) → `output/*.mp4`.
5. Kaggle xếp hàng: `bash tools/kaggle-xep-hang.sh <slug> output/kaggle-<slug>/kernel` (đẩy lại tới khi RUNNING), rồi `TRANH_SLUG=<slug> python tools/tranh-kaggle.py pull <thư mục>`.

## Việc tiếp theo (theo thứ tự)
- Đổi mặt cho TỪNG dáng: mỗi dáng sinh vài mặt (ngậm/mở) trực tiếp từ ảnh dáng, hoặc dò vị trí đầu rồi ghép; gộp vào một bộ dựng.
- Miệng khớp giọng thật: lấy độ to giọng LoRA (`hoat-hinh-khung.py` có `envelope`) để mở/ngậm miệng.
- Luật nhịp: kiểm timeline, mỗi 2,5–4 s phải có một thay đổi thị giác (đổi mặt/dáng, zoom, lắc, chữ nhấn).
- Thêm dáng (làm lại "chỉ tay", ngồi, chạy, hoảng, cười ngất), thêm hiệu ứng, thêm nhân vật.
- Ghép vào kịch bản tập thật: bảng cảnh theo mốc giọng, phông (`thu-vien`), SFX (`assets/sfx`).

## Đã bỏ
Rig tay chân bằng lớp bộ phận (rách khi xoay), Krita (đã gỡ cài đặt), dựng bằng đổi khung chạy/vẽ. `tools/hoat-hinh-khung.py` còn giữ vì dùng làm hàm cắt nền + envelope.

---
## Hệ thống dựng `tools/tex/` (30/11) — dựng từ cảnh JSON
Chạy: `python tools/tex-dung.py episodes/tex-demo/scene.json --mode draft|preview|final [--jobs 4] [--qc] [--khung 1.2,3.4]` (draft 1280×720@24, final 1920×1080@30; 4 tiến trình ~30 s cho clip 23 s).

| Module | Việc |
|---|---|
| `assets/characters/tex/character.json` | character master: dáng, cảm xúc, độ mở miệng, thư mục mặt, mặc định |
| `sprites.py` | nạp dáng (cắt nền), ghép mặt theo (dáng, cảm xúc, ngậm/mở/mở to), **mặt nạ mặt tự tính** từ độ khác biệt ảnh |
| `actions.py` | hành động theo pha + easing: idle, talk, laugh, tremble, cry, walk, run (lặp) · pop_in, surprise, draw_gun, recoil, jump, fall, nod, shake_head, shrug, punch_in (một lần) + sự kiện hiệu ứng kèm theo |
| `effects.py` | dust, smoke, sparks, stars, speed_lines, muzzle_flash, sweat, exclaim, question, shock_lines, spiral, hearts, impact |
| `camera.py` | static, slow_push_in/pull_out, pan_left/right, follow, quick_zoom, reaction_zoom, impact_shake, comedic_shake (+ đổi preset giữa cảnh qua `keys`) |
| `text.py` | 9 kiểu (DIALOGUE, NARRATION, IMPORTANT, SHOUT, WHISPER, REACTION, SFX, TITLE, SUBTITLE) × 8 hiệu ứng (FADE_IN, POP_IN, BOUNCE, SLIDE_IN, TYPEWRITER, SHAKE, SCALE, WORD_HIGHLIGHT), tự xuống dòng, lề an toàn |
| `lipsync.py` | từ file giọng: phát hiện tiếng nói + độ to → miệng 0/1/2 (ngậm/mở/mở to); KHÔNG phải âm vị; ghi đè tay được |
| `scene.py` | template cảnh (dialogue, full_character, reaction, action, comedic, emotional, story, explainer), chuyển cảnh (cut, flash, slide, zoom), dựng khung song song, trộn âm (thoại + SFX + nhạc, chống vỡ) |
| `qc.py` | nhịp thị giác ≤ 4 s, chữ trong lề, âm thanh không vỡ, thông số file, đoạn hình đứng yên |

**Giới hạn đã biết:** không có chu kỳ đi/chạy bằng chân (đi kiểu cắt: nhún + nghiêng + trượt), không quay người, lip-sync theo âm lượng chứ không theo âm vị, mặt chỉ có cho dáng đã sinh ảnh mặt (hero, dung, chong-hong). QC kiểm số đo, không thay mắt người.
