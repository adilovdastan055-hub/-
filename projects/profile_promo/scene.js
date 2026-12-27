import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
const W=1080,H=1920,D2=Math.PI/180;
// ---------- ключи: монотонный кубический сплайн по кадрам референса (30 fps) ----------
function K(f,k){const n=k.length;if(f<=k[0][0])return k[0][1];if(f>=k[n-1][0])return k[n-1][1];
  let i=0;while(f>k[i+1][0])i++;const s=j=>(k[j+1][1]-k[j][1])/(k[j+1][0]-k[j][0]);
  const m=j=>{if(j==0||j==n-1)return 0;const a=s(j-1),b=s(j);return a*b<=0?0:2*a*b/(a+b)};
  const h=k[i+1][0]-k[i][0],t=(f-k[i][0])/h,t2=t*t,t3=t2*t;
  return (2*t3-3*t2+1)*k[i][1]+(t3-2*t2+t)*h*m(i)+(-2*t3+3*t2)*k[i+1][1]+(t3-t2)*h*m(i+1)}
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lin=(f,a,b)=>cl((f-a)/(b-a)),eo=t=>1-Math.pow(1-t,3),lerp=(a,b,t)=>a+(b-a)*t;
const T=(rows,j)=>rows.map(r=>[r[0],r[j]]);
let g,cv,R3,scene,cam,phone,tiles=[],rings=[],icon,carousel=[],pivotA,noise;
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
function rr(w,h,r){const s=new THREE.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,1.5*Math.PI);return s}
function rrGeo(w,h,r){const q=new THREE.ShapeGeometry(rr(w,h,r),24),p=q.attributes.position,u=q.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/w+.5,p.getY(i)/h+.5);return q}
const PW=4.72,PH=10,SW=4.5,SH=9.75,DEP=.52;
export async function setup(){
  await Promise.all([document.fonts.load('100px AD','тк'),document.fonts.load('700 30px Inter','М')]);
  cv=document.getElementById('c');cv.width=W;cv.height=H;g=cv.getContext('2d',{willReadFrequently:true});
  R3=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});R3.setSize(W,H,false);R3.setPixelRatio(1);
  scene=new THREE.Scene();const pm=new THREE.PMREMGenerator(R3);scene.environment=pm.fromScene(new RoomEnvironment(),.03).texture;
  cam=new THREE.PerspectiveCamera(35,W/H,.5,200);cam.position.z=9.6/Math.tan(17.5*D2);
  const L=new THREE.TextureLoader(),tx=async u=>{const t=await L.loadAsync(u);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
  // телефон
  phone=new THREE.Group();phone.rotation.order='ZXY';const inn=new THREE.Group();phone.add(inn);phone.inn=inn;
  const metal=new THREE.MeshStandardMaterial({color:0x7d818e,metalness:1,roughness:.3,envMapIntensity:1.25});
  const bg=new THREE.ExtrudeGeometry(rr(PW-.12,PH-.12,.72),{depth:DEP-.12,bevelEnabled:true,bevelThickness:.06,bevelSize:.06,bevelSegments:5,curveSegments:24});bg.translate(0,0,-DEP/2+.06);
  inn.add(new THREE.Mesh(bg,metal));
  const add=(geo,mat,x,y,z,ry=0)=>{const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.rotation.y=ry;inn.add(m);return m};
  add(rrGeo(PW-.1,PH-.1,.7),new THREE.MeshBasicMaterial({color:0x020203}),0,0,DEP/2+.004);
  add(rrGeo(SW,SH,.62),new THREE.MeshBasicMaterial({map:await tx('assets/screen.png')}),0,0,DEP/2+.012);
  const back=new THREE.MeshStandardMaterial({color:0x4a4049,metalness:.3,roughness:.5,envMapIntensity:.8});
  add(rrGeo(PW-.14,PH-.14,.7),back,0,0,-DEP/2-.004,Math.PI);
  const bump=new THREE.ExtrudeGeometry(rr(2,2,.5),{depth:.1,bevelEnabled:true,bevelThickness:.03,bevelSize:.03,bevelSegments:3});
  add(bump,back,1.15,3.75,-DEP/2,Math.PI);
  for(const [x,y] of [[1.6,4.2],[1.6,3.3],[.7,3.75]]){const o=new THREE.Mesh(new THREE.CylinderGeometry(.4,.4,.14,40),metal);o.rotation.x=Math.PI/2;o.position.set(x,y,-DEP/2-.17);inn.add(o);
    const l=new THREE.Mesh(new THREE.CylinderGeometry(.33,.33,.15,40),new THREE.MeshStandardMaterial({color:0x08080c,metalness:.6,roughness:.12}));l.rotation.x=Math.PI/2;l.position.set(x,y,-DEP/2-.175);inn.add(l)}
  {const c=mk(1024,160),q=c.getContext('2d');q.font='110px AD';q.textAlign='center';q.fillStyle='#cfc4cf';q.fillText('dastanadilov_',512,110);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;add(new THREE.PlaneGeometry(2.6,.41),new THREE.MeshBasicMaterial({map:t,transparent:true}),0,0,-DEP/2-.012,Math.PI)}
  const u2x=v=>(v/923-.5)*SW,v2y=v=>(.5-v/2000)*SH;
  for(let i=0;i<6;i++){const t=await tx(`assets/post${i}.jpg`);t.repeat.set(1,.88);t.offset.set(0,.02);const c=i%3,r=i/3|0,w=305/923*SW,h=360/2000*SH;
    const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:t,side:THREE.DoubleSide}));m.home=[u2x(153.5+c*308),v2y(1370+r*363)];tiles.push(m);inn.add(m)}
  pivotA=new THREE.Vector3(u2x(129),v2y(363),DEP/2);
  for(let i=0;i<9;i++){const m=new THREE.Mesh(new THREE.TorusGeometry(1,.011,8,90),new THREE.MeshBasicMaterial({color:0xff1408,transparent:true}));rings.push(m);inn.add(m)}
  scene.add(phone);
  const pl=(c,i,x,y,z)=>{const l=new THREE.PointLight(c,i,0,1.2);l.position.set(x,y,z);scene.add(l)};pl(0xff1020,60,-9,1,2);pl(0xff1020,60,9,-3,2);
  // иконка
  const it=mk(512,512);{const q=it.getContext('2d');const a=q.createLinearGradient(0,0,0,512);a.addColorStop(0,'#ff3b2e');a.addColorStop(.55,'#ff1a0c');a.addColorStop(1,'#ff2a08');q.fillStyle=a;q.fillRect(0,0,512,512);
    q.fillStyle='rgba(255,255,255,.07)';q.beginPath();q.ellipse(256,60,420,230,0,0,7);q.fill();
    q.font='370px AD';q.textAlign='center';q.fillStyle='#fff';q.shadowColor='#ffd0c0';q.shadowBlur=26;q.fillText('d',250,384);q.fillText('d',250,384)}
  const itx=new THREE.CanvasTexture(it);itx.colorSpace=THREE.SRGBColorSpace;itx.anisotropy=8;
  const mkIcon=()=>{const G=new THREE.Group();const e=new THREE.ExtrudeGeometry(rr(.94,.94,.24),{depth:.12,bevelEnabled:true,bevelThickness:.03,bevelSize:.03,bevelSegments:4,curveSegments:16});e.translate(0,0,-.06);
    G.add(new THREE.Mesh(e,new THREE.MeshStandardMaterial({color:0xc80c06,emissive:0xa00400,metalness:0,roughness:.45,envMapIntensity:.35})));
    const p=new THREE.Mesh(rrGeo(.95,.95,.24),new THREE.MeshBasicMaterial({map:itx,transparent:true}));p.position.z=.0915;G.add(p);scene.add(G);return G};
  icon=mkIcon();for(let i=0;i<16;i++)carousel.push(mkIcon());
}
const px=(o,x,y,z=0)=>o.position.set((x-W/2)/100,(H/2-y)/100,z);
//        кадр pivot  X   Y    rx   ry   rz    scale
const PH_K=[[0,0,650,-60,40,-470,80,.44],[8,0,600,250,35,-430,55,.43],[15,0,560,480,25,-400,30,.42],[22,0,540,800,15,-352,14,.42],[25,0,540,880,4,-325,44,.42],[28,0,540,935,0,-235,18,.42],[31,0,540,950,0,-185,7,.42],[35,0,540,952,4,-95,6,.42],[39,0,540,955,2,-36,4,.42],[45,0,540,957,0,-2,0,.42],[50,0,540,957,0,0,0,.425],[54.5,0,540,952,0,0,0,.6],[58,0,540,952,-1,0,0,.64],[61,0,540,948,-4,1,0,.68],[66,0,555,930,-14,6,-3,.97],[70,0,570,925,-22,11,-6,1.14],[74,0,573,922,-22,11,-6,1.17],[78.5,.55,300,770,-17,4,14,1.4],[82,1,110,630,-12,0,29,1.98],[87,1,88,640,-10,0,33,2.12],[95,1,70,592,-9,0,32,2.28],[97.5,1,150,588,-9,0,23,2.3],[100,1,290,625,-9,3,6,2.4],[103,1,430,770,-8,6,-12,2.6],[106,1,435,800,-7,7,-17,2.65],[110,1,433,806,-5,7,-16,2.72],[112,1,420,815,0,6,-13,2.95],[115,1,430,840,8,3,-6,3.8],[118,1,485,915,40,-4,-4,3.5],[121,1,528,935,66,-8,-3,2.95],[130,1,545,915,68,-9,-3,2.95],[140,1,552,870,67,-9,-3,3.02],[153,1,558,845,66,-9,-3,3.08]];
const IC_K=[[126.5,540,960,.2,-80,8],[130,515,1130,1.8,-35,6],[133,505,1200,2.6,-12,5],[137,500,1222,2.8,-4,4],[153,515,1200,2.95,6,4]]; // x y size ry rz
const IB_K=[[153,540,975,.3,-560,30],[157,535,950,1.75,-385,14],[160,540,955,2.6,-270,6],[163,540,955,3.4,-105,3],[166,540,957,3.7,-42,0],[172,540,958,3.85,-8,0],[190,540,958,4.15,2,-1],[202,540,958,4.3,10,-2],[205,540,958,4.2,38,-3],[208,540,958,4,84,-3],[211,540,958,3.4,180,-3],[214,540,958,2.5,272,-3],[217,540,958,1.6,340,-3]];
function setIcon(o,k,f){px(o,K(f,T(k,1)),K(f,T(k,2)),0);o.scale.setScalar(Math.max(.001,K(f,T(k,3))));o.rotation.set(0,K(f,T(k,4))*D2,K(f,T(k,5))*D2,'ZYX')}
function radial(x,y,r,st){const a=g.createRadialGradient(x,y,0,x,y,r);st.forEach(([o,c])=>a.addColorStop(o,c));g.fillStyle=a;g.fillRect(0,0,W,H)}
function put3(bloom,al=1){R3.render(scene,cam);const e=R3.domElement;g.save();g.globalAlpha=al;g.drawImage(e,0,0);
  g.globalCompositeOperation='lighter';g.globalAlpha=bloom*al;bl.clearRect(0,0,270,480);bl.drawImage(e,0,0,270,480);g.filter='blur(16px)';g.drawImage(bl.canvas,0,0,W,H);g.restore()}
