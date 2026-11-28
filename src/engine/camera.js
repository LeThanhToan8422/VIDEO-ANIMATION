// Góc máy: tự căn khung theo vị trí nhân vật ở thời điểm hiện tại.
import * as THREE from 'three';

export const FOV = 28;
const SHOT_NAMES = {
  wide: 'wide', toan: 'wide', toancanh: 'wide', two: 'two', doi: 'two', medium: 'medium', trung: 'medium', trungcanh: 'medium',
  close: 'close', can: 'close', cancanh: 'close', xclose: 'xclose', dactac: 'xclose', full: 'full', toanthan: 'full',
  ots: 'ots', quavai: 'ots', low: 'low', thap: 'low', high: 'high', cao: 'high', orbit: 'orbit', xoay: 'orbit',
  left: 'left', trai: 'left', right: 'right', phai: 'right', back: 'back', sau: 'back'
};
export function resolveShot(n) {
  const k = (n || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
  return SHOT_NAMES[k] || null;
}

const tanV = Math.tan(THREE.MathUtils.degToRad(FOV / 2));
/** Tính vị trí camera để khung chứa được (halfW rộng, hNeed cao) quanh tâm */
function frame(cx, cz, targetY, halfW, hNeed, aspect, yaw = 0, elev = 0.35, minD = 3.2) {
  const d = Math.max((hNeed / 2) / tanV, halfW / (tanV * aspect), minD);
  return {
    pos: new THREE.Vector3(cx + Math.sin(yaw) * d, targetY + elev * d / 10, cz + Math.cos(yaw) * d),
    target: new THREE.Vector3(cx, targetY, cz)
  };
}

/**
 * ctx: { chars: { id: { x, z, headY, height, visible, yaw } }, aspect, t }
 */
export function evalShot(shot, a, b, ctx) {
  const C = ctx.chars, asp = ctx.aspect;
  const vis = Object.values(C).filter(c => c.visible);
  const A = (a && C[a]) || null, B = (b && C[b]) || null;
  const group = (list) => {
    if (!list.length) return { cx: 0, cz: 0, half: 2.5, h: 3.3 };
    let mn = Infinity, mx = -Infinity, z = 0, h = 0;
    for (const c of list) { mn = Math.min(mn, c.x); mx = Math.max(mx, c.x); z += c.z; h = Math.max(h, c.height); }
    return { cx: (mn + mx) / 2, cz: z / list.length, half: (mx - mn) / 2 + 1.5, h };
  };
  const tilt = c => THREE.MathUtils.clamp(-c.x * 0.05, -0.25, 0.25);
  switch (shot) {
    case 'two': { const g = group([A, B].filter(Boolean)); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.15, asp, 0, 0.3); }
    case 'medium': { const c = A || vis[0]; if (!c) break; return frame(c.x, c.z, c.height * 0.62, c.height * 0.8, c.height * 1.55, asp, tilt(c) * 0.6, 0.1, 1.6); } // trung cảnh: từ gối lên đầu
    case 'close': { const c = A || vis[0]; if (!c) break; return frame(c.x, c.z, c.height * 0.72, c.height * 0.6, c.height * 1.0, asp, tilt(c) * 0.5, 0.05, 1.3); } // cận: đầu + vai
    case 'xclose': { const c = A || vis[0]; if (!c) break; const k = c.height / 3.3; return frame(c.x, c.z, c.headY - 0.05, 0.8 * k, 2.0 * k, asp, tilt(c), 0.02); }
    case 'full': { const c = A || vis[0]; if (!c) break; return frame(c.x, c.z, c.height * 0.5, 1.4, c.height * 1.2, asp, tilt(c), 0.3); }
    case 'ots': {
      if (!A || !B) break;
      const dir = new THREE.Vector3(A.x - B.x, 0, A.z - B.z); if (dir.lengthSq() < 0.01) dir.set(0, 0, 1); dir.normalize();
      // đầu càng to so với thân (build=bold) thì càng phải lệch góc & lùi xa để không che khung
      const big = A.bigHead ? 1.4 : 1, ang = 0.55 + (big - 1) * 0.45;
      dir.applyAxisAngle(new THREE.Vector3(0, 1, 0), dir.x > 0 ? -ang : ang);
      const pos = new THREE.Vector3(A.x, A.headY + 0.15 * big, A.z).addScaledVector(dir, 2.6 * big);
      pos.z = Math.max(pos.z, A.z + 1.2);
      return { pos, target: new THREE.Vector3(B.x, B.headY - 0.35, B.z) };
    }
    case 'low': { const g = A ? { cx: A.x, cz: A.z, half: 1.6, h: A.height } : group(vis); const f = frame(g.cx, g.cz, g.h * 0.62, g.half, g.h * 1.25, asp, 0.15, 0); f.pos.y = 0.45; return f; }
    case 'high': { const g = group(A ? [A] : vis); const f = frame(g.cx, g.cz, g.h * 0.35, g.half + 1, g.h * 1.4, asp, -0.2, 0); f.pos.y += 5; return f; }
    case 'orbit': { const g = group(A ? [A] : vis); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.2, asp, ctx.t * 0.35, 0.35); }
    case 'left': { const g = group(vis); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.2, asp, -0.75, 0.35); }
    case 'right': { const g = group(vis); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.2, asp, 0.75, 0.35); }
    case 'back': { const g = group(vis); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.2, asp, Math.PI * 0.85, 0.4); }
  }
  // wide (mặc định)
  const g = group(vis); return frame(g.cx, g.cz, g.h * 0.5, g.half, g.h * 1.22, asp, 0, 0.35);
}
