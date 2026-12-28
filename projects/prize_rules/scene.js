// «Новые условия розыгрыша»: 3D-сцена (three.js) + кинетическая типографика.
// Всё — функция времени seek(t); список звуков window.SFX собирается здесь же, поэтому звук всегда совпадает с картинкой.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

window.DURATION = 37;
// паузы на чтение: [начало, конец, сколько секунд добавить] — на участке сцена плавно замедляется; удары и появления не трогаем
const HOLDS = [[2.25, 2.62, .7], [6.7, 7.15, .9], [12.0, 13.05, 1.5], [17.2, 18.05, 1.2], [23.5, 24.55, 1.0]];
const toOut = s => s + HOLDS.reduce((v, [a, b, add]) => { const x = Math.max(0, Math.min(1, (s - a) / (b - a))); return v + add * x * x * (3 - 2 * x); }, 0);
const toScene = o => { let a = 0, b = o; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; toOut(m) < o ? a = m : b = m; } return b; };
const SFX = window.SFX = [];
const fx = (name, t, vol = 1, o = {}) => SFX.push({ name, t: +toOut(t).toFixed(3), vol, ...o });
const INK = '#17201C', CREAM = '#F5EAD3', GREEN = '#0A6B4E', NAVY = '#1C2B52', ORANGE = '#FF6A3A', GOLD = '#FFC93C', RED = '#FF4B3A';

// ── математика ──
const cl = x => Math.max(0, Math.min(1, x));
const p = (t, a, d) => cl((t - a) / d);
const outC = x => 1 - (1 - x) ** 3, outE = x => x >= 1 ? 1 : 1 - 2 ** (-10 * x), inC = x => x ** 3, io = x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
const back = x => 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2;
const spring = (t, a, f = 2.4, k = 6) => t <= a ? 0 : 1 - Math.exp(-k * (t - a)) * Math.cos(2 * Math.PI * f * (t - a));
const lerp = (a, b, k) => a + (b - a) * k;
const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
// падение с отскоками: высота над полом
function drop(t, hit, h, d = .42) {
  if (t < hit) return h * (1 - (cl((t - hit + d) / d)) ** 2);
  let x = t - hit;
  for (const [H, D] of [[.09 * h, .3], [.02 * h, .16]]) { if (x < D) return 4 * H * (x / D) * (1 - x / D); x -= D; }
  return 0;
}
const squash = (t, hit) => t < hit ? 0 : Math.exp(-9 * (t - hit)) * Math.cos(26 * (t - hit));

// ── фон: цветные круги, раскрывающиеся из точки события ──
const bgs = [];
function bg(color, t, x = 50, y = 60, d = .6) {
  const e = document.createElement('div'); e.style.background = `radial-gradient(75% 48% at 50% 62%, rgba(255,255,255,.17), rgba(255,255,255,0) 100%), ${color}`;
  document.getElementById('bg').appendChild(e); bgs.push({ e, t, x, y, d });
}

