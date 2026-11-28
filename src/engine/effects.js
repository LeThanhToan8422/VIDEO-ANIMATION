// Lớp hiệu ứng 2D vẽ đè lên khung hình: biểu tượng cảm xúc, phụ đề, tiêu đề, chuyển cảnh...
import { drawHeart, drawStar } from './face.js';

const INK = '#2a1d17';
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const backOut = x => { const c = 1.70158; x = clamp(x, 0, 1) - 1; return 1 + (c + 1) * x * x * x + c * x * x; };

export const EMOTE_TYPES = ['!', '?', '?!', 'heart', 'anger', 'sweat', 'sparkle', 'zzz', 'music', 'idea', 'dots', 'gloom', 'star', 'gas', 'gasbig', 'stink'];
const EMOTE_ALIAS = { tim: 'heart', gian: 'anger', mohoi: 'sweat', lapanh: 'sparkle', ngu: 'zzz', nhac: 'music', ytuong: 'idea', bacham: 'dots', '...': 'dots', uam: 'gloom', sao: 'star', khi: 'gas', ram: 'gas', ramto: 'gasbig', boc: 'stink', mui: 'stink' };

/** Vẽ biểu tượng cảm xúc trên đầu. x,y = điểm đỉnh đầu trên màn hình, s = cỡ, age = tuổi (s), life = thời lượng */
export function drawEmote(g, type, x, y, s, age, life) {
  type = EMOTE_ALIAS[type] || type;
  if (type === 'gas' || type === 'gasbig') return drawGas(g, x, y, s * (type === 'gasbig' ? 1.7 : 1), age, life);
  const k = backOut(age / 0.28) * clamp((life - age) / 0.3, 0, 1);
  if (k <= 0.01) return;
  g.save(); g.translate(x + s * 0.9, y - s * 0.6 + Math.sin(age * 5) * s * 0.06); g.scale(k, k);
  g.lineJoin = 'round'; g.lineCap = 'round'; g.strokeStyle = INK; g.lineWidth = s * 0.09;
  const text = (txt, color, size = 1.3) => {
    g.font = `900 ${s * size}px "Arial Black",Impact,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = s * 0.16; g.strokeText(txt, 0, 0); g.fillStyle = color; g.fillText(txt, 0, 0);
  };
  switch (type) {
    case '!': text('!', '#ff5a4a'); break;
    case '?': text('?', '#5ab0ff'); break;
    case '?!': text('?!', '#ffb02e', 1.1); break;
    case 'heart': drawHeart(g, 0, 0, s * 0.55, '#ff5a7a', INK); drawHeart(g, s * 0.7, -s * 0.5, s * 0.3, '#ff8aa0', INK); break;
    case 'anger': g.strokeStyle = '#e8412e'; g.lineWidth = s * 0.16;
      for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { g.beginPath(); g.moveTo(a * s * 0.15, b * s * 0.6); g.quadraticCurveTo(a * s * 0.15, b * s * 0.15, a * s * 0.6, b * s * 0.15); g.stroke(); } break;
    case 'sweat': g.fillStyle = '#bfe6ff'; g.beginPath(); g.moveTo(0, -s * 0.6); g.quadraticCurveTo(s * 0.45, s * 0.1, 0, s * 0.4); g.quadraticCurveTo(-s * 0.45, s * 0.1, 0, -s * 0.6); g.fill(); g.stroke(); break;
    case 'sparkle': drawStar(g, 0, 0, s * 0.5, age, '#fff3a0', INK); drawStar(g, s * 0.65, -s * 0.45, s * 0.25, age, '#fff3a0', INK); drawStar(g, -s * 0.55, -s * 0.5, s * 0.2, age, '#fff3a0', INK); break;
    case 'star': drawStar(g, 0, 0, s * 0.55, age, '#ffd34d', INK); break;
    case 'zzz': g.rotate(-0.2); for (let i = 0; i < 3; i++) { g.save(); g.translate(i * s * 0.45, -i * s * 0.45); text('Z', '#cfe3ff', 0.6 + i * 0.25); g.restore(); } break;
    case 'music': g.fillStyle = INK; g.beginPath(); g.ellipse(-s * 0.2, s * 0.35, s * 0.2, s * 0.15, -0.4, 0, 7); g.fill();
      g.beginPath(); g.moveTo(-s * 0.02, s * 0.35); g.lineTo(-s * 0.02, -s * 0.5); g.quadraticCurveTo(s * 0.3, -s * 0.35, s * 0.35, -s * 0.05); g.stroke(); break;
    case 'idea': g.fillStyle = '#ffe36b'; g.beginPath(); g.arc(0, -s * 0.1, s * 0.42, 0, 7); g.fill(); g.stroke();
      g.fillStyle = '#c9c4bc'; g.beginPath(); g.rect(-s * 0.18, s * 0.28, s * 0.36, s * 0.25); g.fill(); g.stroke();
      for (let i = 0; i < 5; i++) { const a = -Math.PI / 2 + (i - 2) * 0.5; g.beginPath(); g.moveTo(Math.cos(a) * s * 0.58, -s * 0.1 + Math.sin(a) * s * 0.58); g.lineTo(Math.cos(a) * s * 0.8, -s * 0.1 + Math.sin(a) * s * 0.8); g.stroke(); } break;
    case 'dots': g.fillStyle = '#fff'; g.beginPath(); g.ellipse(0, 0, s * 0.85, s * 0.5, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = INK; for (let i = -1; i <= 1; i++) { if (age * 3 % 3 >= i + 1) { g.beginPath(); g.arc(i * s * 0.3, 0, s * 0.09, 0, 7); g.fill(); } } break;
    case 'gloom': g.strokeStyle = '#6a5a8a'; g.lineWidth = s * 0.08; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(i * s * 0.22 - s * 0.9, -s * 0.3); g.lineTo(i * s * 0.22 - s * 0.9, s * 0.5 + (i % 2) * s * 0.2); g.stroke(); } break;
    case 'stink': g.strokeStyle = '#7fbf3f'; g.lineWidth = s * 0.11; for (let i = -1; i <= 1; i++) { g.beginPath(); for (let j = 0; j <= 12; j++) { const yy = s * 0.6 - j * s * 0.11 - (age * s * 0.8) % (s * 0.3), xx = i * s * 0.38 - s * 0.9 + Math.sin(j * 0.9 + age * 6 + i) * s * 0.1; j ? g.lineTo(xx, yy) : g.moveTo(xx, yy); } g.stroke(); } break;
    default: text(type.slice(0, 3), '#fff', 0.9);
  }
  g.restore();
}

function wrap(g, text, maxW) {
  const words = text.split(' '), lines = []; let cur = '';
  for (const w of words) { const t = cur ? cur + ' ' + w : w; if (g.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur); return lines;
}

/** Phụ đề. style: 'shorts' (chữ to hiện dần) | 'subtitle' (phụ đề thường) */
export function drawCaption(g, W, H, { text, style, name, nameColor, loud, progress, italic, offscreen }) {
  if (!text) return; text = text.replace(/\*/g, ''); // dấu nhấn giọng *...* chỉ dành cho máy đọc
  const vertical = H > W;
  g.save(); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
  if (style === 'subtitle') {
    const fs = vertical ? H * 0.026 : H * 0.044;
    g.font = `${italic ? 'italic ' : ''}700 ${fs}px "Segoe UI","Arial",sans-serif`;
    if (offscreen) { text = `“${text}”`; }
    const full = name ? `${name}: ${text}` : text;
    const lines = wrap(g, full, W * 0.86), lh = fs * 1.25; let y = H * (vertical ? 0.86 : 0.93) - (lines.length - 1) * lh;
    for (const l of lines) {
      g.lineWidth = fs * 0.22; g.strokeStyle = 'rgba(20,14,10,.92)'; g.strokeText(l, W / 2, y); g.fillStyle = offscreen ? '#c9d6ff' : italic ? '#ece6dc' : '#fff'; g.fillText(l, W / 2, y);
      if (name && l.startsWith(name + ':')) { // tô màu tên người nói
        const wFull = g.measureText(l).width, wName = g.measureText(name + ':').width;
        g.textAlign = 'left'; g.fillStyle = nameColor || '#ffd34d'; g.fillText(name + ':', W / 2 - wFull / 2, y); g.textAlign = 'center';
      }
      y += lh;
    }
  } else {
    const fs = (vertical ? H * 0.036 : H * 0.06) * (loud > 0 ? 1.18 : loud < 0 ? 0.85 : 1);
    g.font = `900 ${fs}px "Arial Black",Impact,sans-serif`;
    let words = text.split(/\s+/), n = Math.max(1, Math.ceil(words.length * clamp(progress, 0, 1)));
    if (style === 'tun' && words.length > 7) { const CH = 7, ci = Math.min(Math.ceil(words.length / CH) - 1, Math.floor((n - 1) / CH)); words = words.slice(ci * CH, ci * CH + CH); n = Math.min(words.length, n - ci * CH); } // chia cụm ~7 chữ cho khỏi che hình
    const shown = words.slice(0, n).join(' ')[style === 'tun' ? 'toString' : 'toUpperCase']();
    const lines = wrap(g, shown, W * 0.86), lh = fs * 1.15; let y = H * (vertical ? 0.84 : 0.88) - (lines.length - 1) * lh;
    if (loud > 0) g.translate(Math.sin(progress * 80) * fs * 0.03, 0);
    for (const l of lines) { g.lineWidth = fs * 0.26; g.strokeStyle = INK; g.strokeText(l, W / 2, y); g.fillStyle = loud > 0 || style === 'tun' ? '#ffe14d' : '#fff'; g.fillText(l, W / 2, y); y += lh; }
  }
  g.restore();
}

export function drawTitle(g, W, H, { text, sub }, age, life) {
  const vertical = H > W, k = backOut(age / 0.4) * clamp((life - age) / 0.35, 0, 1);
  if (k <= 0.01) return;
  const fs = vertical ? W * 0.085 : H * 0.1;
  g.save(); g.translate(W / 2, H * 0.42); g.rotate(-0.03); g.scale(k, k);
  g.font = `900 ${fs}px "Arial Black",Impact,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const lines = wrap(g, text.toUpperCase(), W * 0.8), lh = fs * 1.1;
  const bw = Math.max(...lines.map(l => g.measureText(l).width)) + fs * 1.2, bh = lines.length * lh + fs * 0.7 + (sub ? fs * 0.7 : 0);
  g.fillStyle = '#fff6df'; g.strokeStyle = INK; g.lineWidth = fs * 0.1; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, fs * 0.3); g.fill(); g.stroke();
  let y = -bh / 2 + fs * 0.35 + lh / 2;
  for (const l of lines) { g.lineWidth = fs * 0.2; g.strokeText(l, 0, y); g.fillStyle = '#ffcc33'; g.fillText(l, 0, y); y += lh; }
  if (sub) { g.font = `800 ${fs * 0.45}px "Segoe UI",sans-serif`; g.fillStyle = INK; g.fillText(sub, 0, y + fs * 0.05); }
  g.restore();
}

