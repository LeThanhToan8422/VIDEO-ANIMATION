// Bối cảnh ĐỜI THƯỜNG hiện đại (series "Sống sót tuổi 28"): phòng trọ, văn phòng công ty, nhà hàng sống ảo.
// Đăng ký vào INTERIORS (cuối interiors.js): @set phongtro | congty | nhahang
import * as THREE from 'three';
import { toon, part, G, flatMat, glowMat, canvasTex, INK } from './toon.js';
import { PROPS } from './props.js';

const flatPlane = (grp, tex, w, h, pos, rotY = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flatMat(tex, { transparent: true })); m.position.set(...pos); m.rotation.y = rotY; grp.add(m); return m; };
function cv(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return canvasTex(c); }

/** Bảng chữ (giấy dán / bảng trắng / biển hiệu) */
function sign(text, { w = 1024, h = 256, bg = '#fbf8f0', fg = '#2a2622', font = 'bold 96px sans-serif', border = true } = {}) {
  return cv(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h); if (border) { g.strokeStyle = INK; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); }
    g.fillStyle = fg; g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle';
    const lines = String(text).split('|'); lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * parseInt(font.match(/(\d+)px/)[1]) * 1.15));
  });
}
/** Chữ neon (phát sáng, nền trong suốt) */
function neon(text, color = '#ff5fa2') {
  return cv(1024, 256, (g, w, h) => {
    g.font = 'italic 700 150px "Segoe Script","Brush Script MT",cursive'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = color; g.shadowBlur = 40; g.fillStyle = color; g.fillText(text, w / 2, h / 2);
    g.shadowBlur = 12; g.fillStyle = '#fff0f7'; g.fillText(text, w / 2, h / 2);
  });
}
function cityDay() {
  return cv(512, 512, (g, w, h) => {
    const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, '#9fd0f2'); s.addColorStop(1, '#e8f4fb'); g.fillStyle = s; g.fillRect(0, 0, w, h);
    let r = 7; const rnd = () => ((r = (r * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let x = 0; x < w;) { const bw = 40 + rnd() * 70, bh = 140 + rnd() * 260; g.fillStyle = ['#b9c7d6', '#a7b8ca', '#c9d4df'][Math.floor(rnd() * 3)]; g.fillRect(x, h - bh, bw, bh);
      g.fillStyle = '#e6f1fb'; for (let yy = h - bh + 12; yy < h - 8; yy += 20) for (let xx = x + 6; xx < x + bw - 8; xx += 14) g.fillRect(xx, yy, 7, 10); x += bw + 3; }
  });
}
/** Màn hình máy tính: bảng Excel / biểu đồ KPI */
function screenTex(kind = 'excel') {
  return cv(256, 160, (g, w, h) => {
    g.fillStyle = '#f4f7fb'; g.fillRect(0, 0, w, h);
    if (kind === 'excel') { g.strokeStyle = '#c4cfdc'; g.lineWidth = 1; for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 14) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } g.fillStyle = '#1e7a46'; g.fillRect(0, 0, w, 14); }
    else { g.fillStyle = '#2f6bd6'; [40, 70, 55, 95, 30].forEach((v, i) => g.fillRect(30 + i * 42, h - 20 - v, 26, v)); g.fillStyle = '#e5484d'; g.font = 'bold 22px sans-serif'; g.fillText('KPI ↓', 20, 28); }
  });
}
function monitor(grp, x, y, z, rotY = 0, kind = 'excel') {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rotY; grp.add(g);
  part(G.box(0.9, 0.58, 0.06, 0.02), toon('#2a2d33'), g, { pos: [0, 0.45, 0] });
  const s = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.48), flatMat(screenTex(kind), { glow: true })); s.position.set(0, 0.45, 0.035); g.add(s);
  part(G.box(0.08, 0.2, 0.08, 0.01), toon('#2a2d33'), g, { pos: [0, 0.1, -0.02] });
  part(G.box(0.36, 0.03, 0.22, 0.01), toon('#2a2d33'), g, { pos: [0, 0.0, -0.02] });
  return g;
}
function officeDesk(grp, x, z, rotY = 0, kind = 'excel') {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; grp.add(g);
  part(G.box(1.9, 0.08, 1.0, 0.02), toon('#e9e2d3'), g, { pos: [0, 0.95, 0] });
  for (const sx of [-0.85, 0.85]) part(G.box(0.08, 0.92, 0.9, 0.02), toon('#9aa3ad'), g, { pos: [sx, 0.46, 0] });
  part(G.box(1.9, 0.6, 0.05, 0.02), toon('#7d8fa3'), g, { pos: [0, 1.28, -0.5] }); // vách ngăn
  monitor(g, 0.15, 0.99, -0.2, 0, kind);
  part(G.box(0.5, 0.03, 0.18, 0.01), toon('#d8dbe0'), g, { pos: [0.15, 1.0, 0.18] });
  part(G.lathe([[0, 0], [0.07, 0], [0.08, 0.16], [0, 0.16]]), toon('#e5484d'), g, { pos: [-0.6, 0.99, 0.1] }); // cốc
  for (let i = 0; i < 3; i++) part(G.box(0.3, 0.04, 0.22, 0.01), toon(['#fbf8f0', '#f0e6c8', '#fbf8f0'][i]), g, { pos: [-0.55, 1.01 + i * 0.045, -0.2], rot: [0, i * 0.2, 0], outline: false }); // giấy tờ
  const ch = PROPS.chair({ color: '#3a3f4a' }); ch.position.set(0.1, 0, 0.75); ch.rotation.y = Math.PI; g.add(ch);
}

