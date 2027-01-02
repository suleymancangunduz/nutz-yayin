import numpy as np,json,wave
SR=48000;W=json.load(open('words.json'));O=W
A0=[x['start'] for x in W];w=lambda i:A0[i]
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
def cam(d=1.1):
    t=T(d);s=np.zeros(len(t))
    for k in range(26):
        i=int(rng.random()**2*.55*SR);f=2400+rng.random()*5200;u=t[:len(t)-i];s[i:]+=np.sin(2*np.pi*f*u)*np.exp(-u*(14+rng.random()*20))*.28
    return s+hp(rng.normal(size=len(t)),3000)*np.exp(-t*18)*.6
add(.1,stamp(),-10);add(.5,popf(200),-16);add(1.0,popf(180),-16);add(w(3)-.1,whoosh(.6),-15);add(w(5),stamp(),-10);add(w(10),ding(523),-13);add(w(12),popf(),-14)
add(w(16),stamp(),-12);add(w(24)-.1,ding(784),-15);add(w(25),beep(),-22);add(w(28),cam(),-5);add(w(32)-.1,stamp(),-3);add(w(33),popf(200),-12)
for i in(38,41,43):add(w(i)-.2,whoosh(.45),-16);add(w(i)+.2,popf(420),-14)
add(w(51),stamp(),-13)
for i in(54,59,66):add(w(i),popf(360),-12)
add(w(75),stamp(),-10);add(w(76),ding(440),-15)
for i in(7,16,31,51,75):add(max(0,w(i)-.35),whoosh(.5),-17)
add(W[-1]['end']+.3,popf(),-13);add(W[-1]['end']+.45,popf(520),-13)
y=np.clip(y[:round(TOT*30)*SR//30],-1,1);f=wave.open('sfx.wav','w');f.setparams((1,2,SR,0,'NONE',''));f.writeframes((y*32767).astype('<i2').tobytes());open('N','w').write(str(round(TOT*30)));print(round(TOT*30))
