// TAY CHÂN "ỐNG CAO SU" (rubber hose): một ống liền, uốn cong mềm qua khuỷu/gối theo đường cong bậc 2,
// cập nhật mỗi khung từ góc khớp — thay cho 2 khúc ống cứng gập ở khớp như robot.
import * as THREE from 'three';
import { part } from './toon.js';

const _q = new THREE.Vector3(), _t = new THREE.Vector3(), _n = new THREE.Vector3(), _b = new THREE.Vector3(), _p = new THREE.Vector3();

/** Tạo ống uốn trong `parent` (hệ toạ độ khớp gốc). r(u) = bán kính tại u∈[0,1]; [u0,u1] = đoạn của đường cong mà ống phủ */
export function makeHose(parent, mat, { r0 = 0.1, r1 = 0.09, u0 = 0, u1 = 1, rings = 16, seg = 12 } = {}) {
  const NV = (rings + 1) * seg, pos = new Float32Array(NV * 3), uv = new Float32Array(NV * 2), idx = [];
  for (let i = 0; i <= rings; i++) for (let j = 0; j < seg; j++) { const k = i * seg + j; uv[k * 2] = j / seg; uv[k * 2 + 1] = 1 - i / rings; }
  for (let i = 0; i < rings; i++) for (let j = 0; j < seg; j++) { const a = i * seg + j, b = i * seg + (j + 1) % seg, c = a + seg, d = b + seg; idx.push(a, b, c, b, d, c); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setIndex(idx);
  geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 2);
  const grp = part(geo, mat, parent, {}); grp.traverse(o => { o.frustumCulled = false; });
  const H = { grp, geo, r0, r1, u0, u1, rings, seg };
  /** S = gốc, E = khớp giữa, W = đầu mút (cùng hệ toạ độ parent). Đường cong đi qua E tại u = 0.5. */
  H.update = (S, E, W) => {
    const C = _q.set(2 * E.x - (S.x + W.x) / 2, 2 * E.y - (S.y + W.y) / 2, 2 * E.z - (S.z + W.z) / 2);
    const at = (u, out) => { const a = 1 - u; return out.set(a * a * S.x + 2 * a * u * C.x + u * u * W.x, a * a * S.y + 2 * a * u * C.y + u * u * W.y, a * a * S.z + 2 * a * u * C.z + u * u * W.z); };
    const tan = (u, out) => { const a = 1 - u; return out.set(2 * a * (C.x - S.x) + 2 * u * (W.x - C.x), 2 * a * (C.y - S.y) + 2 * u * (W.y - C.y), 2 * a * (C.z - S.z) + 2 * u * (W.z - C.z)).normalize(); };
    // khung pháp tuyến truyền song song (không xoắn ống khi tay giơ lên / chĩa ra trước)
    tan(u0, _t); _n.set(Math.abs(_t.x) < 0.8 ? 1 : 0, Math.abs(_t.x) < 0.8 ? 0 : 1, 0); _n.sub(_b.copy(_t).multiplyScalar(_t.dot(_n))).normalize();
    for (let i = 0; i <= rings; i++) {
      const u = u0 + (u1 - u0) * i / rings; at(u, _p); tan(u, _t);
      _n.sub(_b.copy(_t).multiplyScalar(_t.dot(_n))).normalize(); _b.crossVectors(_t, _n);
      const k = i / rings, r = r0 + (r1 - r0) * k, bulge = 1 + 0.06 * Math.sin(Math.PI * k);
      for (let j = 0; j < seg; j++) { const q = j / seg * Math.PI * 2, c = Math.cos(q) * r * bulge, s = Math.sin(q) * r * bulge, o = (i * seg + j) * 3;
        pos[o] = _p.x + _n.x * c + _b.x * s; pos[o + 1] = _p.y + _n.y * c + _b.y * s; pos[o + 2] = _p.z + _n.z * c + _b.z * s; }
    }
    geo.attributes.position.needsUpdate = true; geo.computeVertexNormals();
  };
  return H;
}

/** Lò xo tắt dần có vượt quá (ζ < 1): tư thế khớp đuổi theo đích, có trễ và nảy nhẹ */
export function springPose(store, T, dt, keys, reset, k = 260, zeta = 0.55) {
  const c = 2 * Math.sqrt(k) * zeta;
  for (const key of keys) {
    const tgt = T[key]; let s = store[key];
    if (!s || reset) { store[key] = { x: tgt, v: 0 }; continue; }
    const n = dt > 1 / 45 ? 2 : 1, h = dt / n;
    for (let i = 0; i < n; i++) { const a = k * (tgt - s.x) - c * s.v; s.v += a * h; s.x += s.v * h; }
    T[key] = s.x;
  }
}
export const SPRING_KEYS = ['aSx', 'aSy', 'aSz', 'aE', 'aEz', 'bSx', 'bSy', 'bSz', 'bE', 'bEz', 'headX', 'headY', 'headZ', 'lean', 'leanX', 'shrug', 'torsoY'];
