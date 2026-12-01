# 03 — DIALOGUE SHEET (EP01: THE WORST POLICEMAN)

Lời thoại tiếng Anh **đúng nguyên văn kịch bản**; phụ đề tiếng Việt lấy từ phần "Dịch" của kịch bản. Chưa có audio: giọng sẽ tạo bằng `tools/wt-giong.py` (Gemini Fenrir "bản 3", ×1.12, +2 nửa cung chung + cao độ riêng từng vai), **mỗi câu một lượt gọi**, rồi kiểm bản chép chữ bằng `tools/nghe-lai.py` (chỉ có chữ, không nghe bằng tai được).

## Giọng từng vai
| Vai | Mô tả trong kịch bản | Cao độ hiện đặt trong `wt-giong.py` | Hiệu ứng |
|---|---|---|---|
| BOB | nam trung bình, hơi cao khi hoảng sợ, tự tin khi ra lệnh | +0 | không |
| SHADOW | nam trầm vừa, hơi khàn, nói nhỏ và bình tĩnh | **−2** (đã đổi từ +2 theo duyệt của người dùng 1/12; file giọng Shadow cũ cần tạo lại) | không |
| MR. GRUMPY | nam trầm, cộc cằn, nói nhanh khi tức giận | −4 | không |
| BEEP | điện tử, rõ ràng, đôi khi có âm robot | +6 | **MỚI** hiệu ứng robot (vocoder/ring-mod nhẹ) |

## Bảng thoại
Ước thời lượng đọc = số từ ÷ 2,6 từ/giây (giọng ×1,12), cộng nghỉ khi có "..." hoặc dấu ngắt. **Đây là ước lượng, cần đo lại sau khi có audio thật.**

