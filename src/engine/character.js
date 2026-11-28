import { setHandPose } from './hands.js';
// Nhân vật dựng từ thông số (spec). Mọi nhân vật dùng chung khung xương & bộ hành động.
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, makeShadow, INK } from './toon.js';
import { drawFace, FACE } from './face.js';
import { buildAdult } from './adult.js';
import { buildBold } from './bold.js';
import { buildBean } from './bean.js';
import { buildPet, PETS } from './pet.js';

const D = THREE.MathUtils.degToRad;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

export const SPEC_DEFAULT = {
  name: 'Nhân vật', skin: '#f7f2ec',
  height: 1, width: 1, head: 1,
  hair: 'short', hairColor: '#5e4033',
  eyes: 'lidded', lashes: false, brows: 'none', freckles: false, cheekLines: true,
  glasses: null, mustache: null, beard: null,
  outfit: 'coat', color: '#efe3cb', color2: '#e6b84f', tie: null, scarf: null,
  hat: null, hatColor: '#c94f3d', bow: null,
  pants: '#6a5246', shoes: '#3f2f29',
  captionColor: '#ffd34d',
  build: 'chibi',   // chibi (đầu to) | adult (tỉ lệ người trưởng thành) | bold (đầu tròn to, thân mập, viền đen đậm)
  limb: 1,          // độ dày tay chân (0.7 = mảnh kiểu stickman)
  bun: 'low',       // vị trí búi tóc (adult): low | mid | high
  pattern: null,    // hoạ tiết áo (adult): stripes | floral | dots | plaid
  legColor: null,   // màu chân (váy/quần short); mặc định = màu quần
  strands: false,   // hai lọn tóc mai rủ hai bên mặt
  offscreen: false, // nhân vật chỉ có giọng (sau cánh cửa, qua điện thoại...)
  body: 1,          // độ đậm ngôn ngữ cơ thể theo cảm xúc (0 = tắt, 0.5 = nhẹ, 1.5 = lố hơn)
  voiceFx: null     // hiệu ứng giọng: phone (qua điện thoại) | door (vọng qua cánh cửa) | radio
};

// ---------- tóc vẽ trên đầu ----------
const sideburn = A => 13 * Math.exp(-Math.pow((A - 86) / 9, 2));
const HAIRLINE = {
  short: lon => { const A = Math.abs(lon), a = D(A); let h = -3.5 + 31.5 * Math.cos(a);
    if (A < 75) { const s = Math.abs(Math.sin(D(lon + 8) * 180 / 22)); h -= 8 * Math.pow(1 - s, 2) * (1 - A / 75); }
    return h + 4 * Math.sin(D(lon)) - sideburn(A); },
  spiky: lon => { const A = Math.abs(lon), a = D(A); let h = -3.5 + 31.5 * Math.cos(a);
    if (A < 80) { const s = Math.abs(Math.sin(D(lon) * 180 / 16)); h -= 14 * Math.pow(1 - s, 3) * (1 - A / 80); }
    return h - sideburn(A); },
  curly: lon => { const A = Math.abs(lon), a = D(A); let h = -3.5 + 30 * Math.cos(a);
    if (A < 85) h -= 7 * Math.abs(Math.sin(D(lon) * 180 / 15)); return h - sideburn(A) * 0.6; },
  bob: lon => { const A = Math.abs(lon); if (A < 55) return 17 - 3 * Math.abs(Math.sin(D(lon) * 180 / 9)); return 17 - (A - 55) * 1.1; },
  long: lon => { const A = Math.abs(lon); const h = 30 - 9 * Math.exp(-Math.pow(lon / 7, 2)) - A * 0.32; return A < 70 ? h + 4 : h - (A - 70) * 0.8; },
  bun: lon => { const a = D(Math.abs(lon)); return -2 + 32 * Math.cos(a); },
  ponytail: lon => { const a = D(Math.abs(lon)); return -2 + 32 * Math.cos(a); },
  bald: null
};
// kiểu tóc mới dùng chung đường chân tóc vẽ sẵn
Object.assign(HAIRLINE, { braid: HAIRLINE.bun, twintails: HAIRLINE.bob, sidepart: HAIRLINE.short, buzz: HAIRLINE.short, topknot: HAIRLINE.short, wavy: HAIRLINE.long, pixie: HAIRLINE.short });

import { paintHairBold } from './hair.js';
export function makeHeadTexture(spec) {
  const W = 2048, H = 1024, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  g.fillStyle = spec.skin; g.fillRect(0, 0, W, H);
  const lonAt = x => { let l = (x / W - 0.25) * 360; if (l > 180) l -= 360; if (l < -180) l += 360; return l; };
  const yAt = lat => H * (0.5 - lat / 180);
  const hairDark = shadeHex(spec.hairColor, 1.25);
  g.lineCap = 'round'; g.lineJoin = 'round';
  if (spec.hair === 'bald' && spec.build === 'bold') return canvasTex(cv); // đầu trơn, không viền tóc
  if (spec.build === 'bold') { paintHairBold(g, spec, W, H); return canvasTex(cv); } // tóc vẽ 2D: mái + chân tóc
  if (spec.hair === 'bald') {
    const top = lon => { const A = Math.abs(lon); return A > 55 ? -30 + 30 * Math.min(1, (A - 55) / 45) : -31; };
    const pts = []; for (let x = 0; x <= W; x += 2) pts.push([x, yAt(top(lonAt(x)))]);
    g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
    g.lineTo(W, yAt(-34)); g.lineTo(0, yAt(-34)); g.closePath(); g.fillStyle = spec.hairColor; g.fill();
    g.strokeStyle = INK; g.lineWidth = 12; g.beginPath();
    pts.forEach((p, i) => { const A = Math.abs(lonAt(p[0])); if (A > 58) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }); g.stroke();
    // vết sáng trên đầu hói
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(W * 0.22, yAt(62), 70, 26, -0.3, 0, 7); g.fill();
  } else {
    const fn = HAIRLINE[spec.hair] || HAIRLINE.short;
    const pts = []; for (let x = 0; x <= W; x += 2) pts.push([x, yAt(fn(lonAt(x)))]);
    g.beginPath(); g.moveTo(0, 0); pts.forEach(p => g.lineTo(p[0], p[1])); g.lineTo(W, 0); g.closePath();
    g.fillStyle = spec.hairColor; g.fill();
    g.strokeStyle = hairDark; g.lineWidth = 7;
    const strands = spec.hair === 'long' || spec.hair === 'bun' || spec.hair === 'ponytail'
      ? [-150, -110, -70, -35, 35, 70, 110, 150] : [-130, -95, -55, -25, 12, 40, 70, 110, 150];
    for (const lon of strands) {
      const x = W * (0.25 + lon / 360), y0 = yAt(fn(lon)) - 30;
      g.beginPath(); g.moveTo(x, y0); g.quadraticCurveTo(x + 40 * Math.sign(lon || 1), y0 - 90, x + 10, y0 - 170); g.stroke();
    }
    g.strokeStyle = INK; g.lineWidth = 14;
    g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke();
  }
  return canvasTex(cv);
}

export function shadeHex(hex, k) { // k>1 tối hơn
  const c = new THREE.Color(hex); c.multiplyScalar(1 / k); return '#' + c.getHexString();
}

// ---------- trang phục ----------
const OUTFITS = {
  coat: { off: -0.1, pts: [[0, 0], [0.42, 0], [0.58, 0.07], [0.6, 0.2], [0.53, 0.55], [0.43, 0.85], [0.26, 1.0], [0, 1.04]] },
  suit: { off: -0.1, pts: [[0, 0], [0.4, 0], [0.55, 0.07], [0.56, 0.2], [0.51, 0.55], [0.44, 0.85], [0.26, 1.0], [0, 1.04]] },
  tshirt: { off: 0.02, pts: [[0, 0], [0.44, 0], [0.5, 0.05], [0.51, 0.15], [0.49, 0.5], [0.42, 0.78], [0.26, 0.93], [0, 0.97]], pelvis: true, shortSleeve: true },
  hoodie: { off: 0.0, pts: [[0, 0], [0.47, 0], [0.55, 0.06], [0.56, 0.18], [0.53, 0.5], [0.45, 0.8], [0.28, 0.95], [0, 0.99]], pelvis: true, hood: true },
  dress: { off: -0.32, pts: [[0, 0], [0.74, 0], [0.8, 0.05], [0.72, 0.28], [0.5, 0.62], [0.42, 0.84], [0.26, 0.99], [0, 1.03]], shortSleeve: true },
  robe: { off: -0.52, pts: [[0, 0], [0.66, 0], [0.71, 0.06], [0.65, 0.5], [0.53, 1.0], [0.44, 1.26], [0.27, 1.42], [0, 1.46]] }
};

function profileSpaced(pts) {
  return new THREE.SplineCurve(pts.map(q => new THREE.Vector2(q[0], q[1]))).getSpacedPoints(48);
}

function makeTorsoTexture(spec, O) {
  const W = 1024, H = 512, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  g.fillStyle = spec.color; g.fillRect(0, 0, W, H);
  const P = profileSpaced(O.pts), n = P.length - 1;
  // v (0 đáy -> 1 đỉnh) tại chiều cao y của profile
  const vAt = y => { for (let i = 1; i <= n; i++) if (P[i].y >= y && P[i].x > 0.05) return i / n; return 1; };
  const Y = y => H * (1 - vAt(y)); // toạ độ canvas
  const top = O.pts[O.pts.length - 1][1];
  const cx = W / 2; g.lineCap = 'round'; g.lineJoin = 'round';
  const ink = INK, c2 = spec.color2;
  const btn = (y, r = 13) => { g.fillStyle = shadeHex(spec.color, 1.7); g.strokeStyle = ink; g.lineWidth = 4; g.beginPath(); g.arc(cx, Y(y), r, 0, 7); g.fill(); g.stroke(); };
  switch (spec.outfit) {
    case 'coat': btn(0.42); btn(0.66);
      g.strokeStyle = shadeHex(spec.color, 1.3); g.lineWidth = 5;
      for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 70, Y(0.3)); g.lineTo(cx + s * 120, Y(0.3)); g.stroke(); }
      break;
    case 'suit': {
      const vy = Y(0.55), ty = Y(top - 0.02);
      g.fillStyle = '#fbf8f2'; g.beginPath(); g.moveTo(cx - 60, ty); g.lineTo(cx + 60, ty); g.lineTo(cx, vy); g.closePath(); g.fill();
      if (spec.tie) { g.fillStyle = spec.tie; g.strokeStyle = ink; g.lineWidth = 4; g.beginPath();
        g.moveTo(cx - 12, ty); g.lineTo(cx + 12, ty); g.lineTo(cx + 20, Y(0.62)); g.lineTo(cx, Y(0.52)); g.lineTo(cx - 20, Y(0.62)); g.closePath(); g.fill(); g.stroke(); }
      g.strokeStyle = ink; g.lineWidth = 6; g.beginPath(); g.moveTo(cx - 75, ty); g.lineTo(cx, vy); g.lineTo(cx + 75, ty); g.stroke();
      btn(0.42, 11); btn(0.28, 11); break;
    }
    case 'tshirt':
      g.fillStyle = c2; g.fillRect(0, Y(0.62), W, Y(0.5) - Y(0.62));
      g.fillStyle = shadeHex(spec.color, 1.25); g.fillRect(0, Y(top - 0.05), W, 10);
      break;
    case 'hoodie':
      g.strokeStyle = ink; g.lineWidth = 5; g.beginPath(); g.moveTo(cx, Y(0.02)); g.lineTo(cx, Y(top - 0.04)); g.stroke();
      g.fillStyle = shadeHex(spec.color, 1.12); g.beginPath(); g.roundRect(cx - 110, Y(0.42), 220, Y(0.12) - Y(0.42), 26); g.fill(); g.stroke();
      g.strokeStyle = '#fff'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 24, Y(top - 0.06)); g.lineTo(cx + s * 30, Y(top - 0.32)); g.stroke(); }
      break;
    case 'dress': {
      const wy = Y(0.62);
      g.fillStyle = c2; g.fillRect(0, wy - 14, W, 28);
      g.fillStyle = shadeHex(spec.color, 0.85);
      for (let x = 20; x < W; x += 70) for (let y = Y(0.5); y < H; y += 60) { g.beginPath(); g.arc(x + ((y / 60) % 2) * 35, y, 9, 0, 7); g.fill(); }
      break;
    }
    case 'robe':
      g.fillStyle = c2; g.strokeStyle = ink; g.lineWidth = 5;
      g.beginPath(); g.rect(cx - 34, Y(top - 0.02), 68, H - Y(top - 0.02)); g.fill(); g.stroke();
      g.fillStyle = shadeHex(c2, 1.25); g.fillRect(0, Y(0.95), W, 22);
      break;
  }
  return canvasTex(cv);
}

// ---------- mũ ----------
export function buildHat(spec, headGroup, R) {
  const m = toon(spec.hatColor, { shade: [0.8, 0.76, 0.8] });
  const g = new THREE.Group(); headGroup.add(g);
  switch (spec.hat) {
    case 'cap':
      ellipsoid(m, g, [0, R * 0.42, -R * 0.02], [R * 1.03, R * 0.62, R * 1.03]);
      ellipsoid(m, g, [0, R * 0.6, R * 0.72], [R * 0.62, R * 0.07, R * 0.5], [0.25, 0, 0]);
      break;
    case 'beanie':
      ellipsoid(m, g, [0, R * 0.35, 0], [R * 1.05, R * 0.72, R * 1.05]);
      part(G.torus(R * 0.99, 0.08), toon(shadeHex(spec.hatColor, 1.25)), g, { pos: [0, R * 0.42, 0], rot: [Math.PI / 2 - 0.12, 0, 0] });
      ellipsoid(toon('#fbf6ee'), g, [0, R * 1.08, 0], [0.16, 0.16, 0.16]);
      break;
    case 'tophat':
      part(G.lathe([[0, 0], [0.8, 0], [0.84, 0.035], [0.78, 0.07], [0.52, 0.09], [0.52, 0.75], [0.49, 0.8], [0, 0.8]]), m, g,
        { pos: [0, R * 0.72, -0.05], rot: [-0.12, 0, 0.08], scale: R });
      break;
    case 'straw':
      part(G.lathe([[0, 0], [1.3, 0], [1.34, 0.035], [1.24, 0.07], [0.62, 0.12], [0.6, 0.42], [0.46, 0.54], [0, 0.55]]), toon('#e9c97a'), g,
        { pos: [0, R * 0.6, 0], rot: [-0.1, 0, 0], scale: R });
      part(G.torus(R * 0.6, 0.06), toon(spec.hatColor), g, { pos: [0, R * 0.72, 0], rot: [Math.PI / 2 - 0.1, 0, 0] });
      break;
  }
  return g;
}

// ---------- nhân vật ----------
export class Character {
  constructor(id, specIn) {
    // cục bột: bỏ các mặc định của người (tóc, áo khoác, giày, mắt có mí) → chỉ những gì khai báo mới hiện
    const BEAN = (specIn.build === 'bean' || specIn.build === 'pet') ? { hair: 'none', eyes: 'dot', outfit: 'none', shoes: null, tie: null, scarf: null, hat: null, bow: null, cheekLines: false } : {};
    const spec = this.spec = { ...SPEC_DEFAULT, ...BEAN, ...specIn };
    if (spec.build === 'pet' && specIn.height == null) spec.height = (PETS[spec.pet || spec.animal] || PETS.corgi).size; // thú cưng: cỡ thật theo loài
    this.id = id;
    this.spr = { tail: new Spring(90, 6), tuftZ: new Spring(140, 7), tuftX: new Spring(140, 7), pony: new Spring(70, 5), ponyZ: new Spring(70, 5), hair: new Spring(60, 6), swX: new Spring(110, 5), swZ: new Spring(110, 5), sq: new Spring(180, 7) };
    this.prev = null;
    if (spec.build === 'adult') { buildAdult(this, spec); return; }
    if (spec.build === 'bold') { buildBold(this, spec); return; }
    if (spec.build === 'bean') { buildBean(this, spec); return; }
    if (spec.build === 'pet') { buildPet(this, spec); return; }
    this.hipH = 0.62; this.legScale = 1; this.stride = 0.55; this.lieOffset = 0;
    const R = this.R = 0.95 * spec.head;
    const root = this.root = new THREE.Group(); root.name = id;
    const scaleG = new THREE.Group(); scaleG.scale.setScalar(spec.height); root.add(scaleG);
    this.shadow = makeShadow(2.2 * Math.max(1, spec.width)); scaleG.add(this.shadow);
    const rootJ = this.rootJ = new THREE.Group(); scaleG.add(rootJ);
    const hips = this.hips = new THREE.Group(); hips.position.y = 0.62; rootJ.add(hips);
    const torso = this.torso = new THREE.Group(); hips.add(torso);

    const coatM = toon(spec.color, { shade: [0.84, 0.79, 0.78] });
    const skinM = toon(spec.skin, { shade: [0.86, 0.84, 0.89] });
    const O = OUTFITS[spec.outfit] || OUTFITS.coat;
    const top = O.off + O.pts[O.pts.length - 1][1];
    const torsoMat = toon('#ffffff', { shade: [0.84, 0.79, 0.8], map: makeTorsoTexture(spec, O) });
    part(G.lathe(O.pts), torsoMat, torso, { pos: [0, O.off, 0], scale: [spec.width, 1, spec.width] });
    if (O.pelvis) ellipsoid(toon(spec.pants), torso, [0, -0.02, 0], [0.47 * spec.width, 0.2, 0.37 * spec.width]);
    if (O.hood) ellipsoid(coatM, torso, [0, top - 0.12, -0.32], [0.42, 0.28, 0.22]);
    if (spec.scarf) {
      const sm = toon(spec.scarf, { shade: [0.84, 0.76, 0.74] });
      part(G.torus(0.3, 0.12), sm, torso, { pos: [0, top - 0.14, 0], rot: [Math.PI / 2, 0, 0], scale: [1.15 * spec.width, 1.05 * spec.width, 1] });
      this.tail = new THREE.Group(); this.tail.position.set(0.2, top - 0.18, 0.3); torso.add(this.tail);
      part(G.capsule(0.085, 0.34), sm, this.tail, { pos: [0, -0.22, 0.03], rot: [-0.2, 0, 0.18], scale: [1, 1, 0.55] });
    }

    // đầu
    const headPivot = this.headPivot = new THREE.Group(); headPivot.position.y = top - 0.09; headPivot.rotation.order = 'YXZ'; torso.add(headPivot);
    const headGroup = this.headGroup = new THREE.Group(); headGroup.position.y = R * 0.865; headPivot.add(headGroup);
    part(new THREE.SphereGeometry(R, 64, 48), toon('#ffffff', { shade: [0.86, 0.84, 0.89], map: makeHeadTexture(spec) }), headGroup);
    this.faceCv = document.createElement('canvas'); this.faceCv.width = FACE.W * FACE.SCALE; this.faceCv.height = FACE.H * FACE.SCALE;
    this.faceCtx = this.faceCv.getContext('2d');
    this.faceTex = canvasTex(this.faceCv);
    const faceGeo = new THREE.SphereGeometry(R * 1.006, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT));
    headGroup.add(new THREE.Mesh(faceGeo, flatMat(this.faceTex, { transparent: true })));
    this.faceStyle = { eyes: spec.eyes, lashes: spec.lashes, brows: spec.brows, browColor: spec.hair === 'bald' ? '#8a8a8a' : spec.hairColor,
      glasses: spec.glasses, mustache: spec.mustache, freckles: spec.freckles, cheekLines: spec.cheekLines };
    this._faceKey = '';

