# Nutz Yayın kütüphanesi

Nutz Yayın Android uygulaması bu klasördeki `library.json`'u okur.

- `categories`: {id, name, emoji, order, note?}. Yeni kategori = yeni satır; uygulamada sekme olarak kendiliğinden açılır.
- `items`: {cat, n, title, desc, tags, insta, tiktok, yt_h[], ig_h[], tk_h[], plan, voice?, dur?, video, img}
  `video` ve `img` bu klasöre göre yol: `videos/<kategori>/<dosya>.mp4`, `thumbs/<kategori>/<dosya>.jpg`.

Yeni video eklemek: dosyaları ilgili klasörlere koy, `items`'a kaydı ekle, `updated`'i değiştir, gönder.
