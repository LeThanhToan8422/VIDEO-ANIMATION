// Không khí ánh sáng: tint = hệ số nhân màu toàn cảnh; vig = độ tối 4 góc; grain = nhiễu hạt
export const MOODS = {
  day: { tint: [1, 1, 1], vig: 0.12, grain: 0 },
  warm: { tint: [1, 0.93, 0.82], vig: 0.18, grain: 0.01 },
  cold: { tint: [0.8, 0.87, 0.97], vig: 0.25, grain: 0.02 },
  evening: { tint: [0.9, 0.78, 0.72], vig: 0.28, grain: 0.02 },
  dawn: { tint: [0.86, 0.82, 0.88], vig: 0.22, grain: 0.02 },
  night: { tint: [0.4, 0.44, 0.64], vig: 0.5, grain: 0.045 },
  warmnight: { tint: [0.52, 0.45, 0.42], vig: 0.48, grain: 0.04 },
  dark: { tint: [0.25, 0.28, 0.42], vig: 0.58, grain: 0.06 },
  horror: { tint: [0.56, 0.5, 0.78], vig: 0.72, grain: 0.05 },
  blackout: { tint: [0.09, 0.1, 0.16], vig: 0.72, grain: 0.08 }
};
const ALIAS = { ngay: 'day', am: 'warm', lanh: 'cold', chieu: 'evening', binhminh: 'dawn', dem: 'night', toi: 'night', demam: 'warmnight', tamtoi: 'dark', matdien: 'blackout', kinhdi: 'horror' };
export function resolveMood(n) {
  const k = (n || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
  return MOODS[k] ? k : ALIAS[k] || null;
}
