// Thư viện chuyển động. Quy ước góc (nhìn từ camera chính diện):
//  A = tay/chân bên TRÁI màn hình, B = bên PHẢI màn hình.
//  Dang tay ra ngoài: aSz âm / bSz dương. Đưa tay ra trước: S*x âm. Gập khuỷu ra trước: *E âm.
//  Đá chân ra trước: *Leg âm. Gập gối: *Knee dương. headX dương = cúi, headY dương = quay sang phải màn hình.
import { blendFace } from './expressions.js';

export const POSE0 = {
  rootY: 0, rootRotY: 0, rootPitch: 0, squash: 1, hipsY: 0, hipAbs: 0, hipAbsW: 0, hipFrac: 1, hipFracW: 0, lean: 0, leanX: 0, torsoY: 0, shrug: 0,
  headX: 0, headY: 0, headZ: 0,
  aSx: 0, aSy: 0, aSz: -0.25, aE: -0.15, aEz: 0, aHz: 0,
  bSx: 0, bSy: 0, bSz: 0.25, bE: -0.15, bEz: 0, bHz: 0,
  aLeg: 0, bLeg: 0, aKnee: 0, bKnee: 0
};

export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
export const sstep = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const backOut = x => { const c = 1.6; x = clamp(x, 0, 1) - 1; return 1 + (c + 1) * x * x * x + c * x * x; };
/** đường bao động tác: lấy đà (lùi nhẹ ngược chiều) → bật tới, vượt quá ~10% → giữ → nhả mượt */
export const env = (t, d, a = 0.3, b = 0.35) => {
  if (t <= 0 || t >= d) return 0;
  const u = t / a, up = u >= 1 ? 1 : u < 0.22 ? -0.14 * Math.sin(Math.PI * u / 0.22) : backOut((u - 0.22) / 0.78);
  return up * sstep((d - t) / b);
};
const L = (T, k, v, e) => { T[k] = lerp(T[k], v, e); };

/** Thở + lắc lư nhẹ khi đứng yên. seed để mỗi nhân vật lệch nhịp nhau. */
export function idlePose(T, t, seed) {
  const s = seed * 7.13, br = Math.sin(t * 2.2 + s);
  T.squash = 1 + br * 0.012;
  T.headX = 0.02 + Math.sin(t * 1.1 + s) * 0.02;
  T.headZ = Math.sin(t * 0.7 + s) * 0.03;
  T.headY = Math.sin(t * 0.45 + s) * 0.08;
  T.aSz -= br * 0.02; T.bSz += br * 0.02;
  T.lean = Math.sin(t * 0.7 + s * 0.5) * 0.015;
}

// Hướng chỉ tay: theta = góc tới mục tiêu trong hệ nhân vật (0 = phía trước, dương = bên phải màn hình)
function aimArm(T, theta, lift = 0.15) {
  if (theta >= -0.25) { T.bSz = Math.PI / 2 + lift; T.bSy = theta - Math.PI / 2; T.bSx = 0; T.bE = -0.05; T.bEz = 0; }
  else { T.aSz = -Math.PI / 2 - lift; T.aSy = theta + Math.PI / 2; T.aSx = 0; T.aE = -0.05; T.aEz = 0; }
}

