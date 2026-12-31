import numpy as np,wave
sr=48000;N=2*sr;o=np.zeros((N,2));rng=np.random.default_rng(3)
def add(x,t,g=1,pan=0.):
    i=int(t*sr);n=min(len(x),N-i);p=np.full(len(x),pan) if np.isscalar(pan) else pan
    o[i:i+n,0]+=(x*g*np.sqrt((1-p)/2))[:n];o[i:i+n,1]+=(x*g*np.sqrt((1+p)/2))[:n]
def T(d):return np.arange(int(d*sr))/sr
def whoosh(d,f0,f1,pk=.6):
    t=T(d);u=t/d;x=rng.standard_normal(len(t));f=f0*(f1/f0)**u;lo=bp=0;y=np.empty(len(t))
    for i in range(len(t)):
        c=2*np.sin(np.pi*min(f[i],7000)/sr);lo+=c*bp;h=x[i]-lo-.7*bp;bp+=c*h;y[i]=bp
    e=np.where(u<pk,(u/pk)**2,((1-u)/(1-pk))**1.5);return y/np.abs(y).max()*e
def tone(fs,d,k,at=.003):
    t=T(d);return sum(a*np.sin(2*np.pi*f*t) for f,a in fs)*np.exp(-k*t)*np.minimum(1,t/at)
add(whoosh(.42,300,2600,.45),0,.4)
w=whoosh(.42,2600,500,.8);add(w,.39,.42,np.linspace(-.8,-.1,len(w)))
t=T(.45);add(np.sin(2*np.pi*(48*t+(150-48)/22*(1-np.exp(-22*t))))*np.exp(-9*t),.8,1.0)   # удар
add(rng.standard_normal(2400)*np.exp(-np.arange(2400)/350),.8,.25)
with wave.open('a/click.wav') as f:c=np.frombuffer(f.readframes(f.getnframes()),'<i2')/32768   # родной клик
i=np.argmax(np.abs(c)>.02);c=c[i:];add(c/np.abs(c).max(),.8,.5)
for j,f in enumerate([1046,1318,1568,2093]):add(tone([(f,1),(f*2,.3)],.4,11),.86+j*.075,.16,(j-1.5)*.3)
w=whoosh(.5,500,3200,.55);add(w,1.08,.38,np.linspace(-.3,.9,len(w)))
for d in(1.1,1.17):add(tone([(420,1),(528,.8),(840,.2)],.06,8,.008),d,.12,.3)           # би-бип
add(tone([(1568,1),(3136,.4)],.5,7),1.21,.28)
for d in(1.34,1.43,1.52):add(tone([(2637,1),(5480,.45),(7100,.2)],.45,10),d,.13,.25)      # колокольчик
o[-4800:]*=np.linspace(1,0,4800)[:,None];o=np.tanh(o*1.1);o*=.89/np.abs(o).max()
with wave.open('a/mix.wav','wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes((o*32767).astype('<i2').tobytes())
