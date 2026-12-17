import json,re
def sentences(text):
    t=text.replace('\n',' ')
    parts=re.split(r'(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9"\'])',t)
    return [p.strip() for p in parts if p.strip()]
def align(segs,sents):
    m,k=len(segs),len(sents)
    ch=[len(re.sub(r'\d','',re.sub(r'\W','',s)))+sum(4*len(d)+2 for d in re.findall(r'\d+',s))+2 for s in sents]
    rate=sum(b-a for a,b in segs)/sum(ch)
    INF=1e18; D=[[INF]*(k+1) for _ in range(m+1)]; P={}
    D[0][0]=0
    for i in range(m+1):
        for j in range(k+1):
            if D[i][j]>=INF: continue
            for di in range(1,4):
                for dj in range(1,4):
                    if i+di>m or j+dj>k: continue
                    dur=segs[i+di-1][1]-segs[i][0]; c=sum(ch[j:j+dj])*rate
                    cost=D[i][j]+(dur-c)**2+0.15*(di-1)+0.15*(dj-1)
                    if cost<D[i+di][j+dj]: D[i+di][j+dj]=cost; P[(i+di,j+dj)]=(i,j)
    # backtrack: sentence index -> (start,end)
    res=[None]*k; i,j=m,k
    while (i,j)!=(0,0):
        pi,pj=P[(i,j)]
        a,b=segs[pi][0],segs[i-1][1]
        for q in range(pj,j): res[q]=(a,b,pj==q)  # block start flag
        i,j=pi,pj
    return res
import numpy as np, subprocess
_AUD={}
def env(n):
    if n not in _AUD:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'/home/claude/tk2/a{n}.mp3','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
        hop=80; e=np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0,len(x)-hop,hop)])
        _AUD[n]=20*np.log10(e+1e-9)
    return _AUD[n]
def split_blocks(R,S,n,ch):
    # give every sentence its own (start,end) by splitting multi-sentence blocks at micro pauses
    out=list(R); q=0
    while q<len(R):
        a,b,_=R[q]; j=q
        while j+1<len(R) and R[j+1][:2]==(a,b): j+=1
        if j>q:
            db=env(n); fr=lambda t:int(t*200)
            low=db[fr(a):fr(b)]<-34
            gaps=[];g0=None
            for i,v in enumerate(low):
                if v and g0 is None: g0=i
                if not v and g0 is not None:
                    if i-g0>=14: gaps.append(((g0+i)/2/200+a,g0/200+a,i/200+a))
                    g0=None
            cuts=[];tot=sum(ch[q:j+1]);acc=0
            for k in range(q,j):
                acc+=ch[k]; exp=a+(b-a)*acc/tot
                if gaps:
                    gm=min(gaps,key=lambda g:abs(g[0]-exp)); cuts.append((gm[1],gm[2])); gaps.remove(gm)
                else: cuts.append((exp,exp))
            cuts.sort(); st=a
            for k,(c0,c1) in zip(range(q,j),cuts): out[k]=(st,round(c0,2),True); st=round(c1,2)
            out[j]=(st,b,True)
        q=j+1
    return out
def structure(segs,text,first=False,n=None):
    S=sentences(text); R=align(segs,S)
    ch=[len(re.sub(r'\d','',re.sub(r'\W','',s)))+sum(4*len(d)+2 for d in re.findall(r'\d+',s))+2 for s in S]
    if n is not None: R=split_blocks(R,S,n,ch)
    low=[s.replace('İ','i').replace('I','ı').lower() for s in S]
    def idx(pred):
        for q,s in enumerate(low):
            if pred(s): return q
        return None
    i_close=idx(lambda s:s.startswith('cevabını yorumlara'))
    i_new=idx(lambda s:s.startswith('yeni soru'))
    i_hook=idx(lambda s:s.startswith('ilk aklına'))
    i_wr=idx(lambda s:s.startswith('yanlış'))
    st=lambda q:R[q][0]
    en=lambda q:R[q][1]
    d=dict(S=S,R=R)
    if first:
        d.update(hook=(st(i_hook),en(i_hook)),q=(st(i_hook+1),en(i_close-1)))
    else:
        d.update(wrong=(st(0),en(i_wr)),correct=(st(i_wr+1),en(i_new-1)),new=(st(i_new),en(i_new)),
                 hook=(st(i_hook),en(i_hook)),q=(st(i_hook+1),en(i_close-1)))
    d['qsents']=[(S[q],R[q][0],R[q][1]) for q in range(i_hook+1,i_close)]
    return d
if __name__=='__main__':
    import sys
    L=json.load(open('/home/claude/nutz-yayin/library.json')); TK={i['n']:i for i in L['items'] if i['cat']=='ters-kose'}
    sg=json.load(open('segs.json'))
    for n in range(1,11):
        d=structure([tuple(x) for x in sg[str(n)]['segs']],TK[n]['voice'],first=(n==1),n=n)
        print(n,{k:v for k,v in d.items() if k not in('S','R')})
