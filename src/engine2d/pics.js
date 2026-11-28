// Hình minh hoạ chèn (vẽ tay bằng canvas). Không gian vẽ: 1000 x 700, gốc ở giữa. Mỗi hình có `age` (giây) để diễn.
import { INK, LW } from './puppet.js';
const TAU = Math.PI * 2;
function fs(g, fill, w = 9) { if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); }
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
const txt = (g, s, x, y, size, col = '#fff', stroke = INK) => { g.font = `900 ${size}px "Arial Black",Impact,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size * 0.2; g.strokeStyle = stroke; g.strokeText(s, x, y); g.fillStyle = col; g.fillText(s, x, y); };

function houseBig(g, kind) {
  const col = { rom: ['#f4d35e', '#d9a441'], go: ['#b97a45', '#6d3f20'], gach: ['#d9553f', '#7a2a1f'] }[kind];
  rr(g, -230, -90, 460, 300, 14); fs(g, col[0], 10);
  g.save(); rr(g, -230, -90, 460, 300, 14); g.clip(); g.strokeStyle = 'rgba(60,30,10,.45)'; g.lineWidth = 6;
  if (kind === 'gach') for (let y = -80; y < 210; y += 40) { g.beginPath(); g.moveTo(-230, y); g.lineTo(230, y); g.stroke(); for (let x = -230 + ((y / 40 | 0) & 1) * 40; x < 230; x += 80) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 40); g.stroke(); } }
  else for (let x = -220; x < 230; x += kind === 'rom' ? 26 : 70) { g.beginPath(); g.moveTo(x, -90); g.lineTo(x + (kind === 'rom' ? 14 : 0), 210); g.stroke(); }
  g.restore();
  g.beginPath(); g.moveTo(-290, -86); g.lineTo(0, -280); g.lineTo(290, -86); g.closePath(); fs(g, col[1], 10);
  rr(g, -50, 60, 100, 150, 10); fs(g, col[1], 8); rr(g, 110, 0, 80, 80, 8); fs(g, '#bfe8ff', 8);
}

export const PICS = {
  contract(g, age) { // hợp đồng dài, chữ li ti, chữ ký nguệch ngoạc, dấu đỏ
    g.save(); g.rotate(-0.06); rr(g, -250, -320, 500, 640, 12); fs(g, '#fffdf3', 10);
    txt(g, 'HỢP ĐỒNG', 0, -270, 52, '#1b1410', '#fffdf3');
    g.strokeStyle = '#7d756a'; g.lineWidth = 5; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo(-200, -210 + i * 28); g.lineTo(i % 4 === 3 ? 60 : 200, -210 + i * 28); g.stroke(); }
    g.fillStyle = '#9b9488'; g.font = '700 14px sans-serif'; g.textAlign = 'left'; g.fillText('* điều khoản này đọc bằng kính hiển vi', -200, 150);
    const k = Math.min(1, Math.max(0, (age - 0.35) / 0.5)); g.strokeStyle = '#1f4fd8'; g.lineWidth = 8; g.lineCap = 'round'; g.beginPath();
    for (let i = 0; i <= 30 * k; i++) { const x = -190 + i * 6, y = 220 + Math.sin(i * 0.9) * 22 - i * 0.6; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.restore(); },
  calendar(g, age) { // lịch 30 năm
    rr(g, -230, -280, 460, 560, 24); fs(g, '#fff', 10); rr(g, -230, -280, 460, 120, [24, 24, 0, 0]); fs(g, '#e84a4a', 10);
    txt(g, 'TRẢ GÓP', 0, -222, 56); txt(g, '30', 0, -20, 250, '#e84a4a', INK); txt(g, 'NĂM', 0, 160, 90, '#1b1410', '#fff');
    for (const [x, y] of [[-190, -150], [190, -150]]) { g.beginPath(); g.arc(x, y, 14, 0, TAU); fs(g, '#bbb', 6); } },
  money(g, age) { // tiền bay
    for (let i = 0; i < 7; i++) { const a = age * 1.5 + i * 1.1, x = Math.sin(a) * 280 + (i - 3) * 60, y = ((age * 140 + i * 130) % 640) - 320;
      g.save(); g.translate(x, y); g.rotate(Math.sin(a * 1.4) * 0.6); rr(g, -90, -48, 180, 96, 10); fs(g, '#7ed17e', 8); g.beginPath(); g.arc(0, 0, 28, 0, TAU); fs(g, '#bdf2bd', 6); txt(g, '₫', 0, 2, 34, '#1b1410', '#bdf2bd'); g.restore(); } },
  tea(g, age) { // trà sữa trân châu
    g.beginPath(); g.moveTo(-130, -190); g.lineTo(130, -190); g.lineTo(100, 250); g.lineTo(-100, 250); g.closePath(); fs(g, '#f3d9b1', 10);
    g.fillStyle = '#5a3a28'; for (let i = 0; i < 26; i++) { g.beginPath(); g.arc(-80 + (i % 7) * 26, 150 + Math.floor(i / 7) * 24 - (i % 3) * 4, 13, 0, TAU); g.fill(); }
    rr(g, -150, -230, 300, 54, 18); fs(g, '#ff8aa0', 9); g.beginPath(); g.moveTo(40, -226); g.lineTo(90, -350); g.lineWidth = 26; g.strokeStyle = INK; g.stroke(); g.lineWidth = 14; g.strokeStyle = '#ff8aa0'; g.stroke();
    txt(g, 'TRÀ SỮA', 0, -40, 54, '#e84a4a', '#fff'); },
  homerom(g) { houseBig(g, 'rom'); },
  homego(g) { houseBig(g, 'go'); },
  homegach(g) { houseBig(g, 'gach'); },
  baby(g, age) { // em bé ... làm hoá học
    g.beginPath(); g.arc(0, -40, 150, 0, TAU); fs(g, '#fff3e6', 10); g.fillStyle = INK; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 55, -50, 16, 0, TAU); g.fill(); }
    g.beginPath(); g.arc(0, 10, 28, 0, Math.PI); fs(g, '#e24a4a', 8); g.beginPath(); g.moveTo(-8, -150); g.quadraticCurveTo(0, -200, 14, -176); g.lineWidth = 10; g.strokeStyle = INK; g.stroke(); },
};
export const PIC_NAMES = Object.keys(PICS);

/** vẽ hình `name` tại tuổi age; anim: pop (nảy vào) | fly (bay ra) | static */
export function drawPic(g, name, age, dur, anim) {
  const f = PICS[name]; if (!f) return;
  const inK = Math.min(1, age / 0.22), pop = inK < 1 ? 0.2 + 1.1 * Math.sin(inK * Math.PI * 0.62) / Math.sin(Math.PI * 0.62) : 1 + Math.exp(-(age - 0.22) * 9) * Math.sin(age * 30) * 0.07;
  const out = Math.max(0, (age - (dur - 0.2)) / 0.2); let s = pop * (1 - out * 0.9), ox = 0, oy = 0, rot = Math.sin(age * 2.2) * 0.02;
  if (anim === 'fly') { const u = Math.max(0, age - 0.25); ox = u * u * 900; oy = -u * u * 700; rot += u * 3.5; }
  g.save(); g.translate(ox, oy); g.rotate(rot); g.scale(s, s); g.lineCap = 'round'; g.lineJoin = 'round';
  g.shadowColor = 'rgba(0,0,0,.25)'; g.shadowBlur = 25; g.shadowOffsetY = 10; f(g, age); g.restore();
}
