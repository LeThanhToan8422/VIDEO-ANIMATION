// Rà soát góc máy của một tập: phát hiện máy quay nằm TRONG / quá sát nhân vật, hoặc có nhân vật CHẮN giữa máy quay và người được quay.
// Chỉ kiểm tra góc máy tự đặt (cam at ...). Dùng thời lượng thật của file giọng như tools/timeline.mjs.
//   node tools/kiem-camera.mjs <tên-tập>
// Mô hình va chạm theo nhân vật build=bold: đầu cầu tâm cao ~2.1 bán kính ~0.75 (gồm tóc/mũ), thân trụ bán kính ~0.6 cao 0..1.6.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const epName = process.argv[2];
if (!epName) { console.error('Cách dùng: node tools/kiem-camera.mjs <tên-tập>'); process.exit(1); }
const { compile } = await import(pathToFileURL(path.join(ROOT, 'src/engine/screenplay.js')).href);
const dir = path.join(ROOT, 'episodes', epName);
const src = fs.readFileSync(path.join(dir, 'script.txt'), 'utf8');
const voices = {}, vdir = path.join(dir, 'voice');
if (fs.existsSync(vdir)) for (const f of fs.readdirSync(vdir)) {
  const idx = parseInt(f, 10); if (!idx || !f.endsWith('.wav')) continue;
  const b = fs.readFileSync(path.join(vdir, f)), rate = b.readUInt32LE(28); let o = 12;
  while (o < b.length - 8) { const id = b.toString('ascii', o, o + 4), sz = b.readUInt32LE(o + 4); if (id === 'data') { voices[idx] = { url: f, duration: sz / rate }; break; } o += 8 + sz; }
}
const ep = compile(src, { voices });
const fmt = t => `${String(Math.floor(t / 60)).padStart(2, '0')}:${(t % 60).toFixed(1).padStart(4, '0')}`;

const visibleAt = (ch, t) => { let v = ch.startVisible ?? true; for (const k of ch.visible) if (k.t <= t) v = k.v; return v && !ch.spec.offscreen; };
function posAt(ch, t) {
  let x = ch.x ?? ch.x0 ?? 0, z = ch.z ?? ch.z0 ?? 0;
  for (const m of ch.moves) {
    if (m.t0 > t) break;
    if (t >= m.t1) { x = m.x1; z = m.z1; } else { const k = (t - m.t0) / Math.max(1e-6, m.t1 - m.t0); x = m.x0 + (m.x1 - m.x0) * k; z = m.z0 + (m.z1 - m.z0) * k; }
  }
  return { x, z };
}
const HEAD_Y = 2.1, HEAD_R = 0.75, BODY_R = 0.6, BODY_H = 1.6, HAT_R = 1.0; // HAT_R: vành mũ rộng (cao bồi, hải tặc) & đồ cầm tay quanh đầu
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = a => Math.sqrt(dot(a, a));
function segPointDist(A, B, P) { const d = sub(B, A), t = Math.max(0, Math.min(1, dot(sub(P, A), d) / dot(d, d))); return { dist: len(sub(P, [A[0] + d[0] * t, A[1] + d[1] * t, A[2] + d[2] * t])), t }; }

const lineAt = t => ep.lines.filter(l => l.t <= t + 0.01).pop();
const cams = ep.camera.filter(c => c.shot === 'custom');
let issues = 0;
for (let i = 0; i < cams.length; i++) {
  const c = cams[i], end = Math.min(cams[i + 1]?.t ?? ep.duration, ep.duration);
  const found = new Map();
  for (let t = c.t + 0.05; t < end; t += 0.5) {
    const chars = Object.values(ep.chars).filter(ch => visibleAt(ch, t)).map(ch => ({ id: ch.id, ...posAt(ch, t) }));
    const look = c.look, C = c.pos;
    // người được quay: đầu gần điểm nhìn nhất
    let target = null, best = 1.4;
    for (const ch of chars) { const d = len(sub([ch.x, HEAD_Y, ch.z], look)); if (d < best) { best = d; target = ch.id; } }
    for (const ch of chars) {
      const head = [ch.x, HEAD_Y, ch.z], horiz = Math.hypot(C[0] - ch.x, C[2] - ch.z);
      if (len(sub(C, head)) < HAT_R + 0.45 || (horiz < BODY_R + 0.2 && C[1] < BODY_H + 0.2)) found.set(ch.id, 'máy quay nằm trong/sát ' + ch.id);
      else if (ch.id !== target) {
        const h = segPointDist(C, look, head), bd = segPointDist(C, look, [ch.x, Math.min(BODY_H, Math.max(0, C[1])), ch.z]);
        if ((h.dist < HAT_R && h.t > 0.05 && h.t < 0.97) || (bd.dist < BODY_R && bd.t > 0.05 && bd.t < 0.97 && C[1] < BODY_H + 0.6))
          if (!found.has(ch.id)) found.set(ch.id, `${ch.id} chắn tầm nhìn${target ? ' tới ' + target : ''}`);
      }
    }
  }
  if (found.size) { issues++; const l = lineAt(c.t + 0.3); console.log(`${fmt(c.t)}  cam at ${c.pos.join(' ')} look ${c.look.join(' ')}  →  ${[...found.values()].join('; ')}\n          câu: ${l ? l.char + ': ' + (l.text || '').slice(0, 60) : '-'}`); }
}
console.log(`\n${cams.length} góc máy tự đặt, ${issues} góc có vấn đề.`);

// nhân vật đi xuyên qua nhau: trong lúc di chuyển, khoảng cách tới người khác (đang hiện) < 0.9
let walks = 0;
for (const ch of Object.values(ep.chars)) for (const m of ch.moves) {
  if (m.mode === 'teleport' || m.t1 - m.t0 < 0.05) continue;
  const hit = new Set();
  for (let t = m.t0; t <= m.t1; t += 0.1) {
    if (!visibleAt(ch, t)) continue;
    const p = posAt(ch, t);
    for (const o of Object.values(ep.chars)) if (o !== ch && visibleAt(o, t)) { const q = posAt(o, t); if (Math.hypot(p.x - q.x, p.z - q.z) < 0.9) hit.add(o.id); }
  }
  if (hit.size) { walks++; console.log(`${fmt(m.t0)}  ${ch.id} đi (${m.x0.toFixed(1)},${m.z0.toFixed(1)}) → (${m.x1.toFixed(1)},${m.z1.toFixed(1)}) xuyên qua: ${[...hit].join(', ')}`); }
}
console.log(`${walks} chặng đi xuyên người.`);
