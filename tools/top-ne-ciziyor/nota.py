# Für Elise (Beethoven, 1810): iki elin onaltılıkları birleşince kesintisiz akıyor, her sekişe bir nota düşüyor
import json,numpy as np,wave
K={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def M(s): return K[s[0]]+(1 if '#' in s else 0)+12*(int(s[-1])+1)
A="""E5 D#5
E5 D#5 E5 B4 D5 C5
A4+A2 E3 A3 C4 E4 A4
B4+E2 E3 G#3 E4 G#4 B4
C5+A2 E3 A3 E4 E5 D#5
E5 D#5 E5 B4 D5 C5
A4+A2 E3 A3 C4 E4 A4
B4+E2 E3 G#3 E4 C5 B4
A4+A2 E3 A3 B4 C5 D5
E5+C3 G3 C4 G4 F5 E5
D5+G2 G3 B3 F4 E5 D5
C5+A2 E3 A3 E4 D5 C5
B4+E2 E3 E4 E5 E4 E5
E6 D#5 E5 D#5 E5 D#5
E5 D#5 E5 B4 D5 C5
A4+A2 E3 A3 C4 E4 A4
B4+E2 E3 G#3 E4 G#4 B4
C5+A2 E3 A3 E4 E5 D#5
E5 D#5 E5 B4 D5 C5
A4+A2 E3 A3 C4 E4 A4
B4+E2 E3 G#3 E4 C5 B4""".split()
n=len(A);t=[.35]
for i in range(1,n): t.append(t[-1]+np.interp(i,[0,40,n],[.2,.185,.145]))
melo=[(t[i],[M(x) for x in A[i].split('+')]) for i in range(n)]
T0=t[-1]+.16;T1=33.0                     # T0'dan sonra top hızlanır, T1'de resim tamam
TOP=2050;m=TOP-n;u=np.linspace(0,1,m);r=np.cumsum(np.exp(np.linspace(0,-3.0,m)));r=(r-r[0])/(r[-1]-r[0])
hiz=[float(T0+(T1-T0)*x) for x in r]
bt=[float(x) for x in t]+hiz
assert len(bt)==TOP and all(b>a for a,b in zip(bt,bt[1:]))
# hızlanma bölümünde kulak 2050 sekişi ayıramaz: aynı akor çalınan gamla, giderek sıklaşarak
run=[];x=T0;i=0;sc=[57,60,64,69,72,76,81,76,72,69,64,60,56,59,64,68,71,76,80,76,71,68,64,59]
while x<T1-.12: run.append((x,[sc[i%24]+(12 if x>T1-2.4 else 0)]+([33 if i%24<12 else 40] if i%12==0 else [])));i+=1;x+=np.interp(x,[T0,T1],[.145,.055])
son=[(T1,[33,45,57,61,64,69,73,76,81]),(T1+.5,[88]),(T1+.68,[85]),(T1+.86,[88]),(T1+1.04,[93])]
SR=48000;DUR=39.5;y=np.zeros(int((DUR+3)*SR))
def ses(p,g=.16):
    f=440*2**((p-69)/12);d=2.6 if p<52 else 1.7;q=np.arange(int(d*SR))/SR
    s=sum(a*np.sin(2*np.pi*f*h*(1+.0004*h*h)*q)*np.exp(-q*(2.0+h*1.1)*(f/440)**.35) for h,a in((1,1),(2,.45),(3,.2),(4,.11),(6,.04)))
    return g*s*np.minimum(1,q*450)
for x,ps in melo+run+son:
    for j,p in enumerate(ps):
        s=ses(p,.17 if x<T0 or x>=T1 else .12)*(1 if j==0 or x>=T1 else .8);k=int(x*SR);y[k:k+len(s)]+=s
w=y.copy()
for d,g in((.031,.22),(.047,.18),(.071,.14),(.113,.1),(.17,.07)): k=int(d*SR);w[k:]+=g*y[:-k]
w=w[:int(DUR*SR)];w*=np.minimum(1,(DUR-np.arange(len(w))/SR)/.8);w=np.tanh(w*1.1/np.abs(w).max()*1.3)*.85
f=wave.open('ses.wav','w');f.setparams((1,2,SR,0,'NONE',''));f.writeframes((w*32767).astype('<i2').tobytes())
json.dump(dict(bt=bt,n=n,T0=T0,T1=T1,DUR=DUR),open('bt.json','w'));print(n,round(T0,2),len(run))
