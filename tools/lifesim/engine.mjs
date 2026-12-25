// Движок роликов «Ты родился в …»: сцены, интерфейс, субтитры, рендер в ffmpeg
import { createRequire } from 'module';
import { spawn, execFileSync } from 'child_process';
import fs from 'fs'; import path0 from 'path'; import os from 'os'; import { fileURLToPath } from 'url';
import { INK, TAU, clamp, lerp, eOut, eIO, back, rnd, use, G, at, fs as fst, poly, rr, el, ln, path, text, tw, actor } from './draw.mjs';
import { P } from './props.mjs';
const HERE = path0.dirname(fileURLToPath(import.meta.url));
const { createCanvas, GlobalFonts } = createRequire(import.meta.url)('@napi-rs/canvas');
for (const d of [os.homedir() + '/.local/share/fonts/vedit']) if (fs.existsSync(d + '/Rubik_900Black.ttf')) GlobalFonts.registerFromPath(d + '/Rubik_900Black.ttf', 'Rubik Black');
export const W = 1080, H = 1920, FPS = 30, GY = 1370;

// ───────── фоны
const SKY = { day: ['#6fc3e8', '#d8f0e6'], dusk: ['#e8734a', '#ffd58a'], dawn: ['#f2a07a', '#ffe9b8'], night: ['#1a2148', '#4a4f86'], storm: ['#4a5468', '#98a3ad'], sand: ['#f0b865', '#fbe5b0'], winter: ['#a9c4da', '#eef4f8'], jungle: ['#8fd0b8', '#e6f3cf'], fire: ['#5a1f2c', '#f0693a'], sea: ['#5fb6de', '#cdeef2'], violet: ['#6a4a8a', '#f2a6a0'] };
const GR = { sand: ['#e3b672', '#cf9c57'], grass: ['#8cbf5f', '#74a84b'], steppe: ['#c9b85c', '#b09d45'], snow: ['#f4f8fb', '#d3e0ea'], stone: ['#c9bda8', '#b3a690'], wood: ['#b07a4a', '#94623a'], water: ['#3f97bd', '#2f7fa6'], dirt: ['#b98757', '#a07146'], night: ['#4a5a4e', '#3a483f'], tile: ['#d9c7b0', '#bfa98d'], dark: ['#4a3b45', '#3a2d37'], deck: ['#a8723f', '#8a5a30'] };
function drawBg(b, w, h) {
  const g = G(), gy = b.gy || GY - 90;
  if (b.wall) {
    g.fillStyle = b.wall; g.fillRect(0, 0, w, h);
    if (b.pat === 'brick') for (let j = 0; j < 22; j++) for (let i = -1; i < 9; i++) rr(i * 160 + (j % 2) * 80, j * 70, 152, 62, 6, rnd(i * 7 + j) > .5 ? 'rgba(0,0,0,.05)' : 'rgba(255,255,255,.05)', 3, 'rgba(40,20,20,.16)');
    if (b.pat === 'inca') for (let j = 0; j < 12; j++) for (let i = -1; i < 7; i++) rr(i * 210 + (j % 2) * 90, j * 124, 204, 118, 22, rnd(i * 7 + j) > .5 ? 'rgba(0,0,0,.07)' : 'rgba(255,255,255,.08)', 6, 'rgba(40,20,20,.35)');
    if (b.pat === 'panel') for (let i = 0; i < 6; i++) { rr(i * 220 - 10, 260, 196, gy - 420, 10, 'rgba(255,255,255,.12)', 7, 'rgba(120,80,20,.4)'); rr(i * 220 - 10, gy - 140, 196, 110, 10, 'rgba(255,255,255,.12)', 7, 'rgba(120,80,20,.4)'); }
    if (b.pat === 'zig') [300, 640, 980].forEach(y => { ln(Array.from({ length: 32 }, (_, i) => [i * 42, y + (i % 2) * 40]), 12, b.pc || 'rgba(255,220,120,.55)'); });
    if (b.pat === 'arch') for (let i = 0; i < 4; i++) { const x = 60 + i * 320; path(p => { p.moveTo(x - 110, gy); p.lineTo(x - 110, 620); p.quadraticCurveTo(x - 110, 480, x, 400); p.quadraticCurveTo(x + 110, 480, x + 110, 620); p.lineTo(x + 110, gy); }, b.pc || '#ffdfa0', 12); }
    if (b.pat === 'lattice') { for (let i = -4; i < 14; i++) { ln([[i * 130, 180], [i * 130 + 420, gy - 160]], 9, 'rgba(120,60,30,.35)'); ln([[i * 130 + 420, 180], [i * 130, gy - 160]], 9, 'rgba(120,60,30,.35)'); } rr(-20, gy - 190, 1400, 40, 0, '#b8322c', 7); }
    if (b.pat === 'rays') for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; path(p => { p.moveTo(w / 2, 760); p.lineTo(w / 2 + Math.cos(a) * 1800, 760 + Math.sin(a) * 1800); p.lineTo(w / 2 + Math.cos(a + .12) * 1800, 760 + Math.sin(a + .12) * 1800); p.closePath(); }, 'rgba(255,255,255,.1)', 0); }
    if (b.window) { const [x, y, sk] = b.window; rr(x - 120, y - 170, 240, 340, 120, (SKY[sk] || SKY.day)[0], 16, INK); el(x + 40, y - 60, 34, 34, sk === 'night' ? '#fff6cf' : '#ffe27a', 0); ln([[x, y - 164], [x, y + 164]], 9); ln([[x - 114, y], [x + 114, y]], 9); }
  } else {
    const s = SKY[b.sky || 'day'], gr = g.createLinearGradient(0, 0, 0, gy); gr.addColorStop(0, s[0]); gr.addColorStop(1, s[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    if (b.sky === 'night') { for (let i = 0; i < 90; i++) el(rnd(i) * w, rnd(i + 50) * 900, 2 + rnd(i + 9) * 4, null, 'rgba(255,255,230,.8)', 0); if (b.sun !== 0) { el(w - 260, 420, 82, 82, '#fff3c4', 0); el(w - 224, 396, 70, 70, s[0], 0); } }
    else if (b.sun !== 0) { const sx = b.sx || w * .74, sy = b.sy || 470; el(sx, sy, 170, 170, 'rgba(255,255,220,.22)', 0); el(sx, sy, 106, 106, b.sky === 'storm' || b.sky === 'winter' ? '#f3f3ea' : '#ffe58a', 0); }
    const hill = (y, amp, c, k) => path(p => { p.moveTo(0, h); for (let x = 0; x <= w; x += 40) p.lineTo(x, y - Math.sin(x / 190 + k) * amp - Math.sin(x / 83 + k * 2) * amp * .35); p.lineTo(w, h); p.closePath(); }, c, 7, 'rgba(43,26,22,.55)');
    if (b.mount) for (let i = 0; i < 4; i++) { const x = i * 390 + 60, hh = 420 + rnd(i + (b.k || 0)) * 260; poly([[x - 330, gy], [x, gy - hh], [x + 340, gy]], b.mount, 8, 'rgba(43,26,22,.6)'); if (b.cap !== 0) poly([[x - hh * .19, gy - hh * .76], [x, gy - hh], [x + hh * .195, gy - hh * .76], [x + 40, gy - hh * .68], [x, gy - hh * .77], [x - 44, gy - hh * .68]], '#fff', 6, 'rgba(43,26,22,.5)'); }
    if (b.hill) { hill(gy - 150, 60, b.hill, 1); hill(gy - 60, 36, b.hill2 || b.hill, 3.2); }
  }
  (b.items || []).forEach(q => { const [n, x, y, sc, o] = q; at(x + (w - W) / 2, y, sc || 1, 0, () => P[n](1.3 + x, o || {})); });
  if (b.river) { rr(-20, gy - b.river, w + 40, b.river + 20, 0, '#3f97bd', 8); for (let i = 0; i < 14; i++) { const x = i * 100 + rnd(i) * 40, y = gy - 14 - rnd(i + 7) * (b.river - 30); path(p => { p.moveTo(x - 36, y); p.quadraticCurveTo(x - 18, y - 12, x, y); p.quadraticCurveTo(x + 18, y - 12, x + 36, y); }, null, 6, 'rgba(255,255,255,.45)'); } }
  (b.mid || []).forEach(q => { const [n, x, y, sc, o] = q; at(x + (w - W) / 2, y, sc || 1, 0, () => P[n](1.3 + x, o || {})); });
  const gc = GR[b.ground || 'dirt']; g.fillStyle = gc[0]; g.fillRect(0, gy, w, h); ln([[0, gy], [w, gy]], 9);
  if (b.ground === 'wood' || b.ground === 'deck') for (let i = 0; i < 9; i++) ln([[0, gy + 40 + i * i * 9 + i * 34], [w, gy + 40 + i * i * 9 + i * 34]], 6, gc[1]);
  else if (b.ground === 'tile') { for (let i = -8; i < 18; i++) ln([[w / 2 + (i - 5) * 110, gy], [w / 2 + (i - 5) * 330, h]], 6, gc[1]); for (let i = 1; i < 7; i++) ln([[0, gy + i * i * 17], [w, gy + i * i * 17]], 6, gc[1]); }
  else if (b.ground === 'water') { for (let i = 0; i < 40; i++) { const x = rnd(i) * w, y = gy + 24 + rnd(i + 70) * (h - gy); path(p => { p.moveTo(x - 50, y); p.quadraticCurveTo(x - 25, y - 14, x, y); p.quadraticCurveTo(x + 25, y - 14, x + 50, y); }, null, 7, 'rgba(255,255,255,.4)'); } }
  else for (let i = 0; i < 46; i++) { const x = rnd(i + 3) * w, y = gy + 24 + rnd(i + 31) * (h - gy); if (b.ground === 'grass' || b.ground === 'steppe') ln([[x - 9, y - 20], [x, y], [x + 11, y - 24]], 6, gc[1]); else el(x, y, 10 + rnd(i) * 22, 6 + rnd(i) * 5, gc[1], 0); }
  (b.front || []).forEach(q => { const [n, x, y, sc, o] = q; at(x + (w - W) / 2, y, sc || 1, 0, () => P[n](1.3 + x, o || {})); });
}
const bgCache = new Map();
function bgImg(b) { if (!bgCache.has(b)) { const c = createCanvas(1300, 2080), old = G(); use(c.getContext('2d')); drawBg(b, 1300, 2080); use(old); if (bgCache.size > 3) bgCache.delete(bgCache.keys().next().value); bgCache.set(b, c); } return bgCache.get(b); }
function fx(b, t) { // живые слои поверх фона
  if (!b.wall && b.clouds !== 0 && b.sky !== 'night') for (let i = 0; i < 3; i++) { const x = ((rnd(i + 2) * 1500 + t * (14 + i * 8)) % 1600) - 260, y = 300 + i * 120, c = b.sky === 'storm' ? 'rgba(70,78,95,.85)' : 'rgba(255,255,255,.82)'; [[0, 0, 80, 44], [70, 10, 70, 36], [-70, 12, 66, 32], [20, -26, 58, 40]].forEach(q => el(x + q[0], y + q[1], q[2], q[3], c, 0)); }
  if (b.fx === 'snow') for (let i = 0; i < 70; i++) el((rnd(i) * 1200 + Math.sin(t + i) * 40 - t * 120 * (1 + rnd(i + 5)) % 1200 + 2400) % 1200 - 60, (rnd(i + 90) * 1920 + t * (300 + 260 * rnd(i + 7))) % 1920, 4 + rnd(i + 3) * 8, null, 'rgba(255,255,255,.9)', 0);
  if (b.fx === 'rain') for (let i = 0; i < 60; i++) { const x = rnd(i) * 1200, y = (rnd(i + 90) * 1920 + t * 1900) % 1920; ln([[x, y], [x - 14, y + 60]], 5, 'rgba(220,235,255,.55)'); }
  if (b.fx === 'embers') for (let i = 0; i < 40; i++) el((rnd(i) * 1100 + Math.sin(t * 2 + i) * 40), 1920 - (rnd(i + 90) * 1920 + t * (160 + 260 * rnd(i + 7))) % 1920, 4 + rnd(i) * 6, null, i % 2 ? '#ffb84a' : '#ff7a3a', 0);
  if (b.fx === 'petals') for (let i = 0; i < 26; i++) at((rnd(i) * 1300 - t * 60 + 5200) % 1300 - 80, (rnd(i + 90) * 1920 + t * (90 + 80 * rnd(i + 7))) % 1920, 1, t * 2 + i, () => el(0, 0, 13, 7, '#f7a8bd', 0));
  if (b.fx === 'dust' || b.wall) for (let i = 0; i < 24; i++) el((rnd(i) * 1100 + Math.sin(t * .6 + i) * 60), (rnd(i + 90) * 1700 - t * 22 * (1 + rnd(i)) + 5100) % 1700, 3 + rnd(i) * 4, null, 'rgba(255,245,210,.42)', 0);
}
const vignette = (() => { const c = createCanvas(W, H), x = c.getContext('2d'), g = x.createRadialGradient(W / 2, H * .46, 620, W / 2, H * .5, 1230); g.addColorStop(0, 'rgba(20,5,20,0)'); g.addColorStop(1, 'rgba(20,5,20,.42)'); x.fillStyle = g; x.fillRect(0, 0, W, H); return c; })();

// ───────── элементы кадра
const val = (v, f) => { if (typeof v !== 'string' || !v.includes('|')) return v; let r = v; v.split('|').forEach((p, i) => { if (!i) { r = p; return; } const [k, x] = p.split(':'); if (f >= +k) r = x; }); return r; };
export function wrap(s, size, max) { const out = ['']; for (const w of s.split(' ')) { const c = (out[out.length - 1] + ' ' + w).trim(); if (tw(c, size) > max && out[out.length - 1]) out.push(w); else out[out.length - 1] = c; } return out; }
function drawEl(e, t, dur, T, cast) {
  const f = t / dur, a = (e.at || 0) * dur, lt = t - a; if (lt < 0 || (e.out && f > e.out)) return;
  const g = G(), kind = e.c ? 'c' : e.p ? 'p' : 'w'; let x = e.x ?? 540, y = e.y ?? (kind === 'c' ? GY : 760), s = e.s ?? 1, r = e.r || 0;
  if (e.to) { const k = e.lin ? clamp(lt / (dur - a)) : eIO(lt / (e.td || dur - a)); x = lerp(x, e.to[0], k); y = lerp(y, e.to[1] ?? y, k); if (e.to[2]) s = lerp(s, e.to[2], k); }
  const inn = e.in || (e.at ? 'pop' : kind === 'w' ? 'pop' : ''); let k = 1, al = 1;
  if (inn === 'pop') k = Math.max(.01, back(lt / .3)); else if (inn === 'l') x -= (1 - eOut(lt / .45)) * 900; else if (inn === 'r') x += (1 - eOut(lt / .45)) * 900; else if (inn === 'up') y += (1 - back(lt / .45)) * 700; else if (inn === 'drop') y -= (1 - eOut(lt / .3)) * 1300; else if (inn === 'fade') al = clamp(lt / .4); else if (inn === 'stamp') { k = lerp(2.6, 1, eOut(lt / .16)); al = clamp(lt / .08); }
  const an = e.anim; if (an === 'float') y += Math.sin(T * 2.4 + x) * 14; if (an === 'spin') r += T * (e.v || 1.5); if (an === 'wob') r += Math.sin(T * 5) * .08; if (an === 'shake' && kind !== 'c') x += Math.sin(T * 55) * 7; if (an === 'beat') s *= 1 + Math.sin(T * 7) * .06;
  if (e.c) s *= 1.35;
  g.save(); if (e.clip) { g.beginPath(); g.rect(-400, -400, W + 800, e.clip + 400); g.clip(); } g.globalAlpha = al; g.translate(x, y); if (r) g.rotate(r); g.scale(s * k * (e.fx ? -1 : 1), s * k);
  if (e.c) actor(typeof e.c === 'string' ? cast[e.c] : e.c, { ...e, flip: e.flip ?? (!e.to && (e.x ?? 540) > 600), emo: val(e.emo, f), pose: val(e.pose, f), anim: val(e.anim, f), item: typeof e.item === 'string' ? (val(e.item, f) || null) : e.item, talk: e.talk && f < .9, seed: (e.x || 540) / 97 }, T);
  else if (e.p) P[e.p](e.still ? 0 : T, { ...(e.o || {}), lt, dur: dur - a });
  else if (e.tag) { const z = e.z || 62, w = tw(e.tag, z) + z * 1.1; rr(-w / 2, -z * .86, w, z * 1.72, z * .5, e.col || '#2b8a57', 9); text(e.tag, 0, 3, z, e.fg || '#fff', { lw: z * .13 }); }
  else if (e.big) { const L = e.big.split('\n'), z = e.z || 130; L.forEach((l, i) => text(l, 0, (i - (L.length - 1) / 2) * z * 1.06, z, e.col || '#ffd43a', { lw: z * .26 })); }
  else if (e.num) { const [n0, n1, suf = '', pre = ''] = e.num, v = Math.round(lerp(n0, n1, eOut(lt / Math.min(1.5, (dur - a) * .75)))); text(pre + v.toLocaleString('ru-RU').replace(/\u00a0/g, ' ') + suf, 0, 0, e.z || 130, e.col || '#ffd43a', { lw: (e.z || 130) * .26 }); }
  else if (e.bub) { const z = e.z || 54, L = wrap(e.bub, z, e.w || 520), w = Math.max(...L.map(l => tw(l, z))) + 80, h = L.length * z * 1.14 + 56, d = e.tail ?? -1; path(p => { p.roundRect(-w / 2, -h, w, h, 40); }, '#fff', 10); path(p => { p.moveTo(d * w * .2 - 26, -5); p.lineTo(d * w * .2 + d * 34, 58); p.lineTo(d * w * .2 + 26, -5); }, '#fff', 9); g.fillStyle = '#fff'; g.fillRect(d * w * .2 - 30, -22, 60, 18); L.forEach((l, i) => text(l, 0, -h + 28 + z * .58 + i * z * 1.14, z, e.col || INK, { lw: 0 })); }
  else if (e.think) { [[-110, 150, 15], [-84, 112, 24]].forEach(q => el(q[0] * (e.fl ? -1 : 1), q[1], q[2], q[2], '#fff', 8)); const w = Math.max(120, tw(e.think, e.z || 76) / 2 + 40); [[-w * .7, 12], [w * .7, 12], [0, -44], [-w * .36, 46], [w * .36, 46], [-w * .4, -34], [w * .4, -34]].forEach(q => el(q[0], q[1], 74, 60, '#fff', 9)); el(0, 0, w, 74, '#fff', 0); text(e.think, 0, 2, e.z || 76, '#2f7fd0', { lw: 0 }); }
  g.restore();
}
// ───────── интерфейс
function hud(st, t, T, th) {
  const [v0, b0, v1, b1, tc] = st, k = eOut((t - tc) / .7), v = lerp(v0, v1, k), b = t > tc + .15 ? b1 : b0, fl = clamp(1 - Math.abs(t - tc - .3) / .35) * (b0 !== b1 || v0 !== v1 ? 1 : 0);
  at(W / 2, 128, 1 + fl * .035, 0, () => {
    rr(-498, -66, 996, 132, 26, th.ui, 10); rr(-498, -66, 996, 132, 26, null, 4, 'rgba(255,255,255,.18)');
    text(th.label, -466, -22, 36, '#fff', { align: 'left', lw: 8 });
    rr(-466, 10, 470, 32, 16, 'rgba(0,0,0,.45)', 6); const w = Math.max(30, 470 * v / 100); rr(-466, 10, w, 32, 16, v1 < v0 && fl ? '#ff4a3a' : th.bar, 0); rr(-460, 14, w - 14, 9, 5, 'rgba(255,255,255,.45)', 0);
    let z = 56; while (tw(b, z) > 420) z -= 2; text(b, 252, 2, z * (1 + fl * .12), fl && v1 < v0 ? '#ff8a7a' : '#ffd43a', { lw: 12 });
  });
}
function ageBadge(s, t) { const k = back(t / .35), [a, b] = s.split('|'), z = 54, w = Math.max(tw(a, z), b ? tw(b, 34) : 0) + 80; at(W / 2, 272, Math.max(.01, k), 0, () => { rr(-w / 2, -48, w, b ? 126 : 92, 30, '#5a3524', 9); text(a, 0, 0, z, '#fff', { lw: 9 }); if (b) text(b, 0, 50, 34, '#ffd43a', { lw: 7 }); }); }
function factCard(s, t, dur, hasAge) { const o = t - .55; if (o < 0) return; const L = wrap('★ ' + s, 38, 850), h = L.length * 47 + 40, y = (hasAge === 2 ? 384 : hasAge ? 350 : 226), k = eOut(o / .35); at(W / 2 + (1 - k) * 1100, y, 1, 0, () => { rr(-462, 0, 924, h, 20, '#fff3cf', 8); L.forEach((l, i) => text(l, 0, 44 + i * 47, 38, '#5a2f1c', { lw: 0 })); }); }
function captions(sh, t) {
  const c = sh.chunks.find(c => t >= c.s && t < c.e); if (!c) return; const z = 92, words = c.w, gap = z * .3; let L = [[]], w = 0; for (const q of words) { const ww = tw(q.t, z); if (w + ww > 960 && L[L.length - 1].length) { L.push([]); w = 0; } L[L.length - 1].push({ ...q, ww }); w += ww + gap; }
  const k = .82 + .18 * back((t - c.s) / .16);
  at(W / 2, 1492, k, 0, () => L.forEach((l, j) => { const tot = l.reduce((a, q) => a + q.ww, 0) + gap * (l.length - 1); let z2 = Math.min(1, 1000 / tot), x = -tot / 2; at(0, j * 104, z2, 0, () => l.forEach(q => { const on = t >= q.s; text(q.t, x + q.ww / 2, 0, z, q.hl ? '#ffd43a' : t >= q.s && t < q.e ? '#ffe98a' : '#fff', { lw: 24 }); x += q.ww + gap; })); }));
}
// ───────── колесо
const WC = ['#d8433a', '#2f8fae', '#e8b83a', '#5a9a4e', '#8a5a9a', '#e0803a', '#3f62b0', '#c5527a', '#2aa38a', '#a5673c'];
function wheel(sh, t, dur, T, story) {
  const N = story.wheel, n = N.length, idx = N.indexOf(story.sector), t1 = Math.min(dur * .72, 3.3), k = 1 - Math.pow(1 - clamp(t / t1), 3.2), end = TAU * 5 - (idx + .5) / n * TAU - Math.PI / 2 + .06, rot = k * end;
  at(540, 830, 1 + eIO((t - t1) / .5) * .1, 0, () => {
    el(0, 14, 470, 470, 'rgba(20,5,20,.35)', 0); el(0, 0, 468, 468, story.th.ui, 14); at(0, 0, 1, rot, () => {
      for (let i = 0; i < n; i++) { const a0 = i / n * TAU, a1 = (i + 1) / n * TAU; const win = i === idx && t > t1; path(p => { p.moveTo(0, 0); p.arc(0, 0, 424, a0, a1); p.closePath(); }, win && Math.sin(T * 14) > 0 ? '#fff3a8' : WC[i % WC.length], 9); at(0, 0, 1, (a0 + a1) / 2, () => { let z = 50; while (tw(N[i], z) > 262) z -= 2; text(N[i], 268, 0, z, '#fff', { lw: 11 }); }); }
    });
    for (let i = 0; i < 20; i++) { const a = i / 20 * TAU; el(Math.cos(a) * 446, Math.sin(a) * 446, 11, 11, (Math.floor(T * 7) + i) % 2 ? '#fff3a8' : '#f2bd32', 4); }
    el(0, 0, 88, 88, '#f2bd32', 12); at(0, 0, .85, T * .6, () => P.star(0)); const tick = t < t1 ? Math.abs(Math.sin(rot * n / 2)) * .3 : 0; at(0, -478, 1, -tick, () => poly([[-44, -46], [44, -46], [0, 66]], '#fff', 11));
  });
  text('ГДЕ ТЫ РОДИШЬСЯ?', 540, 246, 84, '#fff', { lw: 22 });
  if (t > t1) at(540, 1330 - 0, Math.max(.01, back((t - t1) / .3)), -.03, () => { let z = 84; const w0 = tw(story.place, z) + 90; const s = Math.min(1, 1000 / w0); at(0, 0, s, 0, () => { rr(-w0 / 2, -72, w0, 144, 30, '#d0322c', 11); text(story.place, 0, 4, z, '#fff', { lw: 16 }); }); });
}
function roles(sh, t, dur, T, cast) { // три карточки, выбирается одна
  const R = sh.roles, t1 = dur * .5; text('КЕМ?', 540, 246, 96, '#fff', { lw: 22 });
  const win = R.length - 1; const cur = t < t1 ? Math.floor(Math.pow(t / t1, .6) * 9) % R.length : win;
  R.forEach((r, i) => { const x = 210 + i * 330, on = i === cur, gone = t > t1 && i !== win; const k = eIO((t - t1) / .4), xx = i === win ? lerp(x, 540, k) : x + (i - 2) * 0, s = (i === win ? lerp(.94, 1.75, k) : .94 * (1 - k * .999)) * back(clamp((t + .1 - i * .06) / .3)); if (s < .02) return;
    at(xx, 860, s, i === win ? Math.sin(T * 2) * .015 * k : 0, () => { rr(-152, -290, 304, 570, 30, on ? '#fff3cf' : '#d9c3a0', 12); rr(-132, -270, 264, 430, 20, WC[(i * 3 + 1) % 10], 7); G().save(); G().beginPath(); G().roundRect(-132, -270, 264, 430, 20); G().clip(); at(0, (typeof r[1] === 'string' ? cast[r[1]] : r[1]).kid ? 170 : 260, .7, 0, () => actor(typeof r[1] === 'string' ? cast[r[1]] : r[1], { emo: gone ? 'sad' : r[2] || 'ok', pose: r[3], item: r[4], seed: i + 1, noShadow: 1 }, T)); G().restore(); rr(-132, -270, 264, 430, 20, null, 7); let z = 46; while (tw(r[0], z) > 270) z -= 2; text(r[0], 0, 218, z, INK, { lw: 0 }); if (on && t < t1) rr(-158, -296, 316, 582, 34, null, 14, '#ffd43a'); }); });
}
// ───────── разбор сценария
const wt = w => { let n = 0; for (const ch of w) n += /\d/.test(ch) ? 2.6 : /[а-яёa-z]/i.test(ch) ? 1 : 0; if (/[.,:;!?…]/.test(w.slice(-1))) n += /[.!?…]/.test(w.slice(-1)) ? 4 : 2; return n + 1; };
export function build(story, voiceDir) {
  let T = 0, hv = [story.hud0?.[0] ?? 10, story.hud0?.[1] ?? '—']; const shots = [], cues = [];
  story.shots.forEach((s0, i) => {
    const s = { ...s0, i }, ws = s.say.replace(/ —/g, '\u00a0—').split(/ +/).map(w => ({ hl: /\*/.test(w), t: w.replace(/\*/g, '').toUpperCase() })), tot = ws.reduce((a, w) => a + wt(w.t), 0);
    let dur = Math.max(s.min || 1.7, tot / (story.cps || 15.6) + .35 + (s.pad || 0)), vf = voiceDir && ['mp3', 'wav'].map(x => `${voiceDir}/${String(i + 1).padStart(2, '0')}.${x}`).find(f => fs.existsSync(f));
    if (vf) { const d = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vf]); dur = Math.max(s.min || 0, d + .3 + (s.pad || 0)); s.voice = vf; }
    dur = Math.round(dur * FPS) / FPS; let t = .08; const sp = (dur - .3 - (s.pad || 0)) / tot; ws.forEach(w => { w.s = t; t += wt(w.t) * sp; w.e = t; });
    const wf = vf && vf.replace(/\.\w+$/, '.words.json'); if (wf && fs.existsSync(wf)) { const st = JSON.parse(fs.readFileSync(wf)); if (st.length === ws.length) ws.forEach((w, j) => { w.s = st[j] + .08; w.e = j + 1 < st.length ? st[j + 1] + .08 : dur; }); else console.warn('слова не совпали', i + 1); }
    s.chunks = []; let c = []; const flush = () => { if (c.length) s.chunks.push({ s: c[0].s, e: 0, w: c }); c = []; };
    ws.forEach(w => { const len = c.reduce((a, q) => a + q.t.length + 1, 0) + w.t.length; if (c.length && (len > 15 || c.length > 2)) flush(); c.push(w); if (/[.!?:,]$/.test(w.t)) flush(); }); flush(); s.chunks.forEach((q, j) => q.e = s.chunks[j + 1]?.s ?? dur);
    s.T0 = T; s.dur = dur; const nv = s.hud ? [s.hud[0], s.hud[1]] : hv, hc = dur * (s.hud?.[2] ?? .55); s.hs = [...hv, ...nv, hc]; if (s.hud) { cues.push([nv[0] >= hv[0] ? ['tone-step-3', 'notification-success-pluck', 'notification-success-soft', 'notification-success-chime'][i % 4] : ['notification-failure-minor', 'notification-failure-wobble', 'notification-failure-deflate'][i % 3], T + hc, .5]); cues.push([nv[0] >= hv[0] ? 'data-bar-grow' : 'data-decrease-short', T + hc, .35]); } hv = nv;
    // автоматические звуки
    const q = (id, tt, v) => cues.push([id, T + tt, v]);
    if (i) q(s.tr === 'cut' ? 'swipe-fast-soft' : ['whoosh-fast-medium', 'whoosh-medium-soft', 'swipe-medium-firm', 'whoosh-fast-soft', 'move-zoom-in', 'swish-medium'][i % 6], s.tr === 'cut' ? 0 : -.09, .42);
    if (s.wheel) { const t1 = Math.min(dur * .72, 3.3); let last = -1; for (let f = 0; f < t1; f += 1 / 60) { const z = Math.floor((1 - Math.pow(1 - f / t1, 3.2)) * (story.wheel.length * 5)); if (z !== last) { q('mechanical-switch-heavy', f, .3 + .35 * f / t1); last = z; } } q('move-spin', 0, .4); q('cinematic-drum-big', t1, .55); q('notification-success-fanfare', t1 + .05, .5); }
    if (s.roles) { const t1 = dur * .5; let last = -1; for (let f = 0; f < t1; f += 1 / 60) { const z = Math.floor(Math.pow(f / t1, .6) * 9); if (z !== last) { q('foley-card-touch', f, .8); last = z; } } q('foley-card-slide', t1, .7); q('impact-medium-firm', t1 + .3, .5); q('celebration-popper', t1 + .3, .3); }
    if (s.age) q('foley-wood-touch', .05, .6); if (s.fact) { q('foley-paper-slide', .55, .5); }
    let pc = i; (s.a || []).forEach(e => { const a = (e.at || 0) * dur; if (e.sfx === 0) return; if (e.sfx) return q(e.sfx, a, e.sv ?? .6); if (e.in === 'stamp') { q('impact-heavy-firm', a + .1, .7); } else if (e.bub) q('pop-large-bubble', a, .6); else if (e.think) { q('pop-medium-bubble', a, .6); q('shimmer-short-soft', a, .4); } else if (e.num) q('data-countup-medium', a, .4); else if (e.big) q('impact-medium-soft', a, .6); else if (e.at || e.tag) q(['pop-medium-in', 'pop-large-in', 'pop-small-bubble', 'pop-large-out'][pc++ % 4], a, .6); else if (e.in === 'l' || e.in === 'r') q('foley-fabric-slide', a, .35); else if (e.in === 'drop') q('impact-light-firm', a + .22, .6); });
    (s.sfx || '').split(' ').filter(Boolean).forEach(z => { const [id, w = '0', v = '.6'] = z.split('@'); q(id, w * dur, +v); });
    shots.push(s); T += dur;
  });
  return { shots, cues: cues.map(([id, t, v]) => ({ id, t: +Math.max(0, t).toFixed(3), v })), dur: T };
}
function scene(sh, t, story, T) {
  const g = G(), b = story.bg[sh.bg] || story.bg[Object.keys(story.bg)[0]], f = t / sh.dur;
  const [z0, z1, cx = 540, cy = 900] = sh.cam || (sh.i % 2 ? [1.09, 1.02] : [1.01, 1.08]); let z = lerp(z0, z1, eIO(f) * .5 + f * .5), dx = 0, dy = 0, dr = 0;
  const sk = sh.shake; if (sk) { const [a, e] = Array.isArray(sk) ? sk : [0, 1]; if (f >= a && f <= e) { dx = Math.sin(T * 61) * 13; dy = Math.cos(T * 53) * 11; dr = Math.sin(T * 47) * .006; } }
  g.save(); g.translate(W / 2 + dx, H / 2 + dy); g.rotate(dr); g.save(); const zb = 1 + (z - 1) * .55; g.scale(zb, zb); g.translate(-650 - (cx - 540) * .3, -960 - 40 + 40); g.drawImage(bgImg(b), 0, 0); g.restore();
  g.save(); g.translate(-W / 2, -H / 2); fx(b, T); g.restore();
  g.translate((W / 2 - cx) * (z - 1), (H / 2 - cy) * (z - 1)); g.scale(z, z); g.translate(-W / 2, -H / 2);
  if (sh.wheel) wheel(sh, t, sh.dur, T, story); else if (sh.roles) roles(sh, t, sh.dur, T, story.cast);
  (sh.a || []).filter(e => !e.ui).forEach(e => drawEl(e, t, sh.dur, T, story.cast)); g.restore();
  if (sh.tint) { g.fillStyle = sh.tint; g.fillRect(0, 0, W, H); } if (sh.flash !== undefined) { const k = 1 - Math.abs(f - sh.flash) * sh.dur / .25; if (k > 0) { g.fillStyle = `rgba(255,255,255,${k * .85})`; g.fillRect(0, 0, W, H); } }
}
export function frame(B, story, T) {
  const g = G(); let i = B.shots.findIndex(s => T < s.T0 + s.dur - 1e-6); if (i < 0) i = B.shots.length - 1; const sh = B.shots[i], t = T - sh.T0, TR = .2, prev = B.shots[i - 1];
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; const ty = sh.tr || ['whip', 'zoom', 'cut', 'up'][i % 4];
  if (prev && t < TR && ty !== 'cut') {
    const k = eIO(t / TR + .12);
    if (ty === 'zoom') { g.save(); g.translate(W / 2, H / 2); g.scale(1.22 - .22 * k, 1.22 - .22 * k); g.translate(-W / 2, -H / 2); scene(sh, t, story, T); g.restore(); g.fillStyle = `rgba(255,250,230,${.5 * (1 - k)})`; g.fillRect(0, 0, W, H); }
    else { const vx = ty === 'whip' ? (i % 8 < 4 ? -1 : 1) : 0, vy = ty === 'up' ? -1 : 0; g.save(); g.beginPath(); g.rect(0, 0, W, H); g.clip(); g.translate(vx * k * W, vy * k * H); g.save(); g.beginPath(); g.rect(0, 0, W, H); g.clip(); scene(prev, prev.dur - .001, story, T); g.restore(); g.translate(-vx * W, -vy * H); g.beginPath(); g.rect(0, 0, W, H); g.clip(); scene(sh, t, story, T); g.restore(); }
  } else scene(sh, t, story, T);
  g.drawImage(vignette, 0, 0);
  if (!sh.wheel && !sh.roles) { if (sh.nohud !== 1) hud(sh.hs, t, T, story.th); if (sh.age) ageBadge(sh.age, t); if (sh.fact) factCard(sh.fact, t, sh.dur, sh.age ? (sh.age.includes('|') ? 2 : 1) : 0); }
  (sh.a || []).filter(e => e.ui).forEach(e => drawEl(e, t, sh.dur, T, story.cast));
  captions(sh, t);
}
export async function render(story, out, o = {}) {
  const B = build(story, o.voice), k = o.scale || 1, cv = createCanvas(W * k, H * k), g = cv.getContext('2d'); use(g);
  if (o.stills) { // контакт-лист: по 2 кадра на сцену
    const list = B.shots.flatMap(s => (o.fr || [.5, .93]).map(f => s.T0 + s.dur * f)), cols = o.cols || 8, w = o.w || 270, h = w * 16 / 9, sheet = createCanvas(cols * w, Math.ceil(list.length / cols) * h), sg = sheet.getContext('2d'); const c1 = createCanvas(W, H); use(c1.getContext('2d')); list.forEach((T, i) => { frame(B, story, T); sg.drawImage(c1, (i % cols) * w, Math.floor(i / cols) * h, w, h); }); fs.writeFileSync(out, sheet.toBuffer('image/jpeg', 88)); return B;
  }
  const n = Math.round(B.dur * FPS), ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', FPS, '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-threads', '2', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r()));
  for (let i = 0; i < n; i++) { frame(B, story, i / FPS); const buf = Buffer.from(cv.data()); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
  ff.stdin.end(); await done; return B;
}
