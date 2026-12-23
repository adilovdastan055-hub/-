// Базовые помощники рисования и персонажи-куклы (canvas 2D)
export const INK = '#2b1a16';
export const TAU = Math.PI * 2;
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const eOut = t => 1 - Math.pow(1 - clamp(t), 3);
export const eIO = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
export const back = t => { t = clamp(t); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
export const rnd = s => { const x = Math.sin(s * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };

let g = null;
export const use = c => { g = c; };
export const G = () => g;
export function at(x, y, s, r, fn, sy) { g.save(); g.translate(x, y); if (r) g.rotate(r); if (s !== 1 || sy) g.scale(s, sy ?? s); fn(); g.restore(); }
export function fs(fill, lw = 9, stroke = INK) { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.strokeStyle = stroke; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
export function poly(p, fill, lw, st) { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); fs(fill, lw, st); }
export function rr(x, y, w, h, r, fill, lw, st) { g.beginPath(); g.roundRect(x, y, w, h, r); fs(fill, lw, st); }
export function el(x, y, rx, ry, fill, lw, st, a0 = 0, a1 = TAU) { g.beginPath(); g.ellipse(x, y, rx, ry ?? rx, 0, a0, a1); fs(fill, lw, st); }
export function ln(p, w = 9, st = INK) { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.strokeStyle = st; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
export function path(fn, fill, lw, st) { g.beginPath(); fn(g); fs(fill, lw, st); }
function clipShade(fn, a = .13, x = 0) { g.save(); g.beginPath(); fn(g); g.clip(); g.fillStyle = `rgba(20,5,25,${a})`; g.fillRect(x, -900, 900, 1800); g.restore(); }
export function text(s, x, y, size, fill = '#fff', o = {}) {
  g.font = `900 ${size}px ${o.font || 'Rubik Black'}`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
  if (o.lw !== 0) { g.lineJoin = 'round'; g.strokeStyle = o.st || INK; g.lineWidth = o.lw || size * .24; g.strokeText(s, x, y); }
  g.fillStyle = fill; g.fillText(s, x, y);
}
export const tw = (s, size) => { g.font = `900 ${size}px Rubik Black`; return g.measureText(s).width; };

// ───────── лицо
function eye(x, y, emo, blink, look) {
  if (emo === 'sleep' || blink || emo === 'happy' || emo === 'pain') {
    g.beginPath();
    if (emo === 'happy' && !blink) g.arc(x, y + 8, 20, Math.PI * 1.1, Math.PI * 1.9);
    else if (emo === 'pain') { g.moveTo(x - 18, y - 12); g.lineTo(x + 12, y); g.lineTo(x - 18, y + 12); }
    else g.arc(x, y - 6, 20, Math.PI * .1, Math.PI * .9);
    fs(null, 9); return;
  }
  const big = emo === 'shock' || emo === 'scared';
  el(x, y, big ? 31 : 25, big ? 37 : 30, '#fff', 6);
  el(x + look * 9, y + (emo === 'think' ? -8 : 2), big ? 11 : 17, big ? 12 : 20, INK, 0);
  el(x + look * 9 - 5, y - 6, 5, 6, '#fff', 0);
}
function face(c, emo, t, talk, seed) {
  const blink = ((t + seed * 1.7) % 3.1) < .11, look = emo === 'side' ? 1 : emo === 'smug' ? .8 : (c.look ?? .35);
  const y = 14;
  el(-82, y + 44, 24, 14, 'rgba(235,90,70,.33)', 0); el(82, y + 44, 24, 14, 'rgba(235,90,70,.33)', 0);
  eye(-50, y, emo, blink, look); eye(50, y, emo, blink, look);
  const bw = 11, bc = c.brow || c.hairC || INK;
  const b = { angry: [16, -2], evil: [18, 0], sad: [-14, -6], scared: [-14, -14], shock: [0, -22], smug: [4, -8], think: [6, -14], sick: [-10, 0] }[emo] || [0, -6];
  ln([[-78, y - 44 + b[1] - b[0]], [-28, y - 44 + b[1] + b[0]]], bw, bc); ln([[78, y - 44 + b[1] - b[0] * (emo === 'smug' ? -1 : 1)], [28, y - 44 + b[1] + b[0]]], bw, bc);
  const my = y + 66, open = talk ? Math.abs(Math.sin(t * 11 + seed)) : 0;
  if (talk && emo !== 'shock') { el(0, my, 24, 7 + open * 20, '#6b1f22', 7); if (open > .5) el(0, my + 12, 13, 7, '#e8655f', 0); }
  else if (emo === 'happy') path(p => { p.moveTo(-36, my - 8); p.quadraticCurveTo(0, my + 46, 36, my - 8); p.closePath(); }, '#6b1f22', 7);
  else if (emo === 'shock' || emo === 'scared') el(0, my + 6, 18, 24, '#6b1f22', 7);
  else if (emo === 'sad' || emo === 'sick') path(p => { p.moveTo(-26, my + 12); p.quadraticCurveTo(0, my - 14, 26, my + 12); }, null, 8);
  else if (emo === 'angry') path(p => { p.moveTo(-30, my + 6); p.lineTo(30, my + 2); }, null, 9);
  else if (emo === 'evil') path(p => { p.moveTo(-34, my - 4); p.quadraticCurveTo(6, my + 34, 40, my - 14); p.closePath(); }, '#fff', 7);
  else if (emo === 'smug') path(p => { p.moveTo(-14, my + 6); p.quadraticCurveTo(18, my + 14, 38, my - 10); }, null, 8);
  else if (emo === 'pain') path(p => { p.moveTo(-30, my + 4); p.lineTo(-14, my - 6); p.lineTo(0, my + 6); p.lineTo(14, my - 6); p.lineTo(30, my + 4); }, null, 8);
  else path(p => { p.moveTo(-20, my); p.quadraticCurveTo(0, my + 12, 20, my); }, null, 8);
  if (emo === 'scared' || emo === 'sick') path(p => { p.moveTo(112, y - 50); p.quadraticCurveTo(136, y - 6, 112, y); p.quadraticCurveTo(90, y - 6, 112, y - 50); }, '#8fd6f5', 5);
  if (c.pox) [[-70, 60], [-30, -60], [20, -70], [84, 50], [66, -50], [-96, -10], [30, 95]].forEach(q => el(q[0], q[1], 9, 9, '#d6453c', 3));
}
// ───────── волосы / шапки / борода (центр головы = 0,0; радиус ≈130)
const HAIR = {
  short(c) { path(p => { p.moveTo(-134, 14); p.bezierCurveTo(-160, -150, 160, -150, 134, 14); p.quadraticCurveTo(118, -40, 86, -62); p.quadraticCurveTo(30, -36, -20, -66); p.quadraticCurveTo(-96, -50, -134, 14); }, c.hairC); },
  bowl(c) { path(p => { p.moveTo(-138, 30); p.bezierCurveTo(-170, -160, 170, -160, 138, 30); p.lineTo(112, 26); p.lineTo(104, -36); p.lineTo(-104, -36); p.lineTo(-112, 26); p.closePath(); }, c.hairC); },
  curly(c) { for (let i = 0; i < 9; i++) { const a = Math.PI * (1.02 + i * .12); el(Math.cos(a) * 118, Math.sin(a) * 104 - 6, 38, 38, c.hairC, 8); } el(0, -72, 104, 44, c.hairC, 0); },
  afro(c) { HAIR.back = 1; path(p => { p.moveTo(-132, 10); p.bezierCurveTo(-170, -160, 170, -160, 132, 10); p.quadraticCurveTo(100, -62, 0, -62); p.quadraticCurveTo(-100, -62, -132, 10); }, c.hairC); },
  topknot(c) { el(0, -156, 34, 40, c.hairC); rr(-22, -132, 44, 16, 6, c.band || '#c23b2e', 6); HAIR.short(c); },
  long(c) { HAIR.short(c); }, bun(c) { el(0, -140, 52, 46, c.hairC); HAIR.short(c); }, bald() { }, wig(c) { el(-120, -6, 38, 52, c.hairC, 8); el(120, -6, 38, 52, c.hairC, 8); el(-122, 66, 32, 38, c.hairC, 8); el(122, 66, 32, 38, c.hairC, 8); path(p => { p.moveTo(-136, -6); p.bezierCurveTo(-150, -220, 150, -220, 136, -6); p.quadraticCurveTo(90, -70, 0, -72); p.quadraticCurveTo(-90, -70, -136, -6); }, c.hairC); path(p => { p.arc(-40, -110, 26, 0, 4); }, null, 5); path(p => { p.arc(44, -112, 26, 0, 4); }, null, 5); },
};
const HAIRBACK = {
  long(c) { path(p => { p.moveTo(-140, -20); p.bezierCurveTo(-190, 200, -120, 200, -100, 190); p.lineTo(100, 190); p.bezierCurveTo(120, 200, 190, 200, 140, -20); p.closePath(); }, c.hairC); },
  afro(c) { el(0, -20, 160, 146, c.hairC); },
};
const star8 = (x, y, r, col) => { poly(Array.from({ length: 16 }, (_, i) => [x + Math.cos(i * TAU / 16) * (i % 2 ? r * .5 : r), y + Math.sin(i * TAU / 16) * (i % 2 ? r * .5 : r)]), col, 4); };
const HAT = {
  turban(c) { path(p => { p.moveTo(-140, -20); p.bezierCurveTo(-190, -190, 190, -190, 140, -20); p.quadraticCurveTo(0, -72, -140, -20); }, c.hatC || '#f3ead6'); [[-120, -66, 90, -128], [-60, -52, 134, -80]].forEach(q => path(p => { p.moveTo(q[0], q[1]); p.quadraticCurveTo(0, q[1] - 60, q[2], q[3]); }, null, 6)); el(0, -92, 18, 22, c.gem || '#d8392f', 6); },
  bigturban(c) { el(0, -128, 178, 100, c.hatC || '#f6f1e4'); for (let i = -2; i < 3; i++) path(p => { p.moveTo(i * 54 - 20, -46); p.quadraticCurveTo(i * 80, -140, i * 40 + 10, -222); }, null, 5); path(p => { p.moveTo(-34, -210); p.quadraticCurveTo(0, -290, 34, -210); p.closePath(); }, c.hat2 || '#c0302c'); el(0, -128, 22, 28, c.gem || '#2fa36b', 6); path(p => { p.moveTo(0, -156); p.quadraticCurveTo(-26, -230, 20, -280); p.quadraticCurveTo(30, -210, 0, -156); }, '#fff', 6); },
  borik(c) { path(p => { p.moveTo(-118, -70); p.quadraticCurveTo(-90, -240, 0, -262); p.quadraticCurveTo(90, -240, 118, -70); p.closePath(); }, c.hatC || '#2d5fa8'); clipShade(p => { p.moveTo(-118, -70); p.quadraticCurveTo(-90, -240, 0, -262); p.quadraticCurveTo(90, -240, 118, -70); p.closePath(); }, .16, 20); path(p => { p.moveTo(0, -250); p.lineTo(0, -90); }, null, 6, c.hat2 || '#e8b83a'); rr(-146, -104, 292, 66, 33, c.fur || '#6b4226'); for (let i = -4; i < 5; i++) ln([[i * 30, -86], [i * 30 + 6, -62]], 5, 'rgba(0,0,0,.3)'); el(0, -266, 16, 16, c.hat2 || '#e8b83a', 6); },
  tymak(c) { rr(-160, -60, 62, 170, 28, c.fur || '#c98b45'); rr(98, -60, 62, 170, 28, c.fur || '#c98b45'); path(p => { p.moveTo(-140, -50); p.bezierCurveTo(-150, -210, 150, -210, 140, -50); p.closePath(); }, c.hatC || '#7a2f2a'); rr(-146, -96, 292, 58, 28, c.fur || '#c98b45'); },
  dutch(c) { path(p => { p.moveTo(-92, -70); p.lineTo(-76, -238); p.lineTo(76, -238); p.lineTo(92, -70); p.closePath(); }, c.hatC || '#262330'); rr(-92, -112, 184, 34, 4, c.hat2 || '#8a6b3a', 7); rr(-22, -118, 44, 46, 6, '#e8b83a', 7); el(0, -66, 190, 26, c.hatC || '#262330'); },
  cap(c) { path(p => { p.moveTo(-138, -40); p.bezierCurveTo(-170, -190, 170, -190, 138, -40); p.quadraticCurveTo(0, -84, -138, -40); }, c.hatC || '#f4efe2'); },
  chef(c) { [[-70, -170], [0, -196], [70, -170]].forEach(q => el(q[0], q[1], 62, 58, '#fff')); rr(-104, -150, 208, 92, 10, '#fff'); path(p => { p.rect(-98, -160, 196, 60); }, '#fff', 0); },
  tricorn(c) { path(p => { p.moveTo(-190, -80); p.quadraticCurveTo(-60, -220, 0, -186); p.quadraticCurveTo(60, -220, 190, -80); p.quadraticCurveTo(0, -30, -190, -80); }, c.hatC || '#2a2c3f'); path(p => { p.moveTo(-176, -84); p.quadraticCurveTo(0, -40, 176, -84); }, null, 8, '#e8b83a'); },
  crown(c) { poly([[-112, -60], [-132, -178], [-66, -122], [0, -204], [66, -122], [132, -178], [112, -60]], c.hatC || '#f2bd32'); [-66, 0, 66].forEach(x => el(x, -86, 13, 13, c.gem || '#d8392f', 5)); },
  bobcrown(c) { path(p => { p.moveTo(-104, -66); p.lineTo(-78, -230); p.quadraticCurveTo(0, -270, 78, -230); p.lineTo(104, -66); p.closePath(); }, c.hatC || '#e9b43a'); [-1, 0, 1].forEach(i => star8(i * 58, -110, 22, '#2d62b3')); path(p => { p.moveTo(-92, -160); p.lineTo(92, -160); }, null, 6); },
  feather(c) { const cs = ['#1e9e74', '#35c08a', '#1e9e74']; for (let i = 0; i < 11; i++) { const a = Math.PI * (1.06 + i * .088); at(Math.cos(a) * 96, Math.sin(a) * 84 - 26, 1, a + Math.PI / 2, () => { path(p => { p.moveTo(-18, 0); p.quadraticCurveTo(-30, -130, 0, -178); p.quadraticCurveTo(30, -130, 18, 0); p.closePath(); }, cs[i % 3], 7); el(0, -138, 11, 18, '#e3423a', 4); }); } path(p => { p.moveTo(-134, -34); p.bezierCurveTo(-130, -128, 130, -128, 134, -34); p.quadraticCurveTo(0, -84, -134, -34); }, '#f2bd32'); [-70, 0, 70].forEach(x => el(x, -80 + Math.abs(x) * .13, 12, 12, '#2aa6a0', 5)); },
  llautu(c) { rr(-138, -86, 276, 38, 12, c.hatC || '#c5362e'); for (let i = -4; i < 5; i++) poly([[i * 29 - 12, -80], [i * 29 + 2, -54], [i * 29 + 14, -80]], '#f2bd32', 0); if (c.big) { [-22, 22].forEach((x, i) => at(x, -86, 1, i ? .25 : -.25, () => path(p => { p.moveTo(-14, 0); p.quadraticCurveTo(-26, -90, 0, -130); p.quadraticCurveTo(26, -90, 14, 0); p.closePath(); }, i ? '#fff' : '#26262e', 7))); rr(-46, -54, 92, 34, 6, '#c5362e', 6); el(-146, 30, 24, 28, '#f2bd32', 7); el(146, 30, 24, 28, '#f2bd32', 7); } },
  gat(c) { path(p => { p.moveTo(-72, -80); p.lineTo(-62, -210); p.lineTo(62, -210); p.lineTo(72, -80); p.closePath(); }, '#26232e'); el(0, -76, 206, 30, '#322e3c'); ln([[-100, -60], [-84, 116]], 5); ln([[100, -60], [84, 116]], 5); },
  khelm(c) { path(p => { p.moveTo(-136, -26); p.bezierCurveTo(-140, -170, -60, -200, 0, -206); p.bezierCurveTo(60, -200, 140, -170, 136, -26); p.quadraticCurveTo(0, -70, -136, -26); }, c.hatC || '#3a4256'); ln([[0, -206], [0, -270]], 10); path(p => { p.moveTo(-34, -262); p.quadraticCurveTo(0, -330, 34, -262); p.quadraticCurveTo(0, -240, -34, -262); }, '#c5362e', 7); rr(-150, -40, 40, 130, 14, c.hatC || '#3a4256'); rr(110, -40, 40, 130, 14, c.hatC || '#3a4256'); star8(0, -110, 30, '#f2bd32'); },
  jhelm(c) { path(p => { p.moveTo(-138, -30); p.bezierCurveTo(-140, -190, 140, -190, 138, -30); p.quadraticCurveTo(0, -70, -138, -30); }, '#4a2430'); poly([[-140, -36], [-184, 40], [-128, 40], [-112, -26]], '#4a2430'); poly([[140, -36], [184, 40], [128, 40], [112, -26]], '#4a2430'); path(p => { p.moveTo(-14, -96); p.quadraticCurveTo(-110, -130, -110, -240); p.quadraticCurveTo(-60, -150, 0, -140); p.quadraticCurveTo(60, -150, 110, -240); p.quadraticCurveTo(110, -130, 14, -96); p.closePath(); }, '#f2bd32'); },
  morion(c) { path(p => { p.moveTo(-124, -60); p.bezierCurveTo(-120, -220, 120, -220, 124, -60); p.closePath(); }, '#b9c2cc'); path(p => { p.moveTo(-70, -166); p.quadraticCurveTo(0, -260, 70, -166); p.quadraticCurveTo(0, -196, -70, -166); }, '#98a3b0'); path(p => { p.moveTo(-196, -92); p.quadraticCurveTo(0, -10, 196, -92); p.quadraticCurveTo(100, -72, 0, -72); p.quadraticCurveTo(-100, -72, -196, -92); }, '#dbe2e8'); },
  spike(c) { path(p => { p.moveTo(-132, -34); p.bezierCurveTo(-130, -160, -50, -190, 0, -256); p.bezierCurveTo(50, -190, 130, -160, 132, -34); p.quadraticCurveTo(0, -76, -132, -34); }, c.hatC || '#9aa5b0'); path(p => { p.moveTo(-126, -60); p.quadraticCurveTo(0, -100, 126, -60); }, null, 8, '#e8b83a'); },
  janissary(c) { path(p => { p.moveTo(-104, -50); p.lineTo(-96, -240); p.quadraticCurveTo(40, -300, 100, -200); p.lineTo(104, -50); p.closePath(); }, '#f6f1e4'); rr(-110, -100, 220, 50, 8, '#e8b83a'); },
  kufi(c) { path(p => { p.moveTo(-120, -54); p.lineTo(-106, -164); p.quadraticCurveTo(0, -196, 106, -164); p.lineTo(120, -54); p.quadraticCurveTo(0, -92, -120, -54); }, c.hatC || '#e8b83a'); for (let i = -3; i < 4; i++) poly([[i * 32, -130], [i * 32 + 12, -112], [i * 32, -94], [i * 32 - 12, -112]], c.hat2 || '#2b6a4b', 4); },
  mitra(c) { path(p => { p.moveTo(-112, -56); p.lineTo(-88, -190); p.quadraticCurveTo(0, -300, 88, -190); p.lineTo(112, -56); p.quadraticCurveTo(0, -90, -112, -56); }, c.hatC || '#e8dcc0'); path(p => { p.moveTo(-104, -110); p.lineTo(104, -110); }, null, 8, c.hat2 || '#2d62b3'); },
  hard(c) { path(p => { p.moveTo(-134, -50); p.bezierCurveTo(-130, -200, 130, -200, 134, -50); p.closePath(); }, '#f5b921'); rr(-20, -172, 40, 116, 16, '#ffd45a', 6); rr(-160, -70, 320, 32, 16, '#f5b921'); },
  safari(c) { path(p => { p.moveTo(-100, -70); p.bezierCurveTo(-100, -200, 100, -200, 100, -70); p.closePath(); }, '#c9a56a'); rr(-102, -100, 204, 28, 4, '#6b4226', 6); el(0, -66, 186, 26, '#c9a56a'); },
  hood(c) { path(p => { p.moveTo(-150, 90); p.bezierCurveTo(-200, -210, 200, -210, 150, 90); p.lineTo(116, 90); p.bezierCurveTo(140, -90, -140, -90, -116, 90); p.closePath(); }, c.hatC || '#5b4a3e'); },
  veil(c) { path(p => { p.moveTo(-138, 170); p.bezierCurveTo(-190, -210, 190, -210, 138, 170); p.lineTo(104, 150); p.bezierCurveTo(140, -100, -140, -100, -104, 150); p.closePath(); }, c.hatC || '#e06b9a'); el(0, -76, 13, 18, '#f2bd32', 5); },
};
const BEARD = {
  full(c) { path(p => { p.moveTo(-128, 26); p.quadraticCurveTo(-120, 156, 0, 168); p.quadraticCurveTo(120, 156, 128, 26); p.quadraticCurveTo(76, 62, 50, 58); p.quadraticCurveTo(0, 38, -50, 58); p.quadraticCurveTo(-76, 62, -128, 26); }, c.beardC || c.hairC); },
  long(c) { path(p => { p.moveTo(-122, 30); p.quadraticCurveTo(-90, 200, 0, 268); p.quadraticCurveTo(90, 200, 122, 30); p.quadraticCurveTo(70, 62, 48, 58); p.quadraticCurveTo(0, 38, -48, 58); p.quadraticCurveTo(-70, 62, -122, 30); }, c.beardC || c.hairC); },
  curl(c) { path(p => { p.moveTo(-126, 26); p.lineTo(-92, 214); p.lineTo(92, 214); p.lineTo(126, 26); p.quadraticCurveTo(76, 62, 50, 58); p.quadraticCurveTo(0, 38, -50, 58); p.quadraticCurveTo(-76, 62, -126, 26); }, c.beardC || c.hairC); for (let j = 0; j < 3; j++) for (let i = -2; i < 3; i++) path(p => { p.arc(i * 36, 126 + j * 30, 11, 0, 4.4); }, null, 4, 'rgba(255,255,255,.28)'); },
  must(c) { path(p => { p.moveTo(0, 54); p.quadraticCurveTo(-44, 40, -84, 74); p.quadraticCurveTo(-36, 82, 0, 66); p.quadraticCurveTo(36, 82, 84, 74); p.quadraticCurveTo(44, 40, 0, 54); }, c.beardC || c.hairC, 6); },
  goat(c) { BEARD.must(c); path(p => { p.moveTo(-26, 100); p.quadraticCurveTo(0, 210, 26, 100); p.closePath(); }, c.beardC || c.hairC, 7); },
};
// ───────── позы рук: [левая(x,y), правая(x,y)] относительно плеч
const POSE = {
  down: [[-34, 150], [34, 150]], up: [[-90, -130], [90, -130]], cheer: [[-100, -170], [100, -170]], point: [[-34, 150], [170, -40]], pointup: [[-34, 150], [80, -190]],
  hold: [[-10, 110], [70, 90]], give: [[-30, 150], [150, 50]], hips: [[-74, 100], [74, 100]], think: [[-10, 110], [-24, -28]], shrug: [[-130, 20], [130, 20]],
  pray: [[60, 40], [-60, 40]], head: [[-60, -120], [60, -120]], lift: [[-60, -240], [60, -240]], cross: [[90, 60], [-90, 60]], wave: [[-34, 150], [120, -150]], bow: [[20, 130], [-20, 130]], work: [[120, 90], [150, 60]],
};
export const ITEMS = {};
export function actor(c, o, t) {
  const kid = c.kid ?? 0, emo = o.emo || 'ok', seed = o.seed || 1;
  const leg = kid ? 70 : 120, bh = kid ? 150 : 214, bw = (kid ? 78 : 104) * (c.fat || 1), hs = kid ? .92 : 1;
  const an = o.anim || '', br = Math.sin(t * 2.6 + seed) * 4;
  let dy = 0, rot = 0;
  if (an === 'walk' || an === 'run') { const f = an === 'run' ? 15 : 9; dy = -Math.abs(Math.sin(t * f + seed)) * 18; rot = Math.sin(t * f + seed) * .035 + (an === 'run' ? .07 : 0); }
  if (an === 'jump') dy = -Math.abs(Math.sin(t * 7 + seed)) * 46;
  if (an === 'shake') rot = Math.sin(t * 40 + seed) * .02;
  if (an === 'laugh') { dy = -Math.abs(Math.sin(t * 16 + seed)) * 10; rot = -.06; }
  if (an === 'nod') rot = Math.sin(t * 5) * .04;
  if (an === 'lie') { g.translate(0, -90); g.rotate(-Math.PI / 2); g.translate(0, 300); }
  else if (!o.noShadow) el(0, 4, bw * 1.5, 22, 'rgba(20,8,10,.28)', 0);
  if (o.flip) g.scale(-1, 1);
  g.translate(0, dy); g.rotate(rot);
  const w = an === 'walk' || an === 'run' ? Math.sin(t * (an === 'run' ? 15 : 9) + seed) * 30 : 0;
  const of = c.of || 'tunic', top = -leg - bh, sh = top + 40;
  const c1 = c.c1 || '#b5533c', c2 = c.c2 || '#e8b83a', skin = c.skin || '#e0a377';
  if (HAIRBACK[c.hair]) at(0, top - 104 * hs + br, hs, 0, () => HAIRBACK[c.hair](c));
  // плащ
  if (c.cape) path(p => { p.moveTo(-bw * .8, top + 20); p.quadraticCurveTo(-bw * 1.7, -leg, -bw * 1.45, -26); p.lineTo(bw * 1.45, -26); p.quadraticCurveTo(bw * 1.7, -leg, bw * .8, top + 20); p.closePath(); }, c.cape);
  // ноги
  const pants = c.pants || (of === 'bare' || of === 'tunic' ? skin : '#5b4636');
  if (of !== 'robe' && of !== 'dress') [-1, 1].forEach(s => { const x = s * bw * .42; rr(x - 23, -leg - 20, 46, leg + 8 + (s * w < 0 ? -Math.abs(w) * .6 : 0), 14, pants); path(p => { const fy = s * w < 0 ? -Math.abs(w) * .6 : 0; p.moveTo(x - 27, fy - 2); p.lineTo(x - 27, fy - 20); p.quadraticCurveTo(x, fy - 44, x + 30, fy - 20); p.quadraticCurveTo(x + 44, fy - 12, x + 42, fy - 2); p.closePath(); }, c.shoe || '#5a3524', 8); });
  // руки
  let ps = POSE[o.pose || 'down'] || POSE.down; const k = kid ? .72 : 1;
  const sway = Math.sin(t * 2.6 + seed) * 5, act = o.pose === 'wave' ? Math.sin(t * 12) * 34 : o.pose === 'work' ? Math.sin(t * 9) * 46 : o.pose === 'cheer' ? Math.sin(t * 13 + seed) * 24 : 0;
  const hand = i => { const s = i ? 1 : -1; return [s * bw * .82 + ps[i][0] * k * (i ? 1 : 1) + (o.pose === 'wave' && i ? act : 0), sh + ps[i][1] * k + sway + (o.pose === 'wave' && !i ? 0 : act)]; };
  const arm = i => {
    const s = i ? 1 : -1, x0 = s * bw * .72, y0 = sh, [hx, hy] = hand(i), mx = (x0 + hx) / 2 + s * 22, my = (y0 + hy) / 2 + 22;
    const sleeve = of === 'bare' || c.nosleeve ? skin : (c.sl || c1);
    const q = (w, col) => { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(mx, my, hx, hy); g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.stroke(); };
    q((c.wide ? 74 : 54) * k + 8, INK); q((c.wide ? 58 : 38) * k + 8, sleeve); el(hx, hy, 27 * k + 4, 27 * k + 4, skin, 8);
  };
  const itm = () => { if (o.item) { const [hx, hy] = hand(1); const it = Array.isArray(o.item) ? o.item : [o.item]; at(hx, hy, (it[1] || 1) * (kid ? .85 : 1), it[2] || 0, () => ITEMS[it[0]]?.(t, it[3])); } };
  const behind = ['think', 'pray', 'cross', 'hold', 'work', 'give', 'point'].includes(o.pose);
  if (!behind) { itm(); arm(0); arm(1); } else arm(0);
  // тело
  const bot = of === 'robe' || of === 'dress' ? -8 : of === 'bare' ? -leg - 4 : -leg + (c.len ?? 26);
  const wb = of === 'dress' ? bw * 1.75 : of === 'robe' ? bw * 1.22 : bw * 1.08;
  const body = p => { p.moveTo(-bw * .74, top + 26); p.quadraticCurveTo(-bw * .7, top - 6, -bw * .3, top - 8); p.lineTo(bw * .3, top - 8); p.quadraticCurveTo(bw * .7, top - 6, bw * .74, top + 26); p.quadraticCurveTo(bw * .95, -leg - 40, wb, bot); p.quadraticCurveTo(0, bot + 18, -wb, bot); p.quadraticCurveTo(-bw * .95, -leg - 40, -bw * .74, top + 26); };
  path(body, of === 'bare' ? skin : c1);
  g.save(); g.beginPath(); body(g); g.clip();
  const H = bot - top, by = top + bh * .66;
  if (of === 'bare') { path(p => { p.rect(-bw * 1.4, -leg - 62, bw * 2.8, 90); }, c1, 8); if (c.sash) { ln([[-bw, top], [bw, by + 20]], 46, INK); ln([[-bw, top], [bw, by + 20]], 32, c.sash); } }
  if (of === 'robe' || of === 'dress' || of === 'tunic') { path(p => { p.rect(-wb * 1.2, bot - 34, wb * 2.4, 60); }, c2, 7); }
  if (c.open) { path(p => { p.moveTo(-34, top - 20); p.lineTo(-22, bot + 30); p.lineTo(22, bot + 30); p.lineTo(34, top - 20); }, c.open, 7); ln([[-40, top - 20], [-28, bot + 30]], 13, c2); ln([[40, top - 20], [28, bot + 30]], 13, c2); }
  if (c.vneck) { path(p => { p.moveTo(-56, top - 20); p.lineTo(16, by); p.lineTo(70, top - 20); p.closePath(); }, c.vneck, 7); ln([[-62, top - 20], [16, by]], 16, c2); ln([[72, top - 20], [6, by - 20]], 16, c2); }
  if (c.pat === 'zig') for (let j = 0; j < 2; j++) ln(Array.from({ length: 15 }, (_, i) => [-196 + i * 28, top + H * (.36 + j * .42) + (i % 2 ? 22 : 0)]), 10, c2);
  if (c.pat === 'dots') for (let i = 0; i < 30; i++) el(-150 + (i % 6) * 58 + (Math.floor(i / 6) % 2) * 28, top + 40 + Math.floor(i / 6) * 66, 11, 11, c2, 0);
  if (c.pat === 'check') for (let i = 0; i < 12; i++) if ((i + Math.floor(i / 4)) % 2) rr(-bw * 1.1 + (i % 4) * bw * .55, top + H * .5 + Math.floor(i / 4) * 34, bw * .55, 34, 0, c2, 4);
  if (c.pat === 'stripe') for (let i = -3; i < 4; i++) ln([[i * 46, top - 20], [i * 58, bot + 30]], 13, c2);
  if (c.plate) { path(p => { p.moveTo(-bw * .9, top); p.lineTo(bw * .9, top); p.lineTo(bw * .8, by - 6); p.quadraticCurveTo(0, by + 26, -bw * .8, by - 6); p.closePath(); }, c.plate, 8); if (c.scale) for (let j = 0; j < 4; j++) for (let i = -4; i < 5; i++) path(p => { p.arc(i * 30 + (j % 2) * 15, top + 26 + j * 30, 15, 0, Math.PI); }, null, 4); else { ln([[0, top], [0, by + 14]], 6); el(-bw * .4, top + 50, 8, 8, '#fff8', 0); } }
  if (c.apron) rr(-bw * .62, top + 50, bw * 1.24, H, 14, c.apron, 7);
  if (c.lapel) { path(p => { p.moveTo(-30, top - 20); p.lineTo(-20, bot + 20); p.lineTo(20, bot + 20); p.lineTo(30, top - 20); }, '#fff', 7); for (let j = 0; j < 4; j++) el(-46, top + 50 + j * 42, 8, 8, c2, 4); }
  g.fillStyle = 'rgba(20,5,25,.13)'; g.fillRect(bw * .28, top - 50, 400, 900);
  g.restore(); path(body, null, 9);
  if (c.belt) rr(-bw * .97, by, bw * 1.94, 32, 10, c.belt, 8); if (c.belt && c.buckle !== 0) rr(-20, by - 5, 40, 42, 8, '#f2bd32', 7);
  if (c.fur && c.furCollar) rr(-bw * .84, top - 22, bw * 1.68, 50, 25, c.fur);
  if (c.ruff) { for (let i = -5; i < 6; i++) el(i * 19, top - 2, 17, 25, '#fff', 6); }
  if (c.collar) { path(p => { p.moveTo(-74, top - 14); p.lineTo(-104, top + 48); p.lineTo(-10, top + 26); p.lineTo(10, top + 26); p.lineTo(104, top + 48); p.lineTo(74, top - 14); p.closePath(); }, '#fff', 8); }
  if (c.neck) { for (let i = -3; i < 4; i++) el(i * 24, top + 26 - Math.abs(i) * 7 + 8, 13, 13, i % 2 ? '#2aa6a0' : c.neck, 5); }
  if (c.medal) el(0, top + 84, 30, 30, '#f2bd32', 8);
  if (c.beads) for (let i = -4; i < 5; i++) el(i * 17, top + 60 - i * i * 3.4, 8, 8, '#fff', 4);
  if (behind) { itm(); arm(1); }
  // голова
  const hd = o.anim === 'laugh' ? Math.sin(t * 16) * .06 : Math.sin(t * 1.9 + seed) * .025;
  at(0, top - 104 * hs + br, hs, hd, () => {
    el(-130, 22, 26, 32, skin, 8); el(130, 22, 26, 32, skin, 8);
    const head = p => { p.moveTo(-134, 0); p.bezierCurveTo(-138, -160, 138, -160, 134, 0); p.bezierCurveTo(132, 150, -132, 150, -134, 0); };
    path(head, emo === 'sick' ? '#a9b86f' : skin); clipShade(head, .1, 66);
    if (c.paint) { ln([[-116, 50], [-50, 58]], 14, c.paint); ln([[116, 50], [50, 58]], 14, c.paint); }
    BEARD[c.beard]?.(c); HAIR[c.hair || 'short']?.({ hairC: '#2f1c18', ...c });
    face(c, emo, t, o.talk, seed); if (c.beard === 'must') BEARD.must(c); HAT[c.hat]?.(c);
    if (c.glasses) { el(-50, 14, 38, 38, 'rgba(255,255,255,.18)', 8); el(50, 14, 38, 38, 'rgba(255,255,255,.18)', 8); ln([[-12, 10], [12, 10]], 8); }
    if (emo === 'angry' && !c.hat) path(p => { p.moveTo(84, -96); p.lineTo(112, -90); p.moveTo(100, -110); p.lineTo(96, -76); }, null, 7, '#d8392f');
  });
}
