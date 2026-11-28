// Đồ vật cầm tay: gắn vào nhóm bàn tay (gốc = cổ tay, ngón chỉ xuống -y, lòng tay hướng vào trong).
// Mỗi đồ vật dựng trong "khung nắm": tâm nắm tay ở gốc, cán chạy theo trục Z (từ ngón trỏ → ngón út).
// grip(): đặt khung nắm vào giữa nắm tay. Đồ vật 2 tay (bát + miếng rửa…) khai báo trong ACTION_ITEMS ở actions.js.
import * as THREE from 'three';
import { toon, part, ellipsoid, G } from './toon.js';
import { HAND_OBJECTS } from './objects.js';

const M = (c, s) => toon(c, { shade: s || [0.8, 0.78, 0.8] });
const stick = (g, len, r, mat, z0) => part(G.capsule(r, len), mat, g, { pos: [0, 0, z0 - len / 2], rot: [Math.PI / 2, 0, 0] }); // cán dọc -Z từ z0

export const ITEMS = {
  // cây lau nhà: cán dài, đầu bông lau ở cuối
  mop() {
    const g = new THREE.Group();
    stick(g, 1.55, 0.028, M('#3d8fd1'), 0.3);
    const head = new THREE.Group(); head.position.z = -1.32; g.add(head);
    part(G.box(0.08, 0.08, 0.06, 0.02), M('#2a2f38'), head);
    const yarn = M('#f1f1ea', [0.85, 0.82, 0.85]);
    for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; part(G.capsule(0.03, 0.16), yarn, head, { pos: [Math.cos(a) * 0.07, Math.sin(a) * 0.07, -0.11], rot: [Math.PI / 2 + Math.sin(a) * 0.3, Math.cos(a) * 0.3, 0] }); }
    return g;
  },
  // chổi quét nhà (chổi chít)
  broom() {
    const g = new THREE.Group();
    stick(g, 1.25, 0.03, M('#c99a5b'), 0.25);
    const fan = new THREE.Group(); fan.position.z = -1.05; g.add(fan);
    part(G.box(0.07, 0.07, 0.09, 0.02), M('#c0392b'), fan);
    const straw = M('#e4c06a', [0.85, 0.8, 0.85]);
    for (let i = -3; i <= 3; i++) part(G.capsule(0.025, 0.36), straw, fan, { pos: [0, i * 0.045, -0.2], rot: [Math.PI / 2, i * 0.09, 0] });
    return g;
  },
  // bình tưới: tay cầm trong nắm, thân bình phía dưới-trước, vòi hướng +Z; userData.stream = dòng nước (bật khi tưới)
  wateringcan() {
    const g = new THREE.Group(), body = M('#4caf50'), dark = M('#2e7d32');
    part(G.torus(0.09, 0.022), dark, g, { rot: [0, Math.PI / 2, 0] });
    part(G.lathe([[0.14, -0.4], [0.2, -0.33], [0.2, -0.17], [0.16, -0.1]]), body, g, { pos: [0, 0, 0.02] });
    part(G.capsule(0.03, 0.42), body, g, { pos: [0, -0.18, 0.32], rot: [-0.95, 0, 0] });
    part(G.sphere(0.06, 16, 12), dark, g, { pos: [0, -0.04, 0.5], scale: [1, 1, 0.5] });
    const stream = new THREE.Group(); stream.position.set(0, -0.06, 0.54); g.add(stream);
    const water = toon('#7cc8ff', { shade: [0.9, 0.9, 0.9] });
    for (let i = 0; i < 6; i++) part(G.sphere(0.035, 10, 8), water, stream, { pos: [0, -0.12 * i, 0.07 * i], scale: [1, 1.6, 1], outline: false });
    g.userData.stream = stream; stream.visible = false;
    return g;
  },
  // bát
  bowl() {
    const g = new THREE.Group();
    part(G.lathe([[0.02, -0.07], [0.15, -0.05], [0.2, 0.06], [0.19, 0.075]]), M('#ffffff', [0.86, 0.84, 0.86]), g, { pos: [0, 0.02, 0.06] });
    return g;
  },
  // miếng rửa bát + bọt
  sponge() {
    const g = new THREE.Group();
    part(G.box(0.1, 0.07, 0.15, 0.02), M('#ffd23f'), g);
    part(G.box(0.1, 0.025, 0.15, 0.01), M('#3aa655'), g, { pos: [0, -0.045, 0] });
    const foam = toon('#ffffff', { shade: [0.95, 0.95, 0.95] });
    for (let i = 0; i < 4; i++) part(G.sphere(0.035, 10, 8), foam, g, { pos: [Math.sin(i * 2.1) * 0.05, 0.05 + (i % 2) * 0.02, Math.cos(i * 2.1) * 0.06], outline: false });
    return g;
  },
  // sách mở (dựng theo khung THÂN NGƯỜI: mặt trang hướng -Z về phía người đọc; giữ thẳng bằng ITEM_UPRIGHT)
  book() {
    const g = new THREE.Group(), cov = M('#d64545'), pg = M('#fbf6e9', [0.9, 0.88, 0.9]);
    for (const s of [-1, 1]) {
      const h = new THREE.Group(); h.rotation.y = -s * 0.28; g.add(h);
      part(G.box(0.22, 0.3, 0.02, 0.008), cov, h, { pos: [s * 0.115, 0, 0.012] });
      part(G.box(0.2, 0.28, 0.025, 0.006), pg, h, { pos: [s * 0.105, 0, -0.008], outline: false });
    }
    g.children.forEach(c => c.position.set(0, 0.12, 0.05)); return g;
  },
  // bút
  pen() {
    const g = new THREE.Group();
    stick(g, 0.2, 0.013, M('#2f6fdc'), 0.1);
    part(G.sphere(0.014, 8, 6), M('#222'), g, { pos: [0, 0, -0.12] });
    return g;
  },
  // đũa
  chopsticks() {
    const g = new THREE.Group(), m = M('#c79b5f');
    stick(g, 0.42, 0.014, m, 0.1).position.x = 0.018;
    stick(g, 0.42, 0.014, m, 0.1).position.x = -0.018;
    return g;
  },
  // tờ giấy (giấy mời, bài kiểm tra, bài văn): khung THÂN NGƯỜI, mặt giấy hướng +Z (ra phía trước)
  paper() {
    const g = new THREE.Group();
    part(G.box(0.24, 0.32, 0.008, 0.004), M('#ffffff', [0.92, 0.9, 0.92]), g, { pos: [0, 0.1, 0.03] });
    const ln = M('#9fb4d8', [1, 1, 1]);
    for (let i = 0; i < 5; i++) part(G.box(0.17, 0.008, 0.002, 0.001), ln, g, { pos: [0, 0.2 - i * 0.045, 0.036], outline: false });
    return g;
  },
  // vở (đặt nằm gần phẳng trước ngực khi viết)
  notebook() {
    const g = new THREE.Group();
    part(G.box(0.3, 0.22, 0.02, 0.006), M('#5b8def'), g, { pos: [0.08, 0.02, 0] });
    part(G.box(0.28, 0.2, 0.012, 0.004), M('#fbf6e9', [0.9, 0.88, 0.9]), g, { pos: [0.08, 0.02, 0.014], outline: false });
    return g;
  },
  // kính lúp (khung THÂN NGƯỜI: cán xuống, mắt kính hướng ra trước)
  magnifier() {
    const g = new THREE.Group();
    part(G.capsule(0.022, 0.14), M('#3b2a1e'), g, { pos: [0, 0.02, 0.03] });
    part(G.torus(0.1, 0.018), M('#c9a227'), g, { pos: [0, 0.2, 0.03] });
    const glass = new THREE.Mesh(new THREE.CircleGeometry(0.095, 24), new THREE.MeshBasicMaterial({ color: '#cfefff', transparent: true, opacity: 0.45 }));
    glass.position.set(0, 0.2, 0.03); g.add(glass);
    return g;
  },
  // khăn lau
  towel() {
    const g = new THREE.Group();
    part(G.box(0.05, 0.26, 0.16, 0.03), M('#7ec8e3'), g, { pos: [0, -0.1, 0] });
    return g;
  },
  // quạt nan
  fan() {
    const g = new THREE.Group();
    stick(g, 0.12, 0.015, M('#a07040'), 0.06);
    part(G.sphere(1, 20, 12), M('#e9c46a'), g, { pos: [0, 0, -0.26], scale: [0.02, 0.2, 0.2] });
    return g;
  }
};

Object.assign(ITEMS, HAND_OBJECTS); // dép, roi, thước, dao, chén, bát cơm, đĩa, thìa (kích thước thật — xem objects.js)

/** Đặt đồ vật vào nắm tay: dịch vào giữa nắm (về phía lòng tay), cán theo trục ngón trỏ→út. */
export function grip(hand, side, item, k = 1) {
  const holder = new THREE.Group();
  holder.position.set(-side * 0.075 * k, -0.075 * k, 0); // lòng tay hướng vào trong (-side)
  holder.add(item); hand.add(holder);
  holder.visible = false;
  return holder;
}
