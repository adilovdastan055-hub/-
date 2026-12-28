const INK='#12301A',DEEP='#1D4A2A',LEAF='#4B9D48',LIME='#8FD45C',CREAM='#F7EFD2',OR='#FF6A1A',SUN='#FFC61A',BLUE='#1D3FB5',SKY='#BFE3F2',W='#fff';
const L='../../tools/sfx/',M='../../tools/lifesim/sfx/';   // k: — библиотека коротких, s: — смысловые
const mark=(cols,cls='lf')=>MARK.map((m,i)=>`<path class="${cls}" d="${m.d}" fill="${cols?cols[i]:m.c}"/>`).join('');
const markSvg=(p,x,y,s,cols)=>box(p,x,y,s,s,'',`<svg viewBox="0 0 400 400" width="${s}" height="${s}" style="overflow:visible">${mark(cols)}</svg>`);
const pop=(e,at,d=.45,r=0)=>A(A(e,at,d,{s:[0,1],r:[r,0]},'big'),at,.08,{o:[0,1]});
const rise=(e,at,d=.5,y=90)=>A(A(e,at,d,{y:[y,0]},'expo'),at,.18,{o:[0,1]});
const circIn=(sc,at,x,y,d=.6)=>{sc._c=[x,y];sc._sc=SC.find(s=>s.el===sc);A(sc,at,d,{circ:[0,2400]},'io')};
const wipeUp=(sc,at,d=.55,sl=260)=>{sc._sl=sl;sc._sc=SC.find(s=>s.el===sc);A(sc,at,d,{wy:[1920,0]},'io')};
const bgMark=(sc,x,y,s,col,op,sp=9)=>{const m=markSvg(sc,x,y,s,[col,col,col]);m.style.opacity=op;F(0,1,(p,dt,t)=>{m.style.rotate=t*sp+'deg'});return m};
let s,z;

/* ───── 1. ХУК: 100 000 ₸ ───── */
s=scene(0,4.75,DEEP);bgMark(s,-260,120,1600,'#25583410'.slice(0,7),1,8);
const coin=(i,r)=>`<g><circle r="${r}" cx="${r}" cy="${r}" fill="#D99300"/><circle r="${r-7}" cx="${r}" cy="${r-3}" fill="${SUN}"/><circle r="${r*.68}" cx="${r}" cy="${r-3}" fill="none" stroke="#E8A600" stroke-width="6"/><text x="${r}" y="${r*1.3}" text-anchor="middle" font-size="${r*.85}" fill="#B87900">₸</text></g>`;
z=T('ХОТИТЕ',300,{size:120,color:W,split:1,fit:900});z.ch.forEach((c,i)=>A(A(c,.08+i*.045,.5,{y:[170,0],r:[i%2?25:-25,0]},'big'),.08+i*.045,.05,{o:[0,1]}));fx('text_bubble',.12,.55);fx('text_pop',.24,.5);
z=T('ВЫИГРАТЬ?',440,{size:150,color:LIME,fit:930});A(A(z,.5,.4,{s:[2.6,1],r:[-6,0]},'expo'),.5,.1,{o:[0,1]});fx('impact_punch',.55,.6);shake(s,.6,14);
const cash=box(s,70,700,940,300,`background:${SUN};border-radius:44px;display:flex;align-items:center;justify-content:center`);
A(A(cash,1.1,.55,{sx:[0,1],r:[5,-3]},'big'),1.1,.05,{o:[0,1]});fx('whoosh_slide',1.15,.4);
cash.innerHTML=`<div id="cash" style="font:900 122px/1 Unbounded;color:${INK};white-space:nowrap;letter-spacing:-6px">0 ₸</div>`;const cn=cash.firstChild;
F(1.35,1.25,p=>{cn.textContent=(Math.round(p*100)*1000).toString().replace(/\B(?=(\d{3})+$)/g,' ')+' ₸'},'io');fx('s:data-countup-medium',1.36,.55);
A(cash,2.6,.5,{s:[1.16,1]},'spring');fx('s:money-register',2.55,.8);fx('s:boom-hit-medium',2.6,.35);shake(s,2.6,18);
for(let i=0;i<46;i++){const r=44+rnd(i)*26,row=Math.floor(i/11),x=(i%11)*98-20+(row%2)*46+rnd(i+90)*22,yF=1840-row*78-rnd(i+7)*18,at=2.3+row*.2+rnd(i+3)*.42;
  const c=svg(s,x,0,r*2,r*2,coin(i,r));F(at,.75,(p,dt)=>{c.style.transform=`translateY(${-200+(yF+200)*E.bounce(p)}px) rotate(${(1-p)*300*(rnd(i+5)-.5)}deg) scaleX(${p>=1?1:Math.max(.25,Math.abs(Math.cos(p*9+i)))})`;c.style.opacity=dt<0?0:1})}
fx('s:money-coins-pour',2.62,.7);fx('s:money-coin-stack',3.05,.5);fx('s:money-coin-drop',3.4,.45);
z=T('+ ЦЕННЫЕ ПОДАРКИ',1080,{size:74,color:W,fit:900});A(z,3.05,.45,{wx:[0,100]},'expo');fx('chime_glock',3.1,.45);
const gift=(c1,c2)=>`<rect x="14" y="80" width="192" height="140" rx="14" fill="${c1}"/><rect x="92" y="80" width="36" height="140" fill="${c2}"/><g class="lid"><rect x="0" y="48" width="220" height="50" rx="12" fill="${c1}"/><rect x="0" y="86" width="220" height="12" fill="#0002"/><rect x="92" y="48" width="36" height="50" fill="${c2}"/><path d="M110 48C60-20 10 10 40 40 60 56 110 48 110 48ZM110 48C160-20 210 10 180 40 160 56 110 48 110 48Z" fill="${c2}"/></g>`;
[[OR,CREAM],[LIME,INK],[CREAM,OR]].forEach((c,i)=>{const g=svg(s,150+i*280,1200,220,220,gift(...c));pop(g,3.3+i*.13,.5,-20);A(q(g,'.lid'),3.75+i*.1,.5,{y:[0,-26],r:[0,-12+i*12]},'spring');fx(['text_pluck','text_pluck2','text_bong'][i],3.32+i*.13,.5)});

