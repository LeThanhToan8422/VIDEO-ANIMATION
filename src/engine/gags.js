// KHUNG GAG: phông nền "phá hiện thực" + vật thể lố cho các cú chốt hài.
// Kịch bản: `> gag <tên>` bật, `> gag off` tắt. Khi gag có hideSet, bối cảnh thật bị ẩn, nhân vật đứng giữa phông gag.
//   epic   — trời đỏ sử thi + quái vật "MÔN HÓA" cơ bắp đen mắt sáng + mỏm đá (nhân vật đứng lên bằng `<vai> lift 1.05`)
//   planet — nền trắng phác hoạ thành phố + hành tinh xanh tí hon quay + mặt trời thè lưỡi + xe đạp (nhân vật `sit` đặt ở 0 0)
//   heaven — nền tối + cột sáng thiên đường + quạt trần mọc cánh, hào quang, bay lên
//   black  — nền đen trơn (cận mặt meme)
//   rays   — tia nắng toả đỏ cam (khoảnh khắc "ngầu")
import * as THREE from 'three';
import { toon, part, G, flatMat, glowMat, canvasTex, INK } from './toon.js';

function rnd(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function cv(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return canvasTex(c); }
/** Thanh tròn nối điểm a → b (để dựng khung xe, chân tay que) */
function rod(parent, a, b, r, mat, outline = true) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), len = d.length();
  const g = part(G.capsule(r, Math.max(0.001, len - 2 * r)), mat, parent, { pos: A.clone().add(B).multiplyScalar(0.5).toArray(), outline });
  g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); return g;
}
const billboard = (o, cam) => { if (cam) o.quaternion.copy(cam.quaternion); };

