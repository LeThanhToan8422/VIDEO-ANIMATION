// Bối cảnh tập "HỌC THÊM": phòng học hè thuê (quạt trần dán băng dính, 40 độ), lớp luyện chữ nhà cô, phòng bệnh viện.
// Đăng ký vào INTERIORS (cuối interiors.js): @set phonghocthem | lopluyenchu | benhvien
import * as THREE from 'three';
import { toon, part, G, flatMat, glowMat, canvasTex, INK } from './toon.js';
import { PROPS } from './props.js';

const flatPlane = (grp, tex, w, h, pos, rotY = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flatMat(tex, { transparent: true })); m.position.set(...pos); m.rotation.y = rotY; grp.add(m); return m; };
function cv(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return canvasTex(c); }
function sign(text, { w = 1024, h = 256, bg = '#fbf8f0', fg = '#2a2622', font = 'bold 96px sans-serif', border = true } = {}) {
  return cv(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h); if (border) { g.strokeStyle = INK; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); }
    g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle';
    const lines = String(text).split('|'); lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * parseInt(font.match(/(\d+)px/)[1]) * 1.15));
  });
}
/** Bảng tuần hoàn (ô màu, chữ ký hiệu) */
function periodic() {
  return cv(1024, 640, (g, w, h) => {
    g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.strokeStyle = INK; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
    g.fillStyle = '#2a2622'; g.font = 'bold 54px sans-serif'; g.textAlign = 'center'; g.fillText('BẢNG TUẦN HOÀN', w / 2, 62);
    const sy = ['H', 'He', 'Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne', 'Na', 'Mg', 'Al', 'Si', 'P', 'S', 'Cl', 'Ar', 'K', 'Ca'];
    const cols = ['#f6b7a8', '#a8d4f6', '#c9e8a0', '#f6e08a', '#d9b8f0'];
    let k = 0;
    for (let r = 0; r < 5; r++) for (let c = 0; c < 18; c++) {
      if (r === 0 && c > 0 && c < 17) continue; if ((r === 1 || r === 2) && c > 1 && c < 12) continue;
      const x = 30 + c * 53, y = 100 + r * 100; g.fillStyle = cols[(c + r) % 5]; g.fillRect(x, y, 48, 90); g.lineWidth = 3; g.strokeRect(x, y, 48, 90);
      g.fillStyle = '#2a2622'; g.font = 'bold 26px sans-serif'; g.fillText(sy[k++ % sy.length], x + 24, y + 55);
    }
  });
}
/** Cửa sổ nắng gắt mùa hè */
function sunView() {
  return cv(512, 512, (g, w, h) => {
    const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#ffe9a8'); s.addColorStop(1, '#fff6d8'); g.fillStyle = s; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff1a0'; g.beginPath(); g.arc(w * 0.7, h * 0.3, 90, 0, 7); g.fill(); g.strokeStyle = '#ffcf4a'; g.lineWidth = 12;
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.moveTo(w * 0.7 + Math.cos(a) * 110, h * 0.3 + Math.sin(a) * 110); g.lineTo(w * 0.7 + Math.cos(a) * 150, h * 0.3 + Math.sin(a) * 150); g.stroke(); }
    g.fillStyle = '#d9c9a0'; for (let x = 0; x < w; x += 90) g.fillRect(x, h - 120 - (x * 37 % 90), 80, 200);
  });
}
/** Bàn học sinh dài + ghế băng phía sau (học sinh ngồi quay về -x, phía bảng) */
function studentDesk(grp, x, z, len = 2.4) {
  const g = new THREE.Group(); g.position.set(x, 0, z); grp.add(g);
  const wood = toon('#b8875a'), dark = toon('#7a5638');
  part(G.box(0.75, 0.07, len, 0.02), wood, g, { pos: [0, 0.82, 0] });
  part(G.box(0.05, 0.45, len - 0.1, 0.01), dark, g, { pos: [-0.36, 0.58, 0] }); // tấm chắn trước
  for (const dz of [-len / 2 + 0.12, len / 2 - 0.12]) part(G.box(0.7, 0.78, 0.06, 0.01), dark, g, { pos: [0, 0.4, dz] });
  // ghế băng
  part(G.box(0.4, 0.06, len, 0.02), wood, g, { pos: [0.78, 0.46, 0] });
  for (const dz of [-len / 2 + 0.15, len / 2 - 0.15]) part(G.box(0.36, 0.44, 0.06, 0.01), dark, g, { pos: [0.78, 0.22, dz] });
  // sách vở trên bàn
  for (const [dz, c] of [[-0.6, '#fbf8f0'], [0.55, '#fbf8f0']]) part(G.box(0.34, 0.02, 0.5, 0.005), toon(c), g, { pos: [-0.05, 0.865, dz], rot: [0, 0.15, 0], outline: false });
  return g;
}
/** Quạt trần già nua, cố định lên trần bằng hai dải băng dính chéo */
function tapedFan(grp, x, y, z) {
  const g = new THREE.Group(); g.position.set(x, y, z); grp.add(g);
  const metal = toon('#9aa0a8'), blade = toon('#c9b58a');
  part(new THREE.CylinderGeometry(0.03, 0.03, 0.9, 8), metal, g, { pos: [0, 0.45, 0] });
  part(new THREE.CylinderGeometry(0.2, 0.24, 0.18, 16), toon('#7d8590'), g, { pos: [0, 0, 0] });
  const rot = new THREE.Group(); rot.position.y = -0.12; rot.rotation.y = 0.4; g.add(rot);
  for (let i = 0; i < 3; i++) { const b = new THREE.Group(); b.rotation.y = i * Math.PI * 2 / 3; rot.add(b); part(G.box(1.25, 0.03, 0.24, 0.01), blade, b, { pos: [0.75, 0, 0], rot: [0.12, 0, 0] }); }
  // băng dính xám chéo hình chữ X trên trần + vòng quấn quanh cần
  const tape = toon('#d9cfa8');
  for (const r of [0.6, -0.6]) part(G.box(1.5, 0.02, 0.18, 0.005), tape, g, { pos: [0, 0.89, 0], rot: [0, r, 0], outline: false });
  part(new THREE.CylinderGeometry(0.06, 0.06, 0.25, 10), tape, g, { pos: [0, 0.7, 0] });
  g.rotation.z = 0.07; // nghiêng nhẹ, như sắp rơi
  return g;
}
function ceiling(grp, w, d, y, color, z0 = 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), toon(color)); m.rotation.x = Math.PI / 2; m.position.set(0, y, z0); grp.add(m); }

