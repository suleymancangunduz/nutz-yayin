import json,datetime,sys
import os;LIB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../library.json')
SF={12:"'nin",13:"'ün",14:"'ün",15:"'in",16:"'nın",17:"'nin",18:"'in",19:"'un",20:"'nin"}
# başlık, soru, ilk satır, gövde, çağrı, konu etiketi, yt etiketleri, plan, cevap, not, ses
E={
13:("%20 zam, %20 indirim: fiyat kaç oldu? 🏷️","100 TL'lik ürüne önce %20 zam, sonra %20 indirim geldi. Şimdi kaç TL?","%20 zam, sonra %20 indirim. Fiyat başa döndü mü? 🏷️","Ürün 100 TL. Önce %20 zam geldi, sonra %20 indirim yapıldı.\nEtikette şimdi kaç yazar? Hesap makinesi yok.","Bunu “indirimdeydi, aldım” diyen arkadaşına gönder 🛍️","#indirim","indirim sorusu, zam sorusu, yüzde hesabı","31 Aralık · 18.30","96 TL","İndirim 100 TL'den değil, 120 TL'den yapılır."),
14:("Kâğıdı 3 kez katla, ortasını del: kaç delik? 📄","Bir kâğıdı 3 kez ikiye katlayıp ortasından tek delik açtın. Kâğıdı açınca kaç delik olur?","Tek delik açtın. Kâğıdı açınca kaç delik çıkar? 📄","Kâğıdı 3 kez ikiye katla, ortasını bir kez del.\nÖnce kafandan cevapla, sonra kâğıtla dene.","Bunu “çok kolay” diyecek arkadaşına gönder 😏","#matematik","kağıt katlama sorusu, delik sorusu, görsel zeka","1 Ocak · 18.30","8","Her katlamada kat sayısı ikiye katlanır: 2, 4, 8."),
15:("Buz eriyince su taşar mı? 🧊","Ağzına kadar su dolu bir bardakta buz yüzüyor. Buz tamamen eriyince su taşar mı?","Bardak ağzına kadar dolu. Buz eriyince su taşar mı? 🧊","Bir damla daha koysan taşacak. Üstünde de koca bir buz yüzüyor.\nTaşar mı, taşmaz mı? Tek kelimeyle yaz.","Bunu fen dersinde uyuyan arkadaşına gönder 😴","#fizik","buz sorusu, buz eriyince su taşar mı, fizik sorusu","2 Ocak · 18.30","Taşmaz","Buz eriyince, zaten kapladığı yer kadar su olur."),
16:("5 kez yazı geldi, 6. atışta tura yüzde kaç? 🪙","Hilesiz bir para 5 kez üst üste yazı geldi. Altıncı atışta tura gelme ihtimali yüzde kaç?","5 kez üst üste yazı geldi. Şimdi sıra turada mı? 🪙","Para hilesiz, altıncı kez atıyorsun.\nTura gelme ihtimali sence yüzde kaç?","Bunu şansına çok güvenen arkadaşına gönder 🍀","#yazıtura","yazı tura sorusu, olasılık sorusu, ihtimal sorusu","4 Ocak · 18.30","%50","Para, önceki atışları hatırlamaz."),
17:("Akşam 8'de yattın, alarm 9'da: kaç saat sonra çalar? ⏰","Akşam 8'de yattın, akrepli çalar saati sabah 9'a kurdun. Saat kaç saat sonra çalar?","Akşam 8'de yattın, alarm sabah 9. Kaç saat uyursun? ⏰","Dikkat: telefon alarmı değil, akrepli çalar saat.\nParmak hesabı yapmadan önce bunu bir düşün.","Bunu alarmı hep erteleyen arkadaşına gönder 😴","#alarm","alarm sorusu, saat sorusu, uyku sorusu","5 Ocak · 18.30","1 saat sonra","Akrepli saat sabahı akşamdan ayıramaz, akşam 9'da çalar."),
18:("Tavaya 2 tost sığıyor, 3 tost kaç dakikada pişer? 🍞","Tavaya 2 tost sığıyor, her yüzü 1 dakikada pişiyor. 3 tost en az kaç dakikada pişer?","3 tost, tek tava. En az kaç dakika? 🍞","Tavaya 2 tost sığıyor. Her yüzü 1 dakikada pişiyor, iki yüzü de pişecek.\nEn hızlı sürede kaç dakika yazarsın?","Bunu mutfağına çok güvenen arkadaşına gönder 👨‍🍳","#tost","tost sorusu, tava sorusu, mutfak sorusu","7 Ocak · 18.30","3 dakika","1 ve 2'nin ilk yüzü; 1'in arkası ile 3'ün önü; 2'nin arkası ile 3'ün arkası."),
19:("Karanlıkta en az kaç çorap çekersin? 🧦","Çekmecede 10 siyah, 10 beyaz çorap var, ışık kapalı. Aynı renk bir çift garanti olsun diye en az kaç çorap çekersin?","Işık yok, çekmecede 20 çorap. En az kaç tane çekersin? 🧦","10 siyah, 10 beyaz çorap karışık duruyor, hiçbirini göremiyorsun.\nAynı renk bir çift garanti olacak. Şansa yer yok.","","#olasılık","çorap sorusu, çekmece sorusu, karanlıkta çorap","8 Ocak · 18.30","3","İki renk var: ilk ikisi farklı çıksa bile üçüncü mutlaka biriyle eşleşir."),
20:("Hırsız 100 TL çaldı: dükkânın zararı kaç TL? 🏪","Hırsız kasadan 100 TL çaldı. O parayla aynı dükkândan 70 TL'lik alışveriş yapıp 30 TL üstü aldı. Dükkânın zararı kaç TL?","Zarar 100 mü, 170 mi, 200 mü? Seninki kaç? 🏪","Hırsız kasadan 100 TL çaldı.\nSonra o parayla aynı dükkândan 70 TL'lik alışveriş yaptı, 30 TL üstünü aldı.\nDükkânın toplam zararı kaç TL?","","#matematik","hırsız sorusu, dükkan sorusu, zarar sorusu","9 Ocak · 18.30","100 TL","Çalınan 100 TL kasaya geri döndü; giden 70 TL'lik ürün ve 30 TL para üstü."),
}
V=json.load(open('ses.json'))
F="🎮 Oyunlarımız: nutzdev.com\n▶️ YouTube: youtube.com/@NutzDevGames\n📸 Instagram: instagram.com/nutzdev\n🎵 TikTok: tiktok.com/@nutz.devgames"
def item(n):
    t,q,h,b,_,ht,tg,plan,a,nt=E[n]
    c="Bunu “bilemez” dediğin arkadaşına gönder 😏" if n%2==0 else "Bunu “yanlış bilecek” dediğin arkadaşına gönder 😏"
    son=n==20
    nx=("🏁 Serinin son sorusu!" if son else f"✅ Doğru cevap #{n+1}{SF[n+1]} başında.")+f"\n↪️ #{n-1}{SF[n-1]} cevabı bu videonun başında."
    ig=["#zekasorusu","#bilmece","#tuzaksoru","#keşfet",ht];tk=["#zekasorusu","#bilmece","#tuzaksoru","#keşfet",ht]
    title=f"{t} | Ters Köşe #{n} #tuzaksoru #zekasorusu"
    insta=f"{h}\n\n{b}\n\nİlk cevabını yoruma yaz, silmek yok 👇\n{c}\n\n{nx}\n\n"+" ".join(ig)
    tt=f"{h}\n{c}\nİlk cevabını yaz, silmek yok 👇 {'🏁 Serinin son sorusu!' if son else f'Doğrusu #{n+1}{SF[n+1]} başında'}\n\n"+" ".join(tk)
    assert len(title)<=100,(n,len(title));assert len(h)<=125
    return dict(cat='ters-kose',n=n,title=title,desc=f"{q}\n\n{b}\n\nİlk cevabını yoruma yaz 👇\n{c}\n\n{nx}\n\n{'Yeni serileri kaçırmamak için abone ol.' if son else 'Her bölümde yeni bir tuzak var. Yakalanmamak için abone ol.'}\n\n{F}\n\n#terskose #bulmaca #bilmece #beyinjimnastiği #nutzdevgames",
     tags=f"ters köşe, tuzak soru, tuzaklı sorular, zeka sorusu, mantık sorusu, bilmece, kafa karıştıran sorular, ilk cevabın yanlış, beyin jimnastiği, zeka testi, {tg}, nutz dev games, ters köşe {n}",
     insta=insta,tiktok=tt,yt_h=["#tuzaksoru","#zekasorusu"],ig_h=ig,tk_h=tk,plan=plan,voice=V[str(n)],video=f"videos/ters-kose/ters_kose_{n}_v{3 if 15<=n<=19 else 2}.mp4",img=f"thumbs/ters-kose/ters_kose_{n}_kapak_v2.jpg",answer=a,answer_note=nt,question=q,answer_copy=f"✅ Cevap: {a}\n{nt}")
if __name__=='__main__':
    I=[item(n) for n in E]
    if 'ekle' in sys.argv:
        L=json.load(open(LIB));X=L['items'];pos=next(k for k,i in enumerate(X) if i['cat']=='ters-kose' and i['n']==12)+1
        X[:]=[i for i in X if not(i['cat']=='ters-kose' and i['n'] in E)];X[pos:pos]=I
        L['updated']=datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ');json.dump(L,open(LIB,'w'),ensure_ascii=False,indent=1)
    with open('Ters Kose 13-20 metinler.txt','w') as f:
        for i in I: f.write(f"{'='*34}\nTERS KÖŞE #{i['n']}  ({i['plan']})\n{'='*34}\n\n--- INSTAGRAM ---\n{i['insta']}\n\n--- TIKTOK ---\n{i['tiktok']}\n\n--- YOUTUBE BAŞLIK ---\n{i['title']}\n\n--- YOUTUBE AÇIKLAMA ---\n{i['desc']}\n\n--- YOUTUBE ETİKETLER ---\n{i['tags']}\n\n\n")
