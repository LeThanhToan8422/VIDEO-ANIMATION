// Phụ kiện & trang phục chi tiết (dùng cho build=bold, phần lớn chạy được cả adult):
// mũ/vương miện, áo choàng, râu 3D, trang sức, thắt lưng/bao súng/bao kiếm, vật cầm tay.
// Thông số @char:
//   hat        crown | queencrown | tiara | coronet | mitre | zucchetto | cowboy | pirate | wizard  (+ cap beanie tophat straw cũ)
//   hatColor   màu chính của mũ (vương miện mặc định vàng)      gem: màu đá quý chính
//   cape       màu áo choàng (lót = color2)   ermine=true: cổ lông chồn trắng đốm đen
//   pellegrina màu áo choàng vai ngắn (giáo hoàng)     cross: màu thánh giá đeo ngực
//   necklace   màu chuỗi ngọc      mala: màu tràng hạt (nhà sư)      earring: màu khuyên tai
//   epaulettes màu cầu vai          holster=true (bao súng bên hông)    sheath: màu bao kiếm
//   beard      màu râu   beardStyle: full | long | goatee   (vẽ 2D quanh miệng + khối 3D dưới cằm)
//   held       vật cầm tay phải: scepter | ferula | revolver | fan | wand | cutlass | staff | sword | mala
import * as THREE from 'three';
import { toon, part, ellipsoid, G, glowMat } from './toon.js';
import { SPEC_DEFAULT } from './character.js';

const GOLD = '#f0c23b', SILVER = '#d9dee6', IRON = '#5b6068', WOOD = '#7a4a2a';
const gm = (c, s = [0.72, 0.68, 0.74]) => toon(c, { shade: s });