// ---------- ĐỘNG TÁC (diễn 1 lần) ----------
// fn(t, T, F, ctx): t = thời gian cục bộ; ctx = { theta (hướng mục tiêu), seed }
export const GESTURES = {
  wave: { dur: 2.6, fn(t, T, F) { const e = env(t, 2.6, 0.35, 0.45);
    L(T, 'bSz', 2.55, e); L(T, 'bSx', -0.25, e); L(T, 'bE', -0.1, e);
    T.bEz = (0.35 + Math.sin(t * 11) * 0.5) * e; T.bHz = Math.sin(t * 11 - 0.6) * 0.3 * e;
    T.headZ += -0.12 * e; T.lean += -0.05 * e; blendFace(F, 'happy', e * 0.8); } },
  wavebig: { dur: 2.6, fn(t, T, F) { const e = env(t, 2.6, 0.3, 0.4), s = Math.sin(t * 9);
    L(T, 'aSz', -2.6 - s * 0.3, e); L(T, 'bSz', 2.6 - s * 0.3, e); L(T, 'aE', 0, e); L(T, 'bE', 0, e);
    T.lean += s * 0.06 * e; T.rootY += Math.abs(Math.sin(t * 9)) * 0.04 * e; blendFace(F, 'happy', e); } },
  nod: { dur: 1.5, fn(t, T, F) { const e = env(t, 1.5, 0.15, 0.3); T.headX += (Math.sin(t * 10) * 0.2 + 0.05) * e; T.squash += Math.sin(t * 10) * 0.01 * e; } },
  shake: { dur: 1.6, fn(t, T, F) { const e = env(t, 1.6, 0.15, 0.3); T.headY += Math.sin(t * 11) * 0.35 * e; T.headX += 0.06 * e; } },
  shrug: { dur: 2.2, fn(t, T, F) { const e = env(t, 2.2, 0.3, 0.45);
    T.shrug += 0.1 * e; L(T, 'aSz', -0.55, e); L(T, 'bSz', 0.55, e); L(T, 'aE', -1.5, e); L(T, 'bE', -1.5, e);
    T.aSy -= 0.7 * e; T.bSy += 0.7 * e; T.headZ += 0.18 * e; T.headX -= 0.04 * e; blendFace(F, 'smug', e * 0.6); F.lookX -= 6 * e; } },
  jump: { dur: 1.45, rate: 30, fn(t, T, F) { const a0 = 0.32, a1 = 0.82, H = 1.1;
    if (t < a0) { const k = sstep(t / a0); T.squash = 1 - 0.2 * k; T.aSx = 0.7 * k; T.bSx = 0.7 * k; T.headX += 0.12 * k; T.leanX += 0.12 * k; T.hipsY -= 0.08 * k; T.aKnee = T.bKnee = 0.5 * k; T.aLeg = T.bLeg = -0.3 * k; }
    else if (t < a1) { const u = (t - a0) / (a1 - a0); T.rootY = H * Math.sin(Math.PI * u); T.squash = 1 + 0.14 * Math.abs(Math.cos(Math.PI * u));
      T.aSz = -2.6; T.bSz = 2.6; T.aE = -0.3; T.bE = -0.3; T.aLeg = -0.5; T.bLeg = -0.25; T.aKnee = 0.6; T.bKnee = 0.3; T.headX -= 0.1; F.mouthOpen = Math.max(F.mouthOpen, 0.6); }
    else { const u = (t - a1) / (1.45 - a1); T.squash = 1 - 0.22 * Math.max(0, 1 - u * 2.4) + 0.04 * Math.sin(u * 12) * (1 - u); } } },
  hop: { dur: 0.8, fn(t, T) { const u = t / 0.8; T.rootY += 0.35 * Math.sin(Math.PI * u); T.squash += 0.06 * Math.cos(Math.PI * 2 * u); T.aSz -= 0.5 * Math.sin(Math.PI * u); T.bSz += 0.5 * Math.sin(Math.PI * u); } },
  point: { dur: 2.2, fn(t, T, F, c) { const e = env(t, 2.2, 0.25, 0.4), C = { ...T };
    aimArm(C, c.theta ?? 0); for (const k of ['aSx', 'aSy', 'aSz', 'aE', 'aEz', 'bSx', 'bSy', 'bSz', 'bE', 'bEz']) L(T, k, C[k], e);
    T.leanX += 0.05 * e; T.headZ += -0.06 * e; T.headY += (c.theta ?? 0) * 0.4 * e; } },
  present: { dur: 2.4, fn(t, T, F) { const e = env(t, 2.4, 0.35, 0.45);
    L(T, 'bSz', 1.05, e); L(T, 'bSx', -0.55, e); L(T, 'bE', -0.35, e); T.bSy = lerp(T.bSy, -0.4, e); T.headY += 0.25 * e; T.headZ -= 0.08 * e; } },
  clap: { dur: 2.2, fn(t, T, F) { const e = env(t, 2.2, 0.25, 0.35), c = Math.abs(Math.sin(t * 9));
    L(T, 'aSx', -0.9, e); L(T, 'bSx', -0.9, e); L(T, 'aE', -1.0, e); L(T, 'bE', -1.0, e);
    L(T, 'aSz', 0.15 + c * 0.35, e); L(T, 'bSz', -0.15 - c * 0.35, e); T.aSy += 0.25 * e; T.bSy -= 0.25 * e;
    T.headX += Math.sin(t * 9) * 0.03 * e; blendFace(F, 'happy', e); } },
  bow: { dur: 2.4, fn(t, T, F) { const e = env(t, 2.4, 0.5, 0.6);
    T.leanX += 0.42 * e; T.headX += 0.25 * e; L(T, 'aSx', 0.25, e); L(T, 'bSx', 0.25, e); L(T, 'aSz', -0.1, e); L(T, 'bSz', 0.1, e);
    F.happyEyes = lerp(F.happyEyes, 1, e); } },
  laugh: { dur: 2.6, fn(t, T, F) { const e = env(t, 2.6, 0.2, 0.4), s = Math.sin(t * 22);
    T.leanX -= 0.12 * e; T.headX -= 0.18 * e; T.rootY += Math.abs(s) * 0.03 * e; T.shrug += s * 0.03 * e;
    L(T, 'aSx', -0.5, e); L(T, 'aE', -1.6, e); L(T, 'aSz', 0.25, e); L(T, 'bSx', -0.5, e); L(T, 'bE', -1.6, e); L(T, 'bSz', -0.25, e);
    blendFace(F, 'laugh', e); F.mouthOpen = lerp(F.mouthOpen, 0.6 + Math.abs(s) * 0.4, e); } },
  facepalm: { dur: 2.6, fn(t, T, F) { const e = env(t, 2.6, 0.35, 0.5);
    L(T, 'aSx', -1.45, e); L(T, 'aSz', 0.42, e); L(T, 'aE', -2.0, e); T.headX += 0.28 * e; T.headY += 0.1 * e; T.shrug -= 0.03 * e;
    blendFace(F, 'gloomy', e * 0.8); } },
  cheer: { dur: 2.2, fn(t, T, F) { const e = env(t, 2.2, 0.25, 0.4), b = Math.abs(Math.sin(t * 8));
    L(T, 'aSz', -2.5, e); L(T, 'bSz', 2.5, e); L(T, 'aE', -0.2, e); L(T, 'bE', -0.2, e);
    T.rootY += b * 0.18 * e; T.squash += (b - 0.5) * 0.05 * e; T.headX -= 0.1 * e; blendFace(F, 'laugh', e); } },
  thumbsup: { dur: 2.0, fn(t, T, F) { const e = env(t, 2.0, 0.25, 0.4);
    L(T, 'bSx', -0.7, e); L(T, 'bE', -1.5, e); L(T, 'bSz', 0.15, e); T.bHz = 0.3 * e; T.headZ -= 0.1 * e; T.leanX += 0.04 * e; blendFace(F, 'wink', e * 0.7); } },
  scratch: { dur: 2.4, fn(t, T, F) { const e = env(t, 2.4, 0.3, 0.45);
    L(T, 'aSz', -2.35, e); L(T, 'aSx', -0.55, e); L(T, 'aE', -1.9 + Math.sin(t * 14) * 0.12, e); T.headZ += -0.12 * e; T.headX += 0.05 * e;
    blendFace(F, 'embarrassed', e * 0.8); } },
  shiver: { dur: 2.2, fn(t, T, F) { const e = env(t, 2.2, 0.2, 0.4), j = Math.sin(t * 50) * 0.02 * e;
    T.squash -= 0.04 * e; T.shrug += 0.08 * e; T.lean += j; T.headZ += j * 2; T.headX += 0.1 * e;
    L(T, 'aSx', -0.6, e); L(T, 'aSz', 0.45, e); L(T, 'aE', -1.6, e); L(T, 'bSx', -0.6, e); L(T, 'bSz', -0.45, e); L(T, 'bE', -1.6, e); } },
  cry: { dur: 2.8, fn(t, T, F) { const e = env(t, 2.8, 0.3, 0.5), s = Math.sin(t * 16) * 0.04 * e;
    L(T, 'aSx', -1.3, e); L(T, 'aSz', 0.5, e); L(T, 'aE', -2.2, e); L(T, 'bSx', -1.3, e); L(T, 'bSz', -0.5, e); L(T, 'bE', -2.2, e);
    T.headX += 0.15 * e; T.shrug += s; blendFace(F, 'cry', e); } },
  stomp: { dur: 1.8, rate: 22, fn(t, T, F) { const e = env(t, 1.8, 0.15, 0.3), ph = t * 7, s = Math.sin(ph);
    T.aLeg = Math.min(0, s) * 0.9 * e; T.aKnee = Math.max(0, -s) * 1.1 * e; T.bLeg = Math.min(0, -s) * 0.9 * e; T.bKnee = Math.max(0, s) * 1.1 * e;
    T.rootY += Math.abs(s) * 0.05 * e; L(T, 'aSz', -0.5, e); L(T, 'bSz', 0.5, e); L(T, 'aE', -0.9, e); L(T, 'bE', -0.9, e); T.leanX += 0.08 * e;
    blendFace(F, 'angry', e * 0.7); } },
  gasp: { dur: 1.8, rate: 25, fn(t, T, F) { const e = env(t, 1.8, 0.08, 0.6);
    T.leanX -= 0.15 * e; T.rootY += 0.08 * Math.sin(Math.min(1, t / 0.25) * Math.PI) ; T.headX -= 0.1 * e;
    L(T, 'aSz', -0.9, e); L(T, 'bSz', 0.9, e); L(T, 'aE', -1.3, e); L(T, 'bE', -1.3, e); blendFace(F, 'surprised', e); } },
  sigh: { dur: 2.4, fn(t, T, F) { const e = env(t, 2.4, 0.5, 0.6), u = t / 2.4;
    T.shrug += (u < 0.35 ? sstep(u / 0.35) * 0.08 : 0.08 - sstep((u - 0.35) / 0.3) * 0.14) * e; T.headX += sstep((u - 0.35) / 0.3) * 0.2 * e;
    F.lid = lerp(F.lid, 0.6, e); F.mouthOpen = Math.max(F.mouthOpen, u > 0.35 && u < 0.7 ? 0.25 : 0); } },
  spin: { dur: 1.2, fn(t, T, F) { const u = sstep(t / 1.2); T.rootRotY += u * Math.PI * 2; T.rootY += Math.sin(u * Math.PI) * 0.2; L(T, 'aSz', -1.4, Math.sin(u * Math.PI)); L(T, 'bSz', 1.4, Math.sin(u * Math.PI)); } },
  punch: { dur: 1.6, rate: 28, fn(t, T, F) { const e = env(t, 1.6, 0.15, 0.3), p = Math.max(0, Math.sin(t * 9));
    L(T, 'bSx', -1.5 * p - 0.3, e); L(T, 'bE', -1.8 * (1 - p), e); L(T, 'bSz', 0.1, e); L(T, 'aSx', -0.6, e); L(T, 'aE', -1.8, e); T.torsoY += -0.3 * p * e; T.leanX += 0.08 * e;
    blendFace(F, 'determined', e); } },
  yawn: { dur: 2.8, fn(t, T, F) { const e = env(t, 2.8, 0.5, 0.6);
    L(T, 'aSz', -2.8, e); L(T, 'bSz', 2.8, e); L(T, 'aE', -0.6, e); L(T, 'bE', -0.6, e); T.leanX -= 0.08 * e; T.headX -= 0.2 * e; T.squash += 0.04 * e;
    F.eyeOpen = lerp(F.eyeOpen, 0, e); F.mouthOpen = lerp(F.mouthOpen, 0.9, e); F.mouthWidth = lerp(F.mouthWidth, 0.6, e); } },
  tap: { dur: 2.6, fn(t, T) { const e = env(t, 2.6, 0.3, 0.3), beats = [0.3, 0.92, 1.54, 1.9, 2.1]; let b = 0;
    for (const k of beats) { const a = t - k; if (a > -0.08 && a < 0.12) b = Math.max(b, 1 - Math.abs(a) / 0.1); }
    L(T, 'bSx', -0.85, e); L(T, 'bE', -0.75 + b * 0.25, e); L(T, 'bSz', 0.15, e); T.bHz = -b * 0.3 * e; T.headX += 0.1 * e; } },
  flinch: { dur: 1.2, fn(t, T, F) { const e = env(t, 1.2, 0.06, 0.7);
    T.squash -= 0.06 * e; T.shrug += 0.1 * e; T.leanX -= 0.1 * e; T.headX += 0.08 * e; T.rootY += 0.06 * Math.sin(Math.min(1, t / 0.2) * Math.PI);
    L(T, 'aSz', -0.7, e); L(T, 'bSz', 0.7, e); L(T, 'aE', -1.6, e); L(T, 'bE', -1.6, e); T.aSx -= 0.5 * e; T.bSx -= 0.5 * e; blendFace(F, 'scared', e); } },
  listen: { dur: 3, fn(t, T, F) { const e = env(t, 3, 0.5, 0.5); T.headZ += 0.25 * e; T.headY -= 0.25 * e; T.leanX += 0.05 * e; F.lookX = lerp(F.lookX, -6, e); F.eyeScale = lerp(F.eyeScale, 1.12, e); } },
  turnhead: { dur: 2.2, fn(t, T, F) { const e = env(t, 2.2, 0.6, 0.6); T.headY += 1.0 * e; F.lookX = lerp(F.lookX, 8, e); } },
  shudder: { dur: 1.4, fn(t, T) { const e = env(t, 1.4, 0.1, 0.5); T.lean += Math.sin(t * 45) * 0.025 * e; T.shrug += 0.05 * e; T.headZ += Math.sin(t * 38) * 0.03 * e; } },
  lookaround: { dur: 3, fn(t, T, F) { const e = env(t, 3, 0.3, 0.4); const y = Math.sin(t * 2.2) * 0.7 * e; T.headY += y; F.lookX += y * 10; } },
  explain: { dur: 2.5, fn(t, T, F) { const e = env(t, 2.5, 0.3, 0.4);
    L(T, 'bSx', -0.6 + Math.sin(t * 2.6) * 0.15, e); L(T, 'bE', -1.2 + Math.sin(t * 3.4) * 0.25, e); L(T, 'bSz', 0.35, e); T.bSy += 0.4 * e;
    L(T, 'aSx', -0.5 + Math.sin(t * 2.1 + 1) * 0.12, e); L(T, 'aE', -1.1, e); L(T, 'aSz', -0.35, e); T.aSy -= 0.4 * e; } },
  dance: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.4), b = t * Math.PI * 2 * 1.1, s = Math.sin(b);
    T.rootY += Math.abs(s) * 0.13 * e; T.lean += s * 0.12 * e; T.rootRotY += Math.sin(b * 0.5) * 0.35 * e;
    L(T, 'aSz', -1.6 - 0.9 * s, e); L(T, 'bSz', 1.6 - 0.9 * s, e); L(T, 'aE', -0.8, e); L(T, 'bE', -0.8, e);
    T.headZ -= s * 0.15 * e; T.aLeg = Math.min(0, -s) * 0.4 * e; T.bLeg = Math.min(0, s) * 0.4 * e; blendFace(F, 'happy', e); } },
  dance2: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.4), b = t * Math.PI * 2 * 1.3, s = Math.sin(b);
    T.hipsY -= Math.abs(s) * 0.06 * e; T.aKnee = T.bKnee = Math.abs(s) * 0.4 * e; T.aLeg = T.bLeg = -Math.abs(s) * 0.2 * e;
    L(T, 'aSx', -1.0 - s * 0.6, e); L(T, 'bSx', -1.0 + s * 0.6, e); L(T, 'aE', -1.4, e); L(T, 'bE', -1.4, e);
    T.torsoY += s * 0.25 * e; T.headX += Math.abs(s) * 0.1 * e; blendFace(F, 'starry', e * 0.6); } },
  think: { dur: 3, loop: true, fn(t, T, F) { const e = sstep(t / 0.5);
    L(T, 'aSx', -1.15, e); L(T, 'aSz', 0.4, e); L(T, 'aE', -2.05 + Math.sin(t * 3) * 0.04, e);
    L(T, 'bSx', -0.5, e); L(T, 'bSz', -0.3, e); L(T, 'bE', -1.5, e);
    T.headZ += 0.16 * e; T.headX -= 0.18 * e; T.headY += (0.15 + Math.sin(t * 0.8) * 0.05) * e; blendFace(F, 'thinking', e); } },
  // ---------- VIỆC NHÀ / SINH HOẠT (lặp đến lệnh kế tiếp; tự hiện đồ vật trên tay — xem ACTION_ITEMS) ----------
  mop: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), s = Math.sin(t * 5.5);
    T.leanX += 0.2 * e; T.hipsY -= 0.03 * e; T.aKnee += 0.2 * e; T.bKnee += 0.2 * e; T.torsoY += s * 0.28 * e; T.rootRotY += s * 0.12 * e;
    L(T, 'bSx', -0.75, e); L(T, 'bE', -0.35, e); L(T, 'bSz', 0.05, e); T.bSy += s * 0.35 * e;
    L(T, 'aSx', -0.95, e); L(T, 'aE', -1.0, e); L(T, 'aSz', 0.3, e); T.aSy += s * 0.25 * e;
    T.headX += 0.15 * e; T.squash += Math.abs(s) * 0.015 * e; } },
  sweep: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), s = Math.sin(t * 6.5);
    T.leanX += 0.16 * e; T.aKnee += 0.15 * e; T.bKnee += 0.15 * e; T.torsoY += s * 0.22 * e;
    L(T, 'bSx', -0.6 + s * 0.25, e); L(T, 'bE', -0.3, e); L(T, 'bSz', 0.0, e);
    L(T, 'aSx', -0.9 + s * 0.2, e); L(T, 'aE', -1.1, e); L(T, 'aSz', 0.35, e); T.headX += 0.12 * e; } },
  water: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.35), s = Math.sin(t * 2.2);
    L(T, 'bSx', -1.25 + s * 0.08, e); L(T, 'bE', -0.15, e); L(T, 'bSz', 0.12, e); T.bSy += s * 0.2 * e; T.bHz = (T.bHz || 0) - 0.5 * e;
    L(T, 'aSz', -0.55, e); L(T, 'aE', -0.4, e); T.headX += 0.12 * e; T.leanX += 0.05 * e; T.rootY += Math.abs(Math.sin(t * 4.4)) * 0.03 * e; } },
  washdish: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), c = Math.cos(t * 9), s = Math.sin(t * 9);
    L(T, 'aSx', -0.75, e); L(T, 'aE', -1.05, e); L(T, 'aSz', 0.15, e);
    L(T, 'bSx', -0.85 + s * 0.12, e); L(T, 'bE', -1.05 + c * 0.15, e); L(T, 'bSz', -0.15, e); T.bSy += c * 0.2 * e;
    T.leanX += 0.08 * e; T.headX += 0.2 * e; T.torsoY += s * 0.04 * e; } },
  massage: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.25), a = Math.max(0, Math.sin(t * 15)), b = Math.max(0, -Math.sin(t * 15));
    L(T, 'aSx', -1.25 - a * 0.15, e); L(T, 'aE', -1.1 + a * 0.9, e); L(T, 'aSz', 0.15, e);
    L(T, 'bSx', -1.25 - b * 0.15, e); L(T, 'bE', -1.1 + b * 0.9, e); L(T, 'bSz', -0.15, e);
    T.leanX += 0.06 * e; T.torsoY += (a - b) * 0.08 * e; T.headZ += (a - b) * 0.04 * e; T.rootY += (a + b) * 0.012 * e; } },
  read: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.4);
    L(T, 'aSx', -0.85, e); L(T, 'aE', -1.35, e); L(T, 'aSz', 0.32, e); L(T, 'bSx', -0.85, e); L(T, 'bE', -1.35, e); L(T, 'bSz', -0.32, e);
    T.headX += (0.22 + Math.sin(t * 1.5) * 0.03) * e; T.headY += Math.sin(t * 0.9) * 0.12 * e; } },
  write: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), s = Math.sin(t * 13);
    L(T, 'bSx', -0.7 + s * 0.03, e); L(T, 'bE', -1.25, e); L(T, 'bSz', -0.25, e); T.bSy += Math.sin(t * 1.7) * 0.15 * e;
    L(T, 'aSx', -0.6, e); L(T, 'aE', -1.4, e); L(T, 'aSz', 0.2, e); T.leanX += 0.12 * e; T.headX += 0.3 * e; } },
  eat: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), u = (t * 1.6) % 1, up = Math.sin(Math.min(1, u * 2) * Math.PI);
    L(T, 'aSx', -0.8, e); L(T, 'aE', -1.1, e); L(T, 'aSz', 0.2, e);
    L(T, 'bSx', -0.7 - up * 0.35, e); L(T, 'bE', -1.2 - up * 0.75, e); L(T, 'bSz', -0.1, e);
    T.headX += (0.1 - up * 0.08) * e; F.mouthOpen = Math.max(F.mouthOpen || 0, up * 0.8 * e); } },
  fanning: { dur: 4, loop: true, fn(t, T, F) { const e = sstep(t / 0.3), s = Math.sin(t * 14);
    L(T, 'bSx', -1.0, e); L(T, 'bE', -1.0 + s * 0.35, e); L(T, 'bSz', 0.2, e); T.bSy += s * 0.25 * e; } },
  talk: { dur: 3, loop: true, fn(t, T, F) { talkGesture(T, t, 2, sstep(t / 0.4)); } }
};