/* ───── 2. ЭКО-КОНКУРС ───── */
const t2=4.2;s=scene(t2,9,CREAM);circIn(s,t2,540,860);fx('s:whoosh-medium-soft',t2+.15,.6);fx('whoosh_space',t2+.25,.35);bgMark(s,-420,-560,1500,'#EFE4BC',1,10);bgMark(s,420,1250,1100,'#EFE4BC',1,-10);
const w1=T('ЭК',430,{size:334,color:DEEP,align:'left',x:75,css:'letter-spacing:-12px'});
A(A(w1,t2+.4,.55,{y:[-420,0]},'bounce'),t2+.4,.05,{o:[0,1]});fx('text_drop',t2+.62,.6);
const O=markSvg(s,694,450,318);[[0,-500,-500],[1,-700,500],[2,600,500]].forEach(([i,x,y],k)=>{const l=qa(O,'.lf')[i];A(A(l,t2+.8+k*.17,.5,{x:[x,0],y:[y,0],r:[200,0]},'expo'),t2+.8+k*.17,.05,{o:[0,1]});fx(['glass_1','glass_2','text_pluck'][k],t2+.98+k*.17,.6)});
A(O,t2+1.55,.9,{r:[0,360]},'io');fx('s:move-spin',t2+1.5,.4);fx('chime_success',t2+2.05,.4);
z=T('КОНКУРС',830,{size:220,color:LEAF,split:1,fit:930});z.ch.forEach((c,i)=>{const a=t2+1.45+i*.06;A(A(c,a,.45,{y:[200,0],sy:[.2,1]},'big'),a,.05,{o:[0,1]});fx(i%2?'type_click':'type_tick2',a+.05,.5)});
z=T('организаторы',1120,{size:44,font:'Rubik',w:600,color:LEAF});rise(z,t2+2.2);
[['@ur7.oral',OR,-3],['@tazaoral',BLUE,3]].forEach(([n,c,r],i)=>{const b=box(s,i?250:90,1195+i*170,740,140,`background:${c};border-radius:70px;color:#fff;font:700 84px/136px Rubik;text-align:center`,n);const a=t2+2.35+i*.35;A(A(b,a,.6,{x:[i?1000:-1000,0],r:[i?20:-20,r]},'back'),a,.05,{o:[0,1]});fx(i?'whoosh_clean':'whoosh_whip',a+.1,.4);fx(i?'text_max2':'text_max',a+.32,.45)});

/* ───── 3. СПОНСОРЫ ───── */
const t3=8.45;s=scene(t3,14.1,INK);wipeUp(s,t3);bgMark(s,-200,1050,1300,'#173B22',1,8);fx('s:foley-fabric-slide',t3+.05,.7);fx('whoosh_fast',t3+.2,.35);
z=T('ПОДАРКИ ОТ',250,{size:92,color:W,fit:900});A(z,t3+.4,.45,{wx:[0,100]},'expo');fx('s:props-box-open',t3+.4,.6);
z=T('НАШИХ СПОНСОРОВ',365,{size:92,color:SUN,fit:900});A(z,t3+.6,.45,{wx:[0,100]},'expo');
const card=(i,bg)=>box(s,70,530+i*245,940,220,`background:${bg};border-radius:36px;overflow:hidden`);
{ // ARYSTAN — буквы падают, как книги на полку
 const a=t3+1,c=card(0,OR);A(A(c,a,.45,{x:[-1100,0]},'expo'),a,.02,{o:[0,1]});fx('s:foley-card-slide',a+.05,.7);
 const x=T('ARYSTAN',30,{p:c,width:940,size:112,color:W,split:1,fit:840});x.ch.forEach((h,i)=>{A(A(h,a+.2+i*.05,.5,{y:[-220,0],r:[-30,0]},'bounce'),a+.2+i*.05,.02,{o:[0,1]})});fx('s:foley-wood-touch',a+.38,.7);fx('text_bong',a+.55,.5);
 const y=T('BILIM ACADEMY',152,{p:c,width:940,size:40,font:'Montserrat',w:800,color:INK,css:'letter-spacing:14px'});rise(y,a+.6,.4,50)}
{ // ALLO MOBILE — вибрирует, как звонок
 const a=t3+1.95,c=card(1,CREAM);A(A(c,a,.45,{x:[1100,0]},'expo'),a,.02,{o:[0,1]});fx('whoosh_clean',a+.05,.35);
 const x=T('ALLO <span style="color:#4B9D48">MOBILE</span>',52,{p:c,width:940,size:100,font:'Rubik',w:900,color:INK,fit:840});F(a+.3,.85,(p,dt)=>{x.style.transform=p>0&&p<1?`rotate(${Math.sin(dt*70)*3*(dt%.45<.28?1:0)}deg) scale(1.03)`:'none'});fx('s:notification-success-ding-ding',a+.3,.7);
 [0,1,2].forEach(i=>{const r=box(c,470-60,110-60,120,120,`border:6px solid ${LEAF};border-radius:50%`);A(A(r,a+.3+i*.22,.7,{s:[.3,8]},'out'),a+.3+i*.22,.7,{o:[.5,0]})})}
{ // KIBER ONE — печать с курсором и глитчем
 const a=t3+2.9,c=card(2,BLUE);A(A(c,a,.35,{sy:[0,1]},'expo'),a,.02,{o:[0,1]});fx('s:mechanical-switch-heavy',a,.6);
 const x=T('',50,{p:c,width:940,size:108,color:W,fit:0});const f='KIBER ONE';F(a+.2,.65,(p,dt)=>{const n=Math.floor(p*9);x.innerHTML='<span style="color:#8FD45C">&gt;</span>'+f.slice(0,n)+`<span style="opacity:${dt%.4<.2?1:0};color:#8FD45C">_</span>`;x.style.textShadow=p>=1&&dt<.95?`${Math.sin(dt*90)*14}px 0 #FF6A1A,${-Math.sin(dt*70)*14}px 0 #8FD45C`:'none'});
 for(let i=0;i<9;i++)fx(i%2?'type_click2':'type_tick',a+.2+(i+1)*.072,.5);fx('glitch_digital',a+.95,.35);A(x,a+.2,.1,{o:[0,1]});x.style.fontSize='92px'}
{ // PROFIX.KZ — защёлкивается
 const a=t3+3.95,c=card(3,LIME);A(A(c,a,.5,{y:[700,0]},'back'),a,.02,{o:[0,1]});
 const x=T('<span class="l" style="display:inline-block">PROFIX</span><span class="r" style="display:inline-block;color:#1D3FB5">.KZ</span>',52,{p:c,width:940,size:104,color:INK,fit:840});
 A(reg(x.querySelector('.l')),a+.15,.35,{x:[-900,0]},'in');A(reg(x.querySelector('.r')),a+.15,.35,{x:[600,0]},'in');fx('s:mechanical-ratchet-light',a+.12,.6);fx('s:mechanical-lock-heavy',a+.48,.8);A(c,a+.5,.35,{s:[1.06,1]},'spring')}

/* ───── 4. НОВЫЕ УСЛОВИЯ ───── */
const t4=13.65;s=scene(t4,17.3,OR);circIn(s,t4,540,1700,.5);bgMark(s,-250,900,1500,'#F75F0E',1,-12);fx('whoosh_trailer',t4+.35,.45);
const ex=svg(s,390,230,300,470,`<path d="M95 0H205L180 310H120Z" fill="#fff"/><circle cx="150" cy="400" r="56" fill="#fff"/>`);A(A(ex,t4+.35,.5,{y:[-800,0]},'in'),t4+.35,.02,{o:[0,1]});A(ex,t4+.85,.6,{sy:[.7,1],sx:[1.2,1]},'spring');fx('s:impact-deep-hard',t4+.85,.8);shake(s,t4+.85,26,.4);
z=T('У НАС НОВЫЕ',750,{size:100,color:INK,fit:900});A(A(z,t4+.95,.4,{s:[.3,1]},'big'),t4+.95,.05,{o:[0,1]});fx('text_drop2',t4+.98,.6);
z=T('УСЛОВИЯ!',870,{size:170,color:W,fit:940});A(A(z,t4+1.15,.35,{s:[3,1]},'expo'),t4+1.15,.05,{o:[0,1]});fx('impact_hit',t4+1.2,.65);
[['1','сдать'],['2','заполнить'],['3','снять']].forEach(([n,w],i)=>{const a=t4+1.75+i*.28,b=box(s,75+i*318,1160,294,300,`background:${INK};border-radius:40px;text-align:center`,`<div style="font:900 150px/190px Unbounded;color:${[SUN,LIME,SKY][i]}">${n}</div><div style="font:700 46px/60px Rubik;color:#fff">${w}</div>`);pop(b,a,.5,i%2?14:-14);fx(['s:tone-step-3','text_select','chime_blip'][i],a+.05,.55)});