export function modernSets(h) {
  return {
    /** Phòng trọ 18m² của Tèo (ban ngày): giường, bàn laptop, quạt cây, móc treo đồ, cửa ra vào, camera chủ trọ, lịch tường */
    phongtro: {
      sky: ['#f3efe6', '#e8e0d0', '#cbbfa8'], mood: 'day',
      build(grp) {
        h.floor(grp, 12, 10, 1.5, h.floorTex(12, 10, { base: '#c9b49a', line: '#b29c80', tiles: true }));
        const wt = s => h.wallTex(12, 5.4, { base: '#e6dcc6', band: '#cbbd9e', bandH: 1.0, stains: 3, seed: s });
        h.wall(grp, 12, 5.4, [0, 2.7, -3.6], 0, wt(101));
        h.wall(grp, 10, 5.4, [-6, 2.7, 1.4], Math.PI / 2, wt(102));
        h.wall(grp, 10, 5.4, [6, 2.7, 1.4], -Math.PI / 2, wt(103));
        const door = PROPS.door({ peephole: false, color: '#8a6a52', gapColor: '#fff4d8' }); door.position.set(4.3, 0, -3.45); grp.add(door);
        h.window3d(grp, [-2.6, 3.0, -3.6], 0, { w: 1.8, h: 1.6, view: 'day', curtain: '#7fa3c9' });
        const bed = PROPS.bed({ blanket: '#7f9ccf' }); bed.position.set(-3.8, 0, -1.9); grp.add(bed);
        const desk = PROPS.desk({ laptop: true, color: '#b08a62' }); desk.position.set(1.4, 0, -3.0); grp.add(desk);
        const chair = PROPS.chair({ color: '#5f6a7a' }); chair.position.set(1.4, 0, -1.9); chair.rotation.y = Math.PI; grp.add(chair);
        const fan = PROPS.fan(); fan.position.set(-0.4, 0, -3.0); fan.rotation.y = 0.3; grp.add(fan);
        // móc treo quần áo
        part(G.capsule(0.03, 1.6), toon('#c9ccd2'), grp, { pos: [5.0, 2.3, -0.6], rot: [Math.PI / 2, 0, 0] });
        for (const [z, c] of [[-1.1, '#dfe9f5'], [-0.7, '#c9433a'], [-0.3, '#3a4f8f']]) part(G.box(0.08, 0.9, 0.55, 0.04), toon(c), grp, { pos: [5.0, 1.8, z] });
        // camera chủ trọ trong góc + lịch tường + bảng nội quy
        const cam = PROPS.cctv(); cam.position.set(-5.7, 4.8, -3.3); cam.rotation.y = 0.8; grp.add(cam);
        flatPlane(grp, sign('NỘI QUY|Điện 4.000đ/số|Không nấu ăn|Không đưa bạn về', { w: 512, h: 512, font: 'bold 50px sans-serif' }), 1.0, 1.0, [3.0, 3.2, -3.46]);
        flatPlane(grp, sign('THÁNG 11|1 2 3 4 5|... 25 26 27|LƯƠNG VỀ: 25', { w: 512, h: 640, bg: '#fff', fg: '#c9262f', font: 'bold 52px sans-serif' }), 0.8, 1.0, [-0.6, 3.4, -3.46]);
        return { doors: { door }, lights: [h.L('window', [-2.6, 3.2, -2.6], '#fff3d6', 9, 1.0, true), h.L('ceiling', [0, 5.0, 0], '#fff8e8', 10, 0.8, true)] };
      }
    },
    /** Văn phòng công ty: 4 bàn máy tính có vách ngăn, bảng trắng KPI, bình nước, cây, cửa kính phòng sếp, cửa sổ thành phố */
    congty: {
      sky: ['#e9eef3', '#d9e1ea', '#a9b6c4'], mood: 'day',
      build(grp) {
        h.floor(grp, 18, 12, 1.5, h.floorTex(18, 12, { base: '#a7b0b9', line: '#97a0a9', tiles: true }));
        const wt = s => h.wallTex(18, 5.6, { base: '#e7ecf1', band: '#c9d2dc', bandH: 1.0, seed: s });
        h.wall(grp, 18, 5.6, [0, 2.8, -4.1], 0, wt(111));
        h.wall(grp, 12, 5.6, [-9, 2.8, 1.9], Math.PI / 2, wt(112));
        h.wall(grp, 12, 5.6, [9, 2.8, 1.9], -Math.PI / 2, wt(113));
        for (const x of [-6.2, -2.4]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.2), flatMat(cityDay(), { glow: true })); w.position.set(x, 3.2, -3.96); grp.add(w);
          for (const [dx, dy, ww, hh] of [[0, 1.1, 3.2, 0.14], [0, -1.1, 3.2, 0.14], [-1.5, 0, 0.14, 2.2], [1.5, 0, 0.14, 2.2], [0, 0, 0.1, 2.2]]) part(G.box(ww, hh, 0.16, 0.02), toon('#dfe3e8'), grp, { pos: [x + dx, 3.2 + dy, -3.9] }); }
        // bảng trắng KPI
        part(G.box(3.0, 1.8, 0.08, 0.02), toon('#f7f9fb'), grp, { pos: [2.6, 3.0, -3.92] });
        flatPlane(grp, sign('KPI THÁNG 11|Doanh số: ↓↓↓|Họp: 47 cuộc|Tăng ca: TỰ NGUYỆN', { w: 768, h: 460, bg: '#f7f9fb', fg: '#1f3a8a', font: 'bold 56px sans-serif', border: false }), 2.8, 1.65, [2.6, 3.0, -3.86]);
        // cửa kính phòng sếp
        part(G.box(2.4, 4.2, 0.1, 0.02), toon('#9fc4dc', { shade: [0.9, 0.9, 0.95] }), grp, { pos: [6.6, 2.1, -3.95] });
        flatPlane(grp, sign('GIÁM ĐỐC', { w: 512, h: 128, bg: '#2a2d33', fg: '#f0c23b', font: 'bold 70px sans-serif' }), 1.2, 0.3, [6.6, 3.6, -3.88]);
        // dãy bàn (lùi sát tường sau, chừa sàn trước cho diễn)
        officeDesk(grp, -5.6, -2.6, 0, 'excel'); officeDesk(grp, -2.8, -2.6, 0, 'chart'); officeDesk(grp, 0.0, -2.6, 0, 'excel');
        const cooler = new THREE.Group(); cooler.position.set(4.6, 0, -3.4); grp.add(cooler);
        part(G.box(0.55, 1.1, 0.55, 0.05), toon('#e9edf2'), cooler, { pos: [0, 0.55, 0] });
        part(G.lathe([[0, 0], [0.24, 0], [0.26, 0.5], [0.12, 0.62], [0, 0.62]]), toon('#8ec5ff', { shade: [0.9, 0.9, 0.95] }), cooler, { pos: [0, 1.1, 0] });
        for (const x of [-8.2, 8.2]) { const p = PROPS.plant(); p.position.set(x, 0, -3.4); grp.add(p); }
        return { doors: {}, lights: [h.L('sun', [-4, 4.5, -2.8], '#f4fbff', 12, 1.0, true), h.L('ceiling', [0, 5.2, 0], '#f4f8ff', 12, 0.9, true)] };
      }
    },
    /** Nhà hàng sống ảo: tường hoa, chữ neon "Love", đèn dây, bàn đôi có nến, cây treo */
    nhahang: {
      sky: ['#2a1e24', '#1e1519', '#120c0f'], mood: 'warm',
      build(grp) {
        h.floor(grp, 14, 10, 1.5, h.floorTex(14, 10, { base: '#6b4a3a', line: '#5a3d30' }));
        const wt = s => h.wallTex(14, 5.4, { base: '#6e3f4c', stripes: '#683a47', band: '#4f2a35', bandH: 1.2, seed: s });
        h.wall(grp, 14, 5.4, [0, 2.7, -3.6], 0, wt(121));
        h.wall(grp, 10, 5.4, [-7, 2.7, 1.4], Math.PI / 2, wt(122));
        h.wall(grp, 10, 5.4, [7, 2.7, 1.4], -Math.PI / 2, wt(123));
        // tường hoa sau lưng bàn (góc chụp ảnh sống ảo)
        let r = 9; const rnd = () => ((r = (r * 1664525 + 1013904223) >>> 0) / 4294967296);
        for (let i = 0; i < 70; i++) part(G.sphere(0.16 + rnd() * 0.08, 10, 8), toon(['#f6b7cd', '#fbe3ec', '#e8558a', '#fff4f8'][i % 4]), grp, { pos: [-2.6 + rnd() * 5.2, 1.4 + rnd() * 2.6, -3.42], outline: false });
        flatPlane(grp, neon('Love', '#ff5fa2'), 2.4, 0.6, [0, 4.5, -3.4]);
        // đèn dây
        for (let i = 0; i < 18; i++) { const b = new THREE.Mesh(G.sphere(0.06, 8, 6), glowMat('#ffe2a8')); b.position.set(-6 + i * 0.7, 5.0 - Math.sin(i / 17 * Math.PI) * 0.6, -1.0); grp.add(b); }
        // bàn đôi + nến + 2 đĩa đồ ăn "sống ảo"
        const table = PROPS.table({ color: '#f1ece2' }); table.position.set(0, 0, -1.2); grp.add(table);
        const flame = new THREE.Mesh(G.sphere(0.04, 8, 6), glowMat('#ffcf6a')); flame.position.set(0, 1.27, -1.2); flame.scale.y = 1.7; grp.add(flame);
        part(new THREE.CylinderGeometry(0.035, 0.035, 0.22, 10), toon('#fbf6ee'), grp, { pos: [0, 1.12, -1.2] });
        for (const x of [-0.5, 0.5]) { part(G.lathe([[0, 0], [0.24, 0], [0.32, 0.05], [0.3, 0.06], [0, 0.02]]), toon('#fbf8f0'), grp, { pos: [x, 1.01, -1.15] });
          part(G.sphere(0.07, 10, 8), toon('#c95f3a'), grp, { pos: [x, 1.07, -1.15], scale: [1, 0.5, 1], outline: false });
          part(G.sphere(0.03, 8, 6), toon('#4aa35a'), grp, { pos: [x + 0.04, 1.11, -1.12], outline: false }); }
        for (const x of [-1.3, 1.3]) { const c = PROPS.chair({ color: '#d9b36c' }); c.position.set(x, 0, -1.2); c.rotation.y = x < 0 ? Math.PI / 2 : -Math.PI / 2; grp.add(c); }
        for (const x of [-5.6, 5.6]) { const p = PROPS.plant(); p.position.set(x, 0, -3.0); grp.add(p); }
        flatPlane(grp, sign('Set 100 ngày|1.199.000đ', { w: 512, h: 256, bg: '#2a1e24', fg: '#ffd1e3', font: 'bold 60px sans-serif' }), 1.2, 0.6, [4.6, 3.0, -3.42]);
        return { doors: {}, lights: [h.L('neon', [0, 4.2, -2.6], '#ff7fb6', 7, 0.9, true), h.L('candle', [0, 1.6, -0.9], '#ffcf8a', 5, 1.0, true), h.L('string', [0, 4.6, 0], '#ffe2b0', 11, 0.8, true)] };
      }
    }
  };
}
