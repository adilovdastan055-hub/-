"""Вырезает из скриншотов профиля аватар, обложки, хайлайты -> assets/"""
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFilter
a,b=[Image.open(p).convert('RGB') for p in sys.argv[1:3]]; k=1290/923
def crop(i,x0,y0,x1,y1): return i.crop([round(v*k) for v in (x0,y0,x1,y1)])
# аватар: верх закрыт заметкой — берём его из маленькой иконки той же фотографии в навбаре
N=640; r=N/2
def circ(im,cx,cy,R): return im.transform((N,N),Image.AFFINE,(2*R/N,0,cx-R,0,2*R/N,cy-R),Image.BICUBIC)
hd=circ(b,20*k+150,230*k+215,127); q=98/750
nv=circ(a,740*k+374*q,1850*k+412*q,272*q)
H=np.asarray(hd,float); V=np.asarray(nv,float)
best=min(((np.abs(H[340:460,200:440]-np.roll(V,(dy,dx),(0,1))[340:460,200:440]).mean(),dy,dx) for dy in range(-24,25,2) for dx in range(-24,25,2)))
print('align',best); V=np.roll(V,best[1:],(0,1))
m=Image.new('L',(N,N),255); d=ImageDraw.Draw(m); d.rectangle((0,0,N,232),fill=0); d.ellipse((120,150,240,290),fill=0); d.ellipse((430,420,720,720),fill=0)
M=np.asarray(m.filter(ImageFilter.GaussianBlur(14)),float)[...,None]/255
O=(H*M+V*(1-M)).clip(0,255)
red=(O[...,0]>1.35*O[...,1]); red[:,:430]=0; red[:440]=0
rm=np.asarray(Image.fromarray((red*255).astype('uint8')).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(5)),float)[...,None]/255
O=O*(1-rm)+np.array([34,31,33])*rm
Image.fromarray(O.astype('uint8')).crop((22,22,618,618)).resize((640,640),Image.LANCZOS).save('assets/avatar.png')
X=[(0,306),(309,614),(617,922)]
for i,(x0,x1) in enumerate(X):
    crop(b,x0,1428,x1,1822).resize((900,1200),Image.LANCZOS).save(f'assets/post{i}.jpg',quality=95)
    crop(a,x0,630,x1,1036).resize((900,1200),Image.LANCZOS).save(f'assets/post{i+3}.jpg',quality=95)
for i,x in enumerate((274,450,626,802)): crop(b,x-67,1121,x+67,1255).resize((360,360),Image.LANCZOS).save(f'assets/hl{i}.png')
for i,y in enumerate((540,583,669)): crop(b,34,y,80,y+46).resize((130,130),Image.LANCZOS).save(f'assets/em{i}.png')
