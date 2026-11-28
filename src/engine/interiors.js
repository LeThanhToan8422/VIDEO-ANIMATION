// Bối cảnh nội thất 3D (tường thật, đèn thật) — dùng cho phim kinh dị / cảnh trong nhà.
// Mỗi bối cảnh trả về { doors: {tên: door}, lights: [{name, pos, color, radius, intensity, on, glow:[mesh]}] }
import * as THREE from 'three';
import { toon, part, G, flatMat, glowMat, canvasTex, INK } from './toon.js';
import { PROPS } from './props.js';
import { palaceSets } from './palace.js';
import { modernSets } from './modern.js';
import { hocthemSets } from './hocthem.js';

const PXU = 96; // px mỗi đơn vị trên ảnh tường
function seeded(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

/** Ảnh tường: base màu, sọc giấy dán tường, ván gỗ, chân tường, vết ố */
function wallTex(Wu, Hu, { base = '#8a93a3', band = null, bandH = 1.2, stripes = null, planks = null, stains = 0, seed = 1 } = {}) {
  const W = Math.min(4096, Math.round(Wu * PXU)), H = Math.min(2048, Math.round(Hu * PXU)), s = W / Wu;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'), r = seeded(seed);
  g.fillStyle = base; g.fillRect(0, 0, W, H);
  if (stripes) { g.fillStyle = stripes; for (let x = 0; x < W; x += s * 0.9) g.fillRect(x, 0, s * 0.32, H); }
  if (planks) { g.strokeStyle = planks; g.lineWidth = 4; for (let x = 0; x < W; x += s * 0.55) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
    for (let i = 0; i < 60; i++) { const x = r() * W, y = r() * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 30 + r() * 60); g.stroke(); } }
  if (band) { g.fillStyle = band; g.fillRect(0, H - bandH * s, W, bandH * s); g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.moveTo(0, H - bandH * s); g.lineTo(W, H - bandH * s); g.stroke(); }
  g.fillStyle = 'rgba(30,22,18,.85)'; g.fillRect(0, H - 0.18 * s, W, 0.18 * s);
  for (let i = 0; i < stains; i++) { // vết ố loang
    const x = r() * W, y = r() * H * 0.5, rr = s * (0.4 + r() * 0.9);
    const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, 'rgba(60,50,30,.22)'); gr.addColorStop(0.7, 'rgba(60,50,30,.12)'); gr.addColorStop(1, 'rgba(60,50,30,0)');
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, rr, rr * 1.6, 0, 0, 7); g.fill();
  }
  return canvasTex(cv);
}
function floorTex(Wu, Du, { base = '#7a6050', line = '#634c3f', tiles = false } = {}) {
  const W = Math.min(2048, Math.round(Wu * 64)), H = Math.min(2048, Math.round(Du * 64)), s = W / Wu;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, W, H); g.strokeStyle = line; g.lineWidth = 4;
  if (tiles) { for (let x = 0; x < W; x += s * 1.2) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } for (let y = 0; y < H; y += s * 1.2) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } }
  else for (let y = 0; y < H; y += s * 0.6) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); for (let x = ((y / (s * 0.6)) % 2) * s * 1.5; x < W; x += s * 3) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + s * 0.6); g.stroke(); } }
  return canvasTex(cv);
}
function nightView(kind = 'city') {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512; const g = cv.getContext('2d'), r = seeded(kind.length * 31);
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, '#0d1230'); gr.addColorStop(1, '#2a3060'); g.fillStyle = gr; g.fillRect(0, 0, 512, 512);
  g.fillStyle = '#e8e4c8'; g.beginPath(); g.arc(380, 110, 40, 0, 7); g.fill();
  if (kind === 'rain') { // đêm mưa nhìn qua kính xe: đèn nhoè + vệt nước
    g.fillStyle = '#0a0e1c'; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 26; i++) { const x = r() * 512, y = 180 + r() * 300, rr = 10 + r() * 26, c = ['#ffcf7a', '#ff8a5c', '#9fc4ff', '#fff1c8'][i % 4];
      const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, c); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.globalAlpha = 0.55; g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
    g.globalAlpha = 0.5; g.strokeStyle = '#c9d8ff'; g.lineWidth = 2;
    for (let i = 0; i < 70; i++) { const x = r() * 512, y = r() * 512, l = 20 + r() * 60; g.beginPath(); g.moveTo(x, y); g.lineTo(x + r() * 6 - 3, y + l); g.stroke(); }
    g.globalAlpha = 1; return canvasTex(cv);
  }
  if (kind === 'day') { // sân nhà buổi trưa (hồi tưởng)
    const d = g.createLinearGradient(0, 0, 0, 512); d.addColorStop(0, '#bfe0f0'); d.addColorStop(1, '#f4ecd0'); g.fillStyle = d; g.fillRect(0, 0, 512, 512);
    g.fillStyle = '#7fae62'; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(r() * 512, 470, 70 + r() * 60, 0, 7); g.fill(); }
    return canvasTex(cv);
  }
  if (kind === 'city') for (let x = 0; x < 512;) { const w = 40 + r() * 60, h = 120 + r() * 240; g.fillStyle = '#141a33'; g.fillRect(x, 512 - h, w, h);
    g.fillStyle = '#ffd98a'; for (let yy = 512 - h + 12; yy < 500; yy += 22) for (let xx = x + 6; xx < x + w - 8; xx += 14) if (r() > 0.72) g.fillRect(xx, yy, 6, 9); x += w + 4; }
  else { g.fillStyle = '#10162a'; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(r() * 512, 480, 60 + r() * 60, 0, 7); g.fill(); } }
  return canvasTex(cv);
}