const bl=mk(270,480).getContext('2d');
function sceneA(f){
  const d=K(f,[[50,0],[70,1],[90,1.3],[125,1.15]]);const c=(a,b,c)=>`rgb(${a*(1-d*.55)|0},${b},${c*(1-d*.4)|0})`;
  g.fillStyle='#000';g.fillRect(0,0,W,H);radial(540,900,1080,[[0,c(150,2,18)],[.25,c(122,1,16)],[.55,c(62,0,12)],[.85,c(22,0,8)],[1,c(8,0,5)]]);
  icon.visible=f>=126.5;carousel.forEach(c=>c.visible=false);phone.visible=true;
  const v=j=>K(f,T(PH_K,j)),p=v(1),s=v(7);phone.rotation.set(v(4)*D2,v(5)*D2,v(6)*D2,'ZXY');phone.scale.setScalar(s);px(phone,v(2),v(3));
  phone.inn.position.copy(pivotA).multiplyScalar(-p);
  const pop=K(f,[[59.5,0],[64,.45],[70,1.08],[95,1],[103,.5],[113,.5],[121,1.3],[153,1.36]]);
  tiles.forEach((m,i)=>{const cx=i%3-1,r=i/3|0,q=pop;m.position.set(m.home[0]*(1+.42*q),-2.85+(m.home[1]+2.85)*(1+.42*q)+.25*q,DEP/2+.02+q*(1.05+.12*Math.sin(i*2.1)));m.scale.setScalar(1+.4*q);m.rotation.set(0,cx*.05*q,0)});
  rings.forEach((m,i)=>{const t=eo(lin(f,118.5+i*1.5,126+i*1.7));m.visible=t>0;m.material.opacity=t;const w=Math.sin(f*.07+i*.8)*.035;
    m.position.set(pivotA.x+w,pivotA.y+w*.7,pivotA.z+.05+t*i*.07);m.scale.setScalar(lerp(.44,.53+.13*Math.sin(i/8*Math.PI)+i*.026,t));m.rotation.set(.05*Math.sin(i+f*.05),.06*Math.cos(i*1.7+f*.05),0)});
  setIcon(icon,IC_K,f);put3(.42)}
