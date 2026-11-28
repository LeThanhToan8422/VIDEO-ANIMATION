// Tự sinh một "tập" trình diễn toàn bộ nhân vật / biểu cảm / động tác — dùng để tra cứu nhanh.
import { PRESETS } from './characters/presets.js';
import { EXPRESSIONS } from './engine/expressions.js';
import { GESTURES, STANCES } from './engine/actions.js';

export function galleryScript() {
  const ids = Object.keys(PRESETS);
  const L = [
    '@title Thư viện nhân vật & động tác', '@format 16:9', '@captions subtitle', '@cam manual', '@gap 0.2',
    ...ids.map(id => `@char ${id}`),
    '> cam wide',
    '# Nhân vật',
    'dan: Bộ nhân vật dựng sẵn: ' + ids.map(i => PRESETS[i].name).join(', '),
    '> all wave', '> wait 1.5', '> cam orbit', '> wait 6', '> cam wide',
    '# Biểu cảm'
  ];
  for (const e of Object.keys(EXPRESSIONS)) L.push(`> all ${e}`, `dan: Biểu cảm: ${e}`, '> wait 0.6');
  L.push('> all neutral', '# Động tác');
  for (const g of Object.keys(GESTURES)) {
    if (g === 'talk') continue;
    L.push(`> all ${g}`, `dan: Động tác: ${g}`, `> wait ${Math.max(0.5, Math.min(GESTURES[g].dur, 3) - 1.2).toFixed(1)}`);
    if (GESTURES[g].loop) L.push('> all stop');
  }
  L.push('# Tư thế');
  for (const s of Object.keys(STANCES)) L.push(`> all ${s}`, `dan: Tư thế: ${s}`, '> wait 0.8');
  L.push('> all idle', '# Đi lại & góc máy',
    'dan: Đi bộ, chạy, quay người, nhìn nhau', '> moc walk to -6', '> lan run to 6', '> wait 2.5', '> moc walk to -3.6', '> lan walk to 3.6', '> wait 2.5',
    '> cam close moc', 'moc (happy): Xin chào, mình là Mộc!', '> cam close lan', 'lan (smug, hips): Còn mình là Lan.',
    '> cam ots moc lan', 'moc (surprised, look lan): Ồ, góc máy qua vai!', '> cam low', '> all cheer', 'dan: Góc thấp', '> cam high', 'dan: Góc cao',
    '> cam wide', '> all bow', 'dan: Hết thư viện!');
  return L.join('\n');
}