/* ───── 5. ШАГ 1: ЭКО-ПУНКТ ───── */
const kiosk=()=>`<rect x="0" y="560" width="900" height="26" rx="8" fill="#0002"/><rect x="20" y="90" width="860" height="470" fill="#F0DDA0"/>${[...Array(12)].map((_,i)=>`<rect x="20" y="${126+i*36}" width="860" height="4" fill="#D9C27C"/>`).join('')}<rect x="20" y="90" width="270" height="470" fill="#4A1F27"/>${[...Array(12)].map((_,i)=>`<rect x="20" y="${126+i*36}" width="270" height="4" fill="#38141B"/>`).join('')}<path d="M-10 90L40 40H900V90Z" fill="#6A2C36"/><rect x="60" y="270" width="150" height="290" fill="#1C2738"/><rect x="85" y="300" width="60" height="96" rx="4" fill="#fff"/><path d="M95 320h40M95 336h40M95 352h26" stroke="#4B9D48" stroke-width="5"/><circle cx="192" cy="420" r="8" fill="#ccc"/><rect x="222" y="270" width="56" height="290" fill="#A9CFDB"/><rect x="230" y="300" width="40" height="50" fill="#6FCF5B"/><rect x="230" y="362" width="40" height="50" fill="#6FCF5B"/><rect x="380" y="330" width="190" height="130" rx="8" fill="#A9CFDB" stroke="#4A1F27" stroke-width="10"/><rect x="640" y="330" width="190" height="130" rx="8" fill="#A9CFDB" stroke="#4A1F27" stroke-width="10"/>`;
const sign=(p,x,y,k=1)=>{const b=box(p,x,y,860*k,140*k,'');const g=[['ЭК',70],['-ПУНКТ',412]].map(([w,X])=>T(w,0,{p:b,x:X*k,width:600*k,align:'left',size:118*k,color:LEAF,css:'letter-spacing:-3px;-webkit-text-stroke:0'}));const m=markSvg(b,294*k,10*k,112*k);return {b,g,m}};
const t5=16.85;s=scene(t5,21.1,SKY);wipeUp(s,t5,.55,-260);fx('s:whoosh-fast-medium',t5+.12,.6);
const stepHead=(sc,n,txt,at,bg,fg,tc)=>{const b=box(sc,75,240,170,170,`background:${bg};border-radius:50%;text-align:center;font:900 104px/164px Unbounded;color:${fg}`,n);pop(b,at,.5,-90);const z=T(txt,262,{x:270,width:760,align:'left',size:84,color:tc,p:sc,fit:730,css:'height:126px;line-height:126px'});A(z,at+.15,.45,{wx:[0,100]},'expo');return b};
stepHead(s,'1','СДАЙТЕ',t5+.4,OR,W,INK);fx('chime_ping',t5+.42,.45);fx('s:swish-soft',t5+.58,.6);
z=T('один раз в течение месяца',430,{size:60,font:'Rubik',w:700,color:INK,fit:900});rise(z,t5+.8);fx('ui_rollover',t5+.85,.5);
const ground=box(s,0,1330,1080,600,`background:#7DBE5B`);A(ground,t5+.2,.5,{y:[600,0]},'expo');
const tree=(p,x,y,k,at)=>{const e=svg(p,x,y,160*k,300*k,`<g transform="scale(${k})"><rect x="68" y="150" width="24" height="150" fill="#5A3A22"/><circle cx="80" cy="100" r="80" fill="#356033"/><circle cx="105" cy="80" r="46" fill="#4B9D48"/></g>`,'transform-origin:50% 100%');A(A(e,at,.6,{sy:[0,1],sx:[.3,1]},'spring'),at,.02,{o:[0,1]});return e};
tree(s,-20,1040,1.05,t5+.75);tree(s,900,1010,1.15,t5+.85);
const kb=svg(s,90,780,900,586,kiosk(),'transform-origin:50% 100%');A(A(kb,t5+.95,.6,{sy:[0,1]},'big'),t5+.95,.02,{o:[0,1]});fx('s:transform-grow',t5+.95,.6);fx('s:impact-medium-soft',t5+1.2,.6);
const sg=sign(s,180,893,.82);[...sg.g,sg.m].forEach((e,i)=>{const a=t5+1.45+[0,.24,.12][i];A(A(e,a,.35,{s:[1.5,1]},'back'),a,.05,{o:[0,1]});fx(['glass_1','ui_switch','glass_2'][i],a+.02,.5)});A(sg.m,t5+2,1,{r:[0,360]},'io');
z=T('в любой ЭКО-пункт',1400,{size:64,color:W,fit:880});pop(z,t5+1.95,.45);fx('text_bubble',t5+2,.55);
z=T('сразу <span style="color:#FF6A1A;background:#fff;border-radius:20px;padding:0 24px">3 вида</span> вторсырья',1495,{size:58,color:INK,fit:900});A(z,t5+2.4,.5,{wx:[0,100]},'expo');fx('text_max',t5+2.45,.55);
const pin=svg(s,470,520,140,190,`<path d="M70 190C20 110 0 100 0 65A70 65 0 0 1 140 65C140 100 120 110 70 190Z" fill="${OR}"/><circle cx="70" cy="66" r="28" fill="#fff"/>`,'transform-origin:50% 100%');A(A(pin,t5+1.75,.55,{y:[-700,0]},'bounce'),t5+1.75,.02,{o:[0,1]});fx('text_drop',t5+1.96,.6);A(pin,t5+3.05,.3,{y:[0,-70]},'out');A(pin,t5+3.35,.45,{y:[-70,0]},'bounce');fx('s:move-spring',t5+3.05,.45);fx('s:foley-wood-touch',t5+3.52,.4);

/* весы + лист-прогресс, общие для трёх видов */
const LC=['#C9D9B4','#C9D9B4','#C9D9B4'];
function scaleRig(sc,bg,at,unit){
  const pl=svg(sc,140,1285,800,250,`<rect x="60" y="54" width="680" height="190" rx="44" fill="${INK}"/><rect class="pl" x="0" y="0" width="800" height="58" rx="24" fill="#fff"/><rect x="250" y="88" width="300" height="122" rx="22" fill="#0A1C0F"/>`);
  if(at)A(pl,at,.5,{y:[800,0]},'back');
  const d=T('0,0 '+unit,110,{p:pl,width:800,size:62,color:LIME,css:'line-height:78px'});return{pl,d,plate:q(pl,'.pl')}}
function progress(sc,on,at,idx,dim){const g=markSvg(sc,440,225,200,[0,1,2].map(i=>on.includes(i)?MARK[i].c:dim));const l=qa(g,'.lf')[idx];F(at,.01,p=>l.setAttribute('fill',p>0?[ '#76c04d','#356033','#4b9d48'][idx]:dim));A(l,0,.1,{s:[1,1]});A(l,at,.6,{s:[1.7,1]},'spring');A(g,at+.1,.8,{r:[0,120]},'io');fx(['chime_success','s:notification-success-chime','chime_confirm'][idx],at,.5);return g}
const count=(r,at,d,v,u)=>F(at,d,p=>{r.d.textContent=(p*v).toFixed(1).replace('.',',')+' '+u},'out');