// ---------- khối dựng ----------
const wall = (grp, w, h, pos, rotY, tex) => part(G.box(w, h, 0.25, 0.02), toon('#ffffff', { map: tex, shade: [0.8, 0.8, 0.86] }), grp, { pos, rot: [0, rotY, 0] });
const floor = (grp, w, d, cz, tex) => part(G.box(w, 0.2, d, 0.02), toon('#ffffff', { map: tex, shade: [0.85, 0.85, 0.9] }), grp, { pos: [0, -0.1, cz], outline: false });
function window3d(grp, pos, rotY, { w = 2.4, h = 2.2, view = 'city', curtain = '#7c6a8a' } = {}) {
  const g = new THREE.Group(); g.position.set(...pos); g.rotation.y = rotY; grp.add(g);
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flatMat(nightView(view), { glow: true })); glass.position.z = 0.14; g.add(glass);
  const fm = toon('#e8e2d6');
  for (const [x, y, ww, hh] of [[0, h / 2, w + 0.3, 0.16], [0, -h / 2, w + 0.3, 0.16], [-w / 2, 0, 0.16, h], [w / 2, 0, 0.16, h], [0, 0, 0.1, h], [0, 0, w, 0.1]]) part(G.box(ww, hh, 0.2, 0.02), fm, g, { pos: [x, y, 0.2] });
  for (const s of [-1, 1]) part(G.box(0.7, h + 0.8, 0.12, 0.05), toon(curtain), g, { pos: [s * (w / 2 + 0.25), 0, 0.35] });
  return g;
}
const L = (name, pos, color, radius, intensity = 1, on = true, glow = []) => ({ name, pos, color, radius, intensity, on, glow });
const glowOf = o => o.userData.glow || [];

