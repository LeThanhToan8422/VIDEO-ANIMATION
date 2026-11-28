// Nhân vật 2D "búp bê giấy" vẽ bằng canvas: thân hạt đậu, đầu to, tay chân dây bún, mặt vẽ tự do (dùng chung bộ tham số mặt với engine 3D).
// Toạ độ cục bộ: gốc = giữa hai bàn chân trên mặt đất, y âm = lên trên. Chiều cao đầu ~ -340.
export const INK = '#1b1410';
export const LW = { v: 7 }; // độ dày nét viền (px thiết kế), runtime chỉnh theo độ zoom
const TAU = Math.PI * 2;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

const hexRgb = h => { h = String(h).replace('#', ''); if (h.length === 3) h = h.split('').map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
export const shade = (h, k) => `rgb(${hexRgb(h).map(v => clamp(Math.round(v * k), 0, 255)).join(',')})`;
const mixc = (h, h2, k) => { const a = hexRgb(h), b = hexRgb(h2); return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * k)).join(',')})`; };

// ---------- loài ----------
const ANI = {
  pig:    { skin: '#f7b9c3', ear: 'pig', earCol: '#f09aa8', snout: '#ee8b9b', limb: '#f09aa8', tail: 'curl' },
  wolf:   { skin: '#8d95a1', ear: 'wolf', earIn: '#4a4452', muzzle: '#e8ecf1', nose: '#25202a', limb: '#6b727d', tail: 'bush', tailTip: '#e8ecf1' },
  cat:    { skin: '#f0b46c', ear: 'tri', earIn: '#f5aaa8', muzzle: '#fff0d8', nose: '#ee8f8f', limb: '#f0b46c', tail: 'long' },
  dog:    { skin: '#d9a46a', ear: 'floppy', earCol: '#8f5a30', muzzle: '#f8e6c8', nose: '#352826', limb: '#d9a46a', tail: 'short' },
  rabbit: { skin: '#fbf6f0', ear: 'tall', earIn: '#f6b8c4', muzzle: '#ffffff', nose: '#f2a0aa', limb: '#fbf6f0', tail: 'puff' },
  bear:   { skin: '#a9754c', ear: 'round', earIn: '#e8cca2', muzzle: '#e8cca2', nose: '#352826', limb: '#a9754c', tail: 'puff' },
  panda:  { skin: '#ffffff', ear: 'round', earCol: '#2c2c30', nose: '#2c2c30', limb: '#2c2c30', tail: 'puff' },
  fox:    { skin: '#ee8a3c', ear: 'wolf', earIn: '#fff0dc', muzzle: '#fff4e4', nose: '#2c2022', limb: '#ee8a3c', tail: 'bush', tailTip: '#fff4e4' },
};

// ---------- nét vẽ cơ bản ----------
function fs(g, fill, w = LW.v) { if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = w; g.strokeStyle = INK; g.stroke(); }
function noodle(g, pts, col, w) {
  g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
  if (pts.length === 3) g.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.lineWidth = w + LW.v * 1.5; g.strokeStyle = INK; g.stroke();
  g.lineWidth = w; g.strokeStyle = col; g.stroke();
}
function poly(g, pts, fill, w) { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); fs(g, fill, w); }

/** tay 2 đốt: IK từ vai tới đích (ox ra ngoài, oy xuống), khuỷu ưu tiên hướng ra ngoài/xuống */
function arm(g, side, sx, sy, ox, oy, col, hand) {
  const L1 = 56, L2 = 56, tx = ox * side, ty = oy;
  let d = Math.hypot(tx, ty); const reach = L1 + L2 - 1; const k = d > reach ? reach / d : 1; const X = tx * k, Y = ty * k; d = Math.max(8, Math.hypot(X, Y));
  const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, L1 * L1 - a * a)), ux = X / d, uy = Y / d;
  const px = ux * a, py = uy * a; let n1 = [-uy, ux], n2 = [uy, -ux];
  const sc = n => n[0] * side * 0.8 + n[1]; const n = sc(n1) > sc(n2) ? n1 : n2; // chọn pháp tuyến hướng ra ngoài/xuống
  const ex = px + n[0] * h, ey = py + n[1] * h;
  noodle(g, [[sx, sy], [sx + ex, sy + ey], [sx + X, sy + Y]], col, 13);
  g.beginPath(); g.arc(sx + X, sy + Y, 15, 0, TAU); fs(g, hand, LW.v * 0.9);
  return [sx + X, sy + Y];
}

// ---------- đồ vật cầm tay ----------
function drawItem(g, name, x, y, side, t) {
  g.save(); g.translate(x, y);
  switch (name) {
    case 'paper': case 'notebook': case 'book': {
      g.rotate(side * 0.12); g.beginPath(); g.roundRect(-34, -74, 68, 84, 5); fs(g, name === 'book' ? '#7aa7d9' : '#fffdf5');
      if (name !== 'book') { g.strokeStyle = '#9a8f80'; g.lineWidth = 3; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-24, -58 + i * 11); g.lineTo(i === 5 ? 6 : 24, -58 + i * 11); g.stroke(); } }
      break; }
    case 'pen': g.rotate(0.5 * side); g.beginPath(); g.roundRect(-5, -50, 10, 62, 4); fs(g, '#e24a4a', LW.v * 0.7); poly(g, [[-5, -50], [5, -50], [0, -62]], '#fff', LW.v * 0.6); break;
    case 'tea': case 'chen': g.beginPath(); g.moveTo(-20, -46); g.lineTo(20, -46); g.lineTo(14, 14); g.lineTo(-14, 14); g.closePath(); fs(g, '#f3d9b1', LW.v * 0.8);
      g.fillStyle = '#5a3a28'; for (const [a, b] of [[-8, 2], [4, 6], [-2, -4], [8, -6], [-9, -10]]) { g.beginPath(); g.arc(a, b, 4.5, 0, TAU); g.fill(); }
      g.beginPath(); g.moveTo(4, -46); g.lineTo(14, -78); g.lineWidth = 8; g.strokeStyle = '#ff8aa0'; g.stroke(); break;
    case 'phone': g.beginPath(); g.roundRect(-16, -48, 32, 58, 6); fs(g, '#2b3140', LW.v * 0.7); break;
    case 'bowl': g.beginPath(); g.moveTo(-28, -18); g.quadraticCurveTo(0, 36, 28, -18); g.closePath(); fs(g, '#fff6df', LW.v * 0.8); break;
    default: g.beginPath(); g.arc(0, -20, 14, 0, TAU); fs(g, '#cfd8e3', LW.v * 0.7);
  }
  g.restore();
}

// ---------- tai / đuôi ----------
function drawEars(g, A, skin) {
  const c = A.earCol || skin;
  for (const s of [-1, 1]) {
    g.save(); g.scale(s, 1);
    switch (A.ear) {
      case 'pig': poly(g, [[44, -325], [104, -352], [98, -285]], c); poly(g, [[56, -318], [90, -336], [88, -298]], A.snout || '#e77c8e', 0.001); break;
      case 'wolf': poly(g, [[34, -326], [66, -430], [102, -312]], skin); poly(g, [[50, -334], [68, -396], [88, -322]], A.earIn || '#4a4452', 0.001); break;
      case 'tri': poly(g, [[34, -326], [70, -396], [100, -316]], skin); poly(g, [[52, -334], [70, -372], [86, -324]], A.earIn || '#f5aaa8', 0.001); break;
      case 'tall': g.beginPath(); g.ellipse(46, -398, 26, 76, 0.12, 0, TAU); fs(g, skin); g.beginPath(); g.ellipse(46, -398, 12, 56, 0.12, 0, TAU); g.fillStyle = A.earIn; g.fill(); break;
      case 'floppy': g.beginPath(); g.ellipse(100, -270, 28, 62, -0.25, 0, TAU); fs(g, c); break;
      case 'round': g.beginPath(); g.arc(76, -326, 34, 0, TAU); fs(g, c); if (A.earIn) { g.beginPath(); g.arc(76, -326, 17, 0, TAU); g.fillStyle = A.earIn; g.fill(); } break;
    }
    g.restore();
  }
}
function drawTail(g, A, skin, wag) {
  g.save(); g.translate(-48, -112); g.rotate(wag);
  switch (A.tail) {
    case 'curl': g.beginPath(); for (let a = 0; a < 9; a += 0.4) { const r = 4 + a * 2.6; g.lineTo(-14 - Math.cos(a) * r, -Math.sin(a) * r); } g.lineWidth = 13; g.strokeStyle = INK; g.stroke(); g.lineWidth = 7; g.strokeStyle = A.earCol; g.stroke(); break;
    case 'bush': g.beginPath(); g.moveTo(0, -6); g.quadraticCurveTo(-64, -80, -104, -34); g.quadraticCurveTo(-78, 10, 0, 20); g.closePath(); fs(g, skin);
      g.save(); g.clip(); g.fillStyle = A.tailTip; g.beginPath(); g.arc(-104, -34, 36, 0, TAU); g.fill(); g.restore(); g.beginPath(); g.moveTo(0, -6); g.quadraticCurveTo(-64, -80, -104, -34); g.quadraticCurveTo(-78, 10, 0, 20); g.closePath(); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke(); break;
    case 'long': g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(-70, -10, -70, -90); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 12; g.strokeStyle = skin; g.stroke(); break;
    default: g.beginPath(); g.arc(-12, -4, 20, 0, TAU); fs(g, A.tail === 'puff' ? '#fff' : skin);
  }
  g.restore();
}

// ---------- mắt / mày / miệng ----------
function drawEye(g, cx, cy, R, F, side, skin, tNow, look) {
  const eo = clamp(F.eyeOpen, 0, 1.2);
  if (F.xeyes > 0.5) { g.lineWidth = LW.v * 1.4; g.strokeStyle = INK; g.beginPath(); g.moveTo(cx - R, cy - R); g.lineTo(cx + R, cy + R); g.moveTo(cx + R, cy - R); g.lineTo(cx - R, cy + R); g.stroke(); return; }
  if (F.spiral > 0.5) { g.beginPath(); g.arc(cx, cy, R * 1.05, 0, TAU); fs(g, '#fff'); g.beginPath(); for (let a = 0; a < 15; a += 0.25) { const r = a * R * 0.07, an = a + tNow * 9 * side; g.lineTo(cx + Math.cos(an) * r, cy + Math.sin(an) * r); } g.lineWidth = LW.v * 0.8; g.strokeStyle = INK; g.stroke(); return; }
  if (F.heart > 0.5) { g.save(); g.translate(cx, cy); const s = R * 1.15 * (1 + 0.08 * Math.sin(tNow * 12)); g.beginPath(); g.moveTo(0, s * 0.8); g.bezierCurveTo(-s * 1.5, -s * 0.2, -s * 0.5, -s * 1.1, 0, -s * 0.35); g.bezierCurveTo(s * 0.5, -s * 1.1, s * 1.5, -s * 0.2, 0, s * 0.8); fs(g, '#ff4d6d'); g.restore(); return; }
  if (F.star > 0.5) { g.save(); g.translate(cx, cy); g.rotate(tNow * 2); g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? R * 0.5 : R * 1.2, a = -Math.PI / 2 + k * Math.PI / 5; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); fs(g, '#ffd93d'); g.restore(); return; }
  if (F.happyEyes > 0.5 || (F.wink > 0.5 && side > 0)) { g.beginPath(); g.arc(cx, cy + R * 0.45, R * 0.85, Math.PI * 1.1, Math.PI * 1.9); g.lineWidth = LW.v * 1.5; g.strokeStyle = INK; g.stroke(); return; }
  if (F.squeeze > 0.5) { g.lineWidth = LW.v * 1.5; g.strokeStyle = INK; g.beginPath(); g.moveTo(cx - side * R, cy - R * 0.8); g.lineTo(cx + side * R * 0.9, cy); g.lineTo(cx - side * R, cy + R * 0.8); g.stroke(); return; }
  const ry = R * (F.shock > 0.5 ? 1.12 : 1) * Math.max(0.06, eo);
  g.beginPath(); g.ellipse(cx, cy, R * (F.shock > 0.5 ? 1.08 : 1), ry, 0, 0, TAU); fs(g, F.bloodshot > 0.4 ? '#fff3f0' : '#fff', LW.v * 0.9);
  g.save(); g.beginPath(); g.ellipse(cx, cy, R, ry, 0, 0, TAU); g.clip();
  if (F.bloodshot > 0.4) { g.strokeStyle = '#e63946'; g.lineWidth = 3; for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; g.beginPath(); g.moveTo(cx + Math.cos(a) * R * 1.1, cy + Math.sin(a) * ry * 1.1); g.lineTo(cx + Math.cos(a) * R * 0.5, cy + Math.sin(a) * ry * 0.5); g.stroke(); } }
  const pr = R * (F.shock > 0.5 ? 0.2 : F.blank > 0.5 ? 0 : 0.46);
  if (pr > 0) { const px = cx + look.x * R * 0.42, py = cy + look.y * R * 0.36; g.fillStyle = INK; g.beginPath(); g.arc(px, py, pr, 0, TAU); g.fill();
    if (F.shock < 0.5) { g.fillStyle = '#fff'; g.beginPath(); g.arc(px - pr * 0.3, py - pr * 0.35, pr * 0.3, 0, TAU); g.fill(); } }
  const cover = clamp((F.lid - 0.32) * 1.05, 0, 0.9) * 2 * ry; // mí trên
  if (cover > 1 || F.lidTilt) { const inner = side * -1; // mắt trái (side -1) có phía trong ở bên phải
    const yi = cy - ry + cover + F.lidTilt * R * 0.9, yo = cy - ry + cover - F.lidTilt * R * 0.3, xi = cx - inner * R * 1.1, xo = cx + inner * R * 1.1;
    g.fillStyle = skin; g.beginPath(); g.moveTo(xo, cy - ry - 4); g.lineTo(xi, cy - ry - 4); g.lineTo(xi, yi); g.lineTo(xo, yo); g.closePath(); g.fill();
    g.strokeStyle = INK; g.lineWidth = LW.v * 0.9; g.beginPath(); g.moveTo(xo, yo); g.lineTo(xi, yi); g.stroke(); }
  g.restore();
  g.beginPath(); g.ellipse(cx, cy, R * (F.shock > 0.5 ? 1.08 : 1), ry, 0, 0, TAU); g.lineWidth = LW.v * 0.9; g.strokeStyle = INK; g.stroke();
  if (F.teary > 0.4) { g.fillStyle = 'rgba(120,200,255,.55)'; g.beginPath(); g.ellipse(cx, cy + ry * 0.6, R * 0.95, ry * 0.4, 0, 0, TAU); g.fill(); }
}

function drawBrow(g, cx, cy, R, F, side) {
  if (F.brow < 0.3) return;
  const asym = F.browAsym * (side < 0 ? 1 : -1) * R * 0.55;
  const y0 = cy - R * 1.55 - F.browY * R * 0.55 - asym, len = R * 1.45, inner = -side;
  const yi = y0 + F.browTilt * R * 0.95, yo = y0 - F.browTilt * R * 0.25;
  g.beginPath(); g.moveTo(cx - inner * len * 0.5, yi); g.quadraticCurveTo(cx, (yi + yo) / 2 - R * 0.18, cx + inner * len * 0.5, yo);
  g.lineWidth = LW.v * 1.5; g.strokeStyle = INK; g.stroke();
}

function drawMouth(g, cx, cy, F, tNow, tongueCol) {
  const wob = F.wobble > 0 ? Math.sin(tNow * 38) * 3.5 * F.wobble : 0;
  let w = 36 * F.mouthWidth, open = F.mouthOpen, curve = F.mouthCurve;
  if (F.mouthRound > 0.2 && open > 0.1) w *= 1 - F.mouthRound * 0.55;
  const sk = F.mouthSkew * 11, cl = cy - curve * 12 - sk, cr = cy - curve * 12 + sk;
  g.lineJoin = 'round'; g.lineCap = 'round';
  if (open < 0.08) { g.beginPath(); g.moveTo(cx - w + wob, cl); g.quadraticCurveTo(cx + wob, cy + curve * 30, cx + w + wob, cr); g.lineWidth = LW.v * 1.25; g.strokeStyle = INK; g.stroke(); return; }
  const h = Math.min(open, 1.3) * 52;
  const top = cy + curve * 16 - 4;
  g.beginPath(); g.moveTo(cx - w + wob, cl); g.quadraticCurveTo(cx + wob, top, cx + w + wob, cr);
  g.bezierCurveTo(cx + w * 0.95 + wob, cr + h * 1.3, cx - w * 0.95 + wob, cl + h * 1.3, cx - w + wob, cl); g.closePath();
  g.fillStyle = '#6b1623'; g.fill();
  g.save(); g.clip();
  g.fillStyle = tongueCol || '#ff7f95'; g.beginPath(); g.ellipse(cx + wob, cy + h * 1.0 + 4, w * 0.62, h * 0.5, 0, 0, TAU); g.fill();
  if (F.teeth > 0.3 || open > 0.9) { g.fillStyle = '#fff'; g.fillRect(cx - w - 4, Math.min(cl, cr) - 10, w * 2 + 8, 15 + h * 0.18); g.strokeStyle = '#d7cfc4'; g.lineWidth = 2; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(cx + i * w * 0.28, Math.min(cl, cr) - 8); g.lineTo(cx + i * w * 0.28, Math.min(cl, cr) + 10 + h * 0.15); g.stroke(); } }
  g.restore();
  g.beginPath(); g.moveTo(cx - w + wob, cl); g.quadraticCurveTo(cx + wob, top, cx + w + wob, cr);
  g.bezierCurveTo(cx + w * 0.95 + wob, cr + h * 1.3, cx - w * 0.95 + wob, cl + h * 1.3, cx - w + wob, cl); g.closePath();
  g.lineWidth = LW.v * 1.1; g.strokeStyle = INK; g.stroke();
}

// ---------- vẽ cả nhân vật ----------
/**
 * S: { F (tham số mặt), turn (-1..1 quay mặt), look {x,y}, pose {L:[ox,oy], R:[ox,oy]}, hop, lean, sx, sy, step (pha chân), moving, t, swollen, held {a,b}, shout }
 */
export function drawPuppet(g, spec, S) {
  const A = ANI[spec.animal] || null, skin = spec.bodyColor || A?.skin || '#fff3e6', limb = spec.limbColor || A?.limb || skin;
  const outfit = spec.outfit === 'none' ? null : (spec.color || '#6aa6e8'), F = S.F, tNow = S.t;
  g.save(); g.lineJoin = 'round'; g.lineCap = 'round';
  const HY = -258, HRX = 102 * (S.swollen ? 1.06 : 1), HRY = 88 * (S.swollen ? 1.1 : 1), shift = S.turn * 24, jw = S.shout > 0 ? 1 + 0.06 * Math.sin(tNow * 70) : 1;
  const lean = S.lean || 0;
  g.translate(0, -(S.hop || 0)); g.scale(S.sx, S.sy); g.rotate(lean);

  // đuôi
  if (A) drawTail(g, A, skin, Math.sin(tNow * 9) * (S.moving ? 0.3 : 0.12));
  // chân
  if (!S.seated) for (const s of [-1, 1]) {
    const sw = S.moving ? Math.sin(S.step * Math.PI + (s > 0 ? 0 : Math.PI)) : 0, lift = S.moving ? Math.max(0, sw) * 18 : 0;
    noodle(g, [[s * 22, -92], [s * 24 + sw * 20, -50 - lift * 0.5], [s * 26 + sw * 30, -10 - lift]], limb, 14);
    g.beginPath(); g.ellipse(s * 28 + sw * 30 + 8, -6 - lift, 27, 12, 0, 0, TAU); fs(g, '#3a2c28', LW.v * 0.9);
  }
  // thân
  g.beginPath(); g.ellipse(0, -150, 56, 66, 0, 0, TAU); fs(g, outfit || skin);
  if (outfit) {
    g.save(); g.beginPath(); g.ellipse(0, -150, 56, 66, 0, 0, TAU); g.clip();
    if (spec.pattern === 'stripes') { g.fillStyle = spec.accent || '#fff'; for (let y = -205; y < -80; y += 26) g.fillRect(-60, y, 120, 12); }
    if (spec.pattern === 'dots') { g.fillStyle = spec.accent || '#fff'; for (let y = -200; y < -80; y += 28) for (let x = -50 + ((y / 28) & 1) * 14; x < 60; x += 28) { g.beginPath(); g.arc(x, y, 6, 0, TAU); g.fill(); } }
    g.fillStyle = 'rgba(0,0,0,.1)'; g.beginPath(); g.ellipse(26, -128, 40, 62, 0, 0, TAU); g.fill();
    g.restore();
    g.beginPath(); g.ellipse(0, -150, 56, 66, 0, 0, TAU); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke();
    if (spec.outfit !== 'tee' && spec.outfit !== 'dress') { poly(g, [[-26, -208], [0, -186], [-6, -176]], '#fff', LW.v * 0.8); poly(g, [[26, -208], [0, -186], [6, -176]], '#fff', LW.v * 0.8); }
  }
  if (spec.tie) { poly(g, [[-9, -190], [9, -190], [6, -178]], spec.tie, LW.v * 0.7); poly(g, [[-7, -178], [7, -178], [14, -122], [0, -110], [-14, -122]], spec.tie, LW.v * 0.8); }
  if (spec.scarf) { g.beginPath(); g.ellipse(0, -196, 54, 15, 0, 0, TAU); fs(g, spec.scarf, LW.v * 0.9); poly(g, [[16, -192], [38, -150], [22, -146], [6, -186]], spec.scarf, LW.v * 0.8); }

  // đầu
  g.save(); g.translate(0, 0);
  drawEars(g, A || {}, skin);
  const hb = () => { g.beginPath(); g.ellipse(0, HY, HRX * jw, HRY, 0, 0, TAU); };
  hb(); fs(g, skin);
  g.save(); hb(); g.clip(); g.fillStyle = 'rgba(0,0,0,.08)'; g.beginPath(); g.ellipse(32, HY + 38, HRX, HRY * 0.9, 0, 0, TAU); g.fill(); g.restore();
  hb(); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke();
  if (A && spec.animal === 'wolf') { // lông má lởm chởm
    for (const s of [-1, 1]) poly(g, [[s * 94, HY + 10], [s * 124, HY + 36], [s * 100, HY + 44], [s * 118, HY + 66], [s * 82, HY + 68]], skin);
  }
  g.translate(shift, 0); // mặt trượt theo hướng quay
  const lookv = S.look || { x: 0, y: 0 };
  // mõm / mũi
  const hasM = !!(A && A.muzzle), mouthY = A?.snout ? HY + 58 : HY + 52;
  if (hasM) { g.beginPath(); g.ellipse(0, HY + 42, 58, 40, 0, 0, TAU); fs(g, A.muzzle, LW.v * 0.9); }
  if (A?.nose) { poly(g, [[-15, HY + 10], [15, HY + 10], [0, HY + 26]], A.nose, LW.v * 0.7); }
  if (A?.snout) { g.beginPath(); g.ellipse(0, HY + 30, 34, 25, 0, 0, TAU); fs(g, A.snout, LW.v * 0.9); g.fillStyle = shade(A.snout, 0.6); for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 11, HY + 30, 5.5, 8, 0, 0, TAU); g.fill(); } }
  // má hồng
  if (F.blush > 0.15) { g.fillStyle = `rgba(255,110,140,${clamp(F.blush * 0.35, 0, 0.55)})`; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 66, HY + 30, 20, 11, 0, 0, TAU); g.fill(); } }
  // mắt + mày
  const R = 27 * F.eyeScale * (spec.eyeSize || 1), ex = 41, ey = HY - 6;
  for (const s of [-1, 1]) { drawBrow(g, s * ex, ey, R, F, s); drawEye(g, s * ex, ey, R, F, s, skin, tNow, lookv); }
  if (S.swollen) { g.fillStyle = 'rgba(120,60,150,.55)'; g.beginPath(); g.ellipse(ex, ey + 4, R * 1.25, R * 1.1, 0, 0, TAU); g.fill(); }
  // miệng
  drawMouth(g, 0, mouthY, F, tNow, A ? '#ff7f95' : '#ff8aa0');
  // nước mắt / mồ hôi / gân / u cục
  if (F.tear > 0.4 || F.tearStream > 0.4) { g.fillStyle = '#7fd0ff'; g.strokeStyle = INK; g.lineWidth = LW.v * 0.6;
    for (const s of [-1, 1]) { if (F.tearStream > 0.4) { g.beginPath(); g.moveTo(s * ex - 8, ey + R); for (let k = 0; k <= 8; k++) g.lineTo(s * (ex + 6 + k * 3) + Math.sin(tNow * 14 + k) * 4 - 8 + 8 * s * 0, ey + R + k * 26); for (let k = 8; k >= 0; k--) g.lineTo(s * (ex + 6 + k * 3) + 18 + Math.sin(tNow * 14 + k) * 4, ey + R + k * 26); g.closePath(); g.globalAlpha = 0.85; g.fill(); g.globalAlpha = 1; }
      else { g.beginPath(); g.moveTo(s * (ex + 14), ey + R * 0.8); g.quadraticCurveTo(s * (ex + 30), ey + R * 2.0, s * (ex + 14), ey + R * 2.3); g.quadraticCurveTo(s * (ex - 2), ey + R * 2.0, s * (ex + 14), ey + R * 0.8); g.fill(); g.stroke(); } } }
  if (F.sweat > 0.3) { const k = 1 + 0.1 * Math.sin(tNow * 8); g.fillStyle = '#bfe8ff'; g.beginPath(); g.moveTo(HRX * 0.7, HY - 52); g.quadraticCurveTo(HRX * 0.7 + 22 * k, HY - 18, HRX * 0.7, HY - 6); g.quadraticCurveTo(HRX * 0.7 - 22 * k, HY - 18, HRX * 0.7, HY - 52); fs(g, '#bfe8ff', LW.v * 0.6); }
  if (F.gloom > 0.4) { g.strokeStyle = '#4b5d9a'; g.lineWidth = 7; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(i * 26, HY - 70); g.lineTo(i * 26, HY - 70 + 30 + (i & 1) * 12); g.stroke(); } }
  if (F.vein > 0.4) { g.strokeStyle = '#e63946'; g.lineWidth = 6; const vx = -HRX * 0.45, vy = HY - 62; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.beginPath(); g.moveTo(vx + a * 5, vy + b * 20); g.quadraticCurveTo(vx + a * 5, vy + b * 5, vx + a * 20, vy + b * 5); g.stroke(); } }
  if (F.shades > 0.4) { g.fillStyle = INK; g.beginPath(); g.roundRect(-ex - R * 1.2, ey - R * 0.8, (ex + R * 1.2) * 2, R * 1.7, R * 0.5); g.fill(); g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(-ex - R * 0.6, ey - R * 0.5, R * 0.5, R * 0.3); }
  if (S.swollen) { for (const [bx, by, br] of [[-62, HY - 64, 24], [10, HY - 86, 20]]) { g.beginPath(); g.arc(bx, by, br, 0, TAU); fs(g, '#ff9a7a', LW.v * 0.9); g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 4; g.beginPath(); g.arc(bx - br * 0.3, by - br * 0.3, br * 0.45, Math.PI, Math.PI * 1.6); g.stroke(); } }
  // kính
  if (spec.glasses) { g.strokeStyle = INK; g.lineWidth = LW.v * 0.9; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * ex, ey, R * 1.28, 0, TAU); g.stroke(); g.fillStyle = 'rgba(190,225,255,.22)'; g.fill(); }
    g.beginPath(); g.moveTo(-ex + R * 1.28, ey); g.lineTo(ex - R * 1.28, ey); g.stroke(); }
  g.translate(-shift, 0);
  // mầm cây
  if (spec.sprout) { g.beginPath(); g.moveTo(0, HY - HRY + 4); g.quadraticCurveTo(-6, HY - HRY - 40, 4, HY - HRY - 60); g.lineWidth = 11; g.strokeStyle = INK; g.stroke(); g.lineWidth = 5; g.strokeStyle = '#4caf50'; g.stroke();
    for (const s of [-1, 1]) { const rot = Math.sin(tNow * 3) * 0.06; g.save(); g.translate(4, HY - HRY - 58); g.rotate(rot); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(s * 40, -50, s * 70, -22); g.quadraticCurveTo(s * 30, 6, 0, 0); fs(g, '#6fd36b', LW.v * 0.9); g.restore(); } }
  g.restore();

  // tay (vẽ sau cùng để che mặt khi ôm trán...)
  const P = S.pose, hand = limb;
  const hl = arm(g, -1, -50, -196, P.L[0], P.L[1], limb, hand), hr = arm(g, 1, 50, -196, P.R[0], P.R[1], limb, hand);
  if (S.held?.a) drawItem(g, S.held.a, hl[0], hl[1], -1, tNow);
  if (S.held?.b) drawItem(g, S.held.b, hr[0], hr[1], 1, tNow);
  g.restore();
}

/** vị trí đỉnh đầu (cục bộ, đã nhân tỉ lệ sau) để gắn biểu tượng cảm xúc */
export const HEAD_TOP = -350;
