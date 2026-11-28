// Thư viện biểu cảm. Mỗi biểu cảm là tập tham số khuôn mặt (các giá trị số, chuyển mượt được).
export const FACE_BASE = {
  eyeOpen: 1, eyeScale: 1, lid: 0.38, lidTilt: 0,
  happyEyes: 0, squeeze: 0, wink: 0, heart: 0, spiral: 0, star: 0, shock: 0,
  brow: 0, browTilt: 0, browY: 0, browAsym: 0,
  mouthCurve: 0.55, mouthOpen: 0, mouthWidth: 1, mouthSkew: 0, wobble: 0, teeth: 0,
  blush: 0, cheek: 1, sweat: 0, tear: 0, tearStream: 0, gloom: 0, vein: 0, bloodshot: 0, drops: 0,
  lookX: 0, lookY: 0,
  xeyes: 0, blank: 0, melt: 0, tongue: 0, whisker: 0, shades: 0, mouthRound: 0, teary: 0, grit: 0
};

export const EXPRESSIONS = {
  neutral: {},
  smile: { lid: 0.2, mouthCurve: 0.85, mouthWidth: 1.05, blush: 0.3 },
  happy: { lid: 0, happyEyes: 1, mouthCurve: 1, mouthOpen: 0.5, mouthWidth: 1.12, blush: 1 },
  laugh: { lid: 0, happyEyes: 1, mouthCurve: 1, mouthOpen: 0.95, mouthWidth: 1.25, blush: 1, brow: 1, browY: 0.6 },
  smug: { lid: 0.58, lidTilt: 0.08, brow: 1, browTilt: 0.15, browAsym: 0.9, mouthCurve: 0.65, mouthSkew: 0.85, mouthWidth: 0.75 },
  proud: { lid: 0, happyEyes: 1, brow: 1, browY: 0.4, mouthCurve: 0.9, mouthSkew: 0.2, mouthWidth: 0.9, blush: 0.4 },
  surprised: { lid: 0, eyeScale: 1.35, brow: 1, browY: 1.1, browTilt: -0.1, mouthCurve: 0, mouthOpen: 0.75, mouthWidth: 0.42, cheek: 0 },
  shocked: { lid: 0, shock: 1, brow: 1, browY: 1.3, mouthCurve: -0.3, mouthOpen: 1, mouthWidth: 0.7, gloom: 1, cheek: 0, sweat: 0.6 },
  sad: { lid: 0.3, lidTilt: -0.4, brow: 1, browTilt: -0.5, browY: 0.3, mouthCurve: -0.7, mouthWidth: 0.7, tear: 1, cheek: 0, lookY: -3 },
  cry: { squeeze: 1, brow: 1, browTilt: -0.6, browY: 0.3, mouthCurve: -0.8, mouthOpen: 0.6, mouthWidth: 0.9, wobble: 1, tearStream: 1, cheek: 0 },
  angry: { lid: 0.42, lidTilt: 0.5, brow: 1, browTilt: 0.65, browY: -0.45, mouthCurve: -0.6, mouthOpen: 0.2, mouthWidth: 0.85, cheek: 0 },
  furious: { lid: 0.35, lidTilt: 0.6, brow: 1, browTilt: 0.85, browY: -0.6, mouthCurve: -0.7, mouthOpen: 0.7, mouthWidth: 1.1, teeth: 1, vein: 1, cheek: 0 },
  wink: { lid: 0.1, wink: 1, mouthCurve: 0.95, mouthSkew: 0.4, mouthOpen: 0.15, blush: 0.7 },
  nervous: { lid: 0.08, eyeScale: 0.9, brow: 1, browTilt: -0.35, browY: 0.25, mouthCurve: -0.25, wobble: 1, sweat: 1, mouthWidth: 0.85, cheek: 0 },
  scared: { lid: 0, eyeScale: 0.8, shock: 0.6, brow: 1, browTilt: -0.55, browY: 0.6, mouthCurve: -0.5, mouthOpen: 0.35, mouthWidth: 0.8, wobble: 1, sweat: 1, drops: 0.5, gloom: 0.6, cheek: 0 },
  terrified: { lid: 0, shock: 1, eyeScale: 1.25, bloodshot: 1, brow: 1, browTilt: -0.65, browY: 1.3, mouthCurve: -0.55, mouthOpen: 0.95, mouthWidth: 0.95, teeth: 1, sweat: 1, drops: 1, gloom: 0.9, cheek: 0 },
  confused: { lid: 0.15, brow: 1, browTilt: -0.15, browAsym: 1, mouthCurve: -0.1, mouthSkew: -0.7, mouthWidth: 0.6, wobble: 1, lookX: 4, lookY: 3 },
  thinking: { lid: 0.25, brow: 1, browAsym: 0.9, mouthCurve: 0.05, mouthSkew: -0.6, mouthWidth: 0.55, lookX: 6, lookY: 6 },
  bored: { lid: 0.65, mouthCurve: 0, mouthWidth: 0.7, cheek: 0, lookX: -3 },
  sleepy: { lid: 0.82, mouthCurve: 0.1, mouthOpen: 0.12, mouthWidth: 0.4, cheek: 0 },
  love: { heart: 1, mouthCurve: 1, mouthOpen: 0.35, mouthWidth: 1.05, blush: 1 },
  starry: { star: 1, mouthCurve: 1, mouthOpen: 0.7, mouthWidth: 1.1, blush: 0.6, brow: 1, browY: 0.6 },
  determined: { lid: 0.2, lidTilt: 0.3, brow: 1, browTilt: 0.5, browY: -0.2, mouthCurve: 0.2, mouthWidth: 0.8, mouthSkew: 0.2, teeth: 0.0 },
  disgusted: { lid: 0.5, lidTilt: 0.1, brow: 1, browTilt: 0.3, browAsym: -0.8, mouthCurve: -0.5, mouthSkew: 0.7, mouthWidth: 0.7, wobble: 1, cheek: 0 },
  embarrassed: { lid: 0.1, blush: 1.2, brow: 1, browTilt: -0.3, mouthCurve: 0.3, wobble: 1, mouthWidth: 0.7, sweat: 0.6, lookX: -6, lookY: -3 },
  dizzy: { spiral: 1, mouthCurve: -0.1, wobble: 1, mouthOpen: 0.2, mouthWidth: 0.8, cheek: 0 },
  gloomy: { lid: 0.5, lidTilt: -0.2, gloom: 1, mouthCurve: -0.4, mouthWidth: 0.6, cheek: 0, lookY: -4 },
  // --- biểu cảm "lố" cho khung gag ---
  dead: { xeyes: 1, mouthCurve: -0.5, mouthOpen: 0.12, mouthWidth: 0.6, cheek: 0, brow: 0 },
  horror: { blank: 1, eyeScale: 1.25, brow: 1, browTilt: 0.8, browY: -0.5, mouthCurve: -0.15, mouthOpen: 0.25, mouthWidth: 0.55, cheek: 0 },
  melt: { melt: 1, brow: 1, browTilt: -0.7, browY: 0.8, mouthCurve: -0.7, mouthOpen: 0.5, mouthWidth: 0.7, wobble: 1, cheek: 0 },
  meme: { lid: 0.55, brow: 1, browY: 0.5, tongue: 1, whisker: 1, blush: 1.3, sweat: 1, drops: 1, cheek: 0, lookX: -3 },
  cool: { shades: 1, brow: 1, browTilt: 0.4, mouthCurve: 0.45, mouthSkew: 0.7, mouthWidth: 0.7, cheek: 0 },
  // --- bộ biểu cảm "nhìn là hiểu" ---
  uatuc: { lid: 0, shock: 1, eyeScale: 1.08, teary: 1, brow: 1, browTilt: -0.55, browY: 0.5, grit: 1, mouthCurve: -0.7, mouthWidth: 0.85, sweat: 1, drops: 0.6, cheek: 0, blush: 0.5 }, // khóc uất ức: mắt trắng ầng ậng, nghiến răng
  camnin: { lid: 0.12, teary: 1, eyeScale: 1.12, brow: 1, browTilt: -0.65, browY: 0.55, mouthCurve: -0.75, mouthWidth: 0.5, wobble: 1, blush: 0.9, cheek: 0 }, // cố nín khóc, môi mếu run
  gaokhoc: { squeeze: 1, brow: 1, browTilt: -0.75, browY: 0.7, mouthCurve: -0.95, mouthOpen: 1, mouthWidth: 1.3, tearStream: 1, wobble: 1, blush: 0.8, cheek: 0 }, // gào khóc nức nở, nước mắt thành suối
  phatdien: { lid: 0, shock: 1, bloodshot: 1, eyeScale: 0.95, brow: 1, browTilt: 0.95, browY: -0.55, grit: 1, mouthCurve: -0.2, mouthOpen: 0.4, vein: 1, cheek: 0 }, // điên tiết: mắt vằn đỏ, gân trán, nghiến răng
  catan: { lid: 0, eyeScale: 0.32, mouthCurve: -0.1, mouthOpen: 0.22, mouthWidth: 0.28, gloom: 1, cheek: 0, brow: 0 }, // đứng hình: mắt chấm bé tí, miệng chữ o, trán xanh
  nhamhiem: { lid: 0.55, lidTilt: 0.45, brow: 1, browTilt: 0.75, browY: -0.2, mouthCurve: 1, mouthOpen: 0.3, mouthWidth: 1.35, mouthSkew: 0.25, teeth: 1, cheek: 0 }, // cười nham hiểm
  sungsuong: { lid: 0, happyEyes: 1, mouthCurve: 1, mouthOpen: 0.75, mouthWidth: 1.2, blush: 1.4, brow: 1, browY: 0.8, sweat: 0, cheek: 1 }, // sung sướng tột độ
  sleeping: { eyeOpen: 0, mouthCurve: 0.15, mouthOpen: 0.08, mouthWidth: 0.35, cheek: 0 }
};

