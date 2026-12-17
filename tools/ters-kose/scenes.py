import cv2,numpy as np,json
V='/home/claude/nutz-yayin/videos/ters-kose/'
def scenes(n):
    cap=cv2.VideoCapture(V+f'ters_kose_{n}_v2.mp4'); fps=cap.get(5); i=0; rows=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        if i%3==0:
            b=f[520:530,100:980].reshape(-1,3).mean(0); bar=f[1435:1460,150:930]
            sat=(bar.max(2).astype(int)-bar.min(2)).mean()
            rows.append((i/fps,b,sat))
        i+=1
    green=lambda b:b[1]>40 and b[2]<25
    tc=next((t for t,b,s in rows if green(b)),None)
    after=[r for r in rows if tc is None or r[0]>tc]
    tq=next((t for t,b,s in after if not green(b) and abs(b[2]-60)<6 and abs(b[1]-23)<6),0.0) if tc else 0.0
    tcd=next(t for t,b,s in rows if s>40 and t>=tq)
    tce=next(t for t,b,s in rows if t>tcd and s<35)
    return dict(tc=tc,tq=tq,tcd=tcd,tce=tce,dur=i/fps)
if __name__=='__main__':
    out={n:scenes(n) for n in range(1,11)}
    for n,v in out.items(): print(n,v)
    json.dump(out,open('scenes.json','w'))
