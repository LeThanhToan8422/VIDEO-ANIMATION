// Bối cảnh CUNG ĐIỆN (tập hài "Vụ án chiếc bánh"): phòng ngai vàng, sảnh tiệc có / mất bánh.
// Đăng ký vào INTERIORS (xem cuối interiors.js) nên dùng như mọi bối cảnh: @set throne | banquet | banquetempty
import * as THREE from 'three';
import { toon, part, G, flatMat, glowMat, canvasTex, INK } from './toon.js';

const GOLDC = '#f0c23b';
const goldM = () => toon(GOLDC, { shade: [0.72, 0.68, 0.74] });

/** Cờ hoàng gia: nền màu, viền vàng, vương miện vàng giữa, đuôi xẻ chữ V (trong suốt) */
function bannerTex(bg = '#a3182a') {
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 640; const g = cv.getContext('2d');
  g.fillStyle = bg; g.beginPath(); g.moveTo(0, 0); g.lineTo(256, 0); g.lineTo(256, 640); g.lineTo(128, 540); g.lineTo(0, 640); g.closePath(); g.fill();
  g.strokeStyle = GOLDC; g.lineWidth = 14; g.stroke(); g.strokeStyle = INK; g.lineWidth = 5; g.stroke();
  g.fillStyle = GOLDC; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath();
  g.moveTo(58, 300); g.lineTo(58, 200); g.lineTo(93, 245); g.lineTo(128, 180); g.lineTo(163, 245); g.lineTo(198, 200); g.lineTo(198, 300); g.closePath(); g.fill(); g.stroke();
  g.fillRect(58, 300, 140, 26); g.strokeRect(58, 300, 140, 26);
  for (const x of [58, 128, 198]) { g.beginPath(); g.arc(x, x === 128 ? 176 : 196, 11, 0, 7); g.fill(); g.stroke(); }
  return canvasTex(cv);
}
/** Băng rôn chữ dán tường */
function signTex(text, bg = '#f6e7c1', fg = '#a3182a') {
  const cv = document.createElement('canvas'); cv.width = 1600; cv.height = 220; const g = cv.getContext('2d');
  g.fillStyle = bg; g.beginPath(); g.moveTo(0, 0); g.lineTo(1600, 0); g.lineTo(1560, 110); g.lineTo(1600, 220); g.lineTo(0, 220); g.lineTo(40, 110); g.closePath(); g.fill();
  g.strokeStyle = INK; g.lineWidth = 8; g.stroke();
  g.fillStyle = fg; g.font = 'bold 110px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 800, 116);
  return canvasTex(cv);
}
const flatPlane = (grp, tex, w, h, pos, rotY = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flatMat(tex, { transparent: true })); m.position.set(...pos); m.rotation.y = rotY; grp.add(m); return m; };