let patt;
function sceneB(f){
  g.fillStyle='#000';g.fillRect(0,0,W,H);radial(540,955,1060,[[0,'#f80800'],[.22,'#dc0300'],[.5,'#8d0004'],[.78,'#360006'],[1,'#0d0006']]);
  const a=lin(f,162,170)*.5;if(a>0){g.save();g.globalAlpha=a;g.translate(540,960);g.rotate(-13*D2);g.font='265px AD';g.lineWidth=3;g.strokeStyle='#ff2a1c';
    for(let r=-6;r<=6;r++){const s='DASTANADILOV_ ';const w=g.measureText(s).width;const o=((r*430+(r%2?1:-1)*(f-160)*1.6)%w+w)%w;for(let x=-w*1.5;x<w*1.5;x+=w)g.strokeText(s,x+o-w/2,r*262+60)}g.restore()}
  phone.visible=false;icon.visible=true;setIcon(icon,IB_K,f);
  const A=lin(f,161,168)*(1-lin(f,204,209));carousel.forEach((c,i)=>{c.visible=A>0;const th=(i/16)*Math.PI*2+(f-160)*.034;px(c,540+Math.sin(th)*445*(.6+.4*A),955+(i%2?48:-48)+Math.cos(th)*18,-3+Math.cos(th)*2.2);c.scale.setScalar(.62*A+.001);c.rotation.set(0,th,0)});
  put3(.4)}