export function drawTransition(g, W, H, { type, color }, u) {
  const c = 1 - Math.abs(2 * u - 1); // 0 -> 1 -> 0
  g.save(); g.fillStyle = color || '#1a1411';
  if (type === 'iris') {
    const R = Math.hypot(W, H) / 2 * (1 - c);
    g.beginPath(); g.rect(0, 0, W, H); g.arc(W / 2, H * 0.45, Math.max(0, R), 0, Math.PI * 2, true); g.fill('evenodd');
    if (R > 1) { g.strokeStyle = INK; g.lineWidth = H * 0.012; g.beginPath(); g.arc(W / 2, H * 0.45, R, 0, 7); g.stroke(); }
  } else if (type === 'wipe') {
    if (u < 0.5) g.fillRect(0, 0, W * u * 2, H); else g.fillRect(W * (u * 2 - 1), 0, W * (2 - u * 2), H);
  } else { g.globalAlpha = c; g.fillRect(0, 0, W, H); }
  g.restore();
}

export function drawFlash(g, W, H, u) { g.save(); g.globalAlpha = Math.pow(1 - u, 2) * 0.9; g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.restore(); }

export function drawSpeedlines(g, W, H, u, frame) {
  let s = (frame * 7919) >>> 0; const rnd = () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
  const cx = W / 2, cy = H * 0.45, R = Math.hypot(W, H), r0 = Math.min(W, H) * 0.36;
  g.save(); g.globalAlpha = Math.min(1, (1 - Math.abs(2 * u - 1)) * 2.5) * 0.85; g.fillStyle = INK;
  for (let i = 0; i < 90; i++) {
    const a = rnd() * Math.PI * 2, w = 0.004 + rnd() * 0.01, r1 = r0 * (1 + rnd() * 0.5);
    g.beginPath(); g.moveTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1);
    g.lineTo(cx + Math.cos(a - w) * R, cy + Math.sin(a - w) * R); g.lineTo(cx + Math.cos(a + w) * R, cy + Math.sin(a + w) * R); g.fill();
  }
  g.restore();
}

