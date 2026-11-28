// Ngôn ngữ cơ thể theo cảm xúc: mỗi biểu cảm tự kéo theo dáng người.
//  hold(t, T, F, w)   : dáng giữ suốt lúc mang cảm xúc (w = độ đậm 0..1, chuyển mượt khi đổi cảm xúc)
//  react: { dur, fn(u, T, F, k) } : phản ứng bột phát ngay lúc vừa chuyển sang cảm xúc (u = giây kể từ lúc đổi, k = độ đậm)
//  arms: true nếu dáng giữ dùng hai tay (khi đó cử chỉ tay lúc nói sẽ nhẹ đi để không phá dáng)
// Quy ước góc giống actions.js: A = tay trái màn hình, B = tay phải. Đưa tay ra trước: S*x âm; khép tay vào: aSz dương / bSz âm.
import { lerp, sstep, clamp } from './actions.js';

const L = (T, k, v, w) => { T[k] = lerp(T[k], v, w); };
const arms = (T, w, a, b = null) => { // a/b = [Sx, Sz, E, Sy]; b mặc định đối xứng với a
  const bb = b || [a[0], -a[1], a[2], -(a[3] || 0)];
  L(T, 'aSx', a[0], w); L(T, 'aSz', a[1], w); L(T, 'aE', a[2], w); if (a[3]) T.aSy += a[3] * w;
  L(T, 'bSx', bb[0], w); L(T, 'bSz', bb[1], w); L(T, 'bE', bb[2], w); if (bb[3]) T.bSy += bb[3] * w;
};
const knees = (T, w, k, hip = 0.035) => { T.hipsY -= hip * k * w; T.aKnee += 0.3 * k * w; T.bKnee += 0.3 * k * w; T.aLeg -= 0.15 * k * w; T.bLeg -= 0.15 * k * w; };
const tremble = (T, t, w, a = 0.012) => { const j = Math.sin(t * 41) * a * w; T.lean += j; T.headZ += j * 1.6; T.shrug += Math.sin(t * 33) * a * 0.6 * w; };
const pop = (u, d) => Math.sin(Math.PI * clamp(u / d, 0, 1)); // nhô lên rồi về