// ---------- буквы ----------
const G1=mk(270,480).getContext('2d'),G2=mk(270,480).getContext('2d');
const FN=s=>`${s}px AD`;
function word(txt,o){const {x,y,size,color,rot=0,t0=-99,st=1.1,du=5,fx=70,fy=0,fr=-18,fb=16,glow,gcol,align='left',f,out,sc=1,al=1}=o;
  g.save();g.translate(x,y);g.rotate(rot*D2);g.scale(sc,sc);g.font=FN(size);const w=g.measureText(txt).width;if(align=='center')g.translate(-w/2,0);g.fillStyle=color;
  const L=[];for(let i=0;i<txt.length;i++){let t=eo(lin(f,t0+i*st,t0+i*st+du)),a=t;let b=(1-t)*fb,dx=(1-t)*fx,dy=(1-t)*fy,r=(1-t)*fr;
    if(out){const q=lin(f,out.t0+(out.rev?txt.length-1-i:i)*out.st,out.t0+(out.rev?txt.length-1-i:i)*out.st+out.du);a*=1-q;b+=q*14}
    if(a>.004)L.push([txt[i],g.measureText(txt.slice(0,i+1)).width-g.measureText(txt[i]).width,a*al,b,dx,dy,r])}
  const draw=(g,eb,am,k=1)=>L.forEach(([c,X,a,b,dx,dy,r])=>{g.save();g.globalAlpha=a*am;const B=(b+eb)*k;if(B>.3)g.filter=`blur(${B}px)`;const cw=g.measureText(c).width/2;g.translate(X+cw+dx,dy-size*.27);g.rotate(r*D2);g.fillText(c,-cw,size*.27);g.restore()});
  if(glow){ // свечение считается в 1/4 разрешения
    const M=g.getTransform();G1.setTransform(1,0,0,1,0,0);G1.clearRect(0,0,270,480);G1.setTransform(M.a/4,M.b/4,M.c/4,M.d/4,M.e/4,M.f/4);G1.font=g.font;G1.fillStyle=gcol;draw(G1,0,1,.25);
    g.save();g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='lighter';
    for(const [k,a] of [[.26,.75],[.1,.8]]){G2.clearRect(0,0,270,480);G2.filter=`blur(${size*k*glow/4}px)`;G2.drawImage(G1.canvas,0,0);g.globalAlpha=a;g.drawImage(G2.canvas,0,0,W,H)}g.restore()}
  draw(g,0,1);g.restore();return w}
