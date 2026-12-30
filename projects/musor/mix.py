"""Сведение: голос + звуки по меткам из collage.html + концовка → output/musor_paper.mp4"""
import json,random,subprocess,numpy as np,sys
SR=48000;S='input/generated/musor/sfx/';T0=2.7;VIS=80.0;OUT_AT=104.42
def load(f,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else[])+['-i',f,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
# имя: (файл, старт, длина, момент удара внутри куска, пик dB)
C={'slide':('slide',.05,.75,.12,-13),'swish':('swish',.3,.6,.05,-15),'flip':('flip',.12,.4,.12,-14),'marker':('marker',.04,.45,.02,-17),'stamp':('stamp',0,.22,.02,-7),
'pop':('pop',0,.14,.01,-15),'bottle':('bottle',.04,.8,.04,-14),'bottle2':('bottle2',.02,.5,.04,-14),'bag':('bag',.12,.35,.13,-9),'truck':('truck',.9,2.3,.05,-15),
'belt':('belt',.35,7.9,.0,-19),'crumple':('crumple',.03,.95,.03,-12),'buzz':('buzz',0,.35,0,-15),'roll':('thud',.05,.8,.05,-17),'can':('bottle2',.02,.3,.04,-14),'tick':('flip',.2,.14,.05,-26)}
def fade(a,i,o):
    n=int(i*SR);a[:n]*=np.linspace(0,1,n)[:,None];n=int(o*SR);a[-n:]*=np.linspace(1,0,n)[:,None]**1.5;return a
B={}
for k,(f,ss,d,h,g) in C.items():
    a=fade(load(S+f+'.mp3',ss,d),.004,min(.09,d*.4) if k not in('truck','belt') else .7);B[k]=(a/np.abs(a).max()*10**(g/20),h)
t=np.arange(int(.32*SR))/SR;low=(np.sin(2*np.pi*(52*t+3.2*(1-np.exp(-t*30))))*np.exp(-t*15))[:,None].repeat(2,1).astype(np.float32)
low[:48]*=np.linspace(0,1,48)[:,None]
out=np.zeros((int((VIS+3)*SR),2),np.float32);random.seed(5)
def add(a,t):
    i=max(0,int(t*SR));a=a[:len(out)-i];out[i:i+len(a)]+=a
for n,t0,v in json.load(open('work/sfx.json')):
    if n=='thud':
        add(low*.28*v,t0);a,h=B['bag'];add(a*.7*v,t0-h);continue
    a,h=B[n];r=random.uniform(.93,1.07) if n not in('belt','truck','buzz') else 1
    if n=='can':r=1.6
    x=np.arange(0,len(a)-1,r);a=np.stack([np.interp(x,np.arange(len(a)),a[:,c]) for c in(0,1)],1).astype(np.float32)
    add(a*v*10**(random.uniform(-1.5,1)/20),t0-h/r)
    if n=='stamp':add(low*.42*v,t0)
sfx=out.copy();v=load('input/musor.mp4');fade(v,.01,.05);voice=np.zeros_like(out);i=int(T0*SR);voice[i:i+len(v)]=v
o=fade(load('work/refdl/ref.mp4',OUT_AT,2.44),.03,.2);i=int(VIS*SR);voice[i:i+len(o)]+=o[:len(voice)-i]
db=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
print('голос',round(db(v),1),'эффекты',round(db(sfx),1),'пик',np.abs(voice*.9+sfx).max())
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-i','work/vis.mp4','-ss',str(OUT_AT),'-t','2.44','-i','work/refdl/ref.mp4','-filter_complex',
 '[2:v]scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p[o];[1:v]setsar=1[m];[m][o]concat=n=2:v=1[v];[0:a]volume=0.9,alimiter=limit=0.84:level=0:attack=3:release=60[a]','-map','[v]','-map','[a]',
 '-c:v','libx264','-preset','medium','-crf','19','-maxrate','12M','-bufsize','20M','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','output/musor_paper.mp4'],input=(voice+sfx).tobytes(),check=True)
