// BÀN TAY có ngón (kiểu bold): lòng bàn tay + 4 ngón 2 đốt + ngón cái 2 đốt, móng tay nhỏ.
// Dáng tay (HAND_POSES) chuyển mượt theo động tác / cảm xúc: thả lỏng, xoè, nắm đấm, chỉ, chữ V, like, cào.
import * as THREE from 'three';
import { toon, part, G } from './toon.js';

// độ co từng ngón [trỏ, giữa, áp út, út, cái] (0 = duỗi, 1.6 = co hết); spread = độ xoè ngón
export const HAND_POSES = {
  relaxed: { c: [0.45, 0.55, 0.65, 0.75, 0.25], spread: 0.05 },
  open: { c: [0.05, 0.03, 0.06, 0.1, -0.6], spread: 0.3 },
  fist: { c: [1.6, 1.6, 1.6, 1.6, 1.05], spread: 0 },
  point: { c: [0, 1.6, 1.6, 1.6, 1.05], spread: 0 },
  peace: { c: [0, 0, 1.6, 1.6, 1.05], spread: 0.75 },
  thumbsup: { c: [1.6, 1.6, 1.6, 1.6, -1.45], spread: 0 },
  claw: { c: [0.85, 0.9, 0.9, 0.95, 0.55], spread: 0.3 }, // cào cấu, uất ức
  limp: { c: [0.3, 0.35, 0.4, 0.45, 0.15], spread: 0.02 }
};

/** Dựng bàn tay trong nhóm `hand` (gốc = cổ tay, ngón chỉ xuống -y). side: -1 / 1. Trả về rig để đặt dáng. */
export function buildHand(hand, skinM, side, k = 1) {
  const inward = -side, rig = { fingers: [], thumb: null, cur: null, side };
  const root = new THREE.Group(); root.position.y = 0.075 * k; root.scale.setScalar(k); hand.add(root); rig.root = root;
  const nailM = toon('#fbe9e4', { shade: [0.9, 0.88, 0.9] });
  // lòng bàn tay: khối bo tròn, dẹt theo hướng lòng tay (x), rộng theo z
  part(G.box(0.095, 0.15, 0.17, 0.045), skinM, root, { pos: [0, -0.07, 0] });
  // 4 ngón: trỏ (trước, +z) → út (sau)
  const Z = [0.058, 0.02, -0.018, -0.054], LEN = [[0.05, 0.045], [0.058, 0.05], [0.05, 0.045], [0.038, 0.036]];
  for (let i = 0; i < 4; i++) {
    const p1 = new THREE.Group(); p1.position.set(0, -0.14, Z[i]); root.add(p1);
    const [l1, l2] = LEN[i], r = i === 3 ? 0.027 : 0.031;
    part(G.capsule(r, l1), skinM, p1, { pos: [0, -l1 / 2 - r * 0.4, 0] });
    const p2 = new THREE.Group(); p2.position.y = -l1 - r * 0.8; p1.add(p2);
    part(G.capsule(r * 0.94, l2), skinM, p2, { pos: [0, -l2 / 2 - r * 0.3, 0] });
    part(G.sphere(1, 12, 8), nailM, p2, { pos: [-inward * r * 0.55, -l2 - r * 0.2, 0], scale: [r * 0.35, r * 0.6, r * 0.7], outline: false }); // móng (mặt mu tay)
    rig.fingers.push({ p1, p2, z: Z[i] });
  }
  // ngón cái: mép trước, chĩa xuống-trước-vào trong
  const t1 = new THREE.Group(); t1.position.set(inward * 0.02, -0.04, 0.085); root.add(t1);
  part(G.capsule(0.034, 0.048), skinM, t1, { pos: [0, -0.045, 0] });
  const t2 = new THREE.Group(); t2.position.y = -0.085; t1.add(t2);
  part(G.capsule(0.031, 0.036), skinM, t2, { pos: [0, -0.034, 0] });
  part(G.sphere(1, 12, 8), nailM, t2, { pos: [-inward * 0.018, -0.06, 0.012], scale: [0.012, 0.02, 0.022], outline: false });
  rig.thumb = { t1, t2 };
  setHandPose(rig, 'relaxed', 1);
  return rig;
}

/** Đặt dáng tay, chuyển mượt (rate 0..1 mỗi khung; 1 = tức thì) */
export function setHandPose(rig, name, rate = 0.25) {
  const P = HAND_POSES[name] || HAND_POSES.relaxed;
  if (!rig.cur) rig.cur = { c: [...P.c], spread: P.spread };
  const cur = rig.cur; for (let i = 0; i < 5; i++) cur.c[i] += (P.c[i] - cur.c[i]) * rate; cur.spread += (P.spread - cur.spread) * rate;
  const sgn = -rig.side; // co ngón về phía lòng bàn tay (hướng vào người)
  rig.fingers.forEach((f, i) => {
    const c = cur.c[i];
    f.p1.rotation.set((f.z > 0 ? -1 : 1) * cur.spread * Math.abs(f.z) * 9, 0, sgn * c * 0.62);
    f.p2.rotation.set(0, 0, sgn * c * 0.85);
  });
  const ct = cur.c[4];
  rig.thumb.t1.rotation.set(-0.5 + ct * 0.75, 0, sgn * (0.35 + Math.max(0, ct) * 0.55));
  rig.thumb.t2.rotation.set(-Math.max(0, ct) * 0.7, 0, 0);
}

/** Chọn dáng tay [tay A, tay B] theo cử chỉ đang làm, tư thế giữ, cảm xúc, đang nói hay không */
export function pickHands(gesture, stance, expr, speaking) {
  const G2 = {
    point: ['relaxed', 'point'], thumbsup: ['relaxed', 'thumbsup'], wave: ['relaxed', 'open'], wavebig: ['open', 'open'],
    present: ['open', 'open'], explain: ['open', 'open'], clap: ['open', 'open'], cheer: ['fist', 'fist'], punch: ['fist', 'fist'],
    shrug: ['open', 'open'], facepalm: ['open', 'relaxed'], scratch: ['claw', 'relaxed'], stomp: ['fist', 'fist'], gasp: ['open', 'open'],
    laugh: ['open', 'open'], cry: ['fist', 'fist'], bow: ['limp', 'limp'], think: ['relaxed', 'fist'], talk: ['open', 'open']
  };
  if (gesture && G2[gesture]) return G2[gesture];
  const S = { hips: ['fist', 'fist'], crossarms: ['relaxed', 'relaxed'], covermouth: ['open', 'open'], pressear: ['open', 'open'], hugself: ['claw', 'claw'], cower: ['claw', 'claw'], ready: ['fist', 'fist'] };
  if (stance && S[stance]) return S[stance];
  const E = {
    angry: 'fist', furious: 'fist', phatdien: 'fist', determined: 'fist', uatuc: 'claw', terrified: 'open', scared: 'claw', shocked: 'open',
    surprised: 'open', sungsuong: 'open', gaokhoc: 'open', happy: 'open', laugh: 'open', starry: 'open', nervous: 'claw', camnin: 'fist',
    dead: 'limp', melt: 'limp', catan: 'limp', gloomy: 'limp', sad: 'limp', sleepy: 'limp', cool: 'relaxed', nhamhiem: 'claw', love: 'relaxed', meme: 'peace'
  };
  const e = E[expr];
  if (e) return e === 'peace' ? ['relaxed', 'peace'] : [e, e];
  return speaking ? ['open', 'relaxed'] : ['relaxed', 'relaxed'];
}
