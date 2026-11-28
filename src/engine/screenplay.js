// Đọc kịch bản dạng văn bản -> dòng thời gian (timeline) với thời gian tự tính.
import { PRESETS } from '../characters/presets.js';
import { resolveExpr, EXPRESSIONS } from './expressions.js';
import { resolveAction, GESTURES } from './actions.js';
import { resolveSet, SETS } from './sets.js';
import { resolveShot } from './camera.js';
import { resolveMood } from './moods.js';

// nhịp gõ cửa: "3" = 3 tiếng đều, "3+2" = 3 chậm rồi 2 nhanh, "1+1+1" ...
function knockTimes(pattern) {
  const parts = String(pattern || '3').split('+').map(n => parseInt(n, 10) || 1);
  const out = []; let t = 0;
  parts.forEach((n, pi) => {
    const gap = parts.length > 1 && pi > 0 ? 0.2 : 0.62;
    for (let i = 0; i < n; i++) { out.push(t); t += gap; }
    t += 0.35;
  });
  return out;
}

const SPOTS = { center: 0, giua: 0, left: -2.2, trai: -2.2, right: 2.2, phai: 2.2, farleft: -4.2, xatrai: -4.2, farright: 4.2, xaphai: 4.2, offleft: -10, offright: 10 };
const STRONG = new Set(['surprised', 'shocked', 'angry', 'furious', 'cry', 'love', 'starry', 'scared', 'laugh', 'dizzy']);
const WALK = 1.7, RUN = 4.2;
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
const tokenize = s => [...s.matchAll(/(\w+=)"([^"]*)"|"([^"]*)"|“([^”]*)”|(\S+)/g)].map(m => m[1] ? m[1] + m[2] : m[3] ?? m[4] ?? m[5]);
const num = (s, d = null) => { const v = parseFloat(s); return Number.isFinite(v) ? v : d; };

/** Ước lượng thời lượng câu thoại (tiếng Việt: mỗi chữ ~1 âm tiết) */
export function estimateDuration(text, rate = 3.4) {
  const words = text.trim().split(/\s+/).filter(Boolean).length;
  const pauses = (text.match(/[,;:]/g) || []).length * 0.18 + (text.match(/\.\.\.|…|[.!?]/g) || []).length * 0.22;
  return Math.max(0.9, words / rate + pauses + 0.25);
}

/**
 * compile(source, { voices: { [lineIdx]: { url, duration } } })
 */
