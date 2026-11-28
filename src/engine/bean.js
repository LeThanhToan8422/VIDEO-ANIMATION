// Nhân vật "cục bột" (build=bean): thân hạt đậu trắng LIỀN đầu (không cổ), tay chân dây bún, mắt chấm đen có điểm sáng,
// nét viền đen đều, màu bệt + bóng xanh lạnh, áo có hoạ tiết/cúc/túi/tay áo, tóc có vệt bóng + đường chia lọn, giày có đế.
// Biểu cảm dồn vào mắt + miệng (mắt chấm → trợn trắng / mắt X / rưng rưng…).
// Vai diễn nhận ra bằng PHỤ KIỆN: tóc (bowl/curly/bun/spiky/long/side/tuft), mũ, áo, khăn, nơ, kính, ria.
// Dùng chung khung xương + mọi động tác với các build khác (hips/torso/armA/armB/legA/legB/headPivot/headGroup).
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, makeShadow, setOutline, outlineBeanMat, outlineFineMat, BOLD_INK } from './toon.js';
import { FACE } from './face.js';
import { buildHat, shadeHex } from './character.js';
import { makeHose } from './limbs.js';
import { faceExtras } from './bold.js';
import { ANIMALS, animalFaceStyle, buildAnimalParts } from './animal.js';

const D = THREE.MathUtils.degToRad;
const COOL = [0.8, 0.84, 0.97];   // bóng xanh lạnh cho da/thân trắng
const FABRIC_FX = [0.1, 0.16, 0.1]; // áo: có mảng sáng + bóng lõi + tối sát đất
const BODY_FX = [0, 0.1, 0.07];
const HAIR_FX = [0.16, 0.18, 0];
const FINE = { outline: outlineFineMat };

export function buildBean(ch, spec) {
  setOutline(outlineBeanMat);
  try { build(ch, spec); } finally { setOutline(null); }
}

// hoạ tiết vải vẽ canvas; kích thước lát tính theo đơn vị thật (chu vi áo ~3.6, cao ~0.65) để đều giữa các nhân vật
function patternTex(kind, base, accent) {
  const N = 256, cv = document.createElement('canvas'); cv.width = cv.height = N; const g = cv.getContext('2d');
  g.fillStyle = base; g.fillRect(0, 0, N, N);
  let tx = 0.3, ty = 0.3;
  if (kind === 'stripes') { g.fillStyle = accent; g.fillRect(0, N * 0.55, N, N * 0.45); tx = 3.6; ty = 0.085; }
  else if (kind === 'dots') { g.fillStyle = accent; for (const [x, y] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { g.beginPath(); g.arc(x, y, 17, 0, 7); g.fill(); } tx = ty = 0.2; }
  else if (kind === 'plaid') { // caro flanen: dải rộng mờ + vạch mảnh đậm
    g.globalAlpha = 0.42; g.fillStyle = accent; g.fillRect(0, 0, N, 96); g.fillRect(0, 0, 96, N);
    g.globalAlpha = 0.85; g.fillRect(0, 150, N, 5); g.fillRect(150, 0, 5, N); g.fillRect(0, 170, N, 3); g.fillRect(170, 0, 3, N);
    g.globalAlpha = 0.18; g.fillStyle = '#ffffff'; g.fillRect(0, 96, N, 40); g.fillRect(96, 0, 40, N); g.globalAlpha = 1; tx = ty = 0.3; }
  else if (kind === 'floral') {
    const flower = (x, y, r, c) => { g.fillStyle = c; for (let i = 0; i < 5; i++) { const a = i / 5 * 6.283 + 0.3; g.beginPath(); g.arc(x + Math.cos(a) * r * 0.62, y + Math.sin(a) * r * 0.62, r * 0.5, 0, 7); g.fill(); } g.fillStyle = '#ffe08a'; g.beginPath(); g.arc(x, y, r * 0.3, 0, 7); g.fill(); };
    const leaf = (x, y, a, c) => { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; g.beginPath(); g.ellipse(0, 0, 15, 6, 0, 0, 7); g.fill(); g.restore(); };
    for (const [x, y] of [[64, 64], [192, 192]]) { leaf(x + 30, y - 12, -0.5, '#8cc77a'); leaf(x - 30, y + 14, 2.6, '#8cc77a'); }
    flower(64, 64, 30, accent); flower(192, 192, 30, accent); flower(192, 56, 17, shadeHex(accent, 1.15)); flower(48, 196, 17, shadeHex(accent, 1.15)); tx = ty = 0.34; }
  else if (kind === 'knit') { g.strokeStyle = shadeHex(base, 0.84); g.lineWidth = 6; for (let y = 8; y < N; y += 32) for (let x = 0; x < N; x += 32) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 16, y + 20); g.lineTo(x + 32, y); g.stroke(); }
    g.strokeStyle = accent; g.globalAlpha = 0.55; g.lineWidth = 4; for (let y = 24; y < N; y += 64) for (let x = 0; x < N; x += 32) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 16, y + 14); g.lineTo(x + 32, y); g.stroke(); } g.globalAlpha = 1; tx = 0.5; ty = 0.5; }
  const t = canvasTex(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.userData = { ru: 3.6 / tx, rv: 1 / ty }; return t;
}

