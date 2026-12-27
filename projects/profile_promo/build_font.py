"""Дисплейный шрифт под референс: Montserrat Black (OFL) + перерисованные буквы
(высокая «к», волосяные перемычки/диагонали, треугольные точки)."""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
f=TTFont(sys.argv[1])
if 'fvar' in f: f=instantiateVariableFont(f,{'wght':900})
cm=f.getBestCmap(); gs=f['glyf']; hm=f['hmtx']; U=f['head'].unitsPerEm/1000
XH=gs[cm[ord('н')]].yMax; CH=gs[cm[ord('Н')]].yMax; ASC=gs[cm[ord('l')]].yMax
S=215*U; T=46*U; LSB=52*U
def put(ch,w,polys,desc=0):
    p=TTGlyphPen(None)
    for q in polys:
        a=sum((q[i][0]*q[(i+1)%len(q)][1]-q[(i+1)%len(q)][0]*q[i][1]) for i in range(len(q)))
        q=q if a<0 else q[::-1]   # внешние контуры — по часовой
        p.moveTo(tuple(map(round,q[0])))
        for pt in q[1:]: p.lineTo(tuple(map(round,pt)))
        p.closePath()
    n=cm[ord(ch)]; g=p.glyph(); gs[n]=g; g.recalcBounds(gs); hm[n]=(round(w),g.xMin)
R=lambda x,y,w,h:[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def pair(lo,up,fn):
    fn(lo,XH,1.0); fn(up,CH,1.12)
def en(c,H,k):
    s=S*k; g=95*U*k; W=2*s+g; y=H*.5-T/2
    put(c,W+2*LSB,[R(LSB,0,s,H),R(LSB+s+g,0,s,H),R(LSB+s-5,y,g+10,T)])
def ii(c,H,k,breve=False):
    s=S*k; g=120*U*k; x2=LSB+s+g
    P=[R(LSB,0,s,H),R(x2,0,s,H),[(LSB+s-5,0),(LSB+s+T*1.3,0),(x2+5,H),(x2-T*1.3,H)]]
    if breve: m=LSB+s+g/2; P.append([(m-120*U,H+190*U),(m+120*U,H+190*U),(m,H+45*U)])
    put(c,2*s+g+2*LSB,P)
def em(c,H,k):
    s=S*k*.95; g=230*U*k; x2=LSB+s+g; m=LSB+s+g/2
    put(c,2*s+g+2*LSB,[R(LSB,0,s,H),R(x2,0,s,H),
      [(LSB+s-5,H),(LSB+s+T*1.1,H),(m+T*.5,0),(m-T*.5,0)],[(x2+5,H),(x2-T*1.1,H),(m-T*.5,0),(m+T*.5,0)]])
def yery(c,H,k):
    pass
pair('н','Н',en); pair('и','И',ii); pair('м','М',em)
ii('й',XH,1,True); ii('Й',CH,1.12,True)
# «к» = латинская k с выносным элементом
gs[cm[ord('к')]]=gs[cm[ord('k')]]; hm[cm[ord('к')]]=hm[cm[ord('k')]]
# треугольная точка у i
def ti(ch,base):
    g=cm[ord(ch)]; w=S+2*LSB; m=w/2
    put(ch,w,[R(LSB,0,S,XH),[(m-125*U,XH+215*U),(m+125*U,XH+215*U),(m,XH+50*U)]])
ti('i',0); ti('і',0)
# «ё»: база + два треугольника
from fontTools.pens.recordingPen import DecomposingRecordingPen
rp=DecomposingRecordingPen(f.getGlyphSet()); f.getGlyphSet()[cm[ord('е')]].draw(rp)
p=TTGlyphPen(None); rp.replay(p); w=hm[cm[ord('е')]][0]
for m in (w/2-120*U,w/2+120*U):
    p.moveTo((round(m-95*U),round(XH+190*U)));p.lineTo((round(m+95*U),round(XH+190*U)));p.lineTo((round(m),round(XH+55*U)));p.closePath()
n=cm[ord('ё')]; gs[n]=p.glyph(); hm[n]=(w,0)
for t in ('GPOS','GSUB','GDEF','STAT','avar','HVAR','MVAR'):
    if t in f: del f[t]
for r in f['name'].names:
    if r.nameID in (1,3,4,6,16): r.string='AdilovDisplay'
f.save('fonts/AdilovDisplay.ttf'); print('ok',XH,CH,ASC)