export const BODY = {
  // ---- vui ----
  smile: { hold(t, T, F, w) { T.headZ += 0.05 * w; T.shrug -= 0.015 * w; T.leanX -= 0.02 * w; } },
  happy: { hold(t, T, F, w) { T.rootY += Math.abs(Math.sin(t * 5.5)) * 0.03 * w; arms(T, w, [-0.15, -0.5, -0.5]); T.headX -= 0.05 * w; T.headZ += Math.sin(t * 2.75) * 0.06 * w; },
    react: { dur: 0.6, fn(u, T, F, k) { T.rootY += 0.14 * pop(u, 0.45) * k; T.squash += 0.05 * pop(u, 0.45) * k; } } },
  laugh: { arms: true, hold(t, T, F, w) { const s = Math.sin(t * 20);
      T.leanX -= 0.14 * w; T.headX -= 0.16 * w; T.shrug += s * 0.03 * w; T.rootY += Math.abs(s) * 0.02 * w;
      arms(T, w, [-0.6, 0.5, -1.5], [-0.3, -0.35, -0.9]); },
    react: { dur: 0.7, fn(u, T, F, k) { T.leanX -= 0.12 * pop(u, 0.5) * k; } } },
  smug: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.42, 0.32, -1.25]); T.headX -= 0.1 * w; T.headZ += 0.1 * w; T.leanX -= 0.05 * w; T.lean += 0.03 * w; T.shrug -= 0.02 * w; } },
  proud: { arms: true, hold(t, T, F, w) { L(T, 'aSz', -0.85, w); L(T, 'aEz', 1.75, w); L(T, 'aE', -0.3, w); L(T, 'bSz', 0.85, w); L(T, 'bEz', -1.75, w); L(T, 'bE', -0.3, w);
      T.leanX -= 0.08 * w; T.headX -= 0.12 * w; T.squash += 0.02 * w; } },
  wink: { arms: true, hold(t, T, F, w) { L(T, 'bSx', -0.8, w); L(T, 'bE', -1.4, w); L(T, 'bSz', 0.2, w); T.bHz = 0.3 * w; T.headZ -= 0.12 * w; T.lean -= 0.03 * w; } },
  love: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.85, 0.62, -1.95]); T.lean += Math.sin(t * 2.2) * 0.05 * w; T.headZ += Math.sin(t * 2.2 + 0.5) * 0.1 * w; T.rootY += Math.abs(Math.sin(t * 4.4)) * 0.015 * w; } },
  starry: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.75, 0.3, -2.0]); T.rootY += Math.abs(Math.sin(t * 9)) * 0.05 * w; T.leanX += 0.05 * w; },
    react: { dur: 0.6, fn(u, T, F, k) { T.rootY += 0.2 * pop(u, 0.5) * k; } } },

  // ---- bất ngờ / sợ ----
  surprised: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.45, -0.55, -1.25]); T.shrug += 0.05 * w; T.leanX -= 0.07 * w; T.headX -= 0.06 * w; },
    react: { dur: 0.7, fn(u, T, F, k) { const p = pop(u, 0.4); T.rootY += 0.12 * p * k; T.squash += 0.08 * p * k; T.leanX -= 0.1 * p * k; } } },
  shocked: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.25, -0.45, -0.12]); T.shrug += 0.1 * w; T.leanX -= 0.1 * w; T.squash += 0.03 * w; tremble(T, t, w, 0.006); },
    react: { dur: 0.8, fn(u, T, F, k) { const p = pop(u, 0.45); T.rootY += 0.28 * p * k; T.squash += 0.14 * p * k; T.aSz -= 1.5 * p * k; T.bSz += 1.5 * p * k; T.leanX -= 0.15 * p * k; } } },
  scared: { arms: true, legs: true, hold(t, T, F, w) { arms(T, w, [-0.55, 0.5, -1.15]); T.shrug += 0.09 * w; T.leanX -= 0.07 * w; T.headX += 0.1 * w; knees(T, w, 0.8); tremble(T, t, w); },
    react: { dur: 0.7, fn(u, T, F, k) { const p = pop(u, 0.35); T.rootY += 0.08 * p * k; T.squash -= 0.06 * p * k; T.leanX -= 0.14 * p * k; } } },
  terrified: { arms: true, legs: true, hold(t, T, F, w) { arms(T, w, [-0.3, -1.05, -1.25]); T.shrug += 0.12 * w; T.leanX -= 0.15 * w; T.headX -= 0.04 * w; knees(T, w, 1.3); tremble(T, t, w, 0.02); },
    react: { dur: 0.9, fn(u, T, F, k) { const p = pop(u, 0.45); T.rootY += 0.14 * p * k; T.squash += 0.1 * p * k; T.leanX -= 0.25 * p * k; T.aSz -= 1.2 * p * k; T.bSz += 1.2 * p * k; } } },
  nervous: { arms: true, hold(t, T, F, w) { const f = Math.sin(t * 7) * 0.12;
      arms(T, w, [-0.72, 0.58, -1.45 + f], [-0.72, -0.58, -1.45 - f]); T.shrug += 0.05 * w; T.headX += 0.06 * w; T.lean += Math.sin(t * 1.3) * 0.02 * w;
      F.lookX += Math.sin(t * 1.9) * Math.sin(t * 0.7) * 6 * w; } },

  // ---- buồn ----
  sad: { hold(t, T, F, w) { arms(T, w, [0.05, -0.1, -0.06]); T.shrug -= 0.05 * w; T.headX += 0.28 * w; T.leanX += 0.1 * w; T.lean += Math.sin(t * 0.8) * 0.015 * w; },
    react: { dur: 1.2, fn(u, T, F, k) { T.shrug += (u < 0.4 ? 0.06 * sstep(u / 0.4) : 0.06 * (1 - sstep((u - 0.4) / 0.6))) * k; } } },
  gloomy: { hold(t, T, F, w) { arms(T, w, [0.08, -0.08, -0.04]); T.shrug -= 0.06 * w; T.headX += 0.32 * w; T.leanX += 0.14 * w; knees(T, w, 0.3, 0.02); } },
  cry: { arms: true, hold(t, T, F, w) { const s = Math.sin(t * 14) * 0.03;
      arms(T, w, [-1.35, 0.5, -2.2]); T.headX += 0.18 * w; T.shrug += s * w; T.leanX += 0.08 * w; } },
  bored: { hold(t, T, F, w) { arms(T, w, [0.05, -0.12, -0.05]); T.leanX += 0.05 * w; T.headX += 0.1 * w; T.headZ += 0.12 * w; T.lean += Math.sin(t * 0.6) * 0.03 * w; T.shrug -= 0.03 * w; } },
  sleepy: { hold(t, T, F, w) { const n = Math.pow(Math.max(0, Math.sin(t * 0.9)), 4); T.headX += (0.18 + n * 0.25) * w; T.shrug -= 0.04 * w; T.leanX += 0.06 * w; arms(T, w, [0.05, -0.1, -0.05]); } },

  // ---- giận ----
  angry: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.1, -0.42, -0.95]); T.leanX += 0.12 * w; T.headX += 0.1 * w; T.shrug += 0.06 * w; T.squash += 0.015 * w; },
    react: { dur: 0.5, fn(u, T, F, k) { T.leanX += 0.12 * pop(u, 0.3) * k; } } },
  furious: { arms: true, legs: true, hold(t, T, F, w) { const s = Math.sin(t * 24) * 0.09;
      arms(T, w, [-0.7 + s, -0.95, -1.65], [-0.7 - s, 0.95, -1.65]); T.leanX += 0.14 * w; T.shrug += 0.08 * w; T.rootY += Math.abs(Math.sin(t * 8)) * 0.03 * w; tremble(T, t, w, 0.008); },
    react: { dur: 0.7, fn(u, T, F, k) { const p = pop(u, 0.4); T.rootY += 0.16 * p * k; T.squash -= 0.06 * p * k; } } },
  determined: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.25, -0.35, -0.9], [-0.65, 0.28, -2.0]); T.leanX += 0.07 * w; T.headX += 0.05 * w; T.squash += 0.02 * w; } },
  disgusted: { arms: true, hold(t, T, F, w) { L(T, 'bSx', -1.05, w); L(T, 'bSz', 0.3, w); L(T, 'bE', -1.0, w); T.leanX -= 0.1 * w; T.torsoY += 0.22 * w; T.headY -= 0.3 * w; T.headX -= 0.05 * w; },
    react: { dur: 0.6, fn(u, T, F, k) { T.leanX -= 0.1 * pop(u, 0.4) * k; } } },

  // ---- khác ----
  confused: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.3, -0.5, -1.45, -0.6]); T.headZ += 0.22 * w; T.shrug += 0.05 * w; } },
  thinking: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.85, 0.42, -1.85 + Math.sin(t * 3) * 0.04], [-0.5, -0.3, -1.5]); T.headZ += 0.12 * w; T.headX -= 0.08 * w; } },
  embarrassed: { arms: true, hold(t, T, F, w) { L(T, 'aSz', -2.35, w); L(T, 'aSx', -0.55, w); L(T, 'aE', -1.9 + Math.sin(t * 14) * 0.1, w);
      L(T, 'bSx', -0.4, w); L(T, 'bSz', -0.35, w); L(T, 'bE', -0.9, w); T.headZ -= 0.1 * w; T.headX += 0.1 * w; T.shrug += 0.04 * w; } },
  // ---- bộ biểu cảm "nhìn là hiểu" ----
  uatuc: { arms: true, hold(t, T, F, w) { L(T, 'aSx', -2.35, w); L(T, 'aSz', -0.25, w); L(T, 'aE', -1.75, w); L(T, 'bSx', -2.35, w); L(T, 'bSz', 0.25, w); L(T, 'bE', -1.75, w); T.headX -= 0.06 * w; T.shrug += 0.08 * w; tremble(T, t, w, 0.018); } }, // ôm đầu run run
  camnin: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.55, 0.45, -1.2]); T.shrug += 0.1 * w; T.headX += 0.06 * w; T.headZ += Math.sin(t * 22) * 0.012 * w; } }, // co người, cằm run
  gaokhoc: { arms: true, hold(t, T, F, w) { const s = Math.sin(t * 9); L(T, 'aSx', -2.6, w); L(T, 'aSz', -0.6 + s * 0.15, w); L(T, 'aE', -0.4, w); L(T, 'bSx', -2.6, w); L(T, 'bSz', 0.6 - s * 0.15, w); L(T, 'bE', -0.4, w); T.headX -= 0.18 * w; T.rootY += Math.abs(Math.sin(t * 7)) * 0.03 * w; } }, // ngửa mặt, hai tay giơ lên trời
  phatdien: { arms: true, legs: true, hold(t, T, F, w) { arms(T, w, [-0.35, -0.35, -1.5]); T.shrug += 0.12 * w; T.leanX += 0.1 * w; knees(T, w, 0.6); tremble(T, t, w, 0.03); } }, // gồng nắm đấm, rung bần bật
  catan: { arms: true, hold(t, T, F, w) { arms(T, w, [0.05, 0.02, -0.02]); T.headX -= 0.04 * w; } }, // đứng hình, tay buông thõng
  nhamhiem: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.9, 0.55, -1.9]); T.headX += 0.12 * w; T.leanX += 0.08 * w; T.shrug += 0.05 * w; } }, // khom người xoa tay
  sungsuong: { arms: true, hold(t, T, F, w) { const s = Math.sin(t * 8); L(T, 'aSx', -2.4, w); L(T, 'aSz', -0.5, w); L(T, 'aE', -0.3, w); L(T, 'bSx', -2.4, w); L(T, 'bSz', 0.5, w); L(T, 'bE', -0.3, w); T.rootY += Math.abs(s) * 0.06 * w; T.headZ += s * 0.05 * w; } }, // nhảy cẫng, giơ hai tay
  // ---- biểu cảm "lố" cho khung gag ----
  horror: { arms: true, hold(t, T, F, w) { arms(T, w, [-1.15, -0.12, -0.25]); T.headX += 0.22 * w; T.leanX += 0.12 * w; T.shrug += 0.06 * w; } }, // khom xuống, tay vươn ra như ma
  melt: { arms: true, legs: true, hold(t, T, F, w) { arms(T, w, [0.12, -0.05, -0.02]); T.headX -= 0.12 * w; knees(T, w, 1.6, 0.06); T.squash = (T.squash || 0) - 0.05 * w; tremble(T, t, w, 0.02); } }, // chảy nhão: tay rũ, khuỵu gối, ngửa mặt
  dead: { arms: true, hold(t, T, F, w) { arms(T, w, [0.1, -0.05, -0.02]); T.headX -= 0.1 * w; T.lean += 0.05 * w; } },
  meme: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.5, 0.25, -1.3]); T.headZ += 0.12 * w; T.lean += Math.sin(t * 2.2) * 0.04 * w; } }, // lấc cấc, nghiêng đầu
  cool: { arms: true, hold(t, T, F, w) { arms(T, w, [-0.6, 0.55, -1.9]); T.headX -= 0.08 * w; T.leanX -= 0.06 * w; } },
  dizzy: { hold(t, T, F, w) { T.lean += Math.sin(t * 3) * 0.08 * w; T.headZ += Math.sin(t * 3 + 1) * 0.15 * w; T.rootRotY += Math.sin(t * 2) * 0.1 * w; arms(T, w, [-0.2, -0.7, -0.3]); } }
};

