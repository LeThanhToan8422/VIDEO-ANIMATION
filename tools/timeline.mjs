// In timecode thật của từng shot (dòng chú thích "// Sxx · mô tả") theo độ dài file giọng trong voice/.
//   node tools/timeline.mjs <tên-tập> [--json file.json]
// Thời điểm bắt đầu shot = thời lượng của phần kịch bản đứng trước dòng chú thích đó.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const ep = process.argv[2];
if (!ep) { console.error('Cách dùng: node tools/timeline.mjs <tên-tập> [--json file]'); process.exit(1); }
const { compile } = await import(pathToFileURL(path.join(ROOT, 'src/engine/screenplay.js')).href);
const dir = path.join(ROOT, 'episodes', ep);
const src = fs.readFileSync(path.join(dir, 'script.txt'), 'utf8');

// độ dài file giọng: wav đọc header; mp3 của Edge là CBR 48 kbps → bytes / 6000
const voices = {};
const vdir = path.join(dir, 'voice');
if (fs.existsSync(vdir)) for (const f of fs.readdirSync(vdir)) {
  const idx = parseInt(f, 10); if (!idx) continue;
  const p = path.join(vdir, f), b = fs.readFileSync(p);
  let duration = null;
  if (f.endsWith('.wav')) { const rate = b.readUInt32LE(28); let o = 12; while (o < b.length - 8) { const id = b.toString('ascii', o, o + 4), sz = b.readUInt32LE(o + 4); if (id === 'data') { duration = sz / rate; break; } o += 8 + sz; } }
  else if (f.endsWith('.mp3')) duration = b.length / 6000;
  if (duration) voices[idx] = { url: f, duration };
}
const fmt = t => `${String(Math.floor(t / 60)).padStart(2, '0')}:${(t % 60).toFixed(1).padStart(4, '0')}`;
const lines = src.split(/\r?\n/), shots = [];
lines.forEach((l, i) => { const m = l.match(/^\/\/\s*(S\d+\w?)\s*·\s*(.*)$/); if (m) shots.push({ id: m[1], desc: m[2], line: i }); });
const total = compile(src, { voices }).duration;
for (const s of shots) s.t = compile(lines.slice(0, s.line).join('\n'), { voices }).duration;
shots.forEach((s, i) => { s.end = i + 1 < shots.length ? shots[i + 1].t : total; s.dur = s.end - s.t; });
for (const s of shots) console.log(`${s.id.padEnd(5)} ${fmt(s.t)}–${fmt(s.end)}  (${s.dur.toFixed(1)}s)  ${s.desc.slice(0, 70)}`);
console.log(`Tổng: ${fmt(total)} · ${Object.keys(voices).length} file giọng`);
const j = process.argv.indexOf('--json'); if (j > 0) fs.writeFileSync(process.argv[j + 1], JSON.stringify({ total, shots }, null, 1));
