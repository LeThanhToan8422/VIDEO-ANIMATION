const texCache = new Map();
// TÓC v2 (kiểu bold): lọn tóc thật (gốc to, thon dần, ngọn nhọn, uốn theo đầu, ngọn hất/cong),
// vỏ tóc có vệt bóng răng cưa + nét sợi, tóc mái dừng trên lông mày, các lọn đung đưa theo quán tính (ch.hairSway).
import * as THREE from 'three';
import { toon, part, G, ellipsoid, canvasTex } from './toon.js';

const D = d => d * Math.PI / 180, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
function shadeHex(hex, k) { const c = new THREE.Color(hex); c.r = Math.min(1, c.r * k); c.g = Math.min(1, c.g * k); c.b = Math.min(1, c.b * k); return '#' + c.getHexString(); }

// ---------- hình học một lọn tóc ----------
const lockCache = new Map();
/** Lọn tóc trong hệ toạ độ gốc: x = ngang, y = xuôi xuống theo mặt đầu, z = hướng ra ngoài.
 *  rr: bán kính mặt cầu nơi lọn bám (lọn uốn theo đầu); flick: ngọn hất ra ngoài; curl: ngọn cong sang ngang; fat: độ phồng giữa lọn */
function lockGeo(rr, len, w, th, flick = 0.15, curl = 0, fat = 1) {
  const key = [rr, len, w, th, flick, curl, fat].map(v => v.toFixed(3)).join(',');
  if (lockCache.has(key)) return lockCache.get(key);
  const NU = 16, NV = 10, pos = [], idx = [], uv = [];
  const C = u => { const a = u * len / rr; return V(curl * u * u * len, rr * Math.sin(a), rr * (Math.cos(a) - 1) + flick * u * u * len); };
  for (let i = 0; i <= NU; i++) {
    const u = i / NU, c = C(u), t = C(Math.min(1, u + 0.01)).sub(C(Math.max(0, u - 0.01))).normalize();
    const a = u * len / rr, nrm = V(0, -Math.sin(a), Math.cos(a)), b = V().crossVectors(t, nrm).normalize(), n2 = V().crossVectors(b, t).normalize();
    const tp = u < 0.18 ? 0.72 + 0.28 * (u / 0.18) : Math.pow(1 - (u - 0.18) / 0.82, 0.85); // gốc → phồng → nhọn
    const ww = Math.max(0.002, w * tp * (1 + 0.15 * fat * Math.sin(Math.PI * u))), tt = Math.max(0.002, th * (0.35 + 0.65 * tp));
    for (let j = 0; j < NV; j++) { const q = j / NV * Math.PI * 2; const p = c.clone().addScaledVector(b, Math.cos(q) * ww).addScaledVector(n2, Math.sin(q) * tt); pos.push(p.x, p.y, p.z); uv.push(j / NV, 1 - u); }
  }
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const a = i * NV + j, b = i * NV + (j + 1) % NV, c = a + NV, d = b + NV; idx.push(a, c, b, b, c, d); }
  const tip = C(1); pos.push(tip.x, tip.y, tip.z); uv.push(0.25, 0); const ti = (NU + 1) * NV;
  for (let j = 0; j < NV; j++) idx.push(NU * NV + j, ti, NU * NV + (j + 1) % NV);
  const top = C(0); pos.push(top.x, top.y - 0.001, top.z); uv.push(0.25, 1); const ri = ti + 1; // nắp gốc
  for (let j = 0; j < NV; j++) idx.push(ri, j, (j + 1) % NV);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  lockCache.set(key, g); return g;
}
/** Gắn lọn tóc tại vĩ độ lat / kinh độ lon (độ) trên đầu bán kính R. tilt: xoay hướng lọn quanh pháp tuyến (+ = lệch về phía lon dương) */
function lock(parent, mat, R, lat, lon, { len = 0.5, w = 0.2, th = 0.08, tilt = 0, lift = 1.0, flick = 0.15, curl = 0, fat = 1 } = {}) {
  const la = D(lat), lo = D(lon);
  const n = V(Math.sin(lo) * Math.cos(la), Math.sin(la), Math.cos(lo) * Math.cos(la));
  const d = V(Math.sin(lo) * Math.sin(la), -Math.cos(la), Math.cos(lo) * Math.sin(la)).applyAxisAngle(n, tilt); // xuôi xuống theo mặt đầu
  const s = V().crossVectors(d, n);
  const grp = part(lockGeo(R * lift, R * len, R * w, R * th, flick, curl, fat), mat, parent, {});
  grp.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(s, d, n));
  grp.position.copy(n.multiplyScalar(R * lift)); return grp;
}