// ---------- các bối cảnh ----------
export const INTERIORS = {
  /** Phòng khách căn hộ 1407 (ban đêm) */
  apartment: {
    sky: ['#161a26', '#0e1119', '#07080c'], mood: 'night',
    build(grp) {
      floor(grp, 16, 14, 2.5, floorTex(16, 14, { base: '#6b5446', line: '#5a4539' }));
      wall(grp, 16, 6.2, [0, 3.1, -4.1], 0, wallTex(16, 6.2, { base: '#6f7a8c', stripes: '#68728a', band: '#525a6a', stains: 3, seed: 7 }));
      wall(grp, 14, 6.2, [-8, 3.1, 2.9], Math.PI / 2, wallTex(14, 6.2, { base: '#6a7486', stripes: '#646e84', band: '#4f5767', seed: 3 }));
      wall(grp, 14, 6.2, [8, 3.1, 2.9], -Math.PI / 2, wallTex(14, 6.2, { base: '#6a7486', stripes: '#646e84', band: '#4f5767', stains: 2, seed: 5 }));
      const front = PROPS.door({ chain: true, color: '#8a6450' }); front.position.set(4.6, 0, -3.95); grp.add(front);
      const bedroom = PROPS.door({ peephole: false, color: '#9a7a62', gapColor: '#b8c8ff' }); bedroom.position.set(-4.6, 0, -3.95); grp.add(bedroom);
      window3d(grp, [0, 3.3, -4.1], 0, { view: 'city' });
      const desk = PROPS.desk({ laptop: true, color: '#a98563' }); desk.position.set(0.2, 0, -3.1); grp.add(desk);
      const chair = PROPS.chair({ color: '#7a5a48' }); chair.position.set(0.2, 0, -1.9); chair.rotation.y = Math.PI; grp.add(chair);
      const sofa = PROPS.sofa({ color: '#6d5a78' }); sofa.position.set(-6.6, 0, 0.5); sofa.rotation.y = Math.PI / 2; grp.add(sofa);
      const lamp = PROPS.floorlamp(); lamp.position.set(-7, 0, -3.2); grp.add(lamp);
      const rack = PROPS.box({ color: '#5f4a3c' }); rack.position.set(6.8, 0, -3.4); grp.add(rack);
      const fr = PROPS.frame({ w: 1.4, h: 1.0, inner: '#c9a56a' }); fr.position.set(-7.85, 3.6, 0.5); fr.rotation.y = Math.PI / 2; grp.add(fr);
      return { doors: { front, bedroom }, lights: [
        L('lamp', [-7, 2.8, -2.6], '#ffc98a', 8, 1.0, true, glowOf(lamp)),
        L('laptop', [0.2, 1.6, -2.4], '#8fb0ff', 3.6, 0.9, true, glowOf(desk)),
        L('window', [0, 3.4, -3.2], '#6f86c9', 5.5, 0.55, true),
        L('ceiling', [0, 5.6, 0.5], '#fff1d6', 11, 1.1, false)
      ] };
    }
  },
  /** Phòng ngủ của nhân vật (ban đêm) */
  bedroom: {
    sky: ['#131722', '#0b0e15', '#06070a'], mood: 'night',
    build(grp) {
      floor(grp, 16, 14, 2.5, floorTex(16, 14, { base: '#6a5548', line: '#58463b' }));
      wall(grp, 16, 6.2, [0, 3.1, -4.1], 0, wallTex(16, 6.2, { base: '#7b7f96', stripes: '#74788f', band: '#5c5f74', stains: 2, seed: 11 }));
      wall(grp, 14, 6.2, [-8, 3.1, 2.9], Math.PI / 2, wallTex(14, 6.2, { base: '#767a90', band: '#5a5d70', seed: 12 }));
      wall(grp, 14, 6.2, [8, 3.1, 2.9], -Math.PI / 2, wallTex(14, 6.2, { base: '#767a90', band: '#5a5d70', seed: 13 }));
      const door = PROPS.door({ peephole: false, color: '#9a7a62', gapColor: '#ffd9a0' }); door.position.set(4.4, 0, -3.95); grp.add(door);
      const wr = PROPS.wardrobe({ color: '#7d604c' }); wr.position.set(-6.2, 0, -3.5); grp.add(wr);
      window3d(grp, [-2.4, 3.4, -4.1], 0, { view: 'city', curtain: '#5e6a8a' });
      const bed = PROPS.bed({ blanket: '#56688f' }); bed.position.set(-1.2, 0, -1.9); grp.add(bed);
      const ns = PROPS.nightstand(); ns.position.set(1.0, 0, -3.4); grp.add(ns);
      const fr = PROPS.frame({ w: 1.1, h: 1.4, inner: '#8fa6c9' }); fr.position.set(7.85, 3.4, -0.5); fr.rotation.y = -Math.PI / 2; grp.add(fr);
      return { doors: { door }, lights: [
        L('nightlamp', [1.0, 1.7, -3.0], '#ffcf94', 6, 1.0, false, glowOf(ns)),
        L('moon', [-2.4, 3.6, -3.0], '#7f97d6', 6.5, 0.6, true),
        L('ceiling', [0, 5.6, 0], '#fff1d6', 11, 1.1, false)
      ] };
    }
  },
  /** Hành lang tầng 14 (dài theo trục z) */
  corridor: {
    sky: ['#0f1218', '#090b10', '#040507'], mood: 'night',
    build(grp) {
      const len = 34, cz = -6;
      floor(grp, 5.2, len, cz, floorTex(5.2, len, { base: '#5d5f63', line: '#4c4e52', tiles: true }));
      const wt = s => wallTex(len, 5.6, { base: '#a39d8c', band: '#7d7869', bandH: 1.4, stains: 7, seed: s });
      wall(grp, len, 5.6, [-2.6, 2.8, cz], Math.PI / 2, wt(21));
      wall(grp, len, 5.6, [2.6, 2.8, cz], -Math.PI / 2, wt(22));
      part(G.box(5.4, 0.2, len, 0.02), toon('#8c877a'), grp, { pos: [0, 5.7, cz], outline: false });
      wall(grp, 5.4, 5.6, [0, 2.8, cz - len / 2], 0, wallTex(5.4, 5.6, { base: '#958f7e', band: '#77725f', bandH: 1.4, seed: 23 }));
      const doors = {};
      for (const [num, side, z] of [[1405, -1, 2], [1406, 1, 0], [1407, -1, -4], [1408, 1, -5], [1409, -1, -10], [1410, 1, -12], [1411, -1, -16]]) {
        const d = PROPS.door({ plate: String(num), color: num === 1407 ? '#7a5446' : '#6c5a4e' });
        d.position.set(side * 2.45, 0, z); d.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2; grp.add(d); doors['d' + num] = d;
      }
      const lights = [];
      for (let i = 0; i < 7; i++) { const z = 6 - i * 5, tl = PROPS.tubelight(); tl.position.set(0, 5.55, z); grp.add(tl); lights.push(L('tube' + (i + 1), [0, 5.0, z], '#dfeaff', 6.5, 0.9, true, glowOf(tl))); }
      const cam = PROPS.cctv(); cam.position.set(2.3, 5.5, 9); cam.rotation.y = Math.PI; grp.add(cam);
      return { doors, lights };
    }
  },
  /** Phòng ngủ nhà quê (vách gỗ, giường có màn, bàn thờ nhỏ) */
  hometown: {
    sky: ['#1a1410', '#110d0a', '#080605'], mood: 'warmnight',
    build(grp) {
      floor(grp, 16, 14, 2.5, floorTex(16, 14, { base: '#a35f45', line: '#8c4f39', tiles: true }));
      const wt = s => wallTex(16, 6.2, { base: '#8a5d3e', planks: '#6e4830', seed: s });
      wall(grp, 16, 6.2, [0, 3.1, -4.1], 0, wt(31));
      wall(grp, 14, 6.2, [-8, 3.1, 2.9], Math.PI / 2, wt(32));
      wall(grp, 14, 6.2, [8, 3.1, 2.9], -Math.PI / 2, wt(33));
      const door = PROPS.door({ peephole: false, color: '#6b3f26', frame: '#4f2e1c', gapColor: '#c9d6ff' }); door.position.set(4.2, 0, -3.95); grp.add(door);
      window3d(grp, [-4.6, 3.3, -4.1], 0, { view: 'trees', curtain: '#7a4a3a' });
      const bed = PROPS.netbed(); bed.position.set(-0.6, 0, -1.9); grp.add(bed);
      // bàn thờ nhỏ trên vách trái
      part(G.box(1.8, 0.12, 0.7, 0.02), toon('#5a3020'), grp, { pos: [-7.6, 3.6, -1.2], rot: [0, Math.PI / 2, 0] });
      const ph = PROPS.frame({ w: 0.6, h: 0.8, inner: '#d8cfc0' }); ph.position.set(-7.75, 4.15, -1.2); ph.rotation.y = Math.PI / 2; grp.add(ph);
      const incense = new THREE.Mesh(G.sphere(0.05, 8, 6), glowMat('#ff5a3c')); incense.position.set(-7.5, 3.85, -0.6); grp.add(incense);
      const bulb = new THREE.Mesh(G.sphere(0.2, 12, 8), glowMat('#ffd59a')); bulb.position.set(1.5, 5.0, -1.0); grp.add(bulb);
      part(G.capsule(0.015, 0.9), toon('#2a2a2a'), grp, { pos: [1.5, 5.6, -1.0], outline: false });
      return { doors: { door }, lights: [
        L('bulb', [1.5, 4.8, -0.6], '#ffc98a', 9, 1.0, true, [bulb]),
        L('altar', [-7.3, 3.9, -0.8], '#ff6a3c', 2.6, 0.9, true, [incense]),
        L('moon', [-4.6, 3.4, -3.3], '#7f97d6', 5, 0.45, true)
      ] };
    }
  },

  // ===================== H01 (Oddly Human) =====================
  /** Căn hộ của Linh. Nhìn từ phòng khách: cửa chính BÊN TRÁI (mắt thần, xích), tủ giày cạnh cửa;
   *  bàn làm việc giữa phòng (laptop, đồng hồ điện tử, cốc nước); hành lang ngắn bên PHẢI dẫn tới cửa phòng kho. */
  flat: {
    sky: ['#141821', '#0d1017', '#07080c'], mood: 'night',
    build(grp) {
      floor(grp, 18, 14, 2.5, floorTex(18, 14, { base: '#665246', line: '#55443a' }));
      wall(grp, 18, 6.2, [0, 3.1, -4.1], 0, wallTex(18, 6.2, { base: '#6c7686', stripes: '#66708a', band: '#4f5767', stains: 2, seed: 41 }));
      wall(grp, 14, 6.2, [-9, 3.1, 2.9], Math.PI / 2, wallTex(14, 6.2, { base: '#677183', band: '#4d5565', seed: 42 }));
      wall(grp, 14, 6.2, [9, 3.1, 2.9], -Math.PI / 2, wallTex(14, 6.2, { base: '#677183', band: '#4d5565', stains: 3, seed: 43 }));
      // vách ngăn hành lang bên phải (tạo cảm giác hành lang ngắn dẫn tới kho)
      wall(grp, 3.2, 6.2, [3.0, 3.1, -2.5], -Math.PI / 2, wallTex(3.2, 6.2, { base: '#646e80', band: '#4b5363', seed: 44 }));
      const front = PROPS.door({ chain: true, color: '#6e4a36', gapColor: '#cfe0ff' }); front.position.set(-5.2, 0, -3.95); grp.add(front);
      const storage = PROPS.door({ peephole: false, color: '#857565', frame: '#5b4f44', gapColor: '#8fa8d0' }); storage.position.set(6.2, 0, -3.95); grp.add(storage);
      const shoe = PROPS.shoecab(); shoe.position.set(-7.4, 0, -3.5); grp.add(shoe);
      const desk = PROPS.desk({ laptop: true, color: '#a98563' }); desk.position.set(0.4, 0, -3.1); grp.add(desk);
      const clock = PROPS.clock(); clock.position.set(-0.35, 1.01, -3.3); clock.rotation.y = 0.25; grp.add(clock);
      const cup = PROPS.cup(); cup.position.set(-0.05, 1.01, -2.85); grp.add(cup);
      const chair = PROPS.chair({ color: '#7a5a48' }); chair.position.set(0.4, 0, -1.9); chair.rotation.y = Math.PI; grp.add(chair);
      const sofa = PROPS.sofa({ color: '#5d6a58' }); sofa.position.set(-7.6, 0, 1.4); sofa.rotation.y = Math.PI / 2; grp.add(sofa);
      const lamp = PROPS.floorlamp(); lamp.position.set(-2.6, 0, -3.4); grp.add(lamp);
      window3d(grp, [-1.6, 3.4, -4.1], 0, { w: 2.0, view: 'city', curtain: '#55606e' });
      const fr = PROPS.frame({ w: 0.9, h: 1.1, inner: '#d8cfc0' }); fr.position.set(2.0, 3.5, -3.95); grp.add(fr);
      // ống kỹ thuật: chạy ngang sát trần từ phòng kho (phải) qua tới cửa chính (trái), rồi thẳng xuống cạnh khung cửa
      const pipeM = toon('#8d9098', { shade: [0.78, 0.8, 0.86] });
      part(G.capsule(0.09, 12.6), pipeM, grp, { pos: [0.6, 5.55, -3.85], rot: [0, 0, Math.PI / 2] });
      part(G.capsule(0.09, 5.3), pipeM, grp, { pos: [-6.4, 2.95, -3.85] });
      for (const x of [-4, -1, 2, 5]) part(G.box(0.08, 0.22, 0.22, 0.02), toon('#5d6068'), grp, { pos: [x, 5.55, -3.85], outline: false });
      return { doors: { front, storage }, lights: [
        L('lamp', [-2.6, 2.8, -2.8], '#ffc98a', 7, 0.9, false, glowOf(lamp)),
        L('laptop', [0.4, 1.6, -2.4], '#8fb0ff', 4, 1.0, true, glowOf(desk)),
        L('clock', [-0.35, 1.3, -2.9], '#7fd6ff', 1.6, 0.8, true, glowOf(clock)),
        L('window', [-1.6, 3.4, -3.2], '#6f86c9', 5, 0.5, true),
        L('hall', [6.2, 4.6, -2.2], '#dfe6ff', 4.5, 0.6, false),
        L('ceiling', [0, 5.6, 0.5], '#fff1d6', 11, 1.1, false)
      ] };
    }
  },
  /** Phòng kho (bên trong): thùng giấy, ghế gấp, điện thoại cũ nằm trên thùng. Ánh sáng chủ yếu từ màn hình điện thoại cũ. */
  storage: {
    sky: ['#0e1016', '#0a0b10', '#050608'], mood: 'dark',
    build(grp) {
      floor(grp, 10, 10, 1.5, floorTex(10, 10, { base: '#5e5048', line: '#4d4139' }));
      const wt = s => wallTex(10, 5.2, { base: '#6f6a62', band: '#57524b', stains: 6, seed: s });
      wall(grp, 10, 5.2, [0, 2.6, -3.6], 0, wt(51));
      wall(grp, 10, 5.2, [-4.6, 2.6, 1.4], Math.PI / 2, wt(52));
      wall(grp, 10, 5.2, [4.6, 2.6, 1.4], -Math.PI / 2, wt(53));
      const b1 = PROPS.boxes({ n: 2 }); b1.position.set(0.6, 0, -2.6); grp.add(b1);
      const b2 = PROPS.boxes({ n: 3, color: '#b88f5c' }); b2.position.set(-2.8, 0, -2.8); grp.add(b2);
      const b3 = PROPS.boxes({ n: 1, color: '#c9a070' }); b3.position.set(3.0, 0, -2.4); grp.add(b3);
      const phone = PROPS.oldphone(); phone.position.set(0.6, b1.userData.top, -2.6); phone.rotation.y = 0.3; grp.add(phone);
      const chair = PROPS.chair({ color: '#7d7f86' }); chair.position.set(2.6, 0, -0.8); chair.rotation.y = -0.6; grp.add(chair);
      const fr = PROPS.frame({ w: 0.8, h: 1.0, inner: '#cfc4b0' }); fr.position.set(-2.8, 2.3, -2.4); fr.rotation.set(-0.5, 0.1, 0); grp.add(fr);
      const pipeM = toon('#8d9098', { shade: [0.78, 0.8, 0.86] }); // ống kỹ thuật chạy dọc tường sau, ra phía cửa
      part(G.capsule(0.1, 4.6), pipeM, grp, { pos: [1.9, 2.4, -3.45] });
      part(G.capsule(0.1, 8.4), pipeM, grp, { pos: [-2.3, 4.75, -3.45], rot: [0, 0, Math.PI / 2] });
      return { doors: {}, lights: [
        L('phone', [0.6, 2.0, -2.2], '#a9c4ff', 3.6, 1.0, false, glowOf(phone)),
        L('door', [0, 3.0, 4.5], '#cfd8ee', 7, 0.45, true),
        L('bulb', [0, 4.6, -0.8], '#ffe2b0', 7, 0.9, false)
      ] };
    }
  },
  /** Hồi tưởng: bếp nhà mẹ buổi trưa, bàn ăn có bát canh, quạt cũ */
  dining: {
    sky: ['#2a2018', '#1d1610', '#100c08'], mood: 'warm',
    build(grp) {
      floor(grp, 14, 12, 2, floorTex(14, 12, { base: '#b0704f', line: '#97603f', tiles: true }));
      const wt = s => wallTex(14, 5.6, { base: '#d9c39a', band: '#b89d72', bandH: 1.2, seed: s });
      wall(grp, 14, 5.6, [0, 2.8, -4.1], 0, wt(61));
      wall(grp, 12, 5.6, [-7, 2.8, 1.9], Math.PI / 2, wt(62));
      wall(grp, 12, 5.6, [7, 2.8, 1.9], -Math.PI / 2, wt(63));
      window3d(grp, [-2.8, 3.1, -4.1], 0, { w: 2.2, h: 1.8, view: 'day', curtain: '#c98a5a' });
      const table = PROPS.dinner(); table.position.set(0, 0, -1.6); grp.add(table);
      for (const [x, z, r] of [[-1.4, -1.6, Math.PI / 2], [1.4, -1.6, -Math.PI / 2]]) { const c = PROPS.chair({ color: '#8a5a3a' }); c.position.set(x, 0, z); c.rotation.y = r; grp.add(c); }
      const fan = PROPS.fan(); fan.position.set(3.6, 0, -3.2); fan.rotation.y = -0.5; grp.add(fan);
      const bulb = new THREE.Mesh(G.sphere(0.2, 12, 8), glowMat('#ffe0a8')); bulb.position.set(0, 4.8, -1.4); grp.add(bulb);
      return { doors: {}, lights: [
        L('bulb', [0, 4.6, -1.2], '#ffd59a', 9, 1.0, true, [bulb]),
        L('window', [-2.8, 3.1, -3.2], '#fff0c8', 6, 0.8, true)
      ] };
    }
  },
  /** Hồi tưởng: xe buýt đêm mưa. Ghế quay về phía máy quay, cửa kính mưa phía sau. */
  bus: {
    sky: ['#0b0e18', '#080a12', '#040508'], mood: 'night',
    build(grp) {
      floor(grp, 16, 8, 0.5, floorTex(16, 8, { base: '#3e434c', line: '#343840', tiles: true }));
      wall(grp, 16, 4.6, [0, 2.3, -2.6], 0, wallTex(16, 4.6, { base: '#8b9099', band: '#5e646e', bandH: 1.6, seed: 71 }));
      part(G.box(16, 0.2, 6, 0.02), toon('#9a9fa8'), grp, { pos: [0, 4.6, 0.4], outline: false });
      for (const x of [-4.8, -1.6, 1.6, 4.8]) window3d(grp, [x, 2.9, -2.6], 0, { w: 2.6, h: 1.6, view: 'rain', curtain: '#3a3f4a' });
      for (const x of [-3.2, 0, 3.2]) { const s = PROPS.busseat(); s.position.set(x, 0, -1.6); grp.add(s); }
      part(G.capsule(0.04, 15), toon('#c9ccd2'), grp, { pos: [0, 4.2, 1.2], rot: [0, 0, Math.PI / 2] });
      return { doors: {}, lights: [
        L('cabin', [0, 4.2, 0.6], '#cfe0ff', 9, 0.55, true),
        L('street', [-3, 2.8, -2.2], '#ffb070', 5, 0.35, true)
      ] };
    }
  }
};

// bối cảnh cung điện (palace.js) dùng chung các hàm dựng ở trên
Object.assign(INTERIORS, palaceSets({ wall, floor, floorTex, wallTex, window3d, L }));

// bối cảnh đời thường hiện đại (modern.js)
Object.assign(INTERIORS, modernSets({ wall, floor, floorTex, wallTex, window3d, L }));

// bối cảnh tập "Học thêm" (hocthem.js)
Object.assign(INTERIORS, hocthemSets({ wall, floor, floorTex, wallTex, window3d, L }));
