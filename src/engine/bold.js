// Nhân vật kiểu "bold" (build=bold): đầu tròn rất to (~40% chiều cao), không thấy cổ, thân mập chắc,
// tay chân ngắn, bàn tay găng tròn to, viền đen dày đều, mặt mắt đen to + lông mày đậm, không mũi.
// Dùng lại dáng áo / hoạ tiết / tóc / mũ của build=adult, chỉ đổi tỉ lệ. Chung khung xương & động tác.
import * as THREE from 'three';
import { toon, part, ellipsoid, G, flatMat, glowMat, canvasTex, makeShadow, setOutline, outlineBoldMat, BOLD_INK } from './toon.js';
import { FACE } from './face.js';
import { makeHeadTexture, shadeHex, buildHat } from './character.js';
import { OUTFITS, ALIAS, torsoTexture, buildHair } from './adult.js';
import { buildHairBold } from './hair.js';
import { buildHand } from './hands.js';
import { sleeveTex, pantsTex, buildShoe } from './clothes.js';
import { makeHose } from './limbs.js';
import { buildCostume } from './costume.js';

const D = THREE.MathUtils.degToRad;

// tỉ lệ so với dáng áo adult: ngang to ra, cao thấp lại; phần dưới hông nén mạnh hơn (chân ngắn)
const KX = 1.55, KY = 0.85, KYLOW = 0.52, KZ = 0.85; // KZ: độ dày thân so với bề ngang
const ym = y => (y >= 0 ? y * KY : y * KYLOW);
const luma = hex => { const c = new THREE.Color(hex); return 0.299 * c.r + 0.587 * c.g + 0.114 * c.b; };

export function buildBold(ch, spec) {
  setOutline(outlineBoldMat);
  try { build(ch, spec); } finally { setOutline(null); }
}