// ---------- phông nền 2D (vẽ thẳng lên khung hình, sau lớp 3D) ----------
function bgEpic(g, W, H, age) {
  const cx = W * 0.64, cy = H * 0.3;
  const gr = g.createRadialGradient(cx, cy, 0, cx, cy, W * 0.85);
  gr.addColorStop(0, '#fffdf8'); gr.addColorStop(0.22, '#f3e3df'); gr.addColorStop(0.5, '#b9343c'); gr.addColorStop(1, '#2a0709');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const r = rnd(7); g.save(); g.translate(cx, cy); g.rotate(age * 0.05); g.lineCap = 'round';
  for (let i = 0; i < 70; i++) { // vệt cọ xoáy
    const rad = W * (0.15 + r() * 0.75), a0 = r() * Math.PI * 2, len = 0.3 + r() * 0.6;
    g.strokeStyle = r() > 0.45 ? `rgba(120,10,18,${0.15 + r() * 0.3})` : `rgba(255,245,240,${0.1 + r() * 0.25})`;
    g.lineWidth = H * (0.01 + r() * 0.05); g.beginPath(); g.arc(0, 0, rad, a0, a0 + len); g.stroke();
  }
  g.restore();
}
function bgPlanet(g, W, H) {
  g.fillStyle = '#fdfcf8'; g.fillRect(0, 0, W, H);
  const r = rnd(11); g.strokeStyle = '#6b62a3'; g.lineWidth = H * 0.006; g.lineJoin = 'round';
  g.beginPath(); let x = -20, y0 = H * 0.66; g.moveTo(x, y0);
  while (x < W + 40) { const w = W * (0.03 + r() * 0.06), h = H * (0.08 + r() * 0.3), base = H * (0.58 + Math.abs(x / W - 0.5) * 0.25);
    g.lineTo(x, base - h); g.lineTo(x + w * (0.8 + r() * 0.3), base - h - (r() > 0.7 ? H * 0.04 : 0)); g.lineTo(x + w, base); x += w + W * 0.01 * r(); g.lineTo(x, base); }
  g.stroke();
}
function bgHeaven(g, W, H, age) {
  g.fillStyle = '#2b2a44'; g.fillRect(0, 0, W, H);
  const gl = g.createRadialGradient(W * 0.55, H * 0.4, 0, W * 0.55, H * 0.4, W * 0.6); gl.addColorStop(0, 'rgba(90,88,140,.6)'); gl.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gl; g.fillRect(0, 0, W, H);
  g.save(); g.shadowColor = '#fffbe6'; g.shadowBlur = H * 0.08;
  const beam = g.createLinearGradient(W * 0.3, 0, W * 0.8, 0); beam.addColorStop(0, 'rgba(255,255,248,.75)'); beam.addColorStop(0.5, '#ffffff'); beam.addColorStop(1, 'rgba(255,255,240,.8)');
  g.fillStyle = beam; g.beginPath(); g.moveTo(W * 0.56, -10); g.lineTo(W * 0.9, -10); g.lineTo(W * 0.66, H + 10); g.lineTo(W * 0.25, H + 10); g.closePath(); g.fill(); g.restore();
  const r = rnd(3); g.fillStyle = '#fff6c8';
  for (let i = 0; i < 26; i++) { const x = W * (0.35 + r() * 0.45), y = H * r(), s = H * 0.006 * (1 + Math.sin(age * 5 + i * 1.7)); g.beginPath(); g.arc(x, (y - age * H * 0.05) % H + (y - age * H * 0.05 < 0 ? H : 0), Math.max(0, s), 0, 7); g.fill(); }
}
function bgRays(g, W, H, age) {
  const cx = W / 2, cy = H * 0.45; g.fillStyle = '#ff7a2f'; g.fillRect(0, 0, W, H);
  g.save(); g.translate(cx, cy); g.rotate(age * 0.4); g.fillStyle = '#ffc93c';
  for (let i = 0; i < 18; i++) { g.rotate(Math.PI * 2 / 18); g.beginPath(); g.moveTo(0, 0); g.lineTo(W, -W * 0.09); g.lineTo(W, W * 0.09); g.closePath(); if (i % 2) g.fill(); }
  g.restore(); const v = g.createRadialGradient(cx, cy, H * 0.2, cx, cy, W * 0.7); v.addColorStop(0, 'rgba(255,240,200,.5)'); v.addColorStop(1, 'rgba(120,20,0,.35)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
}


function bgSpace(g, W, H, age) {
  const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#0b0820'); gr.addColorStop(0.6, '#24124a'); gr.addColorStop(1, '#3a1450'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const r = rnd(9);
  for (let i = 0; i < 180; i++) { const x = (r() * W - age * 12 * (1 + r())) % W, y = r() * H, s = H * 0.0025 * (0.5 + r()) * (0.6 + 0.4 * Math.sin(age * 3 + i));
    g.fillStyle = '#fff'; g.beginPath(); g.arc(x < 0 ? x + W : x, y, s, 0, 7); g.fill(); }
  // hành tinh có vành + trái đất nhỏ
  g.save(); g.translate(W * 0.8, H * 0.28); g.rotate(-0.35); g.fillStyle = '#e9a84f'; g.strokeStyle = '#1a1030'; g.lineWidth = H * 0.008;
  g.beginPath(); g.arc(0, 0, H * 0.11, 0, 7); g.fill(); g.stroke();
  g.strokeStyle = '#f6d7a0'; g.lineWidth = H * 0.014; g.beginPath(); g.ellipse(0, 0, H * 0.2, H * 0.045, 0, 0, 7); g.stroke(); g.restore();
  g.fillStyle = '#4fa3e0'; g.beginPath(); g.arc(W * 0.12, H * 0.78, H * 0.06, 0, 7); g.fill(); g.fillStyle = '#6fc26a'; g.beginPath(); g.arc(W * 0.11, H * 0.77, H * 0.03, 0, 7); g.fill();
}
function bgWar(g, W, H, age) {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#3a1a10'); gr.addColorStop(0.55, '#c4501f'); gr.addColorStop(1, '#ffb347'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const r = rnd(13);
  for (let i = 0; i < 6; i++) { const ph = (age * 1.3 + i * 0.37) % 1, x = W * r(), y = H * (0.3 + r() * 0.5), rad = H * (0.05 + ph * 0.25);
    g.globalAlpha = (1 - ph) * 0.85; g.fillStyle = ph < 0.25 ? '#fff6c0' : '#ffcf4a'; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill(); }
  g.globalAlpha = 1;
  for (let i = 0; i < 14; i++) { const x = W * r(), y = H * (0.55 + r() * 0.5), rad = H * (0.08 + r() * 0.12); g.fillStyle = `rgba(40,25,22,${0.55 + r() * 0.3})`; g.beginPath(); g.arc(x + Math.sin(age + i) * 10, y, rad, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(255,240,180,.8)'; g.lineWidth = H * 0.004;
  for (let i = 0; i < 8; i++) { const ph = (age * 2 + i * 0.13) % 1, x0 = W * r(); g.beginPath(); g.moveTo(x0 + ph * W * 0.3, H * (1 - ph)); g.lineTo(x0 + ph * W * 0.3 + W * 0.04, H * (1 - ph) - H * 0.06); g.stroke(); }
}
function bgNuke(g, W, H, age) {
  g.fillStyle = '#f5d000'; g.fillRect(0, 0, W, H);
  g.save(); g.fillStyle = '#151515'; const st = H * 0.12, off = (age * H * 0.2) % (st * 2);
  for (let x = -H * 2 + off; x < W + H; x += st * 2) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + st, 0); g.lineTo(x + st + H, H); g.lineTo(x + H, H); g.closePath(); g.fill(); }
  g.restore();
  g.save(); g.translate(W / 2, H * 0.45); g.rotate(age * 0.8); const R = H * 0.3;
  g.fillStyle = '#f5d000'; g.beginPath(); g.arc(0, 0, R * 1.08, 0, 7); g.fill(); g.fillStyle = '#151515';
  for (let i = 0; i < 3; i++) { const a = i * Math.PI * 2 / 3 - Math.PI / 2; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R, a - 0.52, a + 0.52); g.closePath(); g.fill(); }
  g.fillStyle = '#f5d000'; g.beginPath(); g.arc(0, 0, R * 0.22, 0, 7); g.fill(); g.fillStyle = '#151515'; g.beginPath(); g.arc(0, 0, R * 0.15, 0, 7); g.fill();
  g.restore(); g.fillStyle = 'rgba(120,220,60,.25)'; g.fillRect(0, 0, W, H);
}
function bgPink(g, W, H, age) {
  const gr = g.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, W * 0.7); gr.addColorStop(0, '#fff0f6'); gr.addColorStop(1, '#ff9cc7'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const r = rnd(17);
  for (let i = 0; i < 26; i++) { const x = W * r(), y = (H * r() - age * H * 0.08 * (0.5 + r()) + H * 2) % (H * 1.1), s = H * (0.02 + r() * 0.035);
    g.save(); g.translate(x, y); g.rotate(Math.sin(age * 2 + i) * 0.3); g.globalAlpha = 0.55; g.fillStyle = r() > 0.5 ? '#ff5f9e' : '#ffffff';
    g.beginPath(); g.moveTo(0, s * 0.35); g.bezierCurveTo(-s, -s * 0.4, -s * 0.4, -s * 1.1, 0, -s * 0.45); g.bezierCurveTo(s * 0.4, -s * 1.1, s, -s * 0.4, 0, s * 0.35); g.fill(); g.restore(); }
  g.globalAlpha = 1;
}
function bgHoly(g, W, H, age) {
  g.fillStyle = '#fff6d6'; g.fillRect(0, 0, W, H);
  g.save(); g.translate(W / 2, H * 0.35); g.rotate(age * 0.15); g.fillStyle = 'rgba(255,214,90,.45)';
  for (let i = 0; i < 24; i++) { g.rotate(Math.PI / 12); if (i % 2) { g.beginPath(); g.moveTo(0, 0); g.lineTo(W, -W * 0.06); g.lineTo(W, W * 0.06); g.closePath(); g.fill(); } }
  g.restore(); const v = g.createRadialGradient(W / 2, H * 0.35, H * 0.05, W / 2, H * 0.35, H * 0.5); v.addColorStop(0, 'rgba(255,255,255,.95)'); v.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
}

