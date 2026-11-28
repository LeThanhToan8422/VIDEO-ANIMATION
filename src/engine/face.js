// Vẽ khuôn mặt 2D lên canvas, canvas này được dán lên mảnh cầu phía trước đầu.
// Toạ độ logic 1024x896 phủ kinh độ ±60°, vĩ độ +45°..-60° của đầu.
export const FACE = { W: 1024, H: 896, LON: 120, TOP: 45, LAT: 105, SCALE: 1.5 };
const S = FACE.W / FACE.LON; // px mỗi độ

const lerp = (a, b, t) => a + (b - a) * t;

/**
 * style: { eyes:'lidded'|'round'|'dot'|'big', lashes, brows:'none'|'thin'|'thick', browColor,
 *          glasses:null|'round'|'square', mustache:null|color, freckles, cheekLines }
 */
export function drawFace(g, F, style, time) {
  const cv = g.canvas;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
  g.setTransform(FACE.SCALE, 0, 0, FACE.SCALE, 0, 0);
  g.lineCap = 'round'; g.lineJoin = 'round';
  const bgc = style.browCtx; if (bgc) { bgc.setTransform(1, 0, 0, 1, 0, 0); bgc.clearRect(0, 0, bgc.canvas.width, bgc.canvas.height); bgc.setTransform(FACE.SCALE, 0, 0, FACE.SCALE, 0, 0); bgc.lineCap = 'round'; bgc.lineJoin = 'round'; }
  const ink = style.ink || '#3a2620', bold = !!style.bold, cx = FACE.W / 2, cy = FACE.TOP * S, lx = F.lookX * S, ly = -F.lookY * S;
  const mature = !!style.mature, EX = (mature ? 27 : bold ? 27 : 24) * (style.eyeSpread || 1);
  const EY = bold ? -2 : 4; // độ cao mắt (độ)
  const LW = bold ? 1.35 : 1; // nét mặt dày hơn cho kiểu bold
  if (mature) { const k = 0.8, py = cy + 10 * S; g.translate(cx, py); g.scale(k, k); g.translate(-cx, -py); } // mặt người lớn: nét nhỏ, gọn
  if (style.zoom) { const k = style.zoom, py = cy + (style.zoomY ?? 4) * S; g.translate(cx, py); g.scale(k, k); g.translate(-cx, -py); } // cục bột: mắt + miệng to, chiếm gần hết mặt
  if (style.faceUp) g.translate(0, -style.faceUp * S); // đẩy cả mặt lên (cục bột: nửa dưới quả cầu đầu nằm trong thân)
  if (style.animal) { // mặt con vật: mảng mắt (gấu trúc), vằn trán (mèo vằn), lông má (cáo), mõm sáng quanh mũi-miệng
    const A = style.animal;
    if (A.cheeks) for (const sd of [-1, 1]) { g.fillStyle = A.cheeks; g.beginPath(); g.moveTo(cx + sd * 175, cy + 8 * S); g.quadraticCurveTo(cx + sd * 300, cy + 11 * S, cx + sd * 330, cy + 23 * S); g.quadraticCurveTo(cx + sd * 250, cy + 22 * S, cx + sd * 150, cy + 30 * S); g.closePath(); g.fill(); }
    if (A.patch) for (const sd of [-1, 1]) { g.fillStyle = A.patch; g.beginPath(); g.ellipse(cx + sd * EX * S, cy + EY * S + 10, 80, 100, sd * 0.5, 0, Math.PI * 2); g.fill(); }
    if (A.pouch) for (const sd of [-1, 1]) { g.fillStyle = A.pouch; g.beginPath(); g.ellipse(cx + sd * 215, cy + 15 * S, 120, 100, 0, 0, Math.PI * 2); g.fill(); } // má phồng (hamster)
    if (A.blaze) { g.fillStyle = A.blaze; g.beginPath(); g.moveTo(cx - 40, cy - 22 * S); g.quadraticCurveTo(cx, cy - 26 * S, cx + 40, cy - 22 * S); g.lineTo(cx + 110, cy + 14 * S); g.lineTo(cx - 110, cy + 14 * S); g.closePath(); g.fill(); } // vệt trắng giữa mặt
    if (A.muzzle) { const mk = A.muzzleK || 1, mw = A.pet ? 150 : 132, mh = A.pet ? 96 : 82; g.fillStyle = A.muzzle; g.beginPath(); g.ellipse(cx, cy + 14.5 * S, mw * mk, mh * mk, 0, 0, Math.PI * 2); g.fill(); }
    if (A.stripes) { g.strokeStyle = A.stripes; g.lineCap = 'round'; for (const [dx, len, w] of [[-62, 62, 17], [0, 80, 20], [62, 62, 17]]) { g.lineWidth = w; g.beginPath(); g.moveTo(cx + dx, cy - 15 * S); g.quadraticCurveTo(cx + dx * 0.9, cy - 15 * S + len * 0.5, cx + dx * 0.7, cy - 15 * S + len); g.stroke(); } }
  }
  const es = style.eyes || 'lidded';
  const sz = (bold ? { lidded: [70, 90], round: [62, 76], dot: [42, 50], big: [74, 94] } : { lidded: [27, 37], round: [27, 33], dot: [17, 20], big: [33, 42] })[es] || [27, 37];
  const lidOff = es === 'lidded' ? 0 : -0.38;
  const lid = Math.max(0, F.lid + lidOff);
  const browAlways = style.brows && style.brows !== 'none';

  for (const side of [-1, 1]) {
    const bx = cx + side * EX * S, by0 = cy + EY * S;
    const ex = bx + lx, ey = by0 + ly;
    const rx = sz[0] * F.eyeScale, ryFull = sz[1] * F.eyeScale, ry = ryFull * F.eyeOpen;
    const closed = Math.max(F.happyEyes, side === 1 ? F.wink : 0);
    g.strokeStyle = ink; g.fillStyle = ink;

    if (F.xeyes > 0.5) { // mắt chữ X (chết / sốc tới hồn lìa khỏi xác)
      const k = (bold ? 44 : 24) * F.eyeScale; g.lineWidth = 17 * LW; g.strokeStyle = bold ? '#141414' : ink; g.beginPath();
      g.moveTo(ex - k, ey - k); g.lineTo(ex + k, ey + k); g.moveTo(ex + k, ey - k); g.lineTo(ex - k, ey + k); g.stroke();
    } else if (F.blank > 0.5) { // mắt trắng dã phát sáng, không con ngươi (kinh dị)
      g.save(); g.shadowColor = '#fff7c8'; g.shadowBlur = 40; g.fillStyle = '#fffbe8'; g.strokeStyle = '#141414'; g.lineWidth = 9 * LW;
      g.beginPath(); g.ellipse(ex, ey + 6, rx * 1.05, ryFull * 0.62, side * -0.18, 0, Math.PI * 2); g.fill(); g.restore(); g.stroke();
    } else if (F.melt > 0.5) { // mắt chảy nhão: tròng đen kéo dài xuống, nhỏ giọt
      const dr = 60 + Math.sin(time * 2 + side) * 10;
      g.fillStyle = bold ? '#141414' : ink; g.beginPath(); g.ellipse(ex, ey, rx * 0.95, ryFull * 0.9, side * 0.25, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.moveTo(ex - rx * 0.5, ey + 20); g.quadraticCurveTo(ex - rx * 0.3, ey + ryFull + dr, ex, ey + ryFull + dr + 18);
      g.quadraticCurveTo(ex + rx * 0.3, ey + ryFull + dr, ex + rx * 0.5, ey + 20); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex - rx * 0.3, ey - ryFull * 0.3, rx * 0.28, ryFull * 0.22, 0, 0, Math.PI * 2); g.fill();
    } else if (F.heart > 0.5) drawHeart(g, ex, ey, 34 * F.eyeScale * (1 + 0.06 * Math.sin(time * 10)));
    else if (F.spiral > 0.5) drawSpiral(g, ex, ey, 34, time * 6 * side, ink);
    else if (F.star > 0.5) drawStar(g, ex, ey, 36, time);
    else if (F.squeeze > 0.5) { // mắt nhắm chặt > <
      g.lineWidth = 12 * LW; g.beginPath();
      g.moveTo(ex - side * 30, ey - 22); g.lineTo(ex + side * 22, ey); g.lineTo(ex - side * 30, ey + 22); g.stroke();
    } else if (closed > 0.5) { // mắt cười ^ ^
      { const k = bold ? 1.5 : 1; g.lineWidth = 12 * LW; g.beginPath(); g.moveTo(ex - 32 * k, ey + 10 * k); g.quadraticCurveTo(ex, ey - 34 * k, ex + 32 * k, ey + 10 * k); g.stroke(); }
    } else if (F.shock > 0.5) { // mắt trắng con ngươi nhỏ
      g.fillStyle = '#fff'; g.lineWidth = 9 * LW; g.strokeStyle = bold ? '#141414' : ink;
      g.beginPath(); g.ellipse(ex, ey, rx * 1.25, ryFull * 1.15, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      if (F.bloodshot > 0.05) { // gân máu: các nét đỏ mảnh từ mép tròng vào trong
        g.save(); g.globalAlpha = Math.min(1, F.bloodshot) * 0.8; g.strokeStyle = '#d0443a'; g.lineWidth = 3.5;
        const ER = rx * 1.25, EH = ryFull * 1.15;
        for (const a0 of [0.35, 1.1, 2.2, 2.9, 3.7, 4.4, 5.4]) { const a = a0 + side * 0.2, x0 = ex + Math.cos(a) * ER * 0.95, y0 = ey + Math.sin(a) * EH * 0.95;
          const x1 = ex + Math.cos(a) * ER * 0.55, y1 = ey + Math.sin(a) * EH * 0.55;
          g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo((x0 + x1) / 2 + Math.sin(a * 3) * 8, (y0 + y1) / 2 + Math.cos(a * 3) * 8, x1, y1); g.stroke(); }
        g.restore();
      }
      const pr = (bold ? 20 : 7) * (1 - 0.3 * Math.min(1, F.bloodshot)), jit = F.bloodshot > 0.05 ? 5 : 2; // kinh hãi: con ngươi nhỏ, run mạnh
      const pxx = ex + Math.sin(time * 40) * jit, pyy = ey + Math.cos(time * 33) * jit * 0.6;
      g.fillStyle = bold ? '#141414' : ink; g.beginPath(); g.arc(pxx, pyy, pr, 0, Math.PI * 2); g.fill();
      if (bold) { g.fillStyle = '#fff'; g.beginPath(); g.arc(pxx - pr * 0.35, pyy - pr * 0.35, pr * 0.32, 0, Math.PI * 2); g.fill(); }
    } else if (ry < 6) { // chớp mắt
      g.lineWidth = 11 * LW; g.beginPath(); g.moveTo(ex - 30, ey + 4); g.quadraticCurveTo(ex, ey + 12, ex + 30, ey + 4); g.stroke();
    } else {
      const tilt = F.lidTilt * 34, lidY = ey - ry + lid * 2 * ry;
      const innerX = ex - side * (rx + 24), outerX = ex + side * (rx + 24);
      g.save(); g.beginPath();
      g.moveTo(innerX, lidY + tilt); g.lineTo(outerX, lidY - tilt); g.lineTo(outerX, ey + ry + 30); g.lineTo(innerX, ey + ry + 30);
      g.closePath(); g.clip();
      if (bold && es !== 'dot') { // mắt có chiều sâu: tròng màu, con ngươi, 2 điểm sáng (mắt "sống")
        const ec = style.eyeColor || '#3a2618';
        const ig = g.createRadialGradient(ex - rx * 0.15, ey + ry * 0.35, rx * 0.1, ex, ey, Math.max(rx, ry) * 1.05);
        ig.addColorStop(0, shade(ec, 1.9)); ig.addColorStop(0.55, ec); ig.addColorStop(1, '#0d0806');
        g.fillStyle = ig; g.beginPath(); g.ellipse(ex, ey, rx, ry, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = '#0b0705'; g.beginPath(); g.ellipse(ex + lx * 0.04, ey + ry * 0.05, rx * 0.5, ry * 0.52, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(ex - rx * 0.32, ey - ry * 0.38, rx * 0.3, ry * 0.26, -0.5, 0, Math.PI * 2); g.fill();
        g.globalAlpha = 0.85; g.beginPath(); g.arc(ex + rx * 0.34, ey + ry * 0.36, rx * 0.12, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
      } else {
        g.beginPath(); g.ellipse(ex, ey, rx, ry, 0, 0, Math.PI * 2); g.fill();
        if (style.bean && es === 'dot') { // mắt chấm có điểm sáng: 1 chấm lớn + 1 chấm nhỏ (mắt "sống")
          g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(ex - rx * 0.28 + lx * 0.05, ey - ry * 0.3, rx * 0.3, ry * 0.27, -0.3, 0, Math.PI * 2); g.fill();
          g.globalAlpha = 0.8; g.beginPath(); g.arc(ex + rx * 0.35, ey + ry * 0.38, rx * 0.12, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
        }
      }
      if (es !== 'dot' && !bold) {
        g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex + 2, ey - ry * 0.42, 7 * F.eyeScale * (es === 'big' ? 1.4 : 1), 8 * F.eyeScale * (es === 'big' ? 1.4 : 1), 0, 0, Math.PI * 2); g.fill();
        if (es === 'big') { g.beginPath(); g.arc(ex - 10, ey + ry * 0.35, 4.5, 0, Math.PI * 2); g.fill(); }
      }
      g.restore();
      if (bold && es !== 'dot' && lid <= 0.06 && ry > 20) { // viền mí trên: nét cong dày, vuốt nhẹ ra đuôi mắt
        g.strokeStyle = '#120c0a'; g.lineWidth = 11; g.beginPath();
        g.moveTo(ex - side * rx * 1.02, ey - ry * 0.15); g.quadraticCurveTo(ex - side * rx * 0.2, ey - ry * 1.28, ex + side * rx * 1.08, ey - ry * 0.48);
        g.lineTo(ex + side * (rx * 1.32), ey - ry * 0.72); g.stroke();
      }
      if (lid > 0.06) {
        const x0 = ex - rx - 10, x1 = ex + rx + 10, yAt = x => lidY + tilt - 2 * tilt * ((x - innerX) / (outerX - innerX));
        g.lineWidth = 10 * LW; g.beginPath(); g.moveTo(x0, yAt(x0)); g.lineTo(x1, yAt(x1)); g.stroke();
      }
      if (mature) { // nếp mí trên
        g.save(); g.globalAlpha = 0.5; g.lineWidth = 6; g.beginPath();
        g.moveTo(ex - rx * 1.05, ey - ryFull * 0.75); g.quadraticCurveTo(ex, ey - ryFull * 1.55, ex + rx * 1.15, ey - ryFull * 0.8); g.stroke(); g.restore();
      }
      if (style.lashes) {
        g.lineWidth = 7; const top = lid > 0.06 ? lidY - tilt * side : ey - ry;
        g.beginPath(); g.moveTo(ex + side * rx * 0.7, top + 4); g.lineTo(ex + side * (rx + 14), top - 10);
        g.moveTo(ex + side * rx * 0.25, top); g.lineTo(ex + side * (rx * 0.4 + 6), top - 16); g.stroke();
      }
    }

    if (F.teary > 0.05 && F.squeeze <= 0.5 && closed <= 0.5 && F.xeyes <= 0.5) {
      const tr = F.shock > 0.5 ? rx * 1.25 : rx, th = F.shock > 0.5 ? ryFull * 1.15 : Math.max(ry, 8), k = Math.min(1, F.teary);
      g.save(); g.beginPath(); g.ellipse(ex, ey, tr * 1.02, th * 1.02, 0, 0, Math.PI * 2); g.clip();
      const lvl = ey + th * (0.15 - 0.1 * Math.sin(time * 3)); // mặt nước dâng/hạ nhẹ
      g.globalAlpha = 0.62 * k; g.fillStyle = '#8fd0ff'; g.beginPath(); g.moveTo(ex - tr * 1.2, lvl);
      for (let i = 0; i <= 10; i++) { const x = ex - tr * 1.2 + i * tr * 0.24; g.lineTo(x, lvl + Math.sin(i * 1.3 + time * 7) * 4); }
      g.lineTo(ex + tr * 1.2, ey + th * 1.3); g.lineTo(ex - tr * 1.2, ey + th * 1.3); g.closePath(); g.fill();
      g.globalAlpha = 0.95 * k; g.strokeStyle = '#ffffff'; g.lineWidth = 6; g.beginPath(); g.moveTo(ex - tr * 0.5, lvl + 6); g.quadraticCurveTo(ex, lvl + 14, ex + tr * 0.45, lvl + 4); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ex + tr * 0.3, ey - th * 0.45, tr * 0.22, th * 0.17, 0.4, 0, Math.PI * 2); g.fill(); // ánh ướt
      g.restore(); g.globalAlpha = 1;
      // giọt treo ở mi dưới, phồng dần rồi rơi
      const cyc = (time * 0.9 + (side > 0 ? 0.4 : 0)) % 1, dsz = 10 + 14 * Math.min(1, cyc * 1.6), dy = cyc > 0.75 ? (cyc - 0.75) * 260 : 0;
      g.globalAlpha = k * (cyc > 0.92 ? (1 - cyc) / 0.08 : 1); drawDrop(g, ex + side * tr * 0.55, ey + th * 0.95 + dsz * 0.6 + dy, dsz, '#9fd6ff', bold ? '#141414' : ink); g.globalAlpha = 1;
    }
    // lông mày
    const browA = browAlways ? 1 : Math.min(1, F.brow);
    if (browA > 0.03) { const g0 = g; { const g = bgc || g0;
      g.globalAlpha = browA; g.strokeStyle = style.browColor || ink;
      g.lineWidth = style.brows === 'thick' ? 17 : 10;
      const byy = by0 + ly - sz[1] * F.eyeScale - (bold ? 26 : 30) - F.browY * 22 - (side === 1 ? F.browAsym * 22 : 0), bt = F.browTilt * (bold ? 30 : 22);
      if (bold) { // lông mày đậm, vuốt nhọn về đuôi
        g.fillStyle = style.browColor || ink; const w = 70, x0 = ex - side * w, x1 = ex + side * w;
        g.beginPath(); g.moveTo(x0, byy + bt - 13); g.quadraticCurveTo(ex, byy - 22, x1, byy - bt - 2);
        g.quadraticCurveTo(ex, byy + 2, x0, byy + bt + 13); g.closePath();
        if (bgc) { g.strokeStyle = style.skin || '#f4d9bf'; g.lineWidth = 9; g.stroke(); } // viền màu da: lông mày nổi trên tóc tối
        g.fill();
              } else { g.beginPath(); g.moveTo(ex - side * 32, byy + bt); g.quadraticCurveTo(ex, byy - 8, ex + side * 32, byy - bt); g.stroke(); }
      g.globalAlpha = 1; g.strokeStyle = ink;
    } }
    if (F.cheek > 0.03 && style.cheekLines !== false) {
      g.globalAlpha = Math.min(1, F.cheek); g.strokeStyle = '#6e5143'; g.lineWidth = 6;
      for (const [dx, dy, l] of [[62, 14, 20], [68, 30, 16]]) { const x = bx + lx + side * dx, y = ey + dy; g.beginPath(); g.moveTo(x, y); g.lineTo(x + side * l, y - 5); g.stroke(); }
      g.globalAlpha = 1;
    }
    if (style.freckles) {
      g.fillStyle = 'rgba(150,95,70,.6)';
      for (const [dx, dy] of [[0, 62], [22, 70], [-18, 74], [10, 84]]) { g.beginPath(); g.arc(bx + side * (20 + dx), by0 + dy, 4, 0, 7); g.fill(); }
    }
    if (F.whisker > 0.05) { // ria mèo / nét má kiểu meme
      g.globalAlpha = Math.min(1, F.whisker); g.strokeStyle = bold ? '#141414' : ink; g.lineWidth = 6;
      for (const [dy, dl] of [[44, 0], [56, 10]]) { g.beginPath(); g.moveTo(bx + side * 40, by0 + dy); g.lineTo(bx + side * (130 + dl), by0 + dy - 4); g.stroke(); }
      g.globalAlpha = 1;
    }
    const blushV = Math.max(F.blush, bold ? (style.blushBase ?? 0.18) : 0);
    if (blushV > 0.03) {
      const b = Math.min(1.3, blushV);
      g.fillStyle = `rgba(240,128,120,${0.32 * b})`; g.beginPath(); g.ellipse(bx + side * 18, by0 + 66, 48, 22, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = `rgba(200,90,85,${Math.min(1, 0.7 * b)})`; g.lineWidth = 5;
      if (!bold) for (let i = -1; i <= 1; i++) { const x = bx + side * 18 + i * 20; g.beginPath(); g.moveTo(x + 8, by0 + 56); g.lineTo(x - 6, by0 + 76); g.stroke(); }
    }
    if (F.tear > 0.05) {
      const tx = ex + side * 14, ty = ey + ryFull + 12 + ((time * 60) % 40) * F.tear;
      g.globalAlpha = Math.min(1, F.tear); drawDrop(g, tx, ty, 14, '#9fd6ff', ink); g.globalAlpha = 1;
    }
    if (F.tearStream > 0.05) { // dòng nước mắt kiểu anime
      g.globalAlpha = Math.min(1, F.tearStream);
      const w = 22 + Math.sin(time * 12) * 3;
      g.fillStyle = '#9fd6ff'; g.strokeStyle = ink; g.lineWidth = 5;
      g.beginPath(); g.moveTo(ex - w / 2, ey + 18); g.lineTo(ex + w / 2, ey + 18); g.lineTo(ex + w / 2 + 6, FACE.H); g.lineTo(ex - w / 2 - 6, FACE.H); g.closePath();
      g.fill(); g.stroke(); g.globalAlpha = 1;
    }
  }

  drawExtras(g, F, style, { cx, cy, EX, EY, bold, ink, sz });
  if (F.shades > 0.5) { // kính râm "ngầu" đè lên mắt
    const y = cy + EY * S - 4, w = (bold ? 118 : 56), h = (bold ? 86 : 42);
    g.fillStyle = '#111'; g.strokeStyle = '#111'; g.lineWidth = 14;
    for (const sd of [-1, 1]) { const x = cx + sd * EX * S; g.beginPath(); g.moveTo(x - w, y - h * 0.6); g.lineTo(x + w, y - h * 0.6); g.lineTo(x + w * 0.8, y + h * 0.7); g.quadraticCurveTo(x, y + h * 1.1, x - w * 0.8, y + h * 0.7); g.closePath(); g.fill();
      g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.moveTo(x - w * 0.6, y - h * 0.4); g.lineTo(x - w * 0.25, y - h * 0.4); g.lineTo(x - w * 0.55, y + h * 0.4); g.lineTo(x - w * 0.8, y + h * 0.4); g.closePath(); g.fill(); g.fillStyle = '#111'; }
    g.beginPath(); g.moveTo(cx - EX * S + w, y - h * 0.4); g.lineTo(cx + EX * S - w, y - h * 0.4); g.stroke();
  }

  if (style.animal && style.animal.nose) { // mũi con vật: tam giác (mèo/thỏ), tròn (chó/gấu), mõm heo
    const A = style.animal, nx = cx + lx * 0.5, ny = cy + 9 * S + ly * 0.45, kind = A.noseShape || 'round';
    g.fillStyle = A.nose; g.strokeStyle = 'rgba(40,24,22,.85)'; g.lineWidth = 6; g.lineJoin = 'round';
    if (kind === 'pig') {
      g.beginPath(); g.ellipse(nx, ny + 22, 66, 46, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = 'rgba(120,40,55,.8)'; for (const sd of [-1, 1]) { g.beginPath(); g.ellipse(nx + sd * 22, ny + 22, 8, 14, 0, 0, Math.PI * 2); g.fill(); }
    } else if (kind === 'tri') {
      g.beginPath(); g.moveTo(nx - 24, ny); g.quadraticCurveTo(nx, ny - 8, nx + 24, ny); g.quadraticCurveTo(nx + 18, ny + 18, nx, ny + 26); g.quadraticCurveTo(nx - 18, ny + 18, nx - 24, ny); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(40,24,22,.8)'; g.lineWidth = 5; g.beginPath(); g.moveTo(nx, ny + 26); g.lineTo(nx, ny + 44); g.stroke(); // rãnh mép trên
    } else { g.beginPath(); g.ellipse(nx, ny + 8, 30, 21, 0, 0, Math.PI * 2); g.fill(); g.stroke(); g.fillStyle = 'rgba(40,24,22,.9)'; g.beginPath(); g.moveTo(nx, ny + 29); g.lineTo(nx, ny + 46); g.lineWidth = 5; g.stroke(); }
    g.fillStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.ellipse(nx - 9, ny + (kind === 'pig' ? 6 : 1), 8, 5, -0.4, 0, Math.PI * 2); g.fill();
  } else if (style.bean && style.beanNose !== false) { // mũi cục bột: nét cong nhỏ + bóng mờ + chấm sáng, dịch theo hướng nhìn
    const nx = cx + lx * 0.5, ny = cy + 9.5 * S + ly * 0.45;
    g.fillStyle = 'rgba(205,130,115,.22)'; g.beginPath(); g.ellipse(nx, ny + 6, 24, 12, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(95,52,44,.72)'; g.lineWidth = 6; g.beginPath(); g.moveTo(nx - 12, ny + 1); g.quadraticCurveTo(nx, ny + 15, nx + 12, ny + 1); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.7)'; g.beginPath(); g.ellipse(nx - 3, ny - 6, 4.5, 3.2, -0.4, 0, Math.PI * 2); g.fill();
  }
  if (bold && !mature && style.nose !== 'none') { // mũi nút: bóng mềm phía dưới + nét cong nhỏ + chấm sáng
    const nx = cx + lx * 0.55, ny = cy + 8.5 * S + ly * 0.5, k = style.nose === 'big' ? 1.7 : 1.25;
    g.fillStyle = 'rgba(190,105,85,.38)'; g.beginPath(); g.ellipse(nx, ny + 8 * k, 30 * k, 15 * k, 0, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(80,38,30,.9)'; g.lineWidth = 8; g.beginPath(); g.moveTo(nx - 16 * k, ny + 6 * k); g.quadraticCurveTo(nx, ny + 20 * k, nx + 16 * k, ny + 6 * k); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.ellipse(nx - 6 * k, ny - 8 * k, 8 * k, 6 * k, -0.4, 0, Math.PI * 2); g.fill();
  }
  // mũi (mặt người lớn): một nét móc nhỏ, có bóng nhẹ
  if (mature) {
    const nx = cx + lx * 0.4, ny = cy + 12 * S + ly * 0.4;
    g.strokeStyle = ink; g.lineWidth = 8; g.beginPath();
    g.moveTo(nx + 4, ny - 46); g.quadraticCurveTo(nx + 22, ny - 4, nx + 12, ny + 8); g.quadraticCurveTo(nx, ny + 14, nx - 12, ny + 6); g.stroke();
    g.fillStyle = 'rgba(120,80,70,.18)'; g.beginPath(); g.ellipse(nx + 14, ny - 14, 10, 26, -0.2, 0, 7); g.fill();
  }
  // kính
  if (style.glasses) {
    g.strokeStyle = ink; g.lineWidth = 9; g.fillStyle = style.glasses === 'sun' ? 'rgba(18,18,22,.94)' : 'rgba(255,255,255,.12)';
    for (const side of [-1, 1]) {
      const gx = cx + side * EX * S, gy = cy + EY * S;
      g.beginPath();
      const q = bold ? 1.6 : 1;
      if (style.glasses === 'square') g.roundRect(gx - 62 * q, gy - 48 * q, 124 * q, 96 * q, 18 * q); else g.ellipse(gx, gy, 60 * q, 54 * q, 0, 0, Math.PI * 2);
      g.fill(); g.stroke();
      g.beginPath(); g.moveTo(gx + side * 60 * q, gy - 8); g.lineTo(gx + side * 120 * q, gy - 18); g.stroke();
    }
    { const q = bold ? 1.6 : 1, yb = cy + EY * S; g.beginPath(); g.moveTo(cx - EX * S + 60 * q, yb - 6); g.quadraticCurveTo(cx, yb - 26, cx + EX * S - 60 * q, yb - 6); g.stroke(); }
  }

  // miệng
  const rnd0 = Math.min(1, Math.max(0, F.mouthRound || 0)) * Math.min(1, F.mouthOpen * 3);
  const mx = cx + F.mouthSkew * 18 + lx * 0.6, my = cy + (bold ? 20 : 19) * S + ly * 0.6, hw = (bold ? 78 * (1 + 0.75 * F.mouthOpen) : 95) * F.mouthWidth * (1 - 0.42 * rnd0), MO = (bold ? 2.4 : 1) * (1 + 0.25 * rnd0); // MO: miệng há to theo mặt bold
  const curve = F.mouthCurve * (bold ? 60 : 52), skew = F.mouthSkew * 20;
  const L = [mx - hw, my - curve * 0.25 + skew], R = [mx + hw, my - curve * 0.25 - skew], ctrlY = my + curve;
  if (style.lips && F.mouthOpen < 0.04) { // son môi: hình môi tô màu dưới nét miệng
    g.fillStyle = style.lips; g.beginPath(); g.moveTo(L[0] + 6, L[1]);
    g.bezierCurveTo(mx - hw * 0.5, ctrlY - 26, mx - 10, ctrlY - 30, mx, ctrlY - 18); g.bezierCurveTo(mx + 10, ctrlY - 30, mx + hw * 0.5, ctrlY - 26, R[0] - 6, R[1]);
    g.quadraticCurveTo(mx, ctrlY + 40, L[0] + 6, L[1]); g.fill();
  }
  g.strokeStyle = ink; g.lineWidth = 10 * LW;
  if (F.grit > 0.5) { // nghiến răng uất ức: hàm răng trắng kẻ ô, khoé trễ xuống, viền run run
    const w = hw * 1.15 * (1 + 0.15 * F.mouthOpen), h = 48 + 34 * F.mouthOpen, dn = -Math.min(0, F.mouthCurve) * 26, j = () => Math.sin(time * 38 + Math.random()) * 2.5;
    const top = my - h / 2, P = new Path2D();
    P.moveTo(mx - w, top + dn + j()); P.quadraticCurveTo(mx, top - dn * 0.6 + j(), mx + w, top + dn + j());
    P.lineTo(mx + w * 0.92, top + h + dn + j()); P.quadraticCurveTo(mx, top + h - dn * 0.4 + j(), mx - w * 0.92, top + h + dn + j()); P.closePath();
    g.fillStyle = '#fffdf8'; g.fill(P); g.save(); g.clip(P); g.strokeStyle = 'rgba(40,20,20,.65)'; g.lineWidth = 5;
    g.beginPath(); g.moveTo(mx - w, top + h * 0.52); g.quadraticCurveTo(mx, top + h * 0.5 - dn * 0.3, mx + w, top + h * 0.52); g.stroke();
    for (let i = -3; i <= 3; i++) { const x = mx + i * w * 0.27; g.beginPath(); g.moveTo(x, top - 20); g.lineTo(x + i * 2, top + h + 30); g.stroke(); }
    g.restore(); g.strokeStyle = bold ? '#141414' : ink; g.lineWidth = 9 * LW; g.stroke(P);
  } else if (F.tongue > 0.5) { // miệng mèo "ω" thè lưỡi (mặt meme lấc cấc)
    const w = 30 * (bold ? 1.4 : 1), y = my + 6;
    g.fillStyle = '#f08a96'; g.strokeStyle = bold ? '#141414' : ink; g.lineWidth = 7 * LW;
    g.beginPath(); g.moveTo(mx - w * 0.55, y + 8); g.lineTo(mx - w * 0.55, y + 30); g.quadraticCurveTo(mx, y + 62, mx + w * 0.55, y + 30); g.lineTo(mx + w * 0.55, y + 8); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.moveTo(mx, y + 14); g.lineTo(mx, y + 34); g.stroke();
    g.lineWidth = 10 * LW; g.beginPath(); g.moveTo(mx - w * 2, y - 8); g.quadraticCurveTo(mx - w, y + 22, mx, y + 4); g.quadraticCurveTo(mx + w, y + 22, mx + w * 2, y - 8); g.stroke();
  } else if (F.mouthOpen < 0.04) {
    g.beginPath(); g.moveTo(...L);
    if (F.wobble > 0.5) { const n = 8; for (let i = 1; i <= n; i++) { const k = i / n; g.lineTo(lerp(L[0], R[0], k), lerp(L[1], R[1], k) + Math.sin(k * Math.PI) * curve * 0.5 + (i % 2 ? -7 : 7)); } }
    else g.quadraticCurveTo(mx, ctrlY, ...R);
    g.stroke();
    if (bold && F.wobble <= 0.5) {
      if (F.mouthCurve > 0.45) { g.lineWidth = 7; for (const [P, sd] of [[L, -1], [R, 1]]) { g.beginPath(); g.moveTo(P[0] + sd * 2, P[1] - 12); g.quadraticCurveTo(P[0] + sd * 12, P[1] - 2, P[0] + sd * 4, P[1] + 10); g.stroke(); } } // lúm khoé miệng
      g.strokeStyle = 'rgba(160,80,70,.35)'; g.lineWidth = 6; g.beginPath(); g.moveTo(mx - hw * 0.28, ctrlY + 26); g.quadraticCurveTo(mx, ctrlY + 36, mx + hw * 0.28, ctrlY + 26); g.stroke(); // bóng môi dưới
    }
  } else {
    const botY = ctrlY + F.mouthOpen * 85 * MO + (curve < 0 ? -curve * 0.3 : 0);
    const topY = bold && curve < 0 ? my + curve * 0.8 : ctrlY; // bold: miệng méo sợ có mép trên gần phẳng (không thành nụ cười)
    g.beginPath(); g.moveTo(...L);
    if (F.wobble > 0.5) { const n = 8; for (let i = 1; i <= n; i++) { const k = i / n; g.lineTo(lerp(L[0], R[0], k), lerp(L[1], R[1], k) + Math.sin(k * Math.PI) * curve * 0.5 + (i % 2 ? -6 : 6)); } }
    else g.quadraticCurveTo(mx, topY, ...R);
    g.quadraticCurveTo(mx, botY, ...L); g.closePath();
    if (bold) { const mg = g.createLinearGradient(0, Math.min(L[1], topY), 0, botY); mg.addColorStop(0, '#2a0c10'); mg.addColorStop(1, '#6e1f28'); g.fillStyle = mg; } else g.fillStyle = '#4a2a26';
    g.fill();
    g.save(); g.clip();
    if (bold && F.teeth <= 0.5 && F.mouthOpen > 0.22 && rnd0 < 0.5) { const ty = Math.min(L[1], topY) - 6; g.fillStyle = '#fbf8f2'; g.fillRect(mx - hw, ty, hw * 2, (botY - ty) * 0.16 + 6); } // hàm răng trên lộ ra khi nói to
    if (F.teeth > 0.5) { g.fillStyle = '#fff'; const ty = Math.min(L[1], topY) - 10; g.fillRect(mx - hw, ty, hw * 2, bold ? (botY - ty) * 0.2 + 12 : (botY - ctrlY) * 0.45 + 18);
      if (bold) { const tg = new Path2D(); tg.ellipse(mx, botY - 8, hw * 0.45, (botY - ty) * 0.18, 0, 0, Math.PI * 2); g.fillStyle = '#c0565a'; g.fill(tg); } } // lưỡi (Path2D riêng để không mất đường viền miệng)
    else { const tg = new Path2D(); tg.ellipse(mx, (ctrlY + botY) / 2 + F.mouthOpen * 40 * MO, hw * 0.55, F.mouthOpen * 38 * MO + 6, 0, 0, Math.PI * 2); g.fillStyle = '#e8737c'; g.fill(tg);
      if (bold) { const tl = new Path2D(); tl.moveTo(mx, botY - F.mouthOpen * 40); tl.lineTo(mx, botY - 4); g.strokeStyle = 'rgba(150,40,50,.6)'; g.lineWidth = 4; g.stroke(tl); } } // lưỡi: Path2D riêng, nếu không nét viền miệng sẽ vẽ theo vòng lưỡi (lòi vòng tròn dưới miệng)
    g.restore();
    g.lineWidth = 9 * LW; g.strokeStyle = bold ? '#141414' : ink; g.stroke();
  }
  if (style.animal && style.animal.teeth && F.mouthOpen < 0.04) { // răng cửa thỏ thò ra dưới nét miệng
    g.fillStyle = '#fffdf8'; g.strokeStyle = 'rgba(40,24,22,.85)'; g.lineWidth = 5; g.lineJoin = 'round';
    for (const sd of [-1, 1]) { g.beginPath(); g.roundRect(mx + (sd < 0 ? -34 : 3), my + 4, 31, 50, 8); g.fill(); g.stroke(); }
  }
  if (style.animal && style.animal.whiskers) { // ria má
    g.strokeStyle = 'rgba(50,36,32,.8)'; g.lineWidth = 5; g.lineCap = 'round';
    for (const sd of [-1, 1]) for (const [dy, dl] of [[-14, 0], [8, 18], [30, 6]]) { g.beginPath(); g.moveTo(cx + sd * 150, cy + 14 * S + dy); g.quadraticCurveTo(cx + sd * 250, cy + 14 * S + dy - 10 + dl * 0.3, cx + sd * (330 + dl), cy + 14 * S + dy + dl); g.stroke(); }
  }
  if (F.melt > 0.5) { // mặt chảy nhão: vài dòng "da" lớn nhỏ giọt từ hai má xuống cằm (chỉ viền mép giọt, không viền ngang)
    const y0 = cy + 22 * S, skin = style.skin || '#f4d9bf', D = [[-40, 120, 34], [-16, 190, 26], [20, 150, 30], [44, 100, 24]];
    for (const [dx, len, w] of D) { const x = cx + dx * S, d = len * (0.92 + 0.08 * Math.sin(time * 2 + dx));
      const p = new Path2D(); p.moveTo(x - w, y0 - 30); p.lineTo(x - w, y0 + d * 0.55); p.quadraticCurveTo(x - w, y0 + d + w, x, y0 + d + w); p.quadraticCurveTo(x + w, y0 + d + w, x + w, y0 + d * 0.55); p.lineTo(x + w, y0 - 30);
      g.fillStyle = skin; g.fill(p); g.strokeStyle = bold ? '#141414' : ink; g.lineWidth = 7;
      g.beginPath(); g.moveTo(x - w, y0 + 10); g.lineTo(x - w, y0 + d * 0.55); g.quadraticCurveTo(x - w, y0 + d + w, x, y0 + d + w); g.quadraticCurveTo(x + w, y0 + d + w, x + w, y0 + d * 0.55); g.lineTo(x + w, y0 + 10); g.stroke(); }
  }
  if (style.mustache && style.mustacheStyle && style.mustacheStyle !== 'classic') {
    const q = bold ? 1.3 : 1, yy = cy + (bold ? { walrus: 14.5, handlebar: 16.8, thin: 16.5 }[style.mustacheStyle] || 15 : 14) * S;
    g.save(); g.translate(cx, yy); g.scale(q, q);
    g.fillStyle = style.mustache; g.strokeStyle = ink; g.lineWidth = 7;
    if (style.mustacheStyle === 'handlebar') { // ria ghi-đông: thân mảnh, hai đầu vểnh cuộn tròn
      const arm = () => { g.beginPath(); g.moveTo(0, -4); g.bezierCurveTo(-50, 18, -115, 18, -138, -16); g.arc(-122, -26, 17, Math.PI * 0.95, Math.PI * 2.4); };
      for (const s of [-1, 1]) { g.save(); g.scale(s, 1); g.lineWidth = 32; g.strokeStyle = ink; arm(); g.stroke(); g.lineWidth = 20; g.strokeStyle = style.mustache; arm(); g.stroke(); g.restore(); }
    } else if (style.mustacheStyle === 'walrus') { // ria hải mã: rậm, rủ xuống che môi trên, mép răng cưa
      g.beginPath(); g.moveTo(-160, 46); g.bezierCurveTo(-170, -10, -110, -38, -40, -30); g.quadraticCurveTo(0, -18, 40, -30); g.bezierCurveTo(110, -38, 170, -10, 160, 46);
      for (let i = 0; i <= 10; i++) { const x = 160 - i * 32, y = 32 + (i % 2 ? 22 : 0) - Math.sin(i / 10 * Math.PI) * 6; g.lineTo(x, y); }
      g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 4; for (let i = -4; i <= 4; i++) { g.beginPath(); g.moveTo(i * 30, -18); g.lineTo(i * 34, 26); g.stroke(); }
    } else if (style.mustacheStyle === 'thin') { // ria bút chì
      g.lineWidth = 12; g.strokeStyle = style.mustache; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 12, 4); g.quadraticCurveTo(s * 50, -6, s * 95, 8); g.stroke(); }
    }
    g.restore();
  } else if (style.mustache) {
    g.fillStyle = style.mustache; g.strokeStyle = ink; g.lineWidth = 7;
    const yy = cy + 14 * S;
    g.beginPath(); g.moveTo(cx, yy - 6);
    g.bezierCurveTo(cx - 40, yy - 34, cx - 110, yy - 10, cx - 120, yy + 18);
    g.bezierCurveTo(cx - 80, yy + 4, cx - 40, yy + 14, cx, yy + 6);
    g.bezierCurveTo(cx + 40, yy + 14, cx + 80, yy + 4, cx + 120, yy + 18);
    g.bezierCurveTo(cx + 110, yy - 10, cx + 40, yy - 34, cx, yy - 6);
    g.fill(); g.stroke();
  }
  // mồ hôi, gân giận, vạch u ám
  if (F.drops > 0.05) { // mồ hôi túa nhiều giọt hai bên trán, chảy xuống
    g.globalAlpha = Math.min(1, F.drops);
    const D = [[-40, -22, 0.0, 20], [-33, -6, 0.37, 16], [40, -16, 0.62, 18], [44, 2, 0.15, 14]];
    for (const [dx, dy, ph, sz] of D) { const k = (time * 0.7 + ph) % 1; drawDrop(g, cx + dx * S, cy + dy * S + k * 70, sz * (bold ? 1.6 : 1), '#c3e8ff', bold ? '#141414' : ink); }
    g.globalAlpha = 1;
  }
  if (F.sweat > 0.05) { g.globalAlpha = Math.min(1, F.sweat); drawDrop(g, cx + 36 * S, cy - 14 * S + Math.sin(time * 3) * 6, 26, '#c3e8ff', ink); g.globalAlpha = 1; }
  if (F.vein > 0.05) {
    g.globalAlpha = Math.min(1, F.vein); g.strokeStyle = '#d94a3a'; g.lineWidth = 10;
    const vx = cx + 30 * S, vy = cy - 24 * S, s2 = 1 + 0.08 * Math.sin(time * 14);
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      g.beginPath(); g.moveTo(vx + a * 8 * s2, vy + b * 34 * s2); g.quadraticCurveTo(vx + a * 8 * s2, vy + b * 8 * s2, vx + a * 34 * s2, vy + b * 8 * s2); g.stroke();
    }
    g.globalAlpha = 1;
  }
  if (F.gloom > 0.05) {
    g.globalAlpha = Math.min(1, F.gloom) * 0.8; g.strokeStyle = '#5a4a6a'; g.lineWidth = 7;
    for (let i = -4; i <= 4; i++) { const x = cx + i * 34; g.beginPath(); g.moveTo(x, cy - 30 * S); g.lineTo(x, cy - 30 * S + 90 + (i % 2) * 30); g.stroke(); }
    g.globalAlpha = 1;
  }
}

function drawDrop(g, x, y, s, fill, ink) {
  g.fillStyle = fill; g.strokeStyle = ink; g.lineWidth = 5;
  g.beginPath(); g.moveTo(x, y - s * 1.3); g.quadraticCurveTo(x + s, y + s * 0.3, x, y + s * 0.75); g.quadraticCurveTo(x - s, y + s * 0.3, x, y - s * 1.3);
  g.fill(); g.stroke();
}
export function drawHeart(g, x, y, s, fill = '#e84a5f', ink = '#3a2620') {
  g.fillStyle = fill; g.strokeStyle = ink; g.lineWidth = 7;
  g.beginPath(); g.moveTo(x, y + s * 0.9);
  g.bezierCurveTo(x - s * 1.4, y - s * 0.1, x - s * 0.7, y - s * 1.2, x, y - s * 0.4);
  g.bezierCurveTo(x + s * 0.7, y - s * 1.2, x + s * 1.4, y - s * 0.1, x, y + s * 0.9);
  g.fill(); g.stroke();
}
function drawSpiral(g, x, y, s, rot, ink) {
  g.strokeStyle = ink; g.lineWidth = 8; g.beginPath();
  for (let a = 0; a < Math.PI * 6; a += 0.2) { const r = s * a / (Math.PI * 6); const px = x + Math.cos(a + rot) * r, py = y + Math.sin(a + rot) * r; a ? g.lineTo(px, py) : g.moveTo(px, py); }
  g.stroke();
}
export function drawStar(g, x, y, s, time = 0, fill = '#ffd34d', ink = '#3a2620') {
  const k = 1 + 0.08 * Math.sin(time * 9);
  g.fillStyle = fill; g.strokeStyle = ink; g.lineWidth = 7; g.beginPath();
  for (let i = 0; i < 10; i++) { const r = (i % 2 ? s * 0.45 : s) * k, a = -Math.PI / 2 + i * Math.PI / 5; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); }
  g.closePath(); g.fill(); g.stroke();
}

// ---------- chi tiết thêm trên mặt: râu quanh miệng, râu lún phún, sẹo, bịt mắt, nếp nhăn, nốt ruồi ----------
function drawExtras(g, F, style, { cx, cy, EX, EY, bold, ink, sz }) {
  const by0 = cy + EY * S, k = bold ? 1 : 0.6;
  // râu quanh miệng (miệng vẽ đè lên sau): full/long = phủ từ tóc mai xuống cằm; goatee = chòm quanh cằm
  if (style.beard) {
    g.fillStyle = style.beard; g.strokeStyle = ink; g.lineWidth = 8;
    g.beginPath();
    if (style.beardStyle === 'goatee') g.ellipse(cx, cy + 36 * S, 15 * S, 14 * S, 0, 0, Math.PI * 2);
    else {
      g.moveTo(0, cy - 4 * S); g.bezierCurveTo(cx - 46 * S, cy + 2 * S, cx - 36 * S, cy + 14 * S, cx - 22 * S, cy + 13 * S);
      g.quadraticCurveTo(cx, cy + 9 * S, cx + 22 * S, cy + 13 * S); g.bezierCurveTo(cx + 36 * S, cy + 14 * S, cx + 46 * S, cy + 2 * S, FACE.W, cy - 4 * S);
      g.lineTo(FACE.W, FACE.H); g.lineTo(0, FACE.H); g.closePath();
    }
    g.fill(); g.stroke();
    g.save(); g.clip(); g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 5; // sợi râu
    for (let i = 0; i < 26; i++) { const x = cx + (i - 13) * 34, y = cy + (16 + (i % 3) * 7) * S; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 8, y + 40, x - 4, y + 80); g.stroke(); }
    g.restore();
  }
  if (style.stubble) { // râu lún phún: chấm nhỏ quanh cằm & mép
    g.fillStyle = style.stubble; g.globalAlpha = 0.55; let s = 11; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
    for (let i = 0; i < 420; i++) { const a = r() * Math.PI * 2, d = Math.sqrt(r()); const x = cx + Math.cos(a) * d * 40 * S, y = cy + 26 * S + Math.sin(a) * d * 22 * S;
      if (y < cy + 10 * S) continue; g.beginPath(); g.arc(x, y, 3.2, 0, 7); g.fill(); }
    g.globalAlpha = 1;
  }
  if (style.wrinkles && !(F.gloom > 0.05)) { // nếp nhăn trán + vết chân chim (ẩn khi có vạch u ám để không thành lưới)
    g.strokeStyle = ink; g.lineWidth = 6 * k; g.globalAlpha = 0.55;
    const top = by0 - (bold ? 175 : 120);
    for (let i = 0; i < 3; i++) { const y = top - i * 30 * k, w = (150 - i * 20) * k; g.beginPath(); g.moveTo(cx - w, y + 6); g.quadraticCurveTo(cx, y - 12, cx + w, y + 6); g.stroke(); }
    for (const side of [-1, 1]) { const x = cx + side * (EX * S + (sz[0] + 28) * (bold ? 1 : 0.8)); for (const d of [-18, 0, 18]) { g.beginPath(); g.moveTo(x, by0 + d * 0.6); g.lineTo(x + side * 28 * k, by0 + d * 1.3); g.stroke(); } }
    g.globalAlpha = 1;
  }
  if (style.scar) { // sẹo hồng có mũi khâu: eye (dọc qua mắt) | cheek (má) | cross (chữ X trên má) | brow (vết rạch qua lông mày)
    const side = style.scarSide === 'left' ? -1 : 1, bx = cx + side * EX * S;
    const segs = { eye: [[bx + side * 24, by0 - 150, bx - side * 30, by0 + 150]], cheek: [[bx + side * 30, by0 + 70, bx + side * 140, by0 + 170]],
      cross: [[bx - 40, by0 + 80, bx + 70, by0 + 180], [bx + 70, by0 + 80, bx - 40, by0 + 180]], brow: [[bx + side * 10, by0 - 190, bx + side * 60, by0 - 90]] }[style.scar] || [];
    for (const [x0, y0, x1, y1] of segs) {
      g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = 22 * k; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
      g.strokeStyle = '#d27b82'; g.lineWidth = 13 * k; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
      const n = Math.max(3, Math.round(Math.hypot(x1 - x0, y1 - y0) / 55)), nx = -(y1 - y0), ny = x1 - x0, L = Math.hypot(nx, ny);
      g.strokeStyle = ink; g.lineWidth = 6 * k; for (let i = 1; i < n; i++) { const t = i / n, x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t; g.beginPath(); g.moveTo(x - nx / L * 22 * k, y - ny / L * 22 * k); g.lineTo(x + nx / L * 22 * k, y + ny / L * 22 * k); g.stroke(); }
    }
  }
  if (style.eyepatch) { // bịt một mắt: miếng da đen + dây chéo qua trán
    const side = style.eyepatch === 'left' ? -1 : 1, bx = cx + side * EX * S, ry = bold ? 104 : 46, rx = bold ? 96 : 42;
    g.strokeStyle = '#141414'; g.lineWidth = bold ? 16 : 8;
    g.beginPath(); g.moveTo(bx - side * rx * 0.6, by0 - ry * 0.75); g.lineTo(cx - side * 380, by0 - 330); g.stroke();
    g.beginPath(); g.moveTo(bx + side * rx * 0.85, by0 - ry * 0.4); g.lineTo(cx + side * 520, by0 - 120); g.stroke();
    g.fillStyle = '#1d1a1c'; g.strokeStyle = ink; g.lineWidth = 7; g.beginPath(); g.ellipse(bx, by0, rx, ry, side * 0.1, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.ellipse(bx - rx * 0.35, by0 - ry * 0.4, rx * 0.25, ry * 0.15, -0.5, 0, 7); g.fill();
  }
  if (style.eyebags) { // quầng thâm: hai vệt tím nhạt + nét cong dưới mắt
    for (const side of [-1, 1]) { const bx = cx + side * EX * S, y = by0 + (bold ? 108 : 48);
      g.fillStyle = 'rgba(120,90,140,.28)'; g.beginPath(); g.ellipse(bx, y, bold ? 70 : 32, bold ? 22 : 10, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = ink; g.globalAlpha = 0.55; g.lineWidth = bold ? 6 : 3; g.beginPath(); g.moveTo(bx - (bold ? 50 : 24), y - 4); g.quadraticCurveTo(bx, y + (bold ? 16 : 8), bx + (bold ? 50 : 24), y - 4); g.stroke(); g.globalAlpha = 1; }
  }
  if (style.mole) { const side = style.mole === 'left' ? -1 : 1; g.fillStyle = ink; g.beginPath(); g.arc(cx + side * 13 * S, cy + 26 * S, bold ? 9 : 5, 0, 7); g.fill(); }
}

/** làm sáng/tối màu hex theo hệ số */
function shade(hex, k) { const n = parseInt(hex.slice(1), 16); const c = x => Math.max(0, Math.min(255, Math.round(x * k))); return `rgb(${c(n >> 16)},${c((n >> 8) & 255)},${c(n & 255)})`; }
