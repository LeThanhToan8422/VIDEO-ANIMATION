// Kiểm tra lỗi biên dịch một kịch bản: node tools/kiem-kich-ban.mjs <tập>   → số câu, ước lượng phút, danh sách lỗi (phải rỗng).
// Lỗi hay gặp: "Không thấy cụm \"…\" trong câu kế tiếp" = cue `> @"chữ" lệnh` đặt TRƯỚC câu thoại nhưng chữ không có trong câu đó (sau khi sửa lời nhớ sửa cue).
import fs from 'fs'; import path from 'path'; import { fileURLToPath, pathToFileURL } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), ep = process.argv[2];
if (!ep) { console.error('Dùng: node tools/kiem-kich-ban.mjs <tập>'); process.exit(1); }
const { compile } = await import(pathToFileURL(path.join(ROOT, 'src/engine/screenplay.js')).href);
const c = compile(fs.readFileSync(path.join(ROOT, 'episodes', ep, 'script.txt'), 'utf8'));
const g = c.lines.filter(l => l.char === 'giongke' || !l.char).length;
console.log(`${ep}: ${c.lines.length} câu · người dẫn ${g} (${Math.round(g / c.lines.length * 100)}%) · ước ${(c.duration / 60).toFixed(1)} phút (trước khi có giọng thật) · lỗi: ${JSON.stringify(c.errors.slice(0, 25))}`);