// ---------- vật thể 3D ----------
function buildEpic() {
  const grp = new THREE.Group();
  // mỏm đá cho người hùng tí hon
  const rock = toon('#8f9098'), rock2 = toon('#a9aab2');
  const r = rnd(5);
  for (const [x, y, z, s] of [[-1.4, 0.45, 1.0, 1.05], [-0.7, 0.3, 1.5, 0.6], [-2.1, 0.25, 1.4, 0.55], [-1.2, 0.2, 2.0, 0.45]])
    part(new THREE.DodecahedronGeometry(s, 0), r() > 0.5 ? rock : rock2, grp, { pos: [x, y, z], rot: [r() * 3, r() * 3, r() * 3], scale: [1.2, 0.85, 1] });
  // quái vật "MÔN HÓA": cơ bắp đen, đầu nhỏ, mắt trắng phát sáng
  const M = new THREE.Group(); M.position.set(2.6, 0, -3.2); M.rotation.y = -0.45; grp.add(M); grp.userData.monster = M;
  const sk = toon('#1b1b22', { shade: [0.75, 0.75, 0.85] });
  const body = new THREE.Group(); M.add(body); grp.userData.body = body;
  part(G.sphere(1, 32, 24), sk, body, { pos: [0, 4.3, 0], scale: [1.7, 1.55, 1.05] });          // ngực + bụng
  for (const s of [-1, 1]) {
    part(G.sphere(1, 28, 20), sk, body, { pos: [s * 0.8, 5.0, 0.62], scale: [0.95, 0.68, 0.55] });  // cơ ngực
    part(G.sphere(1, 28, 20), sk, body, { pos: [s * 2.0, 5.25, 0], scale: [1.05, 0.95, 0.95] });     // vai
    rod(body, [s * 2.3, 4.9, 0], [s * 2.65, 3.3, 0.15], 0.62, sk);                                   // bắp tay
    rod(body, [s * 2.65, 3.3, 0.15], [s * 2.75, 1.9, 0.45], 0.55, sk);                               // cẳng tay
    part(G.sphere(0.62, 24, 18), sk, body, { pos: [s * 2.78, 1.55, 0.5] });                         // nắm đấm
    rod(M, [s * 0.75, 2.6, 0], [s * 0.9, 0.5, 0.1], 0.72, sk);                                       // đùi
    for (let i = 0; i < 3; i++) part(G.box(0.62, 0.45, 0.3, 0.12), toon('#24242c'), body, { pos: [s * 0.36, 4.1 - i * 0.55, 0.98 - i * 0.04] }); // cơ bụng 6 múi
  }
  part(G.sphere(1, 28, 20), sk, M, { pos: [0, 2.7, 0], scale: [1.35, 0.8, 0.85] });               // hông
  part(G.sphere(1, 28, 20), sk, body, { pos: [0, 5.75, -0.1], scale: [1.3, 0.55, 0.8] });          // cơ cầu vai
  const head = new THREE.Group(); head.position.set(0, 6.45, 0.05); body.add(head);
  part(G.capsule(0.36, 0.55), sk, head, {});
  for (const s of [-1, 1]) { const e = new THREE.Mesh(G.sphere(0.075, 12, 10), glowMat('#ffffff')); e.position.set(s * 0.15, 0.18, 0.33); head.add(e); }
  return grp;
}
function updEpic(grp, age) {
  const b = grp.userData.body, br = Math.sin(age * 1.6);
  b.scale.set(1 + br * 0.012, 1 + br * 0.02, 1); b.position.y = br * 0.03;
  grp.userData.monster.rotation.z = Math.sin(age * 0.7) * 0.015;
}

