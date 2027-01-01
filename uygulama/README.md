# Uygulama (PWA)

Telefona kurulan, koyu temalı atlas. Dosyalar: `index.html`, `app.js`, `hayvan.js`, `insan.js`, gök kipi (`gok.js`, `gok_hesap.js`,
`uzay.js`, `arazi.js`, `arazi_tur.js`, `arazi_doku.js`, `tutulma.js`, `gok.css`), `style.css`, `sw.js` (önbellek ve çevrimdışı),
`manifest.webmanifest`, `icons/`, tarayıcı testi `uygulama/test/uygulama_test.js`. Veriyi kökteki `data/`'dan okur; Cloudflare'e
`yayinla.sh` ile `site/` kümesi olarak gider (kök `README.md`). Üçüncü taraf kodu ve lisansları: `UCUNCU_TARAF.md`.

## Arayüz ("C tasarımı", 3 Aralık)

Sahibi: "tamamen sıfırdan… yüksek kaliteli bir uygulama gibi; tuşlarda ve dokunuşta gecikme olmasın; harita hiçbir şeyin
arkasında kalmasın; koyu mod".

- **Harita bütün ekran**, kenarlarda yalnız saydam karartma, panel yok. Haritanın serbest alanını yalnız `gorunen()`
  hesaplar, değerleri `yerOlc` yazar. Yatay kısa ekranda ayrıntı ve levhalar sağda.
- **Üstte başlık** (`#hud`): katman adı, alt satır, küçük lejant şeridi. Dokununca tam lejant ve katman seçenekleri levhası
  (`#katman-levha`, `aciklamaYaz`). Sağ üstte ayarlar (`#ayar-levha`: kabartma, su, bantlı renk, Gerçek Dünya atlasına
  bağlantı, künye, iç tutarlılık, sürüm).
- **Altta kadran** (`#kadran`, `KATMANLAR`): katmanlar tek satırda, kamera kipi seçicisi gibi. Yalnız elle (parmak,
  tekerlek) kaydırma ortadakini açar (`elle`); kadranın kendi kaydırması katman değiştirmez (yarıda kalınca önceki katmanı
  geri açıyordu). Aylık katmanlarda ay cetveli (`#cetvel`) ve oynat.