const INK='#262624',RED='#ff0f0a';
function paper(f){g.fillStyle='#fff';g.fillRect(0,0,W,H);radial(540,900,1250,[[0,'#f5f4f1'],[.45,'#eceae6'],[.75,'#d9d6d1'],[1,'#bfbbb6']])}
function sceneC(f){
  // маска-«пилюля»
  const ph=K(f,[[262.3,1960],[264,1450],[266,640],[268,372],[272,360],[275.5,372],[277,620],[278.5,1750],[279.6,1960]]),pw=K(f,[[262.3,1100],[264,1100],[268,1072],[276,1072],[279,1120]]);
  g.fillStyle='#000';g.fillRect(0,0,W,H);g.save();if(ph<1950){g.beginPath();g.roundRect(540-pw/2,960-ph/2,pw,ph,Math.min(ph/2,K(f,[[262.5,0],[264,40],[266,170],[268,190],[276,190],[278,50],[279.5,0]])));g.clip()}
  paper(f);
  if(f<225){const q=lin(f,215.8,220.5),r=lerp(120,1500,eo(q));g.save();g.globalAlpha=1-lin(f,217.5,224);radial(540,950,r+300,[[0,'#fff'],[r/(r+300),'#fff'],[1,'rgba(255,255,255,0)']]);g.restore()}
  if(f<280){ // твоя / реклама / не продаёт?
    const sh=K(f,[[217,228],[224,205],[232,150],[240,110],[250,50],[262,0]]),sx=K(f,[[217,135],[224,120],[232,88],[240,66],[250,30],[262,0],[264,-14],[266,-140],[268,-265],[270,-420],[272,-560],[274,-790],[276.5,-1100],[278,-1700]]),z=K(f,[[262,1],[266,1.24],[276,1.3]]);
    g.save();g.translate(540+sx,960+sh);g.scale(z,z);g.translate(-540,-960);
    word('твоя',{x:204,y:838,size:165,color:INK,rot:K(f,[[218,-21],[224,-16],[232,-10],[262,-5.5]]),t0:216.8,st:1,du:4.5,fx:50,fy:-20,fr:-35,f});
    const bt=eo(lin(f,230.5,235.5));if(bt>0){g.save();g.translate(540,942);g.rotate(K(f,[[230,-10],[236,-6],[262,-.4]])*D2);
      const bw=690,L=lerp(60,-345,bt),Rr=lerp(190,345,bt);g.globalAlpha=cl(bt*1.6);g.filter=bt<1?`blur(${(1-bt)*12}px)`:'none';g.fillStyle='#070707';g.fillRect(L,-79,Rr-L,160);g.filter='none';
      g.beginPath();g.rect(L,-79,Rr-L,160);g.clip();word('реклама',{x:0,y:45,size:141,color:'#fff',align:'center',t0:231,st:.45,du:4,fx:90,fr:0,f});g.restore()}
    word('не',{x:62,y:1146,size:178,color:RED,rot:K(f,[[240,3],[246,0]]),t0:239.6,st:.9,du:4,fx:170,fr:0,fb:26,f});
    word('продаёт?',{x:330,y:1130,size:131,color:INK,rot:K(f,[[248,14],[254,7],[262,5]]),t0:247,st:.6,du:4.5,fx:46,fy:50,fr:24,f});g.restore()}
  if(f>262){const r=K(f,[[264,2010],[266,1885],[268,1776],[270,1650],[272,1520],[274,1190],[276,965],[278,718],[280,495],[282,372],[284,300],[286,232],[290,178],[294,136],[301,106]]);
    g.save();g.font=FN(206);const w=g.measureText('Бывает.').width;const bb=K(f,[[270,8],[277,7],[279,3],[282,0]]);if(bb>.3)g.filter=`blur(${bb}px)`;g.fillStyle=INK;g.fillText('Бывает.',r-w,1040);g.restore()}
  if(f>278){const x=K(f,[[279,640],[282,500],[284,430],[286,376],[290,320],[301,292]]);
    word('тогда',{x,y:K(f,[[279,748],[301,775]]),size:150,color:INK,rot:K(f,[[279,-16],[290,-7],[301,-4.5]]),t0:278,st:.7,du:5,fx:60,fy:-26,fr:-24,f});
    word('я сделаю',{x:x-22,y:K(f,[[286,905],[301,934]]),size:140,color:INK,rot:K(f,[[285,-7],[292,-1],[301,1]]),t0:284.3,st:.55,du:4.5,fx:70,fr:-10,f});
    const e=lin(f,288.5,293);if(e>0)word('рилс',{x:x-30,y:K(f,[[288.5,1640],[290,1560],[292,1440],[294,1325],[296,1284],[301,1258]]),size:206,color:RED,rot:K(f,[[288,-9],[295,-3],[301,-1.5]]),t0:-99,f,al:cl(e*1.6),sc:lerp(.86,1,eo(e))})}
  g.restore();
}
const DR=[[.07,40,0],[.2,80,2],[.33,45,5],[.46,115,1],[.58,55,4],[.7,90,3],[.84,40,6],[.95,70,2]];
function sceneD(f){
  g.fillStyle='#020203';g.fillRect(0,0,W,H);
  const GW={glow:1.1,gcol:'#fff',color:'#fff'},GR={glow:1,gcol:'#ff0800'};
  if(f<322)word('РИЛС',{x:540,y:K(f,[[301,1190],[303,1110],[306,1052],[310,1035],[320,1032]]),align:'center',size:228,color:'#ff160c',...GR,f,sc:K(f,[[301,.9],[304,1.02],[308,1]]),out:{t0:315,st:1.1,du:3,rev:true}});
  if(f>313){const fly=lin(f,371.5,380),q=fly*fly*(3-2*fly),dx=K(f,[[314,232],[330,205],[345,140],[357,100],[371,66],[375,20],[379,-230]]),dy=K(f,[[314,0],[324,0],[345,-85],[362,-130],[371,-150],[375,-215],[380,-520]]),al=1-lin(f,375.8,380);
    g.save();g.translate(dx,dy);if(q>0)g.filter='none';
    const o={f,al};const pop=lin(f,313.5,316);if(pop>0)word('что',{...GW,...o,x:0,y:975,size:128,al:al*pop,sc:lerp(1.12,1,eo(pop))});
    word('цепляет',{...GW,...o,x:0,y:1128,size:118,t0:321.5,st:.6,du:4,fx:50,fy:14,fr:10});
    word('с первой',{...GW,...o,x:0,y:1262,size:122,t0:353.5,st:.35,du:3,fx:0,fy:44,fr:0});
    if(f>361){g.font=FN(172);const w=g.measureText('СЕКУНДЫ').width,G=g.createLinearGradient(0,0,w,0);G.addColorStop(0,'#ff5a12');G.addColorStop(.5,'#ff2e0c');G.addColorStop(1,'#ff140a');
      const bx=8,by=1432;g.save();g.globalAlpha=al;DR.forEach(([u,l,d])=>{const t=lin(f,366+d*.5,376+d*.5),L=l*t*t*(3-2*t);if(L<2)return;const X=bx+u*w;for(const [lw,c,b] of [[22,'rgba(255,8,0,.5)',14],[9,'#ff1c0a',0]]){g.save();if(b)g.filter=`blur(${b}px)`;g.strokeStyle=c;g.lineCap='round';g.lineWidth=lw;g.beginPath();g.moveTo(X,by-14);g.lineTo(X,by+L);g.stroke();g.fillStyle=c;g.beginPath();g.ellipse(X,by+L,lw*.75,lw*1.1,0,0,7);g.fill();g.restore()}});g.restore();
      word('СЕКУНДЫ',{...o,...GR,color:G,x:bx,y:by,size:172,t0:362,st:.75,du:4,fx:30,fy:-70,fr:-16})}
    g.restore();
    DR.forEach(([u,l,d],i)=>{const t=f-(373+d*.4);if(t<0||i%2)return;const y=1330+t*18+t*t*5.2,a=1-lin(f,379,383);if(a<=0)return;g.save();g.globalAlpha=a;g.fillStyle='#ff160a';g.shadowColor='#ff0800';g.shadowBlur=30;g.beginPath();g.ellipse(90+u*760,y,8,17,0,0,7);g.fill();g.restore()})}
  if(f>378&&f<419){const fd=1-lin(f,412.5,417),o={f,...GR,color:'#ff4a22',al:fd};const S=[['скролл',92,378.2,985],['под',64,382,990],['замком',92,387,985]];let tot=0;const ws=S.map(s=>{g.font=FN(s[1]);const w=g.measureText(s[0]).width;return w});tot=ws[0]+ws[1]+ws[2]+36;
    const k=930/tot;g.save();g.translate(540+K(f,[[378,150],[381,95],[384,36],[388,0]]),980+K(f,[[378,215],[381,120],[384,38],[388,0]]));const z=k*K(f,[[380,.99],[412,1.01],[417,1.12]]);g.scale(z,z);g.translate(-tot/2,-980);let x=0;const Bq=lin(f,412,417)*16;
    S.forEach((s,i)=>{word(s[0],{...o,x,y:s[3]+K(f,[[380,16],[400,0]]),size:s[1],rot:K(f,[[s[2],i?13:9],[s[2]+7,i==1?3:0]]),t0:s[2],st:.3,du:4,fx:26,fy:34,fr:16,fb:10+Bq});x+=ws[i]+18});g.restore();
    bars(f)}
  if(f>413.5){const q=lin(f,413.5,425),e=eo(q),bb=(1-e)*44;g.font=FN(100);const w1=g.measureText('dastanadilov_').width,s=96600/w1;const w=g.measureText('dastanadilov').width*s/100;const x0=57,y=1000,al=lin(f,413.5,416);
    g.save();g.translate(540,960);const z=lerp(1.03,1,e)*K(f,[[423,1],[450,1.012]]);g.scale(z,lerp(1.12,1,e)*z);g.translate(-540,-960);
    word('dastanadilov',{f:9999,x:x0,y,size:s,...GW,glow:lerp(1.7,1.3,e),fb:0,al});if(bb>1){g.save();g.globalAlpha=al;g.filter=`blur(${bb}px)`;g.font=FN(s);g.lineWidth=bb*1.6;g.strokeStyle='#fff';g.strokeText('dastanadilov',x0,y);g.restore()}
    word('_',{f:9999,x:x0+w,y,size:s,...GR,color:'#ff2a20',al});
    g.save();g.globalAlpha=al*.95;g.font='600 33px Montserrat';g.letterSpacing='13px';g.textAlign='center';g.fillStyle='#fff';if(bb>.5)g.filter=`blur(${bb*.6}px)`;g.shadowColor='rgba(255,255,255,.7)';g.shadowBlur=12;g.fillText('СЪЁМКА  ·  AI-КОНТЕНТ',546,1092);g.restore();g.restore()}}