function sunFaceTex() {
  return cv(512, 512, (g, w, h) => {
    const c = w / 2; g.save(); g.shadowColor = '#fff3a0'; g.shadowBlur = 50;
    g.fillStyle = '#ffe84a'; g.beginPath(); g.arc(c, c, 190, 0, 7); g.fill(); g.restore();
    g.strokeStyle = '#c9a50e'; g.lineWidth = 8; g.beginPath(); g.arc(c, c, 190, 0, 7); g.stroke();
    g.fillStyle = '#a3860a'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(c + s * 62, c - 30, 13, 30, 0, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(255,120,130,.75)'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(c + s * 105, c + 20, 38, 17, 0, 0, 7); g.fill(); }
    g.strokeStyle = '#a3860a'; g.lineWidth = 9; g.lineCap = 'round'; // miệng mèo thè lưỡi
    g.beginPath(); g.moveTo(c - 50, c + 30); g.quadraticCurveTo(c - 25, c + 58, c, c + 38); g.quadraticCurveTo(c + 25, c + 58, c + 50, c + 30); g.stroke();
    g.fillStyle = '#ff8a96'; g.beginPath(); g.moveTo(c - 18, c + 44); g.lineTo(c - 18, c + 66); g.quadraticCurveTo(c, c + 92, c + 18, c + 66); g.lineTo(c + 18, c + 44); g.closePath(); g.fill(); g.lineWidth = 6; g.stroke();
  });
}
function sunRaysTex() {
  return cv(512, 512, (g, w) => {
    const c = w / 2; g.fillStyle = '#ffd52e'; g.strokeStyle = '#c9a50e'; g.lineWidth = 5;
    for (let i = 0; i < 9; i++) { const a = i * Math.PI * 2 / 9; g.save(); g.translate(c, c); g.rotate(a); g.beginPath(); g.moveTo(205, -26); g.lineTo(250, -34); g.lineTo(242, 22); g.lineTo(205, 16); g.closePath(); g.fill(); g.stroke(); g.restore(); }
  });
}
function buildPlanet() {
  const grp = new THREE.Group(), R = 6;
  const planet = new THREE.Group(); planet.position.set(0, -R, 0); grp.add(planet); grp.userData.planet = planet;
  part(G.sphere(R, 72, 54), toon('#9fd16a', { shade: [0.86, 0.9, 0.8] }), planet, {});
  const r = rnd(21);
  for (let i = 0; i < 40; i++) { // đốm cát, bụi cây rải quanh hành tinh (để thấy nó quay)
    const a = r() * Math.PI * 2, zz = (r() - 0.5) * 3.2, p = new THREE.Vector3(Math.sin(a) * Math.sqrt(R * R - zz * zz), Math.cos(a) * Math.sqrt(R * R - zz * zz), zz);
    const n = p.clone().normalize(), o = part(r() > 0.4 ? G.sphere(0.35, 14, 10) : G.sphere(0.6, 16, 10), toon(r() > 0.4 ? '#5fa046' : '#efd59a'), planet, { pos: p.toArray(), outline: r() > 0.4 });
    o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), n); o.scale.set(1, r() > 0.4 ? 0.8 : 0.12, 1);
  }
  // mặt trời có mặt (luôn quay về camera), tia nắng xoay
  const sun = new THREE.Group(); sun.position.set(3.6, 4.6, -3.5); grp.add(sun); grp.userData.sun = sun;
  const rays = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 4.2), flatMat(sunRaysTex(), { transparent: true })); sun.add(rays); grp.userData.rays = rays;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 3.4), flatMat(sunFaceTex(), { transparent: true, glow: true })); face.position.z = 0.01; sun.add(face);
  // xe đạp (đặt ở gốc, chạy theo +x); nhân vật `sit` ngồi lên yên
  const bike = new THREE.Group(); bike.scale.setScalar(0.85); bike.rotation.y = -0.7; grp.add(bike); /* chạy chéo về phía máy quay */ grp.userData.bike = bike;
  const fr = toon('#8fd16a'), tire = toon('#3a3a40');
  grp.userData.wheels = [];
  for (const x of [-0.62, 0.62]) {
    const w = new THREE.Group(); w.position.set(x, 0.4, 0); bike.add(w); grp.userData.wheels.push(w);
    part(G.torus(0.36, 0.06, 12, 36), tire, w, {});
    for (let i = 0; i < 3; i++) part(G.box(0.03, 0.66, 0.02, 0.005), toon('#c9ccd2'), w, { rot: [0, 0, i * Math.PI / 3], outline: false });
  }
  rod(bike, [-0.62, 0.4, 0], [-0.12, 0.78, 0], 0.045, fr); rod(bike, [-0.62, 0.4, 0], [0.0, 0.42, 0], 0.045, fr);
  rod(bike, [0.0, 0.42, 0], [-0.12, 0.78, 0], 0.045, fr); rod(bike, [0.0, 0.42, 0], [0.5, 0.86, 0], 0.045, fr);
  rod(bike, [-0.12, 0.78, 0], [0.5, 0.86, 0], 0.045, fr); rod(bike, [0.62, 0.4, 0], [0.5, 0.98, 0], 0.045, fr);
  rod(bike, [0.5, 0.98, -0.28], [0.5, 0.98, 0.28], 0.04, toon('#3a3a40'));
  part(G.box(0.3, 0.07, 0.16, 0.03), toon('#2a2a30'), bike, { pos: [-0.14, 0.84, 0] });
  return grp;
}
function updPlanet(grp, age, t, cam) {
  grp.userData.planet.rotation.x = -age * 0.16; grp.userData.planet.rotation.z = age * 0.05;
  billboard(grp.userData.sun, cam); grp.userData.rays.rotation.z = -age * 0.5;
  grp.userData.sun.position.y = 4.6 + Math.sin(age * 2) * 0.08;
  for (const w of grp.userData.wheels) w.rotation.z = -age * 7;
}

