# EP01 — THE WORST POLICEMAN: gói tài liệu sản xuất (bước 1)

Nguồn: `episodes/weird-town/ep01/00-kich-ban-goc.md` (kịch bản đã duyệt). Các file này **chỉ sắp xếp lại** kịch bản thành tài liệu sản xuất: không đổi lời thoại, thứ tự, kết thúc hay tính cách. Chỗ nào kịch bản không nêu (ví dụ góc máy một số shot) được ghi rõ là **ĐỀ XUẤT** để người duyệt chấp thuận hoặc sửa.

| File | Nội dung | Tương ứng Phần VII của kịch bản |
|---|---|---|
| `01-shot-list.md` | 25 shot: thời gian, nơi diễn, nhân vật, máy quay, hành động, tài sản còn thiếu, cỡ render | 1. Shot list |
| `02-animation-plan.md` | hành động từng shot → chuyển động thư viện có sẵn / cần làm mới; đạo cụ; hiệu ứng; camera | 2. Animation plan |
| `03-dialogue-sheet.md` | 42 câu thoại: người nói, tiếng Anh, phụ đề Việt, cảm xúc, hướng giọng, ước thời lượng | 3. Dialogue sheet |
| `04-audio-cue-sheet.md` | nhạc nền và SFX từng shot, đối chiếu kho `assets/sfx`, SFX còn thiếu | 4. Audio cue sheet |
| (sau này) | video hoàn chỉnh + báo cáo chất lượng | 5–6 |

## Thứ tự làm (từng bước, không làm cả tập một lần)
0. **Duyệt 4 tài liệu này** (bước hiện tại). Chốt các câu hỏi mở ở cuối mỗi file.
1. Làm tài sản còn thiếu **theo thứ tự cần cho Scene 01** (xem `02-animation-plan.md` mục 5).
2. Dựng **Scene 01** hoàn chỉnh (35 giây: hình, thoại, khẩu hình, âm thanh, phụ đề) → người dùng duyệt → ghi bài học vào `KINH-NGHIEM-LAM-VIDEO.md`.
3. Lặp lại cho Scene 02 … 08, mỗi scene một lượt.

## Ngân sách render (ước lượng, chưa đo cho từng cảnh)
Quy trình Kaggle GPU hiện đo được: khung đầu ~36 s (dựng cảnh), các khung sau ~3 s ở 640×360/16 mẫu; ở 1280×720/48 mẫu dự tính ~8–10 s/khung (chưa đo). Ngoài trời rộng nặng hơn, nội thất nhẹ hơn.

| Scene | Thời lượng | Khung ở 24 fps | Khung nếu render 12 fps rồi nhân đôi | Cỡ |
|---|---|---|---|---|
| 01 | 35 s | 840 | 420 | H (toàn cảnh), M |
| 02 | 45 s | 1080 | 540 | M |
| 03 | 55 s | 1320 | 660 | M |
| 04 | 80 s | 1920 | 960 | H/M |
| 05 | 70 s | 1680 | 840 | L (nội thất) |
| 06 | 40 s | 960 | 480 | L |
| 07 | 35 s | 840 | 420 | L |
| 08 | 30 s | 720 | 360 | L |
| **Tổng** | **390 s** | **9360** | **4680** | |

Đề xuất: render **12 khung/giây** (nhân đôi khung) vì phong cách cartoon 3D chấp nhận được ("on twos"); chỉ cảnh có chuyển động nhanh sát máy mới cần 24 fps. Mọi render đi theo đợt nhỏ, tiếp được (khung đã có thì bỏ qua).

## Quy tắc đã chốt áp dụng cho cả tập
- Thị trấn và nhân vật là 3D thật, không dán ảnh (`memory: town-full-3d-no-decals`).
- Giọng: một giọng kênh "bản 3" + chỉnh cao độ theo vai (xem `03-dialogue-sheet.md`); không dùng Edge TTS.
- Chỉ xem được ảnh tĩnh, không nghe được âm thanh: báo cáo chất lượng sẽ nói rõ phần nào chưa kiểm bằng tai/mắt.
- Phụ đề tiếng Việt cỡ lớn (~47 px trên khung 540 rộng), xuất 1080p.