function lockTex(color) {
  const k = 'L' + color; if (texCache.has(k)) return texCache.get(k);
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, 128, 256);
  const dark = parseInt(color.slice(1), 16) < 0x404040, hl = shadeHex(color, dark ? 2.3 : 1.45);
  g.fillStyle = hl; g.beginPath(); g.moveTo(26, 40); g.quadraticCurveTo(34, 28, 42, 40); g.lineTo(38, 150); g.quadraticCurveTo(33, 160, 30, 150); g.closePath(); g.fill(); // vệt sáng dọc lọn
  g.fillStyle = shadeHex(color, 0.7); g.fillRect(0, 0, 128, 10); // chân lọn tối hơn
  const t = canvasTex(c); texCache.set(k, t); return t;
}
// ---------- vỏ tóc: màu nền + vệt bóng răng cưa + nét sợi ----------
function hairTex(color, band = 0.14) {
  const k = color + band; if (texCache.has(k)) return texCache.get(k);
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, 1024, 512);
  // nét sợi tóc tối, từ đỉnh xuống
  g.strokeStyle = shadeHex(color, 0.72); g.lineWidth = 5; g.lineCap = 'round';
  for (let i = 0; i < 70; i++) { const x = (i * 1024 / 70 + (i * 37) % 13) % 1024, y0 = 40 + (i * 53) % 80, y1 = y0 + 90 + (i * 71) % 160;
    g.beginPath(); g.moveTo(x, y0); g.quadraticCurveTo(x + 10, (y0 + y1) / 2, x - 4, y1); g.stroke(); }
  // vệt bóng: dải sáng vỏ sò mềm quanh đỉnh đầu (vòng sáng tóc kiểu hoạt hình), có khoảng ngắt
  const y = 512 * band, dark = parseInt(color.slice(1), 16) < 0x404040, hl = shadeHex(color, dark ? 2.4 : 1.45);
  g.fillStyle = hl;
  for (let x = 0; x < 1024; x += 128) { g.beginPath(); g.moveTo(x + 8, y + 6);
    g.quadraticCurveTo(x + 36, y - 20, x + 64, y - 4); g.quadraticCurveTo(x + 92, y - 22, x + 118, y + 4);
    g.quadraticCurveTo(x + 64, y + 26, x + 8, y + 6); g.fill(); }
  g.fillStyle = 'rgba(255,255,255,.4)'; for (let x = 30; x < 1024; x += 128) { g.beginPath(); g.ellipse(x, y - 4, 14, 4, -0.2, 0, 7); g.fill(); }
  const t = canvasTex(c); texCache.set(k, t); return t;
}


