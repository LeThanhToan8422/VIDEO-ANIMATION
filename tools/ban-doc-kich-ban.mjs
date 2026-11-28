// Tạo bản đọc chỉ có lời thoại để người dùng đọc/chấm: node tools/ban-doc-kich-ban.mjs <tập1> [<tập2> ...]  → BAN-DOC-KICH-BAN.md
import fs from 'fs';
const eps = process.argv.slice(2); if (!eps.length) { console.error('Dùng: node tools/ban-doc-kich-ban.mjs tap-1 tap-2 ...'); process.exit(1); }
const names = { giongke: 'GIỌNG KỂ', soi: 'Sói', heoca: 'Heo Cả', heohai: 'Heo Hai', heout: 'Heo Út', khando: 'Khăn Đỏ', lolem: 'Lọ Lem', ba: 'Bà ngoại', tho: 'Thỏ', rua: 'Rùa' };
let out = '# BẢN ĐỌC KỊCH BẢN (chỉ lời thoại)\n\nChữ *nghiêng* = nhấn giọng. `(ngoài khung)` = giọng từ ngoài hình. Hình/âm/hiệu ứng đã bỏ.\n';
for (const ep of eps) {
  const title = (fs.readFileSync(`episodes/${ep}/script.txt`, 'utf8').match(/^@title (.+)$/m) || [, ep])[1]; let n = 0;
  out += `\n---\n\n## ${title}\n`;
  for (const raw of fs.readFileSync(`episodes/${ep}/script.txt`, 'utf8').split('\n')) {
    const l = raw.trim(), sc = l.match(/^\/\/ =+ (.+?) =+$/); if (sc) { out += `\n### ${sc[1]}\n\n`; continue; }
    const m = l.match(/^([a-z0-9]+) \(([^)]*)\): (.+)$/); if (!m) continue; n++;
    out += `- **${names[m[1]] || m[1]}**${/nocam/.test(m[2]) ? ' (ngoài khung)' : ''}: ${m[3]}\n`;
  }
  out += `\n*(${n} câu thoại)*\n`;
}
fs.writeFileSync('BAN-DOC-KICH-BAN.md', out); console.log('đã ghi BAN-DOC-KICH-BAN.md');
