// Мини-движок: треки свойств + события звука, всё — функция времени t (детерминированный рендер).
const E={lin:x=>x,out:x=>1-Math.pow(1-x,3),expo:x=>x>=1?1:1-Math.pow(2,-10*x),in:x=>x*x*x,io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,
 back:x=>1+2.4*Math.pow(x-1,3)+1.4*Math.pow(x-1,2),big:x=>1+3.6*Math.pow(x-1,3)+2.6*Math.pow(x-1,2),
 spring:x=>x>=1?1:1-Math.exp(-6*x)*Math.cos(x*13),bounce:x=>{const n=7.5625,d=2.75;return x<1/d?n*x*x:x<2/d?n*(x-=1.5/d)*x+.75:x<2.5/d?n*(x-=2.25/d)*x+.9375:n*(x-=2.625/d)*x+.984375}};
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const TR=new Map(),FN=[],FX=[],SC=[];
function A(el,at,d,props,e='out'){let m=TR.get(el);if(!m)TR.set(el,m={});for(const k in props){(m[k]=m[k]||[]).push({at,d,a:props[k][0],b:props[k][1],e:E[e]})}return el}
function F(at,d,fn,e='lin'){FN.push(t=>{const p=clamp((t-at)/d);fn(E[e](p),t-at,t)})}
function fx(src,at,v=.5){FX.push([src,+at.toFixed(3),v])}
const DEF={x:0,y:0,s:1,sx:1,sy:1,r:0,k:0};
function apply(t){
  for(const s of SC){const on=t>=s.a&&t<s.b;if(on!==s.on){s.el.style.display=on?'block':'none';s.on=on}}
  for(const [el,m] of TR){if(el._sc&&!el._sc.on)continue;const v={};
    for(const k in m){const L=m[k];if(!L.sorted){L.sort((a,b)=>a.at-b.at);L.sorted=1}let c=L[0];for(const q of L)if(q.at<=t)c=q;v[k]=c.a+(c.b-c.a)*c.e(clamp((t-c.at)/c.d))}
    const g=k=>k in v?v[k]:DEF[k];
    if('x'in v||'y'in v||'s'in v||'sx'in v||'sy'in v||'r'in v||'k'in v)el.style.transform=`translate(${g('x')}px,${g('y')}px) rotate(${g('r')}deg) skewX(${g('k')}deg) scale(${g('s')*g('sx')},${g('s')*g('sy')})`;
    if('o'in v)el.style.opacity=v.o;
    if('dash'in v){el.style.strokeDasharray='1 1.01';el.style.strokeDashoffset=1-v.dash;el.style.visibility=v.dash<.004?'hidden':'visible'}
    if('circ'in v)el.style.clipPath=v.circ>2300?'none':`circle(${v.circ}px at ${el._c[0]}px ${el._c[1]}px)`;
    if('wy'in v)el.style.clipPath=v.wy<=0?'none':`polygon(0 ${v.wy+(el._sl||0)*(v.wy/1920)}px,100% ${v.wy}px,100% 100%,0 100%)`;
    if('wx'in v)el.style.clipPath=v.wx>=100?'none':`inset(-20% ${100-v.wx}% -20% -5%)`;
  }
  for(const f of FN)f(t)}
let CUR=null;
function reg(el){el._sc=CUR;return el}
function scene(a,b,bg){const el=document.createElement('div');el.className='scene';el.style.background=bg;el.style.zIndex=SC.length+1;document.getElementById('root').appendChild(el);CUR={a,b,el,on:null};SC.push(CUR);el._sc=null;return el}
function box(p,x,y,w,h,css='',html=''){const e=document.createElement('div');e.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;${css}`;e.innerHTML=html;(p||CUR.el).appendChild(e);return reg(e)}
function svg(p,x,y,w,h,inner,css=''){return box(p,x,y,w,h,css,`<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="overflow:visible;display:block">${inner}</svg>`)}
const q=(e,s)=>{const r=e.querySelector(s);return reg(r)},qa=(e,s)=>[...e.querySelectorAll(s)].map(reg);
// текст: y — верх строки; fit — вписать в ширину
function T(txt,y,o={}){const e=document.createElement('div');const {size=90,font='Unbounded',w=900,color='#12301A',x=0,width=1080,align='center',fit=0,p,css='',split=0,lh=1.1}=o;
  e.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${width}px;text-align:${align};font:${w} ${size}px/${lh} '${font}';color:${color};white-space:nowrap;${css}`;
  (p||CUR.el).appendChild(e);reg(e);
  if(split){e.innerHTML='';for(const c of [...txt]){const s=document.createElement('span');s.className='ch';s.textContent=c===' '?'\u00a0':c;e.appendChild(s);reg(s)}e.ch=[...e.children]}else e.innerHTML=txt;
  if(fit)FITS.push(()=>{const r=document.createRange();r.selectNodeContents(e);const cw=r.getBoundingClientRect().width;if(cw>fit)e.style.fontSize=size*fit/cw+'px'});
  return e}
const FITS=[];
function rnd(i){const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)}
function shake(el,at,amp=16,d=.35){F(at,d,(p,dt,t)=>{if(t<at||t>at+d+.05)return;const k=(1-p)*amp;el.style.translate=`${Math.sin(p*38)*k}px ${Math.cos(p*31)*k}px`;if(p>=1)el.style.translate='0px 0px'})}
