# Toon Studio: làm video hoạt hình từ kịch bản văn bản

> **Trạng thái 1/12/2026:** dự án hiện làm **WEIRD TOWN** (kênh hài, 4 nhân vật 3D Blender có xương): đọc `CLAUDE.md`, `WEIRD-TOWN.md`, `HUONG-3D-BLENDER.md`, `TIEN-DO.md`. Mọi dự án cũ (film-submarine, cao bồi…) đã xoá. Bộ máy web `src/` bên dưới là code cũ không dùng cho hướng này. Quy trình làm tập: `QUY-TRINH-LAM-TAP.md`.

Bạn viết kịch bản dạng văn bản. Studio sẽ dựng cảnh 3D theo nét vẽ toon 2D (viền nâu đậm, đổ bóng 2 tông), tự tính thời gian, tự chọn góc máy, khớp miệng theo giọng đọc rồi xuất ra file MP4.

## Chạy

```bash
nvm use 24        # cần Node 20 trở lên
npm install       # chỉ cần làm lần đầu
npm run dev       # sau đó mở http://localhost:5180
```

- Chọn tập ở góc trên bên trái.
- Phím `Space` để phát hoặc dừng, `←` `→` để tua 2 giây (giữ thêm `Shift` để tua 10 giây).
- Bấm vào một câu thoại để nhảy đến câu đó.
- Lưu file kịch bản là trình duyệt tự tải lại, vẫn giữ nguyên vị trí đang xem.
- Tab **Xuất video** dùng để xuất MP4. File được ghi thẳng vào thư mục `output/`.
- Chọn **★ Thư viện nhân vật & động tác** để xem trước mọi nhân vật, biểu cảm và động tác.

## Cấu trúc thư mục

```
episodes/<tên-tập>/script.txt     kịch bản (mỗi tập một thư mục)
episodes/<tên-tập>/voice/001.mp3  giọng đọc từng câu (không bắt buộc)
episodes/<tên-tập>/*.mp3          nhạc nền, hiệu ứng âm thanh riêng của tập
assets/                           âm thanh dùng chung cho mọi tập
src/characters/presets.js         nhân vật dựng sẵn: thêm nhân vật mới ở đây
src/engine/                       bộ máy (xem phần "Mở rộng")
output/                           video đã xuất
```

## Viết kịch bản

Có 5 loại dòng:

| Bắt đầu bằng | Ý nghĩa | Ví dụ |
|---|---|---|
| `@` | thiết lập và khai báo nhân vật | `@char moc` |
| `#` | tên phân cảnh (hiện thành nút bấm trên timeline) | `# Cảnh 2: Công viên` |
| `ten (…):` | câu thoại | `moc (happy, wave): Xin chào!` |
| `>` | chỉ đạo diễn xuất. Nhiều lệnh cách nhau bằng `;` | `> lan walk to 2 ; moc turn lan` |
| `//` | ghi chú, bị bỏ qua | `// TODO: thêm nhạc` |

**Thời gian được tính tự động.** Mỗi câu thoại kéo dài theo số chữ, hoặc theo đúng độ dài file giọng đọc nếu có. Lệnh `>` diễn ra ngay tại thời điểm đó và không làm trôi thời gian, trừ các lệnh `wait`, `title`, `transition` và lệnh có chữ `wait` ở cuối.

### Thiết lập (`@`)

```
@title Tên tập
@format 16:9            # hoặc 9:16 (dọc, cho Shorts/TikTok)
@fps 30
@captions subtitle names   # shorts (chữ to hiện dần) | subtitle | off ; thêm "names" để hiện tên người nói
@set park               # bối cảnh lúc bắt đầu
@gap 0.35               # khoảng nghỉ giữa các câu (giây)
@rate 3.4               # tốc độ nói ước lượng (chữ/giây) khi chưa có giọng đọc
@music nhac-nen.mp3 0.25   # nhạc nền, tự hạ nhỏ khi có thoại
@cam manual             # tắt máy quay tự động từ đầu
@outline 0.8            # độ dày nét viền (nên giảm khi dùng nhân vật adult)
@body off               # tắt dáng người tự động theo cảm xúc (mặc định bật; @body 0.6 = nhẹ hơn)
```