/* 5а. БУМАГА */
const t6=20.6;s=scene(t6,25.4,'#F3E3B0');circIn(s,t6,540,1050,.55);fx('s:writing-wipe',t6+.1,.6);
progress(s,[],t6+3.15,0,'#DCC98C');let R=scaleRig(s,0,t6+.3,'кг');fx('s:foley-wood-slide',t6+.35,.6);
z=T('БУМАГА',455,{size:170,color:INK,fit:900,split:1});z.ch.forEach((c,i)=>A(A(c,t6+.45+i*.05,.45,{r:[-90,0],y:[60,0]},'back'),t6+.45+i*.05,.05,{o:[0,1]}));fx('s:foley-paper-slide',t6+.5,.8);
z=T('2 кг',650,{size:150,color:OR});A(A(z,t6+.85,.35,{s:[2.4,1]},'expo'),t6+.85,.05,{o:[0,1]});fx('impact_punch',t6+.9,.45);
const PC=['#fff','#EDEDED','#FFF8E2','#fff','#E3EDF2','#fff','#FBEFD5','#fff'];
for(let i=0;i<8;i++){const y=1245-i*42,a=t6+1.15+i*.13,e=svg(s,270+rnd(i)*40-20,y,540,44,`<rect width="540" height="40" rx="5" fill="${PC[i]}" stroke="#C9B77C" stroke-width="3"/><path d="M14 13H526M14 25H526" stroke="#CFC6A8" stroke-width="3"/>`);A(A(e,a,.3,{y:[-900,0],r:[i%2?22:-22,(rnd(i+4)-.5)*3]},'in'),a,.02,{o:[0,1]});fx(i%3==0?'s:foley-paper-slide':i%3==1?'s:foley-card-touch':'text_pop',a+.27,.5)}
{const st=svg(s,505,948,70,342,`<rect class="d" width="34" x="18" height="340" fill="${OR}"/>`,'transform-origin:50% 0');A(A(st,t6+2.5,.2,{sy:[0,1]},'out'),t6+2.5,.02,{o:[0,1]});const bw=svg(s,460,890,160,70,`<path d="M80 60C20-20-20 40 80 60C180-20 180 40 80 60Z" fill="${OR}"/>`);pop(bw,t6+2.65,.4);fx('s:foley-fabric-slide',t6+2.5,.6)}
count(R,t6+1.4,1.1,2,'кг');fx('chime_blip',t6+2.55,.45);A(R.plate,t6+1.35,1.1,{y:[0,10]},'out');
{const cb=svg(s,330,1560,150,120,`<path d="M0 24L75 0 150 24 75 48Z" fill="#D9A566"/><path d="M0 24V96L75 120V48Z" fill="#C08B4D"/><path d="M150 24V96L75 120V48Z" fill="#A87439"/><path class="x" d="M-14 -10L164 130M164 -10L-14 130" pathLength="1" stroke="#E2231A" stroke-width="18" stroke-linecap="round" fill="none"/>`);
 A(A(cb,t6+2.95,.4,{x:[-600,-120]},'back'),t6+2.95,.02,{o:[0,1]});A(q(cb,'.x'),t6+3.3,.25,{dash:[0,1]},'lin');fx('s:foley-card-slide',t6+2.95,.6);fx('s:digital-denied',t6+3.35,.55);
 z=T('картон<br>не принимается',1558,{x:395,width:600,align:'left',size:56,font:'Rubik',w:800,color:'#C41C14',lh:1.08});A(z,t6+3.15,.4,{wx:[0,100]},'expo')}

/* 5б. ПЛАСТИК */
const t7=24.9;s=scene(t7,29.3,'#2B56D8');wipeUp(s,t7,.5);fx('whoosh_hit',t7+.2,.5);
progress(s,[0],t7+2.95,1,'#1D3FB5');R=scaleRig(s,0,0,'кг');
z=T('ПЛАСТИК',455,{size:170,color:W,fit:900,split:1});z.ch.forEach((c,i)=>A(A(c,t7+.4+i*.05,.6,{s:[0,1],sy:[1.8,1]},'spring'),t7+.4+i*.05,.05,{o:[0,1]}));fx('s:pop-large-bubble',t7+.45,.7);fx('s:pop-medium-bubble',t7+.6,.6);
z=T('2 кг',650,{size:150,color:SUN});A(A(z,t7+.85,.35,{s:[2.4,1]},'expo'),t7+.85,.05,{o:[0,1]});fx('s:impact-light-firm',t7+.9,.7);
const bottle=(c,l)=>`<rect x="46" y="0" width="48" height="30" rx="6" fill="${l}"/><path d="M50 32H90C90 80 136 90 136 140V380Q136 400 118 400H22Q4 400 4 380V140C4 90 50 80 50 32Z" fill="${c}" fill-opacity=".72" stroke="#fff" stroke-width="5"/><rect x="4" y="180" width="132" height="90" fill="${l}"/><path d="M20 300H120M20 330H120M20 360H120" stroke="#fff" stroke-opacity=".6" stroke-width="6"/><path d="M26 140V170" stroke="#fff" stroke-width="10" stroke-linecap="round"/>`;
[['#9BE3F5','#FF6A1A',190,0],['#A8EC8E','#fff',330,-1],['#D5F2FF','#FFC61A',470,1],['#7FD6C2','#FF6A1A',610,0],['#C6E8FF','#8FD45C',750,1]].forEach(([c,l,x],i)=>{const o=[2,0,4,1,3].indexOf(i),a=t7+1.1+o*.2,e=svg(s,x,885,140,400,bottle(c,l),'transform-origin:50% 100%');A(A(e,a,.6,{y:[-1300,0]},'bounce'),a,.02,{o:[0,1]});A(e,a,.7,{r:[i%2?30:-30,0]},'spring');fx(['s:pop-large-in','s:pop-medium-in','s:pop-small-bubble','s:pop-large-out','text_bubble'][o],a+.22,.75);if(o%2==0)fx('s:foley-card-touch',a+.44,.4)});
count(R,t7+1.35,1.15,2,'кг');fx('s:data-bar-grow',t7+2.1,.4);fx('chime_blip',t7+2.5,.45);

