"""Ters Köşe yeni format (#13+): soru ilk karede, 3 sn geri sayım, 'arkadaşına gönder' kapanışı.
python3 yap.py kare 13 14 ... | python3 yap.py video 13 14 ..."""
import sys,json,os,subprocess
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));SES=os.environ.get('SES',H+'/ses');SFX=os.environ.get('SFX',H+'/../sfx');OUT=H+'/out';os.makedirs(OUT,exist_ok=True)
def W(s): return [[a,float(b)] for a,b in (x.split('@') for x in s.split())]
# kelime@başlangıç ; qe: son soru kelimesinin bitişi ; cs: çağrının başlangıcı ; q2: asıl sorunun başlangıcı
E={13:dict(words=W('Yüz@0 zam@1.68 indirim@3.92 Şimdi@5.16'),qe=6.32,q2=5.16,next="Doğru cevap #14'ün başında"),
14:dict(words=W('üç@.56 del.@2.64 Açınca@3.36'),qe=4.92,q2=3.36,next="Doğru cevap #15'in başında"),
15:dict(words=W('Bardak@0 taşar@4.56'),qe=5.52,q2=3.57,next="Doğru cevap #16'nın başında"),
16:dict(words=W('beş@1.12 yazı@2.2 Altıncıda@3.32'),qe=6.16,q2=3.32,next="Doğru cevap #17'nin başında"),
17:dict(words=W('sekizde@.48 dokuza@3.44 kaç@5.2'),qe=6.56,q2=4.83,next="Doğru cevap #18'in başında"),
18:dict(words=W('Tavaya@0 yüzü@2.2 Üç@4.32'),qe=6.8,q2=4.32,next="Doğru cevap #19'un başında"),
19:dict(words=W('Işık@3.24 kaç@7.12'),qe=8.24,q2=6.72,next="Doğru cevap #20'nin başında"),
20:dict(words=W('yüz@1.04 yetmiş@3.92 otuz@5.68 zararı@7.76'),qe=8.92,q2=7.32,next="Cevabını yorumlara yaz!")}
# kapanış çağrısı: çiftler 'Bilemez', tekler 'Yanlış bilecek'; #20 kendi kaydını kullanır
for n in E: E[n]['cta']=['“Bilemez” dediğin' if n%2==0 else '“Yanlış bilecek” dediğin','arkadaşına gönder!']
# #15-#19: abone çağrısı; gün yazılmaz, Shorts haftalarca izleniyor. Dosya adı v3
ABONE={n:('Cevap bir sonraki bölümde',0,3.85) for n in range(15,19)}|{19:('Cevap final bölümünde',4.0,7.66)}
for n,a in ABONE.items(): E[n].update(cta=[a[0],'Abone ol, kaçırma!'],abone=1)
V=lambda n:'v3' if n in ABONE else 'v2'
CAGRI=lambda n:('abone',*ABONE[n][1:]) if n in ABONE else ('cagri20',0,3.68) if n==20 else ('cagri',0,2.18) if n%2==0 else ('cagri',2.22,4.64)
CEVAP=lambda n:'s19' if n>18 else 'cevap'
KAPAK={13:4.8,14:2.95,15:5.2,16:4.58,17:5.0,18:5.0,19:8.0,20:8.6}
C={13: ("#12'nin cevabı", 'Saat 9', 'Ayna sağ ile solu çevirir', 0, 2.72), 14: ("#13'ün cevabı", '96 TL', "İndirim 120 TL'den yapıldı", 2.96, 6.08), 15: ("#14'ün cevabı", '8 delik', 'Her katlamada delik ikiye katlanır', 6.3, 9.0), 16: ("#15'in cevabı", 'Taşmaz', 'Buz zaten yerini kaplıyordu', 9.18, 11.72), 17: ("#16'nın cevabı", '%50', 'Para önceki atışları hatırlamaz', 11.9, 14.56), 18: ("#17'nin cevabı", '1 saat sonra', "Akrepli saat akşam 9'da çalar", 14.78, 17.52), 19: ("#18'in cevabı", '3 dakika', 'Tava hiç boş kalmaz, tostları sırayla çevir', 8.7, 11.5), 20: ("#19'un cevabı", '3 çorap', 'İki renk var, üçüncü mutlaka eşleşir', 11.66, 14.16)}
HIZ=1.15
for n,c in C.items(): E[n].update(prev=c[:3],off=round(((c[4]-c[3])/HIZ+.08)*30)/30)
def tl(e): cd=e['qe']-.05+.2; return cd,cd+3
def main():
    mode,eps=sys.argv[1],[int(x) for x in sys.argv[2:]]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=b.new_page(viewport=dict(width=1080,height=1920))
        pg.goto('file://'+H+'/sahne.html');pg.evaluate("document.fonts.load('700 50px Poppins')")
        shot=lambda n,t,m='':(pg.evaluate('([n,t,m])=>draw(n,t,m)',[n,t,m]),pg.screenshot(type='jpeg',quality=92))[1]
        for n in eps:
            e=E[n];e['q_end']=e['qe']-.05;cd,ce=tl(e);pg.evaluate('m=>setup(m)',{k:v for k,v in e.items()})
            cf,c0,c1=CAGRI(n);tot=ce+(c1-c0)+.45;N=round((tot+e['off'])*30)
            if mode=='kare':
                for i,t in enumerate([-e['off']+.4,e['q2']*.55,e['q2']+.8,cd+1.1,ce+1.2]): open(f'{OUT}/k{n}_{i}.jpg','wb').write(shot(n,t))
                open(f'{OUT}/k{n}_5.jpg','wb').write(shot(n,KAPAK[n],'kapak'));continue
            open(f'{OUT}/ters_kose_{n}_kapak_v2.jpg','wb').write(shot(n,KAPAK[n],'kapak'))
            tmp=f'{OUT}/t{n}.mp4'
            if not os.path.exists(tmp):
             ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30',tmp],stdin=subprocess.PIPE)
             for i in range(N): ff.stdin.write(shot(n,i/30-e['off']))
             ff.stdin.close();assert ff.wait()==0
            o=e['off'];ms=lambda x:int((x+o)*1000);a0,a1=C[n][3:];f=[f"[1]atrim=0:{e['qe']},afade=t=out:st={e['qe']-.05}:d=0.05,adelay={ms(0)}:all=1[a]",f"[4]atrim={a0}:{a1},asetpts=PTS-STARTPTS,atempo={HIZ}[p]",f"[5]atrim={c0}:{c1},asetpts=PTS-STARTPTS,adelay={ms(ce+.05)}:all=1[c]","[a][c][p]amix=3:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[v]"]
            lab='[v]'
            for i in range(3): f.append(f"[2]atrim=0:0.4,volume=-14dB,adelay={ms(cd+i)}:all=1[k{i}]");lab+=f'[k{i}]'
            f.append(f"[3]volume=-14dB,adelay={ms(ce-.05)}:all=1[g]");lab+='[g]'
            f.append(f"{lab}amix=5:duration=longest:normalize=0,alimiter=limit=0.9,apad,atrim=0:{N/30}[o]")
            subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-i',f'{SES}/s{n}.mp3','-i',SFX+'/sfx_tick.mp3','-i',SFX+'/sfx_gecis.mp3','-i',f'{SES}/{CEVAP(n)}.mp3','-i',f'{SES}/{cf}.mp3','-filter_complex',';'.join(f),'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart',f'{OUT}/ters_kose_{n}_{V(n)}.part.mp4'],check=True)
            os.replace(f'{OUT}/ters_kose_{n}_{V(n)}.part.mp4',f'{OUT}/ters_kose_{n}_{V(n)}.mp4');os.remove(tmp);print(n,round(N/30,2),flush=True)
main()
