// Âm thanh: giọng đọc từng câu, nhạc nền (tự hạ khi có thoại), hiệu ứng âm thanh.
// Dùng chung một hàm lên lịch cho cả phát thử (AudioContext) và xuất video (OfflineAudioContext).
export const SR = 48000;

// ---------- âm thanh tổng hợp bằng code (không cần file) ----------
function rnd(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1; }
const TAU = Math.PI * 2;
function lp(a) { let y = 0; return x => (y += a * (x - y)); }
function hp(a) { let y = 0, px = 0; return x => { y = a * (y + x - px); px = x; return y; }; }
// tiếng "rắm" hài: chuỗi xung thấp (rung môi) có tần số chập chờn + tiếng xì
function rasp(t, n, st, f, amp, key = 'r') {
  st[key + 'f'] ||= lp(0.35); st[key + 'p'] = (st[key + 'p'] || 0) + f / SR; const ph = st[key + 'p'] % 1;
  const pulse = ph < 0.3 ? Math.sin(Math.PI * ph / 0.3) : -0.15; return st[key + 'f'](pulse * 0.9 + n() * 0.35 * (ph < 0.4 ? 1 : 0.3)) * amp;
}
export const SYNTH = {
  knock: { len: 0.4, fn(t, n, st) { st.f ||= lp(0.35); const th = Math.sin(TAU * (75 + 70 * Math.exp(-t * 40)) * t) * Math.exp(-t * 32) * 0.95; return th + st.f(n() * Math.exp(-t * 150) * 0.8); } },
  knock_soft: { len: 0.4, fn(t, n, st) { st.f ||= lp(0.1); const th = Math.sin(TAU * (65 + 40 * Math.exp(-t * 40)) * t) * Math.exp(-t * 28) * 0.5; return th + st.f(n() * Math.exp(-t * 120) * 0.4); } },
  knock_wood: { len: 0.45, fn(t, n, st) { st.f ||= lp(0.45); return Math.sin(TAU * 140 * t) * Math.exp(-t * 30) * 0.7 + Math.sin(TAU * 410 * t) * Math.exp(-t * 45) * 0.25 + st.f(n() * Math.exp(-t * 180) * 0.7); } },
  // --- H01 ---
  knock_wall: { len: 0.6, fn(t, n, st) { st.f ||= lp(0.04); st.g ||= lp(0.06); const th = Math.sin(TAU * (58 + 25 * Math.exp(-t * 30)) * t) * Math.exp(-t * 14) * 0.9;
    return st.g(th + st.f(n() * Math.exp(-t * 60) * 1.2)) * 1.6 + Math.sin(TAU * 180 * t) * Math.exp(-t * 6) * 0.05; } }, // gõ xuyên tường: đục, trầm, có cộng hưởng ~180 ms
  keys: { len: 1.4, fn(t, n, st) { st.h ||= hp(0.85); let v = 0; for (const [a, f] of [[0, 3100], [0.09, 4200], [0.21, 3600], [0.33, 5000], [0.52, 3900], [0.78, 4600]]) { const u = t - a; if (u > 0) v += Math.sin(TAU * f * u) * Math.exp(-u * 26) * 0.18 + st.h(n()) * Math.exp(-u * 80) * 0.12; } return v; } },
  clink: { len: 0.9, fn(t) { return (Math.sin(TAU * 2350 * t) * 0.35 + Math.sin(TAU * 3720 * t) * 0.2 + Math.sin(TAU * 5900 * t) * 0.08) * Math.exp(-t * 7); } },
  notify: { len: 0.7, fn(t) { const a = t < 0.14 ? Math.sin(TAU * 1320 * t) : Math.sin(TAU * 1760 * t) * (t > 0.16 ? 1 : 0); return a * Math.exp(-((t < 0.14 ? t : t - 0.16)) * 9) * 0.25; } },
  glitch: { len: 0.5, fn(t, n) { const on = Math.sin(TAU * 23 * t) > 0 ? 1 : 0.2; return (n() * 0.25 + Math.sign(Math.sin(TAU * 410 * t)) * 0.05) * on * Math.min(1, (0.5 - t) * 10); } },
  fan: { len: 3, loop: true, fn(t, n, st) { st.f ||= lp(0.06); return st.f(n()) * (0.32 + 0.08 * Math.sin(TAU * 5 * t)) + Math.sin(TAU * 48 * t) * 0.03; } },
  aircon: { len: 3, loop: true, fn(t, n, st) { st.f ||= lp(0.03); st.h ||= hp(0.98); return st.h(st.f(n())) * 0.5 + Math.sin(TAU * 60 * t) * 0.04; } },
  elevator: { len: 4, loop: true, fn(t, n, st) { st.f ||= lp(0.01); return st.f(n()) * 0.6 * (0.6 + 0.4 * Math.sin(TAU * t / 4)) + Math.sin(TAU * 41 * t) * 0.03; } },
  hinge: { len: 2.4, fn(t, n, st) { st.f ||= lp(0.2); st.h ||= hp(0.96); const f = 240 + 160 * Math.sin(TAU * 0.4 * t) + 25 * Math.sin(TAU * 9 * t); st.p = (st.p || 0) + f / SR;
    const saw = (st.p % 1) * 2 - 1, e = Math.sin(Math.PI * Math.min(1, t / 2.4)); return st.h(st.f(saw + n() * 0.2)) * e * 0.55; } },
  hum: { len: 2, loop: true, fn(t, n) { const s = Math.sin(TAU * 100 * t); return s * 0.14 + Math.sin(TAU * 200 * t) * 0.07 + Math.sign(s) * 0.025 + n() * 0.008; } },
  drone: { len: 8, loop: true, fn(t, n, st) { st.f ||= lp(0.01); const lfo = 0.7 + 0.3 * Math.sin(TAU * t / 8);
    return lfo * (Math.sin(TAU * 55 * t) * 0.22 + Math.sin(TAU * 55.375 * t) * 0.18 + Math.sin(TAU * 82.5 * t) * 0.1 + Math.sin(TAU * 110.125 * t) * 0.05) + st.f(n()) * 0.5; } },
  heartbeat: { len: 1, loop: true, fn(t) { const b = (u, a) => u > 0 ? Math.sin(TAU * 52 * u) * Math.exp(-u * 20) * a : 0; return b(t, 0.9) + b(t - 0.27, 0.6); } },
  creak: { len: 1.5, fn(t, n, st) { st.f ||= lp(0.25); st.h ||= hp(0.97); const f = 170 + 110 * Math.sin(TAU * 1.3 * t) + 30 * Math.sin(TAU * 7 * t); st.p = (st.p || 0) + f / SR;
    const saw = (st.p % 1) * 2 - 1, e = Math.sin(Math.PI * Math.min(1, t / 1.5)); return st.h(st.f(saw + n() * 0.3)) * e * 0.8; } },
  step: { len: 0.3, fn(t, n, st) { st.f ||= lp(0.12); return Math.sin(TAU * 70 * t) * Math.exp(-t * 30) * 0.6 + st.f(n() * Math.exp(-t * 50)) * 0.6; } },
  vibrate: { len: 1.2, fn(t, n, st) { st.f ||= lp(0.2); const on = (t < 0.4 || (t > 0.6 && t < 1.0)) ? 1 : 0; return st.f(Math.sign(Math.sin(TAU * 165 * t)) * 0.35 * on); } },
  ring: { len: 2.4, fn(t) { const ph = t % 0.6, on = ph < 0.25 ? 1 : 0, f = (Math.floor(t / 0.3) % 2) ? 660 : 880; return Math.sin(TAU * f * t) * 0.25 * on * Math.min(1, ph * 60) * Math.min(1, (0.25 - ph) * 60 + 0.001); } },
  sting: { len: 3.2, fn(t, n, st) { st.f ||= lp(0.3); const rise = Math.min(1, Math.pow(t / 2.6, 2)), cut = t < 2.6 ? 1 : Math.exp(-(t - 2.6) * 9);
    return (Math.sin(TAU * 600 * t) + Math.sin(TAU * 637 * t) + Math.sin(TAU * 712 * t) * 0.8 + Math.sin(TAU * 951 * t) * 0.6) * 0.08 * rise * cut + st.f(n()) * 0.4 * rise * cut; } },
  swell: { len: 4, fn(t, n, st) { st.f ||= lp(0.02); const f = 38 + 30 * (t / 4); st.p = (st.p || 0) + f / SR; return (Math.sin(TAU * st.p) * 0.5 + st.f(n()) * 0.6) * Math.pow(t / 4, 1.5) * (t > 3.85 ? (4 - t) / 0.15 : 1); } },
  tick: { len: 1, loop: true, fn(t, n, st) { st.h ||= hp(0.6); return st.h(n()) * Math.exp(-t * 400) * 0.6 + st.h(n()) * Math.exp(-Math.max(0, t - 0.5) * 400) * (t > 0.5 ? 0.35 : 0); } },
  rain: { len: 4, loop: true, fn(t, n, st) { st.f ||= lp(0.25); st.h ||= hp(0.9); return st.h(st.f(n())) * 0.35 + (n() > 0.997 ? n() * 0.4 : 0); } },
  static: { len: 2, loop: true, fn(t, n) { return n() * 0.18 + (n() > 0.995 ? n() * 0.5 : 0); } },
  whoosh: { len: 1.3, fn(t, n, st) { st.f ||= lp(0.05); st.f2 ||= lp(0.05); const a = 0.03 + 0.25 * Math.sin(Math.PI * t / 1.3); st.f.a = a; return st.f2(st.f(n())) * Math.sin(Math.PI * t / 1.3) * 2.2; } },
  thud: { len: 1.2, fn(t, n, st) { st.f ||= lp(0.05); return Math.sin(TAU * (42 + 30 * Math.exp(-t * 8)) * t) * Math.exp(-t * 4) * 0.9 + st.f(n()) * Math.exp(-t * 6) * 0.8; } },
  breath: { len: 2.6, fn(t, n, st) { st.f ||= lp(0.08); st.h ||= hp(0.95); const e = t < 1.1 ? Math.sin(Math.PI * t / 1.1) : t > 1.3 ? Math.sin(Math.PI * (t - 1.3) / 1.3) * 0.8 : 0; return st.h(st.f(n())) * e * 1.4; } },
  // --- Học thêm ---
  fart: { len: 0.9, fn(t, n, st) { const f = 92 + 28 * Math.sin(TAU * 4 * t) + 14 * n(); const e = Math.min(1, t * 40) * Math.exp(-Math.max(0, t - 0.45) * 9); return rasp(t, n, st, f, e * 1.3); } },
  fart_long: { len: 3.2, fn(t, n, st) { const f = 125 - 50 * (t / 3.2) + 22 * Math.sin(TAU * 2.3 * t) + 10 * n(); const e = Math.min(1, t * 20) * (0.65 + 0.35 * Math.sin(TAU * 1.7 * t)) * (t > 2.9 ? (3.2 - t) / 0.3 : 1); return rasp(t, n, st, f, e * 1.2); } },
  fart_burst: { len: 1.8, fn(t, n, st) { const k = Math.floor(t / 0.2), u = t - k * 0.2; const on = u < 0.13 ? Math.sin(Math.PI * u / 0.13) : 0; return rasp(t, n, st, 105 + (k % 3) * 18 + 8 * n(), on * 1.3); } },
  fart_squeak: { len: 1.4, fn(t, n, st) { const f = 260 + 160 * (t / 1.4) + 30 * Math.sin(TAU * 7 * t); const e = Math.min(1, t * 15) * (t > 1.2 ? (1.4 - t) / 0.2 : 1); return rasp(t, n, st, f, e * 0.9); } },
  fart_hiss: { len: 1.8, fn(t, n, st) { st.h ||= hp(0.92); st.f ||= lp(0.3); const e = Math.min(1, t * 6) * (t > 1.4 ? (1.8 - t) / 0.4 : 1); return (st.f(st.h(n())) * 0.9 + Math.sin(TAU * (520 + 40 * Math.sin(TAU * 3 * t)) * t) * 0.04) * e; } },
  boom: { len: 1.6, fn(t, n, st) { st.f ||= lp(0.08); return (Math.sin(TAU * (48 + 40 * Math.exp(-t * 6)) * t) * 0.9 + st.f(n()) * 1.1) * Math.exp(-t * 3.2); } },
  cicada: { len: 4, loop: true, fn(t, n, st) { st.h ||= hp(0.6); const am = 0.5 + 0.5 * Math.sin(TAU * 38 * t), sw = 0.6 + 0.4 * Math.sin(TAU * t / 4); return (Math.sin(TAU * 4800 * t) * 0.08 + st.h(n()) * 0.06) * am * sw; } },
  chalk: { len: 0.6, fn(t, n, st) { st.h ||= hp(0.8); const e = Math.sin(Math.PI * t / 0.6); return (st.h(n()) * 0.35 + Math.sin(TAU * (2900 + 300 * Math.sin(TAU * 9 * t)) * t) * 0.05) * e * (0.6 + 0.4 * Math.sign(Math.sin(TAU * 11 * t))); } },
  ding: { len: 1.2, fn(t) { return (Math.sin(TAU * 1568 * t) * 0.3 + Math.sin(TAU * 3136 * t) * 0.08) * Math.exp(-t * 4); } },
  click: { len: 0.12, fn(t, n, st) { st.h ||= hp(0.7); return st.h(n()) * Math.exp(-t * 90) * 0.9 + Math.sin(TAU * 1800 * t) * Math.exp(-t * 120) * 0.2; } }
};
function synthBuffer(ctx, name) {
  const def = SYNTH[name]; if (!def) return null;
  const len = Math.round(def.len * SR), buf = ctx.createBuffer(1, len, SR), d = buf.getChannelData(0), n = rnd(name.length * 7919 + 3), st = {};
  for (let i = 0; i < len; i++) d[i] = def.fn(i / SR, n, st);
  if (def.loop) { const f = Math.min(2400, len >> 3); for (let i = 0; i < f; i++) { const k = i / f; d[i] = d[i] * k + d[len - f + i] * (1 - k); } } // nối vòng mượt
  let pk = 0; for (let i = 0; i < len; i++) pk = Math.max(pk, Math.abs(d[i])); if (pk > 0.98) for (let i = 0; i < len; i++) d[i] *= 0.98 / pk;
  return buf;
}

