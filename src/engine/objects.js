// ĐỒ DÙNG HÀNG NGÀY + PHƯƠNG TIỆN theo KÍCH THƯỚC THẬT.
// Quy ước tỷ lệ của kênh: 1 đơn vị ≈ 1 m. Người lớn (cục bột height=1) cao 1.58 đv ≈ 1.65 m.
// Kích thước thật của đồ vật (m) ghi ở từng món; phần cầm tay có tay cục bột hơi to nên nắm lệch nhẹ.
//  - HAND_OBJECTS  → gộp vào ITEMS (handitems.js):  `> bo hold dep b`
//  - WORLD_OBJECTS → gộp vào PROPS (props.js):      `> prop xemay at 2 -1 rot 0`
import * as THREE from 'three';
import { toon, part, ellipsoid, G, glowMat } from './toon.js';

const M = (c, s, fx) => toon(c, { shade: s || [0.78, 0.8, 0.9], fx });
const FINE_FX = [0.1, 0.12, 0.05];
const stick = (g, len, r, mat, z0) => part(G.capsule(r, len), mat, g, { pos: [0, 0, z0 - len / 2], rot: [Math.PI / 2, 0, 0] }); // cán dọc -Z từ z0

// ===================== CẦM TAY (khung nắm: cán chạy theo trục Z, đầu làm việc ở -Z) =====================
export const HAND_OBJECTS = {
  // dép lê (xỏ ngón) — dài ~26 cm. Cầm ở gót, mũi hướng -Z
  dep() {
    const g = new THREE.Group(), sole = M('#f3efe6'), top = M('#4aa3df', null, FINE_FX), strap = M('#e2474f');
    part(G.sphere(1, 28, 16), sole, g, { pos: [0, -0.006, -0.1], scale: [0.058, 0.016, 0.135] });
    part(G.sphere(1, 28, 16), top, g, { pos: [0, 0.008, -0.1], scale: [0.052, 0.011, 0.128] });
    part(new THREE.TorusGeometry(0.044, 0.012, 8, 20, Math.PI), strap, g, { pos: [0, 0.01, -0.16], scale: [1, 0.8, 1] });
    return g;
  },
  // roi mây — dài ~90 cm, mảnh, quấn băng chỗ cầm
  roi() {
    const g = new THREE.Group();
    stick(g, 0.92, 0.0085, M('#9a6a38', null, FINE_FX), 0.08);
    stick(g, 0.12, 0.014, M('#c8443b'), 0.08);
    part(G.sphere(1, 10, 8), M('#7a5028'), g, { pos: [0, 0, -0.85], scale: [0.011, 0.011, 0.016], outline: false });
    return g;
  },
  // thước kẻ nhựa — dài 30 cm, rộng 3.5 cm, có vạch chia
  thuoc() {
    const g = new THREE.Group();
    part(G.box(0.038, 0.005, 0.3, 0.0015), M('#f2c744', null, [0.14, 0.1, 0.04]), g, { pos: [0, 0, -0.12] });
    const tick = M('#2b2b30', [1, 1, 1]);
    for (let i = 0; i <= 15; i++) part(G.box(i % 5 === 0 ? 0.016 : 0.009, 0.0058, 0.0016, 0.0004), tick, g, { pos: [-0.0155 + (i % 5 === 0 ? 0.0035 : 0), 0, -0.255 + i * 0.0195], outline: false });
    return g;
  },
  // dao bếp — dài ~22 cm (lưỡi 14 cm). Cầm ở cán, mũi -Z
  dao() {
    const g = new THREE.Group();
    stick(g, 0.11, 0.0155, M('#3a2a22'), 0.06);
    part(G.box(0.014, 0.038, 0.01, 0.003), M('#9aa3ae'), g, { pos: [0, -0.005, -0.055], outline: false });
    const sh = new THREE.Shape(); sh.moveTo(0, 0.026); sh.lineTo(0.15, 0.022); sh.quadraticCurveTo(0.2, 0.0, 0.205, -0.024); sh.lineTo(0, -0.026); sh.closePath();
    const blade = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.005, bevelEnabled: true, bevelSize: 0.0012, bevelThickness: 0.0012, bevelSegments: 1 }), M('#d6dce6', [0.7, 0.74, 0.86], [0.3, 0.12, 0]));
    blade.rotation.y = Math.PI / 2; blade.position.set(-0.0025, -0.002, -0.06); g.add(blade);
    return g;
  },
  // chén uống trà — ⌀7 cm, cao 6 cm, có quai (đặt ngang theo thân người)
  chen() {
    const g = new THREE.Group(), m = M('#f8f6ef', [0.84, 0.84, 0.92]);
    part(G.lathe([[0.001, -0.03], [0.022, -0.03], [0.034, -0.012], [0.04, 0.025], [0.039, 0.03]]), m, g, { pos: [0, 0.02, 0.06] });
    part(new THREE.TorusGeometry(0.016, 0.0055, 8, 16, Math.PI * 1.25), m, g, { pos: [0.046, 0.025, 0.06], rot: [0, 0, -Math.PI * 0.62] });
    part(G.sphere(1, 18, 8), M('#8a5a2b'), g, { pos: [0, 0.047, 0.06], scale: [0.034, 0.003, 0.034], outline: false }); // mặt trà
    return g;
  },
  // bát cơm — ⌀12 cm, cao 6 cm, có chân đế + cơm đầy
  batcom() {
    const g = new THREE.Group();
    part(G.lathe([[0.001, -0.03], [0.026, -0.03], [0.034, -0.026], [0.05, 0.0], [0.063, 0.04], [0.066, 0.055]]), M('#ffffff', [0.84, 0.84, 0.92]), g, { pos: [0, 0.02, 0.06] });
    part(G.torus(0.028, 0.005, 8, 18), M('#3d8fd1'), g, { pos: [0, -0.008, 0.06], rot: [Math.PI / 2, 0, 0], outline: false });
    ellipsoid(M('#fffdf4', [0.9, 0.9, 0.95]), g, [0, 0.082, 0.06], [0.062, 0.032, 0.062]);
    return g;
  },
  // đĩa tròn — ⌀22 cm
  dia() {
    const g = new THREE.Group();
    part(G.lathe([[0.001, -0.007], [0.075, -0.007], [0.108, 0.007], [0.113, 0.011]]), M('#fbfbf6', [0.86, 0.86, 0.93]), g, { pos: [0, 0.02, 0.06] });
    part(G.torus(0.09, 0.0035, 6, 30), M('#4aa3df'), g, { pos: [0, 0.03, 0.06], rot: [Math.PI / 2, 0, 0], outline: false });
    return g;
  },
  // thìa — dài 15 cm
  thia() {
    const g = new THREE.Group(), sm = M('#c9ced6', [0.75, 0.78, 0.88], [0.25, 0.1, 0]);
    stick(g, 0.1, 0.006, sm, 0.05);
    part(G.sphere(1, 16, 10), sm, g, { pos: [0, 0, -0.1], scale: [0.019, 0.008, 0.028] });
    return g;
  }
};
// Bàn tay cục bột to gấp ~2 lần tay thật và che mất đồ nhỏ → đồ CẦM TAY phóng ×HAND_K cho nhìn rõ (đồ đặt trên sàn/phương tiện giữ đúng cỡ thật)
const HAND_K = 1.5;
for (const k of Object.keys(HAND_OBJECTS)) { const f = HAND_OBJECTS[k]; HAND_OBJECTS[k] = () => { const g = f(); g.scale.setScalar(HAND_K); return g; }; }
// xoay trong nắm tay + đồ vật giữ ngang theo thân người
export const OBJ_MOUNT = { dep: [1.25, 0, 0], roi: [-1.35, 0, 0], thuoc: [1.3, 0, 0], dao: [-1.0, 0, 0], thia: [-1.2, 0, 0] };
export const OBJ_UPRIGHT = { chen: [0, 0, 0], batcom: [0, 0, 0], dia: [0, 0, 0] };