### Nhân vật

```
@char moc                                   # dùng preset "moc"
@char hoa preset=lan name="Hoa" color=#8cf hair=long hairColor=#a33
@char ong2 preset=ongba name="Ông Tư" beard=none mustache=#ddd
```

Các thông số có thể đổi:

| Thông số | Giá trị |
|---|---|
| `name` | tên hiện trong phụ đề |
| `hair` | `short` `spiky` `curly` `bob` `long` `bun` `ponytail` `bald` |
| `hairColor`, `skin` | mã màu, ví dụ `#5e4033` |
| `eyes` | `lidded` (mí khép, giống mẫu) `round` `dot` `big` |
| `lashes`, `freckles` | `true` hoặc `false` |
| `brows` | `none` `thin` `thick` |
| `glasses` | `round` `square` `none` |
| `mustache`, `beard` | mã màu hoặc `none` |
| `outfit` | `coat` `suit` `tshirt` `hoodie` `dress` `robe` |
| `color`, `color2` | màu áo chính và màu phụ (sọc, thắt lưng, viền) |
| `tie`, `scarf`, `bow` | màu cà vạt, khăn quàng, nơ tóc |
| `hat`, `hatColor` | `cap` `beanie` `tophat` `straw`, và (bold) `crown` (vương miện vua) `queencrown` `tiara` (công chúa) `coronet` (thái tử) `mitre` (giáo hoàng) `zucchetto` `cowboy` `pirate` (mũ hải tặc hai sừng) `wizard` (mũ phù thuỷ). `metal` = màu kim loại vương miện, `gem` = màu đá quý chính |
| `pants`, `shoes` | màu quần, màu giày |
| `height`, `width`, `head` | tỉ lệ (1 = bình thường). Trẻ em: `height=0.78` |
| `build` | `chibi` (đầu to, mặc định), `adult` (tỉ lệ người trưởng thành, mặt có mũi và nếp mí, tóc 3D có khối) hoặc `bold` (đầu tròn rất to, thân mập, găng tay tròn, viền đen đậm, mắt đen to + lông mày đậm; dùng chung tóc/áo/mũ với `adult`; `skin` tối thì mắt tự chuyển trắng). Xem tập `mau-nhan-vat` |
| `outfit` (adult/bold) | `cardigan` `shirt` `tshirt` `hoodie` `aoba` (áo bà ba) `bo` (đồ bộ) `dress` `suit` `robe` `jacket` `trench` (măng tô) `uniform` `skirt` `vest` `apron`, và `royal` (áo chẽn hoàng gia, viền vàng) `gown` (váy dạ hội dài chạm đất) `cassock` (áo chùng giáo hoàng) `kasaya` (cà sa) `western` (sơ mi + gile da cao bồi) |
| `pattern` (adult/bold) | hoạ tiết áo: `stripes` `floral` `dots` `plaid` `stars` (sao trăng, `patternColor`) |
| `bun`, `fringe`, `accent` | búi tóc `low`/`mid`/`high`; `fringe=false` = không mái; `accent` = màu dây buộc tóc |
| `captionColor` | màu tên trong phụ đề |

**Chi tiết trang phục & khuôn mặt (build=bold)**, ghép tuỳ ý:

| Nhóm | Thông số |
|---|---|
| Khuôn mặt | `scar` = `eye` (sẹo dọc qua mắt) `cheek` `cross` `brow`, `scarSide=left`; `eyepatch=left\|right` (bịt mắt); `wrinkles=true` (nếp nhăn); `stubble=<màu>` (râu lún phún); `mole=left\|right` (nốt ruồi); `lips=<màu>` (son); `browColor` |
| Râu ria | `mustache=<màu>` + `mustacheStyle` = `walrus` (rậm rủ) `handlebar` (vểnh cuộn) `thin` (bút chì); `beard=<màu>` + `beardStyle` = `full` `long` (dài tới ngực) `goatee` (chòm cằm) |
| Áo choàng | `cape=<màu>` (lót = `capeLining`, viền gấu `capeTrim`), `ermine=true` (cổ lông chồn), `pellegrina=<màu>` (áo vai ngắn giáo hoàng) |
| Trên áo | `sash=<màu>` (băng chéo, `sashTrim`), `medals=<số>`, `badge=<màu>` (sao cảnh sát trưởng), `epaulettes=<màu>` (cầu vai), `trim`, `beltColor`, `skirtColor`, `waistBow` |
| Trang sức | `cross=<màu>` (thánh giá đeo ngực), `necklace=<màu>` (chuỗi ngọc), `pendant=<màu>` (mặt dây), `mala=<màu>` (tràng hạt), `earring=<màu>` (+ `earringStyle=pearl`, `earringSide=-1\|1`) |
| Đeo hông | `holster=true` (bao súng), `sheath=<màu>` (bao kiếm) |
| Cầm tay | `held` = `scepter` (quyền trượng) `ferula` (gậy thánh giá) `staff` (gậy pha lê, `glow`) `revolver` `cutlass` (kiếm cong) `sword` `fan` (`fanColor`) `wand` (đũa phép) `mala` |

Nhân vật dựng sẵn: `moc` `lan` `ongba` `bi` `sep` `cohanh` `tom` `mai`, và bộ bold: `vua` `hoanghau` `thaitu` `congchua` `giaohoang` `nhasu` `caoboi` `cuopbien` `phuthuy` (xem tập `mau-nhan-vat`).

Nhân vật được xếp đều theo thứ tự khai báo. Nếu lệnh đầu tiên của nhân vật là `enter`, nhân vật sẽ ẩn cho đến lúc bước vào.

### Câu thoại

```
moc: Câu nói bình thường.
moc (happy): Có biểu cảm.
moc (angry, stomp): Biểu cảm và động tác.
lan (smug, point moc): Chỉ tay vào Mộc.
lan (to moc, crossarms): Nhìn Mộc khi nói, đồng thời khoanh tay (tư thế giữ nguyên sau câu).
bi (shout, cheer): Hét to! (phụ đề to hơn, miệng mở rộng)
moc (whisper): Nói thầm...
lan (close): Ép góc máy cận cảnh cho câu này.
dan: Lời người dẫn chuyện: có phụ đề và giọng, không có nhân vật.
```

Trong ngoặc có thể ghi theo thứ tự bất kỳ:

- biểu cảm, động tác, tư thế
- `to <nv>`: nhìn ai đó khi nói
- `shout` hoặc `whisper`
- tên góc máy, ví dụ `close`
- `nocam`: máy quay tự động bỏ qua câu này

**Biểu cảm còn giữ nguyên sau câu thoại** cho đến khi bạn đổi.

### Lệnh chỉ đạo (`>`)

**Nhân vật** (dùng `all` để ra lệnh cho tất cả):

```
> moc walk to 2              # đi tới x=2 (có thể ghi thêm z: "to 2 -1")
> moc run to lan             # chạy tới cạnh Lan
> moc walk to left wait      # "wait" ở cuối: chờ đi xong mới làm tiếp
> lan enter right to 1.5     # bước vào từ bên phải
> lan exit left              # đi ra khỏi khung hình
> moc at -2                  # đặt vị trí ngay lập tức
> moc turn lan               # quay người về phía Lan (left/right/front/back/auto/<độ>)
> moc look lan               # quay đầu nhìn (camera/left/right/up/down/none/auto)
> moc angry                  # đổi biểu cảm
> moc jump                   # động tác
> moc point lan              # động tác có mục tiêu
> moc crossarms              # tư thế giữ (đổi lại bằng: moc idle)
> moc dance                  # động tác lặp: kéo dài đến động tác kế tiếp hoặc lệnh "moc stop"
> moc emote heart 2          # biểu tượng trên đầu trong 2 giây
> moc hide / moc show
```

