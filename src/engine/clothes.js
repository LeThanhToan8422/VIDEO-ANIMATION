// CHI TIẾT QUẦN ÁO kiểu vẽ tay: nếp gấp nét thon 2 đầu, bóng đổ dưới cổ, đường may + chỉ khâu, sợi dệt,
// nếp nhăn khuỷu tay / đầu gối, gấu & cổ tay có chỉ, giày (thể thao / da bóng).
import * as THREE from 'three';
import { toon, part, G, ellipsoid, canvasTex } from './toon.js';

const darken = (hex, k) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return '#' + c.getHexString(); };
const isDark = hex => { const c = new THREE.Color(hex); return 0.299 * c.r + 0.587 * c.g + 0.114 * c.b < 0.25; };

/** Nét cọ thon hai đầu dọc theo đường cong bậc 2 (p0 → p2, điều khiển p1), bề dày tối đa w */
export function brush(g, p0, p1, p2, w, color) {
  const N = 18, L = [], R = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, a = 1 - t;
    const x = a * a * p0[0] + 2 * a * t * p1[0] + t * t * p2[0], y = a * a * p0[1] + 2 * a * t * p1[1] + t * t * p2[1];
    const dx = 2 * a * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0]), dy = 2 * a * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1]), d = Math.hypot(dx, dy) || 1;
    const k = w * Math.pow(Math.sin(Math.PI * t), 0.8) / 2; L.push([x - dy / d * k, y + dx / d * k]); R.push([x + dy / d * k, y - dx / d * k]);
  }
  g.fillStyle = color; g.beginPath(); L.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = R.length - 1; i >= 0; i--) g.lineTo(R[i][0], R[i][1]); g.closePath(); g.fill();
}
const stitch = (g, x0, y0, x1, y1, color, w = 3) => { g.save(); g.strokeStyle = color; g.lineWidth = w; g.setLineDash([12, 9]); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.restore(); };
function weave(g, W, H, color, a = 0.06) { // sợi dệt mảnh
  g.save(); g.globalAlpha = a; g.strokeStyle = color; g.lineWidth = 1.5;
  for (let y = 0; y < H; y += 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y + 2); g.stroke(); }
  for (let x = 0; x < W; x += 9) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 1, H); g.stroke(); }
  g.restore();
}

/** Chi tiết vẽ đè lên thân áo (gọi cuối torsoTexture). Y(y) = toạ độ ảnh theo độ cao thân; cx = giữa ngực (mặt trước) */
export function fabricDetails(g, W, H, Y, cx, c1, bottom, kind, top = 1.04) {
  const fold = darken(c1, 0.58), deep = darken(c1, 0.5), lite = 'rgba(255,255,255,.3)';
  const flowing = ['dress', 'gown', 'robe', 'kasaya', 'cassock'].includes(kind);
  weave(g, W, H, darken(c1, 0.5));
  // bóng đổ dưới cổ áo (mặt trước) + vệt sáng vai
  g.save(); g.globalAlpha = 0.3; g.fillStyle = deep; g.beginPath(); g.ellipse(cx, Y(top) + 18, 150, 46, 0, 0, Math.PI * 2); g.fill(); g.restore();
  for (const s of [-1, 1]) { brush(g, [cx + s * 150, Y(top - 0.06)], [cx + s * 210, Y(top - 0.04)], [cx + s * 260, Y(top - 0.1)], 14, lite); }
  // nếp nách: 3 nét chéo mỗi bên, từ dưới nách toả vào ngực
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) {
    const x0 = cx + s * (290 - i * 8), y0 = Y(0.82 - i * 0.07), x2 = cx + s * (205 - i * 18), y2 = Y(0.7 - i * 0.09);
    brush(g, [x0, y0], [(x0 + x2) / 2 + s * 14, (y0 + y2) / 2 + 20], [x2, y2], 17 - i * 3, fold);
  }
  // nếp eo / gấu: nét cong ngắn ngang hông (áo xô lại)
  if (!flowing) for (let i = 0; i < 5; i++) {
    const x = cx - 230 + i * 115 + (i % 2) * 18, y = Y(bottom + 0.16 + (i % 2) * 0.05);
    brush(g, [x - 58, y], [x, y + 18 + (i % 3) * 5], [x + 58, y - 6], 12, fold);
  } else for (let i = 0; i < 9; i++) { const x = cx - 360 + i * 90; brush(g, [x, Y(0.2)], [x + 20, (Y(0.2) + H) / 2], [x - 10, H - 6], 9, fold); } // váy: nếp rủ dọc
  // đường may sườn (hai bên, u = 0.25 / 0.75) + chỉ khâu
  for (const x of [W * 0.25, W * 0.75]) { g.strokeStyle = deep; g.lineWidth = 4; g.beginPath(); g.moveTo(x, Y(top)); g.lineTo(x, H); g.stroke(); stitch(g, x + 9, Y(top), x + 9, H, 'rgba(255,255,255,.35)'); }
  // gấu áo: chỉ khâu chạy quanh
  if (!flowing) stitch(g, 0, Y(bottom + 0.03), W, Y(bottom + 0.03), darken(c1, 0.55), 3);
  // nếp nhẹ quanh hàng cúc / nẹp áo
  if (['shirt', 'bo', 'aoba', 'western', 'uniform'].includes(kind)) for (let y = 0.8; y > bottom + 0.1; y -= 0.17) brush(g, [cx + 24, Y(y)], [cx + 44, Y(y - 0.04)], [cx + 30, Y(y - 0.09)], 6, fold);
}

