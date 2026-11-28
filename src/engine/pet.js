// THÚ CƯNG (build=pet): thân nằm ngang trên 4 chân ngắn, đầu to kiểu chibi, tai/đuôi/vòng cổ đúng loài.
// Dùng lại khung xương của nhân vật: tay A/B = hai chân TRƯỚC, chân A/B = hai chân SAU → đi bộ (đi chéo), biểu cảm, chuyển cảnh chạy như thường.
// Mặt vẽ canvas như cục bột (mắt chấm có điểm sáng, mõm/mũi/ria/răng thỏ… trong face.js, style.animal). Đuôi vẫy (ch.wag).
// Dùng:  @char bi build=pet pet=corgi   (corgi | tabby | tuxedo | rabbit | hamster | pug)
//        tuỳ chọn: bodyColor, whiteColor, collar=#hex|none, bell=false, height, width
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, makeShadow, setOutline, makeBeanOutline, outlineFineMat, BOLD_INK } from './toon.js';
import { FACE } from './face.js';
import { shadeHex } from './character.js';
import { makeHose } from './limbs.js';

const D = THREE.MathUtils.degToRad;
const SH = [0.78, 0.8, 0.9];          // bóng xanh lạnh nhẹ
const FUR = [0.04, 0.12, 0.07];       // lông: mảng sáng, bóng lõi, tối sát đất
const FINE = { outline: outlineFineMat };

// size = hệ số `height` mặc định theo KÍCH THƯỚC THẬT (1 đv ≈ 1 m): corgi cao vai ~30 cm, mèo ~25 cm, thỏ ~20 cm, hamster ~6 cm, pug ~30 cm
export const PETS = {
  corgi:   { size: 0.42, body: '#eba35a', white: '#fff6e8', muzzle: '#fff6e8', blaze: '#fff6e8', nose: '#2b2022', noseShape: 'round', ear: 'tri', earIn: '#f4b0ac', socks: true, bib: true, tail: 'nub', fluff: true },
  tabby:   { size: 0.4, body: '#dba26a', white: '#fff0dc', muzzle: '#fff0dc', nose: '#e98d8d', noseShape: 'tri', whiskers: true, stripes: '#9a6431', bodyStripes: '#a86d36', ear: 'tri', earIn: '#f4a9a8', socks: true, bib: true, tail: 'long', tailTip: '#9a6431', fluff: true },
  tuxedo:  { size: 0.4, body: '#35333b', white: '#ffffff', muzzle: '#ffffff', nose: '#f0a0a8', noseShape: 'tri', whiskers: true, ear: 'tri', earIn: '#f4a9a8', socks: true, bib: true, tail: 'long', tailTip: '#ffffff', fluff: true },
  rabbit:  { size: 0.33, body: '#f2eae0', white: '#ffffff', muzzle: '#ffffff', nose: '#f2a0aa', noseShape: 'tri', whiskers: true, teeth: true, ear: 'lop', earIn: '#f6b8c4', bib: true, tail: 'puff' },
  hamster: { size: 0.13, body: '#e6b878', white: '#fff4e0', muzzle: '#fff4e0', pouch: '#fff4e0', nose: '#f0a0a8', noseShape: 'tri', ear: 'round', earIn: '#f5b3b0', tail: 'none', round: true, bib: true },
  pug:     { size: 0.42, body: '#e5c797', white: '#f4e4c8', muzzle: '#6a574a', nose: '#1f1818', noseShape: 'round', muzzleK: 0.9, ear: 'fold', earCol: '#4a3b34', tail: 'curl', socks: false, bib: false, wide: true }
};

// các hình thô dùng chung
let lock = null;
const lockGeo = () => lock || (lock = new THREE.LatheGeometry([[0.001, -0.57], [0.1, -0.54], [0.26, -0.46], [0.4, -0.3], [0.46, -0.05], [0.46, 0.28], [0.3, 0.46], [0.001, 0.5]].map(q => new THREE.Vector2(q[0], q[1])), 20));
const cone = (r, h, seg = 3) => new THREE.ConeGeometry(r, h, seg, 1);

export function buildPet(ch, spec) {
  const sz = spec.height || 1; setOutline(makeBeanOutline(1.45 * Math.min(1, Math.max(0.5, Math.sqrt(sz / 0.42) / 0.65)))); // vật nhỏ → nét mảnh hơn cho khỏi nuốt mặt
  try { build(ch, spec); } finally { setOutline(null); }
}

