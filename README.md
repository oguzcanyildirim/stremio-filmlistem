# Film Listem

Kişisel izleme listesinden üretilen, durağan bir Stremio katalog eklentisi. GitHub Pages'te `docs/` klasöründen yayınlanır.

**Kurulum:** Stremio'da Addons arama kutusuna yapıştır:
`https://oguzcanyildirim.com/stremio-filmlistem/manifest.json`

**Güncelleme:**
1. `lists/izlenecekler.txt` dosyasına film ekle ya da çıkar. Bölüm başlıkları (`# == kod: Başlık ==`) Stremio'daki satırlardır.
2. İzlediğin filmi `lists/izlenenler.txt` dosyasına yaz; katalogdan kendiliğinden düşer.
3. `python3 build.py`, sonra commit ve push. Stremio birkaç dakika içinde yeni listeyi gösterir.

Afişler RPDB'nin ücretsiz ortak anahtarıyla IMDb, Metacritic ve Rotten Tomatoes puanlı gelir; film bilgileri Stremio'nun Cinemeta verisinden gelir; burada yalnızca IMDb kodları tutulur.
