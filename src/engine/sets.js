// Bối cảnh: phông nền vẽ tay quấn 360° (hình trụ) + mặt đất + đạo cụ 3D.
import * as THREE from 'three';
import { canvasTex, INK, moodU } from './toon.js';
import { PROPS } from './props.js';
import { INTERIORS } from './interiors.js';

const BW = 6144, BH = 1536, CYL_R = 17, CYL_H = 14; // 1 đơn vị chiều cao ~ 110px
const PX = BH / CYL_H;
const degX = d => BW / 2 + d * BW / 360; // độ (0 = sau lưng nhân vật khi nhìn chính diện) -> px
const hY = h => BH - h * PX;             // độ cao (đơn vị) -> px

function seeded(seed) { let s = seed >>> 0 || 1; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822507) ^ Math.imul(s ^ (s >>> 13), 3266489909)) >>> 0) / 4294967296; }

function backdropMaterial(tex) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, uniforms: { uMap: { value: tex }, uMood: moodU },
    vertexShader: `varying vec2 vUv; void main(){ vUv=vec2(1.-uv.x,uv.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D uMap; uniform vec3 uMood; varying vec2 vUv; void main(){ gl_FragColor=vec4(texture2D(uMap,vUv).rgb*uMood,1.); }`
  });
}
function groundMaterial(tex) {
  return new THREE.ShaderMaterial({
    uniforms: { uMap: { value: tex }, uMood: moodU },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D uMap; uniform vec3 uMood; varying vec2 vUv; void main(){ gl_FragColor=vec4(texture2D(uMap,vUv).rgb*uMood,1.); }`
  });
}

// ---------- công cụ vẽ ----------
const P = {
  sky(g, top, bottom) { const gr = g.createLinearGradient(0, 0, 0, BH); gr.addColorStop(0, top); gr.addColorStop(1, bottom); g.fillStyle = gr; g.fillRect(0, 0, BW, BH); },
  stroke(g, w = 8) { g.strokeStyle = INK; g.lineWidth = w; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); },
  cloud(g, x, y, s, c = '#ffffff') {
    g.beginPath();
    for (const [dx, dy, r] of [[-1.1, 0.2, 0.55], [-0.45, -0.25, 0.75], [0.35, -0.3, 0.7], [1.05, 0.15, 0.55], [0, 0.3, 0.6]]) g.moveTo(x + dx * s + r * s, y + dy * s), g.arc(x + dx * s, y + dy * s, r * s, 0, Math.PI * 2);
    g.fillStyle = c; g.fill(); P.stroke(g, 7); g.fill();
  },
  hills(g, baseH, amp, color, rnd, n = 9) {
    g.beginPath(); g.moveTo(0, BH); let x = 0; g.lineTo(0, hY(baseH));
    const step = BW / n;
    for (let i = 0; i < n; i++) { const h = baseH + amp * (0.5 + rnd()); g.quadraticCurveTo(x + step / 2, hY(h + amp * 0.6), x + step, hY(baseH + amp * 0.2 * rnd())); x += step; }
    g.lineTo(BW, BH); g.closePath(); g.fillStyle = color; g.fill(); P.stroke(g, 8);
  },
  treeFlat(g, x, h, s, c = '#6fa86a') {
    g.fillStyle = '#8a5f40'; g.beginPath(); g.rect(x - s * 0.08, hY(h) - s * 0.9, s * 0.16, s * 0.9); g.fill(); P.stroke(g, 6);
    g.beginPath(); g.arc(x, hY(h) - s * 1.1, s * 0.55, 0, 7); g.arc(x - s * 0.35, hY(h) - s * 0.8, s * 0.4, 0, 7); g.arc(x + s * 0.38, hY(h) - s * 0.82, s * 0.42, 0, 7);
    g.fillStyle = c; g.fill(); P.stroke(g, 6); g.fill();
  },
  building(g, x, w, h, color, rnd, roof) {
    g.fillStyle = color; g.beginPath(); g.rect(x, hY(h), w, h * PX); g.fill(); P.stroke(g, 8);
    if (roof) { g.fillStyle = roof; g.beginPath(); g.rect(x - 10, hY(h) - 24, w + 20, 28); g.fill(); P.stroke(g, 7); }
    g.fillStyle = '#a9d6ee';
    const cols = Math.max(2, Math.floor(w / 90)), rows = Math.max(1, Math.floor(h / 1.4));
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const wx = x + 25 + c * (w - 50) / cols, wy = hY(h) + 40 + r * 1.4 * PX;
      if (wy > hY(1.6)) continue;
      g.beginPath(); g.rect(wx, wy, (w - 50) / cols - 22, 0.75 * PX); g.fillStyle = rnd() > 0.75 ? '#ffe9a8' : '#a9d6ee'; g.fill(); P.stroke(g, 5);
    }
  },
  window(g, cx, y0, w, h, sky = '#bfe3f0') {
    g.fillStyle = sky; g.beginPath(); g.rect(cx - w / 2, y0, w, h); g.fill();
    P.cloud(g, cx - w * 0.15, y0 + h * 0.35, w * 0.12);
    g.strokeStyle = INK; g.lineWidth = 9; g.strokeRect(cx - w / 2, y0, w, h);
    g.fillStyle = '#fbf6ee'; g.fillRect(cx - 7, y0, 14, h); g.fillRect(cx - w / 2, y0 + h / 2 - 7, w, 14);
    g.strokeRect(cx - w / 2 - 14, y0 - 14, w + 28, h + 28);
    g.fillStyle = '#e8a5a0'; for (const s of [-1, 1]) { g.beginPath(); g.rect(cx + s * (w / 2 + 6) - (s > 0 ? 0 : 70), y0 - 30, 70, h + 60); g.fill(); P.stroke(g, 7); }
  },
  frame(g, cx, y, w, h, inner = '#9cc58a') { g.fillStyle = '#c99a5b'; g.beginPath(); g.rect(cx - w / 2, y, w, h); g.fill(); P.stroke(g, 7); g.fillStyle = inner; g.beginPath(); g.rect(cx - w / 2 + 18, y + 18, w - 36, h - 36); g.fill(); P.stroke(g, 5); },
  base(g, h = 0) { g.beginPath(); g.moveTo(0, hY(h) - 3); g.lineTo(BW, hY(h) - 3); P.stroke(g, 10); }
};

function groundCanvas(color, detail) {
  const S = 2048, cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d');
  g.fillStyle = color; g.fillRect(0, 0, S, S); if (detail) detail(g, S); return cv;
}

// ---------- định nghĩa bối cảnh ----------
export const SETS = {
  studio: {
    sky: ['#fdf6e8', '#f0dfc2', '#cfb28c'],
    // phòng studio ấm: tường giấy dán + ốp lambri, cửa sổ có rèm, tranh, kệ cây; sàn gỗ + thảm tròn
    paint(g, rnd) {
      const rr = (x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
      const wall = g.createLinearGradient(0, 0, 0, BH); wall.addColorStop(0, '#f3e1c4'); wall.addColorStop(0.55, '#f7e9cf'); wall.addColorStop(1, '#ecd5ad');
      g.fillStyle = wall; g.fillRect(0, 0, BW, BH);
      // giấy dán tường: hoa văn thoi nhỏ, rất nhạt
      g.fillStyle = 'rgba(214,176,128,.22)';
      for (let y = 20; y < hY(1.25); y += 70) for (let x = (Math.round(y / 70) % 2) * 35; x < BW; x += 70) { g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x + 9, y); g.lineTo(x, y + 12); g.lineTo(x - 9, y); g.closePath(); g.fill(); }
      // đường chỉ trần
      g.fillStyle = '#e6cfa3'; g.fillRect(0, 0, BW, 46); g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 46); g.lineTo(BW, 46); g.stroke();
      // ốp lambri dưới: ô chữ nhật bo + thanh gờ
      g.fillStyle = '#e4c795'; g.fillRect(0, hY(1.25), BW, BH - hY(1.25));
      for (let x = 30; x < BW; x += 330) { g.fillStyle = '#ecd3a4'; rr(x, hY(1.05), 290, 1.05 * PX - 70, 14); g.fill(); g.strokeStyle = 'rgba(122,84,52,.55)'; g.lineWidth = 5; g.stroke(); }
      g.fillStyle = '#d8b67f'; g.fillRect(0, hY(1.25) - 14, BW, 26); g.strokeStyle = INK; g.lineWidth = 7; g.beginPath(); g.moveTo(0, hY(1.25) - 14); g.lineTo(BW, hY(1.25) - 14); g.moveTo(0, hY(1.25) + 12); g.lineTo(BW, hY(1.25) + 12); g.stroke();
      g.fillStyle = '#c9a56f'; g.fillRect(0, BH - 60, BW, 60); g.beginPath(); g.moveTo(0, BH - 60); g.lineTo(BW, BH - 60); P.stroke(g, 8); // chân tường
      // cửa sổ + rèm (trái giữa) + vệt nắng
      const wx = degX(-22), wy = hY(5.6), ww = 430, wh = 400;
      const sky = g.createLinearGradient(0, wy, 0, wy + wh); sky.addColorStop(0, '#a9dbee'); sky.addColorStop(1, '#eaf6ef');
      g.fillStyle = sky; rr(wx - ww / 2, wy, ww, wh, 22); g.fill(); P.cloud(g, wx - 80, wy + 130, 50); P.cloud(g, wx + 90, wy + 90, 34);
      g.fillStyle = '#f2e8d6'; g.fillRect(wx - 7, wy, 14, wh); g.fillRect(wx - ww / 2, wy + wh / 2 - 7, ww, 14);
      g.strokeStyle = INK; g.lineWidth = 9; rr(wx - ww / 2, wy, ww, wh, 22); g.stroke(); g.lineWidth = 7; g.strokeRect(wx - ww / 2 - 16, wy - 16, ww + 32, wh + 32);
      g.fillStyle = '#c9a56f'; g.fillRect(wx - ww / 2 - 30, wy + wh + 16, ww + 60, 24); g.strokeRect(wx - ww / 2 - 30, wy + wh + 16, ww + 60, 24);
      for (const s of [-1, 1]) { g.fillStyle = '#e99a8e'; g.beginPath(); const x0 = wx + s * (ww / 2 + 8); g.moveTo(x0, wy - 40); g.quadraticCurveTo(x0 + s * 80, wy + wh * 0.5, x0 + s * 30, wy + wh + 46); g.lineTo(x0 - s * 95, wy + wh + 46); g.quadraticCurveTo(x0 - s * 50, wy + wh * 0.5, x0 - s * 95, wy - 40); g.closePath(); g.fill(); P.stroke(g, 7);
        g.strokeStyle = 'rgba(160,70,70,.35)'; g.lineWidth = 5; for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(x0 - s * (95 - i * 24), wy - 30); g.quadraticCurveTo(x0 - s * (60 - i * 20), wy + wh * 0.5, x0 - s * (95 - i * 24), wy + wh + 40); g.stroke(); } }
      g.save(); g.globalAlpha = 0.16; g.fillStyle = '#fff6c9'; g.beginPath(); g.moveTo(wx - ww / 2, wy + wh); g.lineTo(wx + ww / 2, wy + wh); g.lineTo(wx + ww / 2 + 330, hY(1.25)); g.lineTo(wx - ww / 2 + 200, hY(1.25)); g.closePath(); g.fill(); g.restore();
      // tranh treo (phải)
      const frame = (cx, cy, w, h, inner, shape) => { g.fillStyle = '#b98650'; rr(cx - w / 2, cy, w, h, 8); g.fill(); P.stroke(g, 7); g.fillStyle = '#f7efdd'; g.fillRect(cx - w / 2 + 18, cy + 18, w - 36, h - 36);
        g.fillStyle = inner; shape(cx, cy + h / 2, Math.min(w, h) * 0.3); g.strokeStyle = INK; g.lineWidth = 5; g.strokeRect(cx - w / 2 + 18, cy + 18, w - 36, h - 36); };
      frame(degX(16), hY(5.5), 260, 300, '#8ec7a0', (x, y, r) => { g.beginPath(); g.arc(x, y + r * 0.2, r, 0, 7); g.fill(); g.fillStyle = '#e8a86a'; g.beginPath(); g.arc(x + r * 0.6, y - r * 0.5, r * 0.4, 0, 7); g.fill(); });
      frame(degX(28), hY(5.9), 200, 240, '#e99a8e', (x, y, r) => { g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r, y + r); g.lineTo(x - r, y + r); g.closePath(); g.fill(); });
      frame(degX(36), hY(5.3), 170, 200, '#9fc3e0', (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); });
      // kệ gỗ + sách + chậu cây (trái xa)
      const sx = degX(-46), sy = hY(3.3);
      g.fillStyle = '#a9743f'; g.fillRect(sx - 250, sy, 500, 24); P.stroke(g, 7); g.strokeRect(sx - 250, sy, 500, 24);
      let bx = sx - 230; for (const [w, h, c] of [[26, 90, '#e99a8e'], [22, 110, '#8ec7a0'], [30, 80, '#e8c26a'], [24, 100, '#9fc3e0'], [28, 86, '#c9a0d8']]) { g.fillStyle = c; g.fillRect(bx, sy - h, w, h); g.strokeStyle = INK; g.lineWidth = 5; g.strokeRect(bx, sy - h, w, h); bx += w + 3; }
      const pot = (x, y, s) => { g.fillStyle = '#d98a5f'; g.beginPath(); g.moveTo(x - s * 0.5, y - s * 0.7); g.lineTo(x + s * 0.5, y - s * 0.7); g.lineTo(x + s * 0.36, y); g.lineTo(x - s * 0.36, y); g.closePath(); g.fill(); P.stroke(g, 6);
        g.fillStyle = '#6fb06a'; for (const [dx, dy, r] of [[0, -1.25, 0.5], [-0.42, -1.0, 0.4], [0.42, -1.02, 0.4], [0.1, -1.6, 0.34]]) { g.beginPath(); g.ellipse(x + dx * s, y + dy * s, r * s * 0.7, r * s, dx * 0.8, 0, 7); g.fill(); P.stroke(g, 5); } };
      pot(sx + 70, sy, 70); pot(sx + 185, sy, 52);
      // đèn sàn (phải xa)
      const lx = degX(50); g.fillStyle = '#7a5a3e'; g.fillRect(lx - 6, hY(3.2), 12, 3.2 * PX - 70); g.beginPath(); g.ellipse(lx, BH - 70, 60, 16, 0, 0, 7); g.fill(); P.stroke(g, 6);
      g.fillStyle = '#f6d98a'; g.beginPath(); g.moveTo(lx - 70, hY(3.2)); g.lineTo(lx + 70, hY(3.2)); g.lineTo(lx + 42, hY(4.4)); g.lineTo(lx - 42, hY(4.4)); g.closePath(); g.fill(); P.stroke(g, 7);
    },
    ground: () => groundCanvas('#d3a470', (g, S) => {
      const r = seeded(21);
      for (let y = 0, i = 0; y < S; y += 96, i++) { // ván sàn: dải ngang đổi tông, mạch dọc so le
        g.fillStyle = i % 2 ? '#d9ac78' : '#cf9f6a'; g.fillRect(0, y, S, 96);
        g.strokeStyle = 'rgba(120,80,48,.5)'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, y); g.lineTo(S, y); g.stroke();
        for (let x = (i * 211) % 420; x < S; x += 420) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 96); g.stroke(); }
        g.strokeStyle = 'rgba(150,100,60,.25)'; g.lineWidth = 3; for (let k = 0; k < 5; k++) { const yy = y + 12 + r() * 70, xx = r() * S; g.beginPath(); g.moveTo(xx, yy); g.quadraticCurveTo(xx + 60, yy + (r() - 0.5) * 8, xx + 120 + r() * 120, yy); g.stroke(); } }
      // thảm tròn dưới chân nhân vật (tâm lệch về phía camera một chút)
      const cx = S / 2, cy = S / 2 + 36;
      g.save(); g.translate(cx, cy); g.scale(0.52, 0.52);
      g.fillStyle = 'rgba(70,40,25,.22)'; g.beginPath(); g.ellipse(10, 18, 700, 330, 0, 0, 7); g.fill(); // bóng thảm
      for (const [rx, ry, c] of [[680, 318, '#c9564f'], [620, 288, '#f3e3c3'], [570, 262, '#e0786b'], [470, 214, '#f3e3c3'], [420, 190, '#d4665c']]) { g.fillStyle = c; g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, 7); g.fill(); }
      g.strokeStyle = '#3a2a22'; g.lineWidth = 8; g.beginPath(); g.ellipse(0, 0, 680, 318, 0, 0, 7); g.stroke();
      g.strokeStyle = 'rgba(255,240,215,.8)'; g.lineWidth = 5; for (let i = 0; i < 28; i++) { const a = i / 28 * 6.283; g.beginPath(); g.ellipse(0, 0, 520, 238, 0, a, a + 0.12); g.stroke(); }
      g.fillStyle = '#f3e3c3'; for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283; g.beginPath(); g.arc(Math.cos(a) * 680, Math.sin(a) * 318, 9, 0, 7); g.fill(); }
      g.restore();
    })
  },
  park: {
    sky: ['#cfe9f2', '#eaf5ef', '#d5e7c7'],
    paint(g, rnd) {
      P.sky(g, '#9fd3e8', '#eef7ef');
      for (let i = 0; i < 14; i++) P.cloud(g, rnd() * BW, hY(8 + rnd() * 4.5), 50 + rnd() * 50);
      P.hills(g, 2.2, 1.6, '#a9cf8a', rnd, 7); P.hills(g, 1.0, 1.0, '#93c178', rnd, 11);
      for (let i = 0; i < 40; i++) P.treeFlat(g, rnd() * BW, 0.4 + rnd() * 0.5, 60 + rnd() * 50, rnd() > 0.5 ? '#6fa86a' : '#7fb873');
      P.base(g);
    },
    ground: () => groundCanvas('#b5d38a', (g, S) => { const r = seeded(7); g.fillStyle = '#a6c97c'; for (let i = 0; i < 400; i++) { g.beginPath(); g.ellipse(r() * S, r() * S, 20 + r() * 40, 8 + r() * 14, 0, 0, 7); g.fill(); }
      g.fillStyle = '#e8d6a8'; g.beginPath(); g.ellipse(S / 2, S / 2 + 120, 900, 260, 0, 0, 7); g.fill(); }),
    props: [['tree', -5.5, -6.5], ['tree', 6.5, -7.5, { color: '#86b86a' }], ['tree', -9, -2.5], ['bush', -3.6, -4.5], ['bush', 4.4, -4.8], ['bench', 3.2, -3.4, { rot: -0.25 }], ['lamp', -2.4, -3.8]]
  },
  night: {
    sky: ['#3b3a66', '#2a2b4d', '#16172b'],
    paint(g, rnd) {
      P.sky(g, '#1c1e3d', '#4a4a7a');
      g.fillStyle = '#fff8d6'; for (let i = 0; i < 260; i++) { g.beginPath(); g.arc(rnd() * BW, rnd() * hY(4), 1.5 + rnd() * 3, 0, 7); g.fill(); }
      g.fillStyle = '#fff2b8'; g.beginPath(); g.arc(degX(-20), hY(10), 90, 0, 7); g.fill(); P.stroke(g, 8);
      g.fillStyle = '#e8d99a'; g.beginPath(); g.arc(degX(-20) + 25, hY(10) - 20, 18, 0, 7); g.fill();
      P.hills(g, 2.2, 1.6, '#3d5a63', rnd, 7); P.hills(g, 1.0, 1.0, '#33504e', rnd, 11);
      for (let i = 0; i < 40; i++) P.treeFlat(g, rnd() * BW, 0.4 + rnd() * 0.5, 60 + rnd() * 50, '#2f4a45');
      P.base(g);
    },
    ground: () => groundCanvas('#3e5a4c'),
    props: [['tree', -5.5, -6.5, { color: '#3f6a55' }], ['bench', 3.2, -3.4, { rot: -0.25 }], ['lamp', -2.4, -3.8, { color: '#ffe680' }], ['bush', 4.4, -4.8, { color: '#4f7a5a' }]]
  },
  room: {
    sky: ['#f6ead2', '#ead7b6', '#c9a77f'],
    paint(g, rnd) {
      g.fillStyle = '#f3e3c3'; g.fillRect(0, 0, BW, BH);
      g.fillStyle = '#ead5ae'; for (let x = 0; x < BW; x += 80) g.fillRect(x, 0, 30, BH);
      g.fillStyle = '#d9b98f'; g.fillRect(0, hY(1.3), BW, 1.3 * PX); g.beginPath(); g.moveTo(0, hY(1.3)); g.lineTo(BW, hY(1.3)); P.stroke(g, 8);
      for (const d of [-32, 32, 148, 212]) P.window(g, degX(d), hY(6.2), 420, 330);
      P.frame(g, degX(0), hY(6.6), 380, 280, '#f0b46a'); P.frame(g, degX(-62), hY(6), 220, 260); P.frame(g, degX(62), hY(5.8), 260, 200, '#9fc3e0');
      g.fillStyle = '#b07a4f'; g.beginPath(); g.rect(degX(95) - 170, hY(5.2), 340, 5.2 * PX); g.fill(); P.stroke(g, 9);
      g.fillStyle = '#e6b84f'; g.beginPath(); g.arc(degX(95) + 110, hY(2.6), 18, 0, 7); g.fill(); P.stroke(g, 5);
      P.base(g);
    },
    ground: () => groundCanvas('#c99c6b', (g, S) => { g.strokeStyle = '#b3865a'; g.lineWidth = 6; for (let y = 0; y < S; y += 90) { g.beginPath(); g.moveTo(0, y); g.lineTo(S, y); g.stroke(); for (let x = (y / 90 % 2) * 200; x < S; x += 400) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 90); g.stroke(); } }
      g.fillStyle = '#d97a5f'; g.beginPath(); g.ellipse(S / 2, S / 2, 520, 300, 0, 0, 7); g.fill(); g.fillStyle = '#e8a07f'; g.beginPath(); g.ellipse(S / 2, S / 2, 440, 230, 0, 0, 7); g.fill(); }),
    props: [['sofa', -3.8, -4.4], ['plant', 4.2, -4.2], ['table', 3.6, -2.8, { rot: 0.2 }], ['lamp', -6.3, -3.5]]
  },
  classroom: {
    sky: ['#e3ecdf', '#d2dfcc', '#a9b89f'], board: { pos: [0, 2.3, -5.4], w: 5.6, h: 2.4, style: 'chalk' },
    paint(g, rnd) {
      g.fillStyle = '#d7e3d0'; g.fillRect(0, 0, BW, BH);
      g.fillStyle = '#b9c9b0'; g.fillRect(0, hY(1.2), BW, 1.2 * PX); g.beginPath(); g.moveTo(0, hY(1.2)); g.lineTo(BW, hY(1.2)); P.stroke(g, 8);
      for (const d of [-60, 60, 120, 180, 240]) P.window(g, degX(d), hY(6.4), 380, 360);
      g.fillStyle = '#fbf6ee'; g.beginPath(); g.arc(degX(-28), hY(7.2), 70, 0, 7); g.fill(); P.stroke(g, 8);
      g.beginPath(); g.moveTo(degX(-28), hY(7.2)); g.lineTo(degX(-28), hY(7.2) - 45); g.moveTo(degX(-28), hY(7.2)); g.lineTo(degX(-28) + 32, hY(7.2)); P.stroke(g, 7);
      P.base(g);
    },
    ground: () => groundCanvas('#cfae84', (g, S) => { g.strokeStyle = '#bb9a70'; g.lineWidth = 5; for (let i = 0; i < S; i += 160) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, S); g.moveTo(0, i); g.lineTo(S, i); g.stroke(); } }),
    props: [['desk', 4.4, -3.0, { rot: -0.3 }], ['chair', -4.2, -2.6, { rot: 0.4 }], ['table', -4.8, -4.2, { rot: 0.3 }], ['plant', 6.2, -4.4]]
  },
  street: {
    sky: ['#d3eaf5', '#eef5f2', '#cfcfcf'],
    paint(g, rnd) {
      P.sky(g, '#a6d6ec', '#f1f6f2');
      for (let i = 0; i < 10; i++) P.cloud(g, rnd() * BW, hY(10 + rnd() * 3), 50 + rnd() * 40);
      const cols = ['#e8b49a', '#f0d48a', '#a9c7d9', '#c9a9d9', '#e89a8a', '#b9d9a9', '#f2e6cf'];
      for (let x = -40; x < BW;) { const w = 260 + rnd() * 260, h = 4 + rnd() * 6; P.building(g, x, w, h, cols[Math.floor(rnd() * cols.length)], rnd, rnd() > 0.5 ? '#8a5a4a' : null); x += w + 8; }
      g.fillStyle = '#d9d4cc'; g.fillRect(0, hY(0.5), BW, 0.5 * PX); P.base(g, 0.5); P.base(g);
    },
    ground: () => groundCanvas('#9a9a9e', (g, S) => { g.fillStyle = '#d9d4cc'; g.fillRect(0, 0, S, S * 0.38); g.strokeStyle = '#f4f1ec'; g.lineWidth = 18; g.setLineDash([120, 90]); g.beginPath(); g.moveTo(0, S * 0.72); g.lineTo(S, S * 0.72); g.stroke(); }),
    props: [['lamp', -4.5, -3.8], ['lamp', 5, -3.8], ['sign', 2.8, -4.4, { text: 'CÀ PHÊ' }], ['bush', -2.2, -4.6]]
  },
  office: {
    sky: ['#e9eef3', '#d9e1ea', '#a9b6c4'], board: { pos: [-2.6, 2.4, -5.4], w: 4.2, h: 2.2, style: 'white' },
    paint(g, rnd) {
      g.fillStyle = '#e1e7ee'; g.fillRect(0, 0, BW, BH);
      for (const d of [40, 90, 140, 200, 260]) {
        const cx = degX(d), w = 480, y0 = hY(7.5), h = 5.5 * PX;
        g.fillStyle = '#bcdcee'; g.fillRect(cx - w / 2, y0, w, h);
        for (let i = 0; i < 6; i++) { const bw = 50 + rnd() * 50, bh = 80 + rnd() * 260; g.fillStyle = '#8fa9c0'; g.fillRect(cx - w / 2 + i * 80, y0 + h - bh, bw, bh); }
        g.strokeStyle = INK; g.lineWidth = 9; g.strokeRect(cx - w / 2, y0, w, h);
      }
      g.fillStyle = '#c9d2dc'; g.fillRect(0, hY(0.4), BW, 0.4 * PX); P.base(g, 0.4); P.base(g);
    },
    ground: () => groundCanvas('#9aa7b5', (g, S) => { g.fillStyle = '#a7b3c0'; for (let i = 0; i < S; i += 64) for (let j = (i / 64 % 2) * 64; j < S; j += 128) g.fillRect(i, j, 64, 64); }),
    props: [['desk', 3.8, -3.0, { rot: -0.25 }], ['chair', 3.6, -1.9, { rot: Math.PI - 0.25 }], ['plant', 6, -4.2], ['plant', -5.6, -4.6]]
  },
  beach: {
    sky: ['#c9ecf5', '#f4ecd6', '#e9d29e'],
    paint(g, rnd) {
      P.sky(g, '#8fd0ea', '#f2f4e6');
      g.fillStyle = '#ffe28a'; g.beginPath(); g.arc(degX(25), hY(9.5), 110, 0, 7); g.fill(); P.stroke(g, 8);
      for (let i = 0; i < 8; i++) P.cloud(g, rnd() * BW, hY(9 + rnd() * 3), 50 + rnd() * 40);
      g.fillStyle = '#4fa7cf'; g.beginPath(); g.rect(0, hY(1.4), BW, 1.4 * PX); g.fill(); P.base(g, 1.4);
      g.strokeStyle = '#d9f1fb'; g.lineWidth = 6; for (let i = 0; i < 60; i++) { const x = rnd() * BW, y = hY(0.3 + rnd() * 1.0); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 30, y - 12, x + 60, y); g.stroke(); }
      P.base(g);
    },
    ground: () => groundCanvas('#ecd59f', (g, S) => { const r = seeded(3); g.fillStyle = '#e2c88c'; for (let i = 0; i < 300; i++) { g.beginPath(); g.arc(r() * S, r() * S, 4 + r() * 8, 0, 7); g.fill(); } }),
    props: [['palm', -5, -5.5], ['palm', 6, -6.5], ['box', 3.4, -3.2, { color: '#e0574a' }]]
  }
};

Object.assign(SETS, INTERIORS);
export const SET_ALIASES = { congvien: 'park', dem: 'night', phong: 'room', phongkhach: 'room', lophoc: 'classroom', duongpho: 'street', vanphong: 'office', biem: 'beach', bien: 'beach', baibien: 'beach', trong: 'studio',
  canho: 'apartment', phongngu: 'bedroom', hanhlang: 'corridor', nhaque: 'hometown', nhalinh: 'flat', phongkho: 'storage', kho: 'storage', bepan: 'dining', xebuyt: 'bus', ngaivang: 'throne', sanhtiec: 'banquet', sanhtiectrong: 'banquetempty', phongtrohome: 'phongtro', vanphongcongty: 'congty', nhahangsongao: 'nhahang' };
export function resolveSet(name) {
  const k = (name || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/[\s_-]/g, '');
  return SETS[k] ? k : SET_ALIASES[k] || null;
}

/** Dựng bối cảnh -> { group, sky, board } */
export function buildSet(name) {
  const def = SETS[name] || SETS.studio;
  const group = new THREE.Group(); group.name = 'set:' + name;
  let board = null;
  if (def.paint) {
    const cv = document.createElement('canvas'); cv.width = BW; cv.height = BH;
    def.paint(cv.getContext('2d'), seeded(name.length * 977 + 13));
    const tex = canvasTex(cv); tex.wrapS = THREE.RepeatWrapping;
    const cyl = new THREE.Mesh(new THREE.CylinderGeometry(CYL_R, CYL_R, CYL_H, 128, 1, true), backdropMaterial(tex));
    cyl.position.y = CYL_H / 2; group.add(cyl);
  }
  if (def.ground) {
    const tex = canvasTex(def.ground());
    const gr = new THREE.Mesh(new THREE.CircleGeometry(CYL_R + 0.05, 128), groundMaterial(tex));
    gr.rotation.x = -Math.PI / 2; group.add(gr);
  }
  for (const [type, x, z, opt = {}] of def.props || []) {
    const p = PROPS[type](opt); p.position.set(x, 0, z); p.rotation.y = opt.rot || 0; group.add(p);
  }
  if (def.board) {
    board = PROPS.board(def.board); board.position.set(...def.board.pos); if (def.board.rot) board.rotation.y = def.board.rot; group.add(board);
  }
  let doors = {}, lights = [];
  if (def.build) ({ doors = {}, lights = [] } = def.build(group));
  return { group, sky: def.sky, board, hasBackdrop: !!def.paint || !!def.build, doors, lights, mood: def.mood || 'day' };
}
