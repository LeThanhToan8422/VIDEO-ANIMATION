// Nhân vật con vật cho build=bean: `animal=cat|dog|rabbit|bear|panda|pig|fox`.
// Cùng thân hạt đậu + khung xương với cục bột người; khác ở: màu lông, tai, đuôi, bụng sáng màu,
// và nét mặt riêng (mõm, mũi, ria, răng thỏ, mảng mắt gấu trúc, vằn mèo, lông má cáo) — phần mặt vẽ trong face.js (style.animal).
import * as THREE from 'three';
import { toon, part, ellipsoid, G, outlineFineMat } from './toon.js';
import { shadeHex } from './character.js';

const SH = [0.78, 0.8, 0.9];
const FX = [0.06, 0.12, 0.06];

// mô tả từng loài. body = màu lông; ear = kiểu tai; tail = kiểu đuôi
export const ANIMALS = {
  cat:    { body: '#f0b46c', belly: '#fff0d8', muzzle: '#fff0d8', nose: '#ee8f8f', noseShape: 'tri', whiskers: true, stripes: '#c9803f', ear: 'tri', earIn: '#f5aaa8', tail: 'long', tailCol: '#f0b46c', ringCol: '#c9803f' },
  dog:    { body: '#d9a46a', belly: '#f8e6c8', muzzle: '#f8e6c8', nose: '#352826', noseShape: 'round', ear: 'floppy', earCol: '#8f5a30', tail: 'short', tailCol: '#d9a46a' },
  rabbit: { body: '#fbf6f0', belly: '#ffffff', muzzle: '#ffffff', nose: '#f2a0aa', noseShape: 'tri', teeth: true, whiskers: true, ear: 'tall', earIn: '#f6b8c4', tail: 'puff', tailCol: '#ffffff' },
  bear:   { body: '#a9754c', belly: '#e8cca2', muzzle: '#e8cca2', nose: '#352826', noseShape: 'round', ear: 'round', earIn: '#e8cca2', tail: 'stub', tailCol: '#a9754c' },
  panda:  { body: '#ffffff', limb: '#2c2c30', patch: '#2c2c30', nose: '#2c2c30', noseShape: 'round', ear: 'round', earCol: '#2c2c30', tail: 'stub', tailCol: '#ffffff' },
  pig:    { body: '#f7b9c3', belly: '#fcd0d7', muzzle: null, nose: '#ee8b9b', noseShape: 'pig', ear: 'pigtri', earCol: '#f09aa8', earIn: '#e77c8e', tail: 'curl', tailCol: '#f09aa8' },
  wolf:   { body: '#8d95a1', belly: '#e8ecf1', muzzle: '#e8ecf1', cheeks: '#e8ecf1', nose: '#25202a', noseShape: 'round', ear: 'foxtall', earIn: '#4a4452', earTip: '#3a3440', tail: 'bush', tailCol: '#8d95a1', tailTip: '#e8ecf1', limb: '#6b727d' },
  fox:    { body: '#ee8a3c', belly: '#fff4e4', muzzle: '#fff4e4', cheeks: '#fff4e4', nose: '#2c2022', noseShape: 'round', ear: 'foxtall', earIn: '#fff0dc', earTip: '#3a2a26', tail: 'bush', tailCol: '#ee8a3c', tailTip: '#fff4e4', limb: '#4a3a34' }
};

let lock = null;
const lockGeo = () => lock || (lock = new THREE.LatheGeometry([[0.001, -0.57], [0.1, -0.54], [0.26, -0.46], [0.4, -0.3], [0.46, -0.05], [0.46, 0.28], [0.3, 0.46], [0.001, 0.5]].map(q => new THREE.Vector2(q[0], q[1])), 20));
const cone = (r, h, seg = 4) => new THREE.ConeGeometry(r, h, seg, 1);

/** Trả về thông số mặt (style.animal) cho face.js */
export function animalFaceStyle(spec) {
  const A = ANIMALS[spec.animal]; if (!A) return null;
  return { patch: A.patch, muzzle: A.muzzle, nose: A.nose, noseShape: A.noseShape, whiskers: A.whiskers, teeth: A.teeth, stripes: A.stripes, cheeks: A.cheeks };
}

