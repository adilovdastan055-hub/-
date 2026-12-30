// node render.mjs still t1,t2,... out.jpg | sfx out.json | chunk from to out.mp4 base.mp4
import{createRequire}from'module';import{spawn}from'child_process';import fs from'fs';import path from'path';
const require=createRequire(import.meta.url);const{chromium}=require('playwright');
const dir=path.dirname(new URL(import.meta.url).pathname),[mode,...a]=process.argv.slice(2);
const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>{console.error('PAGE',e.message);process.exitCode=1});
await p.goto('file://'+dir+'/collage.html');await p.evaluate(()=>window.setup());
if(mode=='sfx')fs.writeFileSync(a[0],JSON.stringify(await p.evaluate(()=>window.SFX)));
if(mode=='still'){for(const t of a[0].split(',')){await p.evaluate(t=>window.seek(t),+t+2.7);await p.screenshot({path:`${a[1]}/${(+t).toFixed(2).padStart(6,'0')}.png`,omitBackground:true})}}
if(mode=='chunk'){const[f0,f1]=a.map(Number);
 // полностью непрозрачный скриншот приходит как rgb24, прозрачный как rgba: смена формата пересобирает граф ffmpeg
 // и он теряет кадры базового видео (губы расходятся со звуком). Поэтому сначала приводим PNG к rgba отдельным процессом.
 const dec=spawn('ffmpeg',['-v','error','-f','image2pipe','-framerate','30','-c:v','png','-i','-','-vf','format=rgba','-fps_mode','passthrough','-f','rawvideo','-'],{stdio:['pipe','pipe','inherit']});
 const ff=spawn('ffmpeg',['-v','error','-y','-ss',String(f0/30),'-i',a[3],'-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-framerate','30','-i','-','-filter_complex','[0:v]setpts=PTS-STARTPTS[b];[b][1:v]overlay=format=auto,format=yuv420p','-frames:v',String(f1-f0),'-r','30','-c:v','libx264','-threads','1','-preset','veryfast','-crf','15',a[2]],{stdio:['pipe','inherit','inherit']});
 dec.stdout.pipe(ff.stdin);ff.stdin.on('error',()=>{});
 for(let i=f0;i<f1;i++){await p.evaluate(t=>window.seek(t),i/30);const s=await p.screenshot({omitBackground:true});if(!dec.stdin.write(s))await new Promise(r=>dec.stdin.once('drain',r))}
 const done=new Promise(r=>ff.on('close',r));dec.stdin.end();const c=await done;if(c)process.exitCode=1}
await b.close();
