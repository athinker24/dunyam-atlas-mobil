# İnsan

İnsan bölümü → **İnsan**: bugün insanın yaşadığı yerler ve 100 km²'ye düşen kişi (28 Aralık; sahibi: "Onaylıyorum, tarihleri kaydır ve insanı
haritaya koy"). 1,65 milyon kişi, 22,2 milyon km², karanın %68'i.

| dosya | ne |
|---|---|
| `insan.py` | `data/insan.png` (sınıflı harita), `insan_veri.png` (kartın okuduğu yoğunluk ve boşluğun nedeni), `insan.json` (sayılar, künye, geçmiş). ~5 sn, sonra `ortak/sade.py` |
| `halk.py` | on bir halkın görünüşü, merkezi ve yurdu; `insan.py` okur. `halk.py <tür reposu>` resimleri yeniler: `data/halk/<no>.webp`, `<no>-k.webp` |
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
- **On bir halk** (28 Aralık; 11 numara 1 Ocak; kararlar tür reposunda `insan-51-halklar.md`): haritada numara, dokununca sayfası. Hepsi tek tür, sınır yok, yazılanlar
  ortalama; görünüşten zekâ ya da karakter farkı çıkarılmaz. Tenin sırası morötesinden, bedenin yönü sıcaklıktan; tonlar, sayılar, saç, yüz,
  göz oranları, kıl ve 60 bin yıllık ayrılık VARSAYIM. Nüfus: herkes en yakın merkeze sayılır, bu yüzden yaklaşık. Çizimlerdeki sade örtü
  karşılaştırma içindir, gerçek giysi değil. Adlar geçici. "Boyu" görünümü bilerek yok: tek silüet beden farkını göstermiyor.
- Haritada kart açılmaz; insanın genel sayfasında silüet, halkların sayfasında çizim var.