Vị trí có thể ghi bằng số hoặc bằng chữ: `left` `right` `center` `farleft` `farright` `offleft` `offright`. Sân khấu rộng khoảng -6 đến 6.

**Cảnh và máy quay:**

```
> wait 1.5
> cam auto                   # máy quay tự động chọn góc theo người nói (mặc định)
> cam close lan              # đặt góc tay (tắt chế độ auto cho đến khi gọi "cam auto")
> cam ots moc lan            # qua vai Mộc nhìn Lan
> cam wide slow              # chuyển góc chậm (cut | smooth | slow)
> set classroom              # đổi bối cảnh
> transition iris 1.2        # chuyển cảnh: fade | iris | wipe [giây] [màu]
> title "Phần 2" "Bí mật" 2.5  # tiêu đề lớn giữa màn hình
> fx shake 0.6               # rung màn hình. Ngoài ra: flash, speedlines, zoom
> board "Bài 1:\nNgủ đủ giấc"  # viết lên bảng (lớp học, văn phòng)
> prop tree at 3 -4          # thêm đạo cụ: tree palm bush bench lamp table chair desk plant sofa box sign
> sfx ding.mp3 0.8           # hiệu ứng âm thanh
> music vui.mp3 0.2 / music stop
```

Tab **Tra cứu** trong Studio liệt kê đầy đủ tên hiện có (bấm vào là sao chép), gồm:

- **Biểu cảm (28):** `neutral` `smile` `happy` `laugh` `smug` `proud` `surprised` `shocked` `sad` `cry` `angry` `furious` `wink` `nervous` `scared` `terrified` (kinh hãi: mắt trợn gân máu, há miệng, mồ hôi túa) `confused` `thinking` `bored` `sleepy` `love` `starry` `determined` `disgusted` `embarrassed` `dizzy` `gloomy` `sleeping`
- **Động tác (30):** `wave` `wavebig` `nod` `shake` `shrug` `jump` `hop` `point` `present` `clap` `bow` `laugh` `facepalm` `cheer` `thumbsup` `scratch` `shiver` `cry` `stomp` `gasp` `sigh` `spin` `punch` `yawn` `lookaround` `explain` `dance` `dance2` `think` `talk`…
- **Tư thế giữ (10):** `idle` `crossarms` `hips` `behind` `shy` `sit` `sleep` `crouch` `pocket` `ready`
- **Góc máy:** `wide` `two` `medium` `close` `xclose` `full` `ots` `low` `high` `orbit` `left` `right` `back`
- **Bối cảnh:** `studio` `park` `night` `room` `classroom` `street` `office` `beach`
- **Biểu tượng:** `!` `?` `?!` `heart` `anger` `sweat` `sparkle` `zzz` `music` `idea` `dots` `gloom` `star`

Nhiều lệnh có tên tiếng Việt không dấu, ví dụ `vui`, `gian`, `vaytay`, `khoanhtay`, `congvien`, `lophoc`.

### Cảm xúc kéo theo dáng người

Đổi biểu cảm (trong câu thoại hoặc bằng lệnh `>`) là cơ thể tự diễn theo, không cần gọi thêm động tác:

- **Phản ứng lúc vừa đổi cảm xúc:** sốc thì giật nảy người, hai tay bật lên. Kinh hãi thì nảy lên và ngả ra sau. Ngạc nhiên thì nhón lùi. Vui thì nhún nhẹ. Giận dữ thì dậm lên.
- **Dáng giữ suốt lúc mang cảm xúc:** sợ thì rụt vai, ôm tay trước ngực, khuỵu gối, run. Buồn thì gục đầu, buông thõng tay. Giận thì chồm tới, siết tay. Lo lắng thì vân vê hai tay, mắt đảo. Tự mãn thì tay đút túi, hếch cằm. Suy nghĩ thì tay chống cằm. Ngại thì gãi đầu. Bối rối thì nhún vai, nghiêng đầu. Ghê thì ngả ra, giơ tay đẩy.

Quy tắc ưu tiên: động tác (`wave`, `point`...) và tư thế ghi rõ trong kịch bản (`hugself`, `covermouth`, `crossarms`...) luôn thắng dáng tự động. Khi đang ngồi hoặc ngồi xổm, chỉ phần thân trên diễn theo cảm xúc. Khi nằm thì không áp dáng. Lúc nói, cử chỉ tay tự động sẽ nhẹ đi nếu cảm xúc đang dùng hai tay.

Chỉnh độ đậm: `@body off` hoặc `@body 0.6` cho cả tập, `body=0.5` (nhẹ) hoặc `body=1.5` (lố hơn) trong dòng `@char` cho từng nhân vật. Xem mẫu đủ 27 cảm xúc ở tập `mau-cam-xuc`. Thêm hoặc sửa dáng ở `src/engine/emotion-body.js`.

### Bộ công cụ không khí và kinh dị

```
@set bedroom                 # bối cảnh trong nhà 3D: apartment | bedroom | corridor | hometown
> mood night 1.5             # không khí: day warm cold evening dawn night warmnight dark blackout [giây chuyển]
> light lamp off             # bật/tắt đèn theo tên trong bối cảnh: on | off | flicker [giây]
> light tube3 flicker 0      # 0 = chập chờn mãi
> knock front 3+2 wait       # gõ cửa theo nhịp (cửa rung + tiếng). "none" = chỉ có tiếng. Thêm soft | wood
> door door feet 1 1.5       # bóng chân dưới khe cửa; ngoài ra: open 0.8 | close | handle 3 | gap 1
> ha phone on / ha torch on  # cầm điện thoại (ánh xanh hắt lên mặt) / đèn pin
> cctv on "CAM 14B" 03:00:09 # khung camera an ninh (cctv off để tắt)
> fx peephole 5              # nhìn qua mắt mèo
> phone call "Mẹ" 3          # màn hình điện thoại phóng to: call | voicemail | missed | lock | off
> text "03:00" 2 big         # chữ: big (đồng hồ) | card (nhãn góc) | note (mảnh giấy, dùng | để xuống dòng) | title
> ambience drone 0.3 2       # âm nền lặp; "ambience stop" = im lặng đột ngột
> sfx sting 0.5              # âm có sẵn: knock knock_soft knock_wood hum drone heartbeat creak step vibrate ring sting swell tick rain static whoosh thud breath click
> cam at x y z look x y z fov 30 slow 4   # tự đặt máy quay, chuyển chậm trong 4 giây
@char giong name="Sau cánh cửa" offscreen=true   # nhân vật chỉ có giọng (phụ đề in nghiêng)
@char ha ... limb=0.72 strands=true              # tay chân mảnh kiểu stickman, lọn tóc mai
```

Tư thế cho phim kinh dị: `lie` (nằm, đặt nhân vật ở chân giường) `situp` `hunch` `cower` `pressear` `peek` `covermouth` `hugself` `frozen`. Động tác: `flinch` `listen` `turnhead` `shudder` `tap`.
Khi đổi bối cảnh, mọi nhân vật tự rời sân khấu. Họ hiện lại khi có lệnh `at`, `enter` hoặc `show`.

### Những gì Studio tự làm