// điểm trên mặt cầu bán kính r: theta tính từ đỉnh đầu, phi từ trục trước (+z) quay về +x
const sph = (r, theta, phi) => [r * Math.sin(D(theta)) * Math.sin(D(phi)), r * Math.cos(D(theta)), r * Math.sin(D(theta)) * Math.cos(D(phi))];

// vỏ áo tự dựng: tròn xoay có CỔ KHOÉT (neck = 'v' | 'round' | 'none'); mặt trước ở a = 2π, đường nối ở sau lưng
function neckShape(kind, d, w) { const x = Math.abs(d); if (kind === 'none' || x >= w) return 0;
  if (kind === 'v') return 1 - x / w; if (kind === 'round') return Math.sqrt(Math.max(0, 1 - (x / w) * (x / w))); return 0; }
function makeShell(pts, top, { neck = 'none', depth = 0.1, width = 0.55, seg = 72, n = 30, tile = null } = {}) {
  const prof = new THREE.SplineCurve(pts.map(q => new THREE.Vector2(q[0], q[1]))).getSpacedPoints(90).filter(q => q.y <= top + 1e-4);
  const rAt = y => { for (let i = 1; i < prof.length; i++) if (y <= prof[i].y) { const A = prof[i - 1], B = prof[i], k = (y - A.y) / Math.max(1e-5, B.y - A.y); return A.x + (B.x - A.x) * k; } return prof[prof.length - 1].x; };
  const yTopAt = d => top - depth * neckShape(neck, d, width), y0 = prof[0].y, pos = [], uv = [], idx = [];
  for (let i = 0; i <= seg; i++) { const a = Math.PI + i / seg * 2 * Math.PI, d = a - 2 * Math.PI, yt = yTopAt(d);
    for (let j = 0; j <= n; j++) { const y = y0 + (yt - y0) * j / n, r = Math.max(0.001, rAt(y)); pos.push(r * Math.sin(a), y, r * Math.cos(a)); uv.push(i / seg * (tile ? tile.ru : 1), tile ? (y - y0) * tile.rv : j / n); } }
  for (let i = 0; i < seg; i++) for (let j = 0; j < n; j++) { const A = i * (n + 1) + j, B = (i + 1) * (n + 1) + j; idx.push(A, B, A + 1, B, B + 1, A + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const nr = geo.attributes.normal; for (let j = 0; j <= n; j++) { const A = j, B = seg * (n + 1) + j; const x = nr.getX(A) + nr.getX(B), y = nr.getY(A) + nr.getY(B), z = nr.getZ(A) + nr.getZ(B), l = Math.hypot(x, y, z) || 1; nr.setXYZ(A, x / l, y / l, z / l); nr.setXYZ(B, x / l, y / l, z / l); }
  return { geo, rAt, yTopAt, neck, depth, width, top };
}
// viền cổ: ống mảnh chạy dọc mép cổ áo (đường khoét + mép sau)
function neckTrimGeo(sh, rad = 0.02) {
  const P = []; for (let k = 0; k < 90; k++) { const a = Math.PI + k / 90 * 2 * Math.PI, y = sh.yTopAt(a - 2 * Math.PI), r = sh.rAt(y) * 1.006 + 0.003; P.push(new THREE.Vector3(r * Math.sin(a), y, r * Math.cos(a))); }
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, true), 180, rad, 8, true);
}
// lọn tóc thon nhọn ở đuôi (dùng cho mái, tóc mai, đuôi tóc)
const lockCache = {};
function lockGeo() { return lockCache.l || (lockCache.l = new THREE.LatheGeometry([[0.001, -0.57], [0.1, -0.54], [0.26, -0.46], [0.4, -0.3], [0.46, -0.05], [0.46, 0.28], [0.3, 0.46], [0.001, 0.5]].map(q => new THREE.Vector2(q[0], q[1])), 20)); }
// cánh cổ áo sơ mi (tam giác bo), dir = +1 phải / -1 trái
function wingGeo(dir) { const sh = new THREE.Shape(); const P = [[0, 0.03], [0.2, 0.085], [0.17, 0.0], [0.05, -0.14]].map(([x, y]) => [x * dir, y]);
  sh.moveTo(...P[0]); for (let i = 1; i < P.length; i++) sh.lineTo(...P[i]); sh.closePath();
  return new THREE.ExtrudeGeometry(sh, { depth: 0.014, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.008, bevelSegments: 2 }); }
function pocketGeo() { const sh = new THREE.Shape(); sh.moveTo(-0.07, 0.07); sh.lineTo(0.07, 0.07); sh.lineTo(0.07, -0.03); sh.lineTo(0, -0.085); sh.lineTo(-0.07, -0.03); sh.closePath();
  return new THREE.ExtrudeGeometry(sh, { depth: 0.01, bevelEnabled: true, bevelSize: 0.008, bevelThickness: 0.006, bevelSegments: 2 }); }

