// Show2D: cùng giao diện với Show (3D) nhưng vẽ bằng canvas 2D "búp bê giấy", chuyển động giật theo tư thế (12 khung/giây), nhìn như hoạt hình web.
// Dùng chung timeline của screenplay.js (thoại, biểu cảm, động tác, di chuyển, camera, gag, chữ...).
import * as THREE from 'three';
import { faceOf, blendFace } from '../engine/expressions.js';
import { drawEmote, drawCaption, drawTitle, drawTransition, drawFlash, drawSpeedlines } from '../engine/effects.js';
import { drawTextCard, drawVignette } from '../engine/overlays.js';
import { drawPuppet, LW, HEAD_TOP } from './puppet.js';
import { BACKS, drawProp, drawBurst, DW, DH, GROUND as GROUND0 } from './scenes2d.js';
import { drawPic } from './pics.js';

const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const sstep = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const STEP = 12; // khung/giây của chuyển động nhân vật
function lastIdx(arr, t, key = 't') { let lo = 0, hi = arr.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (arr[m][key] <= t) { r = m; lo = m + 1; } else hi = m - 1; } return r; }
function evVal(L, t, def) { if (!L || !L.length) return def; const i = lastIdx(L, t); if (i < 0) return def; const prev = i > 0 ? L[i - 1].v : def, e = L[i]; return e.dur > 0 ? lerp(prev, e.v, sstep((t - e.t) / e.dur)) : e.v; }
const wx = x => 960 + x * 135;

// ---------- tư thế tay: [ox ra ngoài, oy xuống] so với vai ----------
const HANG = [12, 100];
const TALK = [[34, 70], [72, 34], [26, 94], [88, -2], [56, 56], [44, -22], [-6, 40], [64, -40]];
const EMO_ARMS = {
  angry: [[46, 64], [46, 64]], furious: [[50, -4], [50, -4]], phatdien: [[52, -30], [52, -30]],
  scared: [[18, -46], [18, -46]], terrified: [[10, -58], [10, -58]], horror: [[16, -40], [16, -40]],
  surprised: [[54, -26], [54, -26]], shocked: [[46, -50], [46, -50]],
  happy: [[62, 34], [62, 34]], laugh: [[-4, 46], [-4, 46]], sungsuong: [[60, -30], [60, -30]], starry: [[40, -50], [40, -50]],
  sad: [[8, 106], [8, 106]], cry: [[-26, -64], [-26, -64]], gaokhoc: [[-24, -66], [-24, -66]], uatuc: [[40, 40], [40, 40]],
  proud: [[40, 76], [40, 76]], smug: [[-32, 30], [-32, 30]], thinking: [HANG, [-36, -58]], nervous: [[-14, 26], [-14, 26]],
  embarrassed: [[-20, 34], [-20, 34]], love: [[-34, -34], [-34, -34]], determined: [[40, 50], [40, 50]], melt: [[6, 108], [6, 108]],
};
const STANCE_ARMS = { crossarms: [[-34, 32], [-34, 32]], hips: [[36, 80], [36, 80]], pocket: [[18, 98], [18, 98]], behind: [[-8, 106], [-8, 106]], shy: [[-24, 40], [-24, 40]], covermouth: [[-22, -52], [-22, -52]], hugself: [[-32, 30], [-32, 30]], frozen: [[20, 40], [20, 40]], pressear: [[-20, -64], HANG], peek: [[30, 10], [30, 10]] };

