// Nhân vật dựng sẵn. Thêm nhân vật mới: copy một mục rồi đổi thông số.
// Xem toàn bộ thông số ở SPEC_DEFAULT trong src/engine/character.js
export const PRESETS = {
  moc: {
    name: 'Mộc', hair: 'short', hairColor: '#5e4033', eyes: 'lidded',
    outfit: 'coat', color: '#efe3cb', scarf: '#e6b84f', captionColor: '#ffd34d'
  },
  lan: {
    name: 'Lan', hair: 'bob', hairColor: '#2f2420', eyes: 'round', lashes: true,
    outfit: 'dress', color: '#f08a7e', color2: '#fff3e0', bow: '#e84a5f', pants: '#f7f2ec', shoes: '#8a3b3b',
    captionColor: '#ff9db0'
  },
  ongba: {
    name: 'Ông Ba', hair: 'bald', hairColor: '#d9d4cc', eyes: 'lidded', glasses: 'round', beard: '#d8d2c8',
    outfit: 'robe', color: '#8a6a50', color2: '#d9b36c', height: 0.95, captionColor: '#e8d5a8'
  },
  bi: {
    name: 'Bi', hair: 'spiky', hairColor: '#3a2a22', eyes: 'big', freckles: true,
    outfit: 'hoodie', color: '#6fa8dc', pants: '#3d4f6b', shoes: '#e45b4b', height: 0.78, head: 1.02, captionColor: '#8fd3ff'
  },
  sep: {
    name: 'Sếp Tùng', hair: 'short', hairColor: '#2a211d', eyes: 'dot', brows: 'thick', mustache: '#2a211d',
    outfit: 'suit', color: '#3c4a66', tie: '#c94f3d', pants: '#2f3a52', shoes: '#1f1a17', width: 1.12, captionColor: '#a9c3ff'
  },
  cohanh: {
    name: 'Cô Hạnh', hair: 'bun', hairColor: '#4a3328', eyes: 'lidded', lashes: true, glasses: 'square',
    outfit: 'coat', color: '#7fae8a', pants: '#4b5a4f', shoes: '#5a3d30', captionColor: '#b5f0c0'
  },
  tom: {
    name: 'Tôm', hair: 'curly', hairColor: '#1f1a17', eyes: 'dot', hat: 'cap', hatColor: '#e0574a',
    outfit: 'tshirt', color: '#fbf6ee', color2: '#e0574a', pants: '#4a6fa5', shoes: '#f4f1ec', skin: '#e9c9a8', captionColor: '#ffb08a'
  },
  mai: {
    name: 'Mai', hair: 'ponytail', hairColor: '#7a4a2e', eyes: 'big', lashes: true,
    outfit: 'tshirt', color: '#f5d26b', color2: '#7fb3e0', pants: '#5a7fb0', shoes: '#fbf6ee', captionColor: '#ffe27a'
  },

  // ===== Bộ nhân vật hoàng gia / tôn giáo / phiêu lưu (build=bold) — xem tập mau-nhan-vat =====
  vua: { // Nhà vua: béo tốt, râu trắng rậm, ria hải mã, vương miện 8 chóp, áo choàng nhung đỏ cổ lông chồn, quyền trượng
    name: 'Nhà Vua', build: 'bold', width: 1.25, skin: '#f6dcc4', hair: 'curly', hairColor: '#eeeae2', eyes: 'lidded', brows: 'thick',
    beard: '#f1ede6', beardStyle: 'full', mustache: '#f6f3ee', mustacheStyle: 'walrus', wrinkles: true,
    hat: 'crown', gem: '#d0263a', outfit: 'royal', color: '#b3262e', color2: '#7a141c', sash: '#2f6bd6', medals: 3,
    cape: '#9e1b28', capeLining: '#f0c23b', capeTrim: '#f0c23b', ermine: true, held: 'scepter',
    pants: '#5a1a22', shoes: '#3a2018', captionColor: '#ffd34d'
  },
  giaohoang: { // Giáo hoàng: trọc, kính tròn, mũ mitre trắng viền vàng, áo chùng trắng + áo vai, thánh giá vàng, gậy thánh giá
    name: 'Giáo Hoàng', build: 'bold', skin: '#f3dcc8', hair: 'bald', eyes: 'lidded', glasses: 'round', wrinkles: true, browColor: '#9a948c',
    hat: 'mitre', outfit: 'cassock', color: '#fbf8f0', color2: '#f2ead8', trim: '#f0c23b', pellegrina: '#fbf8f0', cross: '#f0c23b', held: 'ferula',
    pants: '#efe8da', shoes: '#9e1b28', captionColor: '#fff3c4'
  },
  hoanghau: { // Hoàng hậu: búi cao đỏ nâu, mi cong, son đỏ, nốt ruồi duyên, vương miện vòm, váy tím, chuỗi ngọc trai, áo choàng, quạt
    name: 'Hoàng Hậu', build: 'bold', skin: '#f8e4d4', hair: 'bun', bun: 'high', hairColor: '#7a2e1c', eyes: 'lidded', lashes: true, lips: '#c8243c', mole: 'right',
    hat: 'queencrown', gem: '#2f6bd6', outfit: 'gown', color: '#6a2c8c', color2: '#f0c23b', skirtColor: '#6a2c8c', trim: '#fbf6ee',
    necklace: '#fbf6ee', earring: '#fbf6ee', earringStyle: 'pearl', cape: '#4a1c66', capeLining: '#f0c23b', ermine: true, held: 'fan', fanColor: '#e7d3f2',
    shoes: '#4a1c66', captionColor: '#e6b3ff'
  },
  thaitu: { // Thái tử: tóc vàng rẽ ngôi, vòng vương miện mảnh, áo chẽn xanh dương, cầu vai vàng, băng chéo đỏ, huân chương, kiếm bên hông
    name: 'Thái Tử', build: 'bold', skin: '#f7e2cf', hair: 'sidepart', hairColor: '#e8bf4f', eyes: 'round', brows: 'thick',
    hat: 'coronet', gem: '#d0263a', outfit: 'royal', color: '#2c4f9e', color2: '#fbf6ee', sash: '#c9262f', medals: 2, epaulettes: '#f0c23b',
    sheath: '#3a2418', pants: '#fbf6ee', shoes: '#2a1a14', captionColor: '#9cc3ff'
  },
  congchua: { // Công chúa: tóc dài gợn sóng vàng, mắt to mi dài, má hồng, tàn nhang, vương miện nhỏ, váy hồng nơ eo, vòng cổ, đũa phép
    name: 'Công Chúa', build: 'bold', height: 0.92, skin: '#fbe7dc', hair: 'wavy', hairColor: '#f2c85b', eyes: 'big', lashes: true, freckles: true, lips: '#f0708a',
    hat: 'tiara', gem: '#f25c9a', outfit: 'gown', color: '#f29bb8', color2: '#fbf6ee', skirtColor: '#f6b3cb', trim: '#fbf6ee', waistBow: '#e8558a',
    necklace: '#fbf6ee', pendant: '#f25c9a', held: 'wand', shoes: '#f29bb8', captionColor: '#ffb3cc'
  },
  nhasu: { // Nhà sư: đầu trọc, mắt lim dim hiền, nếp nhăn, cà sa nghệ quấn chéo, tràng hạt to đeo cổ, tràng hạt cầm tay
    name: 'Nhà Sư', build: 'bold', skin: '#e9c8a4', hair: 'bald', eyes: 'lidded', wrinkles: true, browColor: '#3a2a22',
    outfit: 'kasaya', color: '#e88a1a', color2: '#c4620f', mala: '#6a3b1f', held: 'mala',
    pants: '#e88a1a', shoes: '#6a4a2a', captionColor: '#ffc078'
  },
  caoboi: { // Cao bồi: mũ da nâu, râu lún phún, ria hải mã, sẹo má, khăn rằn đỏ, sơ mi caro + gile da, sao cảnh sát trưởng, bao súng, súng lục
    name: 'Cao Bồi', build: 'bold', skin: '#e8bf98', hair: 'short', hairColor: '#5a3a22', eyes: 'lidded', brows: 'thick',
    stubble: '#4a3020', mustache: '#5a3a22', mustacheStyle: 'walrus', scar: 'cheek', scarSide: 'left',
    hat: 'cowboy', hatColor: '#8a5a32', scarf: '#c9262f', outfit: 'western', color: '#c9433a', color2: '#7a4a28', pattern: 'plaid', badge: '#f0c23b',
    holster: true, held: 'revolver', pants: '#3f5f8f', shoes: '#6b3f22', captionColor: '#ffb36b'
  },
  cuopbien: { // Cướp biển: bịt mắt, sẹo dọc mắt, râu dê đen, khuyên tai vàng, mũ hai sừng đầu lâu, áo măng tô đỏ đô, đai lưng, kiếm cong
    name: 'Thuyền Trưởng', build: 'bold', skin: '#e2b48c', hair: 'long', hairColor: '#1f1a17', eyes: 'lidded', brows: 'thick',
    eyepatch: 'right', scar: 'eye', scarSide: 'left', beard: '#1f1a17', beardStyle: 'goatee', mustache: '#1f1a17', mustacheStyle: 'handlebar',
    earring: '#f0c23b', earringSide: -1, hat: 'pirate', outfit: 'trench', color: '#7a1c22', color2: '#f0c23b', sash: '#2a2a3a', sashTrim: '#f0c23b',
    held: 'cutlass', pet: 'parrot', pants: '#2a2420', shoes: '#1a1412', captionColor: '#ff8f8f'
  },
  phuthuy: { // Phù thuỷ: râu trắng dài tới ngực, ria rậm, lông mày bạc, mũ nhọn gập có sao, áo chùng xanh hoạ tiết sao trăng, gậy pha lê
    name: 'Phù Thuỷ', build: 'bold', skin: '#f2d8c2', hair: 'long', hairColor: '#e9e6e0', eyes: 'lidded', brows: 'thick', browColor: '#bdb8b0', wrinkles: true,
    beard: '#f3f1ec', beardStyle: 'long', mustache: '#f6f4ef', mustacheStyle: 'walrus',
    hat: 'wizard', hatColor: '#2c3f8f', outfit: 'robe', color: '#2c3f8f', color2: '#1f2d6a', pattern: 'stars', held: 'staff',
    pants: '#2c3f8f', shoes: '#3a2a22', captionColor: '#a9c3ff'
  },

  // ===== Series "SỐNG SÓT TUỔI 28" — châm biếm đời thường (build=bold) — xem tập ba-ngay-co-luong =====
  teo: { // Tèo, 28 tuổi: nhân viên văn phòng lương 9 triệu. Tóc rối, kính tròn, quầng thâm, râu lún phún, sơ mi xanh nhạt + cà vạt nới lỏng
    name: 'Tèo', build: 'bold', skin: '#f4d9bf', hair: 'spiky', hairColor: '#2a211d', eyes: 'lidded', glasses: 'round', eyebags: true, stubble: '#3a2a22',
    outfit: 'shirt', color: '#dfe9f5', tie: '#3a4f8f', pants: '#3a3f4a', shoes: '#2a211d', captionColor: '#8fd3ff'
  },
  sephung: { // Sếp Hùng: hói, bụng phệ, ria bút chì, kính vuông, vest chật, cà vạt đỏ — "công ty mình là một gia đình"
    name: 'Sếp Hùng', build: 'bold', width: 1.4, skin: '#f1cfae', hair: 'bald', eyes: 'dot', brows: 'thick', glasses: 'square', mustache: '#2a211d', mustacheStyle: 'thin',
    outfit: 'suit', color: '#3c4a66', tie: '#c9262f', pants: '#2f3a52', shoes: '#1f1a17', gait: 'swagger', captionColor: '#a9c3ff'
  },
  linh: { // Chị Linh: đồng nghiệp hóng hớt, bán mỹ phẩm online trong giờ làm. Tóc bob nâu, son đỏ, nốt ruồi, khuyên tai, áo len hồng
    name: 'Chị Linh', build: 'bold', skin: '#f7e0d0', hair: 'bob', hairColor: '#5a2e22', eyes: 'lidded', lashes: true, lips: '#d0466a', mole: 'left', earring: '#f0c23b',
    outfit: 'cardigan', color: '#f2a7c0', color2: '#fbf6ee', pants: '#4a4f5a', shoes: '#7a2e3a', captionColor: '#ffb3cc'
  },
  me: { // Mẹ Tèo ở quê: búi tóc muối tiêu, áo bà ba hoa, nếp nhăn — "bao giờ cưới?", "thằng Bin con bác Tư..."
    name: 'Mẹ', build: 'bold', skin: '#e8c4a0', hair: 'bun', bun: 'low', hairColor: '#7a726a', eyes: 'lidded', wrinkles: true,
    outfit: 'aoba', color: '#6f8f5a', color2: '#e8dcc0', pattern: 'floral', pants: '#2a2622', shoes: '#5a3d30', captionColor: '#c8f0a0'
  },
  bin: { // Bin "con nhà người ta": lương 100 triệu, tóc vuốt, kính râm, vest trắng — khiêm tốn một cách đáng ghét
    name: 'Bin', build: 'bold', skin: '#f4d9bf', hair: 'sidepart', hairColor: '#1a1512', eyes: 'lidded', glasses: 'sun', brows: 'thick',
    outfit: 'suit', color: '#f4f1ea', tie: '#c9a04a', pants: '#f4f1ea', shoes: '#8a5a32', captionColor: '#ffe27a'
  },
  ngoc: { // Ngọc: người yêu của Tèo, sống ảo — tóc dài, mi cong, son hồng, váy hồng, vòng cổ, luôn cầm điện thoại
    name: 'Ngọc', build: 'bold', height: 0.95, skin: '#fbe7dc', hair: 'long', hairColor: '#3a2418', eyes: 'big', lashes: true, lips: '#e0567a',
    outfit: 'dress', color: '#f6a9c4', color2: '#fbf6ee', necklace: '#fbf6ee', shoes: '#f6a9c4', captionColor: '#ffb3e0'
  },
  banam: { // Bà Năm chủ trọ: tóc uốn xoăn, đồ bộ hoa, dây chuyền vàng to, son đỏ — tiền điện 4.000đ/số, tối nào cũng livestream
    name: 'Bà Năm', build: 'bold', width: 1.25, skin: '#f1cfae', hair: 'curly', hairColor: '#2a201c', eyes: 'lidded', lips: '#c8243c', wrinkles: true,
    outfit: 'bo', color: '#e7a33b', color2: '#c9262f', pattern: 'floral', pendant: '#f0c23b', necklace: '#f0c23b', earring: '#f0c23b',
    pants: '#e7a33b', shoes: '#c9262f', gait: 'swagger', captionColor: '#ffc078'
  },
  shipper: { // Anh shipper: mũ bảo hiểm xanh, áo khoác xanh, râu lún phún — luôn tới sai thời điểm
    name: 'Anh Shipper', build: 'bold', skin: '#e2b48c', hair: 'short', hairColor: '#1f1a17', eyes: 'round', stubble: '#2a211d',
    hat: 'helmet', hatColor: '#1f9d55', outfit: 'jacket', color: '#1f9d55', color2: '#f4f1ea', pants: '#2a2f3a', shoes: '#1a1412', captionColor: '#7dff9a'
  },
  // ===== Tập thử "HỌC THÊM" (học sinh nhí cao 0.78) =====
  tuancon: { // Tuấn hồi nhỏ: tóc dựng, mắt to, áo sơ mi trắng học sinh, khăn quàng đỏ, quần soóc xanh
    name: 'Tuấn', build: 'bold', height: 0.78, skin: '#f4d9bf', hair: 'spiky', hairColor: '#2a211d', eyes: 'big', freckles: true,
    outfit: 'shirt', color: '#fbfbf6', tie: '#d9262f', pants: '#2f3a5a', shoes: '#3a2a22', captionColor: '#8fd3ff'
  },
  tuankiem: { // Tuấn nhí cầm kiếm (khung gag "đấu trùm MÔN HÓA")
    name: 'Tuấn', build: 'bold', height: 0.78, skin: '#f4d9bf', hair: 'spiky', hairColor: '#2a211d', eyes: 'big', freckles: true,
    outfit: 'shirt', color: '#fbfbf6', tie: '#d9262f', pants: '#2f3a5a', shoes: '#3a2a22', held: 'sword', captionColor: '#8fd3ff'
  },
  botuan: { // Bố Tuấn: mập, ria mép, mắt lim dim buồn ngủ, áo phông xám — sợ vợ, họp gì cũng ngủ
    name: 'Bố Tuấn', build: 'bold', width: 1.25, skin: '#ecc29c', hair: 'short', hairColor: '#2a211d', eyes: 'lidded', mustache: '#2a211d', mustacheStyle: 'walrus', stubble: '#3a2a22',
    outfit: 'tshirt', color: '#9aa3ad', color2: '#6f7a86', pants: '#3a3f4a', shoes: '#2a211d', captionColor: '#9ad1ff'
  },
  cohang: { // Cô Hằng chủ nhiệm 6A: tóc đuôi ngựa, kính vuông, áo dài trắng... (cardigan xanh) — nghiêm, đọc điểm công khai
    name: 'Cô Hằng', build: 'bold', skin: '#f4d9bf', hair: 'ponytail', hairColor: '#1f1a17', eyes: 'lidded', lashes: true, glasses: 'square', lips: '#b0465a',
    outfit: 'cardigan', color: '#4f8f9a', color2: '#fbf6ee', pants: '#2a2f3a', shoes: '#1a1412', gait: 'swagger', captionColor: '#9af0e0'
  },
  mcthoisu: { // MC bản tin thời sự: vest xanh đậm, tóc rẽ ngôi, nghiêm trang tuyệt đối
    name: 'MC Thời sự', build: 'bold', skin: '#f4d9bf', hair: 'sidepart', hairColor: '#1f1a17', eyes: 'lidded', brows: 'thick',
    outfit: 'suit', color: '#1f3466', tie: '#c9262f', pants: '#1f3466', shoes: '#1a1412', captionColor: '#9fd0ff'
  },
  banoi: { // Bà nội: tóc búi bạc, kính lão, áo bà ba nâu, phúc hậu — "hỗ trợ 5 sao hệ Nước Mắt"
    name: 'Bà nội', build: 'bold', skin: '#ecc9a8', hair: 'bun', bun: 'low', hairColor: '#cfc8bc', eyes: 'lidded', glasses: 'round', wrinkles: true, blushBase: 0.4,
    outfit: 'aoba', color: '#8a5a3a', color2: '#efe6d2', pants: '#2a2622', shoes: '#5a3d30', gait: 'shuffle', captionColor: '#ffd9a0'
  },
  thaytoan: { // Thầy Toàn chủ nhiệm 7B: ria mép, kính vuông, sơ mi xanh cà vạt — nói bằng "từ điển giáo viên"
    name: 'Thầy Toàn', build: 'bold', skin: '#e9c29c', hair: 'short', hairColor: '#2a211d', eyes: 'lidded', glasses: 'square', mustache: '#2a211d', mustacheStyle: 'thin',
    outfit: 'shirt', color: '#cfe0f0', tie: '#2a4f8f', pants: '#3a3f4a', shoes: '#1a1412', captionColor: '#b5e0ff'
  },
  phhoi: { // phụ huynh "pháp sư hỏi bài": kính tròn to, sơ mi caro, cầm sổ — hỏi 40 câu
    name: 'Bác Hỏi', build: 'bold', skin: '#f1cfae', hair: 'buzz', hairColor: '#3a3a3a', eyes: 'round', glasses: 'round', stubble: '#4a4a4a',
    outfit: 'shirt', color: '#9fb88a', pattern: 'plaid', color2: '#6f8a5a', pants: '#4a4f5a', shoes: '#3a2a22', captionColor: '#c8f0a0'
  },
  phlive: { // phụ huynh "sát thủ sống ảo": tóc dài uốn, kính râm cài đầu, son đỏ, luôn livestream
    name: 'Chị Livestream', build: 'bold', skin: '#fbe7dc', hair: 'wavy', hairColor: '#6a3a22', eyes: 'big', lashes: true, lips: '#e0335a', earring: '#f0c23b',
    outfit: 'dress', color: '#e05a8a', color2: '#fbf6ee', shoes: '#e05a8a', captionColor: '#ffb3d0'
  },
  phnham: { // phụ huynh "lạc trôi": đội mũ lưỡi trai, áo khoác gió, mặt ngơ ngác — đến nhầm lớp
    name: 'Chú Lạc Trôi', build: 'bold', skin: '#e2b48c', hair: 'short', hairColor: '#1f1a17', eyes: 'dot', hat: 'cap', hatColor: '#2f6bd6',
    outfit: 'jacket', color: '#3a8f6a', color2: '#fbf6ee', pants: '#2a2f3a', shoes: '#f4f1ec', captionColor: '#9af0c0'
  },
  tuangia: { // Tuấn năm 90 tuổi: tóc bạc, nếp nhăn, ria trắng, kính tròn, chống gậy
    name: 'Ông Tuấn', build: 'bold', skin: '#ecc9a8', hair: 'bald', hairColor: '#d9d4cc', eyes: 'lidded', glasses: 'round', wrinkles: true, beard: '#efece6', beardStyle: 'goatee',
    mustache: '#efece6', mustacheStyle: 'walrus', browColor: '#efece6', outfit: 'cardigan', color: '#8a7a6a', color2: '#efe6d2', pants: '#4a4f5a', shoes: '#3a2a22',
    gait: 'shuffle', captionColor: '#8fd3ff'
  },
  linhcon: { // Linh hồi nhỏ: tóc hai bím, má hồng, mắt to, áo hồng — vui tính, đáng yêu, hay cho mượn tiền... và hay đánh rắm
    name: 'Linh', build: 'bold', height: 0.78, skin: '#fbe7dc', hair: 'twintails', hairColor: '#3a2418', eyes: 'big', lashes: true, blush: true,
    outfit: 'tshirt', color: '#f6a9c4', color2: '#fbf6ee', pants: '#5a7fb0', shoes: '#f6a9c4', gait: 'prance', captionColor: '#ffb3e0'
  },
  linhgia: { // Linh năm 90 tuổi, nằm viện: tóc búi bạc, nhăn, áo bệnh nhân sọc xanh
    name: 'Bà Linh', build: 'bold', skin: '#f1d6c2', hair: 'bun', bun: 'low', hairColor: '#a8a29a', eyes: 'lidded', wrinkles: true,
    outfit: 'shirt', color: '#a9cfe0', color2: '#fbf6ee', pattern: 'stripes', pants: '#a9cfe0', shoes: '#f4f1ea', gait: 'shuffle', captionColor: '#ffb3e0'
  },
  metuan: { // Mẹ Tuấn: tóc xoăn ngắn, áo bộ hoa, tạp dề — nghiêm khắc, tin hết lời các mẹ khác
    name: 'Mẹ Tuấn', build: 'bold', skin: '#f1cfae', hair: 'wavy', hairColor: '#2a201c', eyes: 'lidded', lips: '#c8435a',
    outfit: 'bo', color: '#7fa3c9', color2: '#fbf6ee', pattern: 'floral', pants: '#7fa3c9', shoes: '#5a3d30', captionColor: '#c8f0a0'
  },
  cothu: { // Cô Thu dạy luyện chữ: tóc búi, kính lão, áo bà ba tím, nếp nhăn — "chữ con chị như chữ Thái"
    name: 'Cô Thu', build: 'bold', skin: '#ecc9a8', hair: 'bun', hairColor: '#5a5048', eyes: 'lidded', glasses: 'round', wrinkles: true, lips: '#b0465a',
    outfit: 'aoba', color: '#8a6aa8', color2: '#efe6d2', pants: '#2a2622', shoes: '#5a3d30', gait: 'shuffle', captionColor: '#e0c8ff'
  },
  conga: { // Cô Nga dạy hóa: tóc dài kẹp, kính vuông, son đỏ, áo len xám — nói tiếng "người ngoài hành tinh"
    name: 'Cô Nga', build: 'bold', skin: '#f4d9bf', hair: 'ponytail', hairColor: '#1f1a17', eyes: 'lidded', glasses: 'square', lips: '#c8243c', mole: 'right',
    outfit: 'cardigan', color: '#7d8590', color2: '#fbf6ee', pants: '#2a2f3a', shoes: '#1a1412', captionColor: '#b5f0c0'
  },
  mehs1: { // Mẹ học sinh 1 (chuyên "bơm đểu"): tóc xoăn, dây chuyền vàng, áo khoác đỏ
    name: 'Mẹ Hải', build: 'bold', width: 1.1, skin: '#f1cfae', hair: 'curly', hairColor: '#3a2418', eyes: 'lidded', lips: '#c8243c', necklace: '#f0c23b', earring: '#f0c23b',
    outfit: 'jacket', color: '#c9433a', color2: '#fbf6ee', pants: '#2a2622', shoes: '#7a2e3a', captionColor: '#ffc078'
  },
  mehs2: { // Mẹ học sinh 2: tóc bob, kính râm cài đầu (đội như mũ), áo cardigan vàng
    name: 'Mẹ Vy', build: 'bold', skin: '#f7e0d0', hair: 'bob', hairColor: '#5a2e22', eyes: 'big', lashes: true, lips: '#e0567a',
    outfit: 'cardigan', color: '#f2c94c', color2: '#fbf6ee', pants: '#4a4f5a', shoes: '#c9a04a', captionColor: '#ffe27a'
  },
  hs1: { name: 'Hải', build: 'bold', height: 0.78, skin: '#e9c9a8', hair: 'buzz', hairColor: '#1f1a17', eyes: 'dot', outfit: 'shirt', color: '#fbfbf6', tie: '#d9262f', pants: '#2f3a5a', shoes: '#1f1a17', captionColor: '#ffb08a' },
  hs2: { name: 'Vy', build: 'bold', height: 0.76, skin: '#fbe7dc', hair: 'ponytail', hairColor: '#7a4a2e', eyes: 'big', lashes: true, outfit: 'tshirt', color: '#f5d26b', pants: '#5a7fb0', shoes: '#fbf6ee', captionColor: '#ffe27a' },
  hs3: { name: 'Nam', build: 'bold', height: 0.8, skin: '#f4d9bf', hair: 'short', hairColor: '#2a211d', eyes: 'round', glasses: 'round', outfit: 'tshirt', color: '#7fc4a0', pants: '#3a3f4a', shoes: '#e45b4b', captionColor: '#7dff9a' }
};
