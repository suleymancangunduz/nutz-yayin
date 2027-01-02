import numpy as np,json,wave
SR=48000;W=json.load(open('words.json'));O=json.load(open('words.json'))
a=[x['start'] for x in W]+[W[-1]['end']];b=[x['start'] for x in O]+[O[-1]['end']]
inv=lambda t:float(np.interp(t,b,a)) if t<b[-1] else a[-1]+t-b[-1]
TOT=a[-1]+2.9;y=np.zeros(int((TOT+1)*SR));rng=np.random.default_rng(4)
def add(t,s,g):
    i=int(inv(t)*SR);n=min(len(s),len(y)-i);y[i:i+n]+=s[:n]*10**(g/20)
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,f):
    X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(q/f)**4),len(x))
def hp(x,f): return x-lp(x,f)
def whoosh(d=.5): t=T(d);n=rng.normal(size=len(t));return (lp(n,900)*3+hp(lp(n,4000),900))*np.sin(np.pi*t/d)**2*.5
def popf(f=420): t=T(.13);return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*32)
def stamp(): t=T(.4);return np.sin(2*np.pi*(70*t+30*np.exp(-t*25)/-25*4))*np.exp(-t*13)+lp(rng.normal(size=len(t)),1800)*np.exp(-t*45)*.9
def ding(f=880): t=T(.9);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.25*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*6)*.5
def down(): t=T(.7);f=620*np.exp(-t*3)+70;return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.35*np.exp(-t*2.5)
def sizz(d): t=T(d);return hp(rng.normal(size=len(t)),3500)*(.6+.4*np.sin(t*9))*np.minimum(1,t/1.5)*np.minimum(1,(d-t)/.4)*.25
def beep(): t=T(.14);return np.sin(2*np.pi*1180*t)*np.minimum(1,t*200)*np.minimum(1,(.14-t)*60)*.5

def skid(d=.75): t=T(d);f=900+250*np.sin(t*23)+200*rng.normal(size=len(t)).cumsum()/SR;return (np.sin(2*np.pi*np.cumsum(f)/SR)*.5+hp(rng.normal(size=len(t)),2500)*.5)*np.minimum(1,t*40)*np.maximum(0,1-t/d)**1.3*.6
def motor(d): t=T(d);f=70+80*t/d;return lp(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),500)*np.sin(np.pi*t/d)*.5
def boing(): t=T(.5);return np.sin(2*np.pi*(300*t+60*np.sin(t*28)/28*6))*np.exp(-t*7)*.5
add(.78,skid(),-13);add(.92,popf(),-11);add(4.3,popf(),-14);add(6.8,popf(360),-13);add(8.12,popf(480),-13)
for q in(9.44,10.24,11.04):add(q,beep(),-15)
add(11.74,whoosh(.4),-13);add(11.8,boing(),-9);add(11.82,ding(784),-14);add(14.2,popf(520),-15);add(15.45,skid(.6),-17);add(16,whoosh(1.1),-15)
add(17.75,popf(300),-13);add(18.2,popf(620),-13);add(20.75,boing(),-11);add(22.85,popf(),-13);add(22.9,motor(3),-13);add(26.25,boing(),-11)
add(27.5,whoosh(.5),-15);add(28.62,ding(784),-13);add(29.75,popf(),-13);add(29.9,popf(520),-13)
y=np.clip(y[:round(TOT*30)*SR//30],-1,1);w=wave.open('sfx.wav','w');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes());open('N','w').write(str(round(TOT*30)));print(round(TOT*30))