// Tên tiếng Việt dùng được trong kịch bản
export const EXPR_ALIASES = {
  'binhthuong': 'neutral', 'cuoi': 'smile', 'vui': 'happy', 'cuoito': 'laugh', 'tumang': 'smug', 'tuhao': 'proud',
  'ngacnhien': 'surprised', 'socc': 'shocked', 'soc': 'shocked', 'buon': 'sad', 'khoc': 'cry', 'gian': 'angry',
  'giandu': 'furious', 'nhaymat': 'wink', 'lolang': 'nervous', 'so': 'scared', 'boirroi': 'confused', 'boiroi': 'confused',
  'suynghi': 'thinking', 'chan': 'bored', 'buonngu': 'sleepy', 'yeu': 'love', 'phankhich': 'starry', 'quyettam': 'determined',
  'ghe': 'disgusted', 'kinhhai': 'terrified', 'hoangso': 'terrified', 'khiepso': 'terrified', 'ngai': 'embarrassed', 'chongmat': 'dizzy', 'uam': 'gloomy', 'ngu': 'sleeping', 'chet': 'dead', 'kinhdi': 'horror', 'tanchay': 'melt', 'lacca': 'meme', 'ngau': 'cool', 'khocuatuc': 'uatuc', 'ninkhoc': 'camnin', 'diennguoi': 'phatdien', 'dunghinh': 'catan'
};

export function resolveExpr(name) {
  if (!name) return null;
  const k = name.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/[\s_-]/g, '');
  if (EXPRESSIONS[k]) return k;
  if (EXPRESSIONS[name]) return name;
  return EXPR_ALIASES[k] || null;
}

export const faceOf = name => ({ ...FACE_BASE, ...(EXPRESSIONS[name] || {}) });
export function blendFace(F, name, w) {
  if (w <= 0) return F; w = Math.min(1, w);
  const X = faceOf(name);
  for (const k in X) F[k] += (X[k] - F[k]) * w;
  return F;
}
