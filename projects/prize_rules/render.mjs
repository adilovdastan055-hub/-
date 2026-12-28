// node render.mjs <fps> <outDir> [t1,t2,…]  — кадры ролика; со списком времён рендерит только их
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const require = createRequire(import.meta.url), { chromium } = require('playwright');
const here = path.dirname(new URL(import.meta.url).pathname), three = path.join(here, '../../tools/node_modules/three');
const [fps, out, list] = [+process.argv[2], process.argv[3], process.argv[4]]; fs.mkdirSync(out, { recursive: true });
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0]; const f = u.startsWith('/three/') ? path.join(three, u.slice(7)) : path.join(here, u === '/' ? 'index.html' : u);
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : 'text/javascript' }); r.end(d); }); }).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const N = list ? 1 : +(process.env.WORKERS || 4);
let next = 0, jobs;
await Promise.all(Array.from({ length: N }, async (_, w) => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } }); pg.setDefaultTimeout(120000);
  pg.on('pageerror', e => console.error('PAGE', e.message)); pg.on('console', m => m.type() === 'error' && console.error(m.text()));
  await pg.goto(`http://127.0.0.1:${srv.address().port}/`); await pg.waitForFunction('window.READY');
  if (!w) fs.writeFileSync(path.join(out, 'sfx.json'), JSON.stringify({ duration: await pg.evaluate('DURATION'), events: await pg.evaluate('SFX') }));
  jobs ||= list ? list.split(',').map(Number) : Array.from({ length: Math.round(await pg.evaluate('DURATION') * fps) }, (_, i) => i / fps);
  while (next < jobs.length) { const i = next++; await pg.evaluate(t => seek(t), jobs[i]); await pg.screenshot({ path: path.join(out, `f_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 96 }); if (i % 200 === 0) console.log(i, '/', jobs.length); }
  await b.close(); })); srv.close();