function build(ch, spec) {
  const P = PETS[spec.pet || spec.animal] || PETS.corgi;
  const W = spec.width || 1, lb = spec.limb || 1, R = ch.R = (P.round ? 0.34 : 0.36) * (spec.head || 1);
  const bodyC = spec.bodyColor || P.body, whiteC = spec.whiteColor || P.white || bodyC;
  ch.hipH = 0.22; ch.legScale = ch.hipH / 0.62; ch.stride = 0.3; ch.lieOffset = -0.05;

  const root = ch.root = new THREE.Group(); root.name = ch.id;
  const scaleG = new THREE.Group(); scaleG.scale.setScalar(spec.height || 1); root.add(scaleG);
  ch.shadow = makeShadow(1.4 * W); scaleG.add(ch.shadow);
  const rootJ = ch.rootJ = new THREE.Group(); scaleG.add(rootJ);
  const hips = ch.hips = new THREE.Group(); hips.position.y = ch.hipH; rootJ.add(hips);
  const torso = ch.torso = new THREE.Group(); hips.add(torso);

  const bodyM = toon(bodyC, { shade: SH, fx: FUR }), whiteM = toon(whiteC, { shade: SH, fx: FUR });
  const earC = spec.earColor || P.earCol || bodyC, earM = toon(earC, { shade: SH, fx: FUR }), inM = P.earIn ? toon(P.earIn, { shade: SH }) : null;
  const pawM = P.socks ? whiteM : bodyM;

  // ---- thân: hình trứng nằm ngang (mặt trước +z). bz = nửa chiều dài
  const [bx, by, bz] = (P.round ? [0.33, 0.31, 0.4] : P.wide ? [0.33, 0.28, 0.46] : [0.3, 0.27, 0.5]);
  part(G.sphere(1, 56, 40), bodyM, torso, { pos: [0, 0.15, 0], scale: [bx * W, by, bz] });
  if (P.bib) part(G.sphere(1, 24, 18), whiteM, torso, { pos: [0, 0.1, bz * 0.8], scale: [0.18 * W, 0.2, 0.15], ...FINE }); // yếm ngực trắng
  if (P.bodyStripes) { // vằn mèo: nửa vòng quanh lưng
    const sm = toon(P.bodyStripes, { shade: [0.9, 0.9, 0.95] });
    for (const z of [-0.3, -0.16, -0.02, 0.12, 0.26]) { const k = Math.sqrt(1 - (z / bz) ** 2) * 1.015; const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.045, 6, 28, Math.PI), sm);
      m.scale.set(bx * W * k, by * k, 0.3); m.position.set(0, 0.15, z); m.rotation.z = 0; torso.add(m); }
  }

  // ---- 4 chân: tay A/B = chân trước, chân A/B = chân sau (ống cao su ngắn + bàn chân tròn, tất trắng)
  const limbs = ch.limbs = [];
  const sY = 0.04;
  const paw = (parent, sx) => { // bàn chân: ellipsoid + 3 ngón nhỏ vẽ bằng khe
    part(G.sphere(1, 22, 16), pawM, parent, { pos: [0, -0.015, 0.025], scale: [0.092, 0.062, 0.11 * sx] });
  };
  const makeArm = side => {
    const shoulder = new THREE.Group(); shoulder.position.set(side * 0.19 * W, sY, bz * 0.6); torso.add(shoulder);
    const elbow = new THREE.Group(); elbow.position.y = -0.1 * lb; shoulder.add(elbow);
    const h = makeHose(shoulder, bodyM, { r0: 0.082, r1: 0.072 });
    const S0 = new THREE.Vector3(), Wp = new THREE.Vector3();
    limbs.push(() => { Wp.set(0, -0.1 * lb, 0).applyQuaternion(elbow.quaternion).add(elbow.position); h.update(S0, elbow.position, Wp); });
    const hand = new THREE.Group(); hand.position.y = -0.11 * lb; elbow.add(hand); paw(hand, 1);
    return { shoulder, elbow, hand, baseY: sY, rig: null };
  };
  ch.armA = makeArm(-1); ch.armB = makeArm(1);
  ch.phone = new THREE.Group(); ch.phone.visible = false; ch.armB.hand.add(ch.phone);
  ch.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.01, 0.01), glowMat('#cfe0ff')); ch.phone.add(ch.phoneScreen);
  const makeLeg = side => {
    const hip = new THREE.Group(); hip.position.set(side * 0.2 * W, sY, -bz * 0.55); hips.add(hip);
    const knee = new THREE.Group(); knee.position.y = -0.1 * lb; hip.add(knee);
    const h = makeHose(hip, bodyM, { r0: 0.09, r1: 0.075 });
    const S0 = new THREE.Vector3(), A = new THREE.Vector3();
    limbs.push(() => { A.set(0, -0.1 * lb, 0).applyQuaternion(knee.quaternion).add(knee.position); h.update(S0, knee.position, A); });
    const foot = new THREE.Group(); foot.position.y = -0.11 * lb; knee.add(foot); paw(foot, 1.05);
    return { hip, knee };
  };
  ch.legA = makeLeg(-1); ch.legB = makeLeg(1);

  // ---- đầu to ở phía trước thân + cổ/ngực (che chỗ nối)
  part(G.sphere(1, 28, 20), bodyM, torso, { pos: [0, 0.2, bz * 0.66], scale: [0.21 * W, 0.2, 0.2] }); // cổ
  const headPivot = ch.headPivot = new THREE.Group(); headPivot.position.set(0, 0.42, bz * 0.84); headPivot.rotation.order = 'YXZ'; torso.add(headPivot);
  const hg = ch.headGroup = new THREE.Group(); headPivot.add(hg);
  const HS = P.wide ? [1.16, 0.95, 1.0] : [1.08, 0.96, 1.0];
  part(new THREE.SphereGeometry(R, 64, 48), bodyM, hg, { scale: HS });
  ch.faceCv = document.createElement('canvas'); ch.faceCv.width = FACE.W * FACE.SCALE; ch.faceCv.height = FACE.H * FACE.SCALE;
  ch.faceCtx = ch.faceCv.getContext('2d'); ch.faceTex = canvasTex(ch.faceCv);
  const faceGeo = new THREE.SphereGeometry(R * 1.04, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT));
  const face = new THREE.Mesh(faceGeo, flatMat(ch.faceTex, { transparent: true })); face.scale.set(...HS); hg.add(face);
  ch.faceStyle = { bold: true, bean: true, beanNose: false, ink: BOLD_INK, eyes: 'dot', brows: 'none', browColor: BOLD_INK, cheekLines: false,
    zoom: spec.faceZoom || 1.42, zoomY: 2, eyeSpread: P.wide ? 0.95 : 0.88, faceUp: 4, blushBase: 0.34, skin: bodyC, lashes: spec.lashes,
    animal: { muzzle: P.muzzle, nose: P.nose, noseShape: P.noseShape, whiskers: P.whiskers, teeth: P.teeth, stripes: P.stripes, cheeks: P.cheeks, blaze: P.blaze, pouch: P.pouch, muzzleK: P.muzzleK, pet: true } };
  ch._faceKey = '';
  ch.tufts = new THREE.Group(); hg.add(ch.tufts);
  ch.browCv = document.createElement('canvas'); ch.browCv.width = ch.faceCv.width; ch.browCv.height = ch.faceCv.height; ch.browTex = canvasTex(ch.browCv);

  // ---- tai (kích thước thiết kế cho R=0.56 → thu theo R)
  const k = R / 0.56, eg = new THREE.Group(); eg.scale.setScalar(k); hg.add(eg); const Rn = R / k;
  for (const s of [-1, 1]) {
    switch (P.ear) {
      case 'tri': part(cone(0.2, 0.34), earM, eg, { pos: [s * Rn * 0.6, Rn * 0.86, -Rn * 0.04], rot: [0, 0, -s * 0.38] });
        part(cone(0.11, 0.2), inM, eg, { pos: [s * Rn * 0.6 - s * 0.01, Rn * 0.85, Rn * 0.03], rot: [0, 0, -s * 0.38], ...FINE }); break;
      case 'lop': // tai thỏ cụp dài hai bên
        part(lockGeo(), earM, eg, { pos: [s * Rn * 0.78, Rn * 0.52, -Rn * 0.05], scale: [0.16, 0.5, 0.09], rot: [0, 0, s * 0.3] });
        part(lockGeo(), inM, eg, { pos: [s * Rn * 0.74, Rn * 0.5, Rn * 0.0], scale: [0.09, 0.4, 0.04], rot: [0, 0, s * 0.3], outline: false }); break;
      case 'round': part(G.sphere(1, 24, 18), earM, eg, { pos: [s * Rn * 0.68, Rn * 0.8, -Rn * 0.02], scale: [0.13, 0.13, 0.07] });
        part(G.sphere(1, 16, 12), inM, eg, { pos: [s * Rn * 0.68, Rn * 0.8, Rn * 0.03], scale: [0.075, 0.075, 0.04], outline: false }); break;
      case 'fold': // tai bẹt gập xuống của chó pug
        part(cone(0.17, 0.24), earM, eg, { pos: [s * Rn * 0.7, Rn * 0.7, Rn * 0.05], rot: [0.85, 0, -s * 0.95] }); break;
    }
  }
  if (P.fluff) for (const s of [-1, 1]) for (const [dy, dz, sc, rz] of [[-0.12, 0.12, 1, 1.0], [-0.28, 0.16, 0.8, 0.7]]) // túm lông má
    part(cone(0.11 * k * sc, 0.2 * k * sc, 4), bodyM, hg, { pos: [s * R * 1.02, R * dy, R * dz], rot: [0, 0, -s * (Math.PI / 2 + 0.2 * rz)], outline: outlineFineMat });

  // ---- đuôi (ch.tail lắc theo quán tính; ch.wag vẫy ngang)
  const wag = ch.wag = new THREE.Group(); wag.position.set(0, 0.2, -bz * 0.92); torso.add(wag);
  const tail = ch.tail = new THREE.Group(); wag.add(tail);
  const tailM = toon(spec.tailColor || bodyC, { shade: SH, fx: FUR }), tipM = P.tailTip ? toon(P.tailTip, { shade: SH }) : null;
  const tube = (pts, r) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(q => new THREE.Vector3(...q))), 24, r, 12, false);
  switch (P.tail) {
    case 'long': { const Pt = [[0, 0, 0], [0, 0.04, -0.14], [0, 0.18, -0.26], [0, 0.36, -0.27], [0, 0.5, -0.2]];
      part(tube(Pt, 0.05), tailM, tail); part(G.sphere(1, 18, 14), tipM || tailM, tail, { pos: Pt[4], scale: [0.058, 0.058, 0.058], ...FINE }); break; }
    case 'nub': part(G.sphere(1, 20, 16), tailM, tail, { pos: [0, 0.03, -0.04], scale: [0.085, 0.085, 0.085] }); break;
    case 'puff': part(G.sphere(1, 22, 16), whiteM, tail, { pos: [0, 0.05, -0.06], scale: [0.12, 0.12, 0.12] }); break;
    case 'curl': part(new THREE.TorusGeometry(0.08, 0.034, 10, 24, Math.PI * 1.7), tailM, tail, { pos: [0, 0.1, -0.04], rot: [0, Math.PI / 2, 0.5] }); break;
  }

  // ---- vòng cổ + thẻ tên + chuông
  const collarC = typeof spec.collar === 'string' && spec.collar.startsWith('#') ? spec.collar : (spec.collar === undefined ? '#d9444f' : null); // collar=#hex | (bỏ trống = đỏ) | none
  if (collarC) {
    const cm = toon(collarC, { shade: SH });
    part(new THREE.TorusGeometry(0.235 * W, 0.042, 10, 36), cm, torso, { pos: [0, 0.07, bz * 0.74], rot: [Math.PI / 2 - 0.15, 0, 0], outline: outlineFineMat });
    if (spec.bell !== false) { part(G.sphere(1, 18, 14), toon('#f4c84a', { shade: SH, fx: [0.2, 0.1, 0] }), torso, { pos: [0, 0.0, bz * 0.74 + 0.24], scale: [0.05, 0.05, 0.05], ...FINE });
      part(G.box(0.05, 0.012, 0.012, 0.004), toon('#7a5a2a'), torso, { pos: [0, 0.045, bz * 0.74 + 0.24], outline: false }); }
  }
}
