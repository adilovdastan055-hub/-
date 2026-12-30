"""Цветные вырезки: жёлтая сетка (фон синий) и зелёный контейнер (фон маджента)."""
import cv2,numpy as np
O='input/generated/musor/';t=[]
for n in('cage_y','bin_g','bin_go'):
    im=cv2.imread(f'work/raw2/{n}.png').astype(np.float32);s=1400/max(im.shape[:2]);im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA);b,g,r=cv2.split(im)
    k=b-np.maximum(r,g) if n=='cage_y' else np.minimum(r,b)-g
    a=(1-np.clip((k-25)/110,0,1)).astype(np.float32)
    if n=='cage_y':a=np.minimum(a,1-np.clip((k/(b+12)-.02)/.22,0,1)).astype(np.float32);a=np.clip((a-.25)/.6,0,1)
    if n=='bin_go':a=np.minimum(a,1-np.clip((k/(np.minimum(r,b)+20)-.10)/.18,0,1)).astype(np.float32)  # тень на мадженте
    if n=='cage_y':b=np.minimum(b,np.minimum(r,g))
    else:ex=np.maximum(np.minimum(r,b)-g,0);r=r-ex;b=b-ex
    rgb=np.dstack([b,g,r])/np.maximum(a,.4)[...,None]
    m=(a>.5).astype(np.uint8);_,l,st,_=cv2.connectedComponentsWithStats(m);keep=np.isin(l,[j for j in range(1,len(st)) if st[j,4]>st[1:,4].max()*.004]);a*=cv2.dilate(keep.astype(np.uint8),np.ones((3,3)))
    p=26;a=cv2.copyMakeBorder(a,p,p,p,p,cv2.BORDER_CONSTANT);rgb=cv2.copyMakeBorder(rgb,p,p,p,p,cv2.BORDER_REPLICATE);h,w=a.shape
    cage=n=='cage_y';z=cv2.resize(np.random.default_rng(3).random((h//10+2,w//10+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
    # у сетки контур только снаружи: ячейки остаются прозрачными
    base=cv2.morphologyEx((a>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((61,61))) if cage else (a>.5).astype(np.uint8)
    d=cv2.distanceTransform(1-base,cv2.DIST_L2,5);A=np.where(base>0,a,np.maximum(np.clip(9+(z-.5)*7-d+.5,0,1),a))
    y,x=np.mgrid[0:h,0:w];dot=(np.sin((x+y)*.55)*np.sin((x-y)*.55))[...,None];al=a[...,None]
    c=np.clip((np.clip(rgb,0,255)-128)*1.08+134+dot*(10 if cage else 20),0,255)
    out=np.dstack([c*al+np.array([236,243,246])*(1-al),A*255])if not cage else np.dstack([np.where(base[...,None]>0,c,c*al+np.array([236,243,246])*(1-al)),A*255])
    out=out.clip(0,255).astype(np.uint8);ys,xs=np.where(A>.3);out=out[ys.min():ys.max()+1,xs.min():xs.max()+1];s=1100/max(out.shape[:2]);out=cv2.resize(out,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    cv2.imwrite(O+n+'.png',out);print(n,out.shape)
    v=np.full((1120,1120,3),(150,80,40),np.float32);h,w=out.shape[:2];q=out[...,3:]/255.;v[:h,:w]=v[:h,:w]*(1-q)+out[...,:3]*q;t.append(v)
cv2.imwrite('work/col.png',np.hstack(t).astype(np.uint8)[::2,::2])