function fanFaceTex() {
  return cv(256, 256, (g, w) => {
    const c = w / 2; g.strokeStyle = '#2a2a30'; g.lineWidth = 7; g.lineCap = 'round';
    for (const s of [-1, 1]) { g.beginPath(); g.arc(c + s * 40, c - 6, 26, 0, 7); g.stroke(); // kính tròn
      g.beginPath(); g.moveTo(c + s * 52, c - 4); g.quadraticCurveTo(c + s * 40, c - 16, c + s * 28, c - 4); g.stroke(); } // mắt nhắm thanh thản
    g.beginPath(); g.moveTo(c - 14, c - 6); g.lineTo(c + 14, c - 6); g.stroke();
    g.beginPath(); g.moveTo(c - 16, c + 46); g.quadraticCurveTo(c, c + 58, c + 16, c + 46); g.stroke();
  });
}
function buildHeaven() {
  const grp = new THREE.Group(); const A = new THREE.Group(); grp.add(A); grp.userData.angel = A;
  const pale = toon('#bfe8d0'), wing = toon('#f6dd8c', { shade: [0.9, 0.85, 0.8] });
  // cánh thiên thần (2 bên, 5 lông vũ xoè)
  for (const s of [-1, 1]) for (let i = 0; i < 5; i++)
    part(G.sphere(1, 20, 12), wing, A, { pos: [s * (0.75 + i * 0.12), 0.1 - i * 0.12, -0.25], rot: [0, 0, s * (0.15 + i * 0.32)], scale: [0.95, 0.26, 0.06] });
  // quạt: cánh quạt + động cơ
  for (let i = 0; i < 3; i++) { const b = new THREE.Group(); b.rotation.z = i * Math.PI * 2 / 3 + Math.PI / 2; A.add(b); part(G.box(1.05, 0.42, 0.06, 0.18), pale, b, { pos: [0.75, 0, 0] }); }
  part(new THREE.CylinderGeometry(0.42, 0.42, 0.3, 28), pale, A, { rot: [Math.PI / 2, 0, 0] });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.8), flatMat(fanFaceTex(), { transparent: true })); face.position.z = 0.17; A.add(face);
  rod(A, [0, -0.35, 0], [0, -0.9, 0], 0.06, pale); // cần quạt làm "thân"
  part(new THREE.CylinderGeometry(0.16, 0.26, 0.32, 18), pale, A, { pos: [0, -1.05, 0] });
  const ink = toon('#2a2a30');
  for (const s of [-1, 1]) { rod(A, [s * 0.18, -1.0, 0], [s * 0.6, -0.8, 0.05], 0.025, ink, false); rod(A, [s * 0.1, -1.2, 0], [s * 0.18, -1.65, 0.05], 0.03, ink, false); }
  const halo = new THREE.Mesh(G.torus(0.42, 0.06, 12, 40), glowMat('#ffd54a')); halo.position.set(0, 0.95, 0); halo.rotation.x = Math.PI / 2.4; A.add(halo);
  grp.userData.sparks = [];
  for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(G.sphere(0.05, 8, 6), glowMat('#fff6b0')); const a = i / 12 * Math.PI * 2; m.position.set(Math.cos(a) * 1.6, Math.sin(a) * 1.2, 0.2); A.add(m); grp.userData.sparks.push(m); }
  return grp;
}
function updHeaven(grp, age) {
  const A = grp.userData.angel;
  // thiên thần hộ mệnh hạ xuống từ cột sáng rồi lơ lửng
  A.position.set(0.5 - 0.6 * Math.exp(-age * 0.7), 3.0 + 2.2 * Math.exp(-age * 0.7) + Math.sin(age * 2.4) * 0.12, -1); A.rotation.z = Math.sin(age * 1.5) * 0.08 - 0.15;
  grp.userData.sparks.forEach((m, i) => m.scale.setScalar(0.4 + 0.8 * Math.abs(Math.sin(age * 4 + i))));
}

export const GAGS = {
  epic: { hideSet: true, bg: bgEpic, build: buildEpic, update: updEpic },
  planet: { hideSet: true, bg: bgPlanet, build: buildPlanet, update: updPlanet },
  heaven: { hideSet: true, bg: bgHeaven, build: buildHeaven, update: updHeaven },
  black: { hideSet: true, bg: (g, W, H) => { g.fillStyle = '#0b0b0d'; g.fillRect(0, 0, W, H); } },
  rays: { hideSet: true, bg: bgRays },
  space: { hideSet: true, bg: bgSpace },
  war: { hideSet: true, bg: bgWar },
  nuke: { hideSet: true, bg: bgNuke },
  pink: { hideSet: true, bg: bgPink },
  holy: { hideSet: true, bg: bgHoly }
};
