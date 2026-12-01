# 02 — ANIMATION PLAN (EP01: THE WORST POLICEMAN)

Quy ước: **LIB** = chuyển động/biểu cảm đã có trong thư viện (`tools/blender/wt_lib.py`); **MỚI** = phải làm thêm. Biểu cảm dùng tên trong `L.EMOTIONS` (normal, serious, happy, excited, laughing, smirk, angry, annoyed, suspicious, surprised, sad, tired, sleepy, thinking, confused).
Nguyên tắc từ kịch bản (Phần III): squash & stretch, anticipation, follow-through, overshoot, phóng đại biểu cảm, có khoảng dừng ngắn trước/sau va chạm để tạo tiếng cười.

## 1. Chuyển động theo shot

| Shot | Nhân vật | Hành động theo kịch bản | Chuyển động | Biểu cảm |
|---|---|---|---|---|
| S01-01 | người dân | đi lại trên đường | `walk` (LIB) cho extras; **MỚI** E01 (đám đông nhỏ) | — |
| S01-02 | Bob | bước ra tự tin, chỉnh mũ, vuốt ngực, ưỡn ngực, cười, ngón cái | `walk` (LIB) bản **MỚI** M01 `walk_proud`; **MỚI** M10 `adjust_cap`, M11 `pat_chest`, M12 `chest_out`, M13 `thumbs_up_self` | happy (mắt to, mày nhướng, cười tự tin) |
| S01-03 | Bob | chào, vấp bậc cửa, suýt ngã, đứng thẳng giả vờ | `salute` (LIB); **MỚI** M20 `trip_recover` | happy → surprised → smirk |
| S02-01 | Bob | tuần tra tay chống hông, nhìn trái/phải, vỗ túi | **MỚI** M02 `patrol_hands_hips` (nền) + `look_left`/`look_right` (LIB) + **MỚI** M14 `pat_pocket` | serious (cố nghiêm túc) |
| S02-02 | Bob, ví | ví rơi, Bob đi tiếp | `walk` bản M01; ví: **MỚI** P01 + vật lý nhẹ | serious |
| S02-03 | Shadow | ra khỏi hẻm rón rén, nhìn quanh, nhặt, mở, nhìn theo, thở dài, nhét túi, đuổi | `sneak` (LIB), `look_left/right` (LIB); **MỚI** M15 `pick_up`, M16 `open_wallet`, M17 `sigh`; sau đó M03 `run_shadow` | suspicious → thinking → annoyed |
| S03-01 | Bob, Shadow | Bob tạo dáng tự hào; Shadow chạy tới; Bob quay lại | Bob: **MỚI** M18 `pose_proud`; Shadow: M03 `run_shadow`; Bob: `startle` rồi `serious` | Bob: happy → surprised → serious |
| S03-02 | Bob, Shadow | ra hiệu dừng, ngắt lời, thổi còi; Shadow nhìn hai tay | Bob: **MỚI** M19 `halt_hand`, M21 `blow_whistle` (P02); Shadow: `look_left`/nhìn xuống tay (LIB `lean_in`/**MỚI** M22 `look_at_hands`), `shrug` | Bob: serious; Shadow: confused → annoyed |
| S03-03 | Bob, Shadow | giật mình, bộ đàm, giơ ví, quay người | Shadow: `startle` (LIB), `shrug` (LIB), **MỚI** M23 `hold_up_wallet`; Bob: **MỚI** M24 `radio_talk` (P03), quay người | Shadow: surprised → annoyed; Bob: serious |
| S04-01 | Bob, Shadow | chỉ tay; chạy | Bob: `point_fwd` (LIB) → **MỚI** M04 `run_bob` (tay vung mạnh, đầu nảy, bước hụt); Shadow: **MỚI** M03 `run_shadow` (nghiêng, tay sát thân, đều) | Bob: angry/excited; Shadow: annoyed |
| S04-02 | Shadow, Bob | chạy vòng đài; nhìn lại; Bob trượt vào đài; Shadow dừng nhìn | M03/M04 chạy theo cung tròn; **MỚI** M25 `look_back_running`; **MỚI** M26 `slip_slide` (anticipation → trượt → bay vào đài); Shadow: `startle` → **MỚI** M17 `sigh` | Shadow: confused → surprised → annoyed (bất lực); Bob: excited → surprised |
| S04-03 | Bob | ngoi lên, mũ lệch, mặt ướt, lắc đầu bắn nước; thấy Shadow chạy xa | **MỚI** M27 `surface_from_water`, M28 `shake_off_water` (+ F01 giọt nước, V01 vật liệu ướt); `point_side` (LIB) | Bob: happy giả (run) → angry |
| S04-04 | Shadow, Bob | chạy vào tiệm | M03, M04; **MỚI** C03 cửa tiệm mở | Shadow: surprised; Bob: angry |
| S05-01 | Grumpy | sau quầy, kiểm tiền, xếp hàng, thở dài hài lòng | **MỚI** M30 `count_money`, M31 `arrange_goods`, M17 `sigh` (bản Grumpy) | annoyed (mặc định cau có) → happy nhẹ (hài lòng) |
| S05-02 | Shadow, Bob, Grumpy | cửa mở mạnh; Bob hét; Grumpy giật bắn; ly rung | Shadow/Bob: M03/M04 vào; Bob: `point_fwd`; Grumpy: `startle` (LIB; **cần bản tay ngắn**); ly: **MỚI** P04 + rung | Grumpy: surprised → angry |
| S05-03 | Shadow, Bob, Grumpy | vòng kệ; Bob va xe đẩy; hộp rơi; Bob xoay và ngã ngồi; Shadow giơ ví | **MỚI** M05 `bump_into`, M32 `spin_and_sit`; xe đẩy/hộp: **MỚI** P05 vật lý; Shadow: M23 `hold_up_wallet`; Grumpy: `angry` (LIB) | Bob: surprised → confused; Shadow: angry/annoyed; Grumpy: angry |
| S05-04 | Grumpy, Bob, Shadow | ra khỏi quầy chống hông; chỉ tay; hai người chỉ nhau | **MỚI** M33 `hands_on_hips`; `point_fwd` mạnh (LIB, chỉnh timing); Bob/Shadow: `point_fwd` | Grumpy: angry; Bob/Shadow: surprised |
| S06-01 | Beep | bước vào, thấy hai người, mắt LED sang xanh sáng | **MỚI** M06 `walk_robot` (cứng, giật nhịp; stiff đã có trong STYLE); **MỚI** V02 LED xanh | happy (mắt xanh) |
| S06-02 | Beep, Bob | tiến lại, mở hai tay, chặn nhầm; Bob va; cả hai ngã | **MỚI** M34 `arms_open_robot`, M05 `bump_into`, M35 `fall_back_legs_up` (Beep), M36 `fall_flat` (Bob) | Beep: excited; Bob: surprised |
| S06-03 | Beep, Bob, Grumpy, Shadow | Beep nằm ngửa chân giơ, LED nhấp nháy; Grumpy ôm đầu; Shadow nhìn | Beep: giữ tư thế M35 + **MỚI** V03 LED nhấp nháy; Grumpy: **MỚI** M37 `hold_head` (tay ngắn: bản dự phòng); Shadow: M17 | Beep: happy; Grumpy: angry/tired; Shadow: tired |
| S07-01 | Bob, Shadow | đứng dậy, phủi bụi, chỉnh mũ; Shadow thở dài, giơ ví; Bob lấy còng | **MỚI** M38 `get_up_dust_off`, M10 `adjust_cap`; Shadow: M17, M23; Bob: **MỚI** M39 `handcuffs_out` (P06) | Bob: happy/smirk; Shadow: tired |
| S07-02 | Shadow, Bob | nói; Bob tự hào; Shadow nhắm mắt thở dài | Shadow: M17 + mắt nhắm (`sleepy` thoáng); Bob: `chest_out` M12 | Shadow: tired; Bob: happy |
| S08-01 | Bob | mở ví, thấy ảnh, nhìn lại mình; mắt to, miệng há | M16 `open_wallet`; **MỚI** M40 `look_at_self`; ví: P01 bản mở + ảnh | normal → surprised phóng đại |
| S08-02 | Bob, Shadow | nói; Shadow khoanh tay; Bob bất động chớp mắt | Shadow: `cross_arms` (LIB); Bob: **MỚI** M41 `frozen_blink` | Bob: surprised; Shadow: annoyed/tired |
| S08-03 | Grumpy, Bob, Beep | chỉ tay; Bob quay đầu; Beep giơ tay; Bob nuốt nước bọt, mồ hôi | Grumpy: `point_fwd` (LIB); Beep: **MỚI** M42 `raise_hand_robot`; Bob: **MỚI** M43 `gulp` + F02 giọt mồ hôi | Bob: surprised → sad/sợ; Grumpy: angry; Beep: normal |

## 2. Đạo cụ (cần dựng 3D)
- **P01** ví nâu (đóng/mở, có ảnh Bob mặc đồng phục bên trong); **P02** còi cảnh sát; **P03** bộ đàm; **P06** còng tay; **P04** ly nước trên quầy (rung được); **P05** xe đẩy hàng (đã có kiểu lưới trong cảnh tiệm, cần tách riêng + lăn) và hộp hàng rơi.
- Đài phun nước: đã có; cần **mặt nước tương tác** để Bob trượt vào.

## 3. Hiệu ứng
- **F01** nước bắn tung tóe (Bob vào đài; Bob lắc đầu). **F02** giọt mồ hôi. **V01** vật liệu ướt cho Bob. **V02** LED xanh/nhấp nháy ở màn hình mặt Beep (mặt Beep hiện là texture; cần kênh phát sáng đổi màu). **V03** nháy LED.
- **Squash & stretch có kiểm soát**: bộ xương hiện chỉ có xoay/dịch chuyển; thêm biến dạng bằng co/giãn thân và gốc theo trục (giới hạn ±15% theo kịch bản "có kiểm soát") — việc MỚI **M50**.

## 4. Camera (C = cần làm)
- **C01** đường máy trên cao trái→phải (S01-01). **C02** zoom nhẹ (S01-02). **C03** máy trong tiệm nhìn ra cửa kính (S04-04). **C04** tracking ngang (S04-01/02). **C05** zoom nhanh vào mặt Bob + cắt đen (S08-03). **C06** END CARD (chữ "WEIRD TOWN / Normal Day. Weird Ending.").
- Máy cố định cho các shot đối thoại (medium close-up); không giữ một góc quá lâu (Phần IV).

## 5. Thứ tự làm tài sản (để dựng Scene 01 trước)
1. Cho **Scene 01**: E01 người dân, C01, cửa đồn mở được (C-door), M01, M10–M13, M20 + bậc cửa tương tác, C02.
2. Cho **Scene 02**: M02, M14, P01 ví, vật lý ví rơi, hẻm nhỏ (set), M15–M17.
3. Cho **Scene 03**: M18, M19, M21 (+P02), M22–M24 (+P03), tạo dáng, camera medium close-up.
4. Cho **Scene 04**: M03, M04, M25–M28, M50 (squash), F01, V01, nước tương tác, C03, C04.
5. Cho **Scene 05–08**: M30–M43, P04–P06, V02–V03, F02, C05–C06.

## 6. Va chạm và xuyên vật thể (Phần V.4 kịch bản)
- Lộ trình mọi nhân vật đi theo **đường cố định** có kiểm tra khoảng cách tối thiểu với tường/kệ/xe đẩy (script kiểm tự động trước khi render).
- Tay Grumpy ngắn nên cử chỉ chạm đầu/mặt dùng bản dự phòng (xem `HUONG-3D-BLENDER.md` mục 7); `hold_head` sẽ dựa vào đó.

## 7. Quyết định (người dùng duyệt 1/12/2026: "đồng ý hết")
1. **Squash & stretch:** dùng co/giãn nhẹ trên thân và gốc (±15%, có kiểm soát). Không dựng lại mô hình mềm.
2. **Người dân (S01-01):** là phông xa nhỏ (đám đông extras đi lại), không phải nhân vật có thoại; dùng thân đơn giản đổi màu, không tính là "thêm nhân vật".
3. **Con hẻm (S02-03):** dựng một hẻm nhỏ giữa tiệm và dãy nhà phía Đông.
4. **Nội thất đồn:** không cần (kịch bản chỉ có Bob bước ra cửa đồn).