export function hocthemSets(h) {
  const S = {
    /** Phòng học hè thuê: bảng đen tường trái, 3 dãy bàn quay về bảng, quạt trần dán băng dính, cửa sổ nắng 40 độ */
    phonghocthem: {
      sky: ['#fff1c8', '#f2dcaa', '#d9bf8a'], mood: 'day',
      board: { pos: [-6.88, 2.7, -0.4], w: 4.6, h: 2.1, style: 'chalk', rot: Math.PI / 2 },
      build(grp) {
        h.floor(grp, 14, 11, 1.5, h.floorTex(14, 11, { base: '#c9a982', line: '#b39370', tiles: true }));
        const wt = s => h.wallTex(14, 5.6, { base: '#efd9a8', band: '#d6b67a', bandH: 1.1, stains: 5, seed: s });
        h.wall(grp, 14, 5.6, [0, 2.8, -4.0], 0, wt(201));
        h.wall(grp, 11, 5.6, [-7, 2.8, 1.5], Math.PI / 2, wt(202));
        h.wall(grp, 11, 5.6, [7, 2.8, 1.5], -Math.PI / 2, wt(203));
        ceiling(grp, 14, 11, 5.6, '#e9d6ae', 1.5);
        // cửa sổ nắng
        for (const x of [-2.2, 2.6]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 1.7), flatMat(sunView(), { glow: true })); w.position.set(x, 3.3, -3.96); grp.add(w);
          for (const [dx, dy, ww, hh] of [[0, 0.85, 2.4, 0.12], [0, -0.85, 2.4, 0.12], [-1.1, 0, 0.12, 1.7], [1.1, 0, 0.12, 1.7]]) part(G.box(ww, hh, 0.14, 0.02), toon('#6f8f7a'), grp, { pos: [x + dx, 3.3 + dy, -3.9] });
          for (let i = -3; i <= 3; i++) part(G.box(0.04, 1.7, 0.04, 0.01), toon('#4a5a52'), grp, { pos: [x + i * 0.3, 3.3, -3.86], outline: false }); }
        // bảng tuần hoàn, biển lớp, nhiệt kế
        flatPlane(grp, periodic(), 1.9, 1.2, [6.94, 3.2, -1.2], -Math.PI / 2);
        flatPlane(grp, sign(this.sign || 'LỚP HÈ HÓA 8|Cô Nga', { w: 768, h: 300, bg: '#c9262f', fg: '#fff3a0', font: 'bold 92px sans-serif' }), 1.9, 0.75, [0.2, 4.6, -3.95]);
        flatPlane(grp, sign(this.temp || '🌡 40°C', { w: 512, h: 220, bg: '#fff', fg: '#e5484d', font: 'bold 110px sans-serif' }), 0.9, 0.39, [5.2, 3.4, -3.95]);
        // bàn giáo viên cạnh bảng
        const td = PROPS.desk({ color: '#8a5a3a' }); td.position.set(-5.4, 0, -2.6); td.rotation.y = Math.PI / 2; grp.add(td);
        // 3 dãy bàn học sinh (2 bàn mỗi dãy)
        for (const x of [-2.8, -0.6, 1.6]) for (const z of [-1.7, 1.0]) studentDesk(grp, x, z);
        tapedFan(grp, -0.2, 4.7, -0.3);
        return { doors: {}, lights: [h.L('sun', [0, 4.6, -3.0], '#fff0c8', 14, 1.1, true), h.L('ceiling', [0, 5.2, 1], '#fff6e0', 12, 0.7, true)] };
      }
    },
    /** Lớp 6A ngày họp phụ huynh: dùng lại phòng học, đổi biển */
    lop6a: null,
    /** Lớp luyện chữ ở nhà cô (sáng thứ bảy): bảng trắng nhỏ, bàn thấp, tranh "Nét chữ nết người", tủ sách */
    lopluyenchu: {
      sky: ['#f3ecdc', '#e6dbc4', '#c9b89a'], mood: 'day',
      board: { pos: [-2.6, 2.7, -3.42], w: 3.6, h: 1.9, style: 'white' },
      build(grp) {
        h.floor(grp, 12, 10, 1.5, h.floorTex(12, 10, { base: '#d1b28c', line: '#bb9b74', tiles: true }));
        const wt = s => h.wallTex(12, 5.4, { base: '#efe6d2', band: '#d9c7a4', bandH: 1.0, stains: 1, seed: s });
        h.wall(grp, 12, 5.4, [0, 2.7, -3.6], 0, wt(211));
        h.wall(grp, 10, 5.4, [-6, 2.7, 1.4], Math.PI / 2, wt(212));
        h.wall(grp, 10, 5.4, [6, 2.7, 1.4], -Math.PI / 2, wt(213));
        h.window3d(grp, [2.4, 3.0, -3.6], 0, { w: 1.8, h: 1.6, view: 'day', curtain: '#d98a7a' });
        flatPlane(grp, sign('NÉT CHỮ|NẾT NGƯỜI', { w: 512, h: 512, bg: '#c9262f', fg: '#ffe27a', font: 'bold 90px serif' }), 1.0, 1.0, [4.8, 3.3, -3.55]);
        flatPlane(grp, sign('O tròn như quả trứng gà|Ô thì đội mũ, Ơ thì thêm râu', { w: 1024, h: 300, bg: '#fbf8f0', fg: '#1f3a8a', font: 'bold 62px sans-serif' }), 2.4, 0.7, [-2.6, 4.25, -3.55]);
        const shelf = PROPS.wardrobe ? PROPS.wardrobe({ color: '#8a6a52' }) : null; if (shelf) { shelf.position.set(-5.4, 0, 0.6); shelf.rotation.y = Math.PI / 2; grp.add(shelf); }
        // bàn học dài thấp + ghế đẩu, học sinh quay mặt về phía bảng (-z) nhưng lệch 3/4
        const t = PROPS.table({ color: '#b08a62' }); t.position.set(0.4, 0, -0.6); t.scale.set(1.5, 1, 1); grp.add(t);
        const plant = PROPS.plant(); plant.position.set(5.2, 0, -2.8); grp.add(plant);
        return { doors: {}, lights: [h.L('window', [2.4, 3.2, -2.6], '#fff3d6', 10, 1.0, true), h.L('ceiling', [0, 5.0, 0], '#fff8e8', 10, 0.8, true)] };
      }
    },
    /** Phòng bệnh viện (70 năm sau): giường bệnh, máy thở, máy đo nhịp tim, cây truyền dịch, hoa */
    benhvien: {
      sky: ['#eef3f4', '#dfe8ea', '#b9c8cc'], mood: 'day',
      build(grp) {
        h.floor(grp, 12, 10, 1.5, h.floorTex(12, 10, { base: '#c9d6d9', line: '#b5c4c8', tiles: true }));
        const wt = s => h.wallTex(12, 5.4, { base: '#e9f1f2', band: '#bcd3d6', bandH: 1.0, seed: s });
        h.wall(grp, 12, 5.4, [0, 2.7, -3.6], 0, wt(221));
        h.wall(grp, 10, 5.4, [-6, 2.7, 1.4], Math.PI / 2, wt(222));
        h.wall(grp, 10, 5.4, [6, 2.7, 1.4], -Math.PI / 2, wt(223));
        h.window3d(grp, [3.4, 3.0, -3.6], 0, { w: 1.8, h: 1.6, view: 'day', curtain: '#9fc4c9' });
        const bed = PROPS.bed({ color: '#f4f6f7', blanket: '#a9cfe0', frame: '#c9ccd2' }); bed.position.set(-0.6, 0, -1.6); grp.add(bed);
        // máy thở + màn hình nhịp tim
        const m = new THREE.Group(); m.position.set(2.2, 0, -2.6); m.rotation.y = -0.3; grp.add(m);
        part(G.box(0.8, 1.3, 0.6, 0.05), toon('#dfe3e8'), m, { pos: [0, 0.65, 0] });
        const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.42), flatMat(cv(256, 170, (g, w, hh) => { g.fillStyle = '#06140c'; g.fillRect(0, 0, w, hh); g.strokeStyle = '#4dff8a'; g.lineWidth = 5; g.beginPath(); for (let x = 0; x < w; x++) { const p = x % 64; const y = hh / 2 - (p > 28 && p < 34 ? (p - 28) * 14 : p >= 34 && p < 38 ? -(p - 34) * 10 : 0); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }), { glow: true }));
        scr.position.set(0, 1.05, 0.31); m.add(scr);
        flatPlane(m, sign('MÁY THỞ', { w: 512, h: 128, bg: '#2a6bd6', fg: '#fff', font: 'bold 70px sans-serif' }), 0.6, 0.15, [0, 0.55, 0.31]);
        // ống thở uốn về đầu giường
        const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(1.9, 0.9, -2.3), new THREE.Vector3(1.2, 1.4, -2.6), new THREE.Vector3(0.3, 1.05, -2.9)]);
        part(new THREE.TubeGeometry(curve, 20, 0.05, 8), toon('#bfe3f2'), grp, {});
        // cây truyền dịch
        part(G.capsule(0.025, 2.4), toon('#c9ccd2'), grp, { pos: [-2.2, 1.2, -2.8] });
        part(G.box(0.22, 0.34, 0.1, 0.04), toon('#e8f6ff'), grp, { pos: [-2.2, 2.3, -2.8] });
        // hoa
        part(G.lathe([[0, 0], [0.12, 0], [0.15, 0.3], [0, 0.3]]), toon('#7fa3c9'), grp, { pos: [2.6, 0.86, -3.1] });
        for (let i = 0; i < 6; i++) part(G.sphere(0.09, 8, 6), toon(['#f6b7cd', '#ffe27a', '#fbf6ee'][i % 3]), grp, { pos: [2.6 + Math.cos(i) * 0.12, 1.28 + (i % 2) * 0.08, -3.1 + Math.sin(i) * 0.12], outline: false });
        const tbl = PROPS.nightstand ? PROPS.nightstand({ lamp: false }) : null; if (tbl) { tbl.position.set(2.6, 0, -3.1); grp.add(tbl); }
        return { doors: {}, lights: [h.L('window', [3.4, 3.2, -2.6], '#f4fbff', 10, 1.0, true), h.L('ceiling', [0, 5.0, 0], '#f4fbff', 12, 0.9, true)] };
      }
    }
  };
  S.lop7b = { ...S.phonghocthem, sky: ['#eef3ff', '#dfe6f5', '#b9c4d9'], sign: 'LỚP 7B|HỌP PHỤ HUYNH', temp: 'GVCN: Thầy Toàn' };
  /** Trường quay bản tin thời sự: tường xanh đậm, màn hình lớn, bàn MC có logo */
  S.thoisu = { sky: ['#0d1b3a', '#0a1430', '#050a1a'], mood: 'day',
    build(grp) {
      h.floor(grp, 12, 10, 1.5, h.floorTex(12, 10, { base: '#1b2d52', line: '#16264a', tiles: true }));
      const wt = s => h.wallTex(12, 5.4, { base: '#13265a', band: '#0d1c45', bandH: 1.0, seed: s });
      h.wall(grp, 12, 5.4, [0, 2.7, -3.0], 0, wt(231)); h.wall(grp, 10, 5.4, [-6, 2.7, 2.0], Math.PI / 2, wt(232)); h.wall(grp, 10, 5.4, [6, 2.7, 2.0], -Math.PI / 2, wt(233));
      const scr = cv(1024, 576, (g, w, hh) => { const gr = g.createLinearGradient(0, 0, w, hh); gr.addColorStop(0, '#1f6fd6'); gr.addColorStop(1, '#0b2f7a'); g.fillStyle = gr; g.fillRect(0, 0, w, hh);
        g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 3; for (let i = 0; i < 12; i++) { g.beginPath(); g.ellipse(w * 0.5, hh * 0.55, 60 + i * 40, 30 + i * 20, 0, 0, 7); g.stroke(); }
        g.fillStyle = '#fff'; g.font = 'bold 110px sans-serif'; g.textAlign = 'center'; g.fillText('BẢN TIN 19H', w / 2, hh * 0.42);
        g.fillStyle = '#ffd34d'; g.font = 'bold 54px sans-serif'; g.fillText('TIN NÓNG HỌC ĐƯỜNG', w / 2, hh * 0.6); });
      const m = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 3.15), flatMat(scr, { glow: true })); m.position.set(0, 2.9, -2.94); grp.add(m);
      part(G.box(5.9, 3.4, 0.08, 0.03), toon('#0a0f1e'), grp, { pos: [0, 2.9, -2.99] });
      // bàn MC
      part(G.box(3.2, 1.0, 1.0, 0.08), toon('#e9edf5'), grp, { pos: [0, 0.5, -0.2] });
      part(G.box(3.3, 0.08, 1.1, 0.03), toon('#1f6fd6'), grp, { pos: [0, 1.02, -0.2] });
      flatPlane(grp, sign('VTV GIẢ', { w: 512, h: 160, bg: '#1f6fd6', fg: '#fff', font: 'bold 96px sans-serif' }), 1.2, 0.36, [0, 0.55, 0.31]);
      return { doors: {}, lights: [h.L('key', [0, 3.5, 2.0], '#f4f8ff', 12, 1.1, true), h.L('screen', [0, 2.9, -2.4], '#7fb0ff', 8, 0.8, true)] };
    } };
  S.lop6a = { ...S.phonghocthem, sky: ['#eef3ff', '#dfe6f5', '#b9c4d9'], sign: 'LỚP 6A|HỌP PHỤ HUYNH', temp: 'SĨ SỐ: 42' };
  return S;
}