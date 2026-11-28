import { fabricDetails } from './clothes.js';
// Nhân vật tỉ lệ NGƯỜI TRƯỞNG THÀNH (build=adult): đầu ~1/4 chiều cao, cổ, vai, tay chân dài,
// tóc 3D có khối + lọn tóc, trang phục nhiều lớp/chi tiết. Dùng chung khung xương & bộ chuyển động với chibi.
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, makeShadow, INK } from './toon.js';
import { FACE } from './face.js';
import { makeHeadTexture, shadeHex, buildHat } from './character.js';

const D = THREE.MathUtils.degToRad;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- dáng thân theo trang phục (bán kính, độ cao so với khớp hông) ----------
const UPPER = [[0.28, 0.22], [0.26, 0.42], [0.29, 0.64], [0.335, 0.84], [0.345, 0.93], [0.3, 1.0], [0.15, 1.06], [0, 1.075]];
export const OUTFITS = {
  shirt: { pts: [[0, -0.14], [0.27, -0.14], [0.3, -0.08], ...UPPER], sleeve: 'long', collar: 'shirt', pelvis: true },
  tshirt: { pts: [[0, -0.12], [0.28, -0.12], [0.3, -0.06], ...UPPER], sleeve: 'short', collar: 'crew', pelvis: true },
  hoodie: { pts: [[0, -0.2], [0.31, -0.2], [0.33, -0.12], [0.3, 0.05], ...UPPER.map(([r, y]) => [r * 1.06, y])], sleeve: 'long', loose: 1.15, collar: 'hood', pelvis: true },
  cardigan: { pts: [[0, -0.44], [0.33, -0.44], [0.345, -0.36], [0.31, -0.1], ...UPPER.map(([r, y]) => [r * 1.04, y])], sleeve: 'long', loose: 1.14, collar: 'shawl', pelvis: true },
  aoba: { pts: [[0, -0.36], [0.34, -0.36], [0.35, -0.28], [0.31, -0.05], ...UPPER.map(([r, y]) => [r * 1.03, y])], sleeve: 'long', loose: 1.12, collar: 'mandarin', pelvis: true, widePants: true },
  bo: { pts: [[0, -0.22], [0.31, -0.22], [0.32, -0.14], [0.3, 0.02], ...UPPER.map(([r, y]) => [r * 1.03, y])], sleeve: 'long', loose: 1.08, collar: 'shirt', pelvis: true },
  dress: { pts: [[0, -0.74], [0.56, -0.74], [0.58, -0.68], [0.42, -0.25], [0.29, 0.14], ...UPPER], sleeve: 'short', collar: 'crew', bareLegs: true },
  suit: { pts: [[0, -0.32], [0.31, -0.32], [0.33, -0.24], [0.3, -0.02], ...UPPER.map(([r, y]) => [r * 1.04, y])], sleeve: 'long', collar: 'lapel', pelvis: true },
  robe: { pts: [[0, -1.27], [0.5, -1.27], [0.52, -1.2], [0.38, -0.4], [0.3, 0], ...UPPER], sleeve: 'long', loose: 1.2, collar: 'mandarin' },
  // --- bổ sung ---
  jacket: { pts: [[0, -0.18], [0.31, -0.18], [0.33, -0.11], [0.3, 0.04], ...UPPER.map(([r, y]) => [r * 1.06, y])], sleeve: 'long', loose: 1.16, collar: 'stand', pelvis: true },
  trench: { pts: [[0, -0.8], [0.43, -0.8], [0.45, -0.72], [0.34, -0.22], [0.3, 0.04], ...UPPER.map(([r, y]) => [r * 1.06, y])], sleeve: 'long', loose: 1.16, collar: 'lapel' },
  uniform: { pts: [[0, -0.56], [0.46, -0.56], [0.48, -0.5], [0.35, -0.14], [0.28, 0.1], ...UPPER], sleeve: 'short', collar: 'shirt', bareLegs: true, skirt: true },
  skirt: { pts: [[0, -0.62], [0.47, -0.62], [0.49, -0.56], [0.36, -0.16], [0.28, 0.1], ...UPPER], sleeve: 'long', loose: 1.06, collar: 'crew', bareLegs: true, skirt: true },
  vest: { pts: [[0, -0.16], [0.29, -0.16], [0.31, -0.09], ...UPPER], sleeve: 'long', collar: 'shirt', collarFrom: 'color2', sleeveFrom: 'color2', pelvis: true },
  apron: { pts: [[0, -0.42], [0.31, -0.42], [0.32, -0.34], [0.3, -0.06], ...UPPER], sleeve: 'long', collar: 'shirt', pelvis: true },
  // --- hoàng gia / tôn giáo / miền Tây ---
  royal: { pts: [[0, -0.5], [0.37, -0.5], [0.385, -0.42], [0.32, -0.1], ...UPPER.map(([r, y]) => [r * 1.05, y])], sleeve: 'long', loose: 1.14, collar: 'stand', pelvis: true },
  gown: { pts: [[0, -1.27], [0.68, -1.27], [0.7, -1.2], [0.54, -0.62], [0.34, -0.08], [0.27, 0.22], [0.26, 0.42], [0.29, 0.64], [0.335, 0.84], [0.345, 0.93], [0.3, 1.0], [0.15, 1.06], [0, 1.075]], sleeve: 'long', loose: 1.22, collar: 'crew' },
  cassock: { pts: [[0, -1.27], [0.5, -1.27], [0.52, -1.2], [0.39, -0.4], [0.31, 0], ...UPPER.map(([r, y]) => [r * 1.03, y])], sleeve: 'long', loose: 1.18, collar: 'mandarin' },
  kasaya: { pts: [[0, -1.2], [0.54, -1.2], [0.56, -1.12], [0.42, -0.4], [0.32, 0], ...UPPER.map(([r, y]) => [r * 1.05, y])], sleeve: 'short', loose: 1.3 },
  western: { pts: [[0, -0.16], [0.29, -0.16], [0.31, -0.09], ...UPPER.map(([r, y]) => [r * 1.03, y])], sleeve: 'long', loose: 1.06, collar: 'shirt', pelvis: true }
};
export const ALIAS = { coat: 'cardigan' };

function spaced(pts) { return new THREE.SplineCurve(pts.map(q => new THREE.Vector2(q[0], q[1]))).getSpacedPoints(48); }

// ---------- ảnh vải áo ----------
// ym: ánh xạ độ cao (dùng khi kiểu dựng khác co giãn dáng áo, vd build=bold)
export function torsoTexture(spec, O, kind, ym = y => y) {
  const W = 1024, H = 1024, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const g = cv.getContext('2d'), P = spaced(O.pts.map(([r, y]) => [r, ym(y)])), n = P.length - 1;
  const vAt = y0 => { const y = ym(y0); for (let i = 1; i <= n; i++) if (P[i].y >= y && P[i].x > 0.05) return i / n; return 1; };
  const Y = y => H * (1 - vAt(y)), cx = W / 2, c1 = spec.color, c2 = spec.color2, dark = shadeHex(c1, 1.35), light = shadeHex(c1, 0.85);
  const bottom = O.pts[0][1], top = 1.04;
  g.fillStyle = c1; g.fillRect(0, 0, W, H); g.lineCap = 'round'; g.lineJoin = 'round';
  // hoạ tiết
  const pat = spec.pattern;
  if (pat === 'stripes') { g.fillStyle = shadeHex(c2, 1); g.globalAlpha = 0.55; for (let y = 0; y < H; y += 30) g.fillRect(0, y, W, 9); g.globalAlpha = 1; }
  if (pat === 'plaid') { g.globalAlpha = 0.35; g.fillStyle = c2; for (let x = 0; x < W; x += 64) g.fillRect(x, 0, 16, H); for (let y = 0; y < H; y += 64) g.fillRect(0, y, W, 16); g.globalAlpha = 1; }
  if (pat === 'stars') { // sao & trăng vàng (áo phù thuỷ)
    let s = 3; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    g.fillStyle = spec.patternColor || '#ffd84a';
    for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * H, rr = 10 + r() * 14; g.beginPath();
      for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? rr * 0.45 : rr; k ? g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q) : g.moveTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
      g.fill(); }
    for (let i = 0; i < 8; i++) { const x = r() * W, y = r() * H; g.beginPath(); g.arc(x, y, 22, 0, 7); g.fill(); g.fillStyle = c1; g.beginPath(); g.arc(x + 10, y - 6, 20, 0, 7); g.fill(); g.fillStyle = spec.patternColor || '#ffd84a'; }
  }
  if (pat === 'dots') { g.fillStyle = c2; for (let y = 10; y < H; y += 46) for (let x = ((y / 46) % 2) * 23; x < W; x += 46) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } }
  if (pat === 'floral') {
    let s = 7; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < 160; i++) { const x = r() * W, y = r() * H, rr = 9 + r() * 6;
      g.fillStyle = c2; for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2; g.beginPath(); g.ellipse(x + Math.cos(a) * rr * 0.8, y + Math.sin(a) * rr * 0.8, rr * 0.6, rr * 0.4, a, 0, 7); g.fill(); }
      g.fillStyle = '#f3d36b'; g.beginPath(); g.arc(x, y, rr * 0.35, 0, 7); g.fill(); }
  }
  const btn = (x, y, r = 11, col = dark) => { g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.arc(x, Y(y), r, 0, 7); g.fill(); g.stroke(); };
  const rib = (y0, y1, col) => { g.fillStyle = col; g.fillRect(0, Y(y1), W, Y(y0) - Y(y1)); g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 3; for (let x = 0; x < W; x += 12) { g.beginPath(); g.moveTo(x, Y(y1)); g.lineTo(x, Y(y0)); g.stroke(); } };
  const pocket = (x, y0, y1, w) => { g.strokeStyle = 'rgba(30,20,15,.6)'; g.lineWidth = 4; g.beginPath(); g.roundRect(x - w / 2, Y(y1), w, Y(y0) - Y(y1), 10); g.stroke(); g.fillStyle = 'rgba(0,0,0,.07)'; g.fill(); };
  switch (kind) {
    case 'cardigan': {
      g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 4; for (let x = 0; x < W; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); } // len dệt
      const hw = 40;
      g.fillStyle = c2; g.fillRect(cx - hw, 0, hw * 2, Y(bottom) + 5); // áo thun bên trong
      g.fillStyle = shadeHex(c2, 1.15); g.fillRect(cx - hw, Y(0.02), hw * 2, 8);
      for (const s of [-1, 1]) { g.fillStyle = light; g.fillRect(cx + s * hw - (s < 0 ? 22 : 0), 0, 22, H); g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.moveTo(cx + s * hw, 0); g.lineTo(cx + s * hw, H); g.stroke(); }
      rib(bottom, bottom + 0.09, light);
      for (const y of [0.62, 0.42, 0.22, 0.02]) btn(cx - hw - 11, y, 9);
      for (const s of [-1, 1]) pocket(cx + s * 120, bottom + 0.13, bottom + 0.3, 110);
      break;
    }
    case 'shirt': case 'bo': {
      g.strokeStyle = 'rgba(30,20,15,.55)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, H); g.stroke();
      for (let y = 0.85; y > bottom + 0.05; y -= 0.17) btn(cx + 9, y, 8, light);
      if (kind === 'shirt' && spec.tie) { // cà vạt nới lỏng, lệch sang một bên
        g.save(); g.translate(cx + 6, Y(0.93)); g.rotate(0.12); g.fillStyle = spec.tie; g.strokeStyle = INK; g.lineWidth = 4;
        g.beginPath(); g.moveTo(-16, 0); g.lineTo(16, 0); g.lineTo(9, 22); g.lineTo(-9, 22); g.closePath(); g.fill(); g.stroke();
        g.beginPath(); g.moveTo(-9, 22); g.lineTo(9, 22); g.lineTo(22, Y(0.4) - Y(0.93)); g.lineTo(0, Y(0.34) - Y(0.93)); g.lineTo(-22, Y(0.4) - Y(0.93)); g.closePath(); g.fill(); g.stroke();
        g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 6; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(-14, 60 + k * 50); g.lineTo(14, 40 + k * 50); g.stroke(); }
        g.restore(); }
      if (kind === 'shirt') { pocket(cx + 85, 0.66, 0.8, 70); g.fillStyle = '#3a2f2a'; g.fillRect(0, Y(-0.03), W, Y(-0.1) - Y(-0.03)); g.fillStyle = '#c9a95a'; g.fillRect(cx - 18, Y(-0.03), 36, Y(-0.1) - Y(-0.03)); }
      else for (const s of [-1, 1]) pocket(cx + s * 110, bottom + 0.06, bottom + 0.2, 90);
      break;
    }
    case 'tshirt':
      g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 6; g.beginPath(); g.arc(cx, Y(1.03) - 60, 95, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke();
      if (!pat) { g.fillStyle = c2; g.beginPath(); g.arc(cx, Y(0.6), 60, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 4; g.stroke(); }
      break;
    case 'hoodie':
      pocket(cx, 0.02, 0.32, 230); rib(bottom, bottom + 0.08, dark);
      g.strokeStyle = '#f4f1ec'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 26, Y(1.0)); g.lineTo(cx + s * 32, Y(0.75)); g.stroke(); }
      break;
    case 'aoba':
      g.strokeStyle = 'rgba(30,20,15,.5)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, H); g.stroke();
      for (let y = 0.88; y > bottom + 0.05; y -= 0.15) btn(cx, y, 9, '#e8dcc0');
      for (const s of [-1, 1]) pocket(cx + s * 120, bottom + 0.06, bottom + 0.22, 100);
      g.fillStyle = c2; g.fillRect(0, Y(bottom + 0.025), W, 10);
      break;
    case 'dress':
      g.fillStyle = c2; g.fillRect(0, Y(0.3), W, Y(0.22) - Y(0.3));
      g.strokeStyle = 'rgba(0,0,0,.12)'; g.lineWidth = 6; for (let x = 0; x < W; x += 48) { g.beginPath(); g.moveTo(x, Y(0.2)); g.lineTo(x, H); g.stroke(); }
      break;
    case 'suit': {
      const vy = Y(0.5), ty = Y(top);
      g.fillStyle = '#fbf8f2'; g.beginPath(); g.moveTo(cx - 55, ty); g.lineTo(cx + 55, ty); g.lineTo(cx, vy); g.closePath(); g.fill();
      if (spec.tie) { g.fillStyle = spec.tie; g.beginPath(); g.moveTo(cx - 10, ty); g.lineTo(cx + 10, ty); g.lineTo(cx + 16, Y(0.55)); g.lineTo(cx, Y(0.48)); g.lineTo(cx - 16, Y(0.55)); g.closePath(); g.fill(); }
      g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.moveTo(cx - 70, ty); g.lineTo(cx, vy); g.lineTo(cx + 70, ty); g.stroke();
      btn(cx, 0.35, 9); btn(cx, 0.2, 9); pocket(cx - 110, 0.02, 0.1, 90); pocket(cx + 110, 0.02, 0.1, 90);
      break;
    }
    case 'robe':
      g.fillStyle = c2; g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.rect(cx - 30, Y(top), 60, H); g.fill(); g.stroke();
      break;
    case 'jacket': { // áo khoác kéo khoá, sọc hai bên
      g.fillStyle = c2; for (const s of [-1, 1]) g.fillRect(cx + s * 175 - 14, 0, 28, H);
      g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, H); g.stroke();
      g.lineWidth = 3; for (let y = Y(top); y < H; y += 14) { g.beginPath(); g.moveTo(cx - 7, y); g.lineTo(cx + 7, y); g.stroke(); }
      g.fillStyle = '#c9ccd2'; g.fillRect(cx - 7, Y(0.92), 14, 28);
      rib(bottom, bottom + 0.07, dark);
      g.strokeStyle = 'rgba(30,20,15,.6)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx + 70, Y(0.7)); g.lineTo(cx + 130, Y(0.58)); g.stroke();
      break;
    }
    case 'trench': { // măng tô: 2 hàng nút, đai lưng
      for (const y of [0.78, 0.58, 0.38]) { btn(cx - 45, y, 10); btn(cx + 45, y, 10); }
      g.fillStyle = dark; g.fillRect(0, Y(0.26), W, Y(0.17) - Y(0.26));
      g.fillStyle = '#c9a95a'; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.rect(cx - 22, Y(0.27), 44, Y(0.16) - Y(0.27)); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(30,20,15,.5)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Y(0.16)); g.lineTo(cx, H); g.stroke();
      for (const s of [-1, 1]) pocket(cx + s * 130, 0.0, 0.12, 100);
      break;
    }
    case 'uniform': case 'skirt': { // phần trên: áo; phần dưới thắt lưng: chân váy xếp ly màu quần
      const wy = Y(0.1);
      g.fillStyle = spec.pants; g.fillRect(0, wy, W, H - wy);
      g.strokeStyle = 'rgba(0,0,0,.22)'; g.lineWidth = 5; for (let x = 0; x < W; x += 40) { g.beginPath(); g.moveTo(x, wy); g.lineTo(x + 6, H); g.stroke(); }
      g.fillStyle = shadeHex(spec.pants, 1.25); g.fillRect(0, wy - 10, W, 20);
      if (kind === 'uniform') {
        g.strokeStyle = 'rgba(30,20,15,.4)'; g.lineWidth = 3; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, wy); g.stroke();
        g.fillStyle = c2; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.moveTo(cx - 12, Y(1.0)); g.lineTo(cx + 12, Y(1.0)); g.lineTo(cx + 18, Y(0.5)); g.lineTo(cx, Y(0.42)); g.lineTo(cx - 18, Y(0.5)); g.closePath(); g.fill(); g.stroke();
        pocket(cx + 90, 0.66, 0.8, 70); g.fillStyle = c2; g.beginPath(); g.arc(cx + 90, Y(0.74), 12, 0, 7); g.fill();
      }
      break;
    }
    case 'vest': { // gile len khoác ngoài sơ mi
      g.fillStyle = c2; g.beginPath(); g.moveTo(cx - 95, Y(top)); g.lineTo(cx + 95, Y(top)); g.lineTo(cx, Y(0.6)); g.closePath(); g.fill();
      g.strokeStyle = shadeHex(c1, 0.8); g.lineWidth = 16; g.beginPath(); g.moveTo(cx - 95, Y(top)); g.lineTo(cx, Y(0.6)); g.lineTo(cx + 95, Y(top)); g.stroke();
      g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.moveTo(cx - 103, Y(top)); g.lineTo(cx, Y(0.58)); g.lineTo(cx + 103, Y(top)); g.stroke();
      if (spec.tie) { g.fillStyle = spec.tie; g.beginPath(); g.moveTo(cx - 9, Y(1.0)); g.lineTo(cx + 9, Y(1.0)); g.lineTo(cx + 12, Y(0.66)); g.lineTo(cx - 12, Y(0.66)); g.closePath(); g.fill(); }
      rib(bottom, bottom + 0.09, light);
      break;
    }
    case 'royal': { // áo chẽn hoàng gia: viền vàng ở gấu & nẹp ngực, hàng khuy vàng, thắt lưng
      const gd = spec.trim || '#f0c23b';
      g.fillStyle = gd; g.fillRect(0, Y(bottom + 0.07), W, Y(bottom) - Y(bottom + 0.07) + 4);
      g.fillStyle = c2; g.fillRect(cx - 34, 0, 68, H);
      g.strokeStyle = gd; g.lineWidth = 10; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 34, 0); g.lineTo(cx + s * 34, H); g.stroke(); }
      for (let y = 0.92; y > bottom + 0.1; y -= 0.13) { g.strokeStyle = gd; g.lineWidth = 6; g.beginPath(); g.moveTo(cx - 70, Y(y)); g.lineTo(cx + 70, Y(y)); g.stroke(); btn(cx - 70, y, 9, gd); btn(cx + 70, y, 9, gd); }
      if (spec.belt !== false) { g.fillStyle = spec.beltColor || '#3a2418'; g.fillRect(0, Y(0.1), W, Y(0.0) - Y(0.1)); g.fillStyle = gd; g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.roundRect(cx - 34, Y(0.12), 68, Y(-0.02) - Y(0.12), 8); g.fill(); g.stroke(); }
      break;
    }
    case 'gown': { // váy dạ hội: thân trên ôm, đai eo, chân váy xếp nếp có viền ren
      const wy = Y(0.2);
      g.fillStyle = spec.skirtColor || c1; g.fillRect(0, wy, W, H - wy);
      g.strokeStyle = 'rgba(0,0,0,.13)'; g.lineWidth = 10; for (let x = 0; x < W; x += 56) { g.beginPath(); g.moveTo(x + 8, wy + 10); g.quadraticCurveTo(x + 28, (wy + H) / 2, x - 10, H); g.stroke(); }
      g.fillStyle = c2; g.fillRect(0, wy - 16, W, 32);
      g.fillStyle = spec.trim || '#fbf6ee'; for (let x = 0; x < W; x += 36) { g.beginPath(); g.arc(x + 18, Y(bottom + 0.05), 20, Math.PI, 0); g.fill(); } g.fillRect(0, Y(bottom + 0.05), W, H);
      g.fillStyle = c2; g.beginPath(); g.moveTo(cx - 80, Y(0.95)); g.quadraticCurveTo(cx, Y(0.7), cx + 80, Y(0.95)); g.lineTo(cx + 60, wy); g.lineTo(cx - 60, wy); g.closePath(); g.globalAlpha = 0.6; g.fill(); g.globalAlpha = 1;
      if (spec.waistBow) { g.fillStyle = spec.waistBow; g.beginPath(); g.ellipse(cx - 38, wy, 40, 24, 0.3, 0, 7); g.ellipse(cx + 38, wy, 40, 24, -0.3, 0, 7); g.fill(); g.beginPath(); g.arc(cx, wy, 16, 0, 7); g.fill(); }
      break;
    }
    case 'cassock': { // áo chùng giáo hoàng: hàng khuy dọc, đai lưng bản to có tua
      g.strokeStyle = 'rgba(30,20,15,.3)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, H); g.stroke();
      for (let y = 0.95; y > bottom + 0.05; y -= 0.1) btn(cx, y, 5, spec.buttons || shadeHex(c1, 1.1));
      g.fillStyle = c2; g.fillRect(0, Y(0.16), W, Y(0.02) - Y(0.16));
      g.fillRect(cx + 70, Y(0.04), 60, Y(-0.55) - Y(0.04)); g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(cx + 70, Y(0.04), 60, Y(-0.55) - Y(0.04));
      g.fillStyle = spec.trim || '#f0c23b'; g.fillRect(cx + 70, Y(-0.5), 60, 14);
      break;
    }
    case 'kasaya': { // cà sa: vải quấn chéo qua vai trái, nếp gấp, ô vá (điền) vuông
      g.fillStyle = c2; g.beginPath(); g.moveTo(cx - 170, 0); g.lineTo(cx - 40, 0); g.lineTo(cx + 260, H * 0.62); g.lineTo(cx + 260, H); g.lineTo(cx + 120, H); g.closePath(); g.fill();
      g.strokeStyle = shadeHex(c1, 1.25); g.lineWidth = 5;
      for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(cx - 150 + i * 22, 0); g.lineTo(cx + 140 + i * 22, H); g.stroke(); }
      g.strokeStyle = 'rgba(80,30,0,.25)'; g.lineWidth = 3; for (let y = 0; y < H; y += 120) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } for (let x = 0; x < W; x += 120) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
      break;
    }
    case 'western': { // sơ mi + gile da mở, túi, thắt lưng khoá to
      g.strokeStyle = 'rgba(30,20,15,.45)'; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Y(top)); g.lineTo(cx, H); g.stroke();
      for (let y = 0.85; y > 0.15; y -= 0.15) btn(cx + 8, y, 7, '#f4efe4');
      for (const s of [-1, 1]) {
        g.fillStyle = c2; g.beginPath(); g.moveTo(cx + s * 60, Y(top)); g.lineTo(cx + s * 34, Y(0.55)); g.lineTo(cx + s * 40, Y(bottom)); g.lineTo(cx + s * 330, Y(bottom)); g.lineTo(cx + s * 330, Y(top)); g.closePath(); g.fill();
        g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.moveTo(cx + s * 60, Y(top)); g.lineTo(cx + s * 34, Y(0.55)); g.lineTo(cx + s * 40, Y(bottom)); g.stroke();
        g.strokeStyle = 'rgba(255,255,255,.35)'; g.setLineDash([10, 10]); g.lineWidth = 3; g.beginPath(); g.moveTo(cx + s * 72, Y(top)); g.lineTo(cx + s * 48, Y(0.55)); g.lineTo(cx + s * 54, Y(bottom)); g.stroke(); g.setLineDash([]);
        pocket(cx + s * 120, 0.18, 0.3, 80);
      }
      g.fillStyle = spec.beltColor || '#4a2c18'; g.fillRect(0, Y(0.04), W, Y(-0.08) - Y(0.04));
      g.fillStyle = '#d9b14a'; g.strokeStyle = INK; g.lineWidth = 4; g.beginPath(); g.roundRect(cx - 46, Y(0.07), 92, Y(-0.11) - Y(0.07), 12); g.fill(); g.stroke();
      g.strokeStyle = '#8a6a1f'; g.lineWidth = 3; g.beginPath(); g.ellipse(cx, Y(-0.02), 26, 16, 0, 0, 7); g.stroke();
      break;
    }
    case 'apron': { // tạp dề
      g.fillStyle = c2; g.strokeStyle = INK; g.lineWidth = 4;
      g.beginPath(); g.moveTo(cx - 70, Y(0.78)); g.lineTo(cx + 70, Y(0.78)); g.lineTo(cx + 85, Y(0.3)); g.lineTo(cx + 150, Y(0.24)); g.lineTo(cx + 150, H); g.lineTo(cx - 150, H); g.lineTo(cx - 150, Y(0.24)); g.lineTo(cx - 85, Y(0.3)); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = shadeHex(c2, 1.4); g.lineWidth = 8; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 62, Y(0.78)); g.lineTo(cx + s * 95, Y(top)); g.stroke(); }
      g.fillStyle = shadeHex(c2, 1.4); g.fillRect(0, Y(0.27), cx - 150, 14); g.fillRect(cx + 150, Y(0.27), W, 14);
      pocket(cx, 0.02, 0.17, 140);
      break;
    }
  }
  fabricDetails(g, W, H, Y, cx, c1, bottom, kind, top); // nếp gấp, đường may, chỉ khâu, sợi dệt
  // --- chi tiết vẽ đè, dùng cho mọi kiểu áo ---
  if (spec.sash) { // dải băng chéo từ vai phải xuống hông trái, có viền
    g.save(); g.translate(cx, Y(0.5)); g.rotate(-0.62);
    g.fillStyle = spec.sash; g.fillRect(-W, -34, W * 2, 68);
    g.fillStyle = spec.sashTrim || '#f0c23b'; g.fillRect(-W, -34, W * 2, 8); g.fillRect(-W, 26, W * 2, 8); g.restore();
  }
  if (spec.medals) for (let i = 0; i < spec.medals; i++) { // huân chương: dải ruy băng + đồng tiền vàng
    const x = cx - 150 + i * 46, y = Y(0.72);
    for (const [k, c] of [[0, spec.sash || '#c9262f'], [1, '#fbf6ee'], [2, '#2f6bd6']]) { g.fillStyle = c; g.fillRect(x - 15 + k * 10, y - 36, 10, 34); }
    g.fillStyle = '#f0c23b'; g.strokeStyle = INK; g.lineWidth = 3; g.beginPath(); g.arc(x, y + 14, 16, 0, 7); g.fill(); g.stroke();
  }
  if (spec.badge) { // sao cảnh sát trưởng trên ngực trái
    const x = cx + 120, y = Y(0.68); g.fillStyle = spec.badge; g.strokeStyle = INK; g.lineWidth = 4; g.beginPath();
    for (let k = 0; k < 12; k++) { const a = -Math.PI / 2 + k * Math.PI / 6, q = k % 2 ? 22 : 50; k ? g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q) : g.moveTo(x + Math.cos(a) * q, y + Math.sin(a) * q); }
    g.closePath(); g.fill(); g.stroke(); for (let k = 0; k < 6; k++) { const a = -Math.PI / 2 + k * Math.PI / 3; g.beginPath(); g.arc(x + Math.cos(a) * 50, y + Math.sin(a) * 50, 6, 0, 7); g.fill(); g.stroke(); }
  }
  return canvasTex(cv);
}

// ---------- lọn tóc bám theo mặt cầu đầu ----------
function strand(parent, mat, R, lat, lon, len, w, th, tilt = 0, lift = 1.0, hang = 0.42) { // hang: tâm lọn cách điểm gắn bao nhiêu (0.42 = bám da đầu, ~0.95 = rủ hẳn xuống từ điểm gắn)
  const la = D(lat), lo = D(lon);
  const n = V(Math.sin(lo) * Math.cos(la), Math.sin(la), Math.cos(lo) * Math.cos(la));
  const d = V(Math.sin(lo) * Math.sin(la), -Math.cos(la), Math.cos(lo) * Math.sin(la)).applyAxisAngle(n, tilt);
  const s = V().crossVectors(d, n);
  const e = new THREE.Euler().setFromRotationMatrix(new THREE.Matrix4().makeBasis(s, d, n));
  const pos = n.clone().multiplyScalar(R * lift).addScaledVector(d, len * hang);
  return part(G.sphere(1, 24, 16), mat, parent, { pos: [pos.x, pos.y, pos.z], rot: [e.x, e.y, e.z], scale: [w, len, th] });
}

export function buildHair(ch, spec, hg, R) {
  const hm = toon(spec.hairColor, { shade: [0.72, 0.7, 0.78] }), style = spec.hair;
  if (style === 'bald') return;
  if (spec.hat && ['cap', 'beanie', 'tophat', 'cowboy', 'pirate', 'wizard', 'mitre', 'helmet'].includes(spec.hat) && !['long', 'wavy', 'braid', 'ponytail', 'twintails'].includes(style)) { // đội mũ: chỉ giữ tóc lộ ra dưới vành
    for (const s of [-1, 1]) strand(hg, hm, R, 4, s * 84, R * 0.42, R * 0.12, R * 0.07, 0, 1.0);
    return;
  }
  const shell = (cy = 0.1, cz = -0.2, sx = 1.08, sy = 1.05, sz = 1.08) => ellipsoid(hm, hg, [0, R * cy, R * cz], [R * sx, R * sy, R * sz]);
  switch (style) {
    case 'bun': {
      shell(0.12, -0.3, 1.06, 1.04, 1.06);
      if (spec.fringe !== false) for (let i = 0; i < 5; i++) strand(hg, hm, R, 44 - i * 1.2, -50 + i * 15, R * 0.42, R * 0.19, R * 0.1, 0.55, 1.02); // mái lệch ngắn, cao
      const bp = { low: [0, -0.25, -1.08], mid: [0, 0.2, -1.12], high: [0, 0.88, -0.62] }[spec.bun] || [0, -0.25, -1.08];
      const bun = new THREE.Group(); bun.position.set(bp[0] * R, bp[1] * R, bp[2] * R); hg.add(bun);
      ellipsoid(hm, bun, [0, 0, 0], [R * 0.4, R * 0.36, R * 0.36]);
      ellipsoid(hm, bun, [R * 0.22, R * 0.14, -R * 0.1], [R * 0.2, R * 0.18, R * 0.18]);
      ellipsoid(hm, bun, [-R * 0.2, -R * 0.12, -R * 0.12], [R * 0.18, R * 0.16, R * 0.16]);
      const tie = part(G.torus(R * 0.24, 0.022, 8, 24), toon(spec.accent || spec.color2), hg, { pos: [bp[0] * R * 0.78, bp[1] * R * 0.78, bp[2] * R * 0.78] });
      tie.position.set(bp[0] * R * 0.8, bp[1] * R * 0.8, bp[2] * R * 0.8); tie.lookAt(V(bp[0], bp[1], bp[2]).multiplyScalar(10)); // hướng ra ngoài
      ch.pony = null;
      break;
    }
    case 'long': {
      shell(0.08, -0.26, 1.1, 1.06, 1.1);
      for (const s of [-1, 1]) for (let i = 0; i < 3; i++) strand(hg, hm, R, 42, s * (10 + i * 15), R * 0.45, R * 0.2, R * 0.11, -s * 0.45, 1.02);
      ch.longHair = new THREE.Group(); ch.longHair.position.set(0, -R * 0.2, -R * 0.62); hg.add(ch.longHair);
      part(G.capsule(R * 0.62, R * 2.0), hm, ch.longHair, { pos: [0, -R * 1.05, -R * 0.05], scale: [1.35, 1, 0.42] });
      for (const s of [-1, 1]) strand(hg, hm, R, -6, s * 80, R * 1.5, R * 0.24, R * 0.14, -s * 0.08, 1.02, 0.95);
      break;
    }
    case 'bob': {
      shell(-0.08, -0.3, 1.16, 1.1, 1.1);
      for (let i = 0; i < 6; i++) strand(hg, hm, R, 42, -40 + i * 16, R * 0.44, R * 0.2, R * 0.11, 0, 1.02);
      break;
    }
    case 'curly': {
      shell(0.12, -0.18, 1.06, 1.04, 1.06);
      let k = 0;
      for (let lat = 10; lat <= 80; lat += 17) for (let lon = -180; lon < 180; lon += 34 - lat * 0.15) {
        if (lat < 40 && Math.abs(lon) < 62) continue; // chừa mặt
        const la = D(lat), lo = D(lon + (k++ % 2) * 9);
        ellipsoid(hm, hg, [Math.sin(lo) * Math.cos(la) * R * 1.02, Math.sin(la) * R * 1.02 + R * 0.06, Math.cos(lo) * Math.cos(la) * R * 1.02 - R * 0.1], [R * 0.3, R * 0.28, R * 0.3]);
      }
      for (let i = 0; i < 4; i++) ellipsoid(hm, hg, [(-0.45 + i * 0.3) * R, R * 0.78, R * 0.42], [R * 0.24, R * 0.2, R * 0.2]);
      break;
    }
    case 'ponytail': {
      shell();
      for (let i = 0; i < 5; i++) strand(hg, hm, R, 42, -40 + i * 18, R * 0.42, R * 0.2, R * 0.1, 0.2, 1.02);
      ellipsoid(toon(spec.accent || spec.color2), hg, [0, R * 0.35, -R * 1.02], [R * 0.16, R * 0.16, R * 0.16]);
      ch.pony = new THREE.Group(); ch.pony.position.set(0, R * 0.35, -R * 1.06); hg.add(ch.pony);
      part(G.capsule(R * 0.22, R * 1.2), hm, ch.pony, { pos: [0, -R * 0.75, -R * 0.15], rot: [0.3, 0, 0] });
      break;
    }
    case 'spiky': {
      shell(0.14, -0.22, 1.07, 1.06, 1.07);
      for (let i = 0; i < 7; i++) strand(hg, hm, R, 42 - (i % 2) * 6, -55 + i * 18, R * 0.5, R * 0.18, R * 0.12, (i - 3) * 0.12, 1.06);
      break;
    }
    case 'braid': { // tết bím một dải sau lưng
      shell(0.12, -0.26, 1.06, 1.04, 1.07);
      if (spec.fringe !== false) for (let i = 0; i < 6; i++) strand(hg, hm, R, 42, -45 + i * 18, R * 0.42, R * 0.18, R * 0.1, 0.1 * (i - 2.5), 1.02);
      ch.longHair = new THREE.Group(); ch.longHair.position.set(0, -R * 0.35, -R * 0.95); hg.add(ch.longHair);
      for (let i = 0; i < 7; i++) { const k = 1 - i * 0.08; ellipsoid(hm, ch.longHair, [(i % 2 ? 0.05 : -0.05) * R, -R * (0.15 + i * 0.36), -R * 0.05 * i], [R * 0.24 * k, R * 0.24, R * 0.2 * k], [0.15, 0, (i % 2 ? 0.35 : -0.35)]); }
      part(G.torus(R * 0.12, 0.018, 8, 16), toon(spec.accent || spec.color2), ch.longHair, { pos: [0, -R * 2.62, -R * 0.35], rot: [Math.PI / 2 - 0.2, 0, 0] });
      ellipsoid(hm, ch.longHair, [0, -R * 2.85, -R * 0.38], [R * 0.13, R * 0.22, R * 0.11]);
      break;
    }
    case 'twintails': { // buộc hai bên
      shell(0.1, -0.2, 1.08, 1.05, 1.08);
      for (let i = 0; i < 6; i++) strand(hg, hm, R, 42, -40 + i * 16, R * 0.44, R * 0.19, R * 0.1, 0, 1.02);
      for (const s of [-1, 1]) {
        const tg = new THREE.Group(); tg.position.set(s * R * 0.92, R * 0.2, -R * 0.25); tg.rotation.z = s * 0.25; hg.add(tg);
        ellipsoid(toon(spec.accent || spec.color2), tg, [0, 0, 0], [R * 0.12, R * 0.12, R * 0.12]);
        part(G.capsule(R * 0.22, R * 1.0), hm, tg, { pos: [s * R * 0.08, -R * 0.75, 0] });
        ellipsoid(hm, tg, [s * R * 0.12, -R * 1.35, R * 0.03], [R * 0.16, R * 0.25, R * 0.16]);
      }
      break;
    }
    case 'sidepart': { // nam, rẽ ngôi lệch, mái vuốt sang
      shell(0.16, -0.22, 1.07, 1.07, 1.08);
      for (let i = 0; i < 4; i++) strand(hg, hm, R, 50 - i * 2, -30 + i * 20, R * 0.62, R * 0.26, R * 0.13, 1.25, 1.04);
      for (const s of [-1, 1]) strand(hg, hm, R, 2, s * 84, R * 0.36, R * 0.1, R * 0.06, 0, 1.0);
      break;
    }
    case 'buzz': { // đầu đinh
      shell(0.1, -0.18, 1.03, 1.03, 1.03);
      break;
    }
    case 'topknot': { // nam búi củ tỏi, hai bên cắt ngắn
      shell(0.2, -0.2, 1.04, 1.04, 1.05);
      ellipsoid(hm, hg, [0, R * 0.95, -R * 0.4], [R * 0.32, R * 0.28, R * 0.3]);
      part(G.torus(R * 0.18, 0.016, 8, 16), toon('#2a2220'), hg, { pos: [0, R * 0.82, -R * 0.33], rot: [-0.7, 0, 0] });
      for (let i = 0; i < 3; i++) strand(hg, hm, R, 52, -22 + i * 22, R * 0.4, R * 0.22, R * 0.12, 0.9, 1.05);
      break;
    }
    case 'wavy': { // tóc dài gợn sóng
      shell(0.08, -0.26, 1.11, 1.07, 1.1);
      for (let i = 0; i < 5; i++) strand(hg, hm, R, 42, -42 + i * 15, R * 0.45, R * 0.2, R * 0.11, 0.35, 1.02);
      ch.longHair = new THREE.Group(); ch.longHair.position.set(0, -R * 0.2, -R * 0.6); hg.add(ch.longHair);
      part(G.capsule(R * 0.66, R * 1.8), hm, ch.longHair, { pos: [0, -R * 1.0, -R * 0.05], scale: [1.4, 1, 0.45] });
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) strand(hg, hm, R, -4 - k * 6, s * (74 + k * 12), R * (1.45 - k * 0.15), R * 0.2, R * 0.13, -s * (0.12 - k * 0.1), 1.03, 0.95);
      break;
    }
    case 'pixie': { // nữ tóc tém, mái dài lệch một bên
      shell(0.12, -0.22, 1.07, 1.06, 1.08);
      strand(hg, hm, R, 44, -30, R * 0.62, R * 0.32, R * 0.13, 1.0, 1.04);
      for (let i = 0; i < 3; i++) strand(hg, hm, R, 42, 0 + i * 20, R * 0.5, R * 0.22, R * 0.12, 0.7, 1.03);
      for (const s of [-1, 1]) strand(hg, hm, R, 4, s * 82, R * 0.5, R * 0.14, R * 0.08, -s * 0.2, 1.0);
      break;
    }
    default: { // short (nam)
      shell(0.14, -0.22, 1.07, 1.06, 1.08);
      for (let i = 0; i < 4; i++) strand(hg, hm, R, 40, -36 + i * 22, R * 0.42, R * 0.24, R * 0.12, 0.55, 1.03);
      for (const s of [-1, 1]) strand(hg, hm, R, 2, s * 84, R * 0.4, R * 0.1, R * 0.06, 0, 1.0);
    }
  }
  if (spec.strands) for (const s of [-1, 1]) strand(hg, hm, R, 12, s * 64, R * 0.62, R * 0.05, R * 0.04, s * 0.06, 1.0);
}

// ---------- dựng nhân vật ----------
export function buildAdult(ch, spec) {
  const R = ch.R = 0.4 * spec.head, Wd = spec.width, lb = spec.limb;
  const kind = ALIAS[spec.outfit] || spec.outfit, O = OUTFITS[kind] || OUTFITS.shirt;
  ch.hipH = 1.38; ch.legScale = ch.hipH / 0.62; ch.stride = 0.95; ch.lieOffset = -0.22;

  const root = ch.root = new THREE.Group(); root.name = ch.id;
  const scaleG = new THREE.Group(); scaleG.scale.setScalar(spec.height); root.add(scaleG);
  ch.shadow = makeShadow(1.5 * Wd); scaleG.add(ch.shadow);
  const rootJ = ch.rootJ = new THREE.Group(); scaleG.add(rootJ);
  const hips = ch.hips = new THREE.Group(); hips.position.y = ch.hipH; rootJ.add(hips);
  const torso = ch.torso = new THREE.Group(); hips.add(torso);

  const skinM = toon(spec.skin, { shade: [0.86, 0.84, 0.89] });
  const clothM = toon(spec.color, { shade: [0.82, 0.78, 0.8] }), clothDark = toon(shadeHex(spec.color, 1.18), { shade: [0.82, 0.78, 0.8] });
  const pantsM = toon(spec.pants, { shade: [0.76, 0.74, 0.8] }), shoeM = toon(spec.shoes, { shade: [0.75, 0.75, 0.8] });

  // thân
  const tMat = toon('#ffffff', { shade: [0.82, 0.78, 0.82], map: torsoTexture(spec, O, kind) });
  part(G.lathe(O.pts, 56), tMat, torso, { scale: [Wd, 1, Wd * 0.74] });
  if (O.pelvis) ellipsoid(pantsM, torso, [0, -0.06, 0], [0.26 * Wd, 0.17, 0.19 * Wd]);
  part(G.capsule(0.068, 0.12), skinM, torso, { pos: [0, 1.1, 0.01] });
  // cổ áo
  switch (O.collar) {
    case 'shirt': for (const s of [-1, 1]) ellipsoid(O.collarFrom === 'color2' ? toon(spec.color2) : kind === 'bo' ? clothM : toon(shadeHex(spec.color, 0.95)), torso, [s * 0.075, 1.0, 0.13], [0.09, 0.03, 0.065], [0.65, 0, s * 0.55]); break;
    case 'crew': part(G.torus(0.105, 0.024, 8, 28), clothDark, torso, { pos: [0, 1.04, 0.015], rot: [Math.PI / 2 + 0.25, 0, 0], scale: [Wd, 0.85, 1] }); break;
    case 'mandarin': part(G.torus(0.09, 0.03, 8, 28), clothDark, torso, { pos: [0, 1.08, 0.01], rot: [Math.PI / 2 + 0.15, 0, 0] }); break;
    case 'stand': part(G.torus(0.12, 0.045, 8, 28), clothDark, torso, { pos: [0, 1.04, 0.0], rot: [Math.PI / 2 + 0.1, 0, 0], scale: [Wd, 0.9, 1] }); break;
    case 'hood':
      ellipsoid(clothM, torso, [0, 1.0, -0.2], [0.26 * Wd, 0.17, 0.14]);
      for (const s of [-1, 1]) part(G.capsule(0.012, 0.2), toon('#f4f1ec'), torso, { pos: [s * 0.05, 0.86, 0.255], rot: [-0.15, 0, s * 0.06], outline: false });
      break;
    case 'shawl': for (const s of [-1, 1]) ellipsoid(toon(shadeHex(spec.color, 0.9)), torso, [s * 0.075 * Wd, 0.82, 0.215 * Wd], [0.045, 0.24, 0.03], [-0.25, 0, s * 0.18]); break;
    case 'lapel': for (const s of [-1, 1]) ellipsoid(clothDark, torso, [s * 0.1 * Wd, 0.82, 0.22 * Wd], [0.05, 0.2, 0.03], [-0.2, 0, -s * 0.35]); break;
  }
  if (spec.scarf) part(G.torus(0.13, 0.06), toon(spec.scarf), torso, { pos: [0, 1.04, 0.01], rot: [Math.PI / 2, 0, 0], scale: [1.15 * Wd, 1, 1] });

  // tay
  const loose = O.loose || 1, sY = 0.9, sX = 0.33 * Wd;
  const sleeveM = O.sleeveFrom === 'color2' ? toon(spec.color2, { shade: [0.82, 0.78, 0.8] }) : clothM, cuffM = O.sleeveFrom === 'color2' ? toon(shadeHex(spec.color2, 1.15)) : clothDark;
  const makeArm = side => {
    const shoulder = new THREE.Group(); shoulder.position.set(side * sX, sY, 0); torso.add(shoulder);
    ellipsoid(sleeveM, shoulder, [0, -0.02, 0], [0.1 * loose, 0.1 * loose, 0.1 * loose]);
    if (O.sleeve === 'short') { part(G.capsule(+(0.088 * loose).toFixed(3), 0.12), sleeveM, shoulder, { pos: [0, -0.12, 0] }); part(G.capsule(+(0.06 * lb).toFixed(3), 0.36), skinM, shoulder, { pos: [0, -0.28, 0] }); }
    else part(G.capsule(+(0.075 * lb * loose).toFixed(3), 0.38), sleeveM, shoulder, { pos: [0, -0.25, 0] });
    const elbow = new THREE.Group(); elbow.position.y = -0.5; shoulder.add(elbow);
    if (O.sleeve === 'short') part(G.capsule(+(0.055 * lb).toFixed(3), 0.34), skinM, elbow, { pos: [0, -0.21, 0] });
    else { part(G.capsule(+(0.066 * lb * loose).toFixed(3), 0.32), sleeveM, elbow, { pos: [0, -0.2, 0] }); part(G.torus(+(0.062 * loose).toFixed(3), 0.022, 8, 20), cuffM, elbow, { pos: [0, -0.39, 0], rot: [Math.PI / 2, 0, 0] }); }
    const hand = new THREE.Group(); hand.position.y = -0.48; elbow.add(hand);
    part(G.sphere(0.072, 24, 16), skinM, hand, { scale: [0.95, 1.25, 0.72] });
    part(G.sphere(0.03, 16, 10), skinM, hand, { pos: [-side * 0.05, 0.03, 0.04] });
    return { shoulder, elbow, hand, baseY: sY };
  };
  ch.armA = makeArm(-1); ch.armB = makeArm(1);
  ch.phone = new THREE.Group(); ch.phone.position.set(-0.01, -0.04, 0.08); ch.phone.rotation.set(-1.2, 0, 0); ch.armB.hand.add(ch.phone);
  part(G.box(0.1, 0.19, 0.02, 0.012), toon('#1f2228'), ch.phone);
  ch.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.085, 0.165), glowMat('#cfe0ff')); ch.phoneScreen.position.z = -0.012; ch.phoneScreen.rotation.y = Math.PI; ch.phone.add(ch.phoneScreen);
  ch.phone.visible = false;

  // chân
  const legM = O.bareLegs ? toon(spec.legColor || spec.skin, { shade: [0.86, 0.84, 0.89] }) : pantsM, wide = O.widePants ? 1.3 : 1;
  const makeLeg = side => {
    const hip = new THREE.Group(); hip.position.set(side * 0.125 * Wd, -0.04, 0); hips.add(hip);
    part(G.capsule(+((O.bareLegs ? 0.075 : 0.1 * wide) * lb).toFixed(3), 0.46), legM, hip, { pos: [0, -0.32, 0] });
    const knee = new THREE.Group(); knee.position.y = -0.64; hip.add(knee);
    part(G.capsule(+((O.bareLegs ? 0.062 : 0.085 * wide) * lb).toFixed(3), 0.44), legM, knee, { pos: [0, -0.3, 0] });
    if (!O.bareLegs) part(G.torus(+(0.085 * wide).toFixed(3), 0.02, 8, 20), toon(shadeHex(spec.pants, 1.2)), knee, { pos: [0, -0.56, 0], rot: [Math.PI / 2, 0, 0] });
    ellipsoid(shoeM, knee, [0, -0.66, 0.06], [0.095, 0.07, 0.19]);
    return { hip, knee };
  };
  ch.legA = makeLeg(-1); ch.legB = makeLeg(1);

  // đầu
  const headPivot = ch.headPivot = new THREE.Group(); headPivot.position.y = 1.12; headPivot.rotation.order = 'YXZ'; torso.add(headPivot);
  const hg = ch.headGroup = new THREE.Group(); hg.position.y = R * 0.92; headPivot.add(hg);
  part(new THREE.SphereGeometry(R, 64, 48), toon('#ffffff', { shade: [0.86, 0.84, 0.89], map: makeHeadTexture(spec) }), hg, { scale: [0.94, 1.04, 0.96] });
  ch.faceCv = document.createElement('canvas'); ch.faceCv.width = FACE.W * FACE.SCALE; ch.faceCv.height = FACE.H * FACE.SCALE;
  ch.faceCtx = ch.faceCv.getContext('2d'); ch.faceTex = canvasTex(ch.faceCv);
  const faceGeo = new THREE.SphereGeometry(R * 1.006, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT));
  const face = new THREE.Mesh(faceGeo, flatMat(ch.faceTex, { transparent: true })); face.scale.set(0.94, 1.04, 0.96); hg.add(face);
  ch.faceStyle = { eyes: spec.eyes, lashes: spec.lashes, brows: spec.brows === 'none' ? 'thin' : spec.brows, browColor: spec.hair === 'bald' ? '#8a8a8a' : shadeHex(spec.hairColor, 1.1),
    glasses: spec.glasses, mustache: spec.mustache, freckles: spec.freckles, cheekLines: false, mature: true };
  ch._faceKey = '';
  if (!['long', 'bob', 'wavy'].includes(spec.hair)) for (const s of [-1, 1]) ellipsoid(skinM, hg, [s * R * 0.92, -R * 0.06, -R * 0.02], [R * 0.13, R * 0.22, R * 0.1], [0, s * 0.3, 0]);
  ch.tufts = new THREE.Group(); hg.add(ch.tufts);
  buildHair(ch, spec, hg, R);
  if (spec.hat) buildHat(spec, hg, R);
  if (spec.beard) ellipsoid(toon(spec.beard), hg, [0, -R * 0.66, R * 0.4], [R * 0.5, R * 0.38, R * 0.36]);
}