const ARM_KEYS = ['aSx', 'aSy', 'aSz', 'aE', 'aEz', 'aHz', 'bSx', 'bSy', 'bSz', 'bE', 'bEz', 'bHz'];
const LEG_KEYS = ['aLeg', 'bLeg', 'aKnee', 'bKnee', 'hipsY'];
// tư thế nền vẫn cho tay tự do (ngồi, ngồi xổm, khom...). Tư thế khác đã có dáng tay riêng thì giữ nguyên tay.
const ARMS_FREE = new Set(['idle', 'sit', 'situp', 'crouch', 'hunch', 'ready', 'frozen']);
const SKIP = new Set(['lie', 'sleep']);

/**
 * Áp dáng người theo cảm xúc. E = danh sách {t, name} biểu cảm; stance = tư thế đang giữ.
 * gain: độ đậm chung (spec.body). Trả về độ "bận tay" (0..1) để giảm cử chỉ khi nói.
 */
export function applyEmotionBody(T, F, t, E, ei, stance, gain = 1) {
  if (ei < 0 || gain <= 0 || SKIP.has(stance)) return 0;
  const cur = E[ei], prev = ei > 0 ? E[ei - 1] : null, age = t - cur.t;
  const blend = prev ? sstep(age / 0.4) : 1;
  const before = { ...T };
  let armBusy = 0;
  const hold = (name, w) => { const d = BODY[name]; if (!d || w <= 0) return; d.hold(t, T, F, w * gain); if (d.arms) armBusy += w; };
  if (prev && blend < 1) hold(prev.name, 1 - blend);
  hold(cur.name, blend);
  const r = BODY[cur.name]?.react;
  if (r && age < r.dur && (!prev || prev.name !== cur.name)) r.fn(age, T, F, gain);
  if (!ARMS_FREE.has(stance)) { for (const k of ARM_KEYS) T[k] = before[k]; armBusy = 0; }
  if (stance !== 'idle') for (const k of LEG_KEYS) T[k] = before[k]; // đang ngồi/ngồi xổm: không khuỵu gối thêm
  return clamp(armBusy * gain, 0, 1);
}