function build(ch, spec) {
  const AN = ANIMALS[spec.animal]; if (AN) spec = { bodyColor: AN.body, limbColor: AN.limb, ...spec }; // con vật: màu lông + màu tay chân mặc định theo loài
  const W = spec.width || 1, R = ch.R = 0.56 * (spec.head || 1) * W, lb = spec.limb || 1;
  const body = spec.bodyColor || '#fffdfa'; // màu thân: trắng bột ngà (bodyColor=… để đổi, vd nhân vật con vật). Lưu ý: `body` là độ đậm ngôn ngữ cơ thể
  ch.hipH = 0.3; ch.legScale = ch.hipH / 0.62; ch.stride = 0.36; ch.lieOffset = -0.1;

  const root = ch.root = new THREE.Group(); root.name = ch.id;
  const scaleG = new THREE.Group(); scaleG.scale.setScalar(spec.height || 1); root.add(scaleG);
  ch.shadow = makeShadow(1.3 * W); scaleG.add(ch.shadow);
  const rootJ = ch.rootJ = new THREE.Group(); scaleG.add(rootJ);
  const hips = ch.hips = new THREE.Group(); hips.position.y = ch.hipH; rootJ.add(hips);
  const torso = ch.torso = new THREE.Group(); hips.add(torso);
  const bodyM = toon(body, { shade: AN ? [0.76, 0.78, 0.9] : COOL, fx: BODY_FX });
  const limbM = spec.limbColor ? toon(spec.limbColor, { shade: [0.76, 0.78, 0.9], fx: BODY_FX }) : bodyM; // tay chân (gấu trúc: đen)

  // thân: hạt đậu, đáy tròn, phình nhẹ, nối khít vào quả cầu đầu ở trên (headY)
  const headY = (spec.tall || 1) * 0.72;
  const pts = [[0, -0.12], [0.34 * W, -0.1], [0.5 * W, 0.02], [0.56 * W, 0.2], [0.57 * W, 0.4], [R, headY]];
  part(G.lathe(pts, 56), bodyM, torso);

  // ---- áo: vỏ mỏng bọc phần dưới thân. outfit = shirt (sơ mi, cổ cánh) | tee (áo thun cổ bo) | dress (váy) | cardigan (áo len cài cúc)
  // pattern=stripes|dots|plaid|floral|knit, accent=màu hoạ tiết, trim=màu viền
  const hasOutfit = spec.outfit && spec.outfit !== 'none';
  if (hasOutfit) {
    const kind = spec.outfit, col = spec.color || '#4a7bd0', dress = kind === 'dress', top = dress ? 0.5 : 0.55;
    const flare = dress ? 1.16 : 1.03;
    const accent = spec.accent || shadeHex(col, 0.72);
    const map = spec.pattern ? patternTex(spec.pattern, col, accent) : null;
    const SH = [0.76, 0.78, 0.9];
    const cM = map ? toon('#ffffff', { shade: [0.78, 0.8, 0.9], map, fx: FABRIC_FX }) : toon(col, { shade: SH, fx: FABRIC_FX });
    const trimC = spec.trim || shadeHex(col, dress ? 1.22 : 0.8), trimM = toon(trimC, { shade: SH });
    const neckCfg = { shirt: ['v', 0.13, 0.5], tee: ['round', 0.1, 0.55], dress: ['round', 0.13, 0.62], cardigan: ['v', 0.21, 0.42] }[kind] || ['v', 0.12, 0.5];
    const shell = [[0, -0.135], [0.35 * W * flare, -0.115], [0.52 * W * flare, 0.0], [0.585 * W * (flare > 1.1 ? 1.08 : 1.03), 0.2], [0.59 * W, top - 0.06], [0.585 * W, top]];
    const sh = makeShell(shell, top, { neck: spec.neck || neckCfg[0], depth: neckCfg[1], width: neckCfg[2], tile: map ? map.userData : null });
    part(sh.geo, cM, torso);
    const rAt = sh.rAt;
    // bo gấu áo / viền váy
    const hemY = -0.095, hemR = rAt(hemY);
    part(G.torus(hemR, dress ? 0.035 : 0.028, 10, 56), trimM, torso, { pos: [0, hemY, 0], rot: [Math.PI / 2, 0, 0], outline: outlineFineMat });
    const onSurf = (x, y, lift = 0.006) => { const r = rAt(y), zc = Math.sqrt(Math.max(r * r - x * x, 0.01)) + lift; return { pos: [x, y, zc], ry: Math.atan2(x, zc) }; };
    if (dress) { // đai eo + nơ, viền cổ tròn, viền ren gợn
      const wy = 0.27, wr = rAt(wy), beltM = toon(shadeHex(col, 0.7), { shade: SH });
      part(G.torus(wr * 1.004, 0.03, 10, 56), beltM, torso, { pos: [0, wy, 0], rot: [Math.PI / 2, 0, 0], outline: outlineFineMat });
      for (const sd of [-1, 1]) part(G.sphere(1, 24, 16), beltM, torso, { pos: [sd * 0.06, wy, wr + 0.01], scale: [0.07, 0.05, 0.03], rot: [0, 0, sd * 0.35], outline: outlineFineMat });
      part(G.sphere(1, 16, 12), toon(shadeHex(col, 0.55)), torso, { pos: [0, wy, wr + 0.02], scale: [0.025, 0.025, 0.02], outline: false });
      part(neckTrimGeo(sh, 0.022), trimM, torso, { outline: outlineFineMat });
      for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; part(G.sphere(1, 12, 8), trimM, torso, { pos: [Math.cos(a) * hemR, hemY - 0.02, Math.sin(a) * hemR], scale: [0.05, 0.04, 0.05], outline: false }); }
    }
    if (kind === 'tee') part(neckTrimGeo(sh, 0.026), trimM, torso, { outline: outlineFineMat }); // cổ bo
    if (kind === 'shirt' && spec.collar !== false) for (const sd of [-1, 1]) { // cánh cổ áo
      const psi = sd * 0.13, yw = sh.yTopAt(psi) - 0.005, ps = onSurf(Math.sin(psi) * rAt(yw), yw, 0.004);
      part(wingGeo(sd), toon(shadeHex(col, spec.pattern ? 1.0 : 1.1), { shade: [0.82, 0.84, 0.94] }), torso, { pos: ps.pos, rot: [-0.22, ps.ry, 0], ...FINE });
    }
    if (kind === 'cardigan') { // nẹp áo len: hai dải viền + lớp áo trong ở giữa + cúc to
      const yMid = (sh.yTopAt(0) + hemY) / 2, hh = sh.yTopAt(0) - hemY - 0.03;
      part(neckTrimGeo(sh, 0.02), trimM, torso, { outline: outlineFineMat });
      part(G.box(0.07, hh, 0.012, 0.004), toon('#f4efe6', { shade: SH }), torso, { pos: [0, yMid, rAt(yMid) + 0.001], outline: false });
      for (const sd of [-1, 1]) part(G.box(0.03, hh, 0.016, 0.006), trimM, torso, { pos: [sd * 0.052, yMid, rAt(yMid) + 0.004], rot: [0, sd * 0.09, 0], outline: outlineFineMat });
      for (let i = 0; i < 3; i++) { const y = sh.yTopAt(0) - 0.07 - i * 0.12; part(G.sphere(1, 16, 12), toon(shadeHex(trimC, 0.6), { shade: [0.9, 0.9, 0.95] }), torso, { pos: [0.052, y, rAt(y) + 0.014], scale: [0.032, 0.032, 0.016], ...FINE }); }
    }
    if (kind === 'shirt' && !spec.tie && !spec.noButtons) { // nẹp cúc
      const y0 = sh.yTopAt(0), hh = y0 - hemY - 0.05, ym = (y0 + hemY) / 2 - 0.01;
      part(G.box(0.03, hh, 0.012, 0.005), trimM, torso, { pos: [0, ym, rAt(ym) + 0.003], outline: false });
      for (let i = 0; i < 3; i++) { const y = y0 - 0.06 - i * 0.12; part(G.sphere(1, 14, 10), toon(shadeHex(col, 0.5)), torso, { pos: [0, y, rAt(y) + 0.008], scale: [0.026, 0.026, 0.013], outline: false }); }
    }
    if (spec.pocket !== false && !spec.tie && (kind === 'shirt' || kind === 'tee')) { // túi ngực hình thật
      const ps = onSurf(-0.2 * W, 0.28, 0.004);
      part(pocketGeo(), toon(shadeHex(col, spec.pattern ? 1.0 : 0.94), { shade: SH }), torso, { pos: ps.pos, rot: [-0.06, ps.ry, 0.04], ...FINE });
    }
    if (spec.tie) { // cà vạt: nút thắt + thân + đầu nhọn + sọc
      const tc = toon(spec.tie, { shade: SH }), y0 = sh.yTopAt(0), tz = rAt(y0 - 0.1) + 0.012;
      part(G.sphere(1, 18, 12), tc, torso, { pos: [0, y0, rAt(y0) + 0.01], scale: [0.045, 0.04, 0.03], ...FINE });
      part(G.box(0.07, 0.2, 0.02, 0.012), tc, torso, { pos: [0, y0 - 0.12, tz], rot: [-0.12, 0, 0], ...FINE });
      part(G.box(0.074, 0.018, 0.022, 0.006), toon('#ffffff', { shade: [0.9, 0.9, 0.95] }), torso, { pos: [0, y0 - 0.1, tz + 0.006], rot: [-0.12, 0, 0], outline: false });
    }
  }
  if (spec.scarf) { // khăn quàng: vòng quanh cổ + nút thắt + hai đuôi khăn có sọc
    const sm = toon(spec.scarf, { shade: [0.76, 0.78, 0.9], fx: FABRIC_FX }), sd2 = toon(shadeHex(spec.scarf, 0.78), { shade: [0.78, 0.8, 0.9] });
    part(G.torus(0.59 * W, 0.068, 14, 56), sm, torso, { pos: [0, 0.49, 0.0], rot: [Math.PI / 2 + 0.05, 0, 0] });
    part(G.sphere(1, 20, 14), sm, torso, { pos: [0.2 * W, 0.46, 0.55 * W], scale: [0.085, 0.075, 0.07] });
    for (const [x, y, rz, len] of [[0.22, 0.27, 0.12, 0.22], [0.3, 0.3, -0.18, 0.18]]) {
      part(G.box(0.1, len, 0.035, 0.016), sm, torso, { pos: [x * W, y, 0.58 * W], rot: [-0.1, 0, rz] });
      part(G.box(0.1, 0.028, 0.038, 0.01), sd2, torso, { pos: [x * W + Math.sin(-rz) * len * 0.3, y - len * 0.25, 0.585 * W], rot: [-0.1, 0, rz], outline: false });
    }
  }
  if (spec.cape) { // áo choàng: tấm cong sau lưng
    const g = new THREE.CylinderGeometry(0.56 * W, 0.7 * W, 0.85, 32, 1, true, Math.PI * 0.62, Math.PI * 0.76);
    const m = toon(spec.cape, { shade: COOL, fx: FABRIC_FX }); m.side = THREE.DoubleSide; part(g, m, torso, { pos: [0, 0.32, -0.04] });
  }
  if (spec.bowtie) for (const s of [-1, 1]) ellipsoid(toon(spec.bowtie), torso, [s * 0.07, 0.55, 0.57 * W], [0.08, 0.055, 0.035], [0, 0, s * 0.3]);

  // ---- tay dây bún: ống mềm uốn qua khuỷu, bàn tay tròn có ngón cái, tay áo ngắn
  const limbs = ch.limbs = [];
  const sY = 0.38, sleeveCol = hasOutfit ? (spec.color || '#4a7bd0') : null;
  const makeArm = side => {
    const shoulder = new THREE.Group(); shoulder.position.set(side * 0.54 * W, sY, 0); torso.add(shoulder);
    const elbow = new THREE.Group(); elbow.position.y = -0.24 * lb; shoulder.add(elbow);
    const h = makeHose(shoulder, limbM, { r0: 0.06, r1: 0.055 });
    const S0 = new THREE.Vector3(0, 0, 0), Wp = new THREE.Vector3();
    limbs.push(() => { Wp.set(0, -0.24 * lb, 0).applyQuaternion(elbow.quaternion).add(elbow.position); h.update(S0, elbow.position, Wp); });
    const hand = new THREE.Group(); hand.position.y = -0.26 * lb; elbow.add(hand);
    part(G.sphere(0.085, 24, 16), limbM, hand, { scale: [1, 1.1, 0.9] });
    part(G.sphere(1, 16, 12), limbM, hand, { pos: [-side * 0.07, 0.03, 0.035], scale: [0.032, 0.055, 0.035], rot: [0, 0, -side * 0.5], ...FINE }); // ngón cái
    if (sleeveCol) { // tay áo ngắn (váy: tay phồng nhỏ) + viền tay
      const sm = toon(sleeveCol, { shade: [0.76, 0.78, 0.9], fx: FABRIC_FX }), dress = spec.outfit === 'dress';
      part(G.sphere(1, 28, 20), sm, shoulder, { pos: [side * 0.01, -0.05, 0], scale: dress ? [0.1, 0.1, 0.1] : [0.105, 0.13, 0.105] });
      part(G.torus(dress ? 0.085 : 0.092, 0.017, 8, 24), toon(shadeHex(sleeveCol, 0.78), { shade: [0.8, 0.82, 0.9] }), shoulder, { pos: [side * 0.01, dress ? -0.1 : -0.15, 0], rot: [Math.PI / 2, 0, 0], outline: outlineFineMat });
    }
    return { shoulder, elbow, hand, baseY: sY, rig: null };
  };
  ch.armA = makeArm(-1); ch.armB = makeArm(1);
  ch.phone = new THREE.Group(); ch.phone.position.set(-0.02, -0.04, 0.1); ch.phone.rotation.set(-1.2, 0, 0); ch.armB.hand.add(ch.phone);
  part(G.box(0.13, 0.23, 0.03, 0.016), toon('#1f2228'), ch.phone);
  ch.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.2), glowMat('#cfe0ff')); ch.phoneScreen.position.z = -0.017; ch.phoneScreen.rotation.y = Math.PI; ch.phone.add(ch.phoneScreen);
  ch.phone.visible = false;

  // ---- chân: cọc ngắn mềm + giày (thân giày + đế sáng + mũi giày). Có áo mà không khai báo shoes → giày nâu
  const shoeCol = spec.shoes || (hasOutfit ? '#5b4036' : null);
  const footM = shoeCol ? toon(shoeCol, { shade: [0.74, 0.76, 0.88], fx: [0.12, 0.14, 0.05] }) : limbM;
  const soleM = toon('#f6f1e7', { shade: [0.8, 0.82, 0.9] }), capM = shoeCol ? toon(shadeHex(shoeCol, 1.35), { shade: [0.8, 0.8, 0.9] }) : null;
  const makeLeg = side => {
    const hip = new THREE.Group(); hip.position.set(side * 0.22 * W, 0, 0); hips.add(hip);
    const knee = new THREE.Group(); knee.position.y = -0.13; hip.add(knee);
    const h = makeHose(hip, limbM, { r0: 0.075, r1: 0.07 });
    const S0 = new THREE.Vector3(0, 0, 0), A = new THREE.Vector3();
    limbs.push(() => { A.set(0, -0.12, 0).applyQuaternion(knee.quaternion).add(knee.position); h.update(S0, knee.position, A); });
    if (shoeCol) {
      ellipsoid(footM, knee, [0, -0.14, 0.05], [0.11, 0.06, 0.15]);
      part(G.sphere(1, 24, 12), soleM, knee, { pos: [0, -0.19, 0.055], scale: [0.115, 0.022, 0.158], ...FINE });
      part(G.sphere(1, 18, 12), capM, knee, { pos: [0, -0.15, 0.15], scale: [0.075, 0.05, 0.055], outline: false });
      part(G.torus(0.07, 0.016, 8, 20), soleM, knee, { pos: [0, -0.09, 0], rot: [Math.PI / 2, 0, 0], outline: outlineFineMat }); // bo cổ chân / tất
    } else ellipsoid(footM, knee, [0, -0.13, 0.05], [0.11, 0.07, 0.15]);
    return { hip, knee };
  };
  ch.legA = makeLeg(-1); ch.legB = makeLeg(1);

  // ---- đầu = nửa trên hạt đậu: quả cầu xoay quanh tâm → quay đầu chỉ làm mặt "trượt" trên khối (đúng kiểu 2D)
  const headPivot = ch.headPivot = new THREE.Group(); headPivot.position.y = headY; headPivot.rotation.order = 'YXZ'; torso.add(headPivot);
  const hg = ch.headGroup = new THREE.Group(); headPivot.add(hg);
  part(new THREE.SphereGeometry(R, 64, 48), bodyM, hg);
  if (spec.ears !== false) for (const s of [-1, 1]) { // tai nhỏ hai bên đầu, lòng tai hồng nhạt
    part(G.sphere(1, 20, 14), bodyM, hg, { pos: [s * R * 0.985, -R * 0.06, -R * 0.04], scale: [0.045, 0.085, 0.06], rot: [0, 0, s * 0.12] });
    part(G.sphere(1, 12, 8), toon('#f2c9c4', { shade: [0.85, 0.85, 0.92] }), hg, { pos: [s * R * 1.022, -R * 0.06, -R * 0.02], scale: [0.012, 0.048, 0.032], outline: false });
  }
  ch.faceCv = document.createElement('canvas'); ch.faceCv.width = FACE.W * FACE.SCALE; ch.faceCv.height = FACE.H * FACE.SCALE;
  ch.faceCtx = ch.faceCv.getContext('2d'); ch.faceTex = canvasTex(ch.faceCv);
  const faceGeo = new THREE.SphereGeometry(R * 1.055, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT));
  const face = new THREE.Mesh(faceGeo, flatMat(ch.faceTex, { transparent: true })); hg.add(face);
  const browCol = spec.browColor || (spec.hair && spec.hair !== 'none' && spec.hairColor ? shadeHex(spec.hairColor, 0.9) : BOLD_INK);
  ch.faceStyle = { bold: true, bean: true, beanNose: spec.nose !== 'none', animal: animalFaceStyle(spec), ink: BOLD_INK, eyes: spec.eyes || 'dot', lashes: spec.lashes, brows: spec.brows || 'thin', browColor: browCol,
    glasses: spec.glasses, mustache: spec.mustache, freckles: spec.freckles, cheekLines: false, zoom: spec.faceZoom || 1.45, zoomY: 2, eyeSpread: 0.72, faceUp: 15,
    ...faceExtras({ ...spec, skin: body, blush: spec.blush, blushBase: spec.blushBase ?? (spec.blush ? 0.45 : 0.3) }), nose: spec.nose || 'none' }; // cục bột: không mũi
  ch._faceKey = '';
  ch.tufts = new THREE.Group(); hg.add(ch.tufts);
  ch.browCv = document.createElement('canvas'); ch.browCv.width = ch.faceCv.width; ch.browCv.height = ch.faceCv.height; ch.browTex = canvasTex(ch.browCv);
  buildBeanHair(ch, spec, hg, R);
  if (spec.hat) { buildHat(spec, hg, R); const hgt = hg.children[hg.children.length - 1]; hgt.position.y += R * 0.3; hgt.position.z -= R * 0.12; hgt.rotation.x = -0.3; } // mũ đặt cao & ngửa ra sau để lộ mắt
  buildAnimalParts(spec, { hg, torso, R, W, hasOutfit });
  if (spec.sprout) buildSprout(ch, spec, R);
  if (spec.bow) for (const s of [-1, 1]) ellipsoid(toon(spec.bow), hg, [R * 0.42 + s * 0.11, R * 0.86, R * 0.2], [0.12, 0.08, 0.05], [0, 0, s * 0.4]);
}