- İç model: `katman` + arazi için `ayar.araziMod`; son katman hatırlanır (`ayar.sonKatman`).
- **Lejant süzgeci** (17 Aralık; sahibi: "Lejant harita işini aynı bu dalda, bitki, tarım, hayvan, vb işe yarayacak
  katmanların hepsine uygula"): iklim lejantındaki gibi bir sınıfa dokununca haritada yalnız o kalır, öbürleri koyu
  griye döner; "Hepsi" ya da aynı sınıfa yeniden dokunmak kaldırır. Sınıflı arazi haritalarının hepsinde: bitki (biyom,
  örtü yapısı), toprak, kaya (ana kaya, yüzey; il sınırının koyu tonu sınıfına bağlı), görünüm türleri, tarım (sistem,
  en uygun ekin), hayvan (kaç tür, topluluk). Paletli dokunun yalnız renk tablosu değişir (`katPal`, `izMod`,
  `katIz`), uzak ve yakın haritada aynı çalışır. Sürekli ölçekler (tarım verimliliği, görünümün doğal renk portresi)
  süzülmez. Maden kendi süzgecini kullanır (öbür aileler zemin rengine döner, nokta ve damarlar süzülür).
- Köşeler orta (kart 14 px, balon ve düğmeler 10-12 px, seçimler 7 px; sahibi: "aşırı köşeli yapıyı değiştir", "tamamen
  yumuşak da yapma"). Hareket transform/opacity ile (katman ve ayda çapraz geçiş `fotoAl`, halka dalgası, yaylı levhalar,
  kaydırmada atalet `akis`). Dokunma alanları en az 44-48 px.

## Seçim ve ayrıntı kartı

- Dokununca halka (`#halka`) ve çağrı balonu (`#cagri`, `noktaOzet`): o noktada AÇIK KATMANIN değeri. Halka sürüklenince
  büyüteç (Shift, Vogel ve Baudisch 2007; uzun basış ~300 ms da açar; ekran görüntüsünü 3 kat büyütür).
- **Kart takılmadan açılır** (28 Aralık, sahibi: "daha yumuşak ve göze hoş gelen takılma olmayan"): içerik balona basınca değil,
  balon göründükten 360 ms sonra, harita dururken yazılır (`hazirla`, `hazirYaz`) ve ekranın altında hazır bekler (`.hazir`, `inert`). Basınca
  yalnız kayma kalır (`KAYMA` 420 ms, hedefi aşmayan `--kay` eğrisi); harita aynı sürede kayar. Kayma sırasında iş kuyruğu
  ve kart yenilemesi bekler (`sakin`). `gercek/app.js` aynı düzende. Ölçü (CPU x4): basıştaki donma 121 ms'den 31 ms'ye.
- **Sürükleme ve yakınlaşma takılmaz** (29 Aralık, sahibi: "sürüklerken, zoom yaparken takılıyor. Hızlı sürükleyip uzaktaki bir
  yere basınca da donuyor"). Büyük görseller ana işte çözülmez: `isci` (aynı dosyada, Blob'dan kurulan Worker) katman dizisini
  (`dizile`) ve kartın veri görselini (`veriGorsel` → `karoResim`, 16 piksellik karolar, dokuz görsel ~55 MB) hazırlar; işçi yoksa
  eski yol (`indeksle`, `pikselOku`) koşar. Parmak ekrandayken önceliksiz hazırlık bekler (`mesgul`). Çizimde ekran kutusu
  `kutuAl`'dan okunur; kare içinde `getBoundingClientRect` çağırma (düzeni her karede yeniden kurdurur). Ölçü (CPU x4, açılışın
  ilk saniyeleri): sürüklerken en uzun kare 342'den 85 ms'ye, yakınlaşırken 213'ten 41 ms'ye. Kayma ve geçişin süresi
  `requestAnimationFrame`'in verdiği saatten (`akisAdim`), parmak hızı olayın kendi saatinden (`e.timeStamp`) alınır; `performance.now()`
  kullanılınca bırakışta duraksama ve sekme oluyordu. Üst tuvaller (`ustKay`) CSS ile kayar ve ekrandan `PX`, `PY`
  kadar büyüktür, kaydırınca açılan kenar çizili gelir; pay azalınca hareket içinde yenilenir. Rüzgâr çizgileri haritaya bağlıdır
  (`ruzgarKaydir`): yalnız yeni alana çizgi eklenir. Parçacık izleri haritayla kayar. `gercek/app.js`'te nokta okuması
  `sirayla`, çokgen çizimi `yolCiz`.
- Balona dokununca ayrıntı kartı (`#detay`, yarı / tam): bölümler İklim / Yeryüzü / Yaşam / Su (`karaDetay`,
  `denizDetay`); harita noktayı kartın üstünde tutar (`noktayiGoster`). Geri tuşu önce levhayı, sonra ayrıntıyı, sonra
  seçimi kapatır.
- Sadelik (sahibi: "hâlâ çok kalabalık ve zor anlaşılır"): ilk ekranda iki kısa cümle (`iklimCumlesi`; kuruluk Gaussen,
  yağış < 2 × sıcaklık), dört büyük sayı (`kutular`), klimagram; konular tek satır "ad · değer" (`kalem`), ayrıntı satıra
  dokununca açılır.
- Dokunuş hücreyi değil noktayı seçer (`secN`): Köppen sınıfı `doku.png` B, yükseklik `yukseklik.png` (`inceBilgi`),
  sıcaklık o yüksekliğe `lapse_k_per_km` ile indirilir, kar o sıcaklıkla yeniden; klimagramın yağışı hücreden.
- Yaşam bölümü dört katmanın satırını birden gösterir (`pikselOku` veri görselinden tek piksel okur); veri görselleri
  (~13 MB) açılıştan sonra boşta yüklenir (`veriGorsel`).
- **Klimagram** (`klimagram(V, ay)`, `KLIM`): üstte sıcaklık ve gece-gündüz bandı, altta yağış (beyaz kısım kar), ay
  adlarının altında kar örtüsü şeridi; "su açığı" gölgesi Gaussen ölçütü (Köppen'in kurak mevsimi değil). Grafiğe
  dokununca o ayın değerleri (`klimOku`).
- **Deniz kartı**: su sıcaklığı, aylık rüzgâr ve Beaufort şeridi, deniz buzu ayları, tropikal fırtına koşulu (su ≥ 26,5 °C,
  enlem 5-30°; yalnız eşik), yakındaki akıntı (`girdi/dunyam.currents.json`), en yakın kara.

## Uygulamanın kendisi hesapladıkları

- **Kar** (`karHesapla`): aylık sıcaklık ve yağıştan kar kovası; kar payı −2..+4 °C arası doğrusal, erime 75 mm/°C/ay,
  örtü eşiği ay ortasında 10 mm su. Sınama: Moskova 5 ay örtü (gerçekte ~4,5). Hiç erimeyen hücre "kalıcı (buzul)".
- **Gündüz/gece, tepe/dip, ~30 yılda bir rekor** (`gunlukHazirla`): aylık sıcaklık, yağış, yükseklik, kıyıya uzaklık,
  güneş ışınımı ve yıllık genlikten. Katsayılar 209 ABD istasyonunun 1991-2019 günlük verisinden (GHCN-D); dışarıda
  bırakılan istasyon hatası gündüz-gece farkı 1,9, tepe 1,7, dip 1,35 °C. Fark √(gün/24) ile ölçeklenir. Kalibrasyon
  25-48°K; tropikte ve çok yüksekte kaba.
- **Dünyam'ın hayvanları** (24 Aralık; `hayvan.js`: veri okuma ve yazı; harita, levha ve geri tuşu `app.js`'te). Hayvan katmanı açıkken
  balonda tür sayısı ve üç resim, kartta türler üstte (`HV.yer`), iklim altta; öbür katmanlarda tek satır (`HV.satir`). Hayvan sayfası ve
  "Bütün hayvanlar" ayrıntı levhasında üst üste açılır (`hvYol`, `hvAc`, `hvGeri`). **Göç haritası** (`goc`, `gocAc`): dönem dokusu 5 sınıflı,
  `uKat` 2 iken gölgelendirici açılan deniz tabanını da boyar; kipte dokunuş yer seçmez, kapatınca sayfaya dönülür. Dönem değişince eski harita sönümlenir
  (`gocGit`, `fotoAl`); kartta dönemin cümlesi, renk açıklaması, olaylı dönemlerde nokta. "Tarihi" satırlarında küçük harita, dokununca
  göç haritası o dönemde. Hayvan sayfası resimle açılır; altındaki "Resim / Boyu" düğmesi (`gorsel`) aynı yerde boy karşılaştırmasını gösterir (`boy`, SVG, birim cm; küçük
  hayvanda çerçeve daralır). Altında künye (`kunye`: on satır, iki ölçek), kapalı "Görünüşü" ve besin zinciri (`besin`; av ve düşman resmine dokununca onun sayfası). Atlas, yerlerin hesaplandığı
  günden beri değiştiyse lejantta, kartta ve sayfada "yerleri eski" yazar (`iz`, `eskiNot`; `uretim/hayvan/iz.py` ile aynı kalmalı). Geri tuşu: levha, hayvan
  sayfaları, ayrıntı, göç haritası, ölçüm, seçim.
- **İnsan** (28 Aralık; `insan.js`): kadranda Ulaşım'dan önce. Paletli harita (`insan.png`), lejant süzgeci; balonda 100 km²'ye düşen kişi ya da boşluğun
  nedeni, öbür katmanların kartında "Yaşam" altında tek satır. Sayfası hayvan sayfalarının levhasında (`hvAc("insan")`): silüet, üç sayı, on iki halk; yaşamı, görünüşü, geçmişi kapalı başlıkta.
  İlk tarım (1 Ocak): lejantta dört görünüm (`ayar.insanOku`: nüfus, halklar, ilk tarım, orman; başlık da görünümün adı); son üçünün haritası ilk açılışta yüklenir, balon ve kart
  `insan_tarim_veri.png`'den. Merkezin adı haritada durmaz, yerine dokununca balonda çıkar; `hvAc("ilktarim")` ve `hvAc("merkez-<id>")` sayfaları.
  Baştan düzenleme (1 Ocak; sahibi: "Renkler hiç olmamış… 1-12 arası etiketler kalksın… sayfa alt kart da dahil karmaşık"): haritada etiket yok; her görünüm
  tek renk tonu, lejant tek şerit; halklarda üç sakin renk ve lejantta on iki resim. Balondan halkın adıyla üç satırlık kart açılır (`IN.kart`), olağan kart
  "İklim ve arazi" düğmesinde (`insanTam`). Her sayfada tek düğme, hesabın açıklaması "Nasıl hesaplandı"da. Halkın "Haritada göster"i yalnız yurdunu boyar
  (`katIz`), başka yere dokununca kalkar. Sayfa `hvAc("halk-<no>")`, büyük resim açılınca iner.
- **Dönem çubuğu** 17 dönem ve bugün için iki satır (10 sütun). Dönem sayısı `hayvan.js` `BUGUN`, `tur.json` `zaman` ile aynı olmalı.
- **Deniz hayvanları** (26 Aralık; `hayvan.js` `denizde`, `denizYaz`, `denizSatir`, `denizGoc`): ayrı ızgara (`tur.json` `denizler`). Hayvan
  katmanında denize dokununca balonda sayı ve üç resim, kartta türler ve balık sürüleri; öbür katmanlarda deniz kartında tek satır. Listede "Deniz"
  süzgeci. Göç haritasında gölgelendirici `uKat` 3: kara koyu zemin, deniz sınıfları boyanır, hesap
  penceresinin son 7 derecesi solar; yeri orada bitmeyen türde (`kenar`) kart bunu yazar, alan "en az" diye verilir.
- **Göl hayvanları** (26 Aralık; `hayvan.js` `golde`, `golYaz`; `app.js` `golBul`): yer ızgaradan değil dokunulan gölden bulunur. `golBul` çokgenin içine,
  yoksa 8 piksel (en çok yarım derece) yakınındaki kıyıya bakar; göl kutu merkeziyle türün `goller` listesine eşlenir. Irmakta yaşayan için `irmak`
  çizgisi. Kartta önce gölün, sonra kıyısının türleri. Göç haritası türün `kutu`suna yaklaşır, su orada %30 opaktır (`uGol`).
- **Ölçüm** (`#olc-ac`, kartta "Buradan ölç"): küre üstünde mesafe (büyük daire) ve alan (küresel çokgen, Van Oosterom ve
  Strackee 1983). Kart (`#olc-kart`): yükseklik profili, Köppen şeridi, alan payları (~900 örnek, alan ağırlıklı).

## Harita çizimi

- WebGL; WebGL yoksa Canvas2D. Paletli katmanlar (bitki, toprak, kaya, tarım, hayvan) ve kar ayları GPU dokusu: görseller
  açılışta dilimli iş kuyruğunda (`isEkle`, en çok ~10 ms) 8 bit indeks + palete çevrilir (`indeksle`, `katHazir`,
  `karHazirla`). İnce doku ve yükseklik diziye çıkarılır (`dokuKod`, `yukDizi`). Görünümler önbellekte (`gorAl`).
- **Açılış** (29 Aralık, sahibi: "uygulamanın tamamının optimizasyonunu elden geçir testlerle"): `resimYukle(yol, coz)` görseli bir kez
  indirir (`im.blob`) ve en çok bir kez çözer. `"bit"`: GPU'ya gidecek görsel (`ImageBitmap`, ana iş parçacığının dışında); `<img>`
  doğrudan verilirse WebGL onu ana işte yeniden çözer. `false`: katman görseli, işçi blob'dan kendisi çözer. `doku.png` GPU'da tek kopyadır;
  sınıf kodu piksel merkezinden okunur (`paylas`). Kabartmanın yalnız seçili kaynağı iner. Levha, blok ve taban yaşı tuvalleri ilk
  istekte kurulur, boşta ısıtılır. CPU x4'te harita 6,1 sn yerine 3,6 sn'de hazır, en uzun donma 5,0 yerine 2,3 sn (kalanın çoğu
  yazılımsal GPU). Görüntü eski sürümle karşılaştırıldı: katmanların uzak görünümünde en çok 11/255 fark (küçültmenin yolu değişti),
  Köppen'de sınıf sınırına düşen tek tek pikseller; gerisi aynı.
- **Yakında** (doku pikseli > 1,25 cihaz pikseli, `uYumusak`): Köppen sınırı ve paletli katmanlar 16 komşunun sınıf
  ağırlığından seçilir (`sinifSec`, `katSec`; renk karıştırmak bulanık kare çiziyordu); `ayrinti.png`, kıyı ve
  derinlik kübik B-spline ile (`kubik`).
- **Kıyı ve sınıf sınırları** (23 Aralık, sahibi: "zoom yapınca kıyılar çok pikselleşiyor/kareleşiyor"; görselle "C: 16k + ince
  girinti", sınırlar için "Evet, onları da"): kıyı `doku.png` R'deki işaretli uzaklıktan (`uretim/iklim/kiyi.py`), yakında
  ~7 km'den küçük girinti gölgelendiricide eklenir (`KIYI_GLSL`; **üretilmiş görüntü, veri değil**; dar burun ve boğazda kısılır).
  Nehir ağzı aynı kıyıda biter. Sınıflı katmanlar 16 komşu pikselin ağırlığıyla (`secGLSL`), sınıf uydurulmaz; katman haritasının
  kendi kıyısı daha içerideyse değer ~2 piksel içeriden alınır (`katOku`). Dokunuştaki kart hâlâ veri pikselini okur: kıyıda ve
  sınırda çizimle ~3 km ayrışabilir. Bedeli yazılımsal GPU'da kare başına %11-14.
- **Arazi ayrıntısı** (ayarlarda): doku pikseli 1 → 3 cihaz pikseline büyürken gölge yükseklikten hesaplanır (`uAyrT`) ve
  dağlara Johansen'in aşınma süzgeci eklenir (`erozyon`, `#ifdef AYR`; `data/ayrinti.png`). Görünmeyen tampona şerit
  şerit hesaplanır (`ayrSerit`, ~8 ms'lik şeritler, her şeritten sonra tek piksel `readPixels`), bitince gösterilir;
  kaydırırken tampon görünüme taşınarak okunur (`uAyrEski`). Üretilmiş görüntüdür, veri değil; nehirlerle örtüşmez.
- **Deniz** (`denizRenk`): Gerçek Dünya'nın renkleri, derinlik `data/derinlik.png`'den (levha modelinden kurallarla;
  `uretim/tektonik/README.md`).
- **Su** (`data/su.json`, ayarlarda "Ana kollar / Bütün kollar"): her kol tek kalınlıkta ince çizgi; "Ana kollar"da her
  ölçekte yalnız 1. kademe, uzakta 1.000 km² altı göller çizilmez. Kaydırırken su tuvali yeniden boyanmaz. Dolaşım
  katmanında su yok.

## Katmanlar ve okudukları

| katman | veri | üretici |
|---|---|---|
| Sıcaklık, Yağış, Köppen, Kar | `atlas.json`, `doku.png`, `yukseklik.png`, `yagis_*.png`, `kar_*.png`, `kabartma*.jpg` | `uretim/iklim/` |
| Dolaşım (rüzgâr, deniz sıcaklığı, akıntılar) | `dolasim.png`, `atlas.json` | `uretim/iklim/` |
| Yeryüzü: Yükseklik, Levhalar, Kaya, Görünüm | `tektonik.json`, `levha.png`, `blok.png`, `taban_yasi.png`, `tektonik_gecmis.json` (geç yüklenir), `derinlik.png`, `kaya*.png`, `kaya.json`, `gorunum*` | `uretim/tektonik/`, `uretim/kaya/`, `uretim/gorunum/` |
| Yaşam: Bitki, Toprak, Tarım, Hayvanlar | `bitki*`, `toprak*`, `tarim*`, `hayvan*`, `tur.json`, `tur_*.bin`, `deniz_*.bin`, `tur/` | `uretim/bitki/` ... `uretim/hayvan/` |
| İnsan | `insan.json`, `insan.png`, `insan_veri.png`, `ilk_tarim.json`, `insan_halk.png`, `insan_tarim.png`, `insan_orman.png`, `insan_tarim_veri.png`, `halk/` | `uretim/insan/` |
| Yeryüzü: Maden (İller, Yataklar, Damarlar) | `maden.json`, `maden.png`, `maden_genel.png`, `maden_veri.png` | `uretim/maden/` |
| Yeryüzü: Tehlike (Birleşik; Yer, Su, Hava grupları) | `tehlike.json`, `tehlike_<ad>.png` (11), `tehlike_veri.png`, `tehlike_veri2.png`; Su > Yatak: `tehlike_yatak.json` (nehir noktası başına sınıf ve neden, `n.y`; çizim `nehirCiz`, `uYat`), `tehlike_yatak.png` (boş zemin) | `uretim/tehlike/` |
| İnsan: Ulaşım (rota, geçilebilirlik, doğal koridorlar; araç kartta, ay cetvelde) | `ulasim.json`, `ulasim_a.png`, `ulasim_b.png`, `ulasim_c.png`, `ulasim_koridor.png`, `ulasim_nehir.json` (tekne için nehir ağı); deniz için dolaşım verisi, nehir eğrileri için `su.json` | `uretim/ulasim/` |
| Su (kaplama) | `su.json` | `uretim/su/` |

**Levhalar katmanı** (18 Aralık, `tektonik-son`): lejant panelinde üç görünüm (`ayar.levhaMod`): Levhalar (13 levha,
sınırlar, yay kuşakları, hız okları), Kabuk blokları (19 blok, yaşa göre sıralı lejant)
ve Okyanus tabanı (yaş rampası, batık kıta ayrı renk). Kart iki satır ekler: kabuk bloğu, okyanus
tabanı yaşı. Altında **Geçmiş**: `data/tektonik_gecmis.json` panel açılınca yüklenir; kaydırıcının solu en eski yaş,
sağı bugün; Oynat düğmesi yaşları sırayla gösterir; dönem adı, özeti ve o yaşa en yakın olaylar metinde.

## Gök kipi (23 Aralık)

`gok.js` (ekran), `gok_hesap.js` (yer ve zaman hesabı, üreticiyle ortak), `uzay.js` (uzay görünümü, ilk basışta yüklenir), `arazi_doku.js`, `arazi_tur.js`, `arazi.js` (3B zemin, gök açılınca arkadan), `tutulma.js` (tutulma yolu, harita üstünde), `gok.css`. İlk açılışta `gokAc` yükler; `app.js`'te yalnız
giriş, geri tuşu ve kart satırı vardır. Veri `data/gok.json`, `data/gok_durum.bin` (`uretim/gok/README.md`). Olay listesinin ilk satırı üç ayın birden Güneş'in önünden
geçişidir (sahibi: "Uygulamaya bunu da ekle"): takvimde olmadığı için sıklığını söyler, "Örneği izle" takvim dışı bir geçişi açar
(`gok_ornek.json`; hesap nesnesi yerinde değişir, "Takvime dön" ya da geri tuşu eski yeri ve anı geri getirir).

- **Giriş:** kartta "Buradan göğe bak" ya da haritadaki ay düğmesi (seçim yoksa ekranın ortası). Harita yatıp söner, gök açılır;
  çıkışta tersi. Son bakılan an hatırlanır, düğmedeki ay o anki evreyi gösterir.
- **Atlastan farkı:** parmak bakış yönünü çevirir, iki parmak dürbüne geçirir, alttaki kadran katman değil zaman sarar. Birim
  düğmesi (Dakika, Saat, Gün) kadranın ölçeğini ve akışın birimini seçer. Dakika ve Saat: gökyüzü rengi ve üç ayın yükseklik eğrisi;
  Gün: gökte saat sabit, büyük ayın evreleri (alttaki nokta: üçlü buluşma günü).
- **Akış hızı** (sahibi: "sadece günlük ve saatlik yapma, 1x 2x gibi olsun"): 1x, 2x, 5x, 10x, 30x. 1x = saniyede bir birim; akarken
  üstte "1 saniyede 5 saat" yazar.
- **Uzay:** gezegen, üç ay ve son turları dışarıdan. Uzaklık ve gölge gerçek ölçekte, uzaktan küreler en küçük nokta boyuna büyütülür.
  Gezegenin yüzü `gorunum.png`; atlasın dışı düz deniz (VARSAYIM: orada kara olup olmadığı bilinmiyor). Güneş tutulmasında ayların
  gölgesi gezegenin, ay tutulmasında gezegenin gölgesi ayın üstünde hesaplanır.
- **Akıcılık:** tek çizim döngüsü `iste()` ile açılır; `kare()` içinden doğrudan `requestAnimationFrame` çağrılmaz (ilk sürümde zaman
  akarken döngü her karede ikiye katlanıyordu). Gök açıkken atlasın çizimi ve arka plan işleri durur; kadran karolardan kayar;
  çözünürlük en çok 2, kareler yavaşsa 1,5 ve 1,25'e iner.
- **Boyut:** izdüşüm stereografik. Geniş açıda Güneş ve üç ay aynı katsayıyla (en çok 4) büyütülür, 12 dereceden dar açıda gerçek
  boyuttadır. Bu yüzden geniş açıda tutulma ve buluşma olduğundan sıkı görünür; olay listesi bu anlara dar açıyla gider.
- **Arazi** (sahibi: "Araziye de böyle mümkünse basit 3D ortamı yansıtacak şeyler yapalım", "Yükseklik verisi ile birlikte"; 25 Aralık'ta
  baştan yazıldı: "daha güzel yapmak istiyorum.. şuanki çok basit ve ruhsuz ve bence ayırt edilemez", "Bunları görünüm katmanınin detaylı
  kısmından ince yükseklik verisi ile birleştirerek çeksen daha iyi olur"): bakılan yerin 210 km çevresi. Üç dosya: `arazi.js` (zemin, ışık,
  yerleşim), `arazi_tur.js` (70 görünüm türünün her biri için yer ve kaya rengi, bitki listesi, sıklık, yer biçimi), `arazi_doku.js` (39
  bitki ve taş resmi, 4 bulut, gürültü; telefonda bir kez boyanır, hazır görsel yok).
  **Veriden:** yükseklik (`yukseklik.png`, ~2,5 km; sahibin 16k haritası ~3,15 km olduğundan daha incesi yok; düşey abartma yok, eğrilik ve
  kırılma dahil), kıyı, ayrıntılı tür, örtü ve bitki yapısı, yüzey çökeli (`gorunum_veri.png`), nehirlerin yeri ve debisi (`su.json`), göller
  (`su_doku.png`), o ayın karı (`kar_*.png`). Yükseklik verisinin yerel engebesi tepeciklerin boyunu belirler; komşu türler birbirine
  kayarak geçer.
  **VARSAYIM:** pikselin altındaki her şey: mesa, kanyon, fiyort, volkan konisi, karst kulesi, obruk, basamak, moren, kumul, gölet gibi
  biçimler türün tarifinden üretilir, gerçek yerleri yoktur; bitki türleri ve boyları; nehrin eni (4,5 √debi m); ılıman ormanın 32 derecenin
  ötesinde yaprak dökmesi; bulutlar (yağışlı türde çok, çölde az). Bakılan nokta küçük bir tümseğin üstünde, kanyon ve fiyortta vadi
  kenarındadır; kartta yazan rakım veridir.
  **Su düz durur** (26 Aralık): gürültüyle konan gölet yalnız düzlükte kalır (zemin eğimi 0,015'te azalmaya başlar, 0,05'te biter); buzul
  gölleri (`tarn`) düzlüğe yakın yerlere, ortasının yüksekliğinde dümdüz konur; atlasın gerçek göllerinin yüzü tek yükseklikte
  (`golSev`: altındaki yükseklik verisinin alt beşte biri); fiyort suyu deniz düzeyindedir (`fiyort`, duvarı ve omzu 620 m, VARSAYIM). Kum denizinde
  135 m'lik kum sırtları (dalga boyu 1,5 km) üstünde 26 ve 4 m'lik kumullar (VARSAYIM). Bitki gölgesi bütünüyle çizilir ya da hiç çizilmez
  (`VG`): bir köşesi elenen gölge göğe doğru ince çizgi bırakıyordu. "Yüksel" bakışı 300 m yukarı alır. Dağın ardındaki ay gerçekten kapanır; doğuş ve batış
  saatleri düz ufka göredir. **Hız:** bakış dönerken zemin cihazın yetiştiği çözünürlükte (1,5 → 1 → 0,75 → 0,5; en altta gölgesiz,
  `olc`), durunca bir kez keskin çizilir (`zeminDpr`). Resimler ilk açılışta boyanır, sonra cihazdan okunur (`arazi-resim` önbelleği;
  anahtarı `arazi_doku.js`'in özeti). Kartın boş kenarları çizilmez (`kutu`), nehir yalnız yakınındaki parçalarda aranır (`gozler`),
  `discard`'lı gölgelendirici yalnız dik bakışta kullanılır (`UA`).
- **Tutulma yolu** (sahibi: "Tutulmayi yap"): karttaki "Tutulma yolları" ya da olay listesindeki "Haritada". Turuncu şerit büyük ayın tam
  (halkalıda ters) gölgesinin yolu, en az 2,4 px çizilir (gölgenin çapı ilk 14 tutulmada en çok ~90 km); eğriler Güneş yüzeyinin örtülen payı,
  kesikli çizgi görünme sınırı, kararma örtülmeyle artar; "Gölge" sürgüsü gölgeyi yürütür. Dokunuş bakılan yeri seçer, saatler o
  boylamın güneş saati. "Önceki" ve "Sonraki" yalnız yolu atlastaki karadan geçen tutulmaları gezer. Küre, deniz seviyesi, dağ gölgesi
  yok. Orta ve iç ayın Güneş önünden geçişleri küçük olduğundan (örtemezler) yok. Sınama: yol kenarının 2 km içi ve dışı 14
  tutulmada tek nokta hesabıyla 144/144 aynı.
- **Olayın yeri** (sahibi: "Her olay için aynı tutulmalarda olduğu gibi olayın olduğu yere gitme özelliği ekle"): olay listesindeki her
  satırda "Haritada". Ay tutulmasında kesikli çizgi en az bir bölümünün, düz çizgi tümünün göründüğü yerin sınırı; buluşmada üç ayın
  birden ufkun üstünde ve 8°'den dar alanda, "gece" ise üstelik Güneş'in 12°'den aşağıda olduğu yer (±3 saat). Görünmeyen yer kararır. Liste artık buradan
  görünmeyenleri de soluk gösterir; dokununca harita en iyi göründüğü yere gider (önce atlastaki kara). Kartta "En iyi yere git".
- **Geri tuşu:** levha, sonra dürbün, sonra harita. Uzayda: levha, tüm görünüm, gök.
- **Uydurulmayanlar:** ay yüzeyi (düz disk), hava (hep açık), yıldızlar (sabit tohumlu süs, kartta yazar).

## Önbellek ve güncelleme

- `sw.js` içindeki `AD` sürümü yalnız önbelleğe alınan dosya LİSTESİ değişince artırılır.
- Kurulu PWA kurulduğu adrese bağlıdır; sabit adres Cloudflare (CLAUDE.md, "Yayın").
- `index.html`'deki manifest bağlantısı `crossorigin="use-credentials"` taşır: Cloudflare Access çerezi gitsin diye.
  Kaldırılırsa telefona kurulum sessizce bozulur. Access oturumu dolunca `sw.js` yönlendirmeyi tarayıcıya bırakır.

## Test

`node uygulama/test/uygulama_test.js site` (önce `sh yayinla.sh`). Açılış, katmanlar, seçim, kart, büyüteç, ölçüm, kar,
rüzgâr, levhalar, kaya, tarım, su kuralları, pan sınırı, Canvas2D, güncelleme, çevrimdışı ve Gerçek Dünya atlası, maden, lejant süzgeci, levha görünümleri ve zaman çubuğu, doğal tehlikeler, ulaşım, yatak değiştirme riski,
gök kipi ve tutulma yolu, hayvanlar, insan, halkları ve ilk tarım: 152 denetim. Hayvan yerlerinin izi için `python3` ister (`uretim/hayvan/iz.py`). GL tamponu korunmadığı için pikseller `__atlas.piksel` ile çizimle aynı karede okunur. Bulutta GPU yazılımla taklit
edilir, performans yanıltır (CLAUDE.md, "Tuzaklar"). Zamanlamaya bağlı bir denetim arada bir düşer, tekrarında geçer.