// ---------- TÓC VẼ 2D LÊN DA ĐẦU (mái + chân tóc): nét viền sắc, lọn nhọn, vệt bóng, sợi tóc ----------
/** Đường chân tóc (vĩ độ) theo kinh độ cho từng kiểu. Phía trước là các lọn mái nhọn/bằng; hai bên có tóc mai; sau gáy. */
function fringeLat(style, lon) {
  const A = Math.abs(lon);
  // các mũi lọn: n mũi trải từ a → b, chân ở base, ngọn ở tip (xen kẽ jag), sweep lệch ngọn (-1..1)
  const spikes = (n, a, b, base, tip, sweep = 0, jag = 3, sharp = 1) => {
    let lat = base; const w = (b - a) / n;
    for (let k = 0; k < n; k++) { const c = a + (k + 0.5) * w, d = (lon - c) / (w / 2) , s = sweep * 0.85;
      let u = d < s ? (d + 1) / (s + 1) : (1 - d) / (1 - s); if (u <= 0) continue;
      const tk = tip + (k % 2 ? jag : -jag) * 0.5; lat = Math.min(lat, base - (base - tk) * Math.pow(Math.min(1, u), sharp)); }
    return lat;
  };
  const scallop = (n, a, b, base, tip) => { let lat = base; const w = (b - a) / n;
    for (let k = 0; k < n; k++) { const c = a + (k + 0.5) * w, d = (lon - c) / (w / 2); if (Math.abs(d) < 1) lat = Math.min(lat, base - (base - tip) * Math.sqrt(1 - d * d)); } return lat; };
  const side = (frontLat, low = 6, nape = -22) => { // nối từ mép trước (|lon|=70) xuống tóc mai rồi ra gáy
    if (A <= 70) return null;
    if (A < 90) return frontLat + (low - frontLat) * ((A - 70) / 20);
    if (A < 104) return low + (18 - low) * ((A - 90) / 14) * Math.exp(-Math.pow((A - 104) / 8, 2)) ; // vành tai
    return nape + (18 - nape) * Math.exp(-(A - 104) / 10);
  };
  let f, s;
  switch (style) {
    case 'spiky': f = spikes(8, -72, 72, 40, 21, 0, 5, 0.9); s = side(34, 4); break;
    case 'sidepart': f = lon < -30 ? 50 - (lon + 70) * 0.05 : spikes(3, -30, 72, 44 - (lon + 30) * 0.12, 27, 0.75, 2); s = side(36, 6); break;
    case 'pixie': f = spikes(2, -60, 60, 46, 22, 0.8, 6); s = side(36, 0); break;
    case 'bob': case 'long': case 'wavy': case 'twintails': f = spikes(13, -66, 66, 25.5, 21.5, 0, 1.2, 1.6); s = side(26, -40, -60); break;
    case 'ponytail': case 'braid': f = spikes(4, -60, 40, 42, 27, -0.6, 4); s = side(36, -10, -40); break;
    case 'bun': f = 34 + 10 * Math.exp(-Math.pow((lon - 18) / 7, 2)) - 4 * Math.cos(D(lon) * 1.2); s = side(32, 4, -30); break;
    case 'curly': f = scallop(9, -76, 76, 42, 30); s = side(36, 6); break;
    case 'buzz': f = 36 - 3 * Math.cos(D(lon) * 3); s = side(34, 12); break;
    case 'topknot': f = 38; s = side(34, 10); break;
    default: f = spikes(5, -64, 64, 42, 26, 0.6, 3); s = side(36, 6); // short: mái vuốt chéo
  }
  return s == null ? f : s;
}
export function paintHairBold(g, spec, W, H) {
  const style = spec.hair, color = spec.hairColor, dark = parseInt(color.slice(1), 16) < 0x404040;
  const xOf = lon => W * (0.25 + lon / 360), yOf = lat => H * (0.5 - lat / 180);
  const pts = []; for (let i = 0; i <= 720; i++) { const lon = -180 + i * 0.5; pts.push([xOf(lon < -90 ? lon + 360 : lon), yOf(fringeLat(style, lon)), lon]); }
  // chia 2 đoạn để không vắt ngang ảnh (x vòng tại lon = -90)
  const seg = pts.filter(p => p[2] >= -90).concat(pts.filter(p => p[2] < -90));
  const path = new Path2D(); path.moveTo(seg[0][0], 0); seg.forEach(p => path.lineTo(p[0], p[1])); path.lineTo(seg[seg.length - 1][0], 0); path.closePath();
  g.save(); g.fillStyle = color; g.fill(path); g.clip(path);
  // bóng tối dọc mép chân tóc (tạo độ dày)
  const edge = new Path2D(); seg.forEach((p, i) => i ? edge.lineTo(p[0], p[1]) : edge.moveTo(p[0], p[1]));
  g.strokeStyle = shadeHex(color, 0.72); g.lineWidth = 40; g.stroke(edge);
  // vệt bóng răng cưa quanh đỉnh đầu
  const hl = shadeHex(color, dark ? 2.3 : 1.42), yb = yOf(60);
  g.fillStyle = hl;
  for (let lon = -170; lon < 180; lon += 26) { const x = xOf(lon < -90 ? lon + 360 : lon);
    g.beginPath(); g.moveTo(x - 64, yb + 8); g.lineTo(x - 30, yb - 18); g.lineTo(x - 4, yb + 4); g.lineTo(x + 22, yb - 20); g.lineTo(x + 66, yb + 10); g.quadraticCurveTo(x, yb + 40, x - 64, yb + 8); g.fill(); }
  g.fillStyle = 'rgba(255,255,255,.5)'; for (let lon = -160; lon < 180; lon += 52) { const x = xOf(lon < -90 ? lon + 360 : lon); g.beginPath(); g.ellipse(x - 8, yb - 4, 16, 5, -0.2, 0, 7); g.fill(); }
  // nét tách lọn: từ mỗi ngọn tóc mái ngược lên đỉnh
  g.strokeStyle = shadeHex(color, 0.6); g.lineWidth = 7; g.lineCap = 'round';
  for (let i = 1; i < seg.length - 1; i++) { const p = seg[i], a = seg[i - 1], b = seg[i + 1];
    if (p[1] > a[1] && p[1] >= b[1] && Math.abs(p[2]) < 80) { // điểm thấp nhất cục bộ = ngọn lọn
      g.beginPath(); g.moveTo(p[0], p[1] - 10); g.quadraticCurveTo(p[0] - 8, p[1] - 70, p[0] + 6, p[1] - 150); g.stroke(); } }
  // sợi tóc mảnh rải trên đầu
  g.strokeStyle = shadeHex(color, 0.78); g.lineWidth = 4;
  for (let lon = -175; lon < 180; lon += 11) { const x = xOf(lon < -90 ? lon + 360 : lon), y0 = yOf(80 - (Math.abs(lon * 7) % 9)), y1 = yOf(44 + (Math.abs(lon * 3) % 10));
    g.beginPath(); g.moveTo(x, y0); g.quadraticCurveTo(x + 14, (y0 + y1) / 2, x + 4, y1); g.stroke(); }
  g.restore();
  // viền đen sắc dọc chân tóc
  g.strokeStyle = '#141414'; g.lineWidth = 12; g.lineJoin = 'round'; g.stroke(edge);
}