function star(r1 = 1, r2 = 0.45, n = 5) {
  const s = new THREE.Shape();
  for (let i = 0; i <= n * 2; i++) { const a = Math.PI / 2 + i * Math.PI / n, r = i % 2 ? r2 : r1; i ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  return new THREE.ExtrudeGeometry(s, { depth: 0.25, bevelEnabled: false }).translate(0, 0, -0.125);
}
const cyl = (rt, rb, h, seg = 32, open = false, t0 = 0, tl = Math.PI * 2) => new THREE.CylinderGeometry(rt, rb, h, seg, 1, open, t0, tl);

// hình dạng vỏ tóc (khớp với shell() trong adult.js buildHair): [cy, cz, sx, sy, sz] theo R
const SHELL = { bald: [0, 0, 1, 0.96, 0.95], bun: [0.12, -0.3, 1.06, 1.04, 1.06], long: [0.08, -0.26, 1.1, 1.06, 1.1], bob: [-0.08, -0.3, 1.16, 1.1, 1.1],
  curly: [0.12, -0.18, 1.06, 1.04, 1.06], spiky: [0.14, -0.22, 1.07, 1.06, 1.07], braid: [0.12, -0.26, 1.06, 1.04, 1.07], twintails: [0.1, -0.2, 1.08, 1.05, 1.08],
  sidepart: [0.16, -0.22, 1.07, 1.07, 1.08], buzz: [0.1, -0.18, 1.03, 1.03, 1.03], topknot: [0.2, -0.2, 1.04, 1.04, 1.05], wavy: [0.08, -0.26, 1.11, 1.07, 1.1],
  pixie: [0.12, -0.22, 1.07, 1.06, 1.08], ponytail: [0.1, -0.2, 1.08, 1.05, 1.08], short: [0.14, -0.22, 1.07, 1.06, 1.08] };
// điểm trên mặt vỏ tóc theo vĩ độ/kinh độ (độ) + pháp tuyến
function surf(spec, R, lat, lon, lift = 1) {
  const [cy, cz, ax, ay, az] = SHELL[spec.hair] || SHELL.short, la = lat * Math.PI / 180, lo = lon * Math.PI / 180;
  const d = new THREE.Vector3(Math.sin(lo) * Math.cos(la), Math.sin(la), Math.cos(lo) * Math.cos(la));
  const p = new THREE.Vector3(d.x * ax * R * lift, cy * R + d.y * ay * R * lift, cz * R + d.z * az * R * lift);
  const n = new THREE.Vector3(d.x / ax, d.y / ay, d.z / az).normalize();
  return { p, n };
}
const shadeC = hex => { const c = new THREE.Color(hex); c.multiplyScalar(0.7); return '#' + c.getHexString(); };

// mặt đỡ mũ: chỏm tóc hoặc đầu trọc
function capBase(spec, R) {
  if (spec.hair === 'bald') return { y: R * 0.66, r: R * 0.74, z: 0 };
  if (spec.hair === 'curly') return { y: R * 1.0, r: R * 0.86, z: -R * 0.1 };
  return { y: R * 0.9, r: R * 0.8, z: -R * 0.12 };
}

// ---------------- mũ ----------------
function buildHeadwear(spec, hg, R) {
  const b = capBase(spec, R), g = new THREE.Group(); g.position.set(0, b.y, b.z); hg.add(g);
  const hc = def => (spec.hatColor && spec.hatColor !== SPEC_DEFAULT.hatColor ? spec.hatColor : def); // màu mũ người dùng đặt, nếu không thì màu riêng của kiểu mũ
  const gold = gm(spec.metal || GOLD);
  const gem = c => gm(c, [0.6, 0.6, 0.7]);
  const r = b.r;
  switch (spec.hat) {
    case 'crown': { // vương miện vua: đai, 8 chóp nhọn có ngọc, mũ nhung đỏ, thánh giá trên đỉnh
      g.rotation.x = -0.12;
      ellipsoid(gm(spec.gem2 || '#b3202e'), g, [0, R * 0.22, 0], [r * 0.92, R * 0.5, r * 0.92]);
      part(cyl(r * 1.04, r, R * 0.34), gold, g, { pos: [0, R * 0.13, 0] });
      part(G.torus(r * 1.02, R * 0.05), gold, g, { pos: [0, 0, 0], rot: [Math.PI / 2, 0, 0] });
      part(G.torus(r * 1.06, R * 0.045), gold, g, { pos: [0, R * 0.3, 0], rot: [Math.PI / 2, 0, 0] });
      for (let i = 0; i < 8; i++) {
        const a = i / 8 * Math.PI * 2, x = Math.sin(a) * r * 1.03, z = Math.cos(a) * r * 1.03;
        part(new THREE.ConeGeometry(R * 0.13, R * 0.42, 4), gold, g, { pos: [x, R * 0.5, z], rot: [Math.cos(a) * 0.18, a, -Math.sin(a) * 0.18] });
        ellipsoid(gem('#fff3c4'), g, [x * 1.02, R * 0.74, z * 1.02], [R * 0.06, R * 0.06, R * 0.06]);
        ellipsoid(gem(i % 2 ? (spec.gem3 || '#2f6bd6') : (spec.gem || '#d0263a')), g, [x * 1.04, R * 0.15, z * 1.04], [R * 0.075, R * 0.09, R * 0.05].map(v => v), [0, a, 0]);
      }
      part(G.box(R * 0.07, R * 0.34, R * 0.07, 0.01), gold, g, { pos: [0, R * 0.82, 0] });
      part(G.box(R * 0.24, R * 0.07, R * 0.07, 0.01), gold, g, { pos: [0, R * 0.86, 0] });
      ellipsoid(gold, g, [0, R * 0.7, 0], [R * 0.1, R * 0.1, R * 0.1]);
      break;
    }
    case 'queencrown': { // vương miện hoàng hậu: thấp hơn, 2 vòm cung, ngọc trai đầu chóp, quả cầu nhỏ trên đỉnh
      g.rotation.x = -0.1;
      ellipsoid(gm(spec.gem2 || '#5a2a7a'), g, [0, R * 0.16, 0], [r * 0.86, R * 0.42, r * 0.86]);
      part(cyl(r * 0.98, r * 0.94, R * 0.26), gold, g, { pos: [0, R * 0.1, 0] });
      for (const a of [0, Math.PI / 2]) part(new THREE.TorusGeometry(r * 0.92, R * 0.035, 8, 32, Math.PI), gold, g, { pos: [0, R * 0.2, 0], rot: [0, a, 0], scale: [1, 0.72, 1] });
      for (let i = 0; i < 10; i++) {
        const a = i / 10 * Math.PI * 2, x = Math.sin(a) * r * 0.98, z = Math.cos(a) * r * 0.98;
        part(new THREE.ConeGeometry(R * 0.07, R * 0.22, 4), gold, g, { pos: [x, R * 0.33, z], rot: [0, a, 0] });
        ellipsoid(gem('#fbf6ee'), g, [x, R * 0.46, z], [R * 0.05, R * 0.05, R * 0.05]);
      }
      ellipsoid(gem(spec.gem || '#2f6bd6'), g, [0, R * 0.1, r * 0.98], [R * 0.11, R * 0.13, R * 0.06]);
      for (const s of [-1, 1]) ellipsoid(gem(spec.gem3 || '#2fa35a'), g, [s * r * 0.7, R * 0.1, r * 0.7], [R * 0.07, R * 0.08, R * 0.05], [0, s * 0.8, 0]);
      ellipsoid(gold, g, [0, R * 0.86, 0], [R * 0.09, R * 0.09, R * 0.09]);
      part(G.box(R * 0.05, R * 0.2, R * 0.05, 0.01), gold, g, { pos: [0, R * 1.0, 0] });
      part(G.box(R * 0.14, R * 0.05, R * 0.05, 0.01), gold, g, { pos: [0, R * 1.02, 0] });
      break;
    }
    case 'tiara': { // vương miện công chúa: đai mảnh bám theo tóc phía trước, chóp giữa cao, ngọc
      g.position.set(0, 0, 0);
      const silver = gm(spec.metal || SILVER), LAT = 34;
      const band = []; for (let lon = -62; lon <= 62; lon += 4) band.push(surf(spec, R, LAT, lon, 1.0).p);
      g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(band), 48, R * 0.04, 8), silver));
      for (const [lon, h, sc] of [[0, 0.42, 1], [-24, 0.26, 0.72], [24, 0.26, 0.72], [-50, 0.16, 0.5], [50, 0.16, 0.5]]) {
        const { p, n } = surf(spec, R, LAT, lon, 1.0), up = new THREE.Vector3(0, 1, 0).lerp(n, 0.35).normalize();
        const c = part(new THREE.ConeGeometry(R * 0.09 * sc, R * h, 4), silver, g, { pos: [p.x + up.x * R * h * 0.45, p.y + up.y * R * h * 0.45, p.z + up.z * R * h * 0.45] });
        c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), up);
        ellipsoid(gem(lon === 0 ? (spec.gem || '#f25c9a') : '#bfe6ff'), g, [p.x + n.x * R * 0.05 + up.x * R * h * 0.2, p.y + up.y * R * h * 0.2, p.z + n.z * R * 0.05], [R * 0.07 * sc, R * 0.09 * sc, R * 0.05 * sc], [0, lon * Math.PI / 180, 0]);
      }
      break;
    }
    case 'coronet': { // vòng vương miện mảnh của thái tử: đai thấp + lá nhỏ
      g.rotation.x = -0.15;
      part(cyl(r * 1.02, r, R * 0.14), gold, g, { pos: [0, R * 0.04, 0] });
      for (let i = 0; i < 6; i++) {
        const a = i / 6 * Math.PI * 2, x = Math.sin(a) * r * 1.02, z = Math.cos(a) * r * 1.02;
        part(new THREE.ConeGeometry(R * 0.08, R * 0.2, 3), gold, g, { pos: [x, R * 0.2, z], rot: [0, a, 0] });
      }
      ellipsoid(gem(spec.gem || '#2f6bd6'), g, [0, R * 0.05, r * 1.04], [R * 0.08, R * 0.08, R * 0.04]);
      break;
    }
    case 'mitre': { // mũ giáo hoàng: hai mặt nhọn cao, dải vàng giữa & viền chân, thánh giá phía trước, 2 dải lụa sau gáy
      const white = gm(hc('#fbf8f0'), [0.86, 0.84, 0.86]);
      g.position.y = b.y - R * 0.05; g.rotation.x = -0.08;
      part(G.lathe([[0, 0], [0.96, 0], [0.98, 0.25], [0.86, 0.85], [0.55, 1.35], [0.12, 1.66], [0, 1.7]], 40), white, g, { scale: [r, R, r * 0.62] });
      part(G.torus(r * 0.97, R * 0.07), gold, g, { pos: [0, R * 0.1, 0], rot: [Math.PI / 2, 0, 0], scale: [1, 0.64, 1] });
      for (const s of [-1, 1]) part(G.box(R * 0.17, R * 1.35, R * 0.04, 0.02), gold, g, { pos: [0, R * 0.75, s * r * 0.5], rot: [s * -0.28, 0, 0] });
      part(G.box(R * 0.07, R * 0.36, R * 0.03, 0.01), gm('#c9262f'), g, { pos: [0, R * 0.78, r * 0.6], rot: [-0.3, 0, 0] });
      part(G.box(R * 0.24, R * 0.07, R * 0.03, 0.01), gm('#c9262f'), g, { pos: [0, R * 0.86, r * 0.58], rot: [-0.3, 0, 0] });
      for (const s of [-1, 1]) part(G.box(R * 0.2, R * 0.95, R * 0.04, 0.02), white, g, { pos: [s * R * 0.2, -R * 0.45, -r * 0.82], rot: [0.25, 0, s * 0.05] });
      break;
    }
    case 'zucchetto': { // mũ chỏm nhỏ
      ellipsoid(gm(hc('#fbf8f0')), g, [0, -R * 0.02, 0], [r * 0.7, R * 0.22, r * 0.7], [-0.15, 0, 0]);
      break;
    }
    case 'cowboy': { // mũ cao bồi: vành rộng vểnh hai bên, chóp lõm, dây mũ
      const m = gm(hc('#8a5a32'));
      g.position.y = b.y - R * 0.12; g.rotation.x = -0.1;
      const brim = new THREE.Group(); g.add(brim);
      part(G.lathe([[0, 0.02], [1.2, 0.0], [1.55, 0.05], [1.68, 0.2], [1.6, 0.22], [1.4, 0.1], [0, 0.08]], 48), m, brim, { scale: [R * 1.0, R, R * 0.92] });
      part(G.lathe([[0, 0.05], [0.8, 0.05], [0.76, 0.5], [0.64, 0.7], [0.3, 0.74], [0, 0.72]], 40), m, g, { scale: [R * 1.05, R * 1.05, R * 0.95] });
      part(G.sphere(1, 16, 12), gm(shadeC(hc('#8a5a32'))), g, { pos: [0, R * 0.77, 0], scale: [R * 0.07, R * 0.03, R * 0.42], outline: false }); // nếp lõm giữa chóp
      part(G.torus(R * 0.82, R * 0.06), gm(spec.hatBand || '#3a2418'), g, { pos: [0, R * 0.13, 0], rot: [Math.PI / 2, 0, 0], scale: [1.02, 0.92, 1] });
      break;
    }
    case 'pirate': { // mũ hải tặc hai sừng: bán nguyệt ngang đầu, viền vàng theo mép, đầu lâu xương chéo
      const m = gm(hc('#1f1b1f'));
      g.position.y = b.y - R * 0.12; g.rotation.x = -0.08;
      ellipsoid(m, g, [0, R * 0.1, 0], [r * 1.0, R * 0.36, r * 1.0]);
      const W2 = R * 1.55, H2 = R * 0.95, Dp = R * 0.34;
      const sh = new THREE.Shape(); sh.moveTo(-W2, 0); sh.quadraticCurveTo(-W2 * 0.95, H2 * 1.1, 0, H2); sh.quadraticCurveTo(W2 * 0.95, H2 * 1.1, W2, 0); sh.quadraticCurveTo(0, H2 * 0.32, -W2, 0);
      part(new THREE.ExtrudeGeometry(sh, { depth: Dp, bevelEnabled: true, bevelThickness: R * 0.04, bevelSize: R * 0.04, bevelSegments: 2 }).translate(0, 0, -Dp / 2), m, g, { pos: [0, R * 0.05, 0] });
      const edge = []; for (let i = 0; i <= 40; i++) { const t = i / 40, x = -W2 + 2 * W2 * t, y = H2 * Math.pow(Math.max(0, 1 - (2 * t - 1) ** 2), 0.55) * 0.97; edge.push(new THREE.Vector3(x * 0.97, y + R * 0.05, Dp / 2 + R * 0.05)); }
      g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(edge), 60, R * 0.04, 6), gm(GOLD)));
      const sk = new THREE.Group(); sk.position.set(0, R * 0.55, Dp / 2 + R * 0.06); g.add(sk);
      ellipsoid(gm('#f4f1ea'), sk, [0, 0, 0], [R * 0.17, R * 0.15, R * 0.05]);
      for (const sx2 of [-1, 1]) ellipsoid(gm('#141414'), sk, [sx2 * R * 0.06, R * 0.02, R * 0.04], [R * 0.045, R * 0.045, R * 0.02]);
      for (const sx2 of [-1, 1]) part(G.box(R * 0.46, R * 0.06, R * 0.03, 0.01), gm('#f4f1ea'), sk, { pos: [0, -R * 0.2, -R * 0.01], rot: [0, 0, sx2 * 0.6] });
      break;
    }
    case 'wizard': { // mũ phù thuỷ: vành rộng, chóp nhọn gập đầu, sao vàng
      const m = gm(hc('#2c3f8f'));
      g.position.y = b.y - R * 0.15; g.rotation.x = -0.12;
      part(G.lathe([[0, 0], [1.6, 0], [1.65, 0.05], [1.5, 0.08], [0, 0.1]], 48), m, g, { scale: R });
      const segs = [[0.82, 0.62, 0.7, 0], [0.62, 0.42, 0.6, -0.25], [0.42, 0.2, 0.5, -0.5], [0.2, 0.02, 0.45, -0.8]];
      let p = new THREE.Group(); p.position.y = R * 0.05; g.add(p);
      for (const [rb, rt, h, tilt] of segs) {
        const s = new THREE.Group(); s.rotation.x = tilt * 0.6; p.add(s);
        part(cyl(R * rt, R * rb, R * h, 24), m, s, { pos: [0, R * h / 2, 0] });
        const n = new THREE.Group(); n.position.y = R * h; s.add(n); p = n;
      }
      part(G.torus(R * 0.8, R * 0.07), gm(spec.hatBand || GOLD), g, { pos: [0, R * 0.12, 0], rot: [Math.PI / 2, 0, 0] });
      for (const [x, y, z, s] of [[0.35, 0.5, 0.62, 0.17], [-0.3, 0.85, 0.48, 0.12], [0.1, 1.15, 0.36, 0.1]]) part(star(), gm('#ffd84a'), g, { pos: [x * R, y * R, z * R], scale: s * R, rot: [-0.3, 0, 0.2] });
      break;
    }
    case 'helmet': { // mũ bảo hiểm xe máy: vỏ nửa cầu, lưỡi trai ngắn, dải phản quang, quai
      const m = gm(hc('#1f9d55'));
      g.position.y = b.y - R * 0.3;
      part(G.lathe([[0, 0.9], [0.5, 0.86], [0.85, 0.6], [1.02, 0.15], [1.04, 0], [0, 0]], 40), m, g, { scale: [R * 1.08, R * 0.9, R * 1.08] });
      ellipsoid(m, g, [0, R * 0.08, R * 0.98], [R * 0.6, R * 0.06, R * 0.32], [0.2, 0, 0]);
      part(G.torus(R * 1.1, R * 0.05), gm('#f4f1ea'), g, { pos: [0, R * 0.22, 0], rot: [Math.PI / 2, 0, 0] });
      ellipsoid(gm('#f4f1ea'), g, [0, R * 0.62, R * 0.62], [R * 0.22, R * 0.12, R * 0.05], [-0.7, 0, 0]);
      for (const s of [-1, 1]) part(G.capsule(R * 0.025, R * 0.6), gm('#2a2420'), g, { pos: [s * R * 0.98, -R * 0.35, R * 0.1], rot: [0, 0, s * 0.1], outline: false });
      break;
    }
    default: g.parent.remove(g); return null;
  }
  return g;
}

