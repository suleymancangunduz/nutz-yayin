import json, datetime, os, sys
sys.path.insert(0, '/home/claude/tk2'); from cards import gen_suffix
trl = lambda x: x.replace('İ', 'i').replace('I', 'ı').lower()
LIB = '/home/claude/nutz-yayin/library.json'
E = {
 3: ("Kaç ay 28 gün çeker? 📅", "Bazı aylar 31 gün çeker. Peki kaç ay 28 gün çeker?", "12", "Her ay en az 28 gün çeker.", "#takvimsorusu", "takvim sorusu",
     "Bazı aylar otuz bir gün çeker. Peki kaç ay yirmi sekiz gün çeker?", "100 dakika mı dedin? Yanlış! Doğru cevap 5 dakika. 100 makine aynı anda çalışır, 5 dakikada 100 ürün çıkar. Yeni soru!"),
 4: ("Kaç elman var? 🍎", "Masada 3 elma var, 2 tanesini aldın. Kaç elman var?", "2", "Aldığın 2 elma artık senin.", "#elmasorusu", "elma sorusu",
     "Masada üç elma var. İki tanesini aldın. Kaç elman var?", "Bir mi dedin? Yanlış! Doğru cevap on iki. Her ay en az yirmi sekiz gün çeker. Yeni soru!"),
 5: ("Avuç + avuç = ? 🤲", "Bir avuç kumu bir avuç kumla birleştiriyorsun. Kaç avuç kum olur?", "1", "İki avuç kum birleşince tek, büyük bir avuç olur.", "#kumsorusu", "kum sorusu",
     "Bir avuç kumu, bir avuç kumla birleştiriyorsun. Kaç avuç kum olur?", "Bir mi dedin? Yanlış! Doğru cevap iki. Aldığın iki elma artık senin. Yeni soru!"),
 6: ("Yumurta hangi tarafa düşer? 🐓", "Bir horoz çatının tam tepesinde yumurtluyor. Yumurta hangi tarafa düşer?", "Hiçbir tarafa", "Horozlar yumurtlamaz!", "#horozsorusu", "horoz sorusu",
     "Bir horoz, çatının tam tepesinde yumurtluyor. Yumurta hangi tarafa düşer?", "İki mi dedin? Yanlış! Doğru cevap bir. İki avuç kum birleşince tek, büyük bir avuç olur. Yeni soru!"),
 7: ("Kaç ördek var? 🦆", "İki ördeğin önünde bir ördek, iki ördeğin arkasında bir ördek, ortada da bir ördek var. Toplam kaç ördek var?", "3", "Üç ördek tek sırada yürüyor.", "#ördeksorusu", "ördek sorusu",
     "İki ördeğin önünde bir ördek, iki ördeğin arkasında bir ördek, ortada da bir ördek var. Toplam kaç ördek var?", "Sağa mı dedin? Yanlış! Doğru cevap: hiçbir tarafa. Horozlar yumurtlamaz! Yeni soru!"),
 8: ("Çukurda kaç m³ toprak var? 🕳️", "2 m × 2 m × 2 m'lik bir çukur kazdın. Çukurda kaç metreküp toprak var?", "0", "Çukurda toprak olmaz!", "#çukursorusu", "çukur sorusu",
     "İki metreye iki metreye iki metrelik bir çukur kazdın. Çukurda kaç metreküp toprak var?", "Beş mi dedin? Yanlış! Doğru cevap üç. Üç ördek tek sırada yürüyor. Yeni soru!"),
 9: ("İlk neyi yakarsın? 🔥", "Karanlık bir odadasın ve tek bir kibritin var. Odada mum, gaz lambası ve soba var. İlk neyi yakarsın?", "Kibrit", "Önce kibriti yakman gerekir!", "#kibritsorusu", "kibrit sorusu",
     "Karanlık bir odadasın ve tek bir kibritin var. Odada mum, gaz lambası ve soba var. İlk neyi yakarsın?", "Sekiz mi dedin? Yanlış! Doğru cevap sıfır. Çukurda toprak olmaz! Yeni soru!"),
 10: ("Sonuncuyu geçtin, kaçıncısın? 🏃", "Bir yarışta sonuncuyu geçtin. Şimdi kaçıncısın?", "Sonuncuyu geçemezsin", "Sonuncunun arkasında kimse yok; onu geçmek mümkün değil!", "#yarışsorusu", "yarış sorusu",
     "Bir yarışta sonuncuyu geçtin. Şimdi kaçıncısın?", "Mum mu dedin? Yanlış! Doğru cevap kibrit. Önce kibriti yakman gerekir! Yeni soru!"),
}
def apply(video_name='ters_kose_{n}_v5.mp4', thumb_name='ters_kose_{n}_v5.jpg'):
    L = json.load(open(LIB))
    for it in L['items']:
        if it['cat'] != 'ters-kose' or it['n'] not in E: continue
        n = it['n']; short, q, a, note, ht, tg, vq, vo = E[n]; nx = n + 1
        footer = "\n\n🎮 Daha fazla zeka oyunu: nutzdev.com\n▶️ YouTube: youtube.com/@NutzDevGames\n📸 Instagram: instagram.com/nutzdev\n🎵 TikTok: tiktok.com/@nutz.devgames"
        body = f"{q}\n\nİlk aklına gelen cevap yanlış olabilir 👀 Cevabını yoruma yaz, doğru cevap #{nx}. bölümde!\n\n↪️ Bu bölümde #{n-1}{trl(gen_suffix(n-1))} cevabı da var!"
        it.update(
            title=f"{short} İlk cevabın yanlış 👀 | Ters Köşe #{n} #tuzaksoru #zekasorusu",
            desc=body + footer + f"\n\n#terskose #bulmaca #beyinjimnastiği {ht} #nutzdevgames",
            tags=f"ters köşe, zeka sorusu, mantık sorusu, bulmaca, tuzak soru, ilk cevabın yanlış, beyin jimnastiği, nutz dev games, {tg}",
            insta=body + footer + "\n\n#terskose #zekasorusu #keşfet #bulmaca #tuzaksoru",
            tiktok=f"{q} 👀\nİlk aklına gelen cevap yanlış olabilir! Cevabını yorumlara yaz, doğrusu #{nx}. bölümde 👇\n\n#terskose #zekasorusu #keşfet #fyp #tuzaksoru",
            yt_h=["#tuzaksoru", "#zekasorusu", "#terskose", "#bulmaca", "#beyinjimnastiği", ht, "#nutzdevgames"],
            ig_h=["#terskose", "#zekasorusu", "#keşfet", "#bulmaca", "#tuzaksoru"],
            tk_h=["#terskose", "#zekasorusu", "#keşfet", "#fyp", "#tuzaksoru"],
            voice=f"{vo}\n{vq}",
            video=f"videos/ters-kose/{video_name.format(n=n)}", img=f"thumbs/ters-kose/{thumb_name.format(n=n)}",
            question=q, answer=a, answer_note=note, answer_copy=f"✅ Cevap: {a}\n{note}")
        it.pop('dur', None)
    L['updated'] = datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')
    json.dump(L, open(LIB, 'w'), ensure_ascii=False, indent=1)
    os.chdir('/home/claude/nutz-yayin')
    print('missing', [p for i in L['items'] for p in (i.get('video'), i.get('img')) if p and not os.path.exists(p)])
if __name__ == '__main__': apply()
