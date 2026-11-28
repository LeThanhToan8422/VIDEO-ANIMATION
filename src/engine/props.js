// Đạo cụ 3D cùng phong cách toon (có viền nét)
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, INK } from './toon.js';
import { WORLD_OBJECTS } from './objects.js';

const wood = () => toon('#b07a4f', { shade: [0.8, 0.76, 0.8] });
const woodDark = () => toon('#7d5338', { shade: [0.8, 0.76, 0.8] });
const leaf = c => toon(c || '#7fb069', { shade: [0.78, 0.82, 0.8] });

export const PROPS = {
  tree({ color } = {}) {
    const g = new THREE.Group();
    part(G.capsule(0.22, 2.0), wood(), g, { pos: [0, 1.1, 0] });
    const m = leaf(color);
    ellipsoid(m, g, [0, 2.9, 0], [1.25, 1.1, 1.2]);
    ellipsoid(m, g, [-0.75, 2.4, 0.2], [0.8, 0.7, 0.8]);
    ellipsoid(m, g, [0.8, 2.5, -0.1], [0.85, 0.75, 0.8]);
    return g;
  },
  palm() {
    const g = new THREE.Group();
    for (let i = 0; i < 5; i++) part(G.capsule(0.2 - i * 0.015, 0.55), toon('#b8895a'), g, { pos: [i * 0.08, 0.35 + i * 0.6, 0], rot: [0, 0, -0.08] });
    const m = leaf('#6aa85f');
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; ellipsoid(m, g, [0.4 + Math.cos(a) * 0.8, 3.25, Math.sin(a) * 0.8], [0.95, 0.12, 0.32], [0, -a, -0.35]); }
    return g;
  },
  bush({ color } = {}) {
    const g = new THREE.Group(), m = leaf(color || '#8cbf6e');
    ellipsoid(m, g, [0, 0.45, 0], [0.75, 0.55, 0.6]); ellipsoid(m, g, [-0.6, 0.35, 0.1], [0.5, 0.4, 0.45]); ellipsoid(m, g, [0.6, 0.35, 0], [0.5, 0.42, 0.45]);
    return g;
  },
  bench() {
    const g = new THREE.Group(), w = wood(), d = woodDark();
    part(G.box(2.4, 0.12, 0.6), w, g, { pos: [0, 0.62, 0] });
    part(G.box(2.4, 0.5, 0.1), w, g, { pos: [0, 1.0, -0.3], rot: [-0.15, 0, 0] });
    for (const x of [-1, 1]) for (const z of [-0.2, 0.2]) part(G.box(0.1, 0.6, 0.1), d, g, { pos: [x, 0.3, z] });
    return g;
  },
  lamp({ color } = {}) {
    const g = new THREE.Group();
    part(G.capsule(0.07, 3.2), toon('#4a4f5a'), g, { pos: [0, 1.7, 0] });
    ellipsoid(toon(color || '#fff2b0', { shade: [1, 0.95, 0.85] }), g, [0, 3.45, 0], [0.32, 0.4, 0.32]);
    ellipsoid(toon('#4a4f5a'), g, [0, 3.8, 0], [0.38, 0.1, 0.38]);
    return g;
  },
  table({ color } = {}) {
    const g = new THREE.Group(), w = toon(color || '#c08a5a');
    part(G.box(1.8, 0.12, 1.0), w, g, { pos: [0, 0.95, 0] });
    for (const x of [-0.75, 0.75]) for (const z of [-0.38, 0.38]) part(G.box(0.1, 0.9, 0.1), woodDark(), g, { pos: [x, 0.45, z] });
    return g;
  },
  chair({ color } = {}) {
    const g = new THREE.Group(), w = toon(color || '#c08a5a');
    part(G.box(0.7, 0.1, 0.7), w, g, { pos: [0, 0.5, 0] });
    part(G.box(0.7, 0.8, 0.1), w, g, { pos: [0, 0.95, -0.32] });
    for (const x of [-0.28, 0.28]) for (const z of [-0.28, 0.28]) part(G.box(0.08, 0.5, 0.08), woodDark(), g, { pos: [x, 0.25, z] });
    return g;
  },
  plant() {
    const g = new THREE.Group();
    part(G.lathe([[0, 0], [0.3, 0], [0.38, 0.5], [0.4, 0.55], [0, 0.55]]), toon('#d9764a'), g);
    const m = leaf('#6aa85f');
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; ellipsoid(m, g, [Math.cos(a) * 0.25, 0.95, Math.sin(a) * 0.25], [0.14, 0.45, 0.08], [Math.sin(a) * 0.5, -a, Math.cos(a) * 0.5]); }
    return g;
  },
  sofa({ color } = {}) {
    const g = new THREE.Group(), m = toon(color || '#d9765f');
    part(G.box(2.6, 0.45, 1.0, 0.15), m, g, { pos: [0, 0.45, 0] });
    part(G.box(2.6, 0.9, 0.3, 0.14), m, g, { pos: [0, 0.85, -0.38] });
    for (const x of [-1.25, 1.25]) part(G.box(0.3, 0.7, 1.0, 0.13), m, g, { pos: [x, 0.62, 0] });
    return g;
  },
  box({ color } = {}) { const g = new THREE.Group(); part(G.box(0.9, 0.7, 0.7, 0.05), toon(color || '#d6a96b'), g, { pos: [0, 0.35, 0] }); return g; },
  /** Bảng có chữ: board.userData.setText('...') */
  board({ w = 5, h = 2.2, style = 'chalk' } = {}) {
    const g = new THREE.Group();
    const frameC = style === 'chalk' ? '#8a5a3a' : '#c9ccd2';
    part(G.box(w + 0.25, h + 0.25, 0.15, 0.06), toon(frameC), g, { pos: [0, 0, 0] });
    const cv = document.createElement('canvas'); cv.width = 1600; cv.height = Math.round(1600 * h / w);
    const ctx = cv.getContext('2d'), tex = canvasTex(cv);
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flatMat(tex));
    plane.position.z = 0.08; g.add(plane);
    let cur = null;
    g.userData.setText = text => {
      if (text === cur) return; cur = text;
      ctx.fillStyle = style === 'chalk' ? '#2f4a3c' : '#fbfbf7'; ctx.fillRect(0, 0, cv.width, cv.height);
      if (style === 'chalk') { ctx.fillStyle = 'rgba(255,255,255,.04)'; for (let i = 0; i < 40; i++) ctx.fillRect(Math.random() * cv.width, Math.random() * cv.height, 200, 3); }
      const lines = (text || '').split('\\n').flatMap(s => s.split('\n'));
      const fs = Math.min(cv.height / (lines.length + 1) * 0.8, 120);
      ctx.font = `700 ${fs}px "Segoe Print","Comic Sans MS","Segoe UI",sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = style === 'chalk' ? '#f4f1e8' : '#2a3b5a';
      lines.forEach((l, i) => ctx.fillText(l, cv.width / 2, cv.height / 2 + (i - (lines.length - 1) / 2) * fs * 1.25));
      tex.needsUpdate = true;
    };
    g.userData.setText('');
    return g;
  },
  sign({ text = '', color = '#e6b84f' } = {}) {
    const g = new THREE.Group();
    part(G.capsule(0.06, 1.6), woodDark(), g, { pos: [0, 0.85, 0] });
    const b = PROPS.board({ w: 1.6, h: 0.8, style: 'white' }); b.position.y = 1.9; g.add(b); b.userData.setText(text);
    g.userData.setText = b.userData.setText;
    return g;
  },

  // ===================== ĐẠO CỤ KINH DỊ / NỘI THẤT =====================
  /**
   * Cánh cửa. Mặt trước hướng +z. door.userData.update({ open, shake, handle, gap, feet, time })
   *  open 0..1 (mở vào phía +z), shake = độ rung khi bị gõ, handle = góc tay nắm, gap = ánh sáng khe dưới cửa, feet = bóng chân che khe
   */
  door({ w = 1.75, h = 3.6, color = '#7a5a48', frame = '#5a4034', plate = null, peephole = true, chain = false, gapColor = '#ffe2a8' } = {}) {
    const g = new THREE.Group(), fm = toon(frame, { shade: [0.78, 0.74, 0.78] }), lm = toon(color, { shade: [0.8, 0.76, 0.8] });
    part(G.box(0.18, h + 0.18, 0.3, 0.03), fm, g, { pos: [-w / 2 - 0.09, (h + 0.18) / 2, 0] });
    part(G.box(0.18, h + 0.18, 0.3, 0.03), fm, g, { pos: [w / 2 + 0.09, (h + 0.18) / 2, 0] });
    part(G.box(w + 0.36, 0.18, 0.3, 0.03), fm, g, { pos: [0, h + 0.09, 0] });
    const pivot = new THREE.Group(); pivot.position.set(-w / 2, 0, 0); g.add(pivot);
    const leaf = new THREE.Group(); pivot.add(leaf);
    part(G.box(w, h, 0.12, 0.03), lm, leaf, { pos: [w / 2, h / 2 + 0.02, 0] });
    // ô trang trí
    for (const [y, hh] of [[h * 0.68, h * 0.38], [h * 0.25, h * 0.32]]) part(G.box(w * 0.66, hh, 0.04, 0.02), toon(shade(color, 0.9)), leaf, { pos: [w / 2, y, 0.07] });
    const handleG = new THREE.Group(); handleG.position.set(w * 0.86, h * 0.45, 0); leaf.add(handleG);
    for (const s of [1, -1]) { part(G.sphere(0.08, 16, 12), toon('#c9a95a'), handleG, { pos: [0, 0, s * 0.12] }); part(G.capsule(0.03, 0.14), toon('#c9a95a'), handleG, { pos: [-0.08, 0, s * 0.15], rot: [0, 0, Math.PI / 2] }); }
    if (peephole) for (const s of [1, -1]) { const p = part(G.sphere(0.05, 12, 8), toon('#1d1714'), leaf, { pos: [w / 2, h * 0.74, s * 0.065], scale: [1, 1, 0.4], outline: false }); }
    if (chain) for (let i = 0; i < 5; i++) part(G.torus(0.035, 0.012, 6, 12), toon('#b0b4ba'), leaf, { pos: [w * 0.92 - i * 0.07, h * 0.62 - Math.sin(i / 4 * Math.PI) * 0.12, 0.09], rot: [0, i % 2 ? Math.PI / 2 : 0, 0], outline: false });
    if (plate) { const b = PROPS.board({ w: 0.6, h: 0.26, style: 'white' }); b.scale.setScalar(1); b.position.set(w / 2, h * 0.86, 0.08); leaf.add(b); b.userData.setText(plate); }
    // ánh sáng khe dưới cửa
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 16; const cx = cv.getContext('2d'), tex = canvasTex(cv);
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.07), flatMat(tex, { transparent: true, glow: true }));
    strip.position.set(0, 0.035, 0.09); strip.visible = false; g.add(strip);
    let key = '';
    g.userData.update = ({ open = 0, shake = 0, handle = 0, gap = 0, feet = 0, time = 0 }) => {
      pivot.rotation.y = -open * 1.45;
      leaf.position.z = shake * 0.06; leaf.rotation.x = shake * 0.004;
      handleG.rotation.z = handle;
      strip.visible = gap > 0.01;
      if (!strip.visible) return;
      const k = `${gap.toFixed(2)},${feet.toFixed(2)},${feet > 0 ? Math.floor(time * 6) : 0}`;
      if (k === key) return; key = k;
      cx.clearRect(0, 0, 256, 16); cx.globalAlpha = gap; cx.fillStyle = gapColor; cx.fillRect(0, 0, 256, 16);
      if (feet > 0) { cx.globalAlpha = feet; cx.fillStyle = '#05040a'; const sw = Math.sin(time * 1.3) * 6;
        cx.fillRect(78 + sw, 0, 34, 16); cx.fillRect(144 + sw * 0.7, 0, 34, 16); }
      tex.needsUpdate = true;
    };
    g.userData.size = { w, h };
    return g;
  },
  bed({ w = 2.6, len = 4.0, color = '#e9e4f0', blanket = '#6f7fa6', frame = '#6b4b3a' } = {}) {
    // đầu giường ở -z, chân giường ở +z; mặt nệm cao 0.6
    const g = new THREE.Group(), fm = toon(frame);
    part(G.box(w + 0.2, 0.35, len + 0.2, 0.05), fm, g, { pos: [0, 0.22, 0] });
    part(G.box(w, 0.25, len, 0.1), toon(color), g, { pos: [0, 0.5, 0] });
    part(G.box(w + 0.2, 1.6, 0.18, 0.06), fm, g, { pos: [0, 0.8, -len / 2 - 0.1] });
    part(G.box(w * 0.7, 0.28, 0.7, 0.13), toon('#fbf8f2'), g, { pos: [0, 0.72, -len / 2 + 0.5] });
    part(G.box(w + 0.05, 0.16, len * 0.55, 0.07), toon(blanket), g, { pos: [0, 0.66, len * 0.2] });
    return g;
  },
  wardrobe({ color = '#8a6a52' } = {}) {
    const g = new THREE.Group(), m = toon(color);
    part(G.box(2.4, 4.4, 1.0, 0.05), m, g, { pos: [0, 2.2, 0] });
    for (const x of [-0.6, 0.6]) part(G.box(1.1, 4.1, 0.05, 0.03), toon(shade(color, 0.92)), g, { pos: [x, 2.2, 0.52] });
    for (const x of [-0.1, 0.1]) part(G.sphere(0.06, 12, 8), toon('#c9a95a'), g, { pos: [x, 2.2, 0.58] });
    return g;
  },
  nightstand({ lamp = true } = {}) {
    const g = new THREE.Group();
    part(G.box(0.9, 0.85, 0.8, 0.05), toon('#8a6a52'), g, { pos: [0, 0.43, 0] });
    if (lamp) {
      part(G.capsule(0.05, 0.4), toon('#5a4a40'), g, { pos: [0, 1.15, 0] });
      const shadeM = part(G.lathe([[0.18, 0], [0.34, 0], [0.33, 0.04], [0.2, 0.42], [0.18, 0.42]]), toon('#f2dcae'), g, { pos: [0, 1.3, 0] });
      const bulb = new THREE.Mesh(G.sphere(0.12, 12, 8), glowMat('#fff2c8')); bulb.position.set(0, 1.42, 0); g.add(bulb);
      g.userData.glow = [bulb];
    }
    return g;
  },
  desk({ color, laptop = false } = {}) {
    const g = PROPS.table({ color: color || '#d8b48a' });
    if (laptop) {
      part(G.box(0.95, 0.05, 0.65, 0.02), toon('#3a3f4a'), g, { pos: [0, 1.04, 0.05] });
      const sc = new THREE.Group(); sc.position.set(0, 1.04, -0.27); sc.rotation.x = -0.25; g.add(sc);
      part(G.box(0.95, 0.62, 0.04, 0.02), toon('#3a3f4a'), sc, { pos: [0, 0.31, 0] });
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 0.52), glowMat('#cfe2ff')); scr.position.set(0, 0.31, 0.025); sc.add(scr);
      g.userData.glow = [scr];
    } else {
      part(G.box(0.9, 0.55, 0.06), toon('#3a3f4a'), g, { pos: [0, 1.4, -0.2] });
      part(G.box(0.12, 0.25, 0.12), toon('#3a3f4a'), g, { pos: [0, 1.1, -0.2] });
      part(G.box(0.8, 0.45, 0.02), toon('#9fd3f0', { shade: [0.9, 0.9, 0.95] }), g, { pos: [0, 1.4, -0.16], outline: false });
    }
    // khung ảnh nhỏ
    part(G.box(0.3, 0.38, 0.05, 0.02), toon('#c99a5b'), g, { pos: [0.65, 1.2, -0.15], rot: [-0.2, -0.4, 0] });
    return g;
  },
  floorlamp() {
    const g = new THREE.Group();
    part(G.capsule(0.05, 2.6), toon('#4a4f5a'), g, { pos: [0, 1.4, 0] });
    part(G.lathe([[0.25, 0], [0.5, 0], [0.48, 0.05], [0.28, 0.55], [0.25, 0.55]]), toon('#f2dcae'), g, { pos: [0, 2.6, 0] });
    const bulb = new THREE.Mesh(G.sphere(0.16, 12, 8), glowMat('#fff2c8')); bulb.position.set(0, 2.75, 0); g.add(bulb);
    part(G.lathe([[0, 0], [0.35, 0], [0.33, 0.06], [0, 0.08]]), toon('#4a4f5a'), g);
    g.userData.glow = [bulb];
    return g;
  },
  tubelight() { // đèn huỳnh quang trần
    const g = new THREE.Group();
    part(G.box(1.6, 0.12, 0.35, 0.04), toon('#cfd4da'), g);
    const tube = new THREE.Mesh(G.capsule(0.06, 1.3), glowMat('#eef6ff')); tube.rotation.z = Math.PI / 2; tube.position.y = -0.1; g.add(tube);
    g.userData.glow = [tube];
    return g;
  },
  cctv() {
    const g = new THREE.Group();
    part(G.box(0.12, 0.4, 0.12), toon('#d9d9dc'), g, { pos: [0, -0.2, 0] });
    part(G.capsule(0.15, 0.4), toon('#ececef'), g, { pos: [0, -0.45, 0.2], rot: [Math.PI / 2 - 0.4, 0, 0] });
    const led = new THREE.Mesh(G.sphere(0.035, 8, 6), glowMat('#ff3b30')); led.position.set(0.1, -0.38, 0.12); g.add(led);
    return g;
  },
  netbed() { // giường có màn (nhà quê), rộng cho 2 người
    const g = PROPS.bed({ w: 3.4, color: '#efe6d6', blanket: '#b4584a', frame: '#7a4f34' });
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d');
    c.fillStyle = 'rgba(255,255,255,0.18)'; c.fillRect(0, 0, 128, 128); c.strokeStyle = 'rgba(255,255,255,0.35)'; c.lineWidth = 1;
    for (let i = 0; i < 128; i += 8) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, 128); c.moveTo(0, i); c.lineTo(128, i); c.stroke(); }
    const t = canvasTex(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6);
    const m = flatMat(t, { transparent: true, side: THREE.DoubleSide });
    for (const [x, rot] of [[-1.75, Math.PI / 2], [1.75, -Math.PI / 2]]) { const p = new THREE.Mesh(new THREE.PlaneGeometry(4.0, 3.2), m); p.position.set(x, 2.2, 0); p.rotation.y = rot; g.add(p); }
    const back = new THREE.Mesh(new THREE.PlaneGeometry(3.5, 3.2), m); back.position.set(0, 2.2, -2.0); g.add(back);
    for (const x of [-1.75, 1.75]) for (const z of [-2, 2]) part(G.capsule(0.03, 3.2), toon('#7a4f34'), g, { pos: [x, 2.2, z] });
    return g;
  },
  frame({ w = 1.2, h = 0.9, inner = '#9cc58a' } = {}) {
    const g = new THREE.Group();
    part(G.box(w, h, 0.08, 0.02), toon('#a9824f'), g);
    part(G.box(w * 0.82, h * 0.78, 0.02, 0.01), toon(inner), g, { pos: [0, 0, 0.045], outline: false });
    return g;
  },

  // ===================== H01 (Oddly Human) =====================
  /** Đồng hồ điện tử để bàn, số phát sáng xanh. Đặt trên mặt bàn (cao 1.0). */
  clock({ text = '03:07', color = '#7fd6ff' } = {}) {
    const g = new THREE.Group();
    part(G.box(0.5, 0.24, 0.16, 0.04), toon('#22252c'), g, { pos: [0, 0.12, 0] });
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 96; const c = cv.getContext('2d');
    c.fillStyle = '#06080c'; c.fillRect(0, 0, 256, 96); c.fillStyle = color; c.font = 'bold 70px "Consolas",monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, 128, 52);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.16), flatMat(canvasTex(cv), { glow: true })); scr.position.set(0, 0.12, 0.082); g.add(scr); // màn hình số luôn sáng (không nằm trong glow vì là ShaderMaterial)
    return g;
  },
  /** Cốc nước thuỷ tinh */
  cup({ color = '#bfe3f2' } = {}) {
    const g = new THREE.Group();
    part(G.lathe([[0, 0], [0.08, 0], [0.095, 0.24], [0.09, 0.24], [0.075, 0.02], [0, 0.02]]), toon(color, { shade: [0.9, 0.9, 0.95] }), g);
    return g;
  },
  /** Tủ giày thấp cạnh cửa chính */
  shoecab({ color = '#8a6a52' } = {}) {
    const g = new THREE.Group();
    part(G.box(1.5, 1.1, 0.6, 0.04), toon(color), g, { pos: [0, 0.55, 0] });
    for (const x of [-0.37, 0.37]) part(G.box(0.68, 0.95, 0.04, 0.02), toon(shade(color, 0.9)), g, { pos: [x, 0.55, 0.31] });
    part(G.box(0.36, 0.14, 0.24, 0.05), toon('#d9d4cc'), g, { pos: [-0.3, 1.17, 0] }); // dép trên nóc
    return g;
  },
  /** Túi rác đen cuối hành lang */
  trashbag() {
    const g = new THREE.Group();
    ellipsoid(toon('#22242a', { shade: [0.75, 0.8, 0.85] }), g, [0, 0.45, 0], [0.42, 0.48, 0.38]);
    part(G.capsule(0.06, 0.12), toon('#22242a'), g, { pos: [0, 0.98, 0] });
    return g;
  },
  /** Chồng thùng giấy */
  boxes({ n = 3, color = '#c49a62' } = {}) {
    const g = new THREE.Group();
    const dims = [[1.1, 0.8, 0.9], [0.9, 0.7, 0.8], [0.8, 0.55, 0.7], [0.7, 0.5, 0.6]];
    let y = 0;
    for (let i = 0; i < n; i++) { const [w, h, d] = dims[i % 4]; part(G.box(w, h, d, 0.03), toon(shade(color, 1 - i * 0.05)), g, { pos: [(i % 2 ? 0.08 : -0.05), y + h / 2, 0], rot: [0, (i % 2 ? 0.12 : -0.08), 0] });
      part(G.box(w * 0.98, 0.05, 0.12, 0.01), toon('#a88f6a'), g, { pos: [(i % 2 ? 0.08 : -0.05), y + h, 0], rot: [0, (i % 2 ? 0.12 : -0.08), 0], outline: false }); y += h; }
    g.userData.top = y;
    return g;
  },
  /** Điện thoại cũ đặt nằm trên thùng giấy; màn hình phát sáng (bật/tắt bằng light) */
  oldphone() {
    const g = new THREE.Group();
    part(G.box(0.3, 0.04, 0.56, 0.03), toon('#2c2f36'), g, { pos: [0, 0.02, 0] });
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 0.46), glowMat('#bcd6ff')); scr.rotation.x = -Math.PI / 2; scr.position.set(0, 0.045, 0); g.add(scr);
    g.userData.glow = [scr];
    return g;
  },
  /** Bàn ăn gỗ thấp kiểu Việt có bát canh và đũa */
  dinner({ color = '#9a6a45' } = {}) {
    const g = PROPS.table({ color });
    part(G.lathe([[0, 0], [0.12, 0], [0.24, 0.16], [0.22, 0.17], [0, 0.04]]), toon('#f1ece2'), g, { pos: [0, 1.0, 0] });
    part(G.lathe([[0, 0], [0.2, 0], [0.2, 0.01], [0, 0.01]]), toon('#d99a4a'), g, { pos: [0, 1.14, 0], outline: false });
    for (const x of [0.5, 0.56]) part(G.capsule(0.012, 0.6), toon('#c9a26a'), g, { pos: [x, 1.03, 0.1], rot: [Math.PI / 2, 0, 0.1], outline: false });
    for (const x of [-0.6, 0.6]) part(G.lathe([[0, 0], [0.08, 0], [0.16, 0.11], [0.14, 0.12], [0, 0.03]]), toon('#f1ece2'), g, { pos: [x, 1.0, 0.35] });
    return g;
  },
  /** Quạt đứng cũ */
  fan() {
    const g = new THREE.Group();
    part(G.capsule(0.04, 1.9), toon('#d8d2c4'), g, { pos: [0, 1.0, 0] });
    part(G.lathe([[0, 0], [0.4, 0], [0.38, 0.06], [0, 0.08]]), toon('#d8d2c4'), g);
    const head = new THREE.Group(); head.position.set(0, 2.05, 0.1); g.add(head);
    part(G.torus(0.42, 0.03, 8, 32), toon('#bfc6cc'), head, { outline: false });
    part(G.sphere(0.12, 12, 8), toon('#8fb7c9'), head, { pos: [0, 0, 0.02] });
    return g;
  },
  /** Ghế xe buýt (đôi) */
  busseat({ color = '#3c5a78' } = {}) {
    const g = new THREE.Group(), m = toon(color);
    part(G.box(1.9, 0.25, 0.9, 0.08), m, g, { pos: [0, 0.95, 0] });
    part(G.box(1.9, 1.3, 0.2, 0.08), m, g, { pos: [0, 1.65, -0.45], rot: [-0.12, 0, 0] });
    part(G.box(1.7, 0.85, 0.7, 0.04), toon('#4a4f5a'), g, { pos: [0, 0.42, 0] });
    return g;
  }
};

function shade(hex, k) { const c = new THREE.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); }

Object.assign(PROPS, WORLD_OBJECTS); // xe máy, xe đạp, ô tô, xe buýt, đôi dép… (kích thước thật)