// ---------------- râu 3D dưới cằm (phần quanh miệng vẽ 2D trên mặt) ----------------
function buildBeard3D(spec, hg, R) {
  const m = toon(spec.beard, { shade: [0.72, 0.7, 0.78] }), st = spec.beardStyle || 'full';
  if (st === 'goatee') { ellipsoid(m, hg, [0, -R * 0.86, R * 0.6], [R * 0.2, R * 0.26, R * 0.18]); return; }
  ellipsoid(m, hg, [0, -R * 0.84, R * 0.44], [R * 0.66, R * 0.36, R * 0.48]);
  for (const s of [-1, 1]) ellipsoid(m, hg, [s * R * 0.6, -R * 0.6, R * 0.38], [R * 0.3, R * 0.36, R * 0.36]);
  if (st === 'long') { // râu dài chảy xuống ngực, nhọn dần
    const t = new THREE.Group(); t.position.set(0, -R * 1.02, R * 0.7); t.rotation.x = 0.28; hg.add(t);
    ellipsoid(m, t, [0, -R * 0.2, 0], [R * 0.5, R * 0.42, R * 0.3]);
    ellipsoid(m, t, [0, -R * 0.62, R * 0.04], [R * 0.34, R * 0.42, R * 0.22]);
    ellipsoid(m, t, [0, -R * 0.98, R * 0.08], [R * 0.16, R * 0.3, R * 0.13]);
  }
}