// ---------- TƯ THẾ (giữ đến khi đổi) ----------
export const STANCES = {
  idle: (t, T) => {},
  crossarms: (t, T) => { T.aSx = -0.95; T.aSz = 0.55; T.aE = -1.95; T.bSx = -0.9; T.bSz = -0.55; T.bE = -1.95; T.aSy = 0.2; T.bSy = -0.2; T.headX -= 0.03; },
  hips: (t, T) => { T.aSz = -0.85; T.aEz = 1.75; T.aE = -0.3; T.bSz = 0.85; T.bEz = -1.75; T.bE = -0.3; T.leanX -= 0.03; },
  behind: (t, T) => { T.aSx = 0.45; T.aSz = 0.1; T.aE = -0.2; T.bSx = 0.45; T.bSz = -0.1; T.bE = -0.2; T.leanX -= 0.04; },
  shy: (t, T) => { T.aSx = -0.35; T.aSz = 0.45; T.aE = -0.8; T.bSx = -0.35; T.bSz = -0.45; T.bE = -0.8; T.headX += 0.12; T.headZ += 0.08; T.shrug += 0.03; },
  sit: (t, T) => { T.hipAbs = 0.6; T.hipAbsW = 1; T.aLeg = T.bLeg = -1.5; T.aKnee = T.bKnee = 1.5; T.aSx = T.bSx = -0.6; T.aE = T.bE = -0.6; T.aSz = -0.2; T.bSz = 0.2; },
  sleep: (t, T) => { STANCES.sit(t, T); T.headX += 0.35; T.headZ += 0.15; T.squash += Math.sin(t * 1.2) * 0.015; },
  crouch: (t, T) => { T.hipFrac = 0.55; T.hipFracW = 1; T.aLeg = T.bLeg = -0.7; T.aKnee = T.bKnee = 1.3; T.leanX += 0.2; T.aSx = T.bSx = -0.6; T.aE = T.bE = -0.9; },
  pocket: (t, T) => { T.aSx = 0.15; T.aSz = -0.08; T.aE = -0.5; T.bSx = 0.15; T.bSz = 0.08; T.bE = -0.5; T.shrug += 0.02; },
  ready: (t, T) => { T.hipsY = -0.06; T.aKnee = T.bKnee = 0.25; T.aLeg = T.bLeg = -0.12; T.aSx = T.bSx = -0.7; T.aE = T.bE = -1.6; T.aSz = -0.3; T.bSz = 0.3; T.leanX += 0.08; },
  // --- tư thế cho phim kinh dị / đời thường ---
  // nằm ngửa trên giường (mặt nệm cao 0.6): gốc nhân vật đặt ở CHÂN giường, đầu hướng về -z
  lie: (t, T) => { T.rootPitch = -Math.PI / 2; T.rootY = 1.05; T.squash = 1 + Math.sin(t * 1.4) * 0.008; T.aSz = -0.1; T.bSz = 0.1; T.aE = T.bE = -0.1; T.headX = -0.1; },
  situp: (t, T) => { T.hipAbs = 0.68; T.hipAbsW = 1; T.aLeg = T.bLeg = -1.5; T.aKnee = T.bKnee = 0.1; T.aSz = -0.35; T.bSz = 0.35; T.aE = T.bE = -0.3; T.leanX -= 0.05; },
  hunch: (t, T) => { T.leanX += 0.22; T.headX -= 0.2; T.shrug += 0.04; T.aSx = T.bSx = 0.15; T.aKnee = T.bKnee = 0.12; T.hipsY = -0.02; },
  cower: (t, T) => { T.hipFrac = 0.3; T.hipFracW = 1; T.aLeg = T.bLeg = -2.1; T.aKnee = T.bKnee = 2.3; T.aSx = T.bSx = -1.35; T.aE = T.bE = -1.1; T.aSz = 0.35; T.bSz = -0.35; T.headX += 0.25; T.leanX += 0.25; T.lean += Math.sin(t * 40) * 0.006; },
  pressear: (t, T) => { T.leanX += 0.12; T.headZ += 0.45; T.headY -= 0.3; T.aSx = -1.2; T.aE = -1.3; T.aSz = 0.1; T.bSx = -0.9; T.bE = -1.4; T.bSz = -0.2; },
  peek: (t, T) => { T.leanX += 0.18; T.headX -= 0.06; T.aSx = T.bSx = -1.25; T.aE = T.bE = -0.7; T.aSz = 0.15; T.bSz = -0.15; },
  covermouth: (t, T) => { T.aSx = -1.5; T.aSz = 0.48; T.aE = -2.15; T.bSx = -1.3; T.bSz = -0.45; T.bE = -2.0; T.shrug += 0.04; T.headX += 0.05; },
  hugself: (t, T) => { T.aSx = -0.9; T.aSz = 0.6; T.aE = -1.8; T.bSx = -0.85; T.bSz = -0.6; T.bE = -1.8; T.shrug += 0.05; T.headX += 0.1; T.lean += Math.sin(t * 2) * 0.01; },
  frozen: (t, T) => { T.shrug += 0.06; T.aSz = -0.12; T.bSz = 0.12; T.aE = T.bE = -0.05; T.headX -= 0.02; T.squash = 1; T.headY *= 0.1; T.headZ *= 0.1; }
};
export const STANCE_FACE = { sleep: 'sleeping' };