/** Đám khí "rắm": các cục mây xanh vàng nở dần, trôi ra sau, kèm chữ tượng thanh. x,y = vị trí hông trên màn hình */
const GAS_WORDS = ['PỪUU', 'XỊTT', 'BỤP!', 'PỌT', 'BRỪMM'];
export function drawGas(g, x, y, s, age, life) {
  const fade = clamp((life - age) / 0.6, 0, 1), grow = clamp(age / 0.5, 0, 1);
  if (fade <= 0.01) return;
  g.save(); g.translate(x, y); g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = s * 0.06;
  for (let i = 0; i < 9; i++) {
    const a = i * 2.4, d = s * (0.25 + 0.16 * i) * (0.4 + grow * 0.9 + age * 0.15);
    const cx = Math.cos(a) * d * 0.6 + s * 0.15 * i * 0.4, cy = Math.sin(a) * d * 0.35 - age * s * 0.25 * (i % 3 + 1) * 0.3;
    const r = s * (0.32 + (i % 3) * 0.1) * (0.5 + grow * 0.6);
    g.globalAlpha = 0.75 * fade; g.fillStyle = ['#a9d65a', '#c9e27a', '#8fc24a'][i % 3];
    g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.globalAlpha = 0.5 * fade; g.stroke();
  }
  g.globalAlpha = fade; const k = backOut(age / 0.25);
  g.save(); g.rotate(-0.18); g.scale(k, k); g.font = `900 ${s * 0.75}px "Arial Black",Impact,sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const w = GAS_WORDS[Math.floor(life * 7) % GAS_WORDS.length]; g.lineWidth = s * 0.14; g.strokeText(w, s * 0.4, -s * 0.9); g.fillStyle = '#f2ff7a'; g.fillText(w, s * 0.4, -s * 0.9); g.restore();
  g.restore();
}
/** Sương xanh phủ màn hình ("nhiễm phóng xạ") */
export function drawGasFog(g, W, H, u) {
  const a = Math.sin(Math.PI * clamp(u, 0, 1)) * 0.5; if (a <= 0) return;
  const gr = g.createRadialGradient(W / 2, H / 2, H * 0.1, W / 2, H / 2, H * 0.9); gr.addColorStop(0, `rgba(170,220,90,${a * 0.5})`); gr.addColorStop(1, `rgba(110,170,40,${a})`);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
}