// ---------------- vật cầm tay (gắn vào bàn tay phải armA) ----------------
function buildHeld(spec, hand) {
  const g = new THREE.Group(); hand.add(g);
  const gold = gm(GOLD);
  switch (spec.held) {
    case 'scepter': // quyền trượng: thân vàng, quả cầu ngọc + thánh giá
      g.position.set(0, 0, 0.05);
      part(G.capsule(0.035, 0.95), gold, g, { pos: [0, 0.32, 0] });
      for (const y of [-0.12, 0.3, 0.72]) part(G.torus(0.05, 0.02, 8, 20), gold, g, { pos: [0, y, 0], rot: [Math.PI / 2, 0, 0] });
      ellipsoid(gm(spec.gem || '#d0263a', [0.6, 0.6, 0.7]), g, [0, 0.9, 0], [0.11, 0.11, 0.11]);
      part(G.torus(0.11, 0.02, 8, 24), gold, g, { pos: [0, 0.9, 0], rot: [0, 0, 0] });
      part(G.box(0.035, 0.18, 0.035, 0.01), gold, g, { pos: [0, 1.08, 0] });
      part(G.box(0.12, 0.035, 0.035, 0.01), gold, g, { pos: [0, 1.1, 0] });
      break;
    case 'ferula': // gậy giáo hoàng: gậy bạc cao, thánh giá trên đỉnh
      g.position.set(0, 0, 0.06);
      part(G.capsule(0.03, 2.1), gm(SILVER), g, { pos: [0, 0.4, 0] });
      part(G.box(0.07, 0.5, 0.05, 0.01), gm(SILVER), g, { pos: [0, 1.6, 0] });
      part(G.box(0.34, 0.07, 0.05, 0.01), gm(SILVER), g, { pos: [0, 1.68, 0] });
      ellipsoid(gold, g, [0, 1.36, 0], [0.06, 0.06, 0.06]);
      break;
    case 'staff': // gậy phù thuỷ: gỗ cong queo, pha lê phát sáng
      g.position.set(0, 0, 0.05);
      part(G.capsule(0.045, 2.0), gm(WOOD), g, { pos: [0, 0.38, 0], rot: [0, 0, 0.03] });
      for (const s of [-1, 1]) part(G.capsule(0.03, 0.2), gm(WOOD), g, { pos: [s * 0.07, 1.42, 0], rot: [0, 0, s * 0.5] });
      { const c = new THREE.Mesh(new THREE.OctahedronGeometry(0.13), glowMat(spec.glow || '#7fe3ff')); c.position.set(0, 1.55, 0); c.scale.set(0.8, 1.3, 0.8); g.add(c); }
      break;
    case 'revolver': { // súng lục ổ quay: báng gỗ, ổ đạn, nòng dài hướng ra trước
      g.position.set(0, 0.02, 0.06); g.rotation.x = -0.2;
      const metal = gm(IRON, [0.6, 0.55, 0.65]);
      part(G.box(0.07, 0.2, 0.1, 0.03), gm(WOOD), g, { pos: [0, -0.02, 0], rot: [0.25, 0, 0] });
      part(cyl(0.06, 0.06, 0.09, 16), metal, g, { pos: [0, 0.12, 0.08], rot: [Math.PI / 2, 0, 0] });
      part(G.box(0.06, 0.07, 0.16, 0.02), metal, g, { pos: [0, 0.12, 0.0] });
      part(cyl(0.025, 0.025, 0.34, 12), metal, g, { pos: [0, 0.14, 0.28], rot: [Math.PI / 2, 0, 0] });
      part(G.box(0.02, 0.04, 0.02, 0.005), metal, g, { pos: [0, 0.18, 0.42] });
      part(G.torus(0.04, 0.012, 6, 16), metal, g, { pos: [0, 0.06, 0.08], rot: [0, Math.PI / 2, 0] });
      break;
    }
    case 'cutlass': case 'sword': { // kiếm: chuôi vàng, chắn tay, lưỡi bạc (cutlass cong)
      g.position.set(0, 0.02, 0.05); g.rotation.x = 0.9;
      part(G.capsule(0.03, 0.14), gm(spec.held === 'cutlass' ? '#3a2418' : WOOD), g, { pos: [0, -0.02, 0] });
      ellipsoid(gold, g, [0, -0.13, 0], [0.04, 0.04, 0.04]);
      part(G.box(0.22, 0.04, 0.06, 0.015), gold, g, { pos: [0, 0.08, 0] });
      if (spec.held === 'cutlass') part(new THREE.TorusGeometry(1.2, 0.03, 6, 24, 0.62), gm(SILVER, [0.75, 0.7, 0.8]), g, { pos: [-1.2, 0.1, 0], rot: [0, 0, 0.02], scale: [1, 1, 0.4] });
      else part(G.box(0.07, 0.95, 0.02, 0.01), gm(SILVER, [0.75, 0.7, 0.8]), g, { pos: [0, 0.58, 0] });
      break;
    }
    case 'fan': { // quạt xoè
      g.position.set(0, 0.06, 0.08);
      part(cyl(0.38, 0.38, 0.015, 24, false, -Math.PI / 3, Math.PI * 2 / 3), gm(spec.fanColor || spec.color2 || '#f7c6d9'), g, { rot: [Math.PI / 2, 0, 0], pos: [0, 0, 0] });
      for (let i = -3; i <= 3; i++) part(G.box(0.012, 0.36, 0.02, 0.004), gm('#8a5a32'), g, { pos: [Math.sin(i * 0.17) * 0.18, Math.cos(i * 0.17) * 0.18, 0.012], rot: [0, 0, -i * 0.17] });
      break;
    }
    case 'wand': { // đũa phép: que trắng, ngôi sao vàng
      g.position.set(0, 0.02, 0.05);
      part(G.capsule(0.022, 0.55), gm('#fbf6ee'), g, { pos: [0, 0.25, 0] });
      part(star(), gm(spec.gem || '#ffd84a'), g, { pos: [0, 0.6, 0], scale: 0.13 });
      break;
    }
    case 'mala': { // tràng hạt cầm tay
      g.position.set(0, -0.06, 0.08);
      for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2; ellipsoid(gm(spec.mala || '#6a3b1f'), g, [Math.sin(a) * 0.1, -0.12 + Math.cos(a) * 0.16, 0], [0.03, 0.03, 0.03]); }
      break;
    }
    default: hand.remove(g); return null;
  }
  return g;
}

