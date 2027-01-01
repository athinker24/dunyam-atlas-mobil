# İnsan

İnsan bölümü → **İnsan**, dört görünüm: **Nüfus**, **Halklar**, **İlk tarım**, **Orman**. Nüfus: tarımdan önce insanın yaşadığı yerler ve 100 km²'ye düşen kişi (28 Aralık; sahibi: "Onaylıyorum, tarihleri kaydır ve insanı
haritaya koy"). 1,65 milyon kişi, 22,2 milyon km², karanın %68'i.

| dosya | ne |
|---|---|
| `insan.py` | `data/insan.png` (sınıflı harita), `insan_veri.png` (kartın okuduğu yoğunluk ve boşluğun nedeni), `insan.json` (sayılar, künye, geçmiş). ~5 sn, sonra `ortak/sade.py` |
| `ilk_tarim.py` | halkların yurdu, ilk tarım, orman kaybı: `data/ilk_tarim.json`, `insan_halk.png`, `insan_tarim.png`, `insan_orman.png`, `insan_tarim_veri.png`. ~15 sn, `insan.py`'den bağımsız |
| `kaynak_tarim.npz`, `.json` | tür reposundaki tarım hesabı (`tools/atlas/atlas_ilk_tarim.py`); `ilk_tarim.py --kaynak <repo>` yeniler. Halkların nüfusu, kışı ve yazı da buradan |
| `halk.py` | on iki halkın görünüşü, merkezi ve yurdu; `insan.py` okur. `halk.py <tür reposu>` resimleri yeniler: `data/halk/<no>.webp`, `<no>-k.webp` |
| `kaynak.npz`, `kaynak.json` | tür reposundan alınan yer, nüfus ve atlasın izi (izlenir). `insan.py --kaynak <repo>` yeniler, yalnız oradaki hesap değişince |

Hesap sahibin `goc-ve-evrim-simulasyonu` reposunda, bu atlasın iklimi, suyu, bitkisi ve hayvanlarıyla yapıldı: `insan-03..49` belgeleri,
`tools/atlas/insan_dunya.py`. Ata güneydoğuda 5,65 milyon yıl önce başlar, 17 dönem sonunda insana varır.

- **Bugün insanın çağı.** Hayvan tarihinin 17 dönemi buna göre yazıldı (`uretim/hayvan/README.md`). Hiçbir hayvan insan yüzünden sönmedi:
  sahibinin varsayımı ("o hayvanların insanların bu dönemde yok olmadığını varsayalım"). Av baskısı hesabı kullanılmıyor.
- **Yaşanır yer:** en soğuk ayı −37 °C'ye kadar, su ve yiyecek yakın. Yoğunluk soğukta Binford'un avcı toplayıcı kayıtlarından, öbür
  yerlerde besin hesabından, ortanca yoğunluğa indirilerek. Güvenilir aralık 1,6 ile 4 milyon kişi.
- **VARSAYIM:** boy, görünüş, alet, topluluk, konuşma; beynin büyümesi (hesap yalnız hangi koşulda mümkün olduğunu gösterir); susuz yerde
  100 km'lik adım. Balık, deniz ürünü ve tarım hesapta yok: kıyılar olduğundan seyrek.
- **Eskime:** atlasın iklimi, bitkisi ya da arazisi değişirse uygulama "yeri eski" yazar (`uretim/hayvan/iz.py` ile aynı iz).
  `kaynak.json`'daki `iz` elle değiştirilmez.
- **Renkler** (1 Ocak): dört görünümün her biri tek ton, koyudan açığa; boş yer hep aynı gri. Halkların üç rengi renk körlüğü sınamasından geçti.
- **İlk tarım** (1 Ocak; sahibi: "güncel ilk toplulukları, ilk tarım yerlerinin büyüklüğünü, orman kaybını ve tarım yayılmasını uygulamaya ekle"):
  hesap tür reposunda (`tarim-01..07`, `son2000-01-baslangic.md`). Beş merkez (buğday 8.600, mısır 7.000, kum darısı 6.000, çeltik 5.100,
  sorgum 3.600 yıl önce), yayılma, açılan orman. **Son an 2.000 yıl öncesi**; sonrası simüle ediliyor, kasaba ve yollar bilerek yok. Merkezin
  büyüklüğü yabani ekinlerin bir arada bulunduğu elverişli yer, tarla alanı değil. Yayılma hızı, yoğunluk, kişi başına 3,2 ha VARSAYIM.
  Nüfus haritası bu yüzden "bugün" değil "tarımdan önce" diye yazıldı.
- **On iki halk** (28 Aralık; 11 numara 1 Ocak, 12 numara 1 Ocak; kararlar tür reposunda `insan-51-halklar.md`): haritada üç renk (komşular hep farklı, `ilk_tarim.py` `GRUP`), lejanttaki resimden ya da karttan sayfası. Hepsi tek tür, sınır yok, yazılanlar
  ortalama; görünüşten zekâ ya da karakter farkı çıkarılmaz. Tenin sırası morötesinden, bedenin yönü sıcaklıktan; tonlar, sayılar, saç, yüz,
  göz oranları, kıl ve 60 bin yıllık ayrılık VARSAYIM. Nüfus: herkes 3.000 m üstü dağı ve denizi dolaşarak en yakın merkeze sayılır; nehir balığı da katıldığı için toplam 2 milyon (Nüfus haritası balıksız, 1,65). Çizimlerdeki sade örtü
  karşılaştırma içindir, gerçek giysi değil. Adlar geçici. "Boyu" görünümü bilerek yok: tek silüet beden farkını göstermiyor.
- Haritada kart açılmaz; insanın genel sayfasında silüet, halkların sayfasında çizim var.