/** Dựng tóc kiểu bold. Các lọn đặt trong ch.hairSway (lắc theo quán tính) */
export function buildHairBold(ch, spec, hg, R) {
  const color = spec.hairColor, style = spec.hair;
  const hm = toon('#ffffff', { shade: [0.7, 0.68, 0.78], map: lockTex(color) }), hmDark = toon('#ffffff', { shade: [0.7, 0.68, 0.78], map: lockTex(shadeHex(color, 0.84)) });
  const shellM = toon('#ffffff', { shade: [0.7, 0.68, 0.78], map: hairTex(color) });
  ch.pony = null; ch.longHair = null;
  if (style === 'bald') return;
  const sway = new THREE.Group(); sway.position.set(0, R * 0.8, 0); hg.add(sway); ch.hairSway = sway;
  const sw = new THREE.Group(); sw.position.set(0, -R * 0.8, 0); sway.add(sw); // các lọn gắn vào sw (toạ độ đầu), quay quanh đỉnh đầu
  const L = (lat, lon, o, m = hm) => lock(sw, m, R, lat, lon, o);
  const shell = (cy, cz, sx = 1.06, sy, sz) => ellipsoid(shellM, hg, [0, R * 0.16, -R * 0.2], [R * sx, R * 1.0, R * 1.04]); // khối tóc phồng: đỉnh + sau, mép trước ở giữa trán
  const sideburns = () => {}; // tóc mai đã vẽ trên da đầu
  const ahoge = () => { const a = L(86, -8, { len: 0.55, w: 0.07, th: 0.05, tilt: Math.PI + 0.3, lift: 1.18, flick: 0.55, curl: 0.25, fat: 0.5 }); };
  /** tóc mái: n lọn từ lon a → b, ngọn dừng ở vĩ độ ~tipLat (trên lông mày) */
  const bangs = (n, a, b, { rootLat = 74, tipLat = 24, w = 0.3, th = 0.11, sweep = 0, flick = 0.3, jag = 0.08 } = {}) => {
    return; // tóc mái đã vẽ 2D trên da đầu
    for (let i = 0; i < n; i++) { const k = n === 1 ? 0.5 : i / (n - 1), lon = a + (b - a) * k, j = (i % 2 ? -1 : 1) * jag;
      L(rootLat, lon, { len: D(rootLat - tipLat) * (1 + j) * 1.12, w: w * (1 + (i % 2 ? -0.12 : 0.1)), th, tilt: sweep + (k - 0.5) * 0.35, flick: flick * (1 + j * 2), curl: sweep * 0.12 + (k - 0.5) * 0.12, lift: 1.06, fat: 1.25 }, i % 2 ? hmDark : hm); }
  };
  if (spec.hat && ['cap', 'beanie', 'tophat', 'cowboy', 'pirate', 'wizard', 'mitre', 'helmet'].includes(spec.hat) && !['long', 'wavy', 'braid', 'ponytail', 'twintails'].includes(style)) {
    for (const s of [-1, 1]) L(14, s * 80, { len: 0.42, w: 0.13, th: 0.06, tilt: s * 0.15 }); return;
  }
  switch (style) {
    case 'spiky': { // Tèo / Tuấn: mái nhọn lởm chởm, chỏm dựng ngược ra sau + ahoge
      shell(0.16, -0.34, 1.05, 1.04, 1.04);
      bangs(6, -50, 50, { rootLat: 76, tipLat: 23, w: 0.3, flick: 0.42, jag: 0.14 });
      for (let i = 0; i < 5; i++) L(58 + (i % 2) * 10, 120 + i * 30, { len: 0.5, w: 0.22, th: 0.09, tilt: (i - 2) * 0.2, flick: 0.6, lift: 1.0 }); // chỏm sau tua tủa
      for (let i = 0; i < 5; i++) L(20, 110 + i * 35, { len: 0.42, w: 0.16, th: 0.07, tilt: 0.2, flick: 0.35, lift: 1.08 }); // gáy
      sideburns(0.36); if (spec.ahoge !== false) ahoge(); break;
    }
    case 'short': default: { // nam tóc ngắn: mái vuốt chéo
      shell(0.16, -0.34, 1.05, 1.05, 1.05);
      bangs(5, -42, 42, { rootLat: 76, tipLat: 26, w: 0.32, sweep: 0.55, flick: 0.28, jag: 0.06 });
      sideburns(); if (spec.ahoge) ahoge(); break;
    }
    case 'sidepart': { // rẽ ngôi lệch: 3 lọn lớn vuốt sang một bên, phồng
      shell(0.16, -0.32, 1.05, 1.06, 1.05);
      for (let i = 0; i < 3; i++) L(76, -30 + i * 22, { len: 0.5, w: 0.26, th: 0.1, tilt: 1.3, flick: 0.35, curl: 0.2, lift: 0.99, fat: 1.3 }); // phồng mái vuốt
      sideburns(); break;
    }
    case 'buzz': shell(0.1, -0.18, 1.03, 1.03, 1.03); break;
    case 'bob': { // bob: mái bằng răng cưa + hai bên ôm má, ngọn cong vào
      shell(-0.04, -0.4, 1.14, 1.08, 1.06);
      bangs(7, -48, 48, { rootLat: 74, tipLat: 22, w: 0.25, flick: 0.16, jag: 0.05 });
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) L(30 - k * 4, s * (62 + k * 16), { len: 1.05 - k * 0.1, w: 0.26, th: 0.1, tilt: s * 0.05, flick: 0.05, curl: -s * 0.35, lift: 1.06, fat: 1.3 });
      break;
    }
    case 'pixie': { // tém, một lọn mái dài vắt chéo
      shell(0.14, -0.34, 1.05, 1.05, 1.05);

      bangs(3, 6, 46, { rootLat: 64, tipLat: 30, w: 0.2, sweep: 0.6 }); sideburns(0.5); break;
    }
    case 'curly': { // xoăn: các cụm xoắn nhỏ, chừa trán
      shell(0.12, -0.18, 1.06, 1.04, 1.06);
      let k = 0;
      for (let lat = 6; lat <= 84; lat += 13) for (let lon = -180; lon < 180; lon += 30 - lat * 0.12) {
        if (Math.abs(lon) < 72 && lat < 74) continue;
        L(lat, lon + (k++ % 2) * 10, { len: 0.34, w: 0.2, th: 0.14, tilt: (k % 3) * 1.2, flick: 0.5, curl: (k % 2 ? 0.4 : -0.4), lift: 1.0, fat: 1.6 });
      }
      break;
    }
    case 'long': case 'wavy': case 'braid': case 'ponytail': case 'twintails': case 'bun': {
      const wavy = style === 'wavy';
      shell(style === 'bun' ? 0.12 : 0.08, -0.38, 1.1, 1.06, 1.06);
      if (spec.fringe !== false) {
        if (style === 'bun') bangs(4, -50, 12, { rootLat: 66, tipLat: 30, w: 0.3, sweep: 0.7, flick: 0.2 });
        else bangs(6, -46, 46, { rootLat: 74, tipLat: 23, w: 0.27, flick: 0.2, jag: 0.07 });
      }
      if (['long', 'wavy'].includes(style)) {
        for (const s of [-1, 1]) for (let k = 0; k < 2; k++) L(26 - k * 8, s * (70 + k * 18), { len: 1.7 - k * 0.15, w: 0.2, th: 0.17, tilt: s * 0.04, flick: wavy ? 0.3 : 0.18, curl: wavy ? -s * 0.35 : -s * 0.15, lift: 1.08, fat: wavy ? 1.8 : 1.4 }, k ? hmDark : hm);
        ch.longHair = new THREE.Group(); ch.longHair.position.set(0, -R * 0.2, -R * 0.62); hg.add(ch.longHair);
        part(G.capsule(R * 0.64, R * 1.9), hm, ch.longHair, { pos: [0, -R * 1.02, -R * 0.05], scale: [1.38, 1, 0.42] });
        for (let i = 0; i < 5; i++) lock(ch.longHair, i % 2 ? hm : hmDark, R, 8, 180 + (i - 2) * 22, { len: 2.4, w: 0.26, th: 0.1, flick: wavy ? 0.3 : 0.15, curl: wavy ? (i % 2 ? 0.3 : -0.3) : 0, lift: 0.75 });
      } else {
        for (const s of [-1, 1]) L(18, s * 76, { len: 0.7, w: 0.12, th: 0.05, tilt: s * 0.08, flick: 0.1, curl: -s * 0.15 }); // lọn mai rủ
      }
      if (style === 'bun') {
        const bp = { low: [0, -0.25, -1.08], mid: [0, 0.2, -1.12], high: [0, 0.88, -0.62] }[spec.bun] || [0, -0.25, -1.08];
        const bun = new THREE.Group(); bun.position.set(bp[0] * R, bp[1] * R, bp[2] * R); hg.add(bun);
        ellipsoid(shellM, bun, [0, 0, 0], [R * 0.42, R * 0.38, R * 0.38]);
        for (let i = 0; i < 4; i++) lock(bun, hm, R * 0.4, 30, i * 90, { len: 0.9, w: 0.3, th: 0.12, tilt: 1.3, lift: 1.0, flick: 0.1, fat: 1.3 });
        part(G.torus(R * 0.24, 0.022, 8, 24), toon(spec.accent || spec.color2 || '#c9262f'), hg, { pos: [bp[0] * R * 0.8, bp[1] * R * 0.8, bp[2] * R * 0.8] }).lookAt(V(bp[0], bp[1], bp[2]).multiplyScalar(10));
      }
      if (style === 'ponytail') {
        ellipsoid(toon(spec.accent || spec.color2 || '#c9262f'), hg, [0, R * 0.35, -R * 1.02], [R * 0.16, R * 0.16, R * 0.16]);
        ch.pony = new THREE.Group(); ch.pony.position.set(0, R * 0.35, -R * 1.06); hg.add(ch.pony);
        for (let i = 0; i < 3; i++) lock(ch.pony, i === 1 ? hm : hmDark, R * 0.3, 80, 180 + (i - 1) * 40, { len: 4.2, w: 0.75, th: 0.4, flick: 0.35, curl: (i - 1) * 0.3, lift: 1, fat: 1.5 });
      }
      if (style === 'twintails') for (const s of [-1, 1]) {
        const tg = new THREE.Group(); tg.position.set(s * R * 0.92, R * 0.2, -R * 0.25); tg.rotation.z = s * 0.25; hg.add(tg);
        ellipsoid(toon(spec.accent || spec.color2 || '#e84a5f'), tg, [0, 0, 0], [R * 0.12, R * 0.12, R * 0.12]);
        for (let i = 0; i < 3; i++) lock(tg, i === 1 ? hm : hmDark, R * 0.25, 70, s * 90 + (i - 1) * 50, { len: 4.4, w: 0.8, th: 0.45, flick: 0.5, curl: s * 0.4, lift: 1, fat: 1.6 });
      }
      if (style === 'braid') {
        ch.longHair = new THREE.Group(); ch.longHair.position.set(0, -R * 0.35, -R * 0.95); hg.add(ch.longHair);
        for (let i = 0; i < 7; i++) { const k = 1 - i * 0.08; ellipsoid(i % 2 ? hm : hmDark, ch.longHair, [(i % 2 ? 0.05 : -0.05) * R, -R * (0.15 + i * 0.36), -R * 0.05 * i], [R * 0.24 * k, R * 0.24, R * 0.2 * k], [0.15, 0, (i % 2 ? 0.35 : -0.35)]); }
        part(G.torus(R * 0.12, 0.018, 8, 16), toon(spec.accent || spec.color2 || '#c9262f'), ch.longHair, { pos: [0, -R * 2.62, -R * 0.35], rot: [Math.PI / 2 - 0.2, 0, 0] });
        lock(ch.longHair, hm, R * 0.2, 90, 0, { len: 2.2, w: 0.6, th: 0.4, flick: 0.3, lift: 1 }).position.set(0, -R * 2.75, -R * 0.38);
      }
      break;
    }
    case 'topknot': {
      shell(0.2, -0.2, 1.04, 1.04, 1.05);
      ellipsoid(shellM, hg, [0, R * 0.95, -R * 0.4], [R * 0.32, R * 0.28, R * 0.3]);
      part(G.torus(R * 0.18, 0.016, 8, 16), toon('#2a2220'), hg, { pos: [0, R * 0.82, -R * 0.33], rot: [-0.7, 0, 0] });
      bangs(3, -22, 22, { rootLat: 64, tipLat: 36, w: 0.22, sweep: 0.8 }); break;
    }
  }
  if (spec.strands) for (const s of [-1, 1]) L(14, s * 62, { len: 1.0, w: 0.05, th: 0.035, tilt: -s * 0.1, flick: 0.2, curl: s * 0.3 });
}