export function compile(src, { voices = {} } = {}) {
  const ep = {
    meta: { title: 'Không tên', format: '16:9', fps: 30, captions: 'shorts', names: false, gap: 0.35, rate: 3.4 },
    chars: {}, camera: [], sets: [{ t: 0, name: 'studio' }], boards: [], props: [], fx: [], gags: [], titles: [], transitions: [],
    audio: { voices: [], sfx: [], music: [], ambience: [] }, lines: [], chapters: [], errors: [], duration: 0,
    moods: [], lights: [], doors: [], knocks: [], overlays: [], pics: []
  };
  const SYNTH_NAMES = new Set(['knock', 'knock_soft', 'knock_wood', 'hum', 'drone', 'heartbeat', 'creak', 'step', 'vibrate', 'ring', 'sting', 'swell', 'tick', 'rain', 'static', 'whoosh', 'thud', 'breath', 'click', 'knock_wall', 'keys', 'clink', 'notify', 'glitch', 'fan', 'aircon', 'elevator', 'hinge', 'fart', 'fart_long', 'fart_burst', 'fart_squeak', 'fart_hiss', 'boom', 'cicada', 'chalk', 'ding']);
  const sfxUrl = n => SYNTH_NAMES.has(norm(n)) ? 'synth:' + norm(n) : n;
  const openOverlay = {}; // overlay đang mở theo loại, để đóng bằng lệnh "off"
  const err = (line, msg) => ep.errors.push({ line, msg });
  let t = 0, camMode = 'auto', autoCount = 0, prevSpeaker = null, curSet = 'studio', lineIdx = 0;
  const firstCmd = {}; // để biết nhân vật xuất hiện bằng "enter" không

  // ---------- trạng thái nhân vật khi biên dịch ----------
  const ensureChar = (id, specIn, ln) => {
    if (ep.chars[id]) return ep.chars[id];
    const ch = ep.chars[id] = { id, spec: specIn, order: Object.keys(ep.chars).length,
      moves: [], facing: [], expr: [{ t: 0, name: 'neutral' }], clips: [], stances: [{ t: 0, name: 'idle' }], looks: [{ t: 0, target: 'auto' }],
      visible: [], speech: [], emotes: [], items: [], scales: [], lifts: [], x: null, z: 0 };
    return ch;
  };
  const getChar = (id, ln) => { const c = ep.chars[norm(id)]; if (!c) err(ln, `Chưa khai báo nhân vật "${id}" (dùng @char)`); return c; };
  const targets = (id, ln) => norm(id) === 'all' || norm(id) === 'tatca' ? Object.values(ep.chars) : [getChar(id, ln)].filter(Boolean);
  const posAt = (ch, time) => {
    let x = ch.x0, z = ch.z0;
    for (const m of ch.moves) {
      if (time >= m.t1) { x = m.x1; z = m.z1; }
      else if (time > m.t0) { const k = (time - m.t0) / (m.t1 - m.t0); x = m.x0 + (m.x1 - m.x0) * k; z = m.z0 + (m.z1 - m.z0) * k; }
    }
    return { x, z };
  };
  const visibleAt = (ch, time) => { let v = ch.startVisible; for (const k of ch.visible) if (k.t <= time) v = k.v; return v; };
  const parsePos = (toks, i, ch) => { // trả về [x, z, số token đã dùng]
    const a = toks[i]; if (a == null) return [null, null, 0];
    const tgt = ep.chars[norm(a)];
    if (tgt && tgt !== ch) { const p = posAt(tgt, t); const side = (posAt(ch, t).x ?? 0) < p.x ? -1 : 1; return [p.x + side * 1.6, p.z, 1]; }
    if (SPOTS[norm(a)] != null) return [SPOTS[norm(a)], num(toks[i + 1], null), num(toks[i + 1], null) != null ? 2 : 1];
    const x = num(a); if (x == null) return [null, null, 0];
    const z = num(toks[i + 1]); return [x, z, z != null ? 2 : 1];
  };
  const addMove = (ch, x1, z1, mode, ln) => {
    const p = posAt(ch, t); if (z1 == null) z1 = p.z;
    const dist = Math.hypot(x1 - p.x, z1 - p.z); if (dist < 0.01) return 0;
    const dur = dist / (mode === 'run' ? RUN : WALK) + 0.25;
    // cắt các chặng đang dở
    for (const m of ch.moves) if (m.t1 > t) { const q = posAt(ch, t); m.x1 = q.x; m.z1 = q.z; m.t1 = Math.max(m.t0 + 0.01, t); }
    ch.moves.push({ t0: t, t1: t + dur, x0: p.x, z0: p.z, x1, z1, mode });
    return dur;
  };
  const yawTo = (ch, tgt) => { const a = posAt(ch, t), b = posAt(tgt, t); return Math.atan2(b.x - a.x, b.z - a.z); };
  const addGesture = (ch, name, start, targetTok) => {
    const c = { name, start, dur: GESTURES[name].dur, loop: !!GESTURES[name].loop };
    if (targetTok) { const tg = ep.chars[norm(targetTok)]; if (tg) c.target = tg.id; else if (norm(targetTok) === 'camera' || norm(targetTok) === 'khangia') c.target = 'camera'; }
    ch.clips.push(c);
  };

  // ---------- xử lý lệnh chỉ đạo ----------
  const direction = (cmd, ln) => {
    const toks = tokenize(cmd); if (!toks.length) return;
    const head = norm(toks[0]);
    switch (head) {
      case 'wait': case 'cho': t += num(toks[1], 1); return;
      case 'cam': case 'camera': {
        if (norm(toks[1]) === 'auto') { camMode = 'auto'; return; }
        const ti = toks.findIndex(x => ['cut', 'smooth', 'slow'].includes(norm(x)));
        const transW = ti > 0 ? norm(toks[ti]) : null, transDur = ti > 0 ? num(toks[ti + 1]) : null;
        if (norm(toks[1]) === 'at') { // máy quay tự đặt: cam at x y z look x y z
          const li = toks.findIndex(x => norm(x) === 'look');
          const pos = [num(toks[2], 0), num(toks[3], 2), num(toks[4], 10)], look = li > 0 ? [num(toks[li + 1], 0), num(toks[li + 2], 1.6), num(toks[li + 3], 0)] : [0, 1.6, 0];
          const fi = toks.findIndex(x => norm(x) === 'fov');
          camMode = 'manual';
          ep.camera.push({ t, shot: 'custom', pos, look, fov: fi > 0 ? num(toks[fi + 1], null) : null, trans: transW || 'cut', dur: transDur ?? (transW === 'slow' ? 2.5 : transW ? 0.9 : 0) });
          return;
        }
        const shot = resolveShot(toks[1]); if (!shot) return err(ln, `Góc máy không hợp lệ: ${toks[1]}`);
        const rest = toks.slice(2); const ids = rest.filter(x => ep.chars[norm(x)]).map(x => norm(x));
        const trans = transW || (shot === 'orbit' ? 'smooth' : 'cut');
        camMode = 'manual';
        ep.camera.push({ t, shot, a: ids[0] || null, b: ids[1] || null, trans, dur: transDur ?? (trans === 'slow' ? 2.5 : 0.9) });
        return;
      }
      case 'set': case 'canh': { const s = resolveSet(toks[1]); if (!s) return err(ln, `Bối cảnh không có: ${toks[1]}`); curSet = s; ep.sets.push({ t, name: s }); ep.moods.push({ t, name: SETS[s].mood || 'day', dur: 0 });
        // đổi cảnh: mọi nhân vật rời sân khấu, hiện lại khi có lệnh at / enter / show
        for (const c of Object.values(ep.chars)) if (!c.spec.offscreen) { c.visible.push({ t, v: false }); (c.poses ||= []).push({ t, name: 'off' }); }
        return; }
      case 'mood': case 'khongkhi': { const m = resolveMood(toks[1]); if (!m) return err(ln, `Không khí không có: ${toks[1]}`); ep.moods.push({ t, name: m, dur: num(toks[2], 0) }); return; }
      case 'light': case 'den': { const st = norm(toks[2] || 'on'); if (!['on', 'off', 'flicker'].includes(st)) return err(ln, 'light <tên> on|off|flicker [giây]');
        ep.lights.push({ t, set: curSet, name: norm(toks[1]), state: st, dur: num(toks[3], st === 'flicker' ? 2 : 0) }); return; }
      case 'knock': case 'go': {
        const door = norm(toks[1]), pat = toks[2] && /^[\d+]+$/.test(toks[2]) ? toks[2] : '3';
        const style = norm(toks.find(x => ['soft', 'wood', 'nhe', 'go', 'wall', 'tuong'].includes(norm(x))) || '');
        const vol = toks.slice(3).map(x => num(x)).find(x => x != null && x <= 2) ?? 1;
        const dim = toks.some(x => norm(x) === 'dim'); // tiếng cuối nhỏ hơn ~1 dB
        const url = style === 'soft' || style === 'nhe' ? 'synth:knock_soft' : style === 'wood' || style === 'go' ? 'synth:knock_wood' : style === 'wall' || style === 'tuong' ? 'synth:knock_wall' : 'synth:knock';
        const times = knockTimes(pat);
        times.forEach((k, i) => { ep.knocks.push({ t: t + k, set: curSet, door, strength: style === 'soft' || style === 'wall' ? 0.5 : 1 });
          ep.audio.sfx.push({ t: t + k, url, vol: vol * (dim && i === times.length - 1 ? 0.89 : 1) }); });
        if (toks.some(x => norm(x) === 'wait')) t += times[times.length - 1] + 0.5;
        return;
      }
      case 'door': case 'cua': {
        const name = norm(toks[1]), kind = norm(toks[2]);
        if (kind === 'open' || kind === 'mo') ep.doors.push({ t, set: curSet, name, kind: 'open', val: num(toks[3], 1), dur: num(toks[4], 1) });
        else if (kind === 'close' || kind === 'dong') ep.doors.push({ t, set: curSet, name, kind: 'open', val: 0, dur: num(toks[3], 0.6) });
        else if (kind === 'handle' || kind === 'taynam') ep.doors.push({ t, set: curSet, name, kind: 'handle', val: 1, dur: num(toks[3], 2) });
        else if (kind === 'gap' || kind === 'khe') ep.doors.push({ t, set: curSet, name, kind: 'gap', val: norm(toks[3]) === 'off' ? 0 : num(toks[3], 1) ?? 1, dur: num(toks[4], 0.4) });
        else if (kind === 'feet' || kind === 'bongchan') ep.doors.push({ t, set: curSet, name, kind: 'feet', val: norm(toks[3]) === 'off' ? 0 : 1, dur: num(toks[4], 0.6) });
        else err(ln, 'door <tên> open|close|handle|gap|feet ...');
        return;
      }
      case 'cctv': {
        if (norm(toks[1]) === 'off') { if (openOverlay.cctv) { openOverlay.cctv.dur = t - openOverlay.cctv.t; openOverlay.cctv = null; } return; }
        if (openOverlay.cctv) openOverlay.cctv.dur = t - openOverlay.cctv.t; // bật lại (đổi giờ/nhãn) thì đóng khung cũ
        const o = { t, dur: 9999, kind: 'cctv', label: toks[2] || 'CAM 01', clock: toks[3] || '03:00:00' };
        ep.overlays.push(o); openOverlay.cctv = o; return;
      }
      case 'phone': case 'dienthoai': {
        if (norm(toks[1]) === 'off') { if (openOverlay.phone) { openOverlay.phone.dur = t - openOverlay.phone.t; openOverlay.phone = null; } return; }
        const mode = norm(toks[1]); if (!['call', 'voicemail', 'lock', 'app', 'missed', 'record', 'contact', 'bank', 'chat', 'post', 'rate', 'order'].includes(mode)) return err(ln, 'phone rate|order|call|voicemail|record|contact|lock|missed|bank|chat|post|off "chữ" "dòng phụ"');
        if (openOverlay.phone) openOverlay.phone.dur = t - openOverlay.phone.t;
        const isNum = x => /^\d+(\.\d+)?$/.test(x || ''); // "03:07" / "00:09" là chữ hiển thị, không phải thời lượng
        const d = num(toks.find((x, i) => i > 2 && isNum(x)), null);
        const o = { t, dur: d ?? 9999, kind: 'phone', mode, text: toks[2] || '', sub: toks[3] && !isNum(toks[3]) ? toks[3] : '' };
        ep.overlays.push(o); openOverlay.phone = d ? null : o; return;
      }
      case 'text': case 'chu': {
        const style = toks.find((x, i) => i > 1 && ['big', 'boom', 'card', 'note', 'title', 'to', 'nhan', 'giay', 'tieude', 'dap'].includes(norm(x))) || 'card';
        const dur = toks.slice(2).map(x => num(x)).find(x => x != null) ?? 2.5;
        ep.overlays.push({ t, dur, kind: 'text', style: { to: 'big', nhan: 'card', giay: 'note', tieude: 'title', dap: 'boom' }[norm(style)] || norm(style), text: toks[1] || '' });
        if (toks.some(x => norm(x) === 'wait')) t += dur;
        return;
      }
      case 'ambience': case 'nen': {
        if (norm(toks[1]) === 'stop' || norm(toks[1]) === 'all') { ep.audio.ambience.push({ t, name: '*', stop: true }); return; }
        const name = norm(toks[1]);
        if (norm(toks[2]) === 'stop') ep.audio.ambience.push({ t, name, stop: true, fade: num(toks[3], 0.3) });
        else ep.audio.ambience.push({ t, name, url: sfxUrl(name), vol: num(toks[2], 0.3), fade: num(toks[3], 1) });
        return;
      }
      case 'transition': case 'chuyen': { const dur = num(toks[2], 1); ep.transitions.push({ t, dur, type: norm(toks[1] || 'fade'), color: toks[3] || '#1a1411' }); t += dur / 2; return; }
      case 'title': case 'tieude': { const nums = toks.slice(1).map(x => num(x)).filter(x => x != null);
        const texts = toks.slice(1).filter(x => num(x) == null); const dur = nums[0] ?? 2.5;
        ep.titles.push({ t, dur, text: texts[0] || '', sub: texts[1] || '' }); t += dur; return; }
      case 'fx': case 'hieuung': ep.fx.push({ t, type: norm(toks[1]), dur: num(toks[2], norm(toks[1]) === 'flash' ? 0.35 : 0.8), strength: num(toks[3], 1) }); return;
      case 'gag': ep.gags.push({ t, name: norm(toks[1] || 'off') }); return;
      case 'pic': case 'hinh': { // pic <tên> [giây] [full|pop|fly] [bg=#màu] [x=0.8] [y=0.4] [scale=0.6]  (chỉ cho style 2d)
        const kv = {}; for (const x of toks.slice(2)) { const m = x.match(/^(\w+)=(.*)$/); if (m) kv[m[1]] = m[2]; }
        const dur = toks.slice(2).map(x => num(x)).find(x => x != null) ?? 1.6, w = toks.slice(2).map(norm);
        const mode = w.includes('cover') ? 'cover' : w.includes('full') ? 'full' : 'pop';
        ep.pics.push({ t, name: norm(toks[1]), dur, mode, anim: w.includes('fly') ? 'fly' : 'pop', bg: kv.bg, x: kv.x != null ? +kv.x : undefined, y: kv.y != null ? +kv.y : undefined, scale: kv.scale != null ? +kv.scale : undefined });
        if (w.includes('wait')) t += dur; return; }
      case 'board': case 'bang': ep.boards.push({ t, set: curSet, text: toks.slice(1).join(' ') }); return;
      case 'prop': case 'dovat': {
        const sub = norm(toks[1]); // `prop hide <loại>` = biến mất ngay; `prop fly <loại> [giây]` = bay lên trời xoay tròn rồi biến mất (nhà bị thổi bay)
        if (sub === 'hide' || sub === 'an' || sub === 'fly' || sub === 'bay' || sub === 'fall' || sub === 'do') {
          const typ = norm(toks[2]); const pr = [...ep.props].reverse().find(q => q.type === typ && q.until == null && q.set === curSet);
          if (!pr) { err(ln, `Không có đạo cụ "${toks[2]}" để ${sub}`); return; }
          if (sub === 'fly' || sub === 'bay') { pr.fly = { t, dur: num(toks[3], 1.4), kind: 'fly' }; pr.until = t + pr.fly.dur; } else if (sub === 'fall' || sub === 'do') { pr.fly = { t, dur: num(toks[3], 0.8), kind: 'fall' }; } else pr.until = t;
          return; }
        const at = toks.indexOf('at'); const x = num(toks[at + 1], 0), z = num(toks[at + 2], -3);
        const ri = toks.indexOf('rot'), si = toks.indexOf('scale');
        ep.props.push({ t, set: curSet, type: norm(toks[1]), x, z, rot: ri > 0 ? num(toks[ri + 1], 0) : 0, scale: si > 0 ? num(toks[si + 1], 1) : 1, text: toks.find((x, i) => i > 1 && /\s/.test(x)) }); return; }
      case 'sfx': case 'amthanh': { // sfx <tên> [âm lượng] [xN [cách nhau giây]] → lặp N lần (mỗi lần 1 biến thể khác)
        const xi = toks.findIndex(x => /^x\d+$/i.test(x)), n = xi > 0 ? parseInt(toks[xi].slice(1), 10) : 1, gap = xi > 0 ? num(toks[xi + 1], 0.25) : 0;
        for (let k = 0; k < n; k++) ep.audio.sfx.push({ t: t + k * gap, url: sfxUrl(toks[1]), vol: num(toks[2], 1) }); return; }
      case 'music': case 'nhac': ep.audio.music.push(norm(toks[1]) === 'stop' ? { t, stop: true } : { t, url: toks[1], vol: num(toks[2], 0.25) }); return;
    }
    // lệnh cho nhân vật
    const list = targets(toks[0], ln); if (!list.length) return;
    const verb = norm(toks[1] || '');
    let block = 0;
    for (const ch of list) {
      if (!(ch.id in firstCmd)) firstCmd[ch.id] = verb;
      switch (verb) {
        case 'walk': case 'di': case 'run': case 'chay': {
          const i = toks[2] && ['to', 'den', 'toi'].includes(norm(toks[2])) ? 3 : 2;
          const [x, z] = parsePos(toks, i, ch); if (x == null) { err(ln, 'Thiếu vị trí đích'); break; }
          block = Math.max(block, addMove(ch, x, z, verb === 'run' || verb === 'chay' ? 'run' : 'walk', ln)); break; }
        case 'enter': case 'vao': {
          const side = ['right', 'phai'].includes(norm(toks[2])) ? 1 : -1;
          const ti = toks.findIndex((x, i) => i > 2 && ['to', 'den'].includes(norm(x)));
          let [x, z] = ti > 0 ? parsePos(toks, ti + 1, ch) : [ch.homeX, 0];
          ch.moves.push({ t0: t - 0.0001, t1: t, x0: side * 9, z0: z ?? 0, x1: side * 9, z1: z ?? 0, mode: 'walk' });
          ch.visible.push({ t, v: true });
          block = Math.max(block, addMove(ch, x, z, 'walk', ln)); break; }
        case 'exit': case 'ra': {
          const side = ['right', 'phai'].includes(norm(toks[2])) ? 1 : ['left', 'trai'].includes(norm(toks[2])) ? -1 : (posAt(ch, t).x >= 0 ? 1 : -1);
          const d = addMove(ch, side * 9.5, null, 'walk', ln); ch.visible.push({ t: t + d, v: false }); block = Math.max(block, d); break; }
        case 'at': case 'o': { const [x, z] = parsePos(toks, 2, ch); if (x == null) { err(ln, 'Thiếu vị trí'); break; }
          if (t === 0 && !ch.moves.length) { ch.x0 = x; ch.z0 = z ?? 0; } else {
            for (const m of ch.moves) if (m.t1 > t) { const q = posAt(ch, t); m.x1 = q.x; m.z1 = q.z; m.t1 = Math.max(m.t0 + 0.01, t - 0.001); } // dừng chặng đi dở
            ch.moves.push({ t0: t - 0.0001, t1: t, x0: x, z0: z ?? 0, x1: x, z1: z ?? 0, mode: 'teleport' }); }
          if (!ch.spec.offscreen) ch.visible.push({ t, v: true }); break; }
        case 'turn': case 'quay': {
          const a = norm(toks[2]); let yaw = null;
          if (ep.chars[a]) yaw = yawTo(ch, ep.chars[a]);
          else if (['left', 'trai'].includes(a)) yaw = -Math.PI / 2; else if (['right', 'phai'].includes(a)) yaw = Math.PI / 2;
          else if (['back', 'sau'].includes(a)) yaw = Math.PI; else if (['front', 'camera', 'truoc'].includes(a)) yaw = 0;
          else if (a === 'auto') yaw = null; else if (num(a) != null) yaw = num(a) * Math.PI / 180;
          ch.facing.push({ t, yaw }); break; }
        case 'look': case 'nhin': { const a = norm(toks[2] || 'auto'); ch.looks.push({ t, target: ep.chars[a] ? a : ['camera', 'khangia'].includes(a) ? 'camera' : a }); break; }
        case 'ex': case 'expr': case 'bieucam': { const e = resolveExpr(toks[2]); if (!e) err(ln, `Biểu cảm không có: ${toks[2]}`); else ch.expr.push({ t, name: e }); break; }
        case 'emote': case 'icon': ch.emotes.push({ t, type: norm(toks[2] || '!'), dur: num(toks[3], 1.6) }); break;
        case 'hide': case 'an': ch.visible.push({ t, v: false }); (ch.poses ||= []).push({ t, name: 'off' }); break;
        case 'show': case 'hien': if (!ch.spec.offscreen) ch.visible.push({ t, v: true }); break;
        case 'phone': case 'torch': case 'denpin': ch.items.push({ t, kind: verb === 'phone' ? 'phone' : 'torch', on: norm(toks[2] || 'on') !== 'off' }); break;
        case 'stop': case 'dung': ch.clips.push({ name: '__stop', start: t, dur: 0 }); break;
        case 'hold': case 'cam': (ch.holds ||= []).push({ t, item: ['off', 'tat', 'none'].includes(norm(toks[2] || 'off')) ? null : norm(toks[2]), hand: norm(toks[3] || 'b') === 'a' ? 'a' : 'b' }); break;
        case 'hit': case 'danh': { const a = toks[2] ? norm(toks[2]) : ''; const dir = ['left', 'trai'].includes(a) ? -1 : ['right', 'phai'].includes(a) ? 1 : (ep.chars[a] ? Math.sign(posAt(ch, t).x - posAt(ep.chars[a], t).x) || 1 : 1);
          (ch.beats ||= []).push({ t, kind: 'hit', dir }); break; }
        case 'pose': case 'dang': (ch.poses ||= []).push({ t, name: norm(toks[2] || 'off') }); break;
        case 'heal': case 'lanh': (ch.beats ||= []).push({ t, kind: 'heal' }); break;
        case 'scale': case 'phongto': ch.scales.push({ t, v: num(toks[2], 1), dur: num(toks[3], 0) }); break;
        case 'lift': case 'nang': ch.lifts.push({ t, v: num(toks[2], 0), dur: num(toks[3], 0) }); break;
        default: {
          const e = resolveExpr(toks[1]); if (e) { ch.expr.push({ t, name: e }); break; }
          const a = resolveAction(toks[1]);
          if (a?.kind === 'stance') { ch.stances.push({ t, name: a.name }); break; }
          if (a?.kind === 'gesture') { addGesture(ch, a.name, t, toks[2]); if (toks.slice(2).some(x => norm(x) === 'wait')) block = Math.max(block, GESTURES[a.name].dur); break; }
          err(ln, `Không hiểu lệnh: ${cmd}`);
        }
      }
    }
    if (toks.some(x => norm(x) === 'wait') && verb !== 'wait') t += block;
  };

  // ---------- lệnh hẹn giờ theo chữ trong câu ----------
  const cues = [];
  const flushCues = (start, dur, text) => {
    if (!cues.length) return;
    const plain = text.replace(/\*/g, '').toLowerCase(), save = t;
    const list = cues.splice(0).map(c => {
      let f = c.pct ?? 0;
      if (c.phrase) { const i = plain.indexOf(c.phrase.toLowerCase()); if (i < 0) err(c.ln, `Không thấy cụm "${c.phrase}" trong câu kế tiếp`); else f = i / Math.max(1, plain.length); }
      return { ...c, at: c.sec != null ? start + c.sec : start + f * dur };
    }).sort((a, b) => a.at - b.at);
    for (const c of list) { t = c.at; for (const part of c.cmd.split(';')) if (part.trim()) direction(part.trim(), c.ln); }
    t = save;
  };

  // ---------- câu thoại ----------
  const dialogue = (id, paren, text, ln) => {
    if (['narrator', 'dan', 'nguoidan', 'loidan'].includes(norm(id))) { // lời dẫn: chỉ phụ đề + giọng, không có nhân vật
      lineIdx++; const v = voices[lineIdx], dur = v?.duration ?? estimateDuration(text, ep.meta.rate);
      if (v?.url) ep.audio.voices.push({ t, url: v.url, lineIdx });
      flushCues(t, dur, text);
      ep.lines.push({ idx: lineIdx, char: null, name: 'Người dẫn', text, start: t, dur, src: ln, hasVoice: !!v });
      t += dur + ep.meta.gap; return;
    }
    const ch = getChar(id, ln); if (!ch) return;
    lineIdx++;
    const v = voices[lineIdx];
    const dur = v?.duration ?? estimateDuration(text, ep.meta.rate);
    const start = t;
    const toks = (paren || '').split(/[,\s]+/).filter(Boolean);
    let shotOverride = null, lookTo = null, loud = 0, exprName = null, noCam = false;
    for (let i = 0; i < toks.length; i++) {
      const tk = toks[i], n = norm(tk);
      if (['to', 'look', 'nhin', 'voi'].includes(n) && toks[i + 1]) { lookTo = norm(toks[++i]); continue; }
      if (['shout', 'het'].includes(n)) { loud = 1; continue; }
      if (['whisper', 'thamthi'].includes(n)) { loud = -1; continue; }
      if (n === 'nocam') { noCam = true; continue; }
      if (/^(tong|toc)[+-]?[\d.]+$/.test(n)) continue; // chỉnh giọng từng câu (tools/tong-cau.py): tong+4 = lên 4 nửa cung, toc1.15 = nhanh 15%
      const sh = resolveShot(tk); if (sh && !GESTURES[n]) { shotOverride = sh; continue; }
      const e = resolveExpr(tk); if (e) { ch.expr.push({ t: start, name: e }); exprName = e; continue; }
      const a = resolveAction(tk);
      if (a?.kind === 'stance') { ch.stances.push({ t: start, name: a.name }); continue; }
      if (a?.kind === 'gesture') { const nx = toks[i + 1]; const isT = nx && (ep.chars[norm(nx)] || ['camera', 'khangia'].includes(norm(nx))); addGesture(ch, a.name, start, isT ? nx : null); if (isT) i++; continue; }
      err(ln, `Không hiểu "${tk}" trong ngoặc`);
    }
    if (lookTo) { ch.looks.push({ t: start, target: ['khangia'].includes(lookTo) ? 'camera' : lookTo }); ch.looks.push({ t: start + dur, target: 'auto' }); }
    ch.speech.push({ start, dur, text, lineIdx, loud, voice: v?.url || null });
    flushCues(start, dur, text);
    if (v?.url) ep.audio.voices.push({ t: start, url: v.url, lineIdx, fx: ch.spec.voiceFx || null });
    ep.lines.push({ idx: lineIdx, char: ch.id, name: ch.spec.name, text, start, dur, src: ln, hasVoice: !!v });

    // máy quay tự động
    if (camMode === 'auto' && !noCam && !ch.spec.offscreen) {
      const vis = Object.values(ep.chars).filter(c => visibleAt(c, start));
      let shot = shotOverride, a = ch.id, b = null, trans = 'cut';
      if (!shot) {
        if (vis.length <= 1) shot = autoCount % 5 === 0 ? 'wide' : autoCount % 2 ? 'close' : 'medium';
        else if (autoCount % 6 === 0) { shot = 'wide'; a = null; }
        else if (ch.id !== prevSpeaker) {
          const other = (prevSpeaker && ep.chars[prevSpeaker] && visibleAt(ep.chars[prevSpeaker], start)) ? prevSpeaker : vis.find(c => c !== ch)?.id;
          if (STRONG.has(exprName)) shot = 'close';
          else if (autoCount % 3 === 1 && other) { shot = 'ots'; a = other; b = ch.id; }
          else if (autoCount % 4 === 2 && other) { shot = 'two'; a = ch.id; b = other; }
          else shot = 'medium';
        } else { shot = 'close'; trans = 'smooth'; }
      }
      const last = ep.camera[ep.camera.length - 1];
      if (!last || last.shot !== shot || last.a !== a || last.b !== b) ep.camera.push({ t: start, shot, a, b, trans, dur: trans === 'smooth' ? 1.2 : 0 });
      autoCount++;
    }
    prevSpeaker = ch.id;
    t = start + dur + ep.meta.gap;
  };

  // ---------- đọc từng dòng ----------
  const rows = src.replace(/\r/g, '').split('\n');
  // lượt 1: thiết lập & nhân vật
  rows.forEach((raw, i) => {
    const line = raw.trim(), ln = i + 1;
    if (!line.startsWith('@')) return;
    const [k, ...rest] = tokenize(line.slice(1)); const key = norm(k);
    if (key === 'char' || key === 'nhanvat') {
      const id = norm(rest[0]); if (!id) return err(ln, 'Thiếu mã nhân vật');
      const opts = {}; for (const kv of rest.slice(1)) { const m = kv.match(/^([\w]+)=(.*)$/); if (m) opts[m[1]] = m[2]; }
      const base = opts.preset ? PRESETS[norm(opts.preset)] : PRESETS[id] || {};
      if (opts.preset && !PRESETS[norm(opts.preset)]) err(ln, `Không có preset "${opts.preset}"`);
      const spec = { ...base }; delete opts.preset;
      for (const [kk, vv] of Object.entries(opts)) spec[kk] = vv === 'none' ? null : vv === 'false' ? false : vv === 'true' ? true : num(vv) != null && !vv.startsWith('#') ? num(vv) : vv;
      if (!spec.name) spec.name = rest[0];
      ensureChar(id, spec, ln);
    } else if (key === 'title') ep.meta.title = rest.join(' ');
    else if (key === 'format') ep.meta.format = rest[0] === '9:16' || norm(rest[0]) === 'doc' ? '9:16' : '16:9';
    else if (key === 'fps') ep.meta.fps = num(rest[0], 30);
    else if (key === 'captions' || key === 'phude') { ep.meta.captions = norm(rest[0] || 'shorts'); ep.meta.names = rest.some(x => norm(x) === 'names'); }
    else if (key === 'gap') ep.meta.gap = num(rest[0], 0.35);
    else if (key === 'rate') ep.meta.rate = num(rest[0], 3.4);
    else if (key === 'set') { const s = resolveSet(rest[0]); if (s) { ep.sets[0].name = s; curSet = s; } }
    else if (key === 'music') ep.audio.music.push({ t: 0, url: rest[0], vol: num(rest[1], 0.25) });
    else if (key === 'cam') { if (norm(rest[0]) !== 'auto') camMode = 'manual'; }
    else if (key === 'mood') ep.meta.mood = resolveMood(rest[0]);
    else if (key === 'outline') ep.meta.outline = num(rest[0], 1);
    else if (key === 'style') ep.meta.style = norm(rest[0] || '3d');
    else if (key === 'body' || key === 'dangnguoi') ep.meta.body = ['off', 'tat'].includes(norm(rest[0] || '')) ? 0 : num(rest[0], 1);
    else err(ln, `Thiết lập không rõ: @${k}`);
  });
  // vị trí mặc định: dàn đều
  const all = Object.values(ep.chars), onstage = all.filter(c => !c.spec.offscreen);
  all.forEach(c => { const i = Math.max(0, onstage.indexOf(c)); c.homeX = (i - (onstage.length - 1) / 2) * 2.4; c.x0 = c.homeX; c.z0 = 0; });
  // đoán nhân vật nào xuất hiện bằng "enter" (ẩn lúc đầu)
  rows.forEach(raw => {
    const l = raw.trim();
    if (l.startsWith('>')) { for (const part of l.slice(1).split(';')) { const tk = tokenize(part); const c = ep.chars[norm(tk[0])]; if (c && !(c.id in firstCmd)) firstCmd[c.id] = norm(tk[1] || ''); } return; }
    const m = l.match(/^([\p{L}\w]+)\s*(\([^)]*\))?\s*:/u);
    if (m && !l.startsWith('@') && !l.startsWith('//')) { const c = ep.chars[norm(m[1])]; if (c && !(c.id in firstCmd)) firstCmd[c.id] = 'say'; }
  });
  all.forEach(c => { c.startVisible = !['enter', 'vao'].includes(firstCmd[c.id]) && !c.spec.offscreen; });
  for (const k in firstCmd) delete firstCmd[k];
  curSet = ep.sets[0].name;
  ep.moods.unshift({ t: 0, name: ep.meta.mood || SETS[curSet].mood || 'day', dur: 0 });

  // lượt 2: diễn biến
  rows.forEach((raw, i) => {
    const line = raw.trim(), ln = i + 1;
    if (!line || line.startsWith('//') || line.startsWith('@')) return;
    if (line.startsWith('#')) { ep.chapters.push({ t, title: line.replace(/^#+\s*/, '') }); return; }
    if (line.startsWith('>')) {
      // > @"cụm chữ" lệnh ; lệnh   → chạy đúng lúc câu thoại KẾ TIẾP đọc tới cụm chữ đó (cũng nhận @40% hoặc @+1.2 giây)
      const cue = line.slice(1).trim().match(/^@(?:"([^"]+)"|“([^”]+)”|([\d.]+)%|\+([\d.]+))\s*(.*)$/);
      if (cue) { cues.push({ phrase: cue[1] || cue[2], pct: cue[3] != null ? +cue[3] / 100 : null, sec: cue[4] != null ? +cue[4] : null, cmd: cue[5], ln }); return; }
      for (const part of line.slice(1).split(';')) direction(part.trim(), ln); return; }
    const m = line.match(/^([\p{L}\w]+)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/u);
    if (m) return dialogue(m[1], m[2], m[3].trim(), ln);
    err(ln, `Không hiểu dòng: ${line.slice(0, 60)}`);
  });

  // hậu xử lý
  ep.duration = Math.max(t + 0.8, 1);
  for (const ch of all) {
    ch.clips.sort((a, b) => a.start - b.start);
    // động tác lặp (dance, think...) kéo dài đến động tác kế tiếp / lệnh stop / hết phim
    ch.clips.forEach((c, i) => { if (c.loop) { const nx = ch.clips.slice(i + 1).find(n => n.start > c.start); c.dur = (nx ? nx.start : ep.duration) - c.start; } });
    ch.clips = ch.clips.filter(c => c.name !== '__stop');
    for (const k of ['expr', 'stances', 'looks', 'facing', 'visible', 'items', 'emotes', 'scales', 'lifts', 'holds', 'beats', 'poses']) ch[k]?.sort((a, b) => a.t - b.t);
    ch.moves.sort((a, b) => a.t0 - b.t0);
    let dist = 0; for (const m of ch.moves) { m.d0 = dist; dist += Math.hypot(m.x1 - m.x0, m.z1 - m.z0) * (m.mode === 'teleport' ? 0 : 1); m.d1 = dist; }
  }
  if (!ep.camera.length || ep.camera[0].t > 0) ep.camera.unshift({ t: 0, shot: 'wide', a: null, b: null, trans: 'cut', dur: 0 });
  ep.camera.sort((a, b) => a.t - b.t);
  for (const k of ['moods', 'lights', 'doors', 'knocks', 'overlays', 'gags', 'fx', 'boards', 'transitions', 'titles', 'pics']) ep[k]?.sort((a, b) => a.t - b.t);
  ep.audio.ambience.sort((a, b) => a.t - b.t);
  for (const o of ep.overlays) o.dur = Math.min(o.dur, ep.duration - o.t);
  for (const ch of all) ch.items.sort((a, b) => a.t - b.t);
  return ep;
}

export const ALL_EXPRESSIONS = Object.keys(EXPRESSIONS);
