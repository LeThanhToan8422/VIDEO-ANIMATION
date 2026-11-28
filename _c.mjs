import fs from 'fs';
const ep = process.argv[2];
const m = await import('./src/engine/screenplay.js');
const c = m.compile(fs.readFileSync(`episodes/${ep}/script.txt`,'utf8'));
console.log(ep, c.lines.length,'câu',(c.duration/60).toFixed(1)+' phút ước lượng', JSON.stringify(c.errors.slice(0,25)));