function pillar(grp, x, z, h = 6.6, color = '#e6dcc8') {
  const m = toon(color, { shade: [0.8, 0.78, 0.84] });
  part(new THREE.CylinderGeometry(0.42, 0.42, h - 0.8, 24), m, grp, { pos: [x, h / 2, z] });
  part(G.box(1.2, 0.4, 1.2, 0.05), m, grp, { pos: [x, 0.2, z] });
  part(G.box(1.2, 0.4, 1.2, 0.05), m, grp, { pos: [x, h - 0.2, z] });
  part(G.torus(0.44, 0.06), goldM(), grp, { pos: [x, h - 0.55, z], rot: [Math.PI / 2, 0, 0] });
}
function chandelier(grp, x, y, z) {
  const g = new THREE.Group(); g.position.set(x, y, z); grp.add(g); const glow = [];
  part(G.capsule(0.03, 1.2), toon('#3a2a22'), g, { pos: [0, 0.8, 0], outline: false });
  part(G.torus(0.9, 0.06), goldM(), g, { rot: [Math.PI / 2, 0, 0] });
  for (let i = 0; i < 8; i++) {
    const a = i / 8 * Math.PI * 2, cx = Math.sin(a) * 0.9, cz = Math.cos(a) * 0.9;
    part(new THREE.CylinderGeometry(0.05, 0.05, 0.26, 10), toon('#fbf6ee'), g, { pos: [cx, 0.16, cz] });
    const f = new THREE.Mesh(G.sphere(0.06, 10, 8), glowMat('#ffd27a')); f.position.set(cx, 0.34, cz); f.scale.y = 1.6; g.add(f); glow.push(f);
  }
  return glow;
}
function throneMesh(grp, x, z) {
  const g = new THREE.Group(); g.position.set(x, 0, z); grp.add(g);
  const gold = goldM(), red = toon('#a3182a', { shade: [0.72, 0.68, 0.76] });
  part(G.box(3.4, 0.24, 2.6, 0.04), toon('#c9b79a'), g, { pos: [0, 0.12, 0] });
  part(G.box(2.8, 0.24, 2.1, 0.04), red, g, { pos: [0, 0.36, -0.1] });
  part(G.box(1.7, 0.5, 1.2, 0.06), gold, g, { pos: [0, 0.73, -0.25] });
  part(G.box(1.5, 0.22, 1.05, 0.08), red, g, { pos: [0, 1.08, -0.2] });
  part(G.box(1.9, 2.8, 0.32, 0.08), gold, g, { pos: [0, 2.1, -0.82] });
  part(G.box(1.4, 2.2, 0.1, 0.06), red, g, { pos: [0, 2.0, -0.62] });
  for (const s of [-1, 1]) {
    part(G.box(0.26, 0.55, 1.15, 0.06), gold, g, { pos: [s * 0.9, 1.35, -0.25] });
    part(G.sphere(0.17, 16, 12), gold, g, { pos: [s * 0.9, 1.68, 0.3] });
    part(G.sphere(0.2, 16, 12), gold, g, { pos: [s * 0.95, 3.55, -0.82] });
  }
  for (const [dx, h] of [[-0.55, 0.45], [0, 0.7], [0.55, 0.45]]) part(new THREE.ConeGeometry(0.16, h, 4), gold, g, { pos: [dx, 3.5 + h / 2, -0.82] });
  part(G.sphere(0.16, 16, 12), toon('#d0263a', { shade: [0.6, 0.6, 0.7] }), g, { pos: [0, 3.05, -0.6], scale: [1, 1.2, 0.6] });
}
/** Bàn tiệc dài phủ khăn trắng; cake=true: bánh 7 tầng trên khay vàng; false: khay không + vụn bánh + nến đổ */
function feastTable(grp, z, cake) {
  const g = new THREE.Group(); g.position.set(0, 0, z); grp.add(g);
  const cloth = toon('#fbf8f0', { shade: [0.84, 0.84, 0.9] });
  part(G.box(5.6, 0.14, 1.9, 0.04), cloth, g, { pos: [0, 1.0, 0] });
  part(G.box(5.7, 0.7, 2.0, 0.04), cloth, g, { pos: [0, 0.68, 0] });
  part(G.box(5.72, 0.12, 2.02, 0.02), toon('#a3182a'), g, { pos: [0, 0.36, 0] });
  for (const x of [-2.5, 2.5]) for (const zz of [-0.7, 0.7]) part(G.box(0.14, 0.4, 0.14, 0.02), toon('#6a4a32'), g, { pos: [x, 0.2, zz] });
  const plateM = toon('#f1ece2'), y0 = 1.07;
  part(G.lathe([[0, 0], [0.95, 0], [1.05, 0.05], [1.0, 0.07], [0, 0.03]]), goldM(), g, { pos: [0, y0, 0] });
  for (const x of [-2.1, 2.1]) {
    part(G.lathe([[0, 0], [0.2, 0], [0.32, 0.08], [0.3, 0.09], [0, 0.02]]), plateM, g, { pos: [x, y0, 0.35] });
    part(G.capsule(0.015, 0.4), toon('#c9ccd2'), g, { pos: [x + 0.4, y0 + 0.02, 0.35], rot: [Math.PI / 2, 0, 0], outline: false });
  }
  for (const x of [-1.6, 1.6]) part(G.lathe([[0, 0], [0.12, 0], [0.04, 0.08], [0.03, 0.4], [0.14, 0.5], [0.14, 0.75], [0, 0.72]]), goldM(), g, { pos: [x, y0, -0.45] });
  if (cake) {
    let y = y0 + 0.07;
    for (let i = 0; i < 7; i++) {
      const r = 0.82 - i * 0.1, h = 0.24;
      part(new THREE.CylinderGeometry(r, r, h, 36), toon(i % 2 ? '#f6b7cd' : '#fbe3ec', { shade: [0.84, 0.8, 0.86] }), g, { pos: [0, y + h / 2, 0] });
      part(G.torus(r, 0.05, 8, 36), toon('#fffaf2'), g, { pos: [0, y + h, 0], rot: [Math.PI / 2, 0, 0] });
      for (let k = 0; k < 6 + i; k++) { const a = k / (6 + i) * Math.PI * 2 + i; part(G.sphere(0.055, 10, 8), toon(i % 2 ? '#d0263a' : GOLDC), g, { pos: [Math.sin(a) * r, y + h + 0.05, Math.cos(a) * r], outline: false }); }
      y += h;
    }
    for (const dx of [-0.08, 0.08]) {
      part(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 10), toon('#7fb3e0'), g, { pos: [dx, y + 0.15, 0] });
      const f = new THREE.Mesh(G.sphere(0.045, 10, 8), glowMat('#ffcf6a')); f.position.set(dx, y + 0.35, 0); f.scale.y = 1.7; g.add(f);
    }
  } else {
    let s = 5; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = r() * 0.85; part(G.sphere(0.035 + r() * 0.03, 8, 6), toon(r() > 0.5 ? '#f6b7cd' : '#e9c48a'), g, { pos: [Math.sin(a) * d, y0 + 0.09, Math.cos(a) * d], outline: false }); }
    part(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 10), toon('#7fb3e0'), g, { pos: [0.35, y0 + 0.1, 0.2], rot: [0, 0, Math.PI / 2] });
  }
  return g;
}