/** Ảnh vải tay áo: nếp nhăn chữ Z gần 2 đầu (khuỷu), cổ tay có chỉ khâu, sợi dệt */
export function sleeveTex(color) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, 512, 256); weave(g, 512, 256, darken(color, 0.5), 0.07);
  const fold = darken(color, 0.56);
  for (const v of [40, 210]) for (let u = 20; u < 512; u += 128) { // nếp Z
    brush(g, [u, v - 18], [u + 34, v - 4], [u + 56, v + 12], 14, fold); brush(g, [u + 48, v + 8], [u + 72, v + 2], [u + 100, v + 20], 11, fold); }
  stitch(g, 0, 238, 512, 238, darken(color, 0.55), 3); stitch(g, 0, 18, 512, 18, darken(color, 0.55), 3);
  for (const u of [128, 384]) { g.strokeStyle = darken(color, 0.62); g.lineWidth = 3; g.beginPath(); g.moveTo(u, 0); g.lineTo(u, 256); g.stroke(); } // đường may dọc tay
  return canvasTex(c);
}
/** Ảnh vải ống quần: nếp gối, đường may ống (2 bên), chỉ gấu */
export function pantsTex(color) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, 512, 256); weave(g, 512, 256, darken(color, 0.45), 0.08);
  const fold = darken(color, 0.52);
  for (let u = 30; u < 512; u += 256) { brush(g, [u, 120], [u + 40, 108], [u + 80, 124], 9, fold); brush(g, [u + 20, 146], [u + 55, 136], [u + 92, 150], 7, fold); } // nếp gối mặt trước
  for (const u of [128, 384]) { g.strokeStyle = darken(color, 0.55); g.lineWidth = 4; g.beginPath(); g.moveTo(u, 0); g.lineTo(u, 256); g.stroke(); stitch(g, u + 8, 0, u + 8, 256, 'rgba(255,255,255,.28)'); }
  stitch(g, 0, 236, 512, 236, darken(color, 0.5), 3);
  return canvasTex(c);
}

/** Giày: thể thao (đế trắng, mũi, dây buộc, sọc) hoặc da (bóng loáng) tuỳ màu / spec.shoeStyle */
export function buildShoe(parent, spec, shoeM, shade) {
  const style = spec.shoeStyle || (isDark(spec.shoes) ? 'leather' : 'sneaker');
  const g = new THREE.Group(); g.position.set(0, -0.3, 0.06); parent.add(g);
  if (style === 'leather') {
    ellipsoid(shoeM, g, [0, 0, 0], [0.14, 0.095, 0.23]);
    part(G.box(0.27, 0.035, 0.44, 0.015), toon('#2a1d17', { shade }), g, { pos: [0, -0.075, 0.0] }); // đế
    part(G.sphere(1, 12, 8), toon('#ffffff', { shade: [1, 1, 1] }), g, { pos: [0.03, 0.06, 0.1], scale: [0.03, 0.012, 0.06], outline: false }); // vệt bóng
    return g;
  }
  ellipsoid(shoeM, g, [0, 0.01, -0.01], [0.135, 0.1, 0.215]);
  part(G.box(0.28, 0.06, 0.46, 0.03), toon('#fbfaf6', { shade }), g, { pos: [0, -0.07, 0.0] }); // đế trắng dày
  ellipsoid(toon('#fbfaf6', { shade }), g, [0, -0.02, 0.15], [0.11, 0.07, 0.09]); // mũi giày bọc trắng
  for (let i = 0; i < 3; i++) part(G.box(0.1, 0.014, 0.022, 0.006), toon('#fbfaf6', { shade }), g, { pos: [0, 0.085 - i * 0.012, 0.02 + i * 0.045], rot: [0.5, 0, 0], outline: false }); // dây buộc
  for (const s of [-1, 1]) part(G.box(0.01, 0.03, 0.14, 0.004), toon(spec.shoeStripe || '#fbfaf6', { shade }), g, { pos: [s * 0.128, 0.0, -0.03], rot: [0, 0, 0], outline: false }); // sọc hông
  return g;
}