// ── текст ──
const lines = [], txt = document.getElementById('txt');
/* anim: rise — буквы выезжают из маски; slam — удар масштабом; flip — буквы откидываются; plate — плашка раскрывается, затем буквы */
function line(s, o) {
  const L = Object.assign({ font: 'un', size: 100, y: 300, color: CREAM, anim: 'rise', a: 0, b: 99, step: .028, dur: .5 }, o);
  const e = document.createElement('div'); e.className = 'ln ' + L.font; e.style.cssText += `top:${L.y}px;font-size:${L.size}px;color:${L.color}`;
  const inn = document.createElement('span'); inn.className = 'in'; e.appendChild(inn);
  let host = inn;
  if (L.plate) { inn.classList.add('plate'); L.pl = document.createElement('b'); L.pl.style.background = L.plate; inn.appendChild(L.pl); host = document.createElement('span'); inn.appendChild(host); }
  L.ch = [];
  if (L.count) { host.className += ' num'; host.textContent = s; }
  else [...s].forEach(c => { if (c === ' ') { host.append('\u00A0'); return; } const m = document.createElement('span'); m.className = 'm'; const i = document.createElement('i'); i.textContent = c; m.appendChild(i); if (L.anim !== 'rise' && !L.plate) m.style.overflow = 'visible'; host.appendChild(m); L.ch.push(i); });
  txt.appendChild(e); L.e = e; L.in = inn; L.host = host;
  const w = inn.offsetWidth, max = L.max || 950; if (w > max) e.style.fontSize = L.size * max / w + 'px';
  lines.push(L); return L;
}
function drawLines(t) {
  for (const L of lines) {
    const on = t >= L.a && t < L.b + .3; L.e.style.visibility = on ? 'visible' : 'hidden'; if (!on) continue;
    const q = inC(p(t, L.b, .28)), n = L.ch.length;
    let tr = `translateY(${-90 * q}px)`; L.e.style.opacity = 1 - q;
    if (L.anim === 'slam' || L.count) { const x = p(t, L.a, .26), k = lerp(2.5, 1, outC(x)); const w = t > L.a + .26 ? -.05 * Math.exp(-10 * (t - L.a - .26)) * Math.cos(28 * (t - L.a - .26)) : 0;
      tr += ` scale(${k + w})`; L.in.style.opacity = cl(x * 2.2); L.in.style.filter = x < 1 ? `blur(${(1 - x) * 16}px)` : 'none'; }
    if (L.plate) { const x = outE(p(t, L.a, .4)); L.pl.style.transform = `scaleX(${x})`; tr += ` rotate(${L.rot || 0}deg)`; }
    L.in.style.transform = tr;
    L.ch.forEach((c, i) => { const a = L.a + (L.plate ? .12 : 0) + i * L.step, x = p(t, a, L.dur);
      if (L.anim === 'rise' || L.plate) c.style.transform = `translateY(${115 * (1 - back(x))}%) rotate(${10 * (1 - outC(x))}deg)`;
      else if (L.anim === 'flip') { c.style.transform = `perspective(500px) translateY(${-50 * (1 - outC(x))}%) rotateX(${95 * (1 - back(x))}deg)`; c.style.opacity = cl(x * 3); } });
    if (L.count) L.host.textContent = L.count(t);
    if (L.pulse) { const x = t - L.pulse; if (x > 0) L.in.style.transform += ` scale(${1 + .13 * Math.exp(-7 * x) * Math.cos(14 * x)})`; }
  }
}
const letters = (t, s, step = .028, vol = .32) => { const n = s.replace(/ /g, '').length; for (let i = 0; i < n; i += 2) fx('tick', t + i * step, vol, { pitch: 1 + i * .03 }); };

// ── 3D ──
const R = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
R.setSize(1080, 1920); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap;
R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = .82;
document.getElementById('gl').appendChild(R.domElement);
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(28, 1080 / 1920, 1, 80);
S.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture; S.environmentIntensity = .75;
const sun = new THREE.DirectionalLight('#fff2dc', 2.6); sun.position.set(-5, 10, 9); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 8, bottom: -6, near: 1, far: 34 }); sun.shadow.radius = 7; sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
const rim = new THREE.DirectionalLight('#ffffff', 1.4); rim.position.set(6, 5, -5); S.add(sun, rim);
const FL = -3.1;
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: .3 })); floor.rotation.x = -Math.PI / 2; floor.position.y = FL; floor.receiveShadow = true; S.add(floor);

const M = (color, rough = .4, metal = 0, o = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: rough, metalness: metal, ...o });
const mesh = (g, m, par, x = 0, y = 0, z = 0) => { const e = new THREE.Mesh(g, m); e.position.set(x, y, z); e.castShadow = e.receiveShadow = true; par.add(e); return e; };
const G = () => { const g = new THREE.Group(); S.add(g); g.visible = false; return g; };
const box = (w, h, d, r = .08) => new RoundedBoxGeometry(w, h, d, 5, r);
const gold = M('#FFC03A', .2, 1), goldD = M('#EE9A12', .32, 1);

function tenge(par, z, s, m) { const g = new THREE.Group(); g.position.z = z; g.scale.setScalar(s); par.add(g);
  mesh(box(1.1, .17, .12, .04), m, g, 0, .62); mesh(box(1.1, .17, .12, .04), m, g, 0, .31); mesh(box(.19, 1.15, .12, .04), m, g, 0, -.25); return g; }
const coinPts = [[0, .07], [.78, .07], [.82, .11], [.95, .11], [1, .07], [1, -.07], [.95, -.11], [.82, -.11], [.78, -.07], [0, -.07]].map(a => new THREE.Vector2(...a)).reverse();
const coinG = new THREE.LatheGeometry(coinPts, 72); coinG.rotateX(Math.PI / 2);
function coin() { const g = G(); mesh(coinG, gold, g); tenge(g, .09, .72, goldD); const b = tenge(g, -.09, .72, goldD); b.rotation.y = Math.PI; return g; }