/** h = { wall, floor, floorTex, wallTex, window3d, L } — các hàm dựng dùng chung trong interiors.js */
function castleShell(grp, h, { wallC = '#d8c6a4', bandC = '#b89a72', floorC = '#c9b79a', lineC = '#b3a184', seed = 81 } = {}) {
  h.floor(grp, 20, 16, 2.5, h.floorTex(20, 16, { base: floorC, line: lineC, tiles: true }));
  const wt = s => h.wallTex(20, 6.8, { base: wallC, band: bandC, bandH: 1.4, seed: s });
  h.wall(grp, 20, 6.8, [0, 3.4, -4.6], 0, wt(seed));
  h.wall(grp, 16, 6.8, [-10, 3.4, 3.4], Math.PI / 2, wt(seed + 1));
  h.wall(grp, 16, 6.8, [10, 3.4, 3.4], -Math.PI / 2, wt(seed + 2));
  part(G.box(20.4, 0.25, 0.5, 0.04), goldM(), grp, { pos: [0, 6.5, -4.4], outline: false });
}
function banquetBuild(grp, h, cake) {
  castleShell(grp, h, { wallC: '#c97a62', bandC: '#9a4c3a', floorC: '#b8916a', lineC: '#9c7856', seed: 91 });
  feastTable(grp, -2.4, cake);
  flatPlane(grp, signTex('MỪNG THỌ BỆ HẠ 60 TUỔI'), 7.5, 1.03, [0, 5.15, -4.44]);
  for (const x of [-6.2, 6.2]) flatPlane(grp, bannerTex(x < 0 ? '#a3182a' : '#2c4f9e'), 1.4, 3.5, [x, 3.8, -4.44]);
  for (const x of [-8.6, 8.6]) pillar(grp, x, -3.6);
  for (const x of [-3.8, 3.8]) h.window3d(grp, [x, 3.0, -4.6], 0, { w: 1.5, h: 2.0, view: 'day', curtain: GOLDC });
  const glow = chandelier(grp, 0, 5.6, -1.4);
  return { doors: {}, lights: [
    h.L('sun', [0, 4.5, -2.5], '#fff1d6', 13, 1.0, true),
    h.L('chandelier', [0, 5.4, -1.4], '#ffd59a', 9, 1.0, true, glow)
  ] };
}

export function palaceSets(h) {
  const sky = ['#cfe6f4', '#f4ecd6', '#e8d7b4'];
  return {
    /** Phòng ngai vàng: ngai giữa tường sau, thảm đỏ, 4 cột, cờ hoàng gia, 2 cửa sổ, đèn chùm */
    throne: {
      sky, mood: 'warm',
      build(grp) {
        castleShell(grp, h, { seed: 81 });
        part(G.box(3.2, 0.04, 9, 0.01), toon('#a3182a'), grp, { pos: [0, 0.02, 0.4], outline: false });
        for (const s of [-1, 1]) part(G.box(0.12, 0.05, 9, 0.01), goldM(), grp, { pos: [s * 1.6, 0.03, 0.4], outline: false });
        throneMesh(grp, 0, -3.3);
        for (const x of [-6.6, -3.4, 3.4, 6.6]) pillar(grp, x, -3.5);
        for (const x of [-5, 5]) flatPlane(grp, bannerTex(x < 0 ? '#a3182a' : '#2c4f9e'), 1.5, 3.75, [x, 3.9, -4.44]);
        for (const x of [-8.4, 8.4]) h.window3d(grp, [x, 3.5, -4.6], 0, { w: 1.6, h: 2.6, view: 'day', curtain: '#a3182a' });
        const glow = chandelier(grp, 0, 5.6, -0.8);
        return { doors: {}, lights: [
          h.L('sun', [0, 4.5, -2.5], '#fff1d6', 14, 1.1, true),
          h.L('chandelier', [0, 5.4, -0.8], '#ffd59a', 9, 0.9, true, glow)
        ] };
      }
    },
    /** Sảnh tiệc: bàn dài, bánh 7 tầng, băng rôn "MỪNG THỌ BỆ HẠ 60 TUỔI" */
    banquet: { sky, mood: 'warm', build(grp) { return banquetBuild(grp, h, true); } },
    /** Sảnh tiệc sau vụ trộm: khay không, vụn bánh */
    banquetempty: { sky, mood: 'warm', build(grp) { return banquetBuild(grp, h, false); } }
  };
}