/**
 * k = { torso, hips, hg, R, top, sx, sz, ym, inv, O, Wd, ground, ch }
 *  ym/inv: đổi độ cao adult <-> kiểu dựng; O: dáng áo (để tính mặt trước thân)
 */
export function buildCostume(ch, spec, k) {
  const { torso, hips, hg, R, top, sx, sz, O, Wd, ground } = k;
  const rAt = yA => { const p = O.pts; for (let i = 1; i < p.length; i++) if (p[i][1] >= yA) { const [r0, y0] = p[i - 1], [r1, y1] = p[i]; return r0 + (r1 - r0) * (yA - y0) / Math.max(1e-6, y1 - y0); } return p[p.length - 1][0]; };
  const frontZ = y => rAt(k.inv(y)) * sz; // y theo hệ toạ độ thân (đã co giãn)
  const drape = (n, droop, y0, w, mk) => { // chuỗi hạt vòng qua cổ, rủ xuống ngực
    for (let i = 0; i <= n; i++) { const t = -1 + 2 * i / n, y = y0 - droop * (1 - t * t), x = t * w; mk(x, y, frontZ(y) * Math.sqrt(Math.max(0.2, 1 - (x / (rAt(k.inv(y)) * sx)) ** 2)) + 0.025, i); }
  };

  if (spec.hat) buildHeadwear(spec, hg, R);
  if (spec.beard) buildBeard3D(spec, hg, R);

  if (spec.earring) for (const s of [-1, 1]) {
    if (spec.earringSide && spec.earringSide !== s) continue;
    if (spec.earringStyle === 'pearl') ellipsoid(gm(spec.earring, [0.7, 0.7, 0.8]), hg, [s * R * 0.97, -R * 0.42, R * 0.05], [R * 0.08, R * 0.11, R * 0.08]);
    else part(G.torus(R * 0.11, R * 0.025, 8, 20), gm(spec.earring), hg, { pos: [s * R * 0.98, -R * 0.4, R * 0.02], rot: [0, Math.PI / 2, 0] });
  }

  // áo choàng: nửa sau hình nón cụt mở, lót màu color2, viền đậm ở gấu + cổ lông chồn
  if (spec.cape) {
    const yT = top - 0.12, yB = ground + 0.07, h = yT - yB, rT = 0.36 * sx * 1.05, rB = 0.58 * sx;
    const cg = new THREE.Group(); cg.position.set(0, (yT + yB) / 2, -0.06); torso.add(cg);
    const outer = toon(spec.cape, { shade: [0.74, 0.7, 0.78] }).clone(); outer.side = THREE.FrontSide;
    const inner = toon(spec.capeLining || spec.color2, { shade: [0.74, 0.7, 0.78] }).clone(); inner.side = THREE.BackSide;
    const geo = cyl(rT, rB, h, 40, true, Math.PI * 0.42, Math.PI * 1.16);
    cg.add(new THREE.Mesh(geo, outer)); cg.add(new THREE.Mesh(geo, inner));
    cg.scale.z = sz / sx * 1.05;
    // gấu & mép: ống viền đen giả nét vẽ
    const ink = toon('#141414');
    const hem = [], a0 = Math.PI * 0.42, a1 = a0 + Math.PI * 1.16;
    for (let i = 0; i <= 40; i++) { const a = a0 + (a1 - a0) * i / 40; hem.push(new THREE.Vector3(Math.sin(a) * rB, -h / 2, Math.cos(a) * rB)); }
    cg.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hem), 60, 0.022, 6), ink));
    for (const a of [a0, a1]) cg.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(Math.sin(a) * rT, h / 2, Math.cos(a) * rT), new THREE.Vector3(Math.sin(a) * rB, -h / 2, Math.cos(a) * rB)), 4, 0.022, 6), ink));
    if (spec.capeTrim) { const tr = []; for (let i = 0; i <= 40; i++) { const a = a0 + (a1 - a0) * i / 40; tr.push(new THREE.Vector3(Math.sin(a) * rB * 0.995, -h / 2 + 0.07, Math.cos(a) * rB * 0.995)); } cg.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(tr), 60, 0.035, 6), gm(spec.capeTrim))); }
    if (spec.ermine) { // cổ lông chồn: vòng trắng dày, đốm đen
      const er = new THREE.Group(); er.position.set(0, top - 0.13, -0.01); torso.add(er);
      part(G.torus(0.33 * sx * 0.95, 0.09), gm('#fbf8f2', [0.86, 0.84, 0.88]), er, { rot: [Math.PI / 2 + 0.12, 0, 0], scale: [1, sz / sx, 1] });
      for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2 + 0.2, rr = 0.33 * sx * 0.95 + 0.085; part(G.sphere(1, 10, 8), toon('#141414'), er, { pos: [Math.sin(a) * rr, (i % 2 ? 0.035 : -0.02), Math.cos(a) * rr * sz / sx], scale: [0.012, 0.03, 0.012], rot: [0, a, 0], outline: false }); }
    }
  }

  // áo choàng vai ngắn (pellegrina giáo hoàng)
  if (spec.pellegrina) {
    const y = top - 0.22;
    part(cyl(0.24 * sx, 0.4 * sx, 0.36, 40), gm(spec.pellegrina, [0.86, 0.84, 0.88]), torso, { pos: [0, y, 0], scale: [1, 1, sz / sx] });
    for (let i = 0; i < 5; i++) part(G.sphere(1, 10, 8), gm(spec.pellegrinaButtons || '#d8cfbc'), torso, { pos: [0, y + 0.14 - i * 0.07, frontZ(y + 0.14 - i * 0.07) + 0.09 - i * 0.01], scale: [0.018, 0.018, 0.01], outline: false });
  }

  // cầu vai (sĩ quan / thái tử): gắn vào khớp vai để chuyển động theo tay
  if (spec.epaulettes) for (const arm of [ch.armA, ch.armB]) {
    const e = new THREE.Group(); e.position.set(0, 0.1, 0); arm.shoulder.add(e);
    ellipsoid(gm(spec.epaulettes), e, [0, 0, 0], [0.17, 0.06, 0.15]);
    for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * Math.PI * 1.2; part(G.capsule(0.014, 0.07), gm(spec.epaulettes), e, { pos: [Math.sin(a) * 0.15, -0.06, Math.cos(a) * 0.13], outline: false }); }
  }

  // thánh giá đeo ngực + dây chuyền
  if (spec.cross) {
    const y = k.ym(0.6), c = gm(spec.cross);
    const z = frontZ(y) + (spec.pellegrina ? 0.03 : 0.03);
    part(G.box(0.07, 0.26, 0.04, 0.01), c, torso, { pos: [0, y, z] });
    part(G.box(0.2, 0.07, 0.04, 0.01), c, torso, { pos: [0, y + 0.05, z] });
    drape(22, 0.22, top - 0.12, 0.2, (x, yy, zz) => part(G.sphere(1, 8, 6), c, torso, { pos: [x, yy, zz], scale: 0.014, outline: false }));
  }
  if (spec.necklace) drape(24, 0.16, top - 0.1, 0.26, (x, y, z) => part(G.sphere(1, 12, 10), gm(spec.necklace, [0.75, 0.75, 0.82]), torso, { pos: [x, y, z], scale: 0.032, outline: false }));
  if (spec.mala) drape(16, 0.42, top - 0.1, 0.3, (x, y, z, i) => ellipsoid(gm(spec.mala), torso, [x, y, z + 0.01], [0.05, 0.05, 0.05]));
  if (spec.pendant) { const y = top - 0.1 - 0.16; ellipsoid(gm(spec.pendant, [0.6, 0.6, 0.7]), torso, [0, y - 0.04, frontZ(y - 0.04) + 0.05], [0.07, 0.09, 0.04]); }

  // bao súng bên hông (súng lục cắm trong bao, báng thò ra)
  if (spec.holster) {
    const hg2 = new THREE.Group(); hg2.position.set(-0.36 * Wd * sx / 1.55, -0.12, 0.05); hg2.rotation.z = 0.12; hips.add(hg2);
    part(G.box(0.12, 0.3, 0.1, 0.03), gm(spec.holsterColor || '#6b3f22'), hg2, { pos: [0, -0.1, 0] });
    part(G.box(0.07, 0.15, 0.09, 0.03), gm(WOOD), hg2, { pos: [0, 0.1, -0.01], rot: [0, 0, 0.35] });
    for (let i = 0; i < 4; i++) part(cyl(0.016, 0.016, 0.07, 8), gm('#d9a441'), hips, { pos: [-0.12 + i * 0.07, 0.03, frontZ(0.03) + 0.02], rot: [0, 0, 0] });
  }
  // bao kiếm đeo hông trái, chuôi vàng
  if (spec.sheath) {
    const sg = new THREE.Group(); sg.position.set(0.34 * Wd * sx / 1.55, -0.04, 0.12); sg.rotation.set(-0.55, 0, -0.12); hips.add(sg);
    part(G.box(0.07, 0.75, 0.05, 0.02), gm(spec.sheath), sg, { pos: [0, -0.36, 0] });
    part(G.box(0.08, 0.06, 0.06, 0.01), gm(GOLD), sg, { pos: [0, -0.73, 0] });
    part(G.box(0.2, 0.04, 0.06, 0.01), gm(GOLD), sg, { pos: [0, 0.03, 0] });
    part(G.capsule(0.03, 0.12), gm('#3a2418'), sg, { pos: [0, 0.13, 0] });
    ellipsoid(gm(GOLD), sg, [0, 0.24, 0], [0.04, 0.04, 0.04]);
  }

  // thú cưng đậu trên vai trái (pet=parrot): vẹt xanh lá, cánh đỏ, mỏ vàng, đuôi xanh dương
  if (spec.pet === 'parrot') {
    const p = ch.pet = new THREE.Group(); p.position.set(0.5 * sx / 1.55 + 0.36, top + 0.0, 0.08); p.rotation.y = -0.25; p.scale.setScalar(1.35); torso.add(p);
    const green = gm('#3fb34f'), red = gm('#d8352f'), blue = gm('#2f6bd6');
    ellipsoid(green, p, [0, 0.16, 0], [0.12, 0.17, 0.12], [0.2, 0, 0]);
    ellipsoid(green, p, [0, 0.36, 0.04], [0.11, 0.11, 0.11]);
    ellipsoid(gm('#f2c230'), p, [0, 0.33, 0.15], [0.045, 0.06, 0.06], [0.5, 0, 0]);
    for (const s of [-1, 1]) { ellipsoid(gm('#ffffff'), p, [s * 0.055, 0.39, 0.12], [0.035, 0.035, 0.02]); part(G.sphere(1, 8, 6), toon('#141414'), p, { pos: [s * 0.058, 0.39, 0.138], scale: 0.017, outline: false }); ellipsoid(red, p, [s * 0.11, 0.14, -0.01], [0.04, 0.13, 0.08], [0.25, 0, s * 0.15]); }
    part(G.capsule(0.035, 0.26), blue, p, { pos: [0, -0.06, -0.12], rot: [0.55, 0, 0] });
    for (const s of [-1, 1]) part(G.capsule(0.015, 0.05), gm('#3a2418'), p, { pos: [s * 0.04, 0.0, 0.03], outline: false });
  }

  if (spec.held) buildHeld(spec, ch.armA.hand);
}