/* 5в. МАСЛО */
const t8=28.8;s=scene(t8,34.6,SUN);circIn(s,t8,540,1000,.55);fx('s:transform-morph',t8+.1,.5);
progress(s,[0,1],t8+3.05,2,'#E0A800');
z=T('МАСЛО',455,{size:170,color:INK,fit:900,split:1});z.ch.forEach((c,i)=>{const a=t8+.4+i*.07;A(A(c,a,.7,{y:[-260,0],sy:[1.9,1]},'spring'),a,.05,{o:[0,1]})});fx('s:props-splash',t8+.45,.6);
z=T('от 2 литров',636,{size:110,color:W,css:'-webkit-text-stroke:0;text-shadow:0 6px 0 #C98E00',fit:860});A(A(z,t8+.85,.35,{s:[2.4,1]},'expo'),t8+.85,.05,{o:[0,1]});fx('impact_hit',t8+.9,.45);
{const J=svg(s,350,885,380,560,`<defs><clipPath id="jc"><path d="M130 60H250V96C250 130 370 130 370 200V510Q370 550 330 550H50Q10 550 10 510V200C10 130 130 130 130 96Z"/></clipPath></defs><g clip-path="url(#jc)"><rect width="380" height="560" fill="#FFF6D0"/><path class="w1" fill="#D98A00"/><path class="w2" fill="#F0A400"/></g><path d="M130 60H250V96C250 130 370 130 370 200V510Q370 550 330 550H50Q10 550 10 510V200C10 130 130 130 130 96Z" fill="none" stroke="${INK}" stroke-width="12"/><path d="M40 230V420" stroke="#fff" stroke-width="16" stroke-linecap="round" opacity=".8"/><path d="M370 400H330M370 330H345M370 260H330" stroke="${INK}" stroke-width="8"/><g class="lab"><path d="M388 260H440" stroke="${INK}" stroke-width="8"/><text x="452" y="278" font-size="54" fill="${INK}">2 л</text></g>`);
 A(A(J,t8+.55,.5,{y:[1100,0]},'back'),t8+.55,.02,{o:[0,1]});fx('s:foley-glass-touch',t8+.78,.7);
 const st=box(s,530,842,20,10,'background:#D98A00;border-radius:10px');
 const pan=svg(s,520,770,420,90,`<path d="M0 0H230L205 62Q200 74 186 74H44Q30 74 25 62Z" fill="${INK}"/><rect x="222" y="6" width="190" height="24" rx="12" fill="${INK}"/><path d="M8 10H222" stroke="#F0A400" stroke-width="12"/>`,'transform-origin:0 0');A(A(pan,t8+.8,.4,{x:[700,0],r:[0,0]},'back'),t8+.8,.02,{o:[0,1]});A(pan,t8+1,.25,{r:[0,-8],y:[0,54]},'io');A(pan,t8+2.75,.35,{x:[0,800],r:[-8,0]},'in');fx('s:swipe-medium-firm',t8+.85,.5);
 F(t8+1.1,1.75,(p,dt)=>{const surf=885+560-E.out(clamp((dt-.15)/1.55))*300-8,a=clamp(dt/.16),b=E.in(clamp((dt-1.45)/.2)),y0=842+(surf-842)*b,y1=842+(surf-842)*a;st.style.top=y0+'px';st.style.height=Math.max(0,y1-y0)+'px';st.style.opacity=dt>0&&b<1?1:0});
 const a1=J.querySelector('.w1'),a2=J.querySelector('.w2');F(t8+1.25,1.55,(p,dt)=>{const y=560-p*300,amp=(dt>0?1:0)*(10+16*Math.exp(-Math.max(0,dt-1.5)*1.5));const w=(ph,o)=>{let d=`M0 560V${y+o}`;for(let x=0;x<=380;x+=20)d+=`L${x} ${y+o+Math.sin(x/48+dt*7+ph)*amp}`;return d+'V560Z'};a1.setAttribute('d',w(0,-12));a2.setAttribute('d',w(2.2,6))},'out');
 fx('s:transform-fill',t8+1.2,.9);fx('s:props-splash',t8+1.35,.35);const lb=q(J,'.lab');pop(lb,t8+2.7,.4);fx('s:notification-success-pluck',t8+2.72,.6);
 // отсылка: подсолнух
 const sf=svg(s,90,1010,210,210,`${[...Array(14)].map((_,i)=>`<ellipse cx="105" cy="30" rx="22" ry="42" fill="${i%2?OR:'#FF8E2B'}" style="transform-box:view-box;transform-origin:105px 105px;transform:rotate(${i*25.7}deg)"/>`).join('')}<circle cx="105" cy="105" r="50" fill="#5A3A22"/><circle cx="105" cy="105" r="34" fill="none" stroke="#7B5232" stroke-width="8" stroke-dasharray="6 10"/>`);A(A(sf,t8+.75,.8,{s:[0,1],r:[-200,0]},'back'),t8+.75,.02,{o:[0,1]});F(0,1,(p,d,t)=>{sf.style.rotate=t*14+'deg'});fx('text_pluck2',t8+.98,.5)}
z=T('использованное подсолнечное',1470,{size:54,font:'Rubik',w:800,color:INK,fit:900});rise(z,t8+1.7);fx('ui_open',t8+1.75,.4);
z=T('соответствует требованиям<br>приёмки переработчика',1545,{size:44,font:'Rubik',w:600,color:INK,lh:1.18});rise(z,t8+2.05);fx('ui_toggle',t8+2.1,.45);
{ // сборка: все три
 const a=t8+3.75,ov=box(s,0,0,1080,1920,`background:${CREAM}`);ov._c=[540,325];A(ov,a,.5,{circ:[0,2400]},'io');fx('s:appear-burst',a,.55);
 const m=markSvg(ov,240,560,600);A(m,a+.1,.6,{s:[.2,1]},'back');A(m,a+.1,1.6,{r:[-240,0]},'expo');fx('s:shimmer-medium-sparkle',a+.35,.5);
 z=T('ВСЕ ТРИ',290,{p:ov,size:150,color:DEEP,fit:900});A(A(z,a+.35,.4,{y:[-200,0]},'back'),a+.35,.1,{o:[0,1]});fx('text_drop',a+.42,.6);z=T('СРАЗУ!',1230,{p:ov,size:170,color:OR,fit:900});A(A(z,a+.55,.35,{s:[2.4,1]},'expo'),a+.55,.05,{o:[0,1]});fx('impact_punch',a+.6,.6);shake(ov,a+.62,14)}