| ID | Shot | Vai | Lời thoại (EN) | Phụ đề (VI) | Cảm xúc / mặt | Hướng giọng | ~s |
|---|---|---|---|---|---|---|---|
| B01 | S01-02 | BOB | Another beautiful day to protect this town! | Một ngày tuyệt đẹp nữa để bảo vệ thị trấn này! | happy (tự mãn) | vui, tự tin, hơi khoe khoang; **nhấn "beautiful day" và "protect"** | 2.8 |
| B02 | S01-03 | BOB | Don't worry, everyone. Bob is on duty! | Đừng lo lắng nhé mọi người. Bob đang làm nhiệm vụ đây! | happy (tự hào) | tự tin, ấm | 2.8 |
| B03 | S02-01 | BOB | Everything looks perfectly safe. | Mọi thứ có vẻ hoàn toàn an toàn. | serious (cố nghiêm túc) | trịnh trọng quá mức | 2.0 |
| S01 | S02-03 | SHADOW | Huh? What's this? | Hả? Cái gì đây? | surprised nhẹ | thì thầm, ngạc nhiên | 1.2 |
| S02 | S02-03 | SHADOW | Oh... the cop's wallet. | Ồ... ví của tên cảnh sát. | thinking | nhỏ, hơi chán | 1.8 |
| S03 | S02-03 | SHADOW | Hey! Officer! You dropped your wallet! | Này! Cảnh sát! Anh đánh rơi ví rồi! | annoyed (có ý tốt) | gọi to nhưng vẫn bình tĩnh | 2.4 |
| S04 | S03-01 | SHADOW | Hey! Officer! Wait! | Này! Cảnh sát! Đợi đã! | excited/gấp | vừa chạy vừa gọi | 1.5 |
| B04 | S03-02 | BOB | STOP RIGHT THERE! | Đứng yên ngay đó! | serious | hét ra lệnh, **tự tin** | 1.2 |
| S05 | S03-02 | SHADOW | What? I just want to... | Cái gì? Tôi chỉ muốn... | confused | bị ngắt giữa chừng | 1.5 |
| B05 | S03-02 | BOB | Hands where I can see them! | Giơ hai tay lên để tôi nhìn thấy! | serious | ngắt lời, hách dịch | 2.0 |
| S06 | S03-02 | SHADOW | But I... | Nhưng tôi... | annoyed | bị ngắt tiếp | 0.8 |
| S07 | S03-03 | SHADOW | Are you serious? | Anh nghiêm túc đấy à? | annoyed | khó tin, nhỏ | 1.2 |
| B06 | S03-03 | BOB | Suspect spotted! I repeat, suspect spotted! | Phát hiện nghi phạm! Tôi nhắc lại, đã phát hiện nghi phạm! | serious (phóng đại) | nói vào bộ đàm, nghiêm trọng quá mức | 3.2 |
| S08 | S03-03 | SHADOW | Wait! This is yours! | Đợi đã! Cái này là của anh! | annoyed → gấp | giơ ví, khẩn khoản | 1.5 |
| B07 | S04-01 | BOB | Nobody escapes from Officer Bob! | Không ai có thể thoát khỏi cảnh sát Bob! | excited/angry | oai, hào hùng | 2.2 |
| S09 | S04-01 | SHADOW | I'M TRYING TO HELP YOU! | TÔI ĐANG CỐ GIÚP ANH ĐẤY! | angry | hét, bực dọc | 1.5 |
| S10 | S04-02 | SHADOW | Why is he chasing me?! | Tại sao anh ta lại đuổi theo mình?! | confused | thở dốc, ngơ ngác | 1.6 |
| S11 | S04-02 | SHADOW | Unbelievable... | Không thể tin nổi... | annoyed (bất lực) | thở dài, thấp | 1.2 |
| B08 | S04-03 | BOB | That was... part of my plan! | Đó là... một phần trong kế hoạch của tôi! | smirk gượng | cố tỏ ra tự tin nhưng **hơi run** | 2.0 |
| B09 | S04-03 | BOB | HEY! COME BACK HERE! | NÀY! QUAY LẠI ĐÂY! | angry | hét | 1.4 |
| G01 | S05-01 | GRUMPY | Finally... a peaceful morning. | Cuối cùng... cũng có một buổi sáng yên bình. | annoyed → happy nhẹ | trầm, thở dài hài lòng | 2.4 |
| S12 | S05-02 | SHADOW | Excuse me! I need to... | Xin lỗi! Tôi cần... | surprised | thở hổn hển, bị ngắt | 1.4 |
| B10 | S05-02 | BOB | FREEZE! | ĐỨNG YÊN! | serious | hét lớn | 0.7 |
| G02 | S05-03 | GRUMPY | HEY! WATCH THE MERCHANDISE! | NÀY! CẨN THẬN HÀNG HÓA CỦA TÔI! | angry | hét, nhanh khi tức giận | 2.0 |
| S13 | S05-03 | SHADOW | CAN YOU JUST TAKE YOUR WALLET?! | ANH CÓ THỂ NHẬN LẠI CÁI VÍ CỦA MÌNH ĐƯỢC KHÔNG?! | angry | hét, mất kiên nhẫn | 2.2 |
| B11 | S05-03 | BOB | Drop the stolen goods! | Bỏ tang vật xuống! | serious | vẫn hiểu nhầm, ra lệnh | 1.8 |
| G03 | S05-04 | GRUMPY | WHO'S PAYING FOR ALL THIS?! | AI SẼ TRẢ TIỀN CHO ĐỐNG NÀY?! | angry | hét, nhanh | 2.0 |
| G04 | S05-04 | GRUMPY | I DON'T CARE! PAY FIRST! | TÔI KHÔNG QUAN TÂM! TRẢ TIỀN TRƯỚC ĐI! | angry | cộc cằn dứt khoát | 2.0 |
| BP01 | S06-01 | BEEP | Alert! Running detected! | Cảnh báo! Phát hiện hành động chạy! | happy/máy móc | điện tử, rõ | 1.6 |
| BP02 | S06-01 | BEEP | Officer Bob appears to be chasing a criminal. | Cảnh sát Bob có vẻ đang truy đuổi một tên tội phạm. | normal | điện tử, đều | 2.8 |
| BP03 | S06-02 | BEEP | Initiating assistance mode! | Kích hoạt chế độ hỗ trợ! | excited | điện tử, hăng hái | 1.8 |
| BP04 | S06-03 | BEEP | Mission accomplished. | Nhiệm vụ hoàn thành. | happy | điện tử, tự hào ngây thơ | 1.4 |
| S14 | S06-03 | SHADOW | I need a vacation. | Tôi cần một kỳ nghỉ. | tired | thấp, mệt mỏi | 1.4 |
| B12 | S07-01 | BOB | Alright! It's over! | Được rồi! Kết thúc rồi! | happy | tự tin | 1.2 |
| S15 | S07-01 | SHADOW | Please... just take it. | Làm ơn... cầm lấy nó đi. | tired | nhỏ, nài nỉ mệt | 1.6 |
| B13 | S07-01 | BOB | You're under arrest! | Anh đã bị bắt! | serious | hách dịch | 1.2 |
| S16 | S07-02 | SHADOW | You're the worst policeman I've ever met. | Anh là viên cảnh sát tệ nhất mà tôi từng gặp. | tired/annoyed | bình tĩnh, thẳng thừng | 2.6 |
| B14 | S07-02 | BOB | Thank you! | Cảm ơn! | happy | tự hào (hiểu sai lời khen) | 0.8 |
| B15 | S08-02 | BOB | Wait... this is MY wallet?! | Khoan đã... đây là ví của TÔI sao?! | surprised | cao, hoảng, **nhấn "MY"** | 2.2 |
| S17 | S08-02 | SHADOW | Yes. I've been trying to tell you that. | Đúng vậy. Tôi đã cố nói với anh điều đó từ nãy đến giờ. | annoyed | bình tĩnh, mỉa nhẹ | 3.0 |
| G05 | S08-03 | GRUMPY | And who's paying for my store?! | CÒN AI SẼ TRẢ TIỀN CHO CỬA HÀNG CỦA TÔI?! | angry | hét | 2.2 |
| BP05 | S08-03 | BEEP | Payment detected: Officer Bob. | Đối tượng thanh toán được xác định: Cảnh sát Bob. | normal | điện tử, đều, vô tư | 2.2 |