/** Lớp tay cầm điện thoại / đèn pin (cộng thêm sau tư thế) */
export function phonePose(T, mode, w) {
  if (w <= 0) return;
  if (mode === 'torch') { T.bSx = lerp(T.bSx, -1.35, w); T.bSz = lerp(T.bSz, 0.2, w); T.bE = lerp(T.bE, -0.25, w); T.bSy = lerp(T.bSy, -0.2, w); }
  else { T.bSx = lerp(T.bSx, -1.15, w); T.bSz = lerp(T.bSz, 0.32, w); T.bE = lerp(T.bE, -1.55, w); T.bSy = lerp(T.bSy, 0.35, w); T.headX += 0.14 * w; }
}

// ---------- ĐI / CHẠY: pha tính theo quãng đường -> không trượt chân ----------
export function locomotion(T, phase, mode, w, gait = 'bouncy') {
  const s = Math.sin(phase), c = Math.cos(phase);
  if (mode === 'run') {
    T.aLeg = lerp(T.aLeg, s * 0.9, w); T.bLeg = lerp(T.bLeg, -s * 0.9, w);
    T.aKnee = lerp(T.aKnee, Math.max(0, -c) * 1.3 + 0.2, w); T.bKnee = lerp(T.bKnee, Math.max(0, c) * 1.3 + 0.2, w);
    T.aSx = lerp(T.aSx, -s * 0.9, w); T.bSx = lerp(T.bSx, s * 0.9, w); T.aE = lerp(T.aE, -1.5, w); T.bE = lerp(T.bE, -1.5, w);
    T.aSz = lerp(T.aSz, -0.2, w); T.bSz = lerp(T.bSz, 0.2, w);
    T.rootY += Math.abs(c) * 0.16 * w; T.leanX += 0.22 * w; T.torsoY += s * 0.12 * w; T.headX -= 0.1 * w;
  } else {
    // dáng đi hoạt hình: nhún rõ (lên ở giữa bước, xuống + nén người lúc chạm gót), gối nhấc cao, tay đánh rộng gập khuỷu,
    // đầu gật trễ nhịp, hông/vai lắc. gait: bouncy (mặc định) | swagger (nghênh ngang) | shuffle (lê bước) | prance (chân sáo)
    const G = { bouncy: [1, 1, 1, 1, 0.5], swagger: [0.7, 1.25, 2.2, 0.8, 0.25], shuffle: [0.35, 0.45, 0.5, 0.45, 0.1], prance: [1.7, 1.2, 0.8, 1.5, 0.9] }[gait] || [1, 1, 1, 1, 0.5];
    const [bob, swing, sway, lift, hop] = G, up = Math.pow(Math.abs(c), 0.7), contact = Math.pow(1 - Math.abs(c), 4);
    T.aLeg = lerp(T.aLeg, s * 0.6 * swing, w); T.bLeg = lerp(T.bLeg, -s * 0.6 * swing, w);
    T.aKnee = lerp(T.aKnee, Math.max(0, -c) * 0.95 * lift + 0.08, w); T.bKnee = lerp(T.bKnee, Math.max(0, c) * 0.95 * lift + 0.08, w);
    T.aSx = lerp(T.aSx, -s * 0.75 * swing, w); T.bSx = lerp(T.bSx, s * 0.75 * swing, w);
    T.aE = lerp(T.aE, -0.55 - Math.max(0, s) * 0.45, w); T.bE = lerp(T.bE, -0.55 - Math.max(0, -s) * 0.45, w);
    T.rootY += (up * 0.1 * bob + Math.pow(Math.abs(c), 3) * 0.06 * hop) * w;
    T.squash = lerp(T.squash, T.squash * (1 - 0.07 * contact * bob + 0.035 * up * bob), w); // chạm đất nén, giữa bước dãn
    T.torsoY += s * 0.14 * sway * w; T.lean += s * 0.05 * sway * w; T.shrug += up * 0.03 * w;
    T.headX += (0.04 + Math.sin(phase * 2 + 0.9) * 0.05 * bob) * w; T.headY -= s * 0.07 * w; T.headZ -= s * 0.04 * sway * w;
    T.leanX += (gait === 'shuffle' ? 0.22 : gait === 'swagger' ? -0.06 : 0.07) * w;
  }
}