/** Chuỗi lọc giọng: trả về nút đầu vào, đầu ra nối vào out. phone = băng hẹp rè; door = bóp nghẹt + vọng; radio = băng hẹp nhẹ */
function voiceChain(ctx, fx, out) {
  if (!fx) return out;
  const bq = (type, f, q = 0.7, gain = 0) => { const n = ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; n.gain.value = gain; return n; };
  const chain = (...ns) => { for (let i = 0; i < ns.length - 1; i++) ns[i].connect(ns[i + 1]); return ns; };
  if (fx === 'phone' || fx === 'radio') {
    const hp = bq('highpass', fx === 'phone' ? 380 : 250), lp = bq('lowpass', fx === 'phone' ? 3200 : 4500), pk = bq('peaking', 1600, 1, 6);
    const ws = ctx.createWaveShaper(), k = fx === 'phone' ? 2.2 : 1.2, c = new Float32Array(1024);
    for (let i = 0; i < 1024; i++) { const x = i / 511.5 - 1; c[i] = Math.tanh(k * x) / Math.tanh(k); }
    ws.curve = c; const g = ctx.createGain(); g.gain.value = 0.9;
    chain(hp, pk, ws, lp, g); g.connect(out); return hp;
  }
  if (fx === 'door') { // tiếng vọng qua cửa gỗ: mất tiếng cao, đục, có dư âm ngắn trong hành lang
    const hp = bq('highpass', 140), lp = bq('lowpass', 750, 0.9), lp2 = bq('lowpass', 1400), g = ctx.createGain(); g.gain.value = 1.25;
    const dl = ctx.createDelay(1), fb = ctx.createGain(), wet = ctx.createGain(); dl.delayTime.value = 0.11; fb.gain.value = 0.32; wet.gain.value = 0.35;
    chain(hp, lp, lp2, g); g.connect(out); g.connect(dl); dl.connect(fb); fb.connect(dl); dl.connect(wet); wet.connect(out);
    return hp;
  }
  return out;
}