- Người nghe tự quay đầu nhìn người đang nói, thỉnh thoảng gật gù.
- Người nói tự có cử chỉ tay, đầu lắc lư theo nhịp.
- Nhân vật tự chớp mắt, thở, lắc lư khi đứng yên.
- Khăn, đuôi tóc, chỏm tóc đung đưa theo quán tính.
- Đi và chạy không trượt chân. Nhân vật tự quay theo hướng đi.
- Máy quay tự động: luân phiên toàn cảnh, trung cảnh, cận cảnh, qua vai theo người nói. Biểu cảm mạnh sẽ được cắt sang cận cảnh.

## Giọng đọc và khớp miệng

1. Tab **Xuất video**, bấm **Tải danh sách lời thoại (CSV)**. File có số thứ tự, tên file cần đặt và nội dung từng câu.
2. Thu âm hoặc tạo giọng AI cho từng câu. Lưu thành `episodes/<tập>/voice/001.mp3`, `002.mp3`… (nhận cả `.wav`, `.ogg`, `.m4a`).
3. Tải lại Studio:
   - mỗi câu sẽ dài đúng bằng file âm thanh,
   - miệng mở theo âm lượng thật,
   - câu đã có giọng hiện 🎤 trong danh sách.

> Nếu thêm hoặc bớt câu thoại ở giữa kịch bản, số thứ tự các câu phía sau sẽ thay đổi. Hãy làm xong kịch bản rồi mới thu âm.

## Quy trình cho video 10–20 phút

1. Viết kịch bản theo từng phân cảnh `#`. Để máy quay chế độ auto, chỉ đặt góc tay ở những khoảnh khắc quan trọng.
2. Xem trước, sửa lỗi ở tab **Lỗi**.
3. Xuất danh sách lời thoại (CSV), tạo giọng đọc, đặt vào thư mục `voice/`.
4. Xuất thử 15 giây để kiểm tra, sau đó xuất toàn bộ.
   - Chế độ xuất không phụ thuộc thời gian thực: không bị giật hay rớt khung.
   - Trên máy có GPU, tốc độ thường nhanh hơn thời gian thực.
   - Để tab mở trong lúc xuất.

## Mở rộng

| Muốn thêm | Sửa file |
|---|---|
| Nhân vật mới (preset) | `src/characters/presets.js` |
| Biểu cảm | `src/engine/expressions.js` (thêm một bộ tham số khuôn mặt) |
| Dáng người theo cảm xúc | `src/engine/emotion-body.js` (`BODY`: `hold` dáng giữ, `react` phản ứng lúc đổi) |
| Nét vẽ khuôn mặt mới (kiểu mắt, ký hiệu) | `src/engine/face.js` |
| Động tác hoặc tư thế | `src/engine/actions.js`: `GESTURES` (diễn một lần) hoặc `STANCES` (giữ nguyên). Quy ước góc ghi ở đầu file |
| Kiểu tóc, trang phục, mũ | `src/engine/character.js` (`HAIRLINE`, `OUTFITS`, `buildHat`) |
| Bối cảnh | `src/engine/sets.js`: một hàm `paint` vẽ phông 360°, cùng `ground` và `props` |
| Đạo cụ | `src/engine/props.js` |
| Góc máy | `src/engine/camera.js` |
| Biểu tượng, phụ đề, chuyển cảnh | `src/engine/effects.js` |
| Lệnh kịch bản mới | `src/engine/screenplay.js` |

Kiến trúc tóm tắt:

- `screenplay.js` biên dịch văn bản thành timeline.
- `runtime.js` tính trạng thái cảnh tại thời điểm t, chỉ phụ thuộc vào t nên tua tự do được.
- `exporter.js` dựng từng khung hình rồi mã hoá bằng WebCodecs qua Mediabunny, ghi vào `output/`.

Kiểm thử nhanh: mở `http://localhost:5180/?ep=<tập>&t=<giây>` để nhảy đến thời điểm bất kỳ. Thêm `&autotest=1` để tự xuất thử 3 giây.