// Cử chỉ tay tự động khi nói (chọn theo số thứ tự câu thoại)
export function talkGesture(T, t, variant, w) {
  if (w <= 0) return;
  const v = variant % 4;
  if (v === 0) { T.bSx = lerp(T.bSx, -0.45 + Math.sin(t * 2.3) * 0.12, w); T.bE = lerp(T.bE, -1.0 + Math.sin(t * 3.1) * 0.22, w); T.bSy += 0.35 * w; }
  else if (v === 1) { T.aSx = lerp(T.aSx, -0.45 + Math.sin(t * 2.0) * 0.12, w); T.aE = lerp(T.aE, -1.0 + Math.sin(t * 2.9) * 0.22, w); T.aSy -= 0.35 * w; }
  else if (v === 2) {
    T.bSx = lerp(T.bSx, -0.6 + Math.sin(t * 2.6) * 0.15, w); T.bE = lerp(T.bE, -1.2 + Math.sin(t * 3.4) * 0.25, w); T.bSz = lerp(T.bSz, 0.35, w); T.bSy += 0.4 * w;
    T.aSx = lerp(T.aSx, -0.5 + Math.sin(t * 2.1 + 1) * 0.12, w); T.aE = lerp(T.aE, -1.1, w); T.aSz = lerp(T.aSz, -0.35, w); T.aSy -= 0.4 * w;
  }
  T.headX += Math.sin(t * 4.2) * 0.035 * w; T.headY += Math.sin(t * 0.9) * 0.1 * w; T.headZ += Math.sin(t * 1.3) * 0.04 * w;
}

