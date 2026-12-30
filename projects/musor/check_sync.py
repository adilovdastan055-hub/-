"""Проверка губ: каждый кадр со спикером в готовом видео должен совпадать с тем же кадром базы.
python3 check_sync.py video.mp4 [первый кадр в базе]"""
import numpy as np,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as P
W,H=90,160;off=int(sys.argv[2]) if len(sys.argv)>2 else 0
def fr(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f'scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True,check=True).stdout
    z=np.frombuffer(b,np.uint8).reshape(-1,H,W)[:,52:92,15:75].reshape(-1,2400).astype(np.float32)
    z-=z.mean(1,keepdims=True);return z/(np.linalg.norm(z,axis=1,keepdims=True)+1e-6)
b,v=P(2).map(fr,('work/base.mp4',sys.argv[1]));v=v[:2400];C=v@b.T;j=C.argmax(1);m=C.max(1)
i=np.arange(len(v))+off;ok=(m>.97)&(i>=81);d=(j-i)[ok];same=C[np.arange(len(v)),i][ok]>m[ok]-.0005
bad=[(int(a),int(k)) for a,k,s in zip(i[ok],d,same) if not s]
print('кадров со спикером:',ok.sum(),'не на месте:',len(bad),bad[:8]);sys.exit(bool(bad) or not ok.sum())