// кубок (основание в y=0, высота ≈3.5)
const cupGold = M('#FFC03A', .2, 1, { side: THREE.DoubleSide }), cupD = M('#EE9A12', .3, 1), baseM = M('#3A2216', .35, 0, { clearcoat: 1 });
const trophy = G(); {
  mesh(box(1.7, .5, 1.7, .09), baseM, trophy, 0, .25); mesh(box(.95, .24, .05, .02), cupD, trophy, 0, .26, .86);
  const pts = [[0, .5], [.62, .5], [.62, .6], [.34, .74], [.16, .95], [.14, 1.18], [.24, 1.28], [.24, 1.36], [.15, 1.45], ...new THREE.SplineCurve([[.17, 1.47], [.46, 1.62], [.78, 1.92], [.97, 2.4], [1.05, 2.9], [1.09, 3.24]].map(a => new THREE.Vector2(...a))).getPoints(48).map(v => [v.x, v.y]), [1.16, 3.27], [1.19, 3.33], [1.16, 3.39], [1.06, 3.4], [1.01, 3.25], [.97, 2.85], [.88, 2.4], [.68, 1.98], [.4, 1.72], [0, 1.68]].map(a => new THREE.Vector2(...a));
  mesh(new THREE.LatheGeometry(pts, 80), cupGold, trophy);
  for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[.98, 2.98], [1.45, 3.08], [1.68, 2.72], [1.5, 2.25], [1.12, 2.02], [.6, 2.0]].map(a => new THREE.Vector3(a[0] * s, a[1], 0))); mesh(new THREE.TubeGeometry(c, 50, .095, 14), cupGold, trophy); }
  const st = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? .19 : .44; st[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); }
  const sg = new THREE.ExtrudeGeometry(st, { depth: .1, bevelEnabled: true, bevelSize: .025, bevelThickness: .03, bevelSegments: 3 }); mesh(sg, cupD, trophy, 0, 2.6, .98).rotation.x = .1;
}
for (const m of [gold, goldD, cupGold, cupD]) { m.envMap = S.environment; m.envMapIntensity = 1.35; }
const cG = new THREE.Color('#FFC03A'), cGd = new THREE.Color('#EE9A12'), cGrey = new THREE.Color('#8993AA'), cGreyD = new THREE.Color('#5D6780');
function trophyLock(k) { cupGold.color.copy(cG).lerp(cGrey, k); cupD.color.copy(cGd).lerp(cGreyD, k); cupGold.roughness = lerp(.2, .42, k); }

// замок (основание y=0)
const lock = G(), shackle = new THREE.Group(); {
  const red = M(RED, .32, 0, { clearcoat: 1, clearcoatRoughness: .15 }), steel = M('#DDE3EC', .18, 1), dark = M('#2A0F10', .5);
  mesh(box(2.1, 1.65, .8, .2), red, lock, 0, .825);
  const k = mesh(new THREE.CylinderGeometry(.21, .21, .06, 40), dark, lock, 0, .98, .4); k.rotation.x = Math.PI / 2; mesh(box(.17, .46, .06, .03), dark, lock, 0, .68, .4);
  shackle.position.set(-.62, 1.5, 0); lock.add(shackle);
  class Arc extends THREE.Curve { getPoint(u, v = new THREE.Vector3()) { const L = 1.6 + Math.PI * .62, s = u * L - .5; if (s < .55) return v.set(0, s, 0); if (s > L - 1.05) return v.set(1.24, L - .5 - s, 0); const a = Math.PI - (s - .55) / .62; return v.set(.62 + Math.cos(a) * .62, .55 + Math.sin(a) * .62, 0); } }
  mesh(new THREE.TubeGeometry(new Arc(), 70, .15, 20), steel, shackle);
}
// подарки
function gift(c1, c2, w, h) { const g = G(), a = M(c1, .45, 0, { clearcoat: .5 }), b = M(c2, .3, 0, { clearcoat: 1 });
  mesh(box(w, h, w, .07), a, g, 0, h / 2); mesh(box(w * .2, h + .02, w + .04, .02), b, g, 0, h / 2); mesh(box(w + .04, h + .02, w * .2, .02), b, g, 0, h / 2);
  const lid = new THREE.Group(); lid.position.y = h; g.add(lid); mesh(box(w * 1.1, .3, w * 1.1, .07), a, lid, 0, .1); mesh(box(w * .21, .32, w * 1.12, .02), b, lid, 0, .1); mesh(box(w * 1.12, .32, w * .21, .02), b, lid, 0, .1);
  for (const s of [-1, 1]) { const o = mesh(new THREE.TorusGeometry(w * .2, w * .065, 16, 40), b, lid, s * w * .2, .25 + w * .15); o.rotation.z = s * .55; o.scale.set(1.15, .8, 1.5); } mesh(new THREE.SphereGeometry(w * .1, 24, 16), b, lid, 0, .28 + w * .06);
  return g; }