// ===================== PHƯƠNG TIỆN + ĐỒ SÀN (trục dài = X, đầu xe = +X, gốc dưới đất giữa xe) =====================
const wheel = (g, x, z, R, tube, tireC = '#2b2b30', rimC = '#c9ced6') => {
  const w = new THREE.Group(); w.position.set(x, R, z); g.add(w);
  part(G.torus(R - tube, tube, 12, 28), M(tireC, [0.7, 0.7, 0.8]), w);
  part(G.sphere(1, 20, 12), M(rimC, [0.8, 0.82, 0.9], [0.2, 0.1, 0]), w, { scale: [R - tube * 1.1, R - tube * 1.1, tube * 0.7], outline: false });
  part(G.sphere(1, 12, 8), M('#555a63'), w, { scale: [R * 0.22, R * 0.22, tube * 0.9], outline: false });
  return w;
};
const lamp = (g, p, r, c = '#fff6c4') => part(G.sphere(1, 16, 12), glowMat(c), g, { pos: p, scale: [r, r, r * 0.8] });


// ---- nhà cho thuê (cỡ thật: rộng 3 m, sâu 2.6 m, cao tường 2.3 m + mái) — mặt trước hướng +Z, cửa giữa
function patternTex(draw) { const c = document.createElement('canvas'); c.width = c.height = 256; draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
function houseBase({ wall, roof, roofColor, door = '#7a4a2b', w = 3.0, d = 2.6, h = 2.3 }) {
  const g = new THREE.Group();
  part(G.box(w, h, d, 0.06), wall, g, { pos: [0, h / 2, 0] });
  part(G.box(0.95, 1.75, 0.08, 0.04), M(door), g, { pos: [0, 0.875, d / 2 + 0.01] });                         // cửa
  part(G.sphere(1, 12, 8), M('#f4c84a', [0.9, 0.9, 0.95], [0.2, 0.1, 0]), g, { pos: [0.33, 0.9, d / 2 + 0.07], scale: [0.045, 0.045, 0.03], outline: false });
  for (const sx of [-1, 1]) { part(G.box(0.62, 0.62, 0.06, 0.03), M('#f2ead6'), g, { pos: [sx * 1.0, 1.35, d / 2 + 0.02] }); part(G.box(0.5, 0.5, 0.02, 0.02), glowMat('#b6dcef'), g, { pos: [sx * 1.0, 1.35, d / 2 + 0.06], outline: false }); }
  roof(g, w, d, h, roofColor);
  return g;
}
const hipRoof = (g, w, d, h, c) => { const m = new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w, d) / 2 + 0.35, 1.3, 4), M(c, null, [0.1, 0.12, 0.05])); m.rotation.y = Math.PI / 4; m.position.y = h + 0.65; g.add(m); };
const gableRoof = (g, w, d, h, c) => { for (const s of [-1, 1]) part(G.box(w / 2 + 0.55, 0.12, d + 0.4, 0.03), M(c, null, [0.1, 0.12, 0.05]), g, { pos: [s * (w / 4 + 0.1), h + 0.5, 0], rot: [0, 0, -s * 0.5] }); };

