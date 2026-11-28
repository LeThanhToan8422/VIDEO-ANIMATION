// Lõi đồ hoạ toon: shader 2 tông màu + viền nét (inverted hull) + helper dựng khối
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

THREE.ColorManagement.enabled = false; // dùng mã màu sRGB thô, đúng như vẽ 2D

export const INK = '#3a2a22';
// Ánh sáng tính trong không gian camera -> luôn chiếu từ trên-trái màn hình, góc nào cũng giống tranh 2D
export const lightU = { value: new THREE.Vector3(-0.45, 0.65, 0.62).normalize() };
// uWidth: độ dày nét (NDC) ở khoảng cách uRef; vật gần nét dày hơn, xa nét mảnh hơn (có giới hạn)
export const outlineU = { uWidth: { value: 0.0085 }, uAspect: { value: 1 }, uRef: { value: 10.5 } };

// Không khí (mood): nhân toàn bộ màu cảnh, vd ban đêm = xanh tối. Đèn điểm: tối đa 6 nguồn sáng có thật trong cảnh.
export const MAX_LIGHTS = 6;
export const moodU = { value: new THREE.Vector3(1, 1, 1) };
export const plPosU = { value: Array.from({ length: MAX_LIGHTS }, () => new THREE.Vector4(0, 0, 0, 0)) };
export const plColU = { value: Array.from({ length: MAX_LIGHTS }, () => new THREE.Vector3()) };

const toonVS = /* glsl */`
varying vec3 vN; varying vec2 vUv; varying vec3 vV; varying vec3 vWP; varying vec3 vWN;
void main(){ vUv=uv; vN=normalize(normalMatrix*normal);
  vec4 wp=modelMatrix*vec4(position,1.); vWP=wp.xyz; vWN=normalize(mat3(modelMatrix)*normal);
  vec4 mv=viewMatrix*wp; vV=mv.xyz; gl_Position=projectionMatrix*mv; }`;
const toonFS = /* glsl */`
uniform vec3 uColor; uniform vec3 uShade; uniform sampler2D uMap; uniform float uUseMap;
uniform vec3 uLight; uniform float uThresh; uniform vec3 uMood; uniform vec3 uFx;
uniform vec4 uPLp[${MAX_LIGHTS}]; uniform vec3 uPLc[${MAX_LIGHTS}];
varying vec3 vN; varying vec2 vUv; varying vec3 vV; varying vec3 vWP; varying vec3 vWN;
void main(){
  vec3 n=normalize(vN); float d=dot(n,uLight);
  float t=smoothstep(uThresh-.02,uThresh+.02,d);
  vec3 base=uUseMap>.5?texture2D(uMap,vUv).rgb:uColor;
  vec3 col=mix(base*uShade,base,t);
  float rim=pow(1.-max(dot(n,normalize(-vV)),0.),3.);
  col+=rim*.05*(1.-t);
  col*=1.-uFx.y*(1.-smoothstep(-.5,-.3,d)); // bóng lõi: mép tối xa nguồn sáng
  col+=uFx.x*smoothstep(.5,.6,d)*(1.-col*.35); // mảng sáng bóng
  col*=1.-uFx.z*(1.-smoothstep(.12,.55,vWP.y)); // tối nhẹ sát đất
  col*=uMood;
  vec3 wn=normalize(vWN);
  for(int i=0;i<${MAX_LIGHTS};i++){
    vec4 P=uPLp[i]; if(P.w<=0.) continue;
    vec3 L=P.xyz-vWP; float dd=length(L);
    float att=clamp(1.-dd/P.w,0.,1.); att*=att;
    float band=smoothstep(-.05,.08,dot(wn,L/max(dd,1e-3)));
    col+=base*uPLc[i]*att*(.3+.7*band);
  }
  gl_FragColor=vec4(col,1.);
}`;

const matCache = new Map();
/** Chất liệu toon. shade = hệ số nhân màu cho vùng tối. */
export function toon(color = '#ffffff', { shade = [0.84, 0.8, 0.85], map = null, fx = [0, 0, 0] } = {}) {
  const key = map ? null : color + shade.join(',') + '|' + fx.join(',');
  if (key && matCache.has(key)) return matCache.get(key);
  const m = new THREE.ShaderMaterial({
    vertexShader: toonVS, fragmentShader: toonFS,
    uniforms: {
      uColor: { value: new THREE.Color(color) }, uShade: { value: new THREE.Vector3(...shade) },
      uMap: { value: map }, uUseMap: { value: map ? 1 : 0 }, uLight: lightU, uThresh: { value: 0.1 }, uFx: { value: new THREE.Vector3(...fx) },
      uMood: moodU, uPLp: plPosU, uPLc: plColU
    }
  });
  if (key) matCache.set(key, m);
  return m;
}

