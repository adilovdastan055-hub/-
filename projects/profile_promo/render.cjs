// node render.cjs <outDir> <sub> <f0> <f1> <step> [список кадров через запятую]
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,out,sub,f0,f1,step,list]=process.argv;fs.mkdirSync(out,{recursive:true});
const fast=[[0,12],[60,68],[76,83],[96,104],[111,122],[152,166],[203,217],[262,282],[288,296],[301,305],[372,383],[393,401]];
const subs=f=>sub!='auto'?+sub:fast.some(([a,b])=>f>=a&&f<=b)?22:5; // motion blur: больше подкадров на быстрых участках
const s=http.createServer((q,r)=>{fs.readFile(path.join(__dirname,decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/,'/index.html')),(e,d)=>{r.writeHead(e?404:200,{'content-type':q.url.endsWith('.js')?'text/javascript':q.url=='/'?'text/html':'application/octet-stream'});r.end(d)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
 await p.goto(`http://localhost:${s.address().port}/`);await p.evaluate(()=>S.setup());
 const F=list?list.split(',').map(Number):[];if(!list)for(let f=+f0;f<+f1;f+=+step)F.push(f);
 for(const f of F){const n=path.join(out,`${String(f).padStart(4,'0')}.jpg`);const d=await p.evaluate(([f,s])=>S.frame(f,s),[f,subs(f)]);fs.writeFileSync(n,Buffer.from(d.split(',')[1],'base64'))}
 await b.close();s.close()});
