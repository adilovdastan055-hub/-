// node render.mjs <outdir> [fps] [t1,t2,… — отдельные кадры]
import fs from 'fs';import path from 'path';import {createRequire} from 'module';import {spawn} from 'child_process';
const {chromium}=createRequire(import.meta.url)('playwright');
const dir=path.dirname(new URL(import.meta.url).pathname),out=process.argv[2],fps=+(process.argv[3]||60),shots=process.argv[4];
fs.mkdirSync(out,{recursive:true});
const open=async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error('ERR',e.message);process.exit(1)});await p.goto('file://'+dir+'/index.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>setup());return[b,p]};
const [b0,p0]=await open();const meta=await p0.evaluate(()=>({end:END,fx:FX}));fs.writeFileSync(out+'/fx.json',JSON.stringify(meta));
if(shots){for(const t of shots.split(',')){await p0.evaluate(t=>seek(t),+t);await p0.screenshot({path:`${out}/s_${(+t).toFixed(2).padStart(5,'0')}.jpg`,type:'jpeg',quality:85})}await b0.close();process.exit(0)}
await b0.close();const N=Math.round(meta.end*fps),K=4;
await Promise.all([...Array(K)].map(async(_,k)=>{const [b,p]=await open(),a=Math.floor(N*k/K),z=Math.floor(N*(k+1)/K);
 const ff=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',fps,'-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',`${out}/part${k}.mp4`],{stdio:['pipe','inherit','inherit']});
 for(let i=a;i<z;i++){await p.evaluate(t=>seek(t),i/fps);const j=await p.screenshot({type:'jpeg',quality:96});if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r))}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()}));
fs.writeFileSync(out+'/parts.txt',[...Array(K)].map((_,k)=>`file part${k}.mp4`).join('\n'));