export const ACTION_ALIASES = {
  vaytay: 'wave', vaytayto: 'wavebig', gatdau: 'nod', lacdau: 'shake', nhunvai: 'shrug', batnhay: 'jump', nhay: 'jump', nhun: 'hop',
  chitay: 'point', chi: 'point', gioithieu: 'present', votay: 'clap', cuichao: 'bow', cuoilon: 'laugh', omtran: 'facepalm',
  anmung: 'cheer', like: 'thumbsup', gaidau: 'scratch', runray: 'shiver', khoc: 'cry', damchan: 'stomp', giatminh: 'gasp',
  thodai: 'sigh', xoay: 'spin', dam: 'punch', ngap: 'yawn', ngonghieng: 'lookaround', giaithich: 'explain', nhaymua: 'dance',
  nhaymua2: 'dance2', suynghi: 'think', noi: 'talk',
  khoanhtay: 'crossarms', chongnanh: 'hips', chapsau: 'behind', ngaingung: 'shy', ngoi: 'sit', ngu: 'sleep', ngoixom: 'crouch',
  dutui: 'pocket', sansang: 'ready', dungyen: 'idle',
  nam: 'lie', ngoidaytrengiuong: 'situp', ngoidaytren: 'situp', comlung: 'hunch', conro: 'cower', apTai: 'pressear', aptai: 'pressear',
  nhinlen: 'peek', gongon: 'tap', bitmieng: 'covermouth', omminh: 'hugself', cungdo: 'frozen', giatnay: 'flinch', langnghe: 'listen', quaydau: 'turnhead', rungminh: 'shudder',
  launha: 'mop', quetnha: 'sweep', tuoicay: 'water', ruabat: 'washdish', damlung: 'massage', docsach: 'read', vietbai: 'write', anuong: 'eat', quat: 'fanning'
};
export function resolveAction(name) {
  if (!name) return null;
  const k = name.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/[\s_-]/g, '');
  const n = GESTURES[k] || STANCES[k] ? k : ACTION_ALIASES[k];
  if (!n) return null;
  return { name: n, kind: STANCES[n] ? 'stance' : 'gesture' };
}

/** Đồ vật tự hiện trên tay khi làm động tác: { a?: item, b?: item }. item: tên trong ITEMS (handitems.js) */
export const ACTION_ITEMS = {
  mop: { b: 'mop', fist: 'ab' }, sweep: { b: 'broom', fist: 'ab' }, water: { b: 'wateringcan' }, washdish: { a: 'bowl', b: 'sponge' },
  read: { b: 'book', fist: 'ab' }, write: { a: 'notebook', b: 'pen' }, eat: { a: 'bowl', b: 'chopsticks' }, fanning: { b: 'fan' }, massage: { fist: 'ab' }
};