const gifts = [gift('#0A8A62', '#FFD45A', 1.35, 1.25), gift('#FFF3DC', '#E2342B', 1.7, 1.9), gift('#3148C8', '#FFF3DC', 1.3, 1.05)];
// календарные плитки
function tex(f) { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); f(x); const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; T.anisotropy = 8; return T; }
const tiles = [1, 2, 3].map(n => { const g = G(); mesh(box(1.42, 1.5, .22, .1), M('#FFF6E6', .5), g);
  const pl = (T, z, r) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.38), new THREE.MeshStandardMaterial({ map: T, transparent: true, roughness: .6 })); m.position.z = z; m.rotation.y = r; g.add(m); };
  pl(tex(x => { x.fillStyle = RED; x.beginPath(); x.roundRect(0, 0, 512, 132, [44, 44, 0, 0]); x.fill(); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = '800 74px Montserrat'; x.fillText('МЕСЯЦ', 256, 93); x.fillStyle = INK; x.font = '900 290px Unbounded'; x.fillText(n, 256, 428); }), .115, 0);
  pl(tex(x => { x.fillStyle = '#12A873'; x.beginPath(); x.roundRect(0, 0, 512, 512, 44); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = 64; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(130, 270); x.lineTo(222, 362); x.lineTo(390, 168); x.stroke(); }), -.115, Math.PI);
  return g; });
// монеты-фонтан и конфетти
const COINS = Array.from({ length: 16 }, (_, i) => { const g = coin(); g.scale.setScalar(.3 + .1 * rnd(i)); return g; });
const CN = 170, conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(.17, .1), new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .6 }), CN); conf.frustumCulled = false; S.add(conf);
for (let i = 0; i < CN; i++) conf.setColorAt(i, new THREE.Color([GOLD, RED, '#FFF3DC', '#4FE0AE', '#6C86FF'][i % 5]));
const hero = coin();

// ── ТАЙМЛАЙН ──
const T2 = 2.8, T3 = 7.3, HIT = 7.95, T4 = 13.2, T5 = 18.2, FLIP = [19.45, 20.1, 20.75], OPEN = 21.55, T6 = 24.7;
const COUNT = [3.75, 5.0], GH = [13.95, 14.25, 14.55], CARD = [25.35, 26.1, 26.85];

bg(CREAM, -1); bg(GREEN, T2, 50, 80); bg(NAVY, T3, 50, 0, .7); bg(ORANGE, T4, 50, 80); bg(NAVY, T5, 100, 60); bg(GREEN, OPEN, 50, 66, .7); bg(CREAM, T6, 50, 80);

