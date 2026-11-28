// Runtime: tính trạng thái toàn cảnh tại thời điểm t (thuần theo thời gian -> tua tự do, xuất video ổn định) rồi vẽ.
import * as THREE from 'three';
import { outlineU, moodU, plPosU, plColU, MAX_LIGHTS } from './toon.js';
import { Character } from './character.js';
import { buildSet } from './sets.js';
import { PROPS } from './props.js';
import { ITEMS, grip } from './handitems.js';
import { OBJ_MOUNT, OBJ_UPRIGHT } from './objects.js';
import { ACTION_ITEMS, POSE0, GESTURES, STANCES, STANCE_FACE, idlePose, locomotion, talkGesture, phonePose, lerp, clamp, sstep } from './actions.js';
import { faceOf, blendFace } from './expressions.js';
import { applyEmotionBody } from './emotion-body.js';
import { evalShot, FOV } from './camera.js';
import { MOODS } from './moods.js';
import { GAGS } from './gags.js';
import { pickHands } from './hands.js';
import { springPose, SPRING_KEYS } from './limbs.js';
import { drawEmote, drawCaption, drawTitle, drawTransition, drawFlash, drawSpeedlines, drawGasFog } from './effects.js';
import { drawVignette, drawGrain, drawCCTV, drawPeephole, drawTextCard, drawPhone } from './overlays.js';

const UPPER_STANCES = new Set(['covermouth', 'hugself', 'frozen', 'crossarms', 'hips', 'behind', 'shy', 'pocket', 'peek', 'pressear']);
const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
/** độ sáng đèn chập chờn, thuần theo thời gian */
const flicker = t => { const a = hash(Math.floor(t * 13)), b = hash(Math.floor(t * 3.1) + 77); return b < 0.18 ? 0.05 : a < 0.33 ? 0.12 : 1; };
const _c = new THREE.Color();

/** chỉ số phần tử cuối có key <= t (mảng đã sắp xếp) */
function lastIdx(arr, t, key = 't') {
  let lo = 0, hi = arr.length - 1, r = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (arr[m][key] <= t) { r = m; lo = m + 1; } else hi = m - 1; }
  return r;
}
const angDiff = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };
const lerpAng = (a, b, k) => a + angDiff(a, b) * k;
function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function blendPose(T, C, w) { if (w >= 1) { Object.assign(T, C); return; } for (const k in T) T[k] += (C[k] - T[k]) * w; }

/** giá trị theo sự kiện {t, v, dur}: lấy sự kiện gần nhất, chuyển mượt từ giá trị trước trong dur giây */
function evVal(L, t, def) { if (!L || !L.length) return def; const i = lastIdx(L, t); if (i < 0) return def;
  const prev = i > 0 ? L[i - 1].v : def, e = L[i]; return e.dur > 0 ? lerp(prev, e.v, sstep((t - e.t) / e.dur)) : e.v; }
// xoay đồ vật trong nắm tay (tinh chỉnh theo ảnh chụp)
const ITEM_MOUNT = { mop: [-1.5, 0, 0], broom: [-1.5, 0, 0], wateringcan: [1.57, 0, 0], sponge: [0, 0, 0], pen: [-1.2, 0, 0], chopsticks: [-1.2, 0, 0], towel: [0, 0, 0], fan: [-1.57, 0, 0], ...OBJ_MOUNT };
// đồ vật giữ hướng theo THÂN NGƯỜI (không xoay theo cổ tay): góc Euler so với thân
const ITEM_UPRIGHT = { magnifier: [0, 0, 0], book: [0.6, 0, 0], paper: [0, 0, 0], bowl: [0, 0, 0], notebook: [-1.1, 0, 0], ...OBJ_UPRIGHT };
const _q1 = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion(), _eu = new THREE.Euler();

export class Show {
  constructor(ep, audio) {
    this.ep = ep; this.audio = audio;
    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    this.renderer.setPixelRatio(1); this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace; this.renderer.setClearColor(0, 0);
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 200);
    this.out = document.createElement('canvas'); this.g = this.out.getContext('2d');
    this.freeCam = false; this.lastT = -1; this.frame = 0;

    // bối cảnh
    this.sets = {};
    for (const name of new Set(['studio', ...ep.sets.map(s => s.name)])) {
      const s = buildSet(name); s.group.visible = false; this.scene.add(s.group); this.sets[name] = s;
    }
    this.extraProps = ep.props.map(p => {
      const mk = PROPS[p.type]; if (!mk || !this.sets[p.set]) return null;
      const o = mk({ text: p.text }); o.position.set(p.x, 0, p.z); o.rotation.y = p.rot; o.scale.setScalar(p.scale);
      this.sets[p.set].group.add(o); return { o, t: p.t, p, y0: 0, r0: o.rotation.y };
    }).filter(Boolean);
    this.boards = {}; for (const b of ep.boards) (this.boards[b.set] ||= []).push(b);
    // khung gag (phông lố + vật thể)
    this.gags = {};
    for (const name of new Set((ep.gags || []).map(x => x.name))) { const def = GAGS[name]; if (!def) continue;
      const obj = def.build ? def.build() : null; if (obj) { obj.visible = false; this.scene.add(obj); } this.gags[name] = { def, obj }; }
    // đèn & cửa theo bối cảnh
    for (const s of Object.values(this.sets)) for (const l of s.lights) l.glowBase = l.glow.map(m => m.material.color.clone());
    this.lightEv = {}; for (const e of ep.lights) (this.lightEv[e.set + ':' + e.name] ||= []).push(e);
    this.doorEv = {}; for (const e of ep.doors) (this.doorEv[e.set + ':' + e.name] ||= []).push(e);
    this.knockEv = {}; for (const e of ep.knocks) (this.knockEv[e.set + ':' + e.door] ||= []).push(e);
    this.tmp = document.createElement('canvas');

