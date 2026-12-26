import json,datetime,os,sys,copy
sys.path.insert(0,'/home/claude/tk/w');sys.path.insert(0,'/home/claude/tk2')
from cards import gen_suffix
from data import voice
trl=lambda x:x.replace('İ','i').replace('I','ı').lower()
LIB='/home/claude/nutz-yayin/library.json'
E={
11:("Hangisi daha çok pizza? 🍕","40 cm'lik 1 pizza mı daha çok, 20 cm'lik 3 pizza mı?","1 büyük pizza","Çapı 2 katı olan pizzanın alanı 4 katıdır: 1 büyük = 4 küçük pizza.","#pizzasorusu","pizza sorusu","28 Aralık · 18.30"),
12:("Aynada saat 3, gerçekte kaç? 🪞","Duvardaki akrepli saate aynadan bakıyorsun. Aynada saat tam 3'ü gösteriyor. Gerçekte saat kaç?","9","Ayna sağ ile solu yer değiştirir.","#saatsorusu","saat sorusu","29 Aralık · 18.30"),
13:("%20 zam, %20 indirim: fiyat kaç? 🏷️","100 TL'lik bir ürüne önce %20 zam, sonra %20 indirim yapılıyor. Yeni fiyat kaç TL?","96 TL","İndirim 100 TL'den değil, 120 TL'den yapılır.","#indirimsorusu","indirim sorusu","31 Aralık · 18.30"),
14:("Kaç delik var? 📄","Bir kâğıdı 3 kez ikiye katladın ve ortasından tek bir delik açtın. Kâğıdı açınca kaç delik görürsün?","8","Her katlamada kat sayısı ikiye katlanır: 2, 4, 8.","#kağıtsorusu","kağıt sorusu","1 Ocak · 18.30"),
15:("Buz eriyince su taşar mı? 🧊","Ağzına kadar su dolu bir bardakta buz yüzüyor. Buz tamamen eriyince su taşar mı?","Taşmaz","Buz eriyince, zaten kapladığı yer kadar su olur.","#buzsorusu","buz sorusu","2 Ocak · 18.30"),
16:("5 kez yazı geldi, sıra turada mı? 🪙","Hilesiz bir parayı attın ve 5 kez üst üste yazı geldi. Altıncı atışta tura gelme ihtimali yüzde kaç?","%50","Para, önceki atışları hatırlamaz.","#yazıtura","yazı tura","4 Ocak · 18.30")}
L=json.load(open(LIB));I=L['items'];I[:]=[i for i in I if not(i['cat']=='ters-kose' and i['n'] in E)]
pos=max(k for k,i in enumerate(I) if i['cat']=='ters-kose' and i['n']==10)+1
F="\n\n🎮 Daha fazla zeka oyunu: nutzdev.com\n▶️ YouTube: youtube.com/@NutzDevGames\n📸 Instagram: instagram.com/nutzdev\n🎵 TikTok: tiktok.com/@nutz.devgames"
new=[]
for n,(sh,q,a,note,ht,tg,plan) in E.items():
    b=f"{q}\n\nİlk aklına gelen cevap yanlış olabilir 👀 Cevabını yoruma yaz, doğru cevap #{n+1}. bölümde!\n\n↪️ Bu bölümde #{n-1}{trl(gen_suffix(n-1))} cevabı da var!"
    new.append(dict(cat='ters-kose',n=n,title=f"{sh} İlk cevabın yanlış 👀 | Ters Köşe #{n} #tuzaksoru #zekasorusu",
     desc=b+F+f"\n\n#terskose #bulmaca #beyinjimnastiği {ht} #nutzdevgames",
     tags=f"ters köşe, zeka sorusu, mantık sorusu, bulmaca, tuzak soru, ilk cevabın yanlış, beyin jimnastiği, nutz dev games, {tg}",
     insta=b+F+"\n\n#terskose #zekasorusu #keşfet #bulmaca #tuzaksoru",
     tiktok=f"{q} 👀\nİlk aklına gelen cevap yanlış olabilir! Cevabını yorumlara yaz, doğrusu #{n+1}. bölümde 👇\n\n#terskose #zekasorusu #keşfet #fyp #tuzaksoru",
     yt_h=["#tuzaksoru","#zekasorusu","#terskose","#bulmaca","#beyinjimnastiği",ht,"#nutzdevgames"],ig_h=["#terskose","#zekasorusu","#keşfet","#bulmaca","#tuzaksoru"],tk_h=["#terskose","#zekasorusu","#keşfet","#fyp","#tuzaksoru"],
     plan=plan,voice=voice(n).replace(' Yeni soru! ',' Yeni soru!\n'),video=f"videos/ters-kose/ters_kose_{n}_v1.mp4",img=f"thumbs/ters-kose/ters_kose_{n}_kapak.jpg",answer=a,answer_note=note,question=q,answer_copy=f"✅ Cevap: {a}\n{note}"))
    assert len(new[-1]['title'])<=100,(n,len(new[-1]['title']))
I[pos:pos]=new
L['updated']=datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
json.dump(L,open(LIB,'w'),ensure_ascii=False,indent=1)
os.chdir('/home/claude/nutz-yayin');print(len(I),'eksik dosya',[p for i in I for p in(i.get('video'),i.get('img')) if p and not os.path.exists(p)])