function makeOutlineMat(color, mul = 1, calm = false) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide,
    uniforms: { ...outlineU, uColor: { value: new THREE.Color(color) }, uMul: { value: mul } },
    vertexShader: /* glsl */`
    uniform float uWidth; uniform float uAspect; uniform float uRef; uniform float uMul;
    void main(){
      vec4 c=projectionMatrix*modelViewMatrix*vec4(position,1.);
      vec3 n=normalize(normalMatrix*normal);
      float k=clamp(uRef/c.w,.45,1.8);
      vec2 o=n.xy; o.x/=uAspect;
      float nz=${calm ? '.9+.16' : '.74+.42'}*(.5+.5*sin(position.x*23.+position.y*17.)*sin(position.z*19.+position.y*11.)); // độ dày nét thay đổi như bút
      c.xy+=o*uWidth*uMul*k*nz*c.w;
      gl_Position=c;
    }`,
    fragmentShader: `uniform vec3 uColor; void main(){ gl_FragColor=vec4(uColor,1.); }`
  });
}
export const outlineMat = makeOutlineMat(INK);
// Viền đen đậm cho kiểu nhân vật build=bold (nét dày, đều như tranh vẽ tay)
export const BOLD_INK = '#141414';
export const outlineBoldMat = makeOutlineMat(BOLD_INK, 1.75);
export const outlineBeanMat = makeOutlineMat(BOLD_INK, 1.45, true); // nét đều, mịn cho cục bột
export const makeBeanOutline = mul => makeOutlineMat(BOLD_INK, mul, true); // nét viền theo cỡ nhân vật (thú cưng nhỏ → nét mảnh hơn)
export const outlineFineMat = makeOutlineMat('#2b1f1a', 0.7, true); // nét mảnh cho chi tiết nhỏ (túi, cổ áo...)
let curOutline = outlineMat;
/** Đổi viền mặc định cho các part() tạo sau đó (null = trả về viền nâu thường) */
export function setOutline(mat) { curOutline = mat || outlineMat; }

/** Chất liệu không đổ bóng, dùng ảnh canvas (mặt, phông nền, bảng...). */
export function flatMat(map, { transparent = false, side = THREE.FrontSide, glow = false, opacity = 1 } = {}) {
  return new THREE.ShaderMaterial({
    transparent: transparent || opacity < 1, side, depthWrite: !(transparent || opacity < 1),
    uniforms: { uMap: { value: map }, uMood: glow ? { value: new THREE.Vector3(1, 1, 1) } : moodU, uOp: { value: opacity } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D uMap; uniform vec3 uMood; uniform float uOp; varying vec2 vUv;
      void main(){ vec4 c=texture2D(uMap,vUv); if(c.a<.01) discard; gl_FragColor=vec4(c.rgb*uMood,c.a*uOp); }`
  });
}
/** Vật tự phát sáng (bóng đèn, màn hình): không bị tối theo không khí */
export function glowMat(color) { return new THREE.MeshBasicMaterial({ color: new THREE.Color(color) }); }

// ---------- hình khối (có cache) ----------
const geoCache = new Map();
const cached = (key, make) => { if (!geoCache.has(key)) geoCache.set(key, make()); return geoCache.get(key); };
export const G = {
  sphere: (r = 1, w = 40, h = 28) => cached(`s${r},${w},${h}`, () => new THREE.SphereGeometry(r, w, h)),
  capsule: (r, l) => cached(`c${r},${l}`, () => new THREE.CapsuleGeometry(r, l, 8, 20)),
  torus: (R, r, a = 16, b = 48) => cached(`t${R},${r}`, () => new THREE.TorusGeometry(R, r, a, b)),
  box: (w, h, d, r = 0.04) => cached(`b${w},${h},${d},${r}`, () => new RoundedBoxGeometry(w, h, d, 3, r)),
  /** Khối tròn xoay từ các điểm điều khiển (r,y), bo mượt bằng spline. phiStart=π để mặt trước nằm giữa ảnh UV. */
  lathe: (pts, seg = 48) => cached('l' + JSON.stringify(pts) + seg, () => {
    const p = new THREE.SplineCurve(pts.map(q => new THREE.Vector2(q[0], q[1]))).getSpacedPoints(48);
    p[0].x = Math.max(p[0].x, 0.001); p[p.length - 1].x = Math.max(p[p.length - 1].x, 0.001);
    return new THREE.LatheGeometry(p, seg, Math.PI);
  })
};

/** Tạo một bộ phận: mesh toon + viền nét. Trả về Group để tạo khớp. */
export function part(geo, mat, parent, { pos = [0, 0, 0], rot = [0, 0, 0], scale = [1, 1, 1], outline = true } = {}) {
  const g = new THREE.Group();
  g.position.set(...pos); g.rotation.set(...rot);
  if (typeof scale === 'number') g.scale.setScalar(scale); else g.scale.set(...scale);
  g.add(new THREE.Mesh(geo, mat));
  if (outline) g.add(new THREE.Mesh(geo, outline === true ? curOutline : outline));
  if (parent) parent.add(g);
  return g;
}
export const ellipsoid = (mat, parent, pos, scale, rot = [0, 0, 0]) => part(G.sphere(1, 32, 24), mat, parent, { pos, scale, rot });

/** Vết bóng mềm dưới chân */
let shadowTex = null;
export function makeShadow(size = 2.2) {
  if (!shadowTex) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 128;
    const g = cv.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(60,40,30,.5)'); gr.addColorStop(.6, 'rgba(60,40,30,.28)'); gr.addColorStop(1, 'rgba(60,40,30,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    shadowTex = new THREE.CanvasTexture(cv);
  }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: shadowTex, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.004; m.renderOrder = 1;
  return m;
}

export function canvasTex(cv) { const t = new THREE.CanvasTexture(cv); t.anisotropy = 8; return t; }
