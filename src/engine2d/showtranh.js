// ShowTranh: dựng từ TRANH MINH HOẠ (ảnh AI đã tách nền): phông là ảnh, nhân vật là các ảnh biểu cảm đổi theo câu thoại,
// chuyển động nhẹ bằng code (nảy theo giọng, phình dẹt khi bị đánh, bay văng, zoom/rung), hình chèn là ảnh. Dùng chung timeline với Show2D.
import { Show2D } from './show2d.js';
import { DW, DH } from './scenes2d.js';

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const loadImg = url => new Promise(res => { const im = new Image(); im.onload = () => res(im); im.onerror = () => { console.warn('không nạp được ảnh', url); res(null); }; im.src = url; });

export class ShowTranh extends Show2D {
  /** assets: { cfg (tranh.json), urls: { <tên file>: url } } */
  constructor(ep, audio, assets) {
    super(ep, audio);
    this.cfg = assets.cfg; this.urls = assets.urls; this.useProps = false; this.img = {};
    this.unit = this.cfg.unit || 1.4; this.camK = this.cfg.camK || 1.7; this.zk = this.cfg.zoomK || 0.7;
    this.ready = this.load();
  }
  async load() {
    const names = new Set(Object.values(this.cfg.bgs || {})); Object.values(this.cfg.pics || {}).forEach(n => names.add(n)); Object.values(this.cfg.covers || {}).forEach(n => { if (typeof n === 'string') names.add(n); else (n.frames || [n.file]).forEach(f => names.add(f)); });
    const optional = new Set();
    for (const c of Object.values(this.cfg.chars || {})) {
      for (let i = 1; i <= c.n; i++) { names.add(`${c.prefix}-${i}.png`); for (const v of ['c', 'o']) { const f = `${c.prefix}-${i}${v}.png`; names.add(f); optional.add(f); } }
      for (const f of Object.values(c.poses || {})) names.add(f);
    }
    await Promise.all([...names].map(async n => { this.img[n] = this.urls[n] ? await loadImg(this.urls[n]) : null; if (!this.img[n] && !optional.has(n)) console.warn('thiếu ảnh', n); }));
  }
  groundOf(setName) { return this.cfg.ground?.[setName] ?? 930; }
  charScale(spec, s) { return (spec.height || 1) * (1 + s.z * 0.05); }
  poseAge(C, t) { let a = 99; for (const e of C.data.poses || []) { if (e.t <= t) a = t - e.t; else break; } return a; }
  poseOf(C, t) { const P = C.data.poses; if (!P?.length) return null; let nm = null; for (const e of P) { if (e.t <= t) nm = e.name; else break; } return nm && nm !== 'off' ? nm : null; }
  /** chọn ảnh: tư thế hành động > ảnh theo biểu cảm; khi nói thì luân phiên ảnh miệng đóng / gốc / miệng mở */
  spriteOf(C, E, t) {
    const c = this.cfg.chars?.[C.data.id]; if (!c) return null;
    const pose = this.poseOf(C, t); if (pose && c.poses?.[pose]) return { im: this.img[c.poses[pose]], pose, c };
    let idx = c.def; if (E.swollen && c.swollen) idx = c.swollen; else if (E.loud > 0 && c.loud && (!c.map?.[E.exprName] || c.loudOver?.includes(E.exprName))) idx = c.loud; else if (c.map?.[E.exprName]) idx = c.map[E.exprName];
    let name = `${c.prefix}-${idx}.png`;
    if (E.speaking) { const m = Math.floor((E.mouthV || 0) * 12) / 12, v = m < 0.16 ? 'c' : m > 0.5 ? 'o' : ''; if (v && this.img[`${c.prefix}-${idx}${v}.png`]) name = `${c.prefix}-${idx}${v}.png`; }
    return { im: this.img[name] || this.img[`${c.prefix}-${c.def}.png`], idx, c };
  }
  headTop(C) { const c = this.cfg.chars?.[C.data.id]; const im = c && this.img[`${c.prefix}-${c.def}.png`]; return im ? -im.height * this.unit * 0.96 : -500; }
  drawBg(g, setName, t) {
    const im = this.img[this.cfg.bgs?.[setName]]; if (!im) { g.fillStyle = '#ffe9a8'; g.fillRect(-600, -400, DW + 1200, DH + 800); return; }
    const k = Math.max(DW / im.width, DH / im.height) * 1.07, w = im.width * k, h = im.height * k;
    g.drawImage(im, (DW - w) / 2 + Math.sin(t * 0.35) * 10, (DH - h) / 2 + Math.cos(t * 0.27) * 6, w, h); // trôi nhẹ cho ảnh "thở"
  }
  /** LỚP DIỄN XUẤT (bật bằng "acting": true trong tranh.json): mỗi biểu cảm kéo theo cả thân (rung, nảy, co giật, phình, gục); đổi biểu cảm thì "đấm" vào (squash-stretch); nói thì nhún theo âm */
  acting(E, C, sp, t) {
    const n = E.exprName, sd = C.seed, A = { dx: 0, dy: 0, rot: 0, sx: 1, sy: 1 };
    if (!this.cfg.acting) return A;
    const sin = (f, ph = 0) => Math.sin(t * f + sd + ph), ab = (f, ph = 0) => Math.abs(Math.sin(t * f + sd + ph));
    const k = E.speaking ? 1 : 0.45;
    const prof = {
      furious: () => { A.dx += sin(61) * 9; A.dy += sin(47) * 4; A.sx *= 1 + 0.05 * ab(9); A.sy *= 1 + 0.05 * ab(9); A.rot += sin(5) * 0.05; },
      angry: () => { A.dx += sin(55) * 4; A.dy -= ab(7) * 14; A.rot += sin(4) * 0.035; A.sx *= 1.03; A.sy *= 1.03; },
      terrified: () => { A.dx += sin(70) * 8; A.dy += sin(53) * 5; A.sx *= 0.94; A.sy *= 0.96; A.rot += sin(40) * 0.025; },
      scared: () => { A.dx += sin(64) * 5; A.sy *= 0.96; A.rot += sin(34) * 0.02; },
      nervous: () => { A.dx += sin(50) * 3; A.rot += sin(22) * 0.02; },
      surprised: () => { A.dy -= ab(6) * 8; }, shocked: () => { A.dy -= ab(6) * 8; },
      happy: () => { A.dy -= ab(7.5) * 38; A.rot += sin(7.5) * 0.05; }, cheer: () => { A.dy -= ab(8.5) * 55; A.rot += sin(8.5) * 0.07; },
      laugh: () => { A.dy -= ab(11) * 30; A.dx += sin(23) * 6; A.rot += sin(11) * 0.07; A.sy *= 1 - 0.04 * ab(11); },
      proud: () => { A.sx *= 1.04; A.sy *= 1.04 + 0.02 * sin(2.2); A.rot += sin(2.2) * 0.02; },
      smug: () => { A.rot += sin(2.6) * 0.045; A.dx += sin(1.3) * 14; A.sy *= 1.02; },
      sad: () => { A.sy *= 0.93; A.rot += 0.05; A.dy += ab(3.2) * 6; }, cry: () => { A.sy *= 0.92 + 0.02 * sin(9); A.rot += 0.04 + sin(9) * 0.03; A.dy += ab(9) * 10; },
      sleepy: () => { A.rot += sin(1.3) * 0.07; A.sy *= 0.97 + 0.02 * sin(1.3); },
      thinking: () => { A.rot += sin(1.8) * 0.04; A.dx += sin(0.9) * 10; },
      nhamhiem: () => { A.rot += sin(3.1) * 0.05; A.dx += sin(1.5) * 16; A.sy *= 1.02; },
      bored: () => { A.sy *= 0.96; A.rot += sin(1.1) * 0.03; },
    }[n];
    if (prof) { prof(); A.dx *= k; A.dy *= k; A.rot *= k; A.sx = 1 + (A.sx - 1) * k; A.sy = 1 + (A.sy - 1) * k; }
    if (E.speaking) { const L = E.loud > 0 ? 2.2 : E.loud < 0 ? 0.6 : 1, m = E.mouthV || 0; A.dy -= m * 34 * L; A.sy *= 1 + m * 0.045 * L; A.sx *= 1 - m * 0.03 * L; A.rot += sin(9.5) * 0.022 * L; A.dx += sin(6.5) * 5 * L; }
    const a = E.exprAge;
    if (!E.exprFirst && a < 0.5) { const e = Math.exp(-a * 8), w = Math.sin(a * 30), big = /furious|angry|terrified|surprised|shocked|cheer|laugh/.test(n) ? 1.6 : 1; A.sy *= 1 + 0.2 * big * e * w; A.sx *= 1 - 0.14 * big * e * w; A.dy -= 42 * big * e * Math.abs(Math.sin(a * 14)); A.rot += 0.05 * big * e * Math.sin(a * 22); }
    if (sp.pose === 'run' || sp.pose === 'ride' || sp.pose === 'walk') { const f = sp.pose === 'walk' ? 6 : sp.pose === 'run' ? 17 : 24, amp = sp.pose === 'walk' ? 9 : sp.pose === 'run' ? 26 : 10; A.dy -= ab(f) * amp; A.rot += sin(f) * 0.03 - (sp.pose === 'walk' ? 0 : 0.03); A.dx += sin(f * 2) * (sp.pose === 'ride' ? 5 : 3); }
    if (['punch', 'slash', 'kick'].includes(sp.pose)) { const pa = this.poseAge(C, t), e = Math.exp(-pa * 6), w = Math.sin(pa * 34); A.sx *= 1 + 0.34 * e; A.sy *= 1 + 0.34 * e; A.dx += (sp.pose === 'kick' ? -1 : 1) * 70 * e + sin(80) * 7 * (pa < 1.2 ? 1 : 0); A.dy -= 26 * e * Math.abs(w); A.rot += (sp.pose === 'slash' ? -0.14 : 0.06) * e; }
    if (sp.pose === 'windup' || sp.pose === 'draw') { A.dx += sin(70) * 3.5; A.sx *= 1 + 0.015 * sin(40); A.rot += sin(9) * 0.012; }
    if (sp.pose === 'sleep') { A.sy *= 1 + 0.035 * sin(1.6); A.sx *= 1 - 0.02 * sin(1.6); A.rot += sin(0.8) * 0.01; }
    return A;
  }
  drawChar(g, C, E, spec, s, t) {
    const sp = this.spriteOf(C, E, t); const im = sp?.im; if (!im) return;
    const w = im.width * this.unit, h = im.height * this.unit, tq = Math.floor(t * 12) / 12;
    const A = this.acting(E, C, sp, t), breathe = 1 + 0.012 * Math.sin(tq * 4 + C.seed), talk = E.speaking ? (E.mouthV || 0) * 0.04 : 0;
    g.save(); g.translate(A.dx, A.dy - (E.hop || 0) * 0.8 - (sp.pose === 'fly' ? h * 0.5 : 0));
    g.rotate(E.lean * 1.4 + A.rot + Math.sin(tq * 2.3 + C.seed) * 0.006 + (sp.pose === 'fly' ? t * 14 : 0));
    g.translate(0, sp.pose === 'fly' ? h * 0.5 : 0);
    g.scale(E.sxx * (1 - talk * 0.5) * A.sx, E.bsy * breathe * (1 + talk) * A.sy);
    g.imageSmoothingQuality = 'high';
    const sway = sp.idx && sp.c?.sway?.[sp.idx];
    if (!sway) g.drawImage(im, -w / 2, -h, w, h); else this.drawSway(g, im, w, h, sway, t);
    g.restore();
  }
  /** chi tiết động nhẹ: các dải dọc trong vùng [x0,x1] (đuôi) đung đưa lên xuống như vẫy, phần còn lại đứng yên */
  drawSway(g, im, w, h, regions, t) {
    const IW = im.width, IH = im.height, k = w / IW; let x = 0;
    const edges = [...regions].sort((a, b) => a[0] - b[0]);
    for (const [a, b, amp] of edges) {
      const xa = Math.round(a * IW), xb = Math.round(b * IW);
      if (xa > x) g.drawImage(im, x, 0, xa - x, IH, -w / 2 + x * k, -h, (xa - x) * k, h);
      const STRIP = 6;
      for (let sx = xa; sx < xb; sx += STRIP) { const u = (sx - xa) / (xb - xa), side = a < 0.5 ? 1 - u : u; // càng xa thân càng lắc mạnh
        const dy = Math.sin(t * 7 - sx * 0.035) * amp * side * h, dx = Math.sin(t * 5 + sx * 0.02) * amp * 0.5 * side * w;
        g.drawImage(im, sx, 0, Math.min(STRIP, xb - sx) + 1, IH, -w / 2 + sx * k + dx, -h + dy, Math.min(STRIP, xb - sx) * k + 1, h); }
      x = xb;
    }
    if (x < IW) g.drawImage(im, x, 0, IW - x, IH, -w / 2 + x * k, -h, (IW - x) * k, h);
  }
  drawPicCustom(g, p, age, W, H) {
    const im = this.img[this.cfg.pics?.[p.name]]; if (!im) return false;
    const inK = Math.min(1, age / 0.22), pop = inK < 1 ? 0.2 + 1.1 * Math.sin(inK * Math.PI * 0.62) / Math.sin(Math.PI * 0.62) : 1 + Math.exp(-(age - 0.22) * 9) * Math.sin(age * 30) * 0.07;
    const out = Math.max(0, (age - (p.dur - 0.2)) / 0.2), sc = (p.scale ?? (p.mode === 'full' ? 1.0 : 0.55)) * H * 0.9 / im.height * pop * (1 - out * 0.9);
    let ox = 0, oy = 0, rot = Math.sin(age * 2.2) * 0.03; if (p.anim === 'fly') { const u = Math.max(0, age - 0.25); ox = u * u * W * 0.9; oy = -u * u * H * 0.8; rot += u * 3.5; }
    g.save();
    if (p.mode === 'full') { g.fillStyle = p.bg || '#ffe9a8'; g.fillRect(0, 0, W, H); }
    g.translate(W * (p.x ?? (p.mode === 'full' ? 0.5 : 0.8)) + ox, H * (p.y ?? (p.mode === 'full' ? 0.5 : 0.42)) + oy); g.rotate(rot); g.scale(sc, sc);
    g.shadowColor = 'rgba(0,0,0,.3)'; g.shadowBlur = 30; g.shadowOffsetY = 12; g.drawImage(im, -im.width / 2, -im.height / 2); g.restore(); return true;
  }
  /** Lửa cháy vẽ bằng code: nền lòng lò (tuỳ chọn) + 3 lớp lưỡi lửa cam/vàng nhảy theo thời gian. rect = [x,y,w,h] tính theo tỉ lệ khung */
  drawFire(g, ov, W, H, t) {
    const [rx, ry, rw, rh] = ov.rect, x = rx * W, y = ry * H, w = rw * W, h = rh * H;
    g.save();
    if (ov.fill) { const gr = g.createRadialGradient(x + w / 2, y + h, 0, x + w / 2, y + h, Math.max(w, h)); gr.addColorStop(0, ov.fill[0]); gr.addColorStop(1, ov.fill[1]); g.fillStyle = gr; g.fillRect(x, y, w, h); }
    g.beginPath(); g.rect(x, y, w, h); g.clip();
    const cols = ov.colors || ['#f4824a', '#f8a24f', '#fdd76a'], sc = [1, 0.74, 0.46], tn = ov.tongues || 5, tq = Math.floor(t * (ov.fps || 9)) / (ov.fps || 9);
    for (let L = 0; L < 3; L++) {
      g.fillStyle = cols[L]; g.beginPath(); const bw = w * 0.62 * (1 - L * 0.12), cx = x + w / 2, by = y + h * 0.97; g.moveTo(cx - bw / 2, by);
      for (let i = 0; i < tn; i++) {
        const um = (i + 0.5) / tn, ph = tq * (6 + i * 1.7) + i * 2.3 + L * 0.9, tw = bw / tn;
        const hh = h * sc[L] * (0.5 + 0.45 * (1 - Math.abs(um - 0.5) * 1.5)) * (0.8 + 0.24 * Math.sin(ph)), sway = Math.sin(ph * 0.8) * bw * 0.08 + Math.sin(ph * 1.7) * bw * 0.03;
        const xb = cx - bw / 2 + bw * um;
        g.lineTo(xb - tw * 0.95, by); g.bezierCurveTo(xb - tw * 1.05, by - hh * 0.5, xb + sway - tw * 0.55, by - hh * 0.8, xb + sway + tw * 0.08, by - hh);
        g.bezierCurveTo(xb + sway + tw * 0.55, by - hh * 0.72, xb + tw * 1.0, by - hh * 0.45, xb + tw * 0.95, by);
      }
      g.lineTo(cx + bw / 2, by); g.closePath(); g.fill();
    }
    g.restore();
  }
  /** Hiệu ứng chiêu thức vẽ bằng code (gọi từ show2d qua "fx <loại> <giây>"): slash = 3 nhát chém trắng viền mực + loé; fire = biển lửa dưới khung + ám cam; ring = vòng sóng xung kích */
  drawFx(g, f, u, W, H, t) {
    const ease = x => 1 - Math.pow(1 - x, 3);
    if (f.type === 'slash') {
      const L = [[0.86, 0.06, 0.12, 0.9, 0.0], [0.7, 0.02, 0.02, 0.8, 0.18], [0.94, 0.28, 0.3, 0.98, 0.36]];
      g.save(); g.lineCap = 'round';
      for (const [x0, y0, x1, y1, d] of L) {
        const a = ease(Math.min(1, Math.max(0, (u - d) / 0.2))), fade = Math.min(1, Math.max(0, (1 - u) / 0.45)); if (a <= 0) continue;
        const ex = (x0 + (x1 - x0) * a) * W, ey = (y0 + (y1 - y0) * a) * H;
        g.globalAlpha = fade; g.strokeStyle = '#141018'; g.lineWidth = H * 0.05 * (1 - 0.3 * u); g.beginPath(); g.moveTo(x0 * W, y0 * H); g.lineTo(ex, ey); g.stroke();
        g.strokeStyle = '#ffffff'; g.lineWidth = H * 0.026 * (1 - 0.3 * u); g.stroke();
      }
      g.restore(); if (u < 0.5) { g.save(); g.globalAlpha = Math.pow(1 - u * 2, 2) * 0.6; g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.restore(); }
    } else if (f.type === 'fire') {
      const a = Math.min(1, u * 5) * Math.min(1, (1 - u) * 4);
      g.save(); g.globalAlpha = a * 0.28; g.fillStyle = '#ff7a2a'; g.fillRect(0, 0, W, H); g.globalAlpha = a;
      this.drawFire(g, { rect: [-0.05, 0.38, 1.1, 0.68], tongues: 9, fps: 12 }, W, H, t); g.restore();
    } else if (f.type === 'ring') {
      g.save(); g.globalAlpha = 1 - u; g.strokeStyle = '#141018'; g.lineWidth = H * 0.03 * (1 - u); g.beginPath(); g.arc(W / 2, H * 0.45, ease(u) * H * 0.9, 0, 7); g.stroke(); g.restore();
    }
  }
  drawOverlays(g, list, W, H, t) { for (const ov of list || []) if (ov.type === 'fire') this.drawFire(g, ov, W, H, t); }
  drawCover(g, p, age, W, H) { // ảnh cảnh gag phủ toàn khung. Bìa là chuỗi: ảnh nảy vào + rung (như cũ). Bìa là object {file|frames, fps, pan:{from:[zoom,dx,dy],to:[…]}, enter:'slide'|'cut'|'pop', shake:false}: chuỗi ảnh + lia máy
    const sp0 = this.cfg.covers?.[p.name]; if (!sp0) return;
    const sp = typeof sp0 === 'string' ? { file: sp0 } : sp0, fr = sp.frames || [sp.file], fps = sp.fps || 8;
    const im = this.img[fr[Math.floor(age * fps) % fr.length]]; if (!im) return;
    const obj = typeof sp0 !== 'string', u = clamp(age / Math.max(0.1, p.dur || 3), 0, 1), lerp = (a, b, x) => a + (b - a) * x;
    const enter = sp.enter || (obj ? 'cut' : 'pop');
    const inK = Math.min(1, age / 0.16), pop = enter === 'pop' ? (inK < 1 ? 1.25 - 0.25 * inK : 1 + 0.025 * Math.sin(age * 3)) : enter === 'snap' ? 1 + 0.16 * Math.exp(-age * 11) : 1;
    const shAmt = typeof sp.shake === 'number' ? sp.shake : (obj ? (enter === 'snap' ? 0.6 : 0) : 1), sh = shAmt * Math.max(0, 1 - age * (typeof sp.shake === 'number' ? 2.6 : 2.2));
    let z = 1, dx = 0, dy = 0; if (sp.pan) { const a = sp.pan.from || [1, 0, 0], b = sp.pan.to || a; z = lerp(a[0], b[0], u); dx = lerp(a[1], b[1], u) * W; dy = lerp(a[2], b[2], u) * H; }
    let ox = 0; if (enter === 'slide') { const e = clamp(age / 0.35, 0, 1); ox = Math.pow(1 - e, 2) * W * (sp.from === 'left' ? -1 : 1); }
    const k = Math.max(W / im.width, H / im.height) * pop * z * (obj ? 1.0 : 1.04);
    const tt = clamp(age / (sp.tdur || 0.5), 0, 1);
    g.save();
    if (enter === 'fade') g.globalAlpha = tt;
    if (enter === 'peel' && tt < 1) {   // lật trang: ảnh mới lộ dần theo đường chéo, mép giấy trắng cuộn
      const e = tt * tt * (3 - 2 * tt), x0 = -0.35 * W + e * 1.7 * W, sl = 0.28 * W;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(x0 + sl, 0); g.lineTo(x0 - sl, H); g.lineTo(0, H); g.closePath(); g.clip();
    }
    g.save(); g.translate(W / 2 + dx + ox + Math.sin(age * 95) * W * 0.012 * sh, H / 2 + dy + Math.cos(age * 83) * H * 0.012 * sh); g.scale(k, k); g.drawImage(im, -im.width / 2, -im.height / 2);
    if (sp.overlays) { g.save(); g.translate(-im.width / 2, -im.height / 2); this.drawOverlays(g, sp.overlays.map(o => ({ ...o, _w: 1 })), im.width, im.height, age); g.restore(); }
    g.restore(); g.restore();
    if (enter === 'peel' && tt < 1) {   // dải mép giấy
      const e = tt * tt * (3 - 2 * tt), x0 = -0.35 * W + e * 1.7 * W, sl = 0.28 * W;
      g.save(); const gr = g.createLinearGradient(x0 - 0.05 * W, 0, x0 + 0.07 * W, 0); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.95)'); gr.addColorStop(1, 'rgba(120,120,120,0.35)');
      g.fillStyle = gr; g.beginPath(); g.moveTo(x0 + sl - 0.05 * W, 0); g.lineTo(x0 + sl + 0.07 * W, 0); g.lineTo(x0 - sl + 0.07 * W, H); g.lineTo(x0 - sl - 0.05 * W, H); g.closePath(); g.fill(); g.restore();
    }
  }
}