function gesturePose(name, local, ctx) {
  const o = (a, b) => [a, b], sw = Math.sin(local * 14), L = ctx.tdir;
  switch (name) {
    case 'wave': return { R: o(62 + sw * 8, -96), L: HANG };
    case 'wavebig': return { R: o(60 + sw * 22, -110), L: o(60 - sw * 22, -110) };
    case 'point': return L < 0 ? { L: o(108, -6), R: HANG, lean: -0.05 } : { R: o(108, -6), L: HANG, lean: 0.05 };
    case 'present': case 'explain': return { L: o(82, 28 + sw * 6), R: o(82, 28 - sw * 6) };
    case 'shrug': return { L: o(52, 34), R: o(52, 34), hop: 8 };
    case 'cheer': case 'jump': case 'hop': return { L: o(58, -108 + sw * 10), R: o(58, -108 - sw * 10), hop: Math.abs(Math.sin(local * 9)) * 40 };
    case 'facepalm': return { R: o(-44, -76), L: HANG, lean: 0.1 };
    case 'punch': return { R: o(112, -10 + sw * 4), L: o(26, 40), lean: 0.12 };
    case 'thumbsup': return { R: o(78, -56), L: HANG };
    case 'clap': return { L: o(8 + sw * 12, -24), R: o(8 + sw * 12, -24) };
    case 'cry': return { L: o(-28 + sw * 6, -66), R: o(-28 - sw * 6, -66), hop: Math.abs(sw) * 5 };
    case 'laugh': return { L: o(-6, 46), R: o(-6, 46), hop: Math.abs(sw) * 14, lean: Math.sin(local * 12) * 0.05 };
    case 'stomp': return { L: o(46, 60), R: o(46, 60), hop: Math.abs(Math.sin(local * 10)) * 18 };
    case 'bow': return { L: o(10, 100), R: o(10, 100), lean: Math.sin(clamp(local / 1.4, 0, 1) * Math.PI) * 0.5 };
    case 'gasp': return { L: o(40, -30), R: o(40, -30), hop: 12 };
    case 'shiver': case 'shudder': return { L: o(14, 60), R: o(14, 60), shake: 6 };
    case 'dance': case 'dance2': return { L: o(60, -60 + sw * 40), R: o(60, -60 - sw * 40), hop: Math.abs(Math.sin(local * 8)) * 22, lean: Math.sin(local * 8) * 0.1 };
  }
  return null;
}

/** biểu cảm 2D: nhân vật "lố" hơn bản 3D */
function exaggerate(F, boost) {
  F.eyeScale *= 1.08; F.mouthWidth *= 1.08;
  if (F.mouthOpen > 0.5) F.mouthOpen *= 1 + 0.25 * boost;
  return F;
}

export class Show2D {
  constructor(ep, audio) {
    this.ep = ep; this.audio = audio;
    this.renderer = { dispose() {}, forceContextLoss() {} }; // tương thích main.js
    this.camera = new THREE.PerspectiveCamera(); this.freeCam = false;
    this.out = document.createElement('canvas'); this.g = this.out.getContext('2d');
    this.useProps = true; this.camK = 1.2; this.zk = 1; this.gy = GROUND0; this.W = 960; this.H = 540; this.out.width = 960; this.out.height = 540; this.frame = 0;
    this.chars = Object.values(ep.chars).map((c, i) => {
      const blinks = []; let bt = 0.8 + hash(i + 3) * 2; while (bt < ep.duration + 5) { blinks.push(bt); bt += 1.8 + hash(bt * 7 + i) * 3.2; }
      return { data: c, seed: i + 1, blinks, state: null };
    });
    this.byId = Object.fromEntries(this.chars.map(c => [c.data.id, c]));
  }

  // ---- điểm móc để lớp con (ShowTranh) thay cách vẽ ----
  groundOf() { return GROUND0; }
  charScale(spec, s) { return (spec.height || 1) * 1.2 * (1 + s.z * 0.05); }
  headTop() { return HEAD_TOP; }
  drawBg(g, setName, t) { (BACKS[setName] || BACKS.plain)(g, t); }
  drawChar(g, C, E, spec, s, t) { drawPuppet(g, spec, { F: E.F, turn: E.turn, look: E.look, pose: E.P, hop: E.hop, lean: E.lean, sx: E.sxx, sy: E.bsy, step: s.dist * 2.2, moving: s.moving > 0.1, t, swollen: E.swollen, held: E.held, shout: E.loud }); }

  setSize(w, h) { this.W = w; this.H = h; this.out.width = w; this.out.height = h; }
  currentLine(t) { const L = this.ep.lines, i = lastIdx(L, t, 'start'); return i >= 0 && t < L[i].start + L[i].dur ? L[i] : null; }

  placement(C, t) {
    const d = C.data; let x = d.x0, z = d.z0, moving = 0, dist = 0, dir = null;
    for (const m of d.moves) {
      if (t >= m.t1) { x = m.x1; z = m.z1; dist = m.d1; continue; }
      if (t < m.t0) break;
      const D = m.t1 - m.t0, u = t - m.t0, a = Math.min(0.25, D / 2), v = 1 / (D - a);
      const s = u < a ? 0.5 * v * u * u / a : u < D - a ? v * (u - a / 2) : 1 - 0.5 * v * (D - u) * (D - u) / a;
      x = m.x0 + (m.x1 - m.x0) * s; z = m.z0 + (m.z1 - m.z0) * s;
      if (m.mode !== 'teleport') { dist = m.d0 + (m.d1 - m.d0) * s; moving = clamp(Math.min(u, D - u) / 0.22, 0, 1); dir = Math.sign(m.x1 - m.x0); }
      break;
    }
    let vis = d.startVisible; for (const k of d.visible) { if (k.t <= t) vis = k.v; else break; }
    return { x, z, moving, dist, dir, visible: vis };
  }

