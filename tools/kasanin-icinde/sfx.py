import numpy as np,json,wave
SR=48000;W=json.load(open('words2.json'));O=json.load(open('words.json'))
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
add(3.6,lp(down(),2600),-11);add(3.65,stamp(),-9);add(4.75,popf(),-13);add(5.1,popf(520),-13);add(6.1,stamp(),-11)
for q in(8.23,24.37,35.77,42.5):add(q,whoosh(),-15)
add(9.16,popf(),-13);add(9,sizz(15),-21)
for q,f in((13.36,392),(14.72,494),(15.9,659)):add(q,ding(f),-15)
add(22.45,stamp(),-11);add(22.95,whoosh(.25),-16);add(23.52,ding(784),-13)
for q in(27.28,30.12,32.7):add(q,popf(360),-11)
for i in range(10):add(28+i*.14,popf(200+i*14),-19)
add(31.5,stamp(),-13);add(33.72,stamp(),-9);add(34,popf(),-14)
add(36.9,popf(),-13)
for i in range(3):add(39.1+i*.22,beep(),-16)
add(40.35,whoosh(1.6),-15);add(41.36,ding(988),-13);add(42.7,popf(),-11);add(42.9,popf(520),-11);add(43.0,ding(784),-14);add(43.15,ding(1175),-15)
y=np.clip(y[:round(TOT*30)*SR//30],-1,1);w=wave.open('sfx.wav','w');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((y*32767).astype('<i2').tobytes());print(round(TOT*30))
