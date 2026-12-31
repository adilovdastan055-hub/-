// node render.mjs OUTDIR [subframes] [fps] [2|4 сек] — кадры с motion blur (субкадры усредняются ffmpeg)
import {createRequire} from 'module';import fs from 'fs';const {chromium}=createRequire(import.meta.url)('/opt/node-tools/node_modules/playwright');
const [out,sub=6,fps=60,dur=2]=process.argv.slice(2),N=dur*fps*sub;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const W=4;let e=[];
await Promise.all([...Array(W)].map(async(_,w)=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',x=>e.push(x.message));await p.goto('file://'+import.meta.dirname+'/anim.html?d='+dur);await p.evaluate(()=>document.fonts.ready);
for(let i=w;i<N;i+=W){const t=(Math.floor(i/sub)+(i%sub)/sub*.55)/fps;await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:95})}}));
await b.close();console.log('ok',N,[...new Set(e)]);