  /** quay mặt: -1..1 (âm = nhìn trái màn hình) */
  turnOf(C, t, pl) {
    const F = C.data.facing, i = lastIdx(F, t);
    let yaw = i >= 0 && F[i].yaw != null ? F[i].yaw : null;
    if (yaw == null) { let sum = 0, n = 0; for (const o of this.chars) if (o !== C && o.state?.visible) { sum += o.state.x - pl.x; n++; } yaw = n ? clamp(sum / n, -1, 1) * 0.5 : 0; }
    let turn = clamp(Math.sin(yaw) * 2.4, -1, 1);
    if (pl.dir) turn = pl.dir * pl.moving + turn * (1 - pl.moving);
    return turn;
  }

  evalChar(C, t, tq) {
    const d = C.data, pl = C.state, spec = d.spec;
    // biểu cảm
    const E = d.expr, ei = lastIdx(E, t); let F = faceOf(ei >= 0 ? E[ei].name : 'neutral'), boing = 0; const exprName = ei >= 0 ? E[ei].name : 'neutral';
    if (ei >= 0) { const age = t - E[ei].t; if (age < 0.12 && ei > 0) F = blendFace(faceOf(E[ei - 1].name), E[ei].name, sstep(age / 0.12)); boing = age < 0.5 && ei > 0 ? Math.exp(-age * 7) * Math.sin(age * 26) : 0; }
    // nói
    const SP = d.speech, pi = lastIdx(SP, t, 'start'); let speaking = null, mouthV = 0;
    if (pi >= 0 && t < SP[pi].start + SP[pi].dur) speaking = SP[pi];
    if (speaking) {
      const local = t - speaking.start, env = speaking.voice && this.audio?.envelope(speaking.voice);
      if (env) { const k = Math.min(env.length - 1, Math.floor(Math.floor(local * 24) / 24 * 60)); mouthV = env[k] || 0; if (env.round) F.mouthRound = (env.round[k] || 0) * 0.9; }
      else { const words = speaking.text.split(/\s+/), wd = speaking.dur / words.length, ph = (local / wd) % 1; mouthV = local > speaking.dur - 0.15 ? 0 : 0.12 + 0.6 * Math.pow(Math.sin(Math.PI * ph), 0.8); }
      const boost = speaking.loud > 0 ? 1.7 : speaking.loud < 0 ? 0.6 : 1.15;
      mouthV = clamp(mouthV * boost, 0, 1.5);
      F.mouthOpen = F.teeth > 0.5 ? clamp(F.mouthOpen * 0.7 + mouthV * 0.7, 0, 1.4) : Math.max(F.mouthOpen * 0.3, mouthV);
    }
    exaggerate(F, speaking?.loud > 0 ? 1 : 0.4);
    // nhìn
    const LK = d.looks, li = lastIdx(LK, t); let tgt = li >= 0 ? LK[li].target : 'auto', look = { x: 0, y: 0 };
    if (tgt === 'auto') { const L = this.curLine; tgt = L && L.char !== d.id && this.byId[L.char]?.state?.visible ? L.char : 'camera'; }
    if (this.byId[tgt]?.state) look.x = clamp((this.byId[tgt].state.x - pl.x) * 0.8, -1, 1);
    else if (tgt === 'left' || tgt === 'trai') look.x = -1; else if (tgt === 'right' || tgt === 'phai') look.x = 1;
    else if (tgt === 'up' || tgt === 'len') look.y = -1; else if (tgt === 'down' || tgt === 'xuong') look.y = 1;
    look.x += F.lookX * 0.1; look.y += F.lookY * 0.1;
    // chớp mắt
    const bi = lastIdx(C.blinks.map(b => ({ t: b })), t); if (bi >= 0 && t - C.blinks[bi] < 0.14 && F.eyeOpen > 0.9) F.eyeOpen = 0.08;
    // động tác / tư thế
    const S = d.stances, si = lastIdx(S, t), stance = si >= 0 ? S[si].name : 'idle';
    let activeClip = null; for (const c of d.clips) if (t >= c.start && t < c.start + c.dur && (!activeClip || c.start > activeClip.start)) activeClip = c;
    // hướng chỉ tay
    let tdir = 1; if (activeClip?.target) { const o = activeClip.target === 'camera' ? null : this.byId[activeClip.target]?.state; tdir = o ? Math.sign(o.x - pl.x) || 1 : 1; }
    let P = null, extra = {};
    if (activeClip) { const g = gesturePose(activeClip.name, t - activeClip.start, { tdir }); if (g) { P = g; extra = g; } }
    if (!P && STANCE_ARMS[stance]) P = { L: STANCE_ARMS[stance][0], R: STANCE_ARMS[stance][1] };
    if (!P && speaking && !pl.moving) { const k = Math.floor(tq * 3.4 + C.seed * 5 + speaking.lineIdx * 7); const a = TALK[Math.floor(hash(k) * TALK.length)], b = TALK[Math.floor(hash(k + 31) * TALK.length)]; const w = 0.55 + 0.45 * Math.min(1, mouthV * 1.4); P = { L: [lerp(HANG[0], a[0], w), lerp(HANG[1], a[1], w)], R: [lerp(HANG[0], b[0], w), lerp(HANG[1], b[1], w)] }; }
    if (!P && EMO_ARMS[exprName]) P = { L: EMO_ARMS[exprName][0], R: EMO_ARMS[exprName][1] };
    if (!P) P = { L: HANG, R: HANG };
    // đồ vật cầm
    const held = { a: null, b: null }; for (const h of d.holds || []) if (h.t <= t) { if (h.item) held[h.hand] = h.item; else held.a = held.b = null; }
    if (held.a || held.b) { const sd = held.b ? 'R' : 'L'; if (!activeClip) P = { ...P, [sd]: [62, -6] }; }
    // thân
    const idle = Math.sin(tq * 3.1 + C.seed) * 3, talkHop = speaking ? mouthV * 12 : 0;
    const wsw = pl.moving ? Math.abs(Math.sin(pl.dist * 2.6)) * 16 : 0;
    const hop = (extra.hop || 0) + idle + talkHop + wsw, lean = (extra.lean || 0) + boing * 0.03 + (EMO_ARMS[exprName] && (exprName === 'sad' || exprName === 'gloomy') ? 0.05 : 0);
    const shakeAmt = (extra.shake || 0) + (exprName === 'furious' || exprName === 'phatdien' || exprName === 'terrified' ? 4 : 0) + (exprName === 'scared' || exprName === 'nervous' ? 2 : 0);
    // beats (đòn đánh)
    let bx = 0, by = 0, brot = 0, bsx = 1, bsy = 1, swollen = false;
    for (const b of d.beats || []) { if (b.t > t) break; if (b.kind === 'heal') swollen = false; if (b.kind === 'hit') { swollen = true; const a = t - b.t;
      if (a < 0.9) { const u = a / 0.9, e = Math.sin(Math.min(1, u * 1.4) * Math.PI * 0.5); bx = b.dir * 260 * e * (1 - u * 0.2); by = -Math.sin(u * Math.PI) * 120; brot = b.dir * (1 - u) * 2.2 * Math.min(1, u * 5); bsx = a < 0.12 ? 1.35 - a * 3 : 1 + 0.1 * Math.sin(a * 25) * (1 - u); bsy = a < 0.12 ? 0.6 + a * 3 : 1; if (u > 0.6) { bx *= 1 - (u - 0.6) / 0.4 * 0.6; } bx = lerp(bx, b.dir * 40, u > 0.8 ? (u - 0.8) / 0.2 : 0); } } }
    const sq = 1 - boing * 0.07 - mouthV * 0.02;
    return { F, look, P, held, turn: this.turnOf(C, t, pl), hop, lean: lean + brot, shake: shakeAmt, bx, by, bsx, bsy: bsy * sq, sxx: (2 - sq) * bsx, swollen, speaking, loud: speaking?.loud || 0, exprName, mouthV, exprAge: ei >= 0 ? t - E[ei].t : 9, exprFirst: ei <= 0 };
  }

