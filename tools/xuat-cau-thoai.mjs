// Xuất danh sách câu thoại của một tập (kèm nhân vật, biểu cảm, thì thầm/hét) ra JSON cho tools/tao-giong.py
//   node tools/xuat-cau-thoai.mjs <tên-tập> <file-ra.json>
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [ep, out] = process.argv.slice(2);
if (!ep || !out) { console.error('Cách dùng: node tools/xuat-cau-thoai.mjs <tên-tập> <file-ra.json>'); process.exit(1); }
const { compile } = await import(pathToFileURL(path.join(ROOT, 'src/engine/screenplay.js')).href);
const C = compile(fs.readFileSync(path.join(ROOT, 'episodes', ep, 'script.txt'), 'utf8'), {});
const lines = C.lines.map(l => {
  const ch = l.char ? C.chars[l.char] : null;
  const sp = ch?.speech.find(s => s.lineIdx === l.idx);
  let expr = null; if (ch) for (const e of ch.expr) if (e.t <= l.start + 1e-6) expr = e.name;
  return { idx: l.idx, char: l.char || 'dan', text: l.text, expr, loud: sp?.loud || 0 };
});
fs.writeFileSync(out, JSON.stringify(lines, null, 1));
console.log(`${lines.length} câu`);