    // nhân vật
    this.chars = Object.values(ep.chars).map((c, i) => {
      const ch = new Character(c.id, c.spec);
      this.scene.add(ch.root);
      const sc = ch.spec.height;
      const top = ch.headPivot.position.y + ch.hipH + ch.headGroup.position.y;
      const r = rng(i * 7919 + 17), blinks = []; let bt = 0.8 + r() * 2;
      while (bt < ep.duration + 5) { blinks.push(bt); if (r() < 0.2) blinks.push(bt + 0.28); bt += 1.8 + r() * 3.2; }
      const maxDur = Math.max(3, ...c.clips.map(k => k.dur));
      return { data: c, ch, seed: i + 1, headH: top * sc, height: (top + ch.R) * sc, blinks, maxDur, look: { y: 0, p: 0 }, state: null };
    });
    this.byId = Object.fromEntries(this.chars.map(c => [c.data.id, c]));
  }

  setSize(w, h) {
    this.W = w; this.H = h; this.out.width = w; this.out.height = h;
    this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix();
  }

  // ---------- trạng thái vị trí ----------
  placement(C, t) {
    const d = C.data; let x = d.x0, z = d.z0, moving = 0, mode = 'walk', dist = 0, dir = null, speed = 0;
    for (const m of d.moves) {
      if (t >= m.t1) { x = m.x1; z = m.z1; dist = m.d1; continue; }
      if (t < m.t0) break;
      const D = m.t1 - m.t0, u = t - m.t0, a = Math.min(0.25, D / 2), v = 1 / (D - a);
      const s = u < a ? 0.5 * v * u * u / a : u < D - a ? v * (u - a / 2) : 1 - 0.5 * v * (D - u) * (D - u) / a;
      x = m.x0 + (m.x1 - m.x0) * s; z = m.z0 + (m.z1 - m.z0) * s;
      if (m.mode !== 'teleport') {
        dist = m.d0 + (m.d1 - m.d0) * s; moving = clamp(Math.min(u, D - u) / 0.22, 0, 1); mode = m.mode;
        dir = Math.atan2(m.x1 - m.x0, m.z1 - m.z0); speed = (m.mode === 'run' ? 4.2 : 1.7) * moving;
      }
      break;
    }
    let vis = d.startVisible; for (const k of d.visible) { if (k.t <= t) vis = k.v; else break; }
    return { x, z, moving, mode, dist, dir, speed, visible: vis };
  }

  autoYaw(C, t, pl) {
    let sum = 0, n = 0;
    for (const o of this.chars) if (o !== C && o.state?.visible) { sum += o.state.x - pl.x; n++; }
    return n ? clamp(sum / n, -1, 1) * 0.38 : 0;
  }

  facing(C, t, pl) {
    const F = C.data.facing, i = lastIdx(F, t);
    const val = k => (k < 0 || F[k].yaw == null) ? this.autoYaw(C, t, pl) : F[k].yaw;
    let yaw = val(i);
    if (i >= 0 && t - F[i].t < 0.45) yaw = lerpAng(val(i - 1), yaw, sstep((t - F[i].t) / 0.45));
    if (pl.dir != null) yaw = lerpAng(yaw, pl.dir, pl.moving);
    return yaw;
  }

  currentLine(t) { const L = this.ep.lines, i = lastIdx(L, t, 'start'); return i >= 0 && t < L[i].start + L[i].dur ? L[i] : null; }

  // ---------- tư thế + khuôn mặt ----------
  evalChar(C, t, dt, seek) {
    const d = C.data, pl = C.state;
    const T = { ...POSE0 };
    idlePose(T, t, C.seed);
    // tư thế giữ
    const S = d.stances, si = lastIdx(S, t);
    const stanceName = si >= 0 ? S[si].name : 'idle';
    // tư thế "chỉ phần trên" (ôm người, bịt miệng...) chồng lên tư thế nền gần nhất (ngồi, nằm, ngồi xổm...)
    const applyStance = (idx, P) => { if (idx < 0) return; const nm = S[idx].name;
      if (UPPER_STANCES.has(nm)) { let j = idx - 1; while (j >= 0 && UPPER_STANCES.has(S[j].name)) j--; if (j >= 0) STANCES[S[j].name]?.(t, P); }
      STANCES[nm]?.(t, P); };
    const A = { ...T }; applyStance(si, A);
    if (si > 0 && t - S[si].t < 0.45) { const B = { ...T }; applyStance(si - 1, B); blendPose(B, A, sstep((t - S[si].t) / 0.45)); Object.assign(T, B); } else Object.assign(T, A);
    // biểu cảm
    const E = d.expr, ei = lastIdx(E, t);
    let F = faceOf(STANCE_FACE[stanceName] || (ei >= 0 ? E[ei].name : 'neutral'));
    let boing = 0;
    if (ei >= 0) { const age = t - E[ei].t;
      if (age < 0.25 && ei > 0) F = blendFace(faceOf(E[ei - 1].name), E[ei].name, sstep(age / 0.25));
      if (age < 1.2 && ei > 0) boing = Math.exp(-age * 6) * Math.sin(age * 20) * 0.9; }
    // ngôn ngữ cơ thể theo cảm xúc (sợ thì rụt vai, run; buồn thì gục đầu...). Tắt: @body off hoặc body=0 ở @char
    const armBusy = applyEmotionBody(T, F, t, E, ei, stanceName, (C.ch.spec.body ?? 1) * (this.ep.meta.body ?? 1));
    // đi / chạy
    if (pl.moving > 0) locomotion(T, pl.dist * Math.PI / ((pl.mode === "run" ? 0.85 : 0.55) * C.ch.stride / 0.55), pl.mode, pl.moving, C.ch.spec.gait);
    // điện thoại / đèn pin trên tay
    const itemW = kind => { const it = d.items.filter(x => x.kind === kind), i = lastIdx(it, t); if (i < 0) return 0;
      const age = t - it[i].t; return it[i].on ? sstep(age / 0.35) : (i > 0 && it[i - 1].on ? 1 - sstep(age / 0.35) : 0); };
    C.phoneW = itemW('phone'); C.torchW = itemW('torch');
    if (C.torchW > 0) phonePose(T, 'torch', C.torchW); else if (C.phoneW > 0) phonePose(T, 'phone', C.phoneW);
    // động tác
    let gW = 0;
    const K = d.clips; let ci = lastIdx(K, t, 'start');
    for (; ci >= 0 && K[ci].start > t - C.maxDur - 1; ci--) {
      const c = K[ci], local = t - c.start, def = GESTURES[c.name]; if (!def || local > c.dur) continue;
      let w = 1; if (c.loop) w = clamp((c.dur - local) / 0.35, 0, 1);
      const ctx = { theta: 0, seed: C.seed };
      if (c.target) {
        let tx, tz; if (c.target === 'camera') { tx = this.camera.position.x; tz = this.camera.position.z; } else { const o = this.byId[c.target]?.state; if (o) { tx = o.x; tz = o.z; } }
        if (tx != null) ctx.theta = clamp(angDiff(pl.yaw, Math.atan2(tx - pl.x, tz - pl.z)), -1.4, 1.4);
      }
      const P2 = { ...T }, F2 = { ...F }; def.fn(local, P2, F2, ctx);
      blendPose(T, P2, w); for (const k in F) F[k] += (F2[k] - F[k]) * w;
      gW = Math.max(gW, w * (c.loop ? 1 : sstep(Math.min(local, c.dur - local) / 0.3)));
    }
    // nói
    const SP = d.speech, pi = lastIdx(SP, t, 'start');
    let speaking = null;
    if (pi >= 0 && t < SP[pi].start + SP[pi].dur) speaking = SP[pi];
    if (speaking) {
      const local = t - speaking.start;
      let mouth;
      const env = speaking.voice && this.audio?.envelope(speaking.voice);
      if (env) { const k = Math.min(env.length - 1, Math.floor(local * 60)); mouth = env[k] || 0; if (env.round) F.mouthRound = (env.round[k] || 0) * 0.9; }
      else {
        const words = speaking.text.split(/\s+/), n = words.length, wd = speaking.dur / n, ph = (local / wd) % 1;
        mouth = local > speaking.dur - 0.15 ? 0 : 0.12 + 0.6 * Math.pow(Math.sin(Math.PI * ph), 0.8);
      }
      mouth *= speaking.loud > 0 ? 1.25 : speaking.loud < 0 ? 0.6 : 1;
      // biểu cảm há miệng lộ răng (kinh hãi, giận dữ) vẫn giữ miệng há khi nói
      F.mouthOpen = F.teeth > 0.5 ? clamp(F.mouthOpen * 0.6 + mouth * 0.45, 0, 1) : Math.max(F.mouthOpen * 0.25, clamp(mouth, 0, 1));
      const w = sstep(Math.min(local, speaking.dur - local) / 0.35) * (1 - gW) * (pl.moving ? 0.3 : 0.85) * (1 - 0.75 * armBusy);
      talkGesture(T, t, speaking.lineIdx + C.seed, w);
    } else {
      const L = this.curLine;
      if (L && L.char && L.char !== d.id && !this.byId[L.char]?.ch.spec.offscreen && (L.idx + C.seed) % 3 === 0) { const l2 = t - (L.start + L.dur * 0.45); if (l2 > 0 && l2 < 1.5 && gW < 0.1) { const P2 = { ...T }; GESTURES.nod.fn(l2, P2, F, {}); blendPose(T, P2, 0.6); } }
    }
    // nhìn
    const LK = d.looks, li = lastIdx(LK, t); let tgt = li >= 0 ? LK[li].target : 'auto', lookW = 1;
    if (tgt === 'auto') {
      const L = this.curLine;
      if (L && L.char !== d.id && this.byId[L.char]?.state?.visible) tgt = L.char;
      else if (speaking) { tgt = 'camera'; lookW = 0.55; }
      else { tgt = 'camera'; lookW = 0.25; }
    }
    let ly = 0, lp = 0;
    if (tgt !== 'none') {
      let tx, ty, tz;
      if (tgt === 'camera') { tx = this.camera.position.x; ty = this.camera.position.y; tz = this.camera.position.z; }
      else if (this.byId[tgt]?.state) { const o = this.byId[tgt]; tx = o.state.x; ty = o.headH; tz = o.state.z; }
      else if (this.curSet?.doors?.[tgt]) { const p = this.curSet.doors[tgt].getWorldPosition(new THREE.Vector3()); tx = p.x; ty = 2.0; tz = p.z; }
      else if (tgt === 'left' || tgt === 'trai') { ly = -0.9; } else if (tgt === 'right' || tgt === 'phai') { ly = 0.9; }
      else if (tgt === 'up' || tgt === 'len') { lp = 0.5; } else if (tgt === 'down' || tgt === 'xuong') { lp = -0.4; }
      if (tx != null) {
        const a = angDiff(pl.yaw, Math.atan2(tx - pl.x, tz - pl.z));
        const behind = sstep((2.2 - Math.abs(a)) / 0.5);
        ly = clamp(a, -1.05, 1.05) * behind; lp = clamp(Math.atan2(ty - C.headH, Math.hypot(tx - pl.x, tz - pl.z)), -0.5, 0.5) * behind;
      }
    }
    ly *= lookW; lp *= lookW;
    const kl = seek ? 1 : 1 - Math.exp(-7 * dt);
    C.look.y = lerp(C.look.y, ly, kl); C.look.p = lerp(C.look.p, lp, kl);
    T.headY += C.look.y * 0.62; T.headX -= C.look.p * 0.5;
    F.lookX += clamp(C.look.y * 14, -8, 8); F.lookY += clamp(C.look.p * 12, -6, 6);
    // chớp mắt
    const bi = C.blinks.length ? (() => { let lo = 0, hi = C.blinks.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (C.blinks[m] <= t) { r = m; lo = m + 1; } else hi = m - 1; } return r; })() : -1;
    if (bi >= 0 && t - C.blinks[bi] < 0.15) F.eyeOpen *= 1 - Math.sin(Math.PI * (t - C.blinks[bi]) / 0.15);
    // dáng bàn tay theo cử chỉ đang làm / tư thế / cảm xúc
    { let g = null, gs = -1; for (const c of d.clips) if (c.name !== '__stop' && t >= c.start && t < c.start + c.dur && c.start > gs) { g = c.name; gs = c.start; }
      const SPk = d.speech, pk = lastIdx(SPk, t, 'start'), spk = pk >= 0 && t < SPk[pk].start + SPk[pk].dur;
      [C.handA, C.handB] = pickHands(g, stanceName, ei >= 0 ? E[ei].name : 'neutral', spk); }
    return { T, F, boing };
  }

  /** Đồ vật cầm tay: theo động tác đang làm (ACTION_ITEMS) hoặc lệnh `hold`. Tay đang cầm thì nắm lại. */
  _handItems(C, t, T) {
    const d = C.data, want = { a: null, b: null }; let active = null;
    const holdAge = { a: 0, b: 0 };
    if (d.holds?.length) { for (const h of d.holds) if (h.t <= t) { if (h.item) { want[h.hand] = h.item; holdAge[h.hand] = t - h.t; } else want.a = want.b = null; } }
    for (const c of d.clips) if (c.name !== '__stop' && ACTION_ITEMS[c.name] && t >= c.start && t < c.start + c.dur && (!active || c.start > active.start)) active = c;
    if (active) { const m = ACTION_ITEMS[active.name]; if (m.a) want.a = m.a; if (m.b) want.b = m.b; }
    // cầm bằng lệnh hold (không kèm động tác): đưa tay ra trước ngực cho thấy đồ vật
    if (T) for (const sd of ['a', 'b']) if (want[sd] && !active && holdAge[sd] > 0) { const w = sstep(holdAge[sd] / 0.35), x = sd === 'a' ? 'a' : 'b';
      T[x + 'Sx'] = lerp(T[x + 'Sx'], -1.2, w); T[x + 'E'] = lerp(T[x + 'E'], -1.3, w); T[x + 'Sz'] = lerp(T[x + 'Sz'], sd === 'a' ? 0.1 : -0.1, w); }
    if (!C.held && !want.a && !want.b) return;
    C.held ||= { a: {}, b: {} };
    for (const side of ['a', 'b']) {
      const arm = side === 'a' ? C.ch.armA : C.ch.armB; if (!arm?.hand) continue;
      const k = arm.rig?.root?.scale.x || 1;
      if (want[side] && !C.held[side][want[side]] && ITEMS[want[side]]) {
        const it = ITEMS[want[side]](), m = ITEM_MOUNT[want[side]] || [0, 0, 0];
        it.rotation.set(m[0], m[1] * (side === 'a' ? -1 : 1), m[2] * (side === 'a' ? -1 : 1));
        C.held[side][want[side]] = grip(arm.hand, side === 'a' ? -1 : 1, it, k);
      }
      for (const [name, h] of Object.entries(C.held[side])) {
        h.visible = want[side] === name;
        const st = h.children[0]?.userData.stream; if (st) { st.visible = h.visible && active?.name === 'water'; if (st.visible) st.children.forEach((q, i) => { q.position.y = -(((t * 2.2 + i / 6) % 1) * 0.75); q.position.z = 0.08 + ((t * 2.2 + i / 6) % 1) * 0.3; }); }
      }
      if (want[side] || (active && ACTION_ITEMS[active.name].fist?.includes(side))) { if (side === 'a') C.handA = 'fist'; else C.handB = 'fist'; }
    }
  }
  /** Sau applyPose: xoay các đồ vật "đứng thẳng" (sách, giấy, bát) theo thân người thay vì theo cổ tay */
  _uprightItems(C) {
    if (!C.held) return; let upd = false;
    for (const side of ['a', 'b']) for (const [name, h] of Object.entries(C.held[side])) {
      const u = ITEM_UPRIGHT[name]; if (!u || !h.visible) continue;
      if (!upd) { C.ch.root.updateMatrixWorld(true); upd = true; }
      C.ch.root.getWorldQuaternion(_q1); h.getWorldQuaternion(_q2);
      h.children[0].quaternion.copy(_q2.invert().multiply(_q1).multiply(_q3.setFromEuler(_eu.set(u[0], u[1], u[2]))));
    }
  }

  // ---------- camera ----------
  evalCamera(t) {
    const ctx = { aspect: this.W / this.H, t, chars: {} };
    for (const C of this.chars) ctx.chars[C.data.id] = { x: C.state.x, z: C.state.z, headY: C.headH, height: C.height, visible: C.state.visible, bigHead: C.ch.spec.build === 'bold' };
    const K = this.ep.camera, i = Math.max(0, lastIdx(K, t)), k = K[i];
    const ev = key => key.shot === 'custom' ? { pos: new THREE.Vector3(...key.pos), target: new THREE.Vector3(...key.look) } : evalShot(key.shot, key.a, key.b, ctx);
    let { pos, target } = ev(k);
    let fov = k.fov || FOV;
    if (k.trans !== 'cut' && i > 0 && t - k.t < k.dur) {
      const p = K[i - 1], prev = ev(p), u = sstep((t - k.t) / k.dur);
      pos = prev.pos.lerp(pos, u); target = prev.target.lerp(target, u); fov = lerp(p.fov || FOV, fov, u);
    }
    // rung tay nhẹ + hiệu ứng rung / zoom
    pos.x += Math.sin(t * 0.7) * 0.03; pos.y += Math.sin(t * 0.9 + 1) * 0.02;
    for (const f of this.ep.fx) {
      const u = (t - f.t) / f.dur; if (u < 0 || u > 1) continue;
      if (f.type === 'shake' || f.type === 'rung') { const s = 0.12 * f.strength * (1 - u); pos.x += Math.sin(t * 61) * s; pos.y += Math.sin(t * 47 + 2) * s; target.x += Math.sin(t * 53) * s * 0.5; }
      if (f.type === 'zoom') fov *= 1 - 0.22 * f.strength * Math.sin(Math.PI * Math.min(1, u * 1.5));
    }
    this.camera.position.copy(pos); this.camera.lookAt(target);
    if (this.camera.fov !== fov) { this.camera.fov = fov; this.camera.updateProjectionMatrix(); }
  }

  /** Vẽ khung hình tại thời điểm t vào this.out */
  renderAt(t, dt = 1 / 30) {
    const ep = this.ep;
    const seek = Math.abs(t - this.lastT - dt) > 0.25 || t < this.lastT;
    if (seek && t > 0.05) { // làm nóng chuyển động phụ
      this.lastT = -1;
      for (const C of this.chars) C.ch.resetSecondary();
      for (let w = Math.max(0, t - 0.6); w < t - 1e-6; w += 1 / 30) this._step(w, 1 / 30, w === Math.max(0, t - 0.6));
    }
    this._step(t, dt, seek);
    this.lastT = t; this.frame++;
    this.renderer.render(this.scene, this.camera);
    this._composite(t);
  }

  _step(t, dt, seek) {
    const ep = this.ep;
    this.curLine = this.currentLine(t);
    // bối cảnh
    const si = Math.max(0, lastIdx(ep.sets, t)), setName = ep.sets[si].name;
    for (const [n, s] of Object.entries(this.sets)) s.group.visible = n === setName;
    this.curSet = this.sets[setName]; this.curSetName = setName;
    for (const q of this.extraProps) {
      const u = q.p.until, f = q.p.fly;
      q.o.visible = t >= q.t && (u == null || t < u);
      if (f) { const k = Math.max(0, Math.min(1, (t - f.t) / f.dur));
        if (f.kind === 'fall') { q.o.scale.set(q.p.scale * (1 + 0.18 * k), q.p.scale * (1 - 0.8 * k), q.p.scale * (1 + 0.18 * k)); q.o.rotation.set(k * 0.12, q.r0, k * -0.1); }
        else { q.o.position.y = k * k * 16; q.o.rotation.set(k * 2.2, q.r0, k * 3.4); } } // thổi bay: bay vút lên, xoay tròn
    }
    this.gag = null; for (const Gg of Object.values(this.gags)) if (Gg.obj) Gg.obj.visible = false;
    { const L = ep.gags || [], gi = lastIdx(L, t); const Gg = gi >= 0 ? this.gags[L[gi].name] : null;
      if (Gg) { this.gag = { ...Gg, age: t - L[gi].t }; if (Gg.def.hideSet) this.curSet.group.visible = false; if (Gg.obj) Gg.obj.visible = true; } }
    const bl = this.boards[setName]; if (bl && this.curSet.board) { const bi = lastIdx(bl, t); this.curSet.board.userData.setText(bi >= 0 ? bl[bi].text : ''); }
    // vị trí
    for (const C of this.chars) C.state = this.placement(C, t);
    for (const C of this.chars) { C.state.yaw = this.facing(C, t, C.state); }
    if (!this.freeCam) this.evalCamera(t);
    if (this.gag?.obj && this.gag.def.update) this.gag.def.update(this.gag.obj, this.gag.age, t, this.camera);
    outlineU.uAspect.value = this.W / this.H; outlineU.uWidth.value = 0.0085 * (ep.meta.outline || 1);
    // tư thế
    for (const C of this.chars) {
      const s = C.state; C.ch.setPlacement(s.x, s.z, s.yaw, s.visible);
      C.ch.root.scale.setScalar(evVal(C.data.scales, t, 1)); C.ch.root.position.y = evVal(C.data.lifts, t, 0);
      if (!s.visible) continue;
      const { T, F, boing } = this.evalChar(C, t, dt, seek);
      if (C.ch.spec.spring !== false) springPose(C.jsp ||= {}, T, dt, SPRING_KEYS, seek);
      this._handItems(C, t, T);
      C.ch.applyPose(T); C.ch.updateHands?.(C.handA, C.handB, seek ? 1 : Math.min(1, dt * 9));
      this._uprightItems(C);
      C.ch.headGroup.scale.set(1 - boing * 0.04, 1 + boing * 0.08, 1 - boing * 0.04);
      C.ch.secondary(T, dt, t, s.speed);
      C.ch.setFace(F, t);
      C.ch.phone.visible = (C.phoneW || 0) > 0.3 || (C.torchW || 0) > 0.3;
    }
    this._mood(t); this._doors(t); this._lights(t);
    // lưu vết bàn tay (thế giới) để vẽ vệt nhoè khi vung nhanh
    for (const C of this.chars) { if (!C.ch.armA?.hand) continue; C.trail ||= { a: [], b: [] };
      for (const [k, arm] of [['a', C.ch.armA], ['b', C.ch.armB]]) { const L = C.trail[k]; if (seek && L.length && t - L[L.length - 1].t > 0.2) L.length = 0;
        const p = arm.hand.getWorldPosition(new THREE.Vector3()); L.push({ t, p, vis: C.state.visible }); while (L.length > 7) L.shift(); } }
  }

  /** Vệt nhoè: bàn tay đi nhanh để lại chuỗi bóng mờ nhỏ dần + vài nét tốc độ (kiểu smear frame hoạt hình) */
  _smears(g, W, H, t) {
    const v = new THREE.Vector3(), cam = this.camera;
    for (const C of this.chars) {
      if (!C.trail || !C.state.visible || (C.state.moving || 0) > 0.3) continue; // đang đi bộ: không nhoè
      const col = C.ch.spec.skin || '#f4d9bf';
      for (const L of [C.trail.a, C.trail.b]) {
        if (L.length < 3 || !L[L.length - 1].vis) continue;
        const pts = L.map(e => { v.copy(e.p).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z]; });
        if (pts.some(p => p[2] > 1)) continue;
        const n = pts.length, last = pts[n - 1], prev = pts[n - 3], sp = Math.hypot(last[0] - prev[0], last[1] - prev[1]);
        if (sp < H * 0.018) continue; // chỉ khi vung đủ nhanh
        const dist = cam.position.distanceTo(L[n - 1].p), r = H * 0.032 * Math.min(2.2, Math.max(0.5, 3.2 / dist)), k = Math.min(1, (sp - H * 0.018) / (H * 0.03));
        g.save(); g.lineCap = 'round';
        for (let i = 0; i < n - 1; i++) { const a = (i + 1) / n; // bóng mờ nối đuôi, to dần về phía tay
          g.globalAlpha = 0.5 * a * k; g.fillStyle = col; g.strokeStyle = '#141414'; g.lineWidth = 2;
          g.beginPath(); g.arc(pts[i][0], pts[i][1], r * (0.45 + 0.55 * a), 0, Math.PI * 2); g.fill(); }
        g.globalAlpha = 0.6 * k; g.strokeStyle = col; g.lineWidth = r * 1.7; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); // dải nhoè
        g.globalAlpha = 0.85 * k; g.strokeStyle = '#1a1412'; g.lineWidth = 4; // nét tốc độ
        const dx = (last[0] - pts[0][0]), dy = (last[1] - pts[0][1]), dl = Math.hypot(dx, dy) || 1, nx = -dy / dl, ny = dx / dl;
        for (const o of [-1, 0, 1]) { const sx = pts[0][0] + nx * o * r * 1.3, sy = pts[0][1] + ny * o * r * 1.3; g.beginPath(); g.moveTo(sx - dx * 0.25, sy - dy * 0.25); g.lineTo(sx + dx * 0.55, sy + dy * 0.55); g.stroke(); }
        g.restore();
      }
    }
  }

  _mood(t) {
    const M = this.ep.moods, i = Math.max(0, lastIdx(M, t)), k = M[i], cur = MOODS[k.name] || MOODS.day;
    let tint = cur.tint, vig = cur.vig, grain = cur.grain;
    if (i > 0 && k.dur > 0 && t - k.t < k.dur) { const p = MOODS[M[i - 1].name] || MOODS.day, u = sstep((t - k.t) / k.dur);
      tint = p.tint.map((v, j) => lerp(v, cur.tint[j], u)); vig = lerp(p.vig, vig, u); grain = lerp(p.grain, grain, u); }
    moodU.value.set(...tint); this.moodState = { tint, vig, grain };
  }

  _doors(t) {
    const sn = this.curSetName;
    for (const [name, door] of Object.entries(this.curSet.doors)) {
      if (!door) continue;
      const E = this.doorEv[sn + ':' + name] || [];
      const val = (kind, def) => { const L = E.filter(e => e.kind === kind), i = lastIdx(L, t); if (i < 0) return def;
        const prev = i > 0 ? L[i - 1].val : def, u = L[i].dur > 0 ? sstep((t - L[i].t) / L[i].dur) : 1; return lerp(prev, L[i].val, u); };
      let handle = 0;
      for (const e of E) if (e.kind === 'handle') { const u = (t - e.t) / e.dur; if (u > 0 && u < 1) handle += Math.sin(t * 24) * 0.35 * Math.sin(Math.PI * u) * (hash(Math.floor(t * 4)) > 0.3 ? 1 : 0.2); }
      let shake = 0;
      for (const k of this.knockEv[sn + ':' + name] || []) { const a = t - k.t; if (a >= 0 && a < 0.5) shake += k.strength * Math.exp(-a * 14) * Math.sin(a * 55); }
      door.userData.update({ open: val('open', 0), shake, handle, gap: val('gap', 0), feet: val('feet', 0), time: t });
    }
  }

  _lights(t) {
    const sn = this.curSetName, list = [];
    for (const l of this.curSet.lights) {
      let I = l.on ? 1 : 0;
      const E = this.lightEv[sn + ':' + l.name];
      if (E) { const i = lastIdx(E, t); if (i >= 0) { const e = E[i], age = t - e.t;
        if (e.state === 'on') I = sstep(age / 0.12); else if (e.state === 'off') I = 1 - sstep(age / 0.08);
        else I = (e.dur > 0 && age > e.dur) ? 1 : flicker(t); } }
      l.glow.forEach((m, j) => { m.material.color.copy(l.glowBase[j]).multiplyScalar(0.12 + 0.88 * I); });
      if (I > 0.01) list.push({ pos: l.pos, color: l.color, radius: l.radius, I: I * l.intensity });
    }
    const v = new THREE.Vector3(), fw = new THREE.Vector3();
    for (const C of this.chars) {
      if (!C.state.visible || !C.ch.phone.visible) continue;
      C.ch.phone.getWorldPosition(v);
      if ((C.torchW || 0) > 0.3) { fw.set(Math.sin(C.state.yaw), 0, Math.cos(C.state.yaw)); list.push({ pos: [v.x + fw.x * 1.2, v.y + 0.2, v.z + fw.z * 1.2], color: '#fff1d0', radius: 7, I: 1.25 * C.torchW }); }
      else list.push({ pos: [v.x, v.y + 0.1, v.z + 0.25], color: '#a9c2ff', radius: 3.4, I: 0.9 * C.phoneW });
    }
    const cp = this.camera.position;
    list.sort((a, b) => b.I / (1 + 0.08 * Math.hypot(b.pos[0] - cp.x, b.pos[2] - cp.z)) - a.I / (1 + 0.08 * Math.hypot(a.pos[0] - cp.x, a.pos[2] - cp.z)));
    for (let i = 0; i < MAX_LIGHTS; i++) {
      const L = list[i];
      if (!L) { plPosU.value[i].w = 0; continue; }
      plPosU.value[i].set(L.pos[0], L.pos[1], L.pos[2], L.radius);
      _c.set(L.color); plColU.value[i].set(_c.r * L.I, _c.g * L.I, _c.b * L.I);
    }
  }

  _composite(t) {
    const { g, W, H, ep } = this;
    const ms = this.moodState || { tint: [1, 1, 1], vig: 0, grain: 0 };
    const tc = hex => { _c.set(hex); return `rgb(${Math.round(_c.r * ms.tint[0] * 255)},${Math.round(_c.g * ms.tint[1] * 255)},${Math.round(_c.b * ms.tint[2] * 255)})`; };
    const sky = this.curSet.sky, gr = g.createRadialGradient(W / 2, H * 0.38, 0, W / 2, H * 0.38, Math.hypot(W, H) * 0.55);
    gr.addColorStop(0, tc(sky[0])); gr.addColorStop(0.5, tc(sky[1])); gr.addColorStop(1, tc(sky[2]));
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    if (this.gag?.def.bg) this.gag.def.bg(g, W, H, this.gag.age, t);
    g.drawImage(this.renderer.domElement, 0, 0, W, H);
    // khung camera an ninh
    const cctv = ep.overlays.find(o => o.kind === 'cctv' && t >= o.t && t < o.t + o.dur);
    if (cctv) drawCCTV(g, W, H, cctv, t - cctv.t, this.tmp, this.frame);
    const peep = ep.fx.find(f => f.type === 'peephole' && t >= f.t && t < f.t + f.dur);
    if (peep) drawPeephole(g, W, H, (t - peep.t) / peep.dur);
    this._smears(g, W, H, t);
    drawVignette(g, W, H, ms.vig);
    if (ms.grain > 0) drawGrain(g, W, H, ms.grain + (cctv ? 0.05 : 0), this.frame);
    // biểu tượng cảm xúc trên đầu
    const v = new THREE.Vector3();
    for (const C of this.chars) {
      if (!C.state.visible) continue;
      for (const e of C.data.emotes) {
        const age = t - e.t; if (age < 0 || age > e.dur) continue;
        const gas = e.type === 'gas' || e.type === 'gasbig' || e.type === 'khi' || e.type === 'ram' || e.type === 'ramto';
        if (gas) { C.ch.root.getWorldPosition(v); v.y += 0.75 * C.ch.spec.height; const yaw = C.ch.root.rotation.y; v.x -= Math.sin(yaw) * 0.35; v.z -= Math.cos(yaw) * 0.35; }
        else { C.ch.headGroup.getWorldPosition(v); v.y += C.ch.R * C.ch.spec.height * 1.05; }
        v.project(this.camera);
        if (v.z > 1) continue;
        const dist = this.camera.position.distanceTo(C.ch.root.position);
        drawEmote(g, e.type, (v.x + 1) / 2 * W, (1 - v.y) / 2 * H, H * 0.07 * clamp(10 / dist, 0.5, 2), age, e.dur);
      }
    }
    for (const f of ep.fx) {
      const u = (t - f.t) / f.dur; if (u < 0 || u > 1) continue;
      if (f.type === 'flash' || f.type === 'chop') drawFlash(g, W, H, u);
      if (f.type === 'speedlines' || f.type === 'tocdo') drawSpeedlines(g, W, H, u, Math.floor(t * 12));
      if (f.type === 'gasfog' || f.type === 'suongxanh') drawGasFog(g, W, H, u);
    }
    // phụ đề
    if (ep.meta.captions !== 'off' && this.curLine) {
      const L = this.curLine, sp = this.byId[L.char];
      drawCaption(g, W, H, { text: L.text, style: ep.meta.captions, name: ep.meta.names ? L.name : null, nameColor: sp?.ch.spec.captionColor,
        loud: sp?.data.speech.find(s => s.lineIdx === L.idx)?.loud || 0, progress: (t - L.start) / Math.max(0.3, L.dur - 0.3),
        italic: !L.char || !!sp?.ch.spec.offscreen, offscreen: !!sp?.ch.spec.offscreen });
    }
    for (const o of ep.overlays) { const age = t - o.t; if (age < 0 || age > o.dur) continue;
      if (o.kind === 'text') drawTextCard(g, W, H, o, age); else if (o.kind === 'phone') drawPhone(g, W, H, o, age, t); }
    for (const ti of ep.titles) { const age = t - ti.t; if (age >= 0 && age <= ti.dur) drawTitle(g, W, H, ti, age, ti.dur); }
    for (const tr of ep.transitions) { const u = (t - tr.t) / tr.dur; if (u >= 0 && u <= 1) drawTransition(g, W, H, tr, u); }
  }
}