// tóc kiểu "nắp": khối màu úp lên đỉnh đầu, chừa mặt. Kiểu tóc = dấu hiệu nhận ra nhân vật/vai.
// Thêm chi tiết: mái lượt (viền gợn), đường chia lọn từ đỉnh, vệt bóng sáng, dây buộc.
function buildBeanHair(ch, spec, hg, R) {
  const st = spec.hair || 'none'; if (st === 'none' || st === 'bald') return;
  const hc = spec.hairColor || '#2a211d';
  const m = toon(hc, { shade: [0.7, 0.72, 0.85], fx: HAIR_FX }), g = new THREE.Group(); hg.add(g);
  ch.hairSway = g;
  const lineM = toon(shadeHex(hc, 0.55), { shade: [0.9, 0.9, 0.95] }), sheenM = toon(shadeHex(hc, 2.6), { shade: [1, 1, 1] });
  const HB = 0.06; // tóc phải nằm cao hơn lớp mặt (R*1.055)
  const frame = new THREE.Group(); frame.rotation.x = -0.32; g.add(frame); // hệ toạ độ của chỏm tóc (cùng độ nghiêng với cap)
  const cap = (lat, sc = 1.06) => { // chỏm cầu: phủ từ đỉnh xuống `lat` độ, hơi lệch ra sau để lộ trán
    const geo = new THREE.SphereGeometry(R * (sc + HB), 48, 24, 0, Math.PI * 2, 0, D(lat));
    return part(geo, m, g, { rot: [-0.32, 0, 0] }); };
  const strands = (lat, sc, list) => { // đường chia lọn: cung kinh tuyến mảnh, từ đỉnh xuống gần mép tóc
    const Rr = R * (sc + HB) * 1.007;
    for (const phi of list) {
      const a1 = 90 - (lat - 5), a2 = 90 - 7, geo = new THREE.TorusGeometry(Rr, 0.0085, 6, 28, D(a2 - a1));
      const arc = new THREE.Mesh(geo, lineM); arc.rotation.z = D(a1);
      const w = new THREE.Group(); w.rotation.y = D(phi - 90); w.add(arc); frame.add(w);
    }
  };
  const sheen = (sc, theta = 36, phi = -34, len = 0.3) => { // vệt bóng tóc kiểu hoạt hình: một vệt dài + một chấm
    const Rr = R * (sc + HB) * 1.012;
    for (const [dt, dp, k] of [[0, 0, 1], [12, 26, 0.32]]) {
      const w = new THREE.Group(); w.position.set(...sph(Rr, theta + dt, phi + dp)); w.lookAt(...sph(Rr * 2, theta + dt, phi + dp));
      const e = new THREE.Mesh(G.sphere(1, 16, 10), sheenM); e.scale.set(R * len * k, R * 0.07 * Math.max(k, 0.7), 0.012); e.rotation.z = 0.35; w.add(e); frame.add(w);
    }
  };
  const fringe = (lat, sc, n, spread, w = 0.075, h = 0.2) => { // mái: các lọn thon nhọn xoè quạt, mép dưới nhấp nhô tự nhiên
    for (let i = 0; i < n; i++) { const t = n === 1 ? 0 : i / (n - 1) * 2 - 1, phi = t * spread, len = 1 + 0.28 * Math.sin(i * 2.3 + 1);
      const wg = new THREE.Group(); wg.position.set(...sph(R * (sc + HB) * 0.965, lat - 1, phi)); wg.lookAt(...sph(R * 2, lat - 1, phi)); frame.add(wg);
      part(lockGeo(), m, wg, { pos: [0, 0, 0], scale: [w * 1.25 * (1 + 0.15 * Math.cos(i * 1.7)), h * 1.25 * len, w * 0.9], rot: [0.12, 0, -t * 0.32], outline: outlineFineMat }); }
  };
  switch (st) {
    case 'bowl': cap(64, 1.07); fringe(64, 1.07, 8, 58, 0.115, 0.2); strands(64, 1.07, [-60, -30, 0, 30, 60]); sheen(1.07); break; // tóc bát úp
    case 'short': cap(55, 1.05); fringe(55, 1.05, 6, 44, 0.105, 0.17); strands(55, 1.05, [-45, -15, 15, 45]); sheen(1.05, 30, -30, 0.26); break;
    case 'curly': for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, r = R * 0.62; ellipsoid(m, g, [Math.cos(a) * r, R * 0.78 + Math.sin(i * 2.3) * 0.03, Math.sin(a) * r - R * 0.12], [0.2, 0.17, 0.2]); }
      ellipsoid(m, g, [0, R * 0.95, -R * 0.1], [R * 0.7, R * 0.3, R * 0.7]);
      for (let i = 0; i < 6; i++) { const a = -0.9 + i * 0.36; part(G.sphere(1, 12, 8), sheenM, g, { pos: [Math.sin(a) * R * 0.5, R * 0.98 + Math.cos(a * 3) * 0.03, R * 0.18 + Math.cos(a) * R * 0.3], scale: [0.045, 0.02, 0.035], outline: false }); } break;
    case 'bun': cap(58, 1.05); fringe(58, 1.05, 6, 44, 0.1, 0.16); strands(58, 1.05, [-50, -20, 20, 50]); sheen(1.05, 30, -32, 0.24);
      ellipsoid(m, g, [0, R * 1.12, -R * 0.25], [0.2, 0.18, 0.2]); part(G.torus(0.13, 0.02, 8, 24), toon(spec.hairTie || '#c85a7c'), g, { pos: [0, R * 1.0, -R * 0.2], rot: [Math.PI / 2 - 0.3, 0, 0], outline: outlineFineMat });
      for (let i = 0; i < 4; i++) part(G.torus(0.13 - i * 0.006, 0.006, 6, 20, Math.PI), lineM, g, { pos: [0, R * 1.12, -R * 0.25 + 0.17 - 0.0 * i], rot: [0, 0, i * 0.8 + 0.3], outline: false }); break;
    case 'spiky': cap(45, 1.04); strands(45, 1.04, [-40, 0, 40]); sheen(1.04, 28, -30, 0.22); for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.4; part(new THREE.ConeGeometry(0.09, 0.26, 12), m, g, { pos: [Math.sin(a) * R * 0.6, R * 0.86 + Math.cos(a) * 0.08, -R * 0.15 + Math.cos(a * 2) * 0.05], rot: [-0.3, 0, -a * 0.8] }); } break;
    case 'long': cap(64, 1.07); fringe(64, 1.07, 9, 62, 0.105, 0.2); strands(64, 1.07, [-65, -35, -10, 15, 40, 65]); sheen(1.07, 38, -34, 0.32);
      for (const sd of [-1, 1]) { part(lockGeo(), m, g, { pos: [sd * R * 0.97, -R * 0.42, -R * 0.3], scale: [0.16, 0.95, 0.22], rot: [0, 0, sd * 0.06] });
        part(lockGeo(), m, g, { pos: [sd * R * 0.97, -R * 0.12, -R * 0.12], scale: [0.07, 0.5, 0.08], rot: [0, 0, sd * 0.1] }); } // tóc mai + lọn dài hai bên
      ellipsoid(m, g, [0, -R * 0.05, -R * 0.75], [R * 0.85, R * 0.85, 0.2]); break;
    case 'side': cap(64, 1.06); strands(64, 1.06, [-45, -15, 20, 50]); sheen(1.06, 32, -32, 0.28); ellipsoid(m, g, [R * 0.55, R * 0.68, R * 0.45], [0.26, 0.11, 0.14], [0, 0.3, -0.5]);
      part(G.sphere(1, 16, 10), m, g, { pos: [R * 0.62, R * 0.58, R * 0.5], scale: [0.14, 0.07, 0.09], rot: [0, 0.4, -0.5] }); break; // mái lệch
    case 'tuft': ellipsoid(m, g, [0, R * 1.08, 0], [0.05, 0.14, 0.05]); part(G.torus(0.07, 0.022, 8, 16), m, g, { pos: [0.05, R * 1.2, 0], rot: [0, 0, 0.6] }); break; // một cọng tóc xoăn
  }
}

// mầm cây 2 lá trên đỉnh đầu (dấu hiệu riêng của nhân vật dẫn chuyện kênh); lắc theo quán tính như chỏm tóc
function buildSprout(ch, spec, R) {
  const col = spec.sprout === true ? '#5fbf4a' : spec.sprout;
  const m = toon(col, { shade: [0.7, 0.78, 0.82], fx: [0.18, 0.14, 0] }), vein = toon(shadeHex(col, 0.7), { shade: [1, 1, 1] });
  const g = new THREE.Group(); g.position.y = R * 0.96; ch.tufts.add(g);
  part(G.capsule(0.022, 0.16), m, g, { pos: [0, 0.09, 0] });
  for (const s of [-1, 1]) {
    ellipsoid(m, g, [s * 0.09, 0.2, 0], [0.1, 0.045, 0.06], [0, 0, s * 0.45]);
    part(G.sphere(1, 12, 8), vein, g, { pos: [s * 0.085, 0.202, 0.052], scale: [0.075, 0.006, 0.006], rot: [0, 0, s * 0.45], outline: false }); // gân lá
  }
}
