// Lớp phủ cho phim kinh dị: tối viền, nhiễu hạt, camera an ninh, mắt mèo, chữ, màn hình điện thoại
export function drawVignette(g, W, H, k) {
  if (k <= 0.01) return;
  const gr = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.hypot(W, H) * 0.6);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(0,0,0,${Math.min(0.9, k)})`);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
}

let grainCv = null;
export function drawGrain(g, W, H, k, frame) {
  if (!grainCv) {
    grainCv = document.createElement('canvas'); grainCv.width = grainCv.height = 256;
    const c = grainCv.getContext('2d'), id = c.createImageData(256, 256); let s = 12345;
    for (let i = 0; i < id.data.length; i += 4) { s = (s * 1103515245 + 12345) >>> 0; const v = s >>> 24; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
    c.putImageData(id, 0, 0);
  }
  g.save(); g.globalAlpha = Math.min(0.35, k * 1.6); g.globalCompositeOperation = 'overlay';
  const ox = (frame * 73) % 256, oy = (frame * 151) % 256, sc = Math.max(1, H / 540);
  g.scale(sc, sc); g.translate(-ox, -oy);
  for (let x = 0; x < W / sc + 512; x += 256) for (let y = 0; y < H / sc + 512; y += 256) g.drawImage(grainCv, x, y);
  g.restore();
}

const pad2 = n => String(n).padStart(2, '0');
/** Khung camera an ninh: đen trắng, vạch quét, REC, đồng hồ chạy */
export function drawCCTV(g, W, H, o, age, tmp, frame) {
  if (tmp.width !== W || tmp.height !== H) { tmp.width = W; tmp.height = H; }
  const tc = tmp.getContext('2d'); tc.clearRect(0, 0, W, H); tc.drawImage(g.canvas, 0, 0);
  g.save(); g.filter = 'grayscale(1) contrast(1.35) brightness(1.3)'; g.drawImage(tmp, 0, 0); g.filter = 'none';
  g.fillStyle = 'rgba(40,70,60,0.18)'; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(0,0,0,0.16)'; for (let y = frame % 4; y < H; y += 4) g.fillRect(0, y, W, 1.5);
  const roll = (age * 0.12 % 1) * H; g.fillStyle = 'rgba(255,255,255,0.05)'; g.fillRect(0, roll, W, H * 0.06);
  const fs = H * 0.04; g.font = `700 ${fs}px Consolas,"Courier New",monospace`; g.textBaseline = 'top';
  g.shadowColor = '#000'; g.shadowBlur = 4;
  if (Math.floor(age * 1.6) % 2 === 0) { g.fillStyle = '#ff3b30'; g.beginPath(); g.arc(W * 0.05, H * 0.065, fs * 0.32, 0, 7); g.fill(); }
  g.fillStyle = '#f2f2f2'; g.textAlign = 'left'; g.fillText('REC', W * 0.05 + fs * 0.6, H * 0.045);
  g.textAlign = 'right'; g.fillText(o.label, W * 0.95, H * 0.045);
  const [hh, mm, ss] = o.clock.split(':').map(Number), tot = hh * 3600 + mm * 60 + (ss || 0) + Math.floor(age);
  g.textAlign = 'left'; g.textBaseline = 'bottom';
  g.fillText(`${pad2(Math.floor(tot / 3600) % 24)}:${pad2(Math.floor(tot / 60) % 60)}:${pad2(tot % 60)}`, W * 0.05, H * 0.95);
  g.textAlign = 'right'; g.fillText('26/11', W * 0.95, H * 0.95);
  g.shadowBlur = 0; g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = H * 0.004; const m = H * 0.035, l = H * 0.06;
  for (const [x, y, sx, sy] of [[m, m, 1, 1], [W - m, m, -1, 1], [m, H - m, 1, -1], [W - m, H - m, -1, -1]]) { g.beginPath(); g.moveTo(x, y + sy * l); g.lineTo(x, y); g.lineTo(x + sx * l, y); g.stroke(); }
  g.restore();
}

/** Nhìn qua mắt mèo: khoảng đen quanh một vòng tròn */
export function drawPeephole(g, W, H) {
  const r = Math.min(W, H) * 0.42, cx = W / 2, cy = H / 2;
  g.save(); g.fillStyle = '#050403'; g.beginPath(); g.rect(0, 0, W, H); g.arc(cx, cy, r, 0, Math.PI * 2, true); g.fill('evenodd');
  const gr = g.createRadialGradient(cx, cy, r * 0.55, cx, cy, r); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,0.85)');
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill();
  g.strokeStyle = 'rgba(180,170,150,0.25)'; g.lineWidth = r * 0.03; g.beginPath(); g.arc(cx, cy, r * 0.985, 0, 7); g.stroke();
  g.restore();
}

const fade = (age, dur, a = 0.35, b = 0.35) => Math.max(0, Math.min(1, age / a, (dur - age) / b));

/** Chữ trên màn hình: big (đồng hồ giữa màn hình) | card (nhãn góc trái) | note (mảnh giấy viết tay) */
export function drawTextCard(g, W, H, o, age) {
  const k = fade(age, o.dur); if (k <= 0) return;
  g.save(); g.globalAlpha = k; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (o.style === 'title') { // tiêu đề kinh dị: chữ trắng, hơi chập chờn
    const lines = o.text.split(/\\n|\n|\|/), fs = Math.min(H * 0.085, W * 0.055), fl = Math.sin(age * 37) > 0.93 ? 0.5 : 1;
    g.globalAlpha = k * fl; g.font = `800 ${fs}px "Segoe UI","Arial",sans-serif`;
    g.shadowColor = 'rgba(0,0,0,0.9)'; g.shadowBlur = fs * 0.4; g.fillStyle = '#efe9df';
    lines.forEach((l, i) => g.fillText(l.toUpperCase(), W / 2, H * 0.47 + (i - (lines.length - 1) / 2) * fs * 1.25));
  } else if (o.style === 'boom') { // chữ truyện tranh "đập vào mặt": nảy vào, viền đen dày, chữ vàng/đỏ, rung nhẹ
    const lines = o.text.split(/\\n|\n|\|/), fs = Math.min(H * 0.2, W * 0.75 / Math.max(...lines.map(l => l.length)) * 1.6);
    const u = Math.min(1, age / 0.22), pop = u < 1 ? 0.3 + 0.9 * Math.sin(u * Math.PI * 0.75) / Math.sin(Math.PI * 0.75) : 1, sh = Math.sin(age * 45) * H * 0.004;
    g.translate(W / 2 + sh, H * 0.3); g.rotate(-0.06); g.scale(pop, pop);
    g.font = `900 ${fs}px "Arial Black",Impact,sans-serif`; g.lineJoin = 'round';
    lines.forEach((l, i) => { const y = (i - (lines.length - 1) / 2) * fs * 1.05;
      g.lineWidth = fs * 0.22; g.strokeStyle = '#1a0f0c'; g.strokeText(l, 0, y);
      const gr = g.createLinearGradient(0, y - fs / 2, 0, y + fs / 2); gr.addColorStop(0, o.color2 || '#fff36a'); gr.addColorStop(1, o.color || '#ff3b2f');
      g.fillStyle = gr; g.fillText(l, 0, y); });
  } else if (o.style === 'big') {
    const fs = H * 0.16; g.font = `700 ${fs}px Consolas,"Courier New",monospace`;
    g.shadowColor = 'rgba(160,190,255,0.8)'; g.shadowBlur = fs * 0.25; g.fillStyle = '#e9efff'; g.fillText(o.text, W / 2, H * 0.47);
  } else if (o.style === 'note') {
    const lines = o.text.split(/\\n|\n|\|/), fs = H * 0.04, lh = fs * 1.55, w = W * 0.56, h = lines.length * lh + fs * 2.2;
    g.translate(W / 2, H * 0.46); g.rotate(-0.025);
    g.fillStyle = '#efe6cf'; g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = H * 0.03; g.fillRect(-w / 2, -h / 2, w, h); g.shadowBlur = 0;
    g.strokeStyle = 'rgba(90,120,160,0.35)'; g.lineWidth = 2;
    for (let i = 0; i <= lines.length; i++) { const y = -h / 2 + fs * 1.4 + i * lh + lh * 0.35; g.beginPath(); g.moveTo(-w / 2 + 20, y); g.lineTo(w / 2 - 20, y); g.stroke(); }
    g.fillStyle = '#2a2622'; g.font = `600 ${fs}px "Segoe Print","Comic Sans MS",cursive`; g.textAlign = 'left';
    lines.forEach((l, i) => g.fillText(l, -w / 2 + fs * 0.9, -h / 2 + fs * 1.4 + i * lh));
    g.fillStyle = '#0c0b0a'; g.beginPath(); g.moveTo(-w / 2, h / 2 + 4); // mép giấy rách
    for (let i = 0; i <= 18; i++) { const x = -w / 2 + w * i / 18; g.lineTo(x, h / 2 - (i % 3 === 0 ? fs * 0.6 : fs * 0.15)); }
    g.lineTo(w / 2, h / 2 + 4); g.closePath(); g.fill();
  } else {
    const fs = H * 0.038; g.font = `italic 600 ${fs}px "Segoe UI",sans-serif`; g.textAlign = 'left';
    g.fillStyle = '#f2ece2'; g.shadowColor = '#000'; g.shadowBlur = 6; g.fillText(o.text, W * 0.05, H * 0.09);
    g.fillRect(W * 0.05, H * 0.09 + fs * 0.75, g.measureText(o.text).width * Math.min(1, age / 0.6), Math.max(2, H * 0.003));
  }
  g.restore();
}

/** Màn hình điện thoại phóng to: lock | call | voicemail | missed */
export function drawPhone(g, W, H, o, age, t) {
  const k = fade(age, o.dur, 0.25, 0.25); if (k <= 0) return;
  const ph = H * 0.8, pw = ph * 0.48, x = W / 2 - pw / 2, y = H / 2 - ph / 2 + (1 - k) * H * 0.08, r = pw * 0.12;
  g.save(); g.globalAlpha = k;
  g.fillStyle = 'rgba(0,0,0,0.45)'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#16181d'; g.beginPath(); g.roundRect(x - pw * 0.04, y - pw * 0.04, pw * 1.08, ph + pw * 0.08, r * 1.2); g.fill();
  g.strokeStyle = '#3a2a22'; g.lineWidth = H * 0.006; g.stroke();
  const sg = g.createLinearGradient(0, y, 0, y + ph); sg.addColorStop(0, '#1d2540'); sg.addColorStop(1, '#0b0d16');
  g.fillStyle = sg; g.beginPath(); g.roundRect(x, y, pw, ph, r); g.fill();
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#eef2ff'; const cx = W / 2;
  const F = (w, s) => `${w} ${ph * s}px "Segoe UI",sans-serif`;
  if (o.mode === 'lock') {
    g.font = F(300, 0.15); g.fillText(o.text || '03:00', cx, y + ph * 0.25);
    g.font = F(500, 0.035); g.fillStyle = '#b8c2e0'; g.fillText(o.sub || 'Thứ Năm, 26 tháng 11', cx, y + ph * 0.36);
  } else if (o.mode === 'call') {
    g.font = F(500, 0.035); g.fillStyle = '#b8c2e0'; g.fillText(o.sub || 'Cuộc gọi đến…', cx, y + ph * 0.16);
    const pr = pw * 0.2 * (1 + 0.05 * Math.sin(t * 6));
    g.fillStyle = '#c9a07a'; g.beginPath(); g.arc(cx, y + ph * 0.34, pr, 0, 7); g.fill();
    g.fillStyle = '#3a2a22'; g.font = F(700, 0.08); g.fillText((o.text || '?')[0], cx, y + ph * 0.345);
    g.fillStyle = '#fff'; g.font = F(600, 0.065); g.fillText(o.text, cx, y + ph * 0.52);
    for (const [dx, c] of [[-0.25, '#e5484d'], [0.25, '#30a46c']]) { g.fillStyle = c; g.beginPath(); g.arc(cx + dx * pw, y + ph * 0.84, pw * 0.1, 0, 7); g.fill(); }
  } else if (o.mode === 'voicemail') {
    g.font = F(500, 0.035); g.fillStyle = '#b8c2e0'; g.fillText('Tin nhắn thoại', cx, y + ph * 0.16);
    g.fillStyle = '#fff'; g.font = F(600, 0.06); g.fillText(o.text, cx, y + ph * 0.26);
    g.fillStyle = '#8fb3ff';
    for (let i = 0; i < 24; i++) { const hh = ph * 0.02 + Math.abs(Math.sin(i * 1.7 + t * 5)) * ph * 0.07 * (0.4 + 0.6 * Math.abs(Math.sin(i * 0.6))); g.fillRect(x + pw * 0.12 + i * pw * 0.032, y + ph * 0.48 - hh / 2, pw * 0.018, hh); }
    g.fillStyle = '#39415e'; g.fillRect(x + pw * 0.12, y + ph * 0.62, pw * 0.76, ph * 0.006);
    g.fillStyle = '#8fb3ff'; g.fillRect(x + pw * 0.12, y + ph * 0.62, pw * 0.76 * Math.min(1, age / Math.max(1, o.dur)), ph * 0.006);
    if (o.sub) { g.font = F(500, 0.03); g.fillStyle = '#b8c2e0'; g.fillText(o.sub, cx, y + ph * 0.7); }
  } else if (o.mode === 'record') { // ghi âm: o.text = tiêu đề (vd "Ghi âm chưa gửi"), o.sub = giờ (vd "03:07"); sóng âm chỉ chạy khi đang phát (age > 1.2)
    g.font = F(500, 0.035); g.fillStyle = '#b8c2e0'; g.fillText('Ghi âm', cx, y + ph * 0.12);
    g.fillStyle = '#fff'; g.font = F(600, 0.05); g.fillText(o.text, cx, y + ph * 0.24);
    if (o.sub) { g.font = F(300, 0.1); g.fillStyle = '#ff8a7a'; g.fillText(o.sub, cx, y + ph * 0.36); }
    const play = age > 1.2;
    g.fillStyle = play ? '#ff8a7a' : '#4a5068';
    for (let i = 0; i < 24; i++) { const hh = ph * 0.015 + (play ? Math.abs(Math.sin(i * 1.7 + t * 5)) * ph * 0.06 * (0.4 + 0.6 * Math.abs(Math.sin(i * 0.6))) : ph * 0.02 * Math.abs(Math.sin(i * 0.9))); g.fillRect(x + pw * 0.12 + i * pw * 0.032, y + ph * 0.55 - hh / 2, pw * 0.018, hh); }
    g.fillStyle = '#e5484d'; g.beginPath(); g.arc(cx, y + ph * 0.8, pw * 0.1, 0, 7); g.fill();
    g.fillStyle = '#fff'; if (play) { g.fillRect(cx - pw * 0.035, y + ph * 0.8 - pw * 0.045, pw * 0.025, pw * 0.09); g.fillRect(cx + pw * 0.01, y + ph * 0.8 - pw * 0.045, pw * 0.025, pw * 0.09); }
    else { g.beginPath(); g.moveTo(cx - pw * 0.03, y + ph * 0.8 - pw * 0.05); g.lineTo(cx + pw * 0.05, y + ph * 0.8); g.lineTo(cx - pw * 0.03, y + ph * 0.8 + pw * 0.05); g.fill(); }
  } else if (o.mode === 'contact') { // danh bạ dừng ở một tên: o.text = tên, o.sub = số / dòng phụ
    g.font = F(500, 0.035); g.fillStyle = '#b8c2e0'; g.fillText('Danh bạ', cx, y + ph * 0.12);
    g.fillStyle = '#c9a07a'; g.beginPath(); g.arc(cx, y + ph * 0.3, pw * 0.18, 0, 7); g.fill();
    g.fillStyle = '#3a2a22'; g.font = F(700, 0.08); g.fillText((o.text || '?')[0], cx, y + ph * 0.305);
    g.fillStyle = '#fff'; g.font = F(600, 0.065); g.fillText(o.text, cx, y + ph * 0.48);
    if (o.sub) { g.font = F(400, 0.03); g.fillStyle = '#9aa3bf'; g.fillText(o.sub, cx, y + ph * 0.55); }
    g.fillStyle = '#30a46c'; g.beginPath(); g.arc(cx, y + ph * 0.75, pw * 0.1, 0, 7); g.fill();
  } else if (o.mode === 'bank') { // app ngân hàng: o.text = số dư, o.sub = các giao dịch "Nội dung@-500.000" cách nhau bằng |
    g.fillStyle = '#0f7a4f'; g.beginPath(); g.roundRect(x, y, pw, ph * 0.34, [r, r, 0, 0]); g.fill();
    g.fillStyle = '#d8f5e6'; g.font = F(600, 0.032); g.fillText('NGÂN HÀNG', cx, y + ph * 0.07);
    g.font = F(400, 0.028); g.fillText('Số dư khả dụng', cx, y + ph * 0.15);
    const bal = o.text || '0 đ', zero = /^0\b|^0 /.test(bal);
    g.fillStyle = zero ? '#ffd2cc' : '#ffffff'; g.font = F(700, zero ? 0.075 + 0.01 * Math.sin(t * 9) : 0.07); g.fillText(bal, cx, y + ph * 0.24);
    const rows = (o.sub || '').split('|').filter(Boolean), shown = Math.min(rows.length, Math.floor(age / 0.45) + 1);
    g.font = F(600, 0.03); g.fillStyle = '#9aa3bf'; g.textAlign = 'left'; g.fillText('Lịch sử giao dịch', x + pw * 0.08, y + ph * 0.4);
    for (let i = 0; i < shown; i++) {
      const [txt, amt = ''] = rows[i].split(/[@;]/), yy = y + ph * (0.48 + i * 0.075);
      g.fillStyle = 'rgba(255,255,255,0.06)'; g.beginPath(); g.roundRect(x + pw * 0.05, yy - ph * 0.03, pw * 0.9, ph * 0.062, ph * 0.012); g.fill();
      g.textAlign = 'left'; g.fillStyle = '#e8ecf8'; g.font = F(500, 0.026); g.fillText(txt, x + pw * 0.09, yy);
      g.textAlign = 'right'; g.fillStyle = amt.trim().startsWith('+') ? '#4ade80' : '#ff7b7b'; g.font = F(700, 0.027); g.fillText(amt, x + pw * 0.91, yy);
    }
    g.textAlign = 'center';
  } else if (o.mode === 'chat') { // khung chat: o.text = tên người chat, o.sub = tin nhắn cách nhau bằng |; tin bắt đầu bằng ">" là của mình
    g.fillStyle = '#1f6feb'; g.beginPath(); g.roundRect(x, y, pw, ph * 0.1, [r, r, 0, 0]); g.fill();
    g.fillStyle = '#fff'; g.font = F(600, 0.036); g.fillText(o.text || 'Tin nhắn', cx, y + ph * 0.055);
    const msgs = (o.sub || '').split('|').filter(Boolean), shown = Math.min(msgs.length, Math.floor(age / 0.9) + 1);
    let yy = y + ph * 0.16; g.font = F(500, 0.029);
    for (let i = 0; i < shown; i++) {
      const mine = msgs[i].startsWith('>'), m = mine ? msgs[i].slice(1).trim() : msgs[i].trim();
      const words = m.split(' '), lines = []; let cur = '';
      for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > pw * 0.62) { lines.push(cur); cur = w; } else cur = tt; }
      if (cur) lines.push(cur);
      const bw = Math.max(...lines.map(l => g.measureText(l).width)) + pw * 0.08, bh = lines.length * ph * 0.038 + ph * 0.02;
      const bx = mine ? x + pw * 0.94 - bw : x + pw * 0.06;
      g.fillStyle = mine ? '#1f6feb' : '#2c3347'; g.beginPath(); g.roundRect(bx, yy, bw, bh, ph * 0.02); g.fill();
      g.fillStyle = '#f2f5ff'; g.textAlign = 'left'; lines.forEach((l, j) => g.fillText(l, bx + pw * 0.04, yy + ph * 0.03 + j * ph * 0.038));
      yy += bh + ph * 0.02;
    }
    g.textAlign = 'center';
  } else if (o.mode === 'post') { // bài đăng mạng xã hội: o.text = người đăng, o.sub = chú thích; ảnh: xe hơi đỏ bóng loáng + lượt thích tăng dần
    g.fillStyle = '#c9a07a'; g.beginPath(); g.arc(x + pw * 0.14, y + ph * 0.08, pw * 0.07, 0, 7); g.fill();
    g.textAlign = 'left'; g.fillStyle = '#fff'; g.font = F(700, 0.032); g.fillText(o.text || 'Ai đó', x + pw * 0.25, y + ph * 0.07);
    g.fillStyle = '#9aa3bf'; g.font = F(400, 0.022); g.fillText('Vừa xong · 🌏', x + pw * 0.25, y + ph * 0.105);
    const cap = o.sub || '', words = cap.split(' '), lines = []; let cur = ''; g.font = F(500, 0.028); g.fillStyle = '#e8ecf8';
    for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > pw * 0.86) { lines.push(cur); cur = w; } else cur = tt; }
    if (cur) lines.push(cur); lines.slice(0, 3).forEach((l, i) => g.fillText(l, x + pw * 0.07, y + ph * (0.17 + i * 0.04)));
    const iy = y + ph * 0.31, ih = ph * 0.42; const sk = g.createLinearGradient(0, iy, 0, iy + ih); sk.addColorStop(0, '#8ec5ff'); sk.addColorStop(1, '#e9f3ff');
    g.fillStyle = sk; g.fillRect(x, iy, pw, ih);
    g.fillStyle = '#7d8794'; g.fillRect(x, iy + ih * 0.78, pw, ih * 0.22);
    const carY = iy + ih * 0.7; g.fillStyle = '#e02424'; g.beginPath(); g.roundRect(x + pw * 0.12, carY - ih * 0.16, pw * 0.76, ih * 0.16, ih * 0.05); g.fill();
    g.beginPath(); g.roundRect(x + pw * 0.28, carY - ih * 0.28, pw * 0.42, ih * 0.14, ih * 0.05); g.fill();
    g.fillStyle = '#bfe3ff'; g.fillRect(x + pw * 0.33, carY - ih * 0.25, pw * 0.15, ih * 0.09); g.fillRect(x + pw * 0.51, carY - ih * 0.25, pw * 0.15, ih * 0.09);
    g.fillStyle = '#16181d'; for (const dx of [0.27, 0.73]) { g.beginPath(); g.arc(x + pw * dx, carY, ih * 0.075, 0, 7); g.fill(); }
    g.fillStyle = '#fff7b0'; for (let i = 0; i < 5; i++) { const sx = x + pw * (0.2 + i * 0.15), sy = carY - ih * (0.3 + (i % 2) * 0.12); g.fillRect(sx - 2, sy - 10, 4, 20); g.fillRect(sx - 10, sy - 2, 20, 4); }
    const likes = Math.floor(Math.min(1, age / 3) * 9999 + 128);
    g.textAlign = 'left'; g.fillStyle = '#ff6b8b'; g.font = F(700, 0.032); g.fillText('❤ ' + likes.toLocaleString('vi-VN') + ' lượt thích', x + pw * 0.07, iy + ih + ph * 0.05);
    g.textAlign = 'center';
  } else if (o.mode === 'rate') { // đánh giá sao: o.text = tên shipper, o.sub = "số sao|nhận xét"; sao đầy dần từ 0 tới số sao
    const [nStr, cmt = ''] = (o.sub || '5|').split('|'), n = Math.max(0, Math.min(5, parseInt(nStr, 10) || 0));
    g.fillStyle = '#ee4d2d'; g.beginPath(); g.roundRect(x, y, pw, ph * 0.1, [r, r, 0, 0]); g.fill();
    g.fillStyle = '#fff'; g.font = F(700, 0.034); g.fillText('ĐÁNH GIÁ GIAO HÀNG', cx, y + ph * 0.055);
    g.fillStyle = '#c9a07a'; g.beginPath(); g.arc(cx, y + ph * 0.25, pw * 0.14, 0, 7); g.fill();
    g.fillStyle = '#d33a3a'; g.beginPath(); g.arc(cx, y + ph * 0.22, pw * 0.15, Math.PI, 0); g.fill();
    g.fillStyle = '#fff'; g.font = F(600, 0.045); g.fillText(o.text || 'Shipper', cx, y + ph * 0.42);
    const lit = Math.min(n, Math.floor(age / 0.35)), sz = pw * 0.15;
    for (let i = 0; i < 5; i++) { const sx = cx + (i - 2) * sz * 1.15, sy = y + ph * 0.54, on = i < lit; g.fillStyle = on ? '#ffc107' : '#3a4157'; g.beginPath();
      for (let k = 0; k < 10; k++) { const rr = k % 2 ? sz * 0.22 : sz * 0.5, a = -Math.PI / 2 + k * Math.PI / 5; g.lineTo(sx + Math.cos(a) * rr, sy + Math.sin(a) * rr); } g.closePath(); g.fill(); }
    if (cmt && age > 0.35 * n + 0.3) { g.fillStyle = 'rgba(255,255,255,0.08)'; g.beginPath(); g.roundRect(x + pw * 0.07, y + ph * 0.64, pw * 0.86, ph * 0.2, ph * 0.02); g.fill();
      g.fillStyle = '#e8ecf8'; g.font = F(500, 0.03); const words = cmt.split(' '), lines = []; let cur = '';
      for (const w of words) { const tt = cur ? cur + ' ' + w : w; if (g.measureText(tt).width > pw * 0.76) { lines.push(cur); cur = w; } else cur = tt; } if (cur) lines.push(cur);
      lines.slice(0, 4).forEach((l, j) => g.fillText(l, cx, y + ph * (0.69 + j * 0.04))); }
  } else if (o.mode === 'order') { // màn hình nhận đơn: o.text = món, o.sub = "khoảng cách|tiền thưởng"
    const [dist = '', tip = ''] = (o.sub || '').split('|');
    g.fillStyle = '#16a34a'; g.beginPath(); g.roundRect(x, y, pw, ph * 0.1, [r, r, 0, 0]); g.fill();
    g.fillStyle = '#fff'; g.font = F(700, 0.036); g.fillText('ĐƠN MỚI!', cx, y + ph * 0.055);
    g.fillStyle = '#fff'; g.font = F(700, 0.06); g.fillText(o.text || 'Đơn hàng', cx, y + ph * 0.25);
    g.fillStyle = '#b8c2e0'; g.font = F(500, 0.04); g.fillText(dist, cx, y + ph * 0.38); g.fillStyle = '#ffc107'; g.font = F(600, 0.045); g.fillText(tip, cx, y + ph * 0.48);
    const bp = 1 + 0.04 * Math.sin(t * 8); g.fillStyle = '#16a34a'; g.beginPath(); g.roundRect(cx - pw * 0.36 * bp, y + ph * 0.7, pw * 0.72 * bp, ph * 0.1, ph * 0.03); g.fill();
    g.fillStyle = '#fff'; g.font = F(700, 0.04); g.fillText('NHẬN ĐƠN', cx, y + ph * 0.75);
  } else if (o.mode === 'missed') {
    g.font = F(600, 0.045); g.fillText('Cuộc gọi nhỡ', cx, y + ph * 0.14);
    const times = o.sub ? [o.sub] : ['21:04', '20:31', 'Hôm qua', 'Thứ Hai']; // có sub = chỉ 1 cuộc gọi nhỡ lúc sub
    for (let i = 0; i < times.length; i++) {
      const yy = y + ph * (0.26 + i * 0.11);
      g.fillStyle = 'rgba(255,255,255,0.07)'; g.beginPath(); g.roundRect(x + pw * 0.06, yy - ph * 0.045, pw * 0.88, ph * 0.09, ph * 0.02); g.fill();
      g.textAlign = 'left'; g.fillStyle = '#ff6b6b'; g.font = F(600, 0.035); g.fillText(o.text, x + pw * 0.12, yy);
      g.textAlign = 'right'; g.fillStyle = '#9aa3bf'; g.font = F(400, 0.028); g.fillText(times[i], x + pw * 0.88, yy); g.textAlign = 'center';
    }
  }
  g.restore();
}