function build(ch, spec) {
  const R = ch.R = 0.56 * spec.head, Wd = spec.width, lb = spec.limb;
  const kind = ALIAS[spec.outfit] || spec.outfit, O = OUTFITS[kind] || OUTFITS.shirt;
  ch.hipH = 0.74; ch.legScale = ch.hipH / 0.62; ch.stride = 0.6; ch.lieOffset = -0.12;

  const root = ch.root = new THREE.Group(); root.name = ch.id;
  const scaleG = new THREE.Group(); scaleG.scale.setScalar(spec.height); root.add(scaleG);
  ch.shadow = makeShadow(1.9 * Wd); scaleG.add(ch.shadow);
  const rootJ = ch.rootJ = new THREE.Group(); scaleG.add(rootJ);
  const hips = ch.hips = new THREE.Group(); hips.position.y = ch.hipH; rootJ.add(hips);
  const torso = ch.torso = new THREE.Group(); hips.add(torso);

  const shade = [0.78, 0.76, 0.82];
  const skinM = toon(spec.skin, { shade });
  const clothM = toon(spec.color, { shade }), clothDark = toon(shadeHex(spec.color, 1.18), { shade });
  const pantsM = toon(spec.pants, { shade }), shoeM = toon(spec.shoes, { shade });
  const sx = KX * Wd, sz = KX * KZ * Wd;
  const P = (x, y, z) => [x * sx, ym(y), z * sz / 0.74]; // đổi toạ độ chi tiết thân adult -> bold

  // thân
  const pts = O.pts.map(([r, y]) => [r, ym(y)]);
  const tMat = toon('#ffffff', { shade, map: torsoTexture(spec, O, kind, ym) });
  part(G.lathe(pts, 56), tMat, torso, { scale: [sx, 1, sz] });
  const top = ym(1.075);
  if (O.pelvis) ellipsoid(pantsM, torso, [0, -0.04, 0], [0.27 * sx, 0.12, 0.25 * sz]);

  // cổ áo
  const k = 1.35;
  switch (O.collar) {
    case 'shirt': for (const s of [-1, 1]) ellipsoid(O.collarFrom === 'color2' ? toon(spec.color2) : kind === 'bo' ? clothM : toon(shadeHex(spec.color, 0.95)), torso, P(s * 0.075, 1.0, 0.13), [0.09 * k, 0.035 * k, 0.065 * k], [0.65, 0, s * 0.55]); break;
    case 'crew': part(G.torus(0.13, 0.03, 8, 28), clothDark, torso, { pos: [0, top - 0.04, 0.02], rot: [Math.PI / 2 + 0.25, 0, 0], scale: [Wd, 0.85, 1] }); break;
    case 'mandarin': part(G.torus(0.12, 0.04, 8, 28), clothDark, torso, { pos: [0, top - 0.01, 0.01], rot: [Math.PI / 2 + 0.15, 0, 0] }); break;
    case 'stand': part(G.torus(0.15, 0.055, 8, 28), clothDark, torso, { pos: [0, top - 0.04, 0], rot: [Math.PI / 2 + 0.1, 0, 0], scale: [Wd, 0.9, 1] }); break;
    case 'hood': // mũ trùm dồn sau gáy + viền cổ dày
      ellipsoid(clothM, torso, [0, top - 0.08, -0.24 * Wd], [0.36 * Wd, 0.2, 0.2]);
      part(G.torus(0.2, 0.06, 10, 32), clothM, torso, { pos: [0, top - 0.06, 0.02], rot: [Math.PI / 2 + 0.3, 0, 0], scale: [Wd, 0.9, 1] });
      break;
    // cardigan: chỉ một vòng cổ áo choàng ôm quanh cổ (nẹp áo đã vẽ trên vải). Không dựng khối ve trước ngực: nhìn như ngực lồi.
    case 'shawl': part(G.torus(0.17, 0.05, 10, 32), toon(shadeHex(spec.color, 0.9)), torso, { pos: [0, top - 0.06, -0.03], rot: [Math.PI / 2 + 0.4, 0, 0], scale: [Wd * 1.05, 0.95, 1] }); break;
    // vest: ve áo ép mỏng, dán sát thân (không nhô ra)
    case 'lapel': for (const s of [-1, 1]) ellipsoid(clothDark, torso, [s * 0.11 * Wd, ym(0.84), 0.37 * Wd], [0.06, 0.15, 0.012], [-0.35, 0, -s * 0.35]); break;
  }
  if (spec.scarf) part(G.torus(0.2, 0.08), toon(spec.scarf), torso, { pos: [0, top - 0.04, 0.01], rot: [Math.PI / 2, 0, 0], scale: [1.1 * Wd, 1, 1] });

  // tay: ngắn, mập, găng tay tròn to
  const loose = O.loose || 1, sY = ym(0.86), sX = 0.4 * sx / KX + 0.02;
  const sleeveM = O.sleeveFrom === 'color2' ? toon(spec.color2, { shade }) : clothM, cuffM = O.sleeveFrom === 'color2' ? toon(shadeHex(spec.color2, 1.15)) : clothDark;
  const sleeveTM = toon('#ffffff', { shade, map: sleeveTex(O.sleeveFrom === 'color2' ? spec.color2 : spec.color) }); // tay áo có nếp khuỷu + chỉ
  const limbs = ch.limbs = [];
  const makeArm = side => {
    const shoulder = new THREE.Group(); shoulder.position.set(side * sX, sY, 0); torso.add(shoulder);
    ellipsoid(sleeveM, shoulder, [0, -0.02, 0], [0.13 * loose, 0.13 * loose, 0.13 * loose]);
    const elbow = new THREE.Group(); elbow.position.y = -0.32; shoulder.add(elbow);
    const rUp = +(0.105 * lb * (O.sleeve === 'short' ? 1 : loose)).toFixed(3);
    if (spec.stiff) { if (O.sleeve === 'short') { part(G.capsule(+(0.12 * loose).toFixed(3), 0.06), sleeveM, shoulder, { pos: [0, -0.1, 0] }); part(G.capsule(+(0.085 * lb).toFixed(3), 0.16), skinM, shoulder, { pos: [0, -0.2, 0] }); }
    else part(G.capsule(rUp, 0.2), sleeveTM, shoulder, { pos: [0, -0.17, 0] });
    if (O.sleeve === 'short') part(G.capsule(+(0.08 * lb).toFixed(3), 0.16), skinM, elbow, { pos: [0, -0.12, 0] });
    else { part(G.capsule(+(0.098 * lb * loose).toFixed(3), 0.16), sleeveTM, elbow, { pos: [0, -0.12, 0] }); part(G.torus(+(0.095 * loose).toFixed(3), 0.03, 8, 20), cuffM, elbow, { pos: [0, -0.25, 0], rot: [Math.PI / 2, 0, 0] }); }
    } // hết nhánh tay cứng cũ
    if (!spec.stiff) { // tay ống cao su: uốn cong mềm qua khuỷu
      const hs = [];
      if (O.sleeve === 'short') { hs.push(makeHose(shoulder, sleeveM, { r0: 0.12 * loose, r1: 0.1 * loose, u0: 0, u1: 0.3 })); hs.push(makeHose(shoulder, skinM, { r0: 0.085 * lb, r1: 0.076 * lb, u0: 0.26, u1: 1 })); }
      else { hs.push(makeHose(shoulder, sleeveTM, { r0: rUp, r1: 0.096 * lb * loose })); part(G.torus(+(0.095 * loose).toFixed(3), 0.03, 8, 20), cuffM, elbow, { pos: [0, -0.25, 0], rot: [Math.PI / 2, 0, 0] }); }
      const S0 = new THREE.Vector3(0, -0.01, 0), W = new THREE.Vector3();
      limbs.push(() => { W.set(0, -0.3, 0).applyQuaternion(elbow.quaternion).add(elbow.position); for (const h of hs) h.update(S0, elbow.position, W); });
    }
    const hand = new THREE.Group(); hand.position.y = -0.36; elbow.add(hand);
    const rig = spec.mitten ? null : buildHand(hand, skinM, side, 1.3); // bàn tay có ngón (spec.mitten = găng tròn cũ)
    if (!rig) { part(G.sphere(0.13, 28, 20), skinM, hand, { scale: [1, 1.08, 0.85] }); part(G.sphere(0.055, 18, 12), skinM, hand, { pos: [-side * 0.1, 0.05, 0.06], scale: [1, 1.3, 1] }); }
    return { shoulder, elbow, hand, baseY: sY, rig };
  };
  ch.armA = makeArm(-1); ch.armB = makeArm(1);
  ch.phone = new THREE.Group(); ch.phone.position.set(-0.02, -0.04, 0.13); ch.phone.rotation.set(-1.2, 0, 0); ch.armB.hand.add(ch.phone);
  part(G.box(0.15, 0.27, 0.03, 0.018), toon('#1f2228'), ch.phone);
  ch.phoneScreen = new THREE.Mesh(new THREE.PlaneGeometry(0.125, 0.235), glowMat('#cfe0ff')); ch.phoneScreen.position.z = -0.017; ch.phoneScreen.rotation.y = Math.PI; ch.phone.add(ch.phoneScreen);
  ch.phone.visible = false;

  // chân: ngắn, chắc, giày tròn
  const legM = O.bareLegs ? toon(spec.legColor || spec.skin, { shade }) : toon('#ffffff', { shade, map: pantsTex(spec.pants) }), wide = O.widePants ? 1.25 : 1;
  const makeLeg = side => {
    const hip = new THREE.Group(); hip.position.set(side * 0.17 * Wd, -0.03, 0); hips.add(hip);
    if (spec.stiff) part(G.capsule(+((O.bareLegs ? 0.095 : 0.13 * wide) * lb).toFixed(3), 0.14), legM, hip, { pos: [0, -0.17, 0] });
    const knee = new THREE.Group(); knee.position.y = -0.33; hip.add(knee);
    if (spec.stiff) part(G.capsule(+((O.bareLegs ? 0.088 : 0.12 * wide) * lb).toFixed(3), 0.14), legM, knee, { pos: [0, -0.14, 0] });
    else { // chân ống cao su: hông → gối → cổ chân
      const h = makeHose(hip, legM, { r0: (O.bareLegs ? 0.095 : 0.13 * wide) * lb, r1: (O.bareLegs ? 0.085 : 0.118 * wide) * lb });
      const S0 = new THREE.Vector3(0, 0.02, 0), A = new THREE.Vector3();
      limbs.push(() => { A.set(0, -0.27, 0).applyQuaternion(knee.quaternion).add(knee.position); h.update(S0, knee.position, A); });
    }
    if (!O.bareLegs) part(G.torus(+(0.12 * wide).toFixed(3), 0.025, 8, 20), toon(shadeHex(spec.pants, 1.2)), knee, { pos: [0, -0.26, 0], rot: [Math.PI / 2, 0, 0] });
    buildShoe(knee, spec, shoeM, shade); // giày thể thao / giày da
    return { hip, knee };
  };
  ch.legA = makeLeg(-1); ch.legB = makeLeg(1);

  // đầu: to, tròn, ngồi thẳng lên vai (che cổ)
  const HS = [1, 0.96, 0.95];
  const headPivot = ch.headPivot = new THREE.Group(); headPivot.position.y = top - 0.04; headPivot.rotation.order = 'YXZ'; torso.add(headPivot);
  const hg = ch.headGroup = new THREE.Group(); hg.position.y = R * 0.88; headPivot.add(hg);
  part(new THREE.SphereGeometry(R, 64, 48), toon('#ffffff', { shade: [0.84, 0.83, 0.88], map: makeHeadTexture(spec) }), hg, { scale: HS });
  ch.faceCv = document.createElement('canvas'); ch.faceCv.width = FACE.W * FACE.SCALE; ch.faceCv.height = FACE.H * FACE.SCALE;
  ch.faceCtx = ch.faceCv.getContext('2d'); ch.faceTex = canvasTex(ch.faceCv);
  const faceGeo = new THREE.SphereGeometry(R * 1.006, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT));
  const face = new THREE.Mesh(faceGeo, flatMat(ch.faceTex, { transparent: true })); face.scale.set(...HS); hg.add(face);
  const darkSkin = luma(spec.skin) < 0.3;
  ch.faceStyle = { bold: true, ink: darkSkin ? '#f4f2ee' : BOLD_INK, eyes: spec.eyes, lashes: spec.lashes, brows: spec.brows === 'none' ? 'thick' : spec.brows,
    browColor: spec.browColor || (darkSkin ? '#f4f2ee' : BOLD_INK), glasses: spec.glasses, mustache: spec.mustache, freckles: spec.freckles, cheekLines: false,
    ...faceExtras(spec) };
  ch._faceKey = '';
  ch.tufts = new THREE.Group(); hg.add(ch.tufts);
  buildHairBold(ch, spec, hg, R);
  // lớp lông mày: mặt cầu lớn hơn tóc mái một chút → lông mày luôn hiện đè lên tóc (kiểu vẽ hoạt hình)
  ch.browCv = document.createElement('canvas'); ch.browCv.width = ch.faceCv.width; ch.browCv.height = ch.faceCv.height; /* lớp lông mày riêng: tắt */ ch.browTex = canvasTex(ch.browCv);
  if (false) { const bgeo = new THREE.SphereGeometry(R * 1.075, 64, 48, Math.PI / 2 - D(FACE.LON / 2), D(FACE.LON), D(90 - FACE.TOP), D(FACE.LAT)); const bm = new THREE.Mesh(bgeo, flatMat(ch.browTex, { transparent: true })); bm.scale.set(...HS); bm.renderOrder = 2; hg.add(bm); }
  if (spec.hat) buildHat(spec, hg, R);
  buildCostume(ch, spec, { torso, hips, hg, R, top, sx, sz, O, Wd, ground: -ch.hipH, ym, inv: y => (y >= 0 ? y / KY : y / KYLOW) });
}

// chi tiết vẽ 2D trên mặt: sẹo, bịt mắt, kiểu ria, râu quanh miệng, râu lún phún, nếp nhăn, nốt ruồi, son môi
export function faceExtras(spec) {
  return { scar: spec.scar, scarSide: spec.scarSide, eyepatch: spec.eyepatch, mustacheStyle: spec.mustacheStyle, beard: spec.beard, beardStyle: spec.beardStyle,
    stubble: spec.stubble, wrinkles: spec.wrinkles, mole: spec.mole, lips: spec.lips, eyebags: spec.eyebags, skin: spec.skin, eyeColor: spec.eyeColor, nose: spec.nose, blushBase: spec.blushBase ?? (spec.blush ? 0.45 : spec.lashes ? 0.34 : 0.2) };
}
