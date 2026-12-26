import json,copy,sys
pass
D=json.load(open('tk_data.json'))
S={11:[(.20,1.54),(1.89,3.06),(3.50,7.98),(8.63,9.12),(9.71,11.48),(11.83,14.0)],
12:[(.13,1.13),(1.44,2.62),(3.05,8.33),(9.03,9.51),(10.03,12.33),(12.91,14.81),(15.56,16.61)],
13:[(.0,.80),(1.27,1.90),(2.19,6.16),(6.66,7.19),(7.66,10.13),(10.35,12.17),(12.80,13.83)],
14:[(.15,.98),(1.39,2.04),(2.43,7.09),(7.62,8.18),(9.05,13.02),(13.51,15.45)],
15:[(.0,.80),(1.24,1.84),(2.19,6.04),(6.72,7.18),(7.74,10.26),(10.83,13.06)],
16:[(.14,.92),(1.24,2.41),(2.79,7.56),(8.07,8.56),(9.0,12.26),(12.87,15.58)]}
Y=[241,206,136]
Q={11:[["🍕 1 büyük mü, 3 küçük mü?",70],["40 cm'lik 1 pizza  /  20 cm'lik 3 pizza",40,Y],["Daha çok = [?]",84]],
12:[["🪞 Aynadaki saat 3:00",80],["Duvar saatine aynadan bakıyorsun.",44,Y],["Gerçek saat = [?]",84]],
13:[["🏷️ 100 TL",96],["Önce %20 zam, sonra %20 indirim",46,Y],["Yeni fiyat = [?] TL",80]],
14:[["📄 3 kez ikiye katla",80],["Sonra ortasından tek bir delik aç.",44,Y],["Açınca = [?] delik",84]],
15:[["🧊 Ağzına kadar dolu bardak",66],["Suyun üstünde bir buz yüzüyor.",44,Y],["Buz erirse su = [?]",80]],
16:[["🪙 5 kez üst üste YAZI",74],["Hilesiz parayı altıncı kez atıyorsun.",44,Y],["Tura ihtimali = %[?]",80]]}
O={11:("🏃 Sonuncuyu geçtin","Sondan 2. mi dedin? 🤔","Sonuncunun arkasında kim var?","Geçemezsin ✅",["Sonuncunun arkasında","kimse yoktur 🏁"]),
12:("🍕 1 büyük mü, 3 küçük mü?","3 pizza mı dedin? 🤔","Sayıya aldanma!","1 büyük pizza ✅",["Çapı 2 katı, alanı 4 katı","1 büyük = 4 küçük pizza 🍕"]),
13:("🪞 Aynadaki saat 3:00","3 mü dedin? 🤔","Aynaya güvenme!","Saat 9:00 ✅",["Ayna sağ ile solu değiştirir 🪞"]),
14:("🏷️ Önce %20 zam, sonra %20 indirim","100 mü dedin? 🤔","İndirim 100 TL'den yapılmaz!","96 TL ✅",["100 TL + %20 = 120 TL","120 TL − %20 = 96 TL"]),
15:("📄 3 kez katla, 1 delik aç","3 mü dedin? 🤔","Kat sayısını düşün!","8 delik ✅",["Her katlamada ikiye katlanır","1 → 2 → 4 → 8 kat"]),
16:("🧊 Dolu bardakta eriyen buz","Taşar mı dedin? 🤔","Buz zaten yer kaplıyordu!","Taşmaz ✅",["Buz, kapladığı yer kadar","suya dönüşür 💧"])}
for n in S:
    d=copy.deepcopy(D['10']);r,b,w,a,l=O[n]
    d['custom']=dict(voice=f'/home/claude/tk2/yeni/ses{n}.mp3',segs=[[x,y,''] for x,y in S[n]],q=Q[n],open=dict(recap=r,big=b,why=w,answer=a,lines=l));D[str(n)]=d
json.dump(D,open('tk_data.json','w'),ensure_ascii=False,indent=1)