/* ───── 6. ШАГ 2: КУПОН ───── */
const t9=34.1;s=scene(t9,41.2,LEAF);wipeUp(s,t9);fx('whoosh_fast',t9+.2,.4);bgMark(s,-300,300,1700,'#54a950',1,-7);
stepHead(s,'2','ЗАПОЛНИТЕ КУПОН',t9+.4,SUN,INK,W);fx('text_select',t9+.42,.55);fx('s:swish-medium',t9+.58,.5);
z=T('правильно и полностью',425,{size:56,font:'Rubik',w:700,color:W});rise(z,t9+.75);fx('ui_rollover',t9+.8,.5);
{const c=box(s,100,540,880,1010,`background:${CREAM};border-radius:24px;box-shadow:0 26px 0 #12301A33`);A(A(c,t9+.7,.6,{y:[1500,0],r:[14,-1.5]},'back'),t9+.7,.02,{o:[0,1]});fx('s:foley-paper-slide',t9+.8,.9);
 for(let i=0;i<14;i++)[-18,862].forEach(x=>box(c,x,36+i*68,36,36,`background:${LEAF};border-radius:50%`));
 box(c,40,30,800,100,`font:900 58px/100px Unbounded;color:${DEEP}`,'КУПОН');markSvg(c,740,34,92);box(c,40,136,800,0,`border-top:6px dashed #C9B77C`);
 const Fl=['ФИО','Номер телефона','Instagram-аккаунт','Адрес ЭКО-пункта','Рег. номер и время в журнале','ФИО сотрудника, принявшего вторсырьё'];
 const sq=(i,w)=>{let d='M0 30',x=0,k=0;while(x<w-24){const gap=rnd(i*50+k)>.84,st=gap?26:17+rnd(i*9+k)*8,h=gap?0:rnd(i*31+k*3)>.72?40:18+rnd(k+i)*7;d+=gap?`L${x+st} 30`:`C${x+st*1.5} ${30-h*.6} ${x+st*1.1} ${30-h*1.25} ${x+st*.55} ${30-h*.8}S${x+st*.4} 36 ${x+st} 30`;x+=st;k++}return d};
 const pen=svg(s,0,0,190,190,`<g transform="rotate(0)"><path d="M0 190L22 130 150 2 188 40 60 168Z" fill="${OR}"/><path d="M0 190L22 130 60 168Z" fill="#F0DDA0"/><path d="M0 190L9 166 24 181Z" fill="${INK}"/><path d="M128 24L166 62" stroke="${INK}" stroke-width="10"/></g>`);
 const st=[],D=.42;Fl.forEach((f,i)=>{const y=160+i*138,a=t9+1.5+i*.58;const lb=box(c,40,y,800,50,`font:700 ${i>3?35:38}px/50px Rubik;color:${INK};white-space:nowrap`,f);A(A(lb,a-.25,.3,{x:[-60,0]},'expo'),a-.25,.15,{o:[0,1]});box(c,40,y+116,800,0,`border-top:4px solid #C9B77C`);
  const wd=[460,390,350,520,430,480][i],g=svg(c,50,y+72,wd,46,`<path class="p" pathLength="1" d="${sq(i,wd)}" fill="none" stroke="${BLUE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`);A(q(g,'.p'),a,D,{dash:[0,1]},'lin');
  const ck=svg(c,760,y+42,70,62,`<path class="p" pathLength="1" d="M6 32L28 54 64 8" fill="none" stroke="${LEAF}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>`);A(q(ck,'.p'),a+D,.12,{dash:[0,1]},'lin');
  st.push([a,150+0,540+y+100,wd]);fx(['s:writing-pen-write','s:writing-pen-draw','s:writing-pencil-draw'][i%3]+'~.45',a,.75);fx(['text_pluck','glass_1','text_bong','glass_2','text_pluck2','chime_blip'][i],a+D+.02,.5)});
 F(0,1,(p,dt,t)=>{let k=st.findIndex(z=>t<z[0]+.58);if(k<0)k=5;const [a,x,y,w]=st[k];let px,py;const l=clamp((t-a)/D);px=x+w*l;py=y+Math.sin(t*60)*(l>0&&l<1?9:0);if(t>a+D&&k<5){const u=E.io(clamp((t-a-D)/(.58-D)));px=px+(st[k+1][1]-px)*u;py=py+(st[k+1][2]-py)*u}
  const inn=E.expo(clamp((t-t9-.95)/.5)),out=E.in(clamp((t-(st[5][0]+D+.1))/.4));pen.style.transform=`translate(${px+(1-inn)*900+out*900}px,${py-190-(1-inn)*300}px)`});
 const sm=box(s,250,850,600,220,`border:16px solid ${OR};border-radius:30px;background:${CREAM};font:900 88px/184px Unbounded;color:${OR};text-align:center`,'ГОТОВО!');const a=t9+5.55;A(A(sm,a,.22,{s:[3,1],r:[-30,-12]},'in'),a,.05,{o:[0,1]});fx('s:mechanical-latch-heavy',a+.2,.8);fx('s:impact-heavy-firm',a+.22,.7);shake(s,a+.22,20)}