const lay=mk(W,H).getContext('2d');
function barsFull(){const f=405;const main=g;g=lay;g.clearRect(0,0,W,H);for(let i=0;i<6;i++){const b=-540+i*216+(i-2.5)*6+0,u=b/540,t=eo(lin(f,393+[0,1.2,2.4,.6,1.8,1][i],397.5+[0,1.2,2.4,.6,1.8,1][i]));if(t<=0)continue;const o=lin(f,411.5,416.5),up=i%2==0;if(o>=1)continue;
    const X=540+b,bow=u*70,wd=1-o*.6;g.save();const h=t*1960;g.beginPath();up?g.rect(0,-20,W,h):g.rect(0,1940-h,W,h);
    g.clip();
    const seg=(dx,lw,c,bl=0)=>{g.save();if(bl)g.filter=`blur(${bl}px)`;g.strokeStyle=c;g.lineWidth=lw*wd*1.14;g.beginPath();g.moveTo(X-bow*.55+dx,-40);g.quadraticCurveTo(X+bow*1.45+dx,960,X-bow*.55+dx,1960);g.stroke();g.restore()};
    seg(26,54,'rgba(0,0,0,.8)',10);seg(0,62,'#20252d');seg(-7,46,'#39414d',3);seg(16,20,'#59626f',5);seg(-12,24,'#8b98a8',5);seg(-13,12,'#dfe8f0',2.5);seg(-13,6,'#ffffff',1);seg(-30,3,'#0a0c10');
    g.save();g.globalCompositeOperation='source-atop';const R=g.createRadialGradient(540,970,20,540,970,365);R.addColorStop(0,'rgba(255,20,10,.4)');R.addColorStop(1,'rgba(255,20,10,0)');g.fillStyle=R;g.fillRect(X-90,600,180,740);g.restore();g.restore()}
  g=main}