const shakes = []; const shake = (t, a) => shakes.push([t, a]);
const title = (s, o) => line(s, o);
// 1 — хук
title('РОЗЫГРЫШ ПРИЗОВ', { font: 'mo', size: 60, y: 252, color: GREEN, anim: 'flip', a: -.3, b: T2 - .15, step: .02 }); letters(.02, 'РОЗЫГР', .03, .25);
title('НОВЫЕ', { size: 190, y: 356, color: INK, anim: 'slam', a: .42, b: T2 - .15 }); fx('thud', .6, .75); shake(.6, .07);
title('УСЛОВИЯ', { size: 180, y: 570, plate: ORANGE, rot: -2.5, a: .85, b: T2 - .12 }); fx('swish', .85, .6); letters(1.0, 'УСЛОВИЯ', .03, .4);
fx('fall', .0, .25); fx('coin', .42, .8); fx('coin', .72, .4, { pitch: 1.12 }); fx('spin', 1.2, .35);
// 2 — главный приз
fx('whoosh', T2 - .12, .8); fx('rise', T2 + .15, .4);
title('ГЛАВНЫЙ ПРИЗ', { size: 98, y: 262, color: CREAM, a: T2 + .3, b: T3 - .1 }); letters(T2 + .3, 'ГЛАВНЫЙ ПРИЗ');
const fmt = v => String(Math.round(v)).replace(/\B(?=(\d{3})+$)/g, '\u00A0');
title('100\u00A0000\u00A0₸', { size: 172, y: 400, color: GOLD, a: COUNT[0] - .1, b: T3 - .05, pulse: COUNT[1], count: t => fmt(1000 * Math.round(100 * outC(p(t, ...[COUNT[0], COUNT[1] - COUNT[0]])))) + '\u00A0₸' });
for (let i = 0; i < 20; i++) fx('tick', COUNT[0] + (COUNT[1] - COUNT[0]) * (1 - (1 - i / 20) ** (1 / 1.9)), .34, { pitch: .9 + i * .035 });
fx('thud', T2 + .62, .45); fx('bell', COUNT[1], .75); fx('thud', COUNT[1], .5); shake(COUNT[1], .07);
for (let i = 0; i < 9; i++) fx('coin', COUNT[1] + .1 + i * .13 + .05 * rnd(i), .38 - i * .02, { pitch: .9 + .4 * rnd(i + 5), pan: rnd(i + 9) * 1.4 - .7 });
// 3 — запрет на 3 месяца
fx('whoosh', T3 - .05, .7, { pitch: .7 }); fx('clank', HIT, 1); fx('thud', HIT, 1); shake(HIT, .2); fx('snap', HIT + .28, .8);
title('КТО ВЫИГРАЛ ГЛАВНЫЙ ПРИЗ', { font: 'mo', size: 58, y: 240, a: 8.3, b: T4 - .1, step: .018 }); letters(8.3, 'КТО ВЫИГРАЛ ГЛАВНЫЙ', .02, .25);
title('НЕ УЧАСТВУЕТ', { size: 112, y: 330, plate: RED, rot: -2, max: 900, a: 9.05, b: T4 - .1 }); fx('swish', 9.05, .6); fx('buzz', 9.2, .5);
title('В ЕГО РОЗЫГРЫШЕ', { font: 'mo', size: 58, y: 512, a: 9.85, b: T4 - .1, step: .018 }); letters(9.85, 'В ЕГО РОЗЫГРЫШЕ', .02, .25);
title('3 МЕСЯЦА', { size: 160, y: 604, color: GOLD, anim: 'slam', a: 10.5, b: T4 - .1 }); fx('thud', 10.68, .9); shake(10.68, .09);
fx('rattle', 11.45, .5);
// 4 — остальные призы
fx('whoosh', T4 - .1, .8);
title('НО ПРИ ЭТОМ', { font: 'mo', size: 58, y: 240, color: INK, a: T4 + .3, b: T5 - .1, anim: 'flip' }); letters(T4 + .3, 'НОПРИЭТОМ', .03, .25);
title('ОСТАЛЬНЫЕ', { size: 132, y: 326, a: 14.6, b: T5 - .1 }); letters(14.6, 'ОСТАЛЬНЫЕ');
title('ПРИЗЫ', { size: 190, y: 470, a: 14.95, b: T5 - .1 }); letters(14.95, 'ПРИЗЫ', .04);
GH.forEach((h, i) => { fx('thud', h, .5, { pitch: 1.25 - (i === 1) * .3 }); fx('pop', h + .02, .6, { pitch: 1 + i * .15, pan: (i ? i === 1 ? 0 : .6 : -.6) }); shake(h, .05); });
title('УЧАСТИЕ СОХРАНЯЕТСЯ', { size: 60, y: 702, color: INK, plate: GOLD, a: 15.75, b: T5 - .1, step: .02 }); fx('swish', 15.75, .55); fx('bell', 15.95, .55, { pitch: 1.12 });
[0, 1, 2].forEach(i => fx('pop', 16.6 + i * .14, .5, { pitch: 1.2 + i * .15, pan: i * .5 - .5 }));
// 5 — прошло 3 месяца
fx('whoosh', T5 - .1, .75, { pan: .5 });
title('ПРОШЛО', { font: 'mo', size: 58, y: 240, a: T5 + .3, b: OPEN - .05, anim: 'flip' }); letters(T5 + .3, 'ПРОШЛО', .03, .25);
title('3 МЕСЯЦА', { size: 150, y: 316, color: GOLD, a: T5 + .5, b: OPEN - .05 }); letters(T5 + .5, '3МЕСЯЦА', .04);
tiles.forEach((_, i) => { fx('pop', T5 + .55 + i * .12, .45, { pitch: .9 + i * .1, pan: i * .5 - .5 }); fx('flip', FLIP[i], .7, { pan: i * .5 - .5 }); fx('bell', FLIP[i] + .3, .42, { pitch: [1, 1.122, 1.26][i], pan: i * .4 - .4 }); });
for (let i = 0; i < 5; i++) fx('clock', 18.95 + i * .325 + .02, .4, { pitch: i % 2 ? .85 : 1 });
fx('riser', OPEN - .75, .5); fx('snap', OPEN, 1); fx('clank', OPEN + .03, .55, { pitch: 1.5 }); fx('burst', OPEN + .15, .9); fx('sparkle', OPEN + .25, .65); shake(OPEN + .12, .12);
title('СНОВА', { size: 186, y: 262, anim: 'slam', a: OPEN + .3, b: T6 - .1 }); fx('thud', OPEN + .48, .8);
title('В ИГРЕ', { size: 186, y: 470, color: INK, plate: GOLD, rot: -2.5, a: OPEN + .7, b: T6 - .1, step: .04 }); fx('swish', OPEN + .7, .6); letters(OPEN + .82, 'ВИГРЕ', .04, .4);
title('ЗА ГЛАВНЫЙ ПРИЗ', { font: 'mo', size: 66, y: 782, a: OPEN + 1.3, b: T6 - .1, step: .02 }); letters(OPEN + 1.3, 'ЗА ГЛАВНЫЙ ПРИЗ', .022, .25);
// 6 — коротко
fx('whoosh', T6 - .1, .7);
title('КОРОТКО', { size: 128, y: 240, color: INK, a: T6 + .25 }); letters(T6 + .25, 'КОРОТКО', .03, .35);
const ic = { lock: '<rect x="18" y="46" width="64" height="44" rx="12" fill="#fff"/><path d="M32 46V32a18 18 0 0 1 36 0v14" fill="none" stroke="#fff" stroke-width="10"/><circle cx="50" cy="66" r="7" fill="#FF4B3A"/>',
  gift: '<rect x="14" y="44" width="72" height="46" rx="8" fill="#17201C"/><rect x="8" y="28" width="84" height="20" rx="7" fill="#17201C"/><rect x="43" y="28" width="14" height="62" fill="#FFC93C"/><path d="M50 27C40 4 20 12 28 27M50 27c10-23 30-15 22 0" fill="none" stroke="#17201C" stroke-width="8" stroke-linecap="round"/>',
  cup: '<path d="M26 12h48v26a24 24 0 0 1-48 0z" fill="#FFC93C"/><path d="M26 20H12c0 18 6 24 16 26M74 20h14c0 18-6 24-16 26" fill="none" stroke="#FFC93C" stroke-width="7"/><rect x="45" y="58" width="10" height="18" fill="#FFC93C"/><rect x="28" y="75" width="44" height="14" rx="5" fill="#FFC93C"/>' };