/* ───── 7. ШАГ 3: СНИМИТЕ ───── */
const t10=40.7;s=scene(t10,49.7,'#FFD9C2');circIn(s,t10,540,960,.55);fx('s:whoosh-fast-hard',t10+.15,.5);
const h3=stepHead(s,'3','СНИМИТЕ ВИДЕО',t10+.4,BLUE,W,INK);fx('chime_ping',t10+.42,.4);fx('s:swish-soft',t10+.58,.5);
z=T('как вы сдаёте вторсырьё',425,{size:56,font:'Rubik',w:700,color:INK});rise(z,t10+.75);A(z,t10+3.55,.2,{o:[1,0]});
z=T('и опубликуйте в Stories',425,{size:56,font:'Rubik',w:800,color:OR});rise(z,t10+3.65);fx('ui_open',t10+3.7,.45);
{const ph=box(s,250,530,580,1040,`background:#0C130E;border-radius:80px;box-shadow:0 30px 0 #12301A26`);A(A(ph,t10+.65,.6,{y:[1500,0],r:[-18,0]},'back'),t10+.65,.02,{o:[0,1]});fx('whoosh_slide',t10+.8,.4);
 const sc=box(ph,20,20,540,1000,`background:${SKY};border-radius:62px;overflow:hidden`);
 box(sc,0,720,540,280,'background:#7DBE5B');const ks=svg(sc,-20,345,580,378,`<g transform="scale(.645)">${kiosk()}</g>`);const sg2=sign(sc,45,428,.5);
 // урны для трёх видов
 [['#F3E3B0','бумага'],[BLUE,'пластик'],[SUN,'масло']].forEach(([c,n],i)=>{const b=svg(sc,30+i*165,735,150,140,`<rect x="0" y="0" width="150" height="26" rx="8" fill="${INK}"/><path d="M8 26H142L130 140H20Z" fill="${c}"/><text x="75" y="92" text-anchor="middle" font-size="25" fill="${i==1?W:INK}" style="font-family:Rubik">${n}</text>`);pop(b,t10+1.05+i*.1,.4);fx(['text_pop','s:pop-small-bubble','s:pop-medium-in'][i],t10+1.08+i*.1,.5)});
 const its=[`<rect width="100" height="70" y="20" rx="6" fill="#fff" stroke="#C9B77C" stroke-width="4"/><path d="M12 42H88M12 60H88" stroke="#C9B77C" stroke-width="4"/>`,`<g transform="scale(.3)">${bottle('#9BE3F5',OR)}</g>`,`<rect x="20" y="0" width="30" height="22" rx="4" fill="${INK}"/><rect x="0" y="22" width="70" height="96" rx="14" fill="#F0A400" stroke="${INK}" stroke-width="5"/>`];
 its.forEach((h,i)=>{const e=svg(sc,[55,235,400][i],600,80,120,h),a=t10+1.7+i*.42;F(a,.5,(p,dt)=>{e.style.opacity=dt<0||p>=.97?0:1;e.style.transform=`translate(${(1-p)*(270-[55,235,400][i])}px,${460-520*Math.sin(p*Math.PI*.72)}px) rotate(${p*320}deg) scale(${1.25-p*.4})`});fx('s:whoosh-fast-soft',a,.4);fx(['s:foley-paper-slide','s:foley-wood-touch','s:props-splash'][i],a+.42,.65)});
 // интерфейс камеры
 const cam=box(sc,0,0,540,1000);const rec=box(cam,170,60,200,60,`background:#E2231A;border-radius:30px;font:700 34px/60px Rubik;color:#fff;text-align:center`,'● 00:01');F(t10+1.4,2,(p,dt)=>{rec.textContent=(dt%.6<.35?'● ':'○ ')+'00:0'+(1+Math.floor(clamp(dt/.5,0,4)))});
 [[24,150,'M0 60V0H60'],[456,150,'M0 0H60V60'],[24,640,'M0 0V60H60'],[456,640,'M60 0V60H0']].forEach(([x,y,d])=>svg(cam,x,y,60,60,`<path d="${d}" fill="none" stroke="#fff" stroke-width="7"/>`));
 const sh=box(cam,215,885,110,110,'border:10px solid #fff;border-radius:50%','<div style="position:absolute;inset:14px;background:#E2231A;border-radius:18px"></div>');A(sh,t10+1.35,.3,{s:[.7,1]},'back');fx('ui_click',t10+1.38,.7);fx('s:notification-success-soft',t10+1.45,.35);
 const fl=box(sc,0,0,540,1000,'background:#fff');A(fl,t10+3.4,.35,{o:[1,0]});F(t10+3.4,.01,(p,dt)=>{fl.style.visibility=dt>=0&&dt<.4?'visible':'hidden'});fx('s:mechanical-shutter-light',t10+3.4,.9);
 A(cam,t10+3.4,.05,{o:[1,0]});
 const ui=box(sc,0,0,540,1000);A(ui,t10+3.4,.05,{o:[0,1]});
 for(let i=0;i<3;i++){box(ui,24+i*166,40,158,8,'background:#fff8;border-radius:4px')}const pr=box(ui,24,40,158,8,'background:#fff;border-radius:4px;transform-origin:0 50%');A(pr,t10+3.5,4.6,{sx:[0,1]},'lin');
 const av=markSvg(ui,28,66,62);av.style.background='#fff';av.style.borderRadius='50%';av.style.padding='8px';box(ui,104,66,300,62,'font:700 32px/62px Rubik;color:#12301A','Ваша история');
 // отметки
 const tg=[['@ur7.oral',OR,W,60,612,-5,54],['@tazaoral',W,DEEP,560,690,4,54],['ARYSTAN BILIM ACADEMY',W,OR,45,812,3,38],['ALLO MOBILE',LEAF,W,600,990,-4,44],['KIBER ONE',BLUE,W,55,1290,-3,48],['PROFIX.KZ',INK,LIME,610,1310,4,48]];
 tg.forEach(([n,b,f,x,y,r,fs],i)=>{const a=t10+4.15+i*.34,e=box(s,x,y+(i<2?90:i<4?70:0),0,0,`width:max-content;height:auto;background:${b};border-radius:22px;padding:14px 28px;font:800 ${fs}px/1.15 Rubik;color:${f};box-shadow:0 10px 0 #12301A2E;white-space:nowrap`,n);A(A(e,a,.5,{s:[0,1],r:[r*7,r]},'big'),a,.03,{o:[0,1]});fx(['text_bubble','s:pop-large-bubble','text_bong','s:notification-success-ding-ding~.4','glitch_short','s:mechanical-switch-heavy'][i],a+.04,.65);if(i==4)fx('type_click',a+.08,.5)});
 z=T('отметьте организаторов',1605,{size:50,font:'Rubik',w:700,color:INK});rise(z,t10+4.1);z=T('и всех 4 спонсоров',1605+58,{size:50,font:'Rubik',w:800,color:BLUE});rise(z,t10+4.8);fx('ui_scroll',t10+4.2,.12);
}
{ // подписка
 const a=t10+6.75,ov=box(s,0,0,1080,1920,`background:${BLUE}`);ov._sl=200;{const m=markSvg(ov,-200,700,1500,['#2447C4','#2447C4','#2447C4']);F(0,1,(p,d,t)=>{m.style.rotate=t*9+'deg'})}A(ov,a,.5,{wy:[1920,0]},'io');fx('whoosh_hit2',a+.15,.5);
 z=T('НЕ ЗАБУДЬТЕ',430,{p:ov,size:96,color:W,fit:900});A(z,a+.3,.4,{wx:[0,100]},'expo');z=T('ПОДПИСАТЬСЯ',560,{p:ov,size:130,color:SUN,fit:930});A(z,a+.42,.4,{wx:[0,100]},'expo');fx('text_max2',a+.45,.55);
 const bt=box(ov,140,860,800,200,`border-radius:60px;text-align:center;font:800 92px/200px Rubik`);F(a+1.1,.01,p=>{bt.style.background=p>0?LIME:W;bt.style.color=INK;bt.textContent=p>0?'✓ Вы подписаны':'Подписаться';bt.style.fontSize=p>0?'82px':'92px'});pop(bt,a+.55,.4);A(bt,a+1.05,.45,{s:[.88,1]},'spring');fx('s:pop-large-in',a+.6,.5);fx('ui_click_short',a+1.05,.9);fx('chime_confirm',a+1.12,.6);
 const cur=svg(ov,700,960,150,190,`<path d="M20 0V140L55 108 80 170 108 158 82 98H130Z" fill="${INK}" stroke="#fff" stroke-width="9" stroke-linejoin="round"/>`);A(cur,a+.55,.5,{x:[500,0],y:[700,0]},'io');A(cur,a+1.02,.3,{s:[.8,1]},'out');
 z=T('на все указанные страницы',1130,{p:ov,size:58,font:'Rubik',w:600,color:W});rise(z,a+.75);}

/* ───── 8. КАЛЕНДАРЬ ───── */
const t11=49.25;s=scene(t11,54.4,LIME);circIn(s,t11,540,960,.5);fx('s:whoosh-medium-soft',t11+.15,.5);
z=T('ПОБЕДИТЕЛИ',250,{size:140,color:INK,fit:930,split:1});z.ch.forEach((c,i)=>A(A(c,t11+.35+i*.035,.45,{y:[-180,0]},'bounce'),t11+.35+i*.035,.05,{o:[0,1]}));fx('text_drop2',t11+.5,.6);fx('s:sting-playful-short',t11+.5,.35);
{const base=box(s,130,470,820,880,`background:${INK};border-radius:44px`);A(A(base,t11+.55,.55,{y:[1500,0]},'back'),t11+.55,.02,{o:[0,1]});fx('s:foley-wood-slide',t11+.6,.5);
 const page=(t,hl)=>{const p=box(base,14,14,792,852,`background:#fff;border-radius:34px;overflow:hidden;transform-origin:50% 0`);box(p,0,0,792,190,`background:${OR};color:#fff;font:900 50px/210px Unbounded;text-align:center`,t);const cells=[];for(let i=0;i<28;i++){const x=30+(i%7)*106,y=225+Math.floor(i/7)*152;cells.push(box(p,x,y,96,136,`border-radius:18px;background:#EEF2E6;color:${INK};font:700 50px/136px Rubik;text-align:center`,i+1))}return{p,cells}};
 const nx=page('СЛЕДУЮЩИЙ МЕСЯЦ'),cu=page('ЭТОТ МЕСЯЦ');
 F(t11+1.4,.5,(p,dt)=>{cu.p.style.transform=`perspective(1800px) rotateX(${p*100}deg)`;cu.p.style.visibility=p>=.9?'hidden':'visible'},'in');fx('s:foley-paper-slide',t11+1.5,1);fx('s:foley-card-slide',t11+1.7,.5);
 [180,600].forEach(x=>box(s,130+x,440,44,90,`background:#fff;border:8px solid ${INK};border-radius:22px`));
 for(let i=0;i<7;i++){const c=nx.cells[i],a=t11+2.05+i*.09;F(a,.01,p=>{c.style.background=p>0?SUN:'#EEF2E6'});A(c,a,.4,{s:[1.35,1]},'spring');fx(['text_pluck','glass_1','text_pop','glass_2','text_pluck2','text_bong','chime_blip'][i],a+.02,.5)}
 const fr=svg(base,32,226,790,160,`<rect class="p" pathLength="1" x="4" y="2" width="756" height="160" rx="30" fill="none" stroke="${OR}" stroke-width="14"/>`);A(q(fr,'.p'),t11+2.75,.45,{dash:[0,1]},'io');fx('s:writing-chalk-tick',t11+2.8,.7);fx('s:writing-chalk-write~.45',t11+2.75,.5);
 const cup=svg(s,400,1010,280,300,`<path d="M50 0H230V90C230 170 190 200 160 206V250H200V290H80V250H120V206C90 200 50 170 50 90Z" fill="${SUN}" stroke="${INK}" stroke-width="12" stroke-linejoin="round"/><path d="M50 30H8C8 90 20 120 62 128M230 30H272C272 90 260 120 218 128" fill="none" stroke="${INK}" stroke-width="14"/><text x="140" y="130" text-anchor="middle" font-size="90" fill="${INK}">1</text>`,'transform-origin:50% 100%');A(A(cup,t11+3.1,.7,{s:[0,1],r:[-40,0]},'spring'),t11+3.1,.02,{o:[0,1]});fx('s:notification-success-fanfare',t11+3.12,.75);A(cup,t11+3.95,.7,{s:[1.22,1],r:[10,0]},'spring');fx('s:shimmer-short-soft',t11+3.95,.5);fx('chime_ping',t11+3.97,.35);
 z=T('в первую неделю',1395,{size:80,color:INK,fit:900});pop(z,t11+2.3,.4);fx('text_select',t11+2.32,.4);z=T('каждого следующего месяца',1495,{size:54,font:'Rubik',w:700,color:DEEP,fit:900});rise(z,t11+2.6)}