export class AudioEngine {
  constructor() {
    this.ctx = new AudioContext({ sampleRate: SR });
    this.buffers = new Map(); this.env = new Map(); this.live = [];
    this.voices = []; this.sfx = []; this.music = []; this.amb = []; this.speech = []; this.duration = 0;
  }
  async load(url) {
    if (this.buffers.has(url)) return this.buffers.get(url);
    if (url.startsWith('synth:')) { const b = synthBuffer(this.ctx, url.slice(6)); this.buffers.set(url, b); return b; }
    try {
      const r = await fetch(url); if (!r.ok) throw new Error(r.status);
      const b = await this.ctx.decodeAudioData(await r.arrayBuffer());
      this.buffers.set(url, b); return b;
    } catch (e) { console.warn('Không tải được âm thanh', url, e); this.buffers.set(url, null); return null; }
  }
  /** Đường biên độ 60 mẫu/giây, chuẩn hoá 0..1 — dùng để khớp miệng */
  envelope(url) {
    if (this.env.has(url)) return this.env.get(url);
    const b = this.buffers.get(url); if (!b) return null;
    const ch = b.getChannelData(0), hop = Math.floor(b.sampleRate / 60), n = Math.ceil(ch.length / hop), out = new Float32Array(n);
    for (let i = 0; i < n; i++) { let s = 0; const a = i * hop, e = Math.min(ch.length, a + hop); for (let j = a; j < e; j++) s += ch[j] * ch[j]; out[i] = Math.sqrt(s / Math.max(1, e - a)); }
    const sorted = Array.from(out).sort((x, y) => x - y), ref = sorted[Math.floor(n * 0.92)] || 1e-3;
    for (let i = 0; i < n; i++) out[i] = Math.min(1, Math.max(0, (out[i] / ref - 0.12) * 1.15));
    // làm mượt: mở nhanh, khép chậm hơn → miệng không giật lách tách
    for (let i = 1, y = out[0]; i < n; i++) { y += (out[i] - y) * (out[i] > y ? 0.65 : 0.32); out[i] = y; }
    // độ tròn môi (o/u) ~ năng lượng tần thấp: tỉ lệ cắt-không thấp → môi tròn; cao (e/i/s) → môi dẹt
    const zc = new Float32Array(n);
    for (let i = 0; i < n; i++) { let z = 0; const a = i * hop, e = Math.min(ch.length, a + hop); for (let j = a + 1; j < e; j++) if ((ch[j] >= 0) !== (ch[j - 1] >= 0)) z++; zc[i] = z / Math.max(1, e - a); }
    const voiced = Array.from(zc).filter((_, i) => out[i] > 0.2).sort((x, y) => x - y), lo = voiced[Math.floor(voiced.length * 0.15)] || 0, hi = voiced[Math.floor(voiced.length * 0.85)] || 1;
    const rnd = new Float32Array(n); for (let i = 0, y = 0; i < n; i++) { const r = Math.min(1, Math.max(0, (hi - zc[i]) / Math.max(1e-4, hi - lo))); y += (r - y) * 0.35; rnd[i] = y; }
    out.round = rnd;
    this.env.set(url, out); return out;
  }
  get hasAudio() { return this.voices.length + this.sfx.length + this.music.length + this.amb.length > 0; }