/** Dựng tai + đuôi + bụng. ctx = { hg, torso, R, W, hasOutfit, rAt } */
export function buildAnimalParts(spec, ctx) {
  const A = ANIMALS[spec.animal]; if (!A) return;
  const { hg, torso, R, W, hasOutfit } = ctx;
  const bodyC = spec.bodyColor || A.body, earC = spec.earColor || A.earCol || bodyC;
  const earM = toon(earC, { shade: SH, fx: FX }), inM = A.earIn ? toon(A.earIn, { shade: SH }) : null, tipM = A.earTip ? toon(A.earTip, { shade: SH }) : null;
  const FINE = { outline: outlineFineMat };

  // ---- tai (gắn vào đầu → quay theo đầu)
  for (const s of [-1, 1]) {
    switch (A.ear) {
      case 'tri': { // tai mèo: tam giác nhọn
        part(cone(0.2, 0.34, 3), earM, hg, { pos: [s * R * 0.62, R * 0.84, -R * 0.02], rot: [0, 0, -s * 0.42] });
        part(cone(0.11, 0.2, 3), inM, hg, { pos: [s * R * 0.62 - s * 0.01, R * 0.83, R * 0.04], rot: [0, 0, -s * 0.42], ...FINE }); break; }
      case 'foxtall': { // tai cáo: tam giác cao, chóp đen
        part(cone(0.19, 0.42, 3), earM, hg, { pos: [s * R * 0.58, R * 0.9, -R * 0.02], rot: [0, 0, -s * 0.3] });
        part(cone(0.1, 0.26, 3), inM, hg, { pos: [s * R * 0.58 - s * 0.01, R * 0.88, R * 0.03], rot: [0, 0, -s * 0.3], ...FINE });
        part(cone(0.06, 0.13, 3), tipM, hg, { pos: [s * R * 0.58 + s * 0.043, R * 0.9 + 0.138, -R * 0.02], rot: [0, 0, -s * 0.3], ...FINE }); break; }
      case 'tall': { // tai thỏ: dài, lòng tai hồng
        part(lockGeo(), earM, hg, { pos: [s * R * 0.38, R * 1.12, -R * 0.05], scale: [0.14, 0.62, 0.075], rot: [0, 0, -s * 0.16] });
        part(lockGeo(), inM, hg, { pos: [s * R * 0.38 - s * 0.01, R * 1.12, -R * 0.0], scale: [0.075, 0.5, 0.03], rot: [0, 0, -s * 0.16], outline: false }); break; }
      case 'floppy': // tai chó: dài cụp hai bên
        part(lockGeo(), earM, hg, { pos: [s * R * 0.93, R * 0.3, R * 0.02], scale: [0.22, 0.58, 0.13], rot: [0, 0, s * 0.3] }); break;
      case 'round': { // tai gấu / gấu trúc: tròn trên đỉnh
        part(G.sphere(1, 24, 18), earM, hg, { pos: [s * R * 0.7, R * 0.78, -R * 0.04], scale: [0.16, 0.16, 0.09] });
        if (inM) part(G.sphere(1, 16, 12), inM, hg, { pos: [s * R * 0.7, R * 0.78, R * 0.02], scale: [0.09, 0.09, 0.05], outline: false }); break; }
      case 'pigtri': { // tai heo: tam giác gập về trước
        part(cone(0.15, 0.22, 3), earM, hg, { pos: [s * R * 0.66, R * 0.78, R * 0.06], rot: [0.7, 0, -s * 0.7] });
        part(cone(0.08, 0.13, 3), inM, hg, { pos: [s * R * 0.66, R * 0.77, R * 0.1], rot: [0.7, 0, -s * 0.7], outline: false }); break; }
    }
  }

  // ---- bụng sáng màu (chỉ khi không mặc áo)
  if (A.belly && !hasOutfit) part(G.sphere(1, 28, 20), toon(spec.bellyColor || A.belly, { shade: SH }), torso, { pos: [0, 0.2, 0.5 * W], scale: [0.3 * W, 0.34, 0.1], outline: outlineFineMat });

  // ---- đuôi (gắn vào thân, thò ra bên phải để nhìn thấy từ phía trước)
  const tailM = toon(spec.tailColor || A.tailCol || bodyC, { shade: SH, fx: FX });
  const tube = (pts, r) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q => new THREE.Vector3(...q))), 28, r, 14, false);
  const cap = (p, r, m = tailM) => part(G.sphere(1, 18, 14), m, torso, { pos: p, scale: [r, r, r] });
  switch (A.tail) {
    case 'long': { // đuôi mèo: dài, cong lên, có khoang sọc
      const P = [[0.28, 0.12, -0.42], [0.5, 0.14, -0.4], [0.7, 0.3, -0.34], [0.76, 0.52, -0.3], [0.68, 0.7, -0.28]];
      part(tube(P, 0.062), tailM, torso); cap(P[4], 0.062);
      for (const k of [0.45, 0.7, 0.92]) { const c = new THREE.CatmullRomCurve3(P.map(q => new THREE.Vector3(...q))), pt = c.getPoint(k); part(G.torus(0.064, 0.016, 8, 16), toon(A.ringCol, { shade: SH }), torso, { pos: [pt.x, pt.y, pt.z], rot: [Math.PI / 2 - 0.5, 0.2, 0], ...FINE }); } break; }
    case 'short': { // đuôi chó: ngắn vểnh
      const P = [[0.3, 0.1, -0.42], [0.5, 0.2, -0.38], [0.6, 0.38, -0.34]]; part(tube(P, 0.07), tailM, torso); cap(P[2], 0.07); break; }
    case 'bush': { // đuôi cáo: to, chóp trắng
      const P = [[0.3, 0.1, -0.42], [0.55, 0.14, -0.38], [0.74, 0.3, -0.34]]; part(tube(P, 0.1), tailM, torso);
      part(G.sphere(1, 22, 16), tailM, torso, { pos: [0.8, 0.4, -0.32], scale: [0.14, 0.2, 0.14], rot: [0, 0, -0.5] });
      part(G.sphere(1, 18, 14), toon(A.tailTip, { shade: SH }), torso, { pos: [0.86, 0.56, -0.3], scale: [0.11, 0.11, 0.11], ...FINE }); break; }
    case 'puff': cap([0.36, 0.1, -0.44], 0.12); break; // thỏ: cục bông
    case 'curl': { // heo: đuôi xoắn
      part(G.torus(0.07, 0.022, 8, 20), tailM, torso, { pos: [0.34, 0.14, -0.46], rot: [0.3, 0.6, 0] });
      part(G.torus(0.045, 0.02, 8, 16), tailM, torso, { pos: [0.4, 0.18, -0.44], rot: [0.3, 0.6, 0] }); break; }
    case 'stub': cap([0.32, 0.1, -0.46], 0.1); break; // gấu / gấu trúc
  }
}