**Tổng: 42 câu** (Bob 15, Shadow 17, Grumpy 5, Beep 5). **END CARD** (không có thoại): "WEIRD TOWN" / "Normal Day. Weird Ending."

## Quy tắc áp dụng (Phần V.5 kịch bản)
- Mỗi câu gắn đúng nhân vật; không để hai câu chồng nhau trừ khi kịch bản yêu cầu (ở kịch bản hiện tại **không có chỗ nào chồng**; Bob ngắt lời Shadow ở S03-02 được dựng bằng cách cắt câu của Shadow ở "..." rồi Bob nói liền).
- Khẩu hình: dùng `tools/wt-lipsync-chu.py` (khớp theo chữ, cần đúng văn bản thoại) và/hoặc `wt-lipsync.py` (theo âm thanh). Câu bị ngắt ("I just want to...", "But I...", "Excuse me! I need to...") cần kiểm khẩu hình kết thúc đúng chỗ.
- Cảm xúc thoại sẽ điều khiển biểu cảm mặt + cử chỉ qua `L.perform` (xem `02-animation-plan.md`).

## Quyết định (người dùng duyệt 1/12/2026)
1. **Giọng Shadow:** ĐỔI thành **−2** (trong `tools/wt-giong.py`). Giọng Shadow đã tạo trước đó (nếu có) phải tạo lại.
2. **Giọng Beep:** cần hiệu ứng robot thêm; sẽ thử một câu để duyệt trước khi áp cho cả tập (đề xuất ring-modulation nhẹ). *Chưa quyết.*
3. **Câu hét (chữ HOA):** Gemini đọc không ổn định; nếu không đạt thì thêm hướng dẫn "shouting" cho từng câu (đã dùng được ở thử nghiệm trước). *Xử lý khi làm giọng.*