    // tóc 3D
    const hm = toon(spec.hairColor, { shade: [0.74, 0.72, 0.78] });
    this.tufts = new THREE.Group(); this.tufts.position.y = R * 0.9; headGroup.add(this.tufts);
    const hat = spec.hat;
    switch (spec.hair) {
      case 'short': if (!hat) {
        ellipsoid(hm, this.tufts, [0.05, 0.1, -0.05], [0.08, 0.24, 0.08], [0, 0, -0.55]);
        ellipsoid(hm, this.tufts, [-0.08, 0.06, -0.1], [0.07, 0.18, 0.07], [0.2, 0, 0.35]); } break;
      case 'spiky': if (!hat) for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2, tilt = 0.75;
        const dir = new THREE.Vector3(Math.sin(a) * Math.sin(tilt), Math.cos(tilt), Math.cos(a) * Math.sin(tilt) - 0.25).normalize();
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
        const e = new THREE.Euler().setFromQuaternion(q);
        ellipsoid(hm, this.tufts, [dir.x * 0.35, dir.y * 0.05 - 0.12, dir.z * 0.35], [0.11, 0.3, 0.11], [e.x, e.y, e.z]);
      } break;
      case 'curly': if (!hat) for (let i = 0; i < 16; i++) {
        const a = i * 2.39996, lat = D(28 + (i % 4) * 15);
        ellipsoid(hm, headGroup, [Math.sin(a) * Math.cos(lat) * R * 0.92, Math.sin(lat) * R * 0.92, Math.cos(a) * Math.cos(lat) * R * 0.92 - 0.05], [R * 0.3, R * 0.3, R * 0.3]);
      } break;
      case 'bob': ellipsoid(hm, headGroup, [0, -R * 0.12, -R * 0.13], [R * 1.07, R * 0.99, R * 1.0]); break;
      case 'long':
        ellipsoid(hm, headGroup, [0, -R * 0.1, -R * 0.14], [R * 1.06, R * 1.0, R * 1.0]);
        this.longHair = new THREE.Group(); this.longHair.position.set(0, -R * 0.35, -R * 0.55); headGroup.add(this.longHair);
        part(G.capsule(0.36, 0.7), hm, this.longHair, { pos: [0, -0.55, -0.05], scale: [1.75, 1, 0.55] });
        for (const s of [-1, 1]) part(G.capsule(0.13, 0.5), hm, headGroup, { pos: [s * R * 0.8, -R * 0.55, R * 0.12], rot: [0, 0, s * 0.08] });
        break;
      case 'bun': if (!hat) {
        ellipsoid(hm, headGroup, [0, R * 0.88, -R * 0.42], [R * 0.33, R * 0.33, R * 0.33]);
        part(G.torus(R * 0.24, 0.05, 8, 24), toon(spec.color2), headGroup, { pos: [0, R * 0.72, -R * 0.33], rot: [-0.9, 0, 0] });
      } break;
      case 'ponytail':
        ellipsoid(toon(spec.color2), headGroup, [0, R * 0.38, -R * 0.96], [0.1, 0.1, 0.1]);
        this.pony = new THREE.Group(); this.pony.position.set(0, R * 0.38, -R * 1.0); headGroup.add(this.pony);
        part(G.capsule(0.15, 0.55), hm, this.pony, { pos: [0, -0.38, -0.12], rot: [0.35, 0, 0] });
        break;
    }
    if (spec.strands) for (const s of [-1, 1]) part(G.capsule(0.07, 0.55), hm, headGroup, { pos: [s * R * 0.84, -R * 0.12, R * 0.3], rot: [0.15, 0, s * 0.12] });
    if (hat) buildHat(spec, headGroup, R);
    if (spec.bow) {
      const bm = toon(spec.bow, { shade: [0.82, 0.74, 0.78] }), bg = new THREE.Group();
      bg.position.set(R * 0.55, R * 0.72, R * 0.1); bg.rotation.z = -0.5; headGroup.add(bg);
      ellipsoid(bm, bg, [-0.13, 0, 0], [0.15, 0.1, 0.07], [0, 0, 0.3]); ellipsoid(bm, bg, [0.13, 0, 0], [0.15, 0.1, 0.07], [0, 0, -0.3]);
      ellipsoid(bm, bg, [0, 0, 0.02], [0.06, 0.06, 0.06]);
    }
    if (spec.beard) ellipsoid(toon(spec.beard, { shade: [0.85, 0.84, 0.88] }), headGroup, [0, -R * 0.62, R * 0.42], [R * 0.55, R * 0.42, R * 0.38]);

    // tay
    const sleeveM = coatM, foreM = O.shortSleeve ? skinM : coatM;
    const shoulderY = top - 0.16, sw = 0.46 * spec.width, lb = spec.limb;
    const makeArm = side => {
      const shoulder = new THREE.Group(); shoulder.position.set(side * sw, shoulderY, 0); torso.add(shoulder);
      part(G.capsule(+(0.115 * lb).toFixed(3), 0.24), sleeveM, shoulder, { pos: [0, -0.17, 0] });
      const elbow = new THREE.Group(); elbow.position.y = -0.34; shoulder.add(elbow);
      part(G.capsule(+(0.105 * lb).toFixed(3), 0.2), foreM, elbow, { pos: [0, -0.13, 0] });
      if (!O.shortSleeve) part(G.torus(+(0.1 * lb).toFixed(3), 0.04, 10, 24), toon(shadeHex(spec.color, 1.08)), elbow, { pos: [0, -0.27, 0], rot: [Math.PI / 2, 0, 0] });
      const hand = new THREE.Group(); hand.position.y = -0.38; elbow.add(hand);
      part(G.sphere(0.15), skinM, hand, { scale: [1, 1.05, 0.9] });
      part(G.sphere(0.065, 20, 14), skinM, hand, { pos: [-side * 0.07, 0.04, 0.11] });
      return { shoulder, elbow, hand, baseY: shoulderY };
    };
    this.armA = makeArm(-1); this.armB = makeArm(1);
    // điện thoại cầm tay phải màn hình (ẩn/hiện theo kịch bản)
    this.phone = new THREE.Group(); this.phone.position.set(-0.02, -0.05, 0.16); this.phone.rotation.set(-1.2, 0, 0); this.armB.hand.add(this.phone);
    part(G.box(0.2, 0.36, 0.035, 0.02), toon('#1f2228'), this.phone);
    this.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.17, 0.31), glowMat('#cfe0ff')); this.phoneScreen.position.z = -0.02; this.phoneScreen.rotation.y = Math.PI; this.phone.add(this.phoneScreen);
    this.phone.visible = false;
    // chân (có đầu gối)
    const pantsM = toon(spec.pants, { shade: [0.76, 0.74, 0.8] }), shoeM = toon(spec.shoes, { shade: [0.75, 0.75, 0.8] });
    const makeLeg = side => {
      const hip = new THREE.Group(); hip.position.set(side * 0.22 * spec.width, 0, 0); hips.add(hip);
      part(G.capsule(+(0.15 * lb).toFixed(3), 0.1), pantsM, hip, { pos: [0, -0.13, 0] });
      const knee = new THREE.Group(); knee.position.y = -0.26; hip.add(knee);
      part(G.capsule(+(0.14 * lb).toFixed(3), 0.1), pantsM, knee, { pos: [0, -0.08, 0] });
      ellipsoid(shoeM, knee, [0, -0.24, 0.07], [0.2, 0.12, 0.27]);
      return { hip, knee };
    };
    this.legA = makeLeg(-1); this.legB = makeLeg(1);

    // chuyển động phụ
    this.spr = { tail: new Spring(90, 6), tuftZ: new Spring(140, 7), tuftX: new Spring(140, 7), pony: new Spring(70, 5), ponyZ: new Spring(70, 5), hair: new Spring(60, 6), swX: new Spring(110, 5), swZ: new Spring(110, 5), sq: new Spring(180, 7) };
    this.prev = null;
  }

  setPlacement(x, z, yaw, visible) {
    this.root.position.set(x, 0, z); this.root.rotation.y = yaw; this.root.visible = visible;
  }

  applyPose(P) {
    this.rootJ.position.y = P.rootY + this.lieOffset * clamp(-P.rootPitch / (Math.PI / 2), 0, 1);
    const sq = P.squash, ix = 1 / Math.sqrt(sq); this.rootJ.scale.set(ix, sq, ix);
    this.rootJ.rotation.set(P.rootPitch, P.rootRotY, 0);
    let hy = this.hipH + P.hipsY * this.legScale;
    if (P.hipAbsW > 0) hy += (P.hipAbs - hy) * P.hipAbsW;
    if (P.hipFracW > 0) hy += (P.hipFrac * this.hipH - hy) * P.hipFracW;
    this.hips.position.y = hy;
    this.torso.rotation.set(P.leanX, P.torsoY, P.lean);
    this.headPivot.rotation.set(P.headX, P.headY, P.headZ);
    const A = this.armA, B = this.armB;
    A.shoulder.position.y = B.shoulder.position.y = A.baseY + P.shrug;
    A.shoulder.rotation.set(P.aSx, P.aSy, P.aSz); A.elbow.rotation.set(P.aE, 0, P.aEz); A.hand.rotation.z = P.aHz;
    B.shoulder.rotation.set(P.bSx, P.bSy, P.bSz); B.elbow.rotation.set(P.bE, 0, P.bEz); B.hand.rotation.z = P.bHz;
    this.legA.hip.rotation.x = P.aLeg; this.legB.hip.rotation.x = P.bLeg;
    this.legA.knee.rotation.x = P.aKnee; this.legB.knee.rotation.x = P.bKnee;
    const s = 1 - clamp(P.rootY / 1.6, 0, 0.55);
    this.shadow.scale.setScalar(s); this.shadow.material.opacity = s;
    this.shadow.position.y = 0.004 - 0; this.shadow.visible = true;
    if (this.limbs) for (const f of this.limbs) f();
  }

  /** Chuyển động phụ: khăn, chỏm tóc, đuôi tóc lắc theo quán tính */
  secondary(P, dt, time, moveSpeed = 0) {
    const pv = this.prev || P;
    const vy = (P.rootY - pv.rootY) / dt, vhz = (P.headZ - pv.headZ) / dt, vhy = (P.headY - pv.headY) / dt, vhx = (P.headX - pv.headX) / dt;
    this.prev = { ...P };
    // co giãn: bật lên thì dãn dài, rơi xuống / tiếp đất thì nén bẹp (lò xo trên vận tốc rơi)
    if (this.spr.sq) { const sq = this.spr.sq.step(clamp(vy * 0.07, -0.2, 0.2), dt); const sy = 1 + sq, sxz = 1 - sq * 0.55;
      this.rootJ.scale.set(this.rootJ.scale.x * sxz, this.rootJ.scale.y * sy, this.rootJ.scale.z * sxz); }
    if (this.tail) { this.tail.rotation.x = this.spr.tail.step(clamp(-vy * 0.12 + moveSpeed * 0.15, -0.7, 0.9) + Math.sin(time * 1.4) * 0.04, dt); this.tail.rotation.z = -P.lean * 2; }
    if (this.wag) this.wag.rotation.y = Math.sin(time * (7 + moveSpeed * 6)) * (0.32 + moveSpeed * 0.3); // thú cưng: đuôi vẫy ngang
    this.tufts.rotation.z = this.spr.tuftZ.step(clamp(-vhz * 0.25 - vhy * 0.1, -0.6, 0.6), dt);
    this.tufts.rotation.x = this.spr.tuftX.step(clamp(vy * 0.1, -0.5, 0.5), dt);
    if (this.pony) { this.pony.rotation.x = this.spr.pony.step(clamp(-P.headX * 0.8 + vy * 0.1 + moveSpeed * 0.2 - vhx * 0.1, -0.6, 1.0), dt);
      this.pony.rotation.z = this.spr.ponyZ.step(clamp(-vhy * 0.25 - P.headZ, -0.8, 0.8), dt); }
    if (this.hairSway) { // tóc mái & lọn tóc lắc theo quán tính đầu (lò xo mềm)
      this.hairSway.rotation.x = this.spr.swX.step(clamp(-vhx * 0.05 + vy * 0.035 + moveSpeed * 0.03, -0.12, 0.12), dt);
      this.hairSway.rotation.z = this.spr.swZ.step(clamp(-vhz * 0.06 - vhy * 0.02, -0.12, 0.12), dt); }
    if (this.longHair) this.longHair.rotation.x = this.spr.hair.step(clamp(-P.headX * 0.9 - P.leanX + moveSpeed * 0.1, -0.5, 0.8), dt);
  }
  resetSecondary() { for (const s of Object.values(this.spr)) { s.x = 0; s.v = 0; } this.prev = null; }

  setFace(F, time) {
    let key = '';
    for (const k in F) key += F[k].toFixed(3) + ',';
    if (F.tear > 0.05 || F.sweat > 0.05 || F.drops > 0.05 || F.heart > 0.5 || F.spiral > 0.5 || F.star > 0.5 || F.vein > 0.05 || F.tearStream > 0.05 || F.shock > 0.5 || F.melt > 0.5 || F.teary > 0.05 || F.grit > 0.5) key += time.toFixed(2);
    if (key === this._faceKey) return;
    this._faceKey = key;
    drawFace(this.faceCtx, F, this.faceStyle, time);
    this.faceTex.needsUpdate = true; if (this.browTex) this.browTex.needsUpdate = true;
  }

  /** Dáng bàn tay (chuyển mượt) */
  updateHands(a, b, rate = 0.25) { if (this.armA?.rig) setHandPose(this.armA.rig, a, rate); if (this.armB?.rig) setHandPose(this.armB.rig, b, rate); }

  headWorld(out = new THREE.Vector3()) { return this.headGroup.getWorldPosition(out); }
}

export class Spring {
  constructor(k = 120, d = 9) { this.x = 0; this.v = 0; this.k = k; this.d = d; }
  step(target, dt) { const a = this.k * (target - this.x) - this.d * this.v; this.v += a * dt; this.x += this.v * dt; return this.x; }
}