export const WORLD_OBJECTS = {
  // đôi dép lê trên sàn
  depdoi() {
    const g = new THREE.Group();
    for (const [z, rot] of [[-0.09, 0.12], [0.09, -0.08]]) {
      const s = new THREE.Group(); s.position.set(0, 0.013, z); s.rotation.y = Math.PI / 2 + rot; g.add(s);
      part(G.sphere(1, 28, 16), M('#f3efe6'), s, { pos: [0, 0, 0.1], scale: [0.058, 0.016, 0.135] });
      part(G.sphere(1, 28, 16), M('#4aa3df', null, FINE_FX), s, { pos: [0, 0.014, 0.1], scale: [0.052, 0.011, 0.128] });
      part(new THREE.TorusGeometry(0.044, 0.012, 8, 20, Math.PI), M('#e2474f'), s, { pos: [0, 0.018, 0.04], scale: [1, 0.8, 1] });
    }
    return g;
  },
  // xe máy số (Wave/Dream) — dài 1.9 m, cao 1.05 m, rộng 0.7 m
  xemay({ color } = {}) {
    const g = new THREE.Group(), body = M(color || '#c8343b', null, [0.18, 0.14, 0.05]), dark = M('#2b2b30'), grey = M('#9aa3ae', null, [0.2, 0.1, 0]);
    wheel(g, 0.65, 0, 0.27, 0.07); wheel(g, -0.62, 0, 0.27, 0.07);
    part(G.box(0.95, 0.22, 0.26, 0.09), body, g, { pos: [-0.1, 0.5, 0] });                       // thân dưới
    part(G.box(0.42, 0.52, 0.26, 0.08), body, g, { pos: [0.33, 0.66, 0], rot: [0, 0, -0.35] });  // tấm chắn chân phía trước
    part(G.box(0.62, 0.1, 0.28, 0.045), dark, g, { pos: [-0.2, 0.72, 0] });                      // yên xe
    part(G.box(0.34, 0.07, 0.3, 0.03), grey, g, { pos: [-0.62, 0.75, 0] });                      // baga sau
    part(G.box(0.2, 0.1, 0.3, 0.04), body, g, { pos: [-0.68, 0.58, 0], rot: [0, 0, 0.3] });      // đuôi
    part(G.capsule(0.022, 0.5), grey, g, { pos: [0.57, 0.62, 0], rot: [0, 0, 0.36] });           // phuộc trước
    part(G.capsule(0.017, 0.54), dark, g, { pos: [0.5, 0.97, 0], rot: [Math.PI / 2, 0, 0] });    // ghi đông
    for (const s of [-1, 1]) { part(G.capsule(0.012, 0.16), dark, g, { pos: [0.44, 1.07, s * 0.24], rot: [0, 0, 0.3] }); part(G.sphere(1, 12, 8), dark, g, { pos: [0.41, 1.16, s * 0.24], scale: [0.05, 0.035, 0.012] }); } // gương
    part(G.box(0.18, 0.14, 0.2, 0.05), dark, g, { pos: [0.53, 0.9, 0] }); lamp(g, [0.64, 0.92, 0], 0.065);
    part(G.capsule(0.04, 0.58), grey, g, { pos: [-0.28, 0.27, 0.16], rot: [0, 0, Math.PI / 2 + 0.08] }); // ống xả
    part(G.box(0.28, 0.025, 0.3, 0.01), body, g, { pos: [0.7, 0.58, 0], rot: [0, 0, -0.1] });    // chắn bùn trước
    lamp(g, [-0.79, 0.62, 0], 0.035, '#ff6a5a');
    return g;
  },
  // xe đạp — dài 1.75 m, cao 1.0 m, rộng 0.55 m (bánh ⌀66 cm)
  xedap({ color } = {}) {
    const g = new THREE.Group(), fr = M(color || '#2f8f5b', null, [0.18, 0.12, 0.04]), dark = M('#2b2b30'), grey = M('#aab1bb', null, [0.2, 0.1, 0]);
    for (const x of [0.52, -0.52]) { const w = wheel(g, x, 0, 0.33, 0.022, '#26262b', '#b9bfc8');
      for (let i = 0; i < 8; i++) part(G.box(0.008, 0.6, 0.004, 0.002), grey, w, { rot: [0, 0, i * Math.PI / 8], outline: false }); }
    const bar = (a, b, r = 0.016, m = fr) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), L = A.distanceTo(B);
      const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); const e = new THREE.Euler().setFromQuaternion(q);
      part(G.capsule(r, Math.max(0.01, L - 2 * r)), m, g, { pos: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], rot: [e.x, e.y, e.z] }); };
    const BB = [0.0, 0.33, 0], SEAT = [-0.2, 0.86, 0], HEAD = [0.38, 0.8, 0], RA = [-0.52, 0.33, 0], FA = [0.52, 0.33, 0];
    bar(BB, SEAT); bar(SEAT, HEAD); bar(BB, HEAD); bar(SEAT, RA); bar(BB, RA); bar([0.4, 0.84, 0], [0.45, 0.62, 0], 0.014, grey); bar(HEAD, FA, 0.014, grey);
    part(G.capsule(0.013, 0.5), dark, g, { pos: [0.34, 0.93, 0], rot: [Math.PI / 2, 0, 0] });   // ghi đông
    for (const s of [-1, 1]) part(G.capsule(0.017, 0.1), dark, g, { pos: [0.34, 0.93, s * 0.27], rot: [Math.PI / 2, 0, 0] });
    part(G.box(0.26, 0.05, 0.14, 0.02), dark, g, { pos: [-0.2, 0.92, 0] });                     // yên
    part(G.capsule(0.012, 0.09), grey, g, { pos: [-0.2, 0.88, 0] });
    part(G.torus(0.07, 0.012, 8, 20), grey, g, { pos: [0, 0.33, 0.04], outline: false });       // đĩa
    for (const s of [-1, 1]) part(G.box(0.1, 0.02, 0.05, 0.008), dark, g, { pos: [s * 0.07, 0.33 + s * 0.07, s * 0.11] }); // bàn đạp
    part(G.box(0.2, 0.14, 0.26, 0.03), M('#c9a56f'), g, { pos: [0.58, 0.9, 0] });              // giỏ xe
    lamp(g, [0.5, 0.97, 0], 0.035);
    return g;
  },
  // ô tô con (sedan) — dài 4.4 m, cao 1.45 m, rộng 1.75 m
  oto({ color } = {}) {
    const g = new THREE.Group(), body = M(color || '#3d7fd1', null, [0.2, 0.16, 0.05]), glass = glowMat('#a9d6ee'), dark = M('#2b2b30');
    part(G.box(4.3, 0.55, 1.7, 0.22), body, g, { pos: [0, 0.6, 0] });                      // thân
    part(G.box(2.3, 0.5, 1.5, 0.22), body, g, { pos: [-0.25, 1.12, 0] });                  // cabin
    for (const s of [-1, 1]) { part(G.box(1.0, 0.32, 0.02, 0.01), glass, g, { pos: [0.15, 1.15, s * 0.76], outline: false }); part(G.box(0.8, 0.32, 0.02, 0.01), glass, g, { pos: [-0.85, 1.15, s * 0.76], outline: false }); }
    part(G.box(0.02, 0.3, 1.2, 0.01), glass, g, { pos: [0.88, 1.15, 0], rot: [0, 0, -0.5], outline: false }); // kính chắn gió
    part(G.box(0.02, 0.28, 1.2, 0.01), glass, g, { pos: [-1.38, 1.15, 0], rot: [0, 0, 0.5], outline: false });
    for (const s of [-1, 1]) { wheel(g, 1.35, s * 0.8, 0.34, 0.12, '#222226', '#b9bfc8'); wheel(g, -1.35, s * 0.8, 0.34, 0.12, '#222226', '#b9bfc8');
      lamp(g, [2.14, 0.7, s * 0.55], 0.12); lamp(g, [-2.14, 0.72, s * 0.55], 0.09, '#ff5a4a');
      part(G.box(0.12, 0.05, 0.28, 0.02), dark, g, { pos: [0.95, 1.0, s * 0.92] }); part(G.box(0.02, 0.012, 0.5, 0.005), dark, g, { pos: [0.1, 0.78, s * 0.855], outline: false }); } // gương + khe cửa
    part(G.box(0.12, 0.18, 1.6, 0.04), dark, g, { pos: [2.17, 0.42, 0] }); part(G.box(0.12, 0.18, 1.6, 0.04), dark, g, { pos: [-2.17, 0.42, 0] }); // cản
    return g;
  },
  // nhà rơm: tường rơm vàng, mái chóp rơm, trông mong manh
  nharom() {
    const tex = patternTex(c => { c.fillStyle = '#e6c05e'; c.fillRect(0, 0, 256, 256); c.strokeStyle = '#c99a2e'; c.lineWidth = 4; for (let i = 0; i < 40; i++) { const x = (i * 53) % 256, y = (i * 97) % 256; c.beginPath(); c.moveTo(x, y); c.lineTo(x + 40, y + (i % 3) - 1); c.stroke(); } });
    const wall = toon('#ffffff', { shade: [0.8, 0.8, 0.9], map: tex, fx: [0.06, 0.12, 0.08] });
    return houseBase({ wall, roof: hipRoof, roofColor: '#d9ad45', door: '#9a6a3a' });
  },
  // nhà gỗ: ván đứng nâu, mái hai mái, ống khói
  nhago() {
    const tex = patternTex(c => { c.fillStyle = '#b98550'; c.fillRect(0, 0, 256, 256); c.strokeStyle = '#7d5532'; c.lineWidth = 5; for (let x = 0; x < 256; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, 256); c.stroke(); } c.strokeStyle = 'rgba(90,60,35,.4)'; c.lineWidth = 2; for (let i = 0; i < 18; i++) { c.beginPath(); c.moveTo((i * 37) % 256, (i * 71) % 256); c.lineTo((i * 37) % 256, ((i * 71) % 256) + 40); c.stroke(); } });
    const wall = toon('#ffffff', { shade: [0.78, 0.78, 0.88], map: tex, fx: [0.06, 0.12, 0.08] });
    const g = houseBase({ wall, roof: gableRoof, roofColor: '#7a4a2b', door: '#5a3a22' });
    part(G.box(0.4, 0.9, 0.4, 0.04), M('#8a8f98'), g, { pos: [0.8, 3.1, -0.3] });
    return g;
  },
  // nhà gạch: tường gạch đỏ, mái ngói tối, ống khói gạch
  nhagach() {
    const tex = patternTex(c => { c.fillStyle = '#b8483c'; c.fillRect(0, 0, 256, 256); c.strokeStyle = '#e8d8c4'; c.lineWidth = 6; for (let y = 0; y < 256; y += 32) { c.beginPath(); c.moveTo(0, y); c.lineTo(256, y); c.stroke(); for (let x = (y / 32 % 2) * 32; x < 256; x += 64) { c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 32); c.stroke(); } } });
    const wall = toon('#ffffff', { shade: [0.78, 0.76, 0.88], map: tex, fx: [0.06, 0.12, 0.08] });
    const g = houseBase({ wall, roof: gableRoof, roofColor: '#3d3a46', door: '#35496b' });
    part(G.box(0.45, 1.0, 0.45, 0.04), toon('#ffffff', { shade: [0.78, 0.76, 0.88], map: tex }), g, { pos: [0.85, 3.2, -0.3] });
    return g;
  },
  // xe buýt — dài 10 m, cao 3 m, rộng 2.5 m
  xebuyt({ color } = {}) {
    const g = new THREE.Group(), body = M(color || '#2f9a5b', null, [0.16, 0.14, 0.05]), glass = glowMat('#b6dcef'), dark = M('#2b2b30'), white = M('#f7f4ec');
    part(G.box(9.8, 2.5, 2.4, 0.25), body, g, { pos: [0, 1.75, 0] });
    part(G.box(9.82, 0.5, 2.42, 0.1), white, g, { pos: [0, 1.0, 0] });                       // dải trắng dưới
    for (const s of [-1, 1]) { for (let i = 0; i < 7; i++) part(G.box(1.05, 0.85, 0.02, 0.03), glass, g, { pos: [-3.8 + i * 1.25, 2.2, s * 1.21], outline: false });
      part(G.box(1.0, 1.7, 0.02, 0.03), M('#e6edf2'), g, { pos: [3.7, 1.75, s * 1.21], outline: false }); }
    part(G.box(0.02, 1.0, 2.0, 0.03), glass, g, { pos: [4.92, 2.15, 0], outline: false });    // kính trước
    part(G.box(2.2, 0.2, 1.4, 0.05), dark, g, { pos: [-1.5, 3.05, 0] });                       // máy lạnh nóc
    for (const x of [3.4, -3.0, -3.9]) for (const s of [-1, 1]) wheel(g, x, s * 1.2, 0.5, 0.18, '#222226', '#b9bfc8');
    lamp(g, [4.95, 1.0, 0.8], 0.14); lamp(g, [4.95, 1.0, -0.8], 0.14); lamp(g, [-4.95, 1.0, 0.8], 0.1, '#ff5a4a'); lamp(g, [-4.95, 1.0, -0.8], 0.1, '#ff5a4a');
    part(G.box(0.8, 0.3, 0.03, 0.02), M('#ffd23f'), g, { pos: [4.86, 2.9, 0.0], outline: false }); // bảng số tuyến
    return g;
  }
};