  // ---------- camera 2D ----------
  frameOf(key, t) {
    const chars = this.chars; const cs = id => chars.find(c => c.data.id === id)?.state;
    const hOf = id => (this.byId[id]?.data.spec.height || 1);
    let zoom = 1, fx = DW / 2, fy = DH / 2;
    switch (key.shot) {
      case 'medium': case 'ots': case 'low': case 'high': case 'full': { const s = cs(key.a); if (s) { const h = hOf(key.a); zoom = (key.shot === 'full' ? 1.2 : 1.7) * this.zk; fx = wx(s.x); fy = this.gy - (key.shot === 'full' ? 190 : 235) * h * this.camK + s.z * 26; } break; }
      case 'close': case 'xclose': { const s = cs(key.a); if (s) { const h = hOf(key.a); zoom = (key.shot === 'xclose' ? 3.9 : 2.6) * this.zk; fx = wx(s.x); fy = this.gy - 262 * h * this.camK + s.z * 26; } break; }
      case 'two': { const a = cs(key.a), b = cs(key.b); if (a && b) { zoom = clamp(1.7 - Math.abs(a.x - b.x) * 0.1, 1.15, 1.7); fx = (wx(a.x) + wx(b.x)) / 2; fy = this.gy - 190; } break; }
      case 'custom': { zoom = clamp(11 / Math.max(2, key.pos[2]), 0.95, 4.4); fx = wx(key.look[0]); fy = this.gy - (key.look[1] - 0.2) * 150; if (zoom < 1.05) { fx = DW / 2; fy = DH / 2; } break; }
      default: break;
    }
    return { zoom, fx, fy };
  }
  evalCamera(t) {
    const K = this.ep.camera, i = Math.max(0, lastIdx(K, t)), k = K[i]; let f = this.frameOf(k, t);
    if (k.trans !== 'cut' && i > 0 && t - k.t < k.dur) { const p = this.frameOf(K[i - 1], t), u = sstep((t - k.t) / k.dur); f = { zoom: lerp(p.zoom, f.zoom, u), fx: lerp(p.fx, f.fx, u), fy: lerp(p.fy, f.fy, u) }; }
    let { zoom, fx, fy } = f, sx = 0, sy = 0;
    for (const e of this.ep.fx) { const u = (t - e.t) / e.dur; if (u < 0 || u > 1) continue;
      if (e.type === 'zoom') zoom *= 1 + 0.2 * e.strength * Math.sin(Math.PI * Math.min(1, u * 1.5));
      if (e.type === 'shake' || e.type === 'rung') { const s = 26 * e.strength * (1 - u); sx += Math.sin(t * 91) * s; sy += Math.cos(t * 83) * s * 0.7; }
      if (e.type === 'snap') zoom *= 1 + 0.35 * e.strength * (1 - u); }
    const vw = DW / zoom, vh = DH / zoom; fx = clamp(fx, vw / 2, DW - vw / 2); fy = clamp(fy, vh / 2, DH - vh / 2);
    return { zoom, fx: fx + sx, fy: fy + sy };
  }