/* ───── 9. ФИНАЛ ───── */
const END=62.4,t12=53.95;s=scene(t12,END+1,DEEP);wipeUp(s,t12,.6,300);fx('s:whoosh-medium-soft',t12+.1,.6);fx('whoosh_space',t12+.3,.3);
{const sun=markSvg(s,265,880,550);A(sun,t12+.5,1,{y:[800,0]},'expo');F(0,1,(p,d,t)=>{sun.style.rotate=t*22+'deg'});fx('s:shimmer-long-soft',t12+.6,.4);
 const B=[[0,250,190],[150,360,170],[300,210,200],[620,300,180],[770,420,170],[920,260,190]];
 B.forEach(([x,h,w],i)=>{const a=t12+.45+i*.09;let win='';for(let r=0;r<Math.floor((h-40)/62);r++)for(let c=0;c<3;c++)win+=`<rect x="${22+c*(w-44)/3+4}" y="${28+r*62}" width="${(w-44)/3-10}" height="36" rx="5" fill="${rnd(i*30+r*4+c)>.4?SUN:'#2E6A3E'}"/>`;const e=svg(s,x-10,1500-h,w,h+10,`<rect width="${w}" height="${h+10}" fill="${i%2?'#0E2715':'#143420'}"/>${win}`,'transform-origin:50% 100%');A(A(e,a,.5,{sy:[0,1]},'big'),a,.02,{o:[0,1]});fx(['text_pop','text_drop','s:pop-medium-in','text_bong','s:pop-small-bubble','text_drop2'][i],a+.1,.45)});
 const g=box(s,-100,1490,1280,500,`background:${LEAF}`);A(g,t12+.35,.5,{y:[500,0]},'expo');[[40,1.0],[205,.7],[760,.8],[905,1.05]].forEach(([x,k],i)=>{tree(s,x,1520-300*k,k,t12+1+i*.1)});
 // тезисы
 [['СДАВАЙТЕ','ВТОРСЫРЬЁ',LIME,1.0,'s:foley-paper-slide','impact_hit'],['ДЕЛАЙТЕ ГОРОД','ЧИЩЕ',SKY,2.35,'s:swish-medium','s:shimmer-short-soft'],['ВЫИГРЫВАЙТЕ','ПОДАРКИ',SUN,3.7,'whoosh_clean','s:celebration-popper']].forEach(([a1,b1,c,dt,f1,f2],i)=>{const a=t12+dt,o=a+1.25;const u=T(a1,330,{size:96,color:W,fit:900}),v=T(b1,455,{size:180,color:c,fit:930});A(A(u,a,.35,{x:[-1100,0]},'expo'),a,.02,{o:[0,1]});A(A(v,a+.15,.4,{s:[2,1]},'expo'),a+.15,.06,{o:[0,1]});fx(f1,a+.03,.7);fx(f2,a+.2,.6);A(u,o,.15,{o:[1,0]},'lin');A(v,o,.15,{o:[1,0],s:[1,.8]},'lin')});
 for(let i=0;i<70;i++){const x=rnd(i)*1080,e=box(s,540,560,22+rnd(i+1)*14,14+rnd(i+2)*16,`background:${[OR,SUN,LIME,W,SKY][i%5]};border-radius:4px;z-index:-1`),vx=(rnd(i+9)-.5)*1500,vy=-900-rnd(i+4)*900,a0=t12+3.9;F(a0,3.2,(p,dt)=>{e.style.opacity=dt<0||p>=1?0:1;const d=Math.max(0,dt);e.style.transform=`translate(${vx*(1-Math.exp(-d*1.6))}px,${vy*(1-Math.exp(-d*2))/2+330*d*d*.55}px) rotate(${d*400*(rnd(i)-.5)}deg) scaleY(${Math.cos(d*9+i)})`})}
 const c=t12+5.05;z=T('УЧАСТВУЙТЕ САМИ',290,{size:100,color:W,fit:920});A(A(z,c,.45,{y:[-300,0]},'back'),c,.05,{o:[0,1]});fx('text_max',c+.08,.6);
 z=T('И ЗОВИТЕ ДРУЗЕЙ!',410,{size:110,color:SUN,fit:930});A(A(z,c+.22,.4,{s:[2.2,1]},'expo'),c+.22,.05,{o:[0,1]});fx('impact_punch',c+.28,.55);fx('impact_sub',c+.3,.4);
 [['@ur7.oral',OR,W,70],['@tazaoral',W,DEEP,555]].forEach(([n,b,f,x],i)=>{const e=box(s,x,590,455,120,`background:${b};color:${f};border-radius:60px;font:800 62px/116px Rubik;text-align:center`,n);pop(e,c+.55+i*.18,.45,i?12:-12);fx(['text_bubble','s:pop-large-bubble'][i],c+.58+i*.18,.6)});
 z=T('ARYSTAN BILIM ACADEMY · ALLO MOBILE',745,{size:38,font:'Rubik',w:700,color:CREAM});rise(z,c+.9,.4,40);z=T('KIBER ONE · PROFIX.KZ',797,{size:38,font:'Rubik',w:700,color:CREAM});rise(z,c+1,.4,40);fx('ui_toggle',c+.92,.4);fx('s:sting-warm-long',c+.6,.5)}
window.END=END;window.FX=FX.filter(f=>f[2]>0);
window.setup=()=>{SC.forEach(s=>s.el.style.display='block');FITS.forEach(f=>f())};window.seek=apply;
