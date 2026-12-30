import cv2,numpy as np,glob,os
O='input/generated/musor/'
rng=np.random.default_rng(3)
info=[];th=[]
for f in sorted(glob.glob('work/raw/*.png')):
    n=os.path.basename(f)[:-4];im=cv2.imread(f)
    if n in('gravel','paper'):
        cv2.imwrite(O+n+'.jpg',cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),[1,90]);print(n,im.shape);continue
    i=im.astype(np.float32);g=i[...,1]-np.maximum(i[...,0],i[...,2])
    a=1-np.clip((g-25)/90,0,1)
    gray=np.minimum(np.maximum(i[...,0],i[...,2])*.6+np.minimum(i[...,1],np.maximum(i[...,0],i[...,2]))*.4,255)
    # unmix green, contrast
    gray=gray/np.maximum(a,.35);gray=np.clip((gray-128)*1.12+134,0,255)
    m=(a>.5).astype(np.uint8)
    k,l,s,_=cv2.connectedComponentsWithStats(m)
    if k>1:
        big=s[1:,4].max();keep=np.isin(l,[j for j in range(1,k) if s[j,4]>big*.004]);a=a*cv2.dilate(keep.astype(np.uint8),np.ones((3,3)))
    ys,xs=np.where(a>.5);p=0 if n in('belt','houses','hill') else 24
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    a=a[y0:y1,x0:x1];gray=gray[y0:y1,x0:x1]
    a=cv2.copyMakeBorder(a,24,24 if p else 0,p,p,0);gray=cv2.copyMakeBorder(gray,24,24 if p else 0,p,p,0,value=255)
    # white paper outline, slightly irregular
    r=4 if n=='cage' else 9
    noise=cv2.resize(rng.random((a.shape[0]//10+2,a.shape[1]//10+2)).astype(np.float32),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
    d=cv2.distanceTransform((a<.5).astype(np.uint8),cv2.DIST_L2,5)
    out=np.clip(r+(noise-.5)*(3 if n=='cage' else 7)-d+.5,0,1)
    A=np.maximum(out,a);C=244*(1-a)+gray*a
    r_=np.dstack([C-6*(1-a),C-2*(1-a),C,A*255]).clip(0,255).astype(np.uint8)
    s_=min(1,1100/max(r_.shape[:2]));r_=cv2.resize(r_,None,fx=s_,fy=s_,interpolation=cv2.INTER_AREA)
    cv2.imwrite(O+n+'.png',r_);print(n,r_.shape)
    h=260;t=cv2.resize(r_,(int(r_.shape[1]*h/r_.shape[0]),h)) if r_.shape[1]<2*r_.shape[0] else cv2.resize(r_,(500,int(r_.shape[0]*500/r_.shape[1])))
    c=np.full((270,510,3),(150,80,40),np.uint8);t=t[:270,:510];al=t[...,3:]/255.;c[:t.shape[0],:t.shape[1]]=c[:t.shape[0],:t.shape[1]]*(1-al)+t[...,:3]*al;th.append(c)
while len(th)%4:th.append(th[0]*0)
cv2.imwrite('work/assets.jpg',np.vstack([np.hstack(th[i:i+4]) for i in range(0,len(th),4)]))
