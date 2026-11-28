// So khớp kịch bản với tranh đã có: node tools/kiem-tai-nguyen.mjs <tập>
// Liệt kê những gì kịch bản GỌI (phông theo @set, cover/pic, pose, biểu cảm) nhưng episodes/<tập>/tranh/tranh.json hoặc file ảnh chưa có.
// Dùng sau mỗi lần sửa kịch bản để biết cần tạo/tạo lại ảnh nào (nội dung đổi → khung gag/tư thế đổi theo).
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), ep = process.argv[2];
if (!ep) { console.error('Dùng: node tools/kiem-tai-nguyen.mjs <tập>'); process.exit(1); }
const { compile } = await import(pathToFileURL(path.join(ROOT, 'src/engine/screenplay.js')).href);
const c = compile(fs.readFileSync(path.join(ROOT, 'episodes', ep, 'script.txt'), 'utf8'));
const dir = path.join(ROOT, 'episodes', ep, 'tranh'), cfgF = path.join(dir, 'tranh.json');
const cfg = fs.existsSync(cfgF) ? JSON.parse(fs.readFileSync(cfgF, 'utf8')) : { bgs: {}, covers: {}, pics: {}, chars: {} };
const has = f => f && fs.existsSync(path.join(dir, f));
const miss = [], ok = [];
const chk = (kind, name, file) => (has(file) ? ok : miss).push(`${kind}: ${name}${file ? ' → ' + file : ' (chưa khai báo trong tranh.json)'}`);
for (const s of new Set(c.sets.map(x => x.name))) chk('phông', s, cfg.bgs?.[s]);
const covers = new Set(), pops = new Set();
for (const p of c.pics) (p.mode === 'cover' ? covers : pops).add(p.name);
for (const n of covers) { const c = cfg.covers?.[n]; if (c && typeof c === 'object') { for (const f of (c.frames || [c.file])) chk('cover', n, f); } else chk('cover', n, c); }
for (const n of pops) chk('hình chèn', n, cfg.pics?.[n]);
for (const [id, ch] of Object.entries(c.chars)) {
  if (ch.spec.offscreen) continue;
  const cc = cfg.chars?.[id]; if (!cc) { miss.push(`nhân vật: ${id} (chưa khai báo trong tranh.json)`); continue; }
  for (const k of [...new Set((ch.poses || []).map(p => p.name))].filter(n => n !== 'off')) chk(`pose ${id}`, k, cc.poses?.[k]);
  const ex = new Set(ch.expr.map(e => e.name)); const un = [...ex].filter(n => !(cc.map && cc.map[n]) && n !== 'neutral');
  if (un.length) ok.push(`(lưu ý) ${id}: biểu cảm chưa ánh xạ riêng, dùng ảnh mặc định: ${un.join(', ')}`);
}
console.log(`== ${ep}: THIẾU ${miss.filter(m => !m.startsWith('(lưu ý)')).length} ==`); for (const m of miss) console.log('  ✘ ' + m);
console.log(`== ĐÃ CÓ ${ok.filter(m => !m.startsWith('(lưu ý)')).length} ==`); for (const m of ok) console.log('  ✔ ' + m);
