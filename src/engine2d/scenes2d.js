// Phông nền 2D (không gian thiết kế 1920x1080), đạo cụ 2D, và nền gag "bùng nổ" kiểu hoạt hình web.
import { INK, LW, shade } from './puppet.js';
const TAU = Math.PI * 2;
const DW = 1920, DH = 1080, GROUND = 840;
export { DW, DH, GROUND };

function fs(g, fill, w = LW.v) { if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = w; g.strokeStyle = INK; g.stroke(); }
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function cloud(g, x, y, s) { g.beginPath(); g.arc(x, y, 40 * s, Math.PI * 0.5, Math.PI * 1.5); g.arc(x + 46 * s, y - 28 * s, 50 * s, Math.PI, 0); g.arc(x + 100 * s, y, 40 * s, Math.PI * 1.5, Math.PI * 0.5); g.closePath(); fs(g, '#fff', LW.v * 0.8); }
function tree(g, x, base, s) {
  rr(g, x - 28 * s, base - 260 * s, 56 * s, 270 * s, 10); fs(g, '#a9783f');
  for (const [dx, dy, r] of [[0, -330, 120], [-90, -270, 90], [90, -270, 90], [-40, -400, 80], [50, -390, 85]]) { g.beginPath(); g.arc(x + dx * s, base + dy * s, r * s, 0, TAU); fs(g, '#4fcf7a'); }
  for (const [dx, dy, r] of [[0, -330, 120], [-90, -270, 90], [90, -270, 90], [-40, -400, 80], [50, -390, 85]]) { g.beginPath(); g.arc(x + dx * s, base + dy * s, r * s, 0, TAU); g.fillStyle = '#4fcf7a'; g.fill(); }
}

export const BACKS = {
  park(g) {
    const sk = g.createLinearGradient(0, 0, 0, GROUND); sk.addColorStop(0, '#9fdcff'); sk.addColorStop(1, '#e8f8ff'); g.fillStyle = sk; g.fillRect(-600, -400, DW + 1200, GROUND + 400);
    cloud(g, 260, 180, 1.2); cloud(g, 1300, 130, 1.0); cloud(g, 1650, 300, 0.8);
    g.beginPath(); g.moveTo(-600, 700); g.quadraticCurveTo(300, 520, 900, 690); g.quadraticCurveTo(1500, 560, DW + 600, 680); g.lineTo(DW + 600, GROUND); g.lineTo(-600, GROUND); g.closePath(); fs(g, '#72d68e');
    tree(g, 160, 800, 1.1); tree(g, 1780, 800, 1.0);
    g.fillStyle = '#f2e0a0'; g.fillRect(-600, GROUND - 10, DW + 1200, DH - GROUND + 500); g.beginPath(); g.moveTo(-600, GROUND - 10); g.lineTo(DW + 600, GROUND - 10); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke();
    g.strokeStyle = 'rgba(160,130,70,.5)'; g.lineWidth = 6; for (let x = 60; x < DW; x += 220) { g.beginPath(); g.moveTo(x, GROUND + 70 + (x % 3) * 40); g.lineTo(x + 70, GROUND + 70 + (x % 3) * 40); g.stroke(); }
  },
  office(g) {
    g.fillStyle = '#ffe7c2'; g.fillRect(-600, -400, DW + 1200, GROUND + 400);
    g.fillStyle = '#f7d29b'; g.fillRect(-600, 560, DW + 1200, 290); g.beginPath(); g.moveTo(-600, 560); g.lineTo(DW + 600, 560); g.lineWidth = LW.v * 0.8; g.strokeStyle = INK; g.stroke();
    // cửa sổ có rèm lá
    rr(g, 120, 130, 420, 340, 14); fs(g, '#bfe8ff'); g.save(); rr(g, 120, 130, 420, 340, 14); g.clip(); g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 12; for (let y = 160; y < 470; y += 44) { g.beginPath(); g.moveTo(120, y); g.lineTo(540, y); g.stroke(); } g.restore(); rr(g, 120, 130, 420, 340, 14); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke();
    // bảng hiệu
    rr(g, 760, 100, 620, 200, 24); fs(g, '#2f3b52'); g.fillStyle = '#ffd34d'; g.font = '900 64px "Arial Black",Impact,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('BẤT ĐỘNG SẢN', 1070, 168); g.font = '900 52px "Arial Black",Impact,sans-serif'; g.fillStyle = '#fff'; g.fillText('SÓI VÀ CÁC BẠN', 1070, 240);
    // cây cảnh
    rr(g, 1690, 700, 120, 130, 16); fs(g, '#d9825b'); for (const [dx, a] of [[-40, -0.5], [0, 0], [40, 0.5], [-20, -0.25], [22, 0.25]]) { g.save(); g.translate(1750 + dx * 0.4, 710); g.rotate(a); g.beginPath(); g.ellipse(0, -110, 34, 100, 0, 0, TAU); fs(g, '#55c46b', LW.v * 0.9); g.restore(); }
    // bàn làm việc
    rr(g, 660, 700, 1000, 36, 8); fs(g, '#a9783f'); rr(g, 700, 736, 40, 110, 6); fs(g, '#8c6030'); rr(g, 1580, 736, 40, 110, 6); fs(g, '#8c6030');
    g.fillStyle = '#e8c88a'; g.fillRect(-600, GROUND - 2, DW + 1200, 500); g.beginPath(); g.moveTo(-600, GROUND - 2); g.lineTo(DW + 600, GROUND - 2); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke();
    g.strokeStyle = 'rgba(120,80,40,.35)'; g.lineWidth = 5; for (let x = -200; x < DW + 300; x += 240) { g.beginPath(); g.moveTo(x, GROUND); g.lineTo(x - 120, DH + 100); g.stroke(); }
  },
  plain(g) { g.fillStyle = '#fff1d6'; g.fillRect(-600, -400, DW + 1200, DH + 800); g.fillStyle = '#e9c996'; g.fillRect(-600, GROUND - 2, DW + 1200, 500); g.beginPath(); g.moveTo(-600, GROUND - 2); g.lineTo(DW + 600, GROUND - 2); g.lineWidth = LW.v; g.strokeStyle = INK; g.stroke(); },
};
BACKS.studio = BACKS.plain; BACKS.classroom = BACKS.plain; BACKS.dining = BACKS.office; BACKS.night = function (g) { BACKS.plain(g); g.fillStyle = 'rgba(20,30,80,.5)'; g.fillRect(-600, -400, DW + 1200, DH + 800); };