const cards = [[NAVY, '#fff', 'lock', 'Главный приз', 'пауза 3 месяца после победы'], [GOLD, INK, 'gift', 'Остальные призы', 'участие сохраняется'], [GREEN, '#fff', 'cup', 'Через 3 месяца', 'снова можно участвовать']].map(([b, c, i, h, s], n) => {
  const e = document.createElement('div'); e.className = 'card'; e.style.cssText = `background:${b};color:${c};top:${420 + n * 222}px`; e.innerHTML = `<svg viewBox="0 0 100 100">${ic[i]}</svg><div><h3>${h}</h3><p>${s}</p></div>`; txt.appendChild(e);
  fx('swish', CARD[n], .6, { pan: n % 2 ? .5 : -.5 }); fx('pop', CARD[n] + .22, .6, { pitch: 1 + n * .15 }); return e; });
[0, 1, 2].forEach(i => fx('pop', 26.27 + i * .1, .4, { pitch: .8 + i * .12, pan: i * .5 - .5 })); fx('thud', 27.12, .5); fx('bell', 27.15, .6); fx('sparkle', 27.25, .4);

const dm = new THREE.Object3D();
window.seek = o => { const t = toScene(o);
  for (const b of bgs) { const x = p(t, b.t, b.d); b.e.style.visibility = x > 0 ? 'visible' : 'hidden'; b.e.style.clipPath = x >= 1 ? 'none' : `circle(${130 * io(x)}% at ${b.x}% ${b.y}%)`; }
  drawLines(t);
  cards.forEach((e, i) => { const x = p(t, CARD[i], .55); e.style.visibility = x > 0 ? 'visible' : 'hidden'; const s = i % 2 ? 1 : -1; e.style.transform = `translateX(${s * 1100 * (1 - back(x))}px) rotate(${s * 6 * (1 - outC(x))}deg)`; });
  // монета-герой
  hero.visible = t < T2 + .35; if (hero.visible) { const s = squash(t, .42), q = inC(p(t, T2 - .1, .4)); hero.scale.set(1.55 * (1 + .1 * s), 1.55 * (1 - .13 * s), 1.55);
    hero.position.set(0, FL + 1.55 + drop(t, .42, 6, .42) + 7 * q, 0); hero.rotation.set(0, -.5 + .5 * outC(p(t, .3, .8)) + Math.PI * 2 * io(p(t, 1.15, 1.1)) + .25 * Math.sin(t * 1.3), 0); }
  // кубок
  const inEnd = t >= 27, inA = t > T2 && t < T4 + .3, inB = t > T5 && t < T6 + .2; trophy.visible = inA || inB || inEnd;
  if (inA) { const s = spring(t, T2 + .2, 1.7, 5.5), q = inC(p(t, T4 - .1, .35)); trophy.scale.setScalar(1.12 * Math.max(.001, s) * (1 - q)); trophy.position.set(0, FL, 0); trophy.rotation.y = -1.6 * Math.PI * (1 - outE(p(t, T2 + .2, 1.5))) + .32 * Math.sin((t - T2) * .9); trophyLock(outC(p(t, HIT, .35))); }
  if (inB) { const s = spring(t, T5 + .15, 1.7, 6.5), q = inC(p(t, T6 - .1, .3)), j = t > OPEN ? outC(p(t, OPEN + .1, .6)) : 0; const hop = t > OPEN + .12 ? drop(t, OPEN + .85, .9, .36) * p(t, OPEN + .12, .37) : 0;
    trophy.scale.setScalar(Math.max(.001, s * lerp(.88, 1.02, back(j)) * (1 - q))); trophy.position.set(0, FL + hop, 0); trophy.rotation.y = .25 * Math.sin(t * 1.1) + Math.PI * 2 * io(p(t, OPEN + .12, .95)); trophyLock(1 - outC(p(t, OPEN + .1, .4))); }
  if (inEnd) { trophyLock(0); trophy.scale.setScalar(.62 * Math.max(.001, spring(t, 27.0, 2, 7))); trophy.position.set(0, FL - .55, 0); trophy.rotation.y = .35 * Math.sin(t * 1.4); }
  // замок
  const lA = t > HIT - .5 && t < T4 + .25, lB = t > T5 + .1 && t < OPEN + 1.1; lock.visible = lA || lB; shackle.position.y = 1.5; shackle.rotation.y = 0;
  if (lA) { const s = squash(t, HIT), q = inC(p(t, T4 - .1, .3)), r = t > 11.45 ? Math.exp(-4 * (t - 11.45)) * Math.sin(38 * (t - 11.45)) : 0; lock.scale.set(1 + .1 * s, 1 - .14 * s, 1).multiplyScalar(1 - q + .001); lock.position.set(0, FL + drop(t, HIT, 9, .45), 1.75);
    lock.rotation.set(0, .16 * Math.sin((t - HIT) * 1.1), .5 * (1 - p(t, HIT - .45, .45)) + .07 * r); shackle.position.y = 1.5 + .42 * (1 - inC(p(t, HIT + .18, .1))); }
  if (lB) { const s = spring(t, T5 + .35, 2, 7), o = p(t, OPEN - .02, .14), q = p(t, OPEN + .22, .85), sh = p(t, OPEN - .8, .8) * (t < OPEN ? 1 : 0); lock.scale.setScalar(Math.max(.001, .85 * s)); shackle.position.y = 1.5 + .45 * back(o); shackle.rotation.y = -.9 * outC(o);
    lock.position.set(5.5 * q + .05 * sh * Math.sin(t * 60), FL + 5.5 * q - 9 * q * q, 1.75 + 2 * q); lock.rotation.set(1.5 * q, .12 * Math.sin(t), -4 * q); }
  // подарки
  gifts.forEach((g, i) => { const X = [-1.6, .02, 1.6][i], Z = [.7, -.4, .8][i]; const a = t > GH[i] - .45 && t < T5 + .3, e = t > 26.1; g.visible = a || e;
    if (a) { const s = squash(t, GH[i]), q = inC(p(t, T5 - .1, .35)), u = t - 16.6 - i * .14, hop = u > 0 && u < .42 ? 4 * .75 * (u / .42) * (1 - u / .42) : 0, s2 = squash(t, 17.02 + i * .14) * .6; g.scale.set(1 + .13 * (s + s2), 1 - .18 * (s + s2), 1 + .13 * (s + s2)).multiplyScalar(.92 * (1 - q) + .001); g.position.set(X, FL + drop(t, GH[i], 8, .45) + hop, Z); g.rotation.y = [.45, -.3, -.55][i] + 1.8 * (1 - outC(p(t, GH[i] - .4, .8))) + (u > 0 ? Math.PI / 2 * io(cl(u / .42)) : 0); }
    if (e) { g.scale.setScalar(.6 * Math.max(.001, spring(t, 26.2 + i * .1, 2, 7))); g.position.set([-1.75, -.98, 1.5][i], FL - .55, [.5, -.6, .4][i]); g.rotation.y = [.45, -.3, -.55][i]; } });
  // плитки месяцев
  tiles.forEach((g, i) => { g.visible = t > T5 + .4 && t < OPEN + .45; const s = spring(t, T5 + .5 + i * .12, 2, 7), f = p(t, FLIP[i], .5), q = inC(p(t, OPEN + .02 + i * .04, .3)); g.scale.setScalar(Math.max(.001, s * (1 - q) * (1 + .16 * Math.sin(Math.PI * f)))); g.position.set((i - 1) * 1.62, 1.32 + .04 * Math.sin(t * 2 + i), .5 + 1.1 * Math.sin(Math.PI * f)); g.rotation.set(0, Math.PI * back(f), 0); });
  // фонтан монет
  COINS.forEach((g, i) => { const b0 = COUNT[1] + .03 * i, u = t - b0; g.visible = u > 0 && t < T3 + .5; if (!g.visible) return; const an = rnd(i + 20) * Math.PI * 2, r = 1.75 + 1.1 * rnd(i + 40), vy = 3.6 + 1.9 * rnd(i + 60), y0 = 3.5, gr = 15, fl = g.scale.x * .12; const tl = (vy + Math.sqrt(vy * vy + 2 * gr * (y0 - fl))) / gr, k = cl(u / tl); const X = Math.max(-2.4, Math.min(2.4, Math.cos(an) * r)), Z = Math.sin(an) * r * .8 + .9;
    let y = y0 + vy * u - gr / 2 * u * u; const w = u - tl; if (w > 0) y = fl + (w < .25 ? 4 * .28 * (w / .25) * (1 - w / .25) : 0); const q = inC(p(t, T3 + .05, .35)); g.position.set(X * k, FL + y - 1.2 * q, Z * k); g.rotation.set(k < 1 ? u * (6 + 5 * rnd(i)) : 0, k < 1 ? u * 5 : 0, i); if (k >= 1) { g.rotation.set(-Math.PI / 2, 0, i); } });
  // конфетти
  const u = t - OPEN - .15; conf.visible = u > 0 && t < T6 + .5; if (conf.visible) { for (let i = 0; i < CN; i++) { const side = i % 2 ? 1 : -1, sx = side * 2.9, vx = -side * (1 + 6 * rnd(i)), vy = 7 + 9 * rnd(i + 300), k = 1.5, e = (1 - Math.exp(-k * u)) / k; const y = FL + .3 + vy * e * 1.25 - 1.5 * Math.max(0, u - .35) ** 1.15; dm.position.set(sx + vx * e + .2 * Math.sin(u * 3 + i), y, 3 * rnd(i + 90) - 1.2); dm.rotation.set(u * (3 + 6 * rnd(i + 5)), u * 4 * rnd(i + 7), i); dm.scale.setScalar(y < FL ? 0 : 1); dm.updateMatrix(); conf.setMatrixAt(i, dm.matrix); } conf.instanceMatrix.needsUpdate = true; }
  // камера
  let sx = 0, sy = 0; for (const [a, k] of shakes) { const x = t - a; if (x > 0 && x < .6) { sx += k * Math.exp(-8 * x) * Math.sin(70 * x); sy += k * Math.exp(-8 * x) * Math.cos(58 * x); } }
  const starts = [0, T2, T3, T4, T5, T6]; let sc = starts.filter(x => x <= t).pop(); const z = 20.6 - .9 * outC(cl((t - sc) / 5));
  cam.position.set(.35 * Math.sin(t * .5) + sx, 2.9 + sy, z); cam.lookAt(sx, .1 + sy, 0);
  R.render(S, cam);
  txt.style.transform = `translate(${-sx * 60}px,${sy * 60}px)`;
};
seek(0); window.READY = true;