let full;const bm=mk(W,H).getContext('2d');
function bars(f){if(f<393||f>=416.5)return;if(!full){barsFull();full=lay.canvas}
  bm.globalCompositeOperation='source-over';bm.clearRect(0,0,W,H);
  if(f>400)bm.drawImage(full,0,0);else for(let i=0;i<6;i++){const X=(i*216+(i-2.5)*6)|0,d=[0,1.2,2.4,.6,1.8,1][i],h=Math.round(eo(lin(f,393+d,397.5+d))*H);if(h<1)continue;const x=Math.max(0,X-111),w=Math.min(W,X+111)-x,y=i%2?H-h:0;bm.drawImage(full,x,y,w,h,x,y,w,h)}
  const o=lin(f,411.5,416.5);if(o>0){bm.globalCompositeOperation='destination-in';const G=bm.createLinearGradient(0,0,0,H);for(let i=0;i<=16;i++){const p=Math.abs(Math.sin(i/16*Math.PI*2));G.addColorStop(i/16,`rgba(0,0,0,${cl(1-o*1.9+p*o*1.25)*(1-o*o)})`)}bm.fillStyle=G;bm.fillRect(0,0,W,H)}
  g.drawImage(bm.canvas,0,0)}
function draw(f){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter='none';g.globalCompositeOperation='source-over';
  if(f<151)sceneA(f);else if(f<154){sceneA(f);const s=mix.getContext('2d');s.drawImage(cv,0,0);sceneB(f);g.globalAlpha=1-lin(f,151,154);g.drawImage(mix,0,0);g.globalAlpha=1}
  else if(f<217)sceneB(f);else if(f<301.5)sceneC(f);else sceneD(f);
  if(f>=214.5&&f<217){const q=lin(f,214.5,217);g.save();g.globalAlpha=q;radial(540,950,300+q*1300,[[0,'#fff'],[.6,'#fff'],[1,'rgba(255,255,255,0)']]);g.restore()}}
