# Định dạng spec.json của một tập (Chuyện Tôi Kể)

Mỗi tập có `episodes/chuyen-toi-ke/epNN/spec.json`. Mọi công cụ (giọng, ảnh, dựng) chỉ đọc file này. Kiểm tra: `python tools/ctk-validate.py episodes/chuyen-toi-ke/epNN/spec.json`.

```json
{
  "ep": 2,
  "title": "Công chúa Lọ Lem – Đi dự tiệc hay đi phỏng vấn?",
  "music": "vui",
  "characters": [
    {"id": "ke", "name": "Người kể", "voice_kind": "narrator",
     "desc_en": ""},
    {"id": "lolem", "name": "Lọ Lem", "voice_kind": "young_woman",
     "desc_en": "a cartoon young woman named Cinderella, round head, blonde hair in a messy low ponytail, big blue eyes, gray patched work dress and white apron, ..."}
  ],
  "lines": [
    {"id": "001", "who": "ke", "text": "Ngày xửa ngày xưa, ...", "tone": "dry, deadpan", "pause_after": 0.3}
  ],
  "images": [
    {"id": "I01", "prompt": "English prompt for ONE scene image (see rules)", "w": 1344, "h": 768}
  ],
  "shots": [
    {"lines": ["001", "002"], "image": "I01", "motion": "zoom_in", "focus": [0.5, 0.4],
     "sfx": [{"name": "ting", "at": "start"}]}
  ]
}
```

## Quy tắc

**characters**
- Có đúng một nhân vật `voice_kind: "narrator"` (người kể, id `ke`), `desc_en` rỗng.
- `voice_kind` chọn trong: `narrator`, `man`, `deep_man` (nam trầm/phản diện), `young_man`, `boy`, `girl`, `young_woman`, `woman`, `old_woman`, `old_man`, `creature_squeaky` (giọng cao, nhỏ), `creature_gruff` (giọng thô). Mỗi nhân vật nói chuyện khác nhau phải có `voice_kind` hoặc `id` khác nhau để nghe phân biệt; hệ thống tự gán giọng Gemini khác nhau cho các nhân vật cùng kind.
- `desc_en`: MỘT đoạn tiếng Anh cố định mô tả ngoại hình (tuổi, đầu, tóc, mắt, quần áo kèm màu, phụ kiện). Đây là "khoá nhân vật": phải chép NGUYÊN VĂN vào mọi prompt ảnh có nhân vật đó để ảnh giống nhau giữa các cảnh. Lấy chi tiết từ hồ sơ tập (Phần B, prompt nhân vật). Không thêm phụ kiện ngoài hồ sơ.

**lines** (toàn bộ lời đọc theo đúng thứ tự trong video)
- `text`: tiếng Việt, nguyên văn lời thoại/lời dẫn của kịch bản Phần A (bỏ chỉ dẫn diễn trong ngoặc, bỏ tên vai). Đọc thành tiếng được: không ký hiệu lạ, không viết tắt, số viết bằng chữ. Mỗi dòng ≤ 220 ký tự (tách câu dài thành nhiều dòng cùng người nói).
- Giữ cả hook mở đầu, câu chốt hài, đoạn kêu gọi bình luận cuối. Không bỏ câu hài nào của kịch bản; được tinh chỉnh lời nếu câu vô nghĩa khi đọc.
- `tone`: 2–5 từ tiếng Anh về cách đọc ("dry deadpan", "sly, sweet", "panicked, fast"). Không có chữ Việt trong tone.
- `pause_after`: giây im lặng sau dòng (0.2–0.5 thường; 0.6–1.0 sau câu chốt hài).
- Mục tiêu: tổng lời đọc đủ cho 5–8 phút.

**images** (tối đa 16 ảnh/tập; ít hơn càng tốt)
- `prompt` tiếng Anh, mô tả MỘT cảnh: bối cảnh, ai đứng ở đâu, tư thế, biểu cảm khuôn mặt, ánh sáng, cỡ cảnh. Với mỗi nhân vật xuất hiện: chép nguyên văn `desc_en` của nhân vật đó. Không yêu cầu chữ/chữ viết trong ảnh, không bong bóng thoại. Tối đa 3 nhân vật trong một ảnh (ảnh AI hay lỗi khi đông). Phong cách (viền nâu đậm, màu phẳng, phim hoạt hình 2D) được hệ thống thêm tự động; đừng lặp lại.
- Ảnh đa dụng: một ảnh rộng dùng cho nhiều shot nhờ `focus` và `motion` (cắt cận). Mỗi punchline nên có ảnh/biểu cảm riêng khi cần.
- `w`,`h` mặc định 1344×768. Không đổi trừ khi cần.

**shots**
- Các `lines` của các shot ghép lại phải ĐÚNG bằng toàn bộ `lines` theo thứ tự, mỗi dòng đúng một lần. Mỗi shot ≥ 1 dòng, thường 1–4 dòng (4–9 giây).
- `image`: id ảnh. `motion` ∈ `zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `shake` (giật mình/va chạm), `still`. `focus` = [x, y] trong 0..1, điểm trên ảnh mà máy hướng vào (khuôn mặt người đang nói, v.v.).
- Đổi ảnh hoặc cắt cận khoảng 4–7 giây một lần. Không dùng motion liên tục cùng kiểu; xen `still`.
- `sfx` (tuỳ chọn): `name` ∈ `ting`, `boing`, `pop`, `stamp`, `trombone`, `whoosh`, `magic`, `scratch`, `knock`, `steps`, `door`, `thud`, `bell`; `at` ∈ `start`, `end`. Dùng tiết kiệm (≤ 12 sfx/tập).
- `music` ∈ `vui`, `pizzi`, `sax`, `8bit` (nhạc nền mức thấp, lặp suốt tập).