// ---------- đạo cụ 2D ----------
export function drawProp(g, p, t) {
  const sc = p.scale || 1, x = 960 + p.x * 135, depth = clampZ(p.z), by = GROUND - 30 + depth * 26, s = sc * (1 + depth * 0.05);
  g.save(); g.translate(x, by); g.scale(s, s); g.rotate((p.rot || 0) * 0.5);
  switch (p.type) {
    case 'nharom': house(g, '#f4d35e', '#d9a441', '#c7882e', true); break;
    case 'nhago': house(g, '#b97a45', '#8a5630', '#6d3f20'); break;
    case 'nhagach': house(g, '#d9553f', '#a63b2a', '#7a2a1f', false, true); break;
    case 'sign': rr(g, -8, -250, 16, 250, 4); fs(g, '#8c6030'); rr(g, -150, -330, 300, 110, 12); fs(g, '#ffe7a3'); g.fillStyle = '#c0392b'; g.font = '900 44px "Arial Black",Impact,sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.text || 'CHO THUÊ', 0, -276); break;
  }
  g.restore();
}
const clampZ = z => Math.max(-8, Math.min(4, z ?? 0));
function house(g, wall, roof, edge, straw, brick) {
  rr(g, -150, -190, 300, 190, 8); fs(g, wall);
  if (straw) { g.strokeStyle = 'rgba(160,110,30,.6)'; g.lineWidth = 5; for (let i = -140; i < 150; i += 20) { g.beginPath(); g.moveTo(i, -184); g.lineTo(i + 12, -6); g.stroke(); } }
  else if (brick) { g.strokeStyle = 'rgba(80,20,10,.55)'; g.lineWidth = 4; for (let y = -180; y < 0; y += 30) { g.beginPath(); g.moveTo(-150, y); g.lineTo(150, y); g.stroke(); for (let x = -150 + ((y / 30) & 1) * 30; x < 150; x += 60) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 30); g.stroke(); } } }
  else { g.strokeStyle = 'rgba(60,30,10,.5)'; g.lineWidth = 5; for (let x = -120; x < 150; x += 50) { g.beginPath(); g.moveTo(x, -186); g.lineTo(x, -4); g.stroke(); } }
  g.beginPath(); g.moveTo(-190, -188); g.lineTo(0, -320); g.lineTo(190, -188); g.closePath(); fs(g, roof);
  rr(g, -34, -120, 68, 120, 8); fs(g, edge); rr(g, 70, -150, 56, 56, 6); fs(g, '#bfe8ff');
}

// ---------- nền gag "bùng nổ": màu phẳng chói + tia nổ ----------
const BURST = { red: ['#ef5b50', '#ffd0cf'], pink: ['#ff8fb1', '#ffe0ea'], blue: ['#5b8def', '#cfe0ff'], purple: ['#a06bd1', '#e6d5f5'], yellow: ['#ffcf3f', '#fff2b3'], green: ['#42b883', '#c8f3df'], orange: ['#ff9f43', '#ffe0bd'], black: ['#16121a', '#3a3340'] };
export function drawBurst(g, W, H, age, name) {
  const key = name.replace(/^burst/, '') || 'red', [bg, ray] = BURST[key] || BURST.red;
  g.fillStyle = bg; g.fillRect(0, 0, W, H);
  const cx = W / 2, cy = H * 0.5, R = Math.hypot(W, H), n = 18, rot = age * 0.08;
  g.fillStyle = ray; g.globalAlpha = key === 'black' ? 0.5 : 0.9; g.beginPath();
  for (let i = 0; i < n; i++) { const a = rot + i / n * TAU, w = TAU / n * 0.35 * (0.8 + 0.4 * ((i * 7) % 3) / 2); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R); g.lineTo(cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); }
  g.fill(); g.globalAlpha = 1;
  // chấm bán sắc ở viền
  g.fillStyle = 'rgba(255,255,255,.12)'; for (let y = 0; y < H; y += 40) for (let x = (y / 40 & 1) * 20; x < W; x += 40) { const d = Math.hypot(x - cx, y - cy) / R; if (d > 0.55) { g.beginPath(); g.arc(x, y, 5 * d, 0, TAU); g.fill(); } }
}
