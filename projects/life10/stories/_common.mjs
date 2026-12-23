export const WHEEL = ['АЦТЕКИ', 'МАЛИ', 'ГОЛЛАНДИЯ', 'ВАВИЛОН', 'ОСМАНЫ', 'ФРАНЦИЯ', 'ИНКИ', 'КОРЕЯ', 'ИНДИЯ', 'СТЕПЬ'];
export const intro = (say, extra = {}) => ({ say, wheel: 1, bg: 'wheel', nohud: 1, min: 4.6, ...extra });
export const wheelBg = (wall = '#7a3350') => ({ wall, pat: 'rays', ground: 'dark', gy: 1700 });
// 2026 год: общие персонажи
export const digger = { hat: 'hard', of: 'coat', c1: '#e8853a', c2: '#ffe066', pants: '#4a5a78', hair: 'short', skin: '#e8b48c', lapel: 0 };
export const prof = { hair: 'short', hairC: '#8a8078', beard: 'goat', glasses: 1, of: 'coat', c1: '#6b7f5a', c2: '#e8b83a', pants: '#4a4656', skin: '#edc09a', lapel: 1, len: 60 };
export const guide = { hair: 'bun', hairC: '#6b3a22', of: 'dress', c1: '#3f7a8f', c2: '#ffd43a', skin: '#edc09a' };
export const tourist = { hat: 'safari', of: 'tunic', c1: '#5aa8c8', c2: '#fff', pants: '#c9a56a', skin: '#edb48c', pat: 'dots', hair: 'short' };
export const DIG = { sky: 'day', mount: '#b9a58a', cap: 0, ground: 'dirt', items: [['wall', 540, 1290, 1, { w: 1200, h: 150 }]] };
export const MUS = { wall: '#d9d3e3', pat: 'panel', ground: 'tile' };