  /** Thiết lập từ timeline đã biên dịch (đã có url) */
  setup(ep) {
    this.duration = ep.duration;
    this.voices = ep.audio.voices.map(v => ({ t: v.t, buf: this.buffers.get(v.url), fx: v.fx })).filter(v => v.buf);
    this.sfx = ep.audio.sfx.map(v => ({ t: v.t, vol: v.vol, buf: this.buffers.get(v.resolved) })).filter(v => v.buf);
    const mus = ep.audio.music; this.music = [];
    mus.forEach((m, i) => { if (m.stop) return; const end = mus.slice(i + 1).find(n => n.t > m.t)?.t ?? ep.duration; const buf = this.buffers.get(m.resolved); if (buf) this.music.push({ t: m.t, end, vol: m.vol, buf }); });
    this.speech = ep.lines.map(l => [l.start, l.start + l.dur]);
    // âm nền lặp (ambience): mỗi lớp chạy đến khi có lệnh stop
    const A = ep.audio.ambience; this.amb = [];
    A.forEach((a, i) => {
      if (a.stop) return;
      const endEv = A.slice(i + 1).find(n => n.t >= a.t && (n.name === '*' || n.name === a.name));
      const buf = this.buffers.get(a.resolved || a.url); if (!buf) return;
      this.amb.push({ t: a.t, end: endEv ? endEv.t : ep.duration, vol: a.vol, buf, fadeIn: a.fade ?? 1, fadeOut: endEv?.fade ?? (endEv?.name === '*' ? 0.05 : 0.5) });
    });
  }
  duck(t) { // hệ số nhạc nền: 1 bình thường, 0.4 khi có thoại
    let k = 1;
    for (const [a, b] of this.speech) { if (t < a - 0.3) break; if (t <= b + 0.5) { const inK = Math.min(1, (t - a + 0.3) / 0.3), outK = Math.min(1, (b + 0.5 - t) / 0.4); k = Math.min(k, 1 - 0.6 * Math.max(0, Math.min(inK, outK))); } }
    return k;
  }
  /** Lên lịch mọi âm thanh trong cửa sổ [w0,w1] (giây của phim) bắt đầu ở thời điểm base của ctx */
  schedule(ctx, dest, w0, w1, base, keep) {
    const at = t => base + (t - w0);
    const clip = (t, buf, vol, fx = null) => {
      const end = t + buf.duration; if (end <= w0 || t >= w1) return;
      const s = Math.max(t, w0), src = ctx.createBufferSource(); src.buffer = buf;
      const g = ctx.createGain(); g.gain.value = vol; src.connect(voiceChain(ctx, fx, g)); g.connect(dest);
      src.start(at(s), s - t, Math.min(end, w1) - s); keep?.push(src);
    };
    for (const v of this.voices) clip(v.t, v.buf, 1, v.fx);
    for (const v of this.sfx) clip(v.t, v.buf, v.vol);
    for (const m of this.music) {
      const s = Math.max(m.t, w0), e = Math.min(m.end, w1); if (e <= s) continue;
      const src = ctx.createBufferSource(); src.buffer = m.buf; src.loop = true;
      const g = ctx.createGain(); src.connect(g).connect(dest);
      const n = Math.max(2, Math.ceil((e - s) * 30)), curve = new Float32Array(n);
      for (let i = 0; i < n; i++) curve[i] = m.vol * this.duck(s + (e - s) * i / (n - 1)) * Math.min(1, (s + (e - s) * i / (n - 1) - m.t) / 1.0 + 0.001) * Math.min(1, (m.end - (s + (e - s) * i / (n - 1))) / 1.5);
      g.gain.setValueCurveAtTime(curve, at(s), e - s);
      src.start(at(s), (s - m.t) % m.buf.duration); src.stop(at(e)); keep?.push(src);
    }
    for (const m of this.amb) {
      const s = Math.max(m.t, w0), e = Math.min(m.end + m.fadeOut, w1); if (e <= s) continue;
      const src = ctx.createBufferSource(); src.buffer = m.buf; src.loop = true;
      const g = ctx.createGain(); src.connect(g).connect(dest);
      const n = Math.max(2, Math.ceil((e - s) * 30)), curve = new Float32Array(n);
      for (let i = 0; i < n; i++) { const tt = s + (e - s) * i / (n - 1);
        curve[i] = m.vol * Math.min(1, (tt - m.t) / Math.max(0.01, m.fadeIn)) * Math.max(0, Math.min(1, (m.end + m.fadeOut - tt) / Math.max(0.01, m.fadeOut))); }
      g.gain.setValueCurveAtTime(curve, at(s), e - s);
      src.start(at(s), (s - m.t) % m.buf.duration); src.stop(at(e)); keep?.push(src);
    }
  }
  // ---- phát thử ----
  play(from) {
    this.stop(); this.ctx.resume();
    this.base = this.ctx.currentTime + 0.06; this.from = from; this.playing = true;
    this.schedule(this.ctx, this.ctx.destination, from, this.duration + 1, this.base, this.live);
  }
  stop() { for (const s of this.live) { try { s.stop(); } catch { } } this.live = []; this.playing = false; }
  clock() { return this.from + Math.max(0, this.ctx.currentTime - this.base); }
  // ---- xuất ----
  async renderChunk(t0, t1) {
    const len = Math.ceil((t1 - t0) * SR), octx = new OfflineAudioContext(2, len, SR);
    this.schedule(octx, octx.destination, t0, t1, 0);
    return octx.startRendering();
  }
}