const mix=mk(W,H);const cuts=[217,301.5];let acc,ns;
// усреднение подкадров = motion blur, затем дизеринг против полос на градиентах
export function frame(f,sub,q=.97,shut=.55){if(sub<=1){draw(f);return cv.toDataURL('image/jpeg',q)}
  const N=W*H*4;acc??=new Float32Array(N);acc.fill(0);if(!ns){ns=new Float32Array(1<<20);for(let i=0;i<ns.length;i++)ns[i]=(Math.random()+Math.random()-1)*2.6}
  for(let k=0;k<sub;k++){let t=f+(k/sub)*shut;for(const c of cuts)if(f<c&&t>=c)t=c-.001;draw(t);const d=g.getImageData(0,0,W,H).data;for(let i=0;i<N;i++)acc[i]+=d[i]}
  const o=g.createImageData(W,H),d=o.data;let r=(Math.random()*ns.length)|0;for(let i=0;i<N;i+=4){const n=ns[(r+(i>>2)*7)&1048575]+.5;d[i]=acc[i]/sub+n;d[i+1]=acc[i+1]/sub+n;d[i+2]=acc[i+2]/sub+n;d[i+3]=255}
  g.setTransform(1,0,0,1,0,0);g.putImageData(o,0,0);return cv.toDataURL('image/jpeg',q)}