  renderAt(t, dt = 1 / 30) {
    const ep = this.ep, g = this.g, W = this.W, H = this.H; this.frame++;
    this.curLine = this.currentLine(t);
    const tq = Math.floor(t * STEP + 1e-6) / STEP;
    for (const C of this.chars) C.state = this.placement(C, t);
    const si = Math.max(0, lastIdx(ep.sets, t)), setName = ep.sets[si].name;
    this.gy = this.groundOf(setName); const cam = this.evalCamera(t), kz = cam.zoom * W / DW; LW.v = 7 / Math.sqrt(Math.max(1, cam.zoom * 0.9));
    // nền gag
    const gl = ep.gags || [], gi = lastIdx(gl, t), gag = gi >= 0 && gl[gi].name !== 'off' ? gl[gi] : null;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
    // hình minh hoạ toàn khung
    const pics = (ep.pics || []).filter(p => t >= p.t && t < p.t + p.dur);
    const full = pics.find(p => p.mode === 'full');
    const burstNow = gag && /^burst|^rays|^epic|^black$/.test(gag.name) ? (gag.name === 'rays' || gag.name === 'epic' ? 'burstred' : gag.name === 'black' ? 'burstblack' : gag.name) : null;
    g.save(); g.translate(W / 2, H / 2); g.scale(kz, kz); g.translate(-cam.fx, -cam.fy);
    if (burstNow) { g.restore(); g.save(); drawBurst(g, W, H, t - gag.t, burstNow); g.translate(W / 2, H / 2); g.scale(kz, kz); g.translate(-cam.fx, -cam.fy); }
    else this.drawBg(g, setName, t);
    if (!burstNow && this.useProps) for (const q of ep.props) { if (q.set !== setName || t < q.t || (q.until != null && t >= q.until)) continue; const f = q.fly; let p = q;
      if (f) { const k = clamp((t - f.t) / f.dur, 0, 1); p = { ...q, x: q.x + (f.kind === 'fly' ? k * k * 6 : 0), z: q.z, scale: q.scale * (f.kind === 'fall' ? 1 - 0.7 * k : 1), rot: q.rot + k * 4 }; g.save(); if (f.kind === 'fly') g.translate(0, -k * k * 1400); drawProp(g, p, t); g.restore(); } else drawProp(g, p, t); }
    // nhân vật (xa → gần)
    const order = this.chars.filter(C => C.state.visible).sort((a, b) => a.state.z - b.state.z || a.state.x - b.state.x);
    const heads = [];
    for (const C of order) {
      const s = C.state, spec = C.data.spec, E = this.evalChar(C, t, tq); C.ev = E;
      const h = this.charScale(spec, s, t) * evVal(C.data.scales, t, 1), lift = evVal(C.data.lifts, t, 0) * 150;
      const sh = E.shake ? Math.sin(t * 77 + C.seed) * E.shake : 0;
      g.save(); g.translate(wx(s.x) + E.bx + sh, this.gy + s.z * 26 + E.by - lift); g.scale(h, h);
      this.drawChar(g, C, E, spec, s, t);
      g.restore();
      heads.push({ C, x: wx(s.x) + E.bx, y: this.gy + s.z * 26 + E.by - lift + this.headTop(C) * h, h });
    }
    g.restore();
    // hình minh hoạ
    for (const p of pics) { const age = t - p.t; if (p.mode === 'cover') { this.drawCover?.(g, p, age, W, H); continue; } if (this.drawPicCustom?.(g, p, age, W, H)) continue; g.save();
      if (p.mode === 'full') { g.fillStyle = p.bg || '#ffe9a8'; g.fillRect(0, 0, W, H); drawBurstLite(g, W, H, age, p.bg); }
      const k = H / 700 * (p.scale || (p.mode === 'full' ? 1.0 : 0.55)); g.translate(W * (p.x ?? (p.mode === 'full' ? 0.5 : 0.8)), H * (p.y ?? (p.mode === 'full' ? 0.46 : 0.4))); g.scale(k, k);
      drawPic(g, p.name, age, p.dur, p.anim); g.restore(); }
    // biểu tượng cảm xúc
    for (const { C, x, y, h } of heads) for (const e of C.data.emotes) { const age = t - e.t; if (age < 0 || age > e.dur) continue;
      const sx = (x - cam.fx) * kz + W / 2, sy = (y - cam.fy) * kz + H / 2; drawEmote(g, e.type, sx, sy, H * 0.07 * clamp(kz * 0.9, 0.7, 1.8), age, e.dur); }
    for (const f of ep.fx) { const u = (t - f.t) / f.dur; if (u < 0 || u > 1) continue; if (f.type === 'flash' || f.type === 'chop') drawFlash(g, W, H, u); if (f.type === 'speedlines' || f.type === 'tocdo') drawSpeedlines(g, W, H, u, Math.floor(t * 12)); this.drawFx?.(g, f, u, W, H, t); }
    // phụ đề
    if (ep.meta.captions !== 'off' && this.curLine) { const L = this.curLine, sp = this.byId[L.char];
      drawCaption(g, W, H, { text: L.text, style: ep.meta.captions, name: ep.meta.names ? L.name : null, nameColor: sp?.data.spec.captionColor, loud: sp?.data.speech.find(s => s.lineIdx === L.idx)?.loud || 0, progress: (t - L.start) / Math.max(0.3, L.dur - 0.3), italic: !L.char || !!sp?.data.spec.offscreen, offscreen: !!sp?.data.spec.offscreen }); }
    for (const o of ep.overlays) { const age = t - o.t; if (age < 0 || age > o.dur) continue; if (o.kind === 'text') drawTextCard(g, W, H, o, age); }
    for (const ti of ep.titles) { const age = t - ti.t; if (age >= 0 && age <= ti.dur) drawTitle(g, W, H, ti, age, ti.dur); }
    for (const tr of ep.transitions) { const u = (t - tr.t) / tr.dur; if (u >= 0 && u <= 1) drawTransition(g, W, H, tr, u); }
  }
}

function drawBurstLite(g, W, H, age, bg) {
  g.save(); g.globalAlpha = 0.35; g.fillStyle = '#fff'; const cx = W / 2, cy = H * 0.46, R = Math.hypot(W, H);
  for (let i = 0; i < 16; i++) { const a = age * 0.06 + i / 16 * Math.PI * 2, w = 0.07; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R); g.lineTo(cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); g.fill(); }
  g.restore();
}
