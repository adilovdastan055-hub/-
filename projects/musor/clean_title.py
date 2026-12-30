# убирает вшитый заголовок: берём чистый фон той же студии из референса
import cv2,numpy as np,json,subprocess
sc=json.load(open('work/musor/analysis.json'))['scenes']
S=cv2.VideoCapture('input/musor.mp4');R=cv2.VideoCapture('work/refdl/ref.mp4')
def ref(t):R.set(cv2.CAP_PROP_POS_MSEC,t*1000);return R.read()[1]
sift=cv2.SIFT_create(3000);bf=cv2.BFMatcher()
gr=lambda f:cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
m=np.full((1280,720),255,np.uint8);m[:250]=0;m[720:]=0;m2=m.copy();m2[:250]=255
rf=[(t,f)+sift.detectAndCompute(gr(f),m2) for t,f in((t,ref(t)) for t in(20,21.5,25,27,48,52,56,35-1.2))]
N=int(S.get(7));fps=30
B=np.zeros((1280,720),np.uint8);B[98:242,96:624]=1  # уточняется ниже
fr=[S.read()[1] for _ in range(N)]
# маска плашки: тёмная и неподвижная на всех кадрах
mx=np.stack([f[60:270] for f in fr[::60]]).max(0).max(-1);mn=np.stack([f[60:270] for f in fr[::60]]).min(0).min(-1)
box=((mx<75)&(mx-mn<45)).astype(np.uint8);box=cv2.morphologyEx(box,cv2.MORPH_OPEN,np.ones((7,7)));box=cv2.morphologyEx(box,cv2.MORPH_CLOSE,np.ones((25,45)))
k,l,q_,_=cv2.connectedComponentsWithStats(box);box=(l==1+q_[1:,4].argmax()).astype(np.uint8)
for y in range(box.shape[0]):
    q0=np.where(box[y])[0]
    if len(q0):box[y,q0[0]:q0[-1]+1]=1
ys,xs=np.where(box);print('box',xs.min(),xs.max(),ys.min()+60,ys.max()+60)
M=np.zeros((1280,720),np.uint8);M[60:270]=box;M=cv2.dilate(M,np.ones((13,13)))
A=cv2.GaussianBlur(M.astype(np.float32),(0,0),4);A=np.clip((A-.15)/.5,0,1)[...,None]
ring=(cv2.dilate(M,np.ones((61,61)))-cv2.dilate(M,np.ones((7,7))))>0
ff=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 720x1280 -r 30 -i - -c:v libx264 -crf 12 -preset fast -pix_fmt yuv420p input/generated/musor/clean.mp4'.split(),stdin=subprocess.PIPE)
cuts=[round(a*fps) for a,b in sc]+[N];sheet=[]
for a,b in zip(cuts,cuts[1:]):
    hs=[]
    def match(f,c):
        k,d=sift.detectAndCompute(gr(f),m);best=(0,)
        for x in c:
            g=[p for p,q in bf.knnMatch(d,x[3],k=2) if p.distance<.75*q.distance]
            if len(g)<15:continue
            H,i=cv2.estimateAffinePartial2D(np.float32([x[2][p.trainIdx].pt for p in g]),np.float32([k[p.queryIdx].pt for p in g]),ransacReprojThreshold=1.5)
            if i is not None and i.sum()>best[0]:best=(int(i.sum()),x,H)
        return best
    mid=match(fr[(a+b)//2],rf);x=mid[1]
    H=mid[2];Y=slice(30,300)
    w=cv2.warpAffine(x[1],H,(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)[Y].astype(np.float32)
    F0=np.mean([fr[t][Y].astype(np.float32) for t in np.linspace(a,b-1,6).astype(int)],0)
    def band(ys):
        # смещение каждой колонки: DTW по усреднённому профилю полосы
        nz=lambda z:(z-cv2.GaussianBlur(z,(1,0) if 0 else (1,81),0))/(cv2.GaussianBlur(np.abs(z-cv2.GaussianBlur(z,(1,81),0)),(1,81),0)+1.5)
        p=np.hstack([nz(F0[u:v].mean(0)) for u,v in ys]);q_=np.hstack([nz(w[u:v].mean(0)) for u,v in ys]);K=26;ds=np.arange(-K,K+1);X=np.arange(720)
        C=np.stack([np.abs(p-q_[np.clip(X+d,0,719)]).mean(1)+.004*abs(d) for d in ds],1)
        C=cv2.blur(C.astype(np.float32),(1,9))
        D=C.copy();bt=np.zeros(C.shape,int)
        for i in range(1,720):
            c=np.stack([np.r_[9e9,D[i-1,:-1]]+.25,D[i-1],np.r_[D[i-1,1:],9e9]+.25]);j=c.argmin(0);bt[i]=j-1;D[i]+=c.min(0)
        j=D[-1].argmin();o=np.zeros(720)
        for i in range(719,-1,-1):o[i]=ds[j];j=np.clip(j+bt[i,j],0,2*K)
        return cv2.GaussianBlur(o.astype(np.float32).reshape(1,-1),(0,0),3)[0]
    ty,by=(50,60),(192,202)
    dt=db=band((ty,by))
    k_=np.clip((np.arange(270)-55)/(197-55),0,1)[:,None].astype(np.float32)
    mxx=(np.arange(720,dtype=np.float32)[None]+dt[None]*(1-k_)+db[None]*k_).astype(np.float32)
    w=cv2.remap(w,mxx,np.repeat(np.arange(270,dtype=np.float32)[:,None],720,1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    bl=lambda z:cv2.GaussianBlur(z.reshape(1,720,3),(0,0),6)[0]
    g1=np.clip(bl(F0[ty[0]:ty[1]].mean(0))/bl(w[ty[0]:ty[1]].mean(0)+1),.6,1.6);g2=np.clip(bl(F0[by[0]:by[1]].mean(0))/bl(w[by[0]:by[1]].mean(0)+1),.6,1.6)
    P=np.clip(w*(g1[None]*(1-k_[...,None])+g2[None]*k_[...,None]),0,255);al=A[Y]
    for t in range(a,b):
        o=fr[t].astype(np.float32);o[Y]=o[Y]*(1-al)+P*al
        o=o.clip(0,255).astype(np.uint8);ff.stdin.write(o.tobytes())
        if t==(a+b)//2:sheet.append(o[:420])
    print(a,b,mid[0],flush=True)

for j in (1,3,6,12):print('tail',N-j,fr[N-j].mean())
ff.stdin.close();ff.wait()
while len(sheet)%6:sheet.append(sheet[0]*0)
cv2.imwrite('work/clean.jpg',np.vstack([np.hstack(sheet[i:i+3]) for i in range(0,6,3)])[:,:])
