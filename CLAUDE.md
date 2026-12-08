# CLAUDE.md — Dünyam Atlası (mobil repo)

Bu dosya, bu repoda çalışan Claude Code oturumları içindir. Amacı iki şey:
**dünyanın sahibinin ne istediğini** kaybetmemek, ve **neyin neden öyle
olduğunu** yeniden keşfetmek zorunda kalmamak.

Belgeler ve kod yorumları **Türkçe**. Kullanıcı Türkçe çalışıyor.

**Oturuma başlarken önce `DURUM.md`'yi oku**: şu an yayında olan, açık
kararlar ve bilgisayarda (asıl projede) yapılacaklar orada. Oturumu
bitirirken onu güncelle; kalıcı bilgi buraya, anlık durum oraya.

**26 Eylül'den beri iş yalnız GitHub + mobil Claude Code ile yürür;** bu
repo tek kaynaktır, asıl proje arşivdir. Aşağıda "asıl projede koşar"
diye geçen adımlar (Dünya doğrulaması, `_mk_heightmap.py`, `_akinti_kur.py`,
senkron) artık erişilemez; ne anlama geldiği `DURUM.md` → "Çalışma biçimi".

---

## 1. Bu repo nedir

Kurgusal bir gezegenin iklim atlası. İki parçası var:

- **Uygulama** (`index.html`, `app.js`, `style.css`, `sw.js`) — telefona
  kurulan bir PWA, koyu tema. Haritayı WebGL ile çizer (yumuşak ya da piksel
  görünüm, kabartma gölgesi), sınıf dağılımını, 12 aylık klimagramlı hücre
  kartını, Dolaşım sekmesinde aylık rüzgârı (akış çizgileri ya da hareketli
  parçacıklar), zemin olarak deniz yüzeyi sıcaklığını ya da rüzgâr hızını ve
  akıntı yollarını, Kar sekmesinde kar örtüsünü, bir de iç tutarlılık
  raporunu gösterir. **Arayüz (3 Aralık, "C tasarımı"; sahibi: "tamamen sıfırdan… yüksek kaliteli bir uygulama gibi; tuşlarda ve dokunuşta gecikme olmasın; harita hiçbir şeyin arkasında kalmasın; koyu mod", sonra "olmuş bu, birleştir"):** harita bütün ekran, kenarlarda yalnız saydam karartma, panel yok. Üstte başlık (`#hud`: katman adı, alt satır, küçük lejant şeridi; dokununca tam lejant ve katman seçenekleri levhası `#katman-levha`, `aciklamaYaz`), sağ üstte ayarlar (`#ayar-levha`: kabartma, su, bantlı renk, künye, iç tutarlılık, sürüm). Altta kadran (`#kadran`, `KATMANLAR`): katmanlar tek satırda, kamera kipi seçicisi gibi; dokun ya da kaydır, ortadaki açılır. Yalnız elle (parmak, tekerlek) kaydırma ortadakini açar (`elle`); kadranın kendi kaydırması (dokunulana ortalama, yön tuşları, ekran dönmesi) katman değiştirmez: yarıda kalınca önceki katmanı geri açıyordu (5 Aralık, testte ara sıra; main'de de). Aylık katmanlarda ay cetveli (`#cetvel`, parmakla taranır) ve oynat. İç model değişmedi: `katman` + arazi için `ayar.araziMod`; son katman hatırlanır (`ayar.sonKatman`). Köşeler orta (kart 14 px, balon ve düğmeler 10-12 px, seçimler 7 px; sahibi: "aşırı köşeli yapıyı değiştir", "tamamen yumuşak da yapma"); hareket transform/opacity ile (katman ve ayda çapraz geçiş `fotoAl`, halka dalgası, yaylı levhalar, kaydırmada atalet `akis`). Önceki arayüz (A: alt bölüm sekmeleri ve çipler, keskin köşeler) git geçmişinde. Kar motordan gelmez: `app.js` `karHesapla` aylık
  sıcaklık ve yağıştan bir kar kovası döndürür (kar payı −2..+4 °C arası
  doğrusal, erime 75 mm/°C/ay, örtü eşiği ay ortasında 10 mm su; ay ortası
  ay içi doğrusal yağış/erimeyle hesaplanır). Eşikler seçimdir; kaba bir
  sınama: Moskova normalleriyle 5 ay örtü (gerçekte ~4.5), Ulan Batur 4 ay
  ince örtü. Hiç erimeyen hücreler kartta "kalıcı (buzul)". Gündüz/gece
  sıcaklığı, ayın tipik tepesi/dibi ve ~30 yılda bir rekor da motordan gelmez:
  `app.js` `gunlukHazirla` aylık sıcaklık, yağış, yükseklik, kıyıya uzaklık,
  güneş ışınımı (gezegenin eksen eğikliği ve yılından; veride `gezegen`) ve
  yıllık genlikten istatistiksel tahmin eder. Katsayılar 209 ABD istasyonunun
  1991-2019 günlük verisinden (CMU/GHCN-D); istasyon dışarıda bırakılarak
  hata: gündüz-gece farkı 1.9, tepe 1.7, dip 1.35 °C. Gündüz-gece farkı
  √(gün/24) ile ölçeklenir (15 saatlik dönemde %21 küçüktü; gün artık 23,934 saat, fark yok). Kalibrasyon 25-48°K;
  tropikte ve çok yüksekte kaba. Sıcaklık haritasında Ortalama/Gündüz/Gece
  seçimi (Tepe/Dip 2 Aralık'tan beri yalnız kartta), kartta klimagram bandı ve satırı.
  **Seçim ve ayrıntı:** dokununca halka (`#halka`) ve yanında çağrı balonu (`#cagri`, `noktaOzet`): o noktada AÇIK KATMANIN değeri (Sıcaklık'ta o ayın °C'si, Tarım'da puan, Bitki'de biyom...). Balona dokununca yüzen ayrıntı kartı (`#detay`, yarı / tam; yatay kısa ekranda sağda), bölümler İklim / Yeryüzü / Yaşam / Su alt alta (`karaDetay`, `denizDetay`); harita noktayı kartın üstünde tutar (`noktayiGoster`). Geri tuşu önce levhayı, sonra ayrıntıyı, sonra seçimi kapatır. **Ayrıntı sadeleştirmesi (3 Aralık, sahibi telefonda: "hâlâ çok kalabalık ve zor anlaşılır"):** ilk ekranda iki kısa cümle (`iklimCumlesi`, sayısız), dört büyük sayı (yıllık ortalama, yağış, en sıcak gün, en soğuk gece; `kutular`), klimagram (lejantta yalnız grafikte olan öğeler); konular tek satır "ad · değer" (`kalem`), açıklama, Dünya örneği ve teknik ayrıntı satıra dokununca açılır (aşamalı gösterim, NN/g "defer secondary content for mobile"). Tarım etkenleri çubukla, en zayıfı vurgulu.
  İklim bölümünün başında veriden kurallarla üretilen tek cümle (`iklimCumlesi`; kuruluk
  Gaussen, yağış < 2 × sıcaklık, yalnız 0 °C üstü aylar) ve Dünya örneği, sonra klimagram.
  Yaşam bölümü dört katmanın satırını birden gösterir (katman açık olmasa da;
  `pikselOku` veri görselinden tek piksel okur). Piksel görünüm ve enlem/boylam
  ızgarası kalktı; künye, iç tutarlılık ve sürüm ayar çekmecesinden "Hakkında"
  sayfasına indi (şimdi ayarlar levhasında). Dokunma alanları en az 44-48 px. **Klimagram (2. aşama):** iki panel, ortak ay ekseni
  (`klimagram(V, ay)`, `KLIM`); üstte sıcaklık çizgisi ve gece-gündüz bandı, altta yağış
  (beyaz kısım kar), ay adlarının altında kar örtüsü şeridi; iki paneli kesen "su açığı"
  gölgesi Gaussen ölçütü (Köppen'in kurak mevsimi değil; adı bilerek farklı). Grafiğe
  dokununca ya da parmak kaydırınca o ayın değerleri üstte yazar (`klimOku`); haritanın
  ayı değişmez. **Seçim (3. aşama):** dokunuş hücreyi değil noktayı seçer (`secN`); kart
  ince dokunun o pikselinden okur: Köppen sınıfı `doku.png` B, yükseklik `yukseklik.png`
  (`inceBilgi`), sıcaklık o yüksekliğe veri içindeki `lapse_k_per_km` ile indirilir
  (`uret.py` yazar; ince Köppen dokusuyla aynı hesap), kar o sıcaklıkla yeniden; yağış
  hücreden (kart bunu yazar). İşaret hücre karesi değil halka; halka sürüklenince
  büyüteç açılır (Shift, Vogel & Baudisch 2007), uzun basış (~300 ms) da açar. Büyüteç ekran görüntüsünü 3 kat büyütür; ayrıntı yakınlaşınca artar. Denize dokununca (her sekmede) deniz kartı: su sıcaklığı, aylık rüzgâr yönü ve Beaufort şeridi, en sert/sakin ay, deniz buzu ayları, tropikal fırtına koşulu (su ≥ 26,5 °C, enlem 5-30°; motor siklon çözmez, yalnız eşik), yakındaki akıntı (`dunyam.currents.json`'dan; "mevsimsel genlik" girdisi akıntı sayılmaz), yağış, en yakın karanın yönü ve sınıfı. Derinlik, gelgit, dalga verisi yok. **Deniz (3 Aralık, sahibi: "deniz derinlik ile birlikte"):** Gerçek Dünya'nın deniz renkleri (`gercek/uret/zemin.py`: sığ/orta/derin üç durak, derinliğin logaritmasıyla; tropikte turkuaz, yüksek enlemde gri; ~1,5 px kıyı köpüğü; zayıf taban gölgesi), `denizRenk` gölgelendiricide. Derinlik `data/derinlik.png` (`tektonik/derinlik.py`): sahibin haritalarında deniz tabanı YOK (tuvalde tek değer, 16k'da düz zemin ve fırça izi), o yüzden levha modelinden gezegen çapında kurallarla: sırta uzaklık / yarı açılma hızı = yaş, GDH1 çökmesi (Stein ve Stein 1992); sahanlık 20-140 m, eni kıyı ovasının yüksekliğinden (alçak ~250 km, dağlık ~25 km, dalma-batma kıyısında dar); kıta yamacı ~100 km; SUB/OCB'de hendek. Kutu dışı düz derin ton (#070f16). Önceki (2 Aralık, "düz koyu deniz"): düz koyu + ~9 px kıyı vinyeti; daha önce kıyıya uzaklıktan çizilen sığ ton ve eşderinlik halkaları batimetri gibi durduğu için kalkmıştı. Dosya yoksa eski düz deniz. Göller ve nehirler her sekmede kaplama (`data/su.json`, `su/` üretir; ayarlarda aç/kapa, "Ana kollar / Bütün kollar"): "Ana kollar"da her ölçekte yalnız 1. kademe (yakınlaşınca diğerleri AÇILMAZ), "Bütün kollar"da dört kademenin hepsi (3 Aralık, sahibi); göle ya da nehre dokununca kartta Göl/Nehir satırı; nehirde ayrıca kolun aşağı ucundaki aylık akış rejimi ("Akış": en çok/en az ay, 12 çubuk; `su/rejim.py`, `nehirler[].r`). Kaydırırken su tuvali yeniden boyanmaz, CSS ile kayar. **Arazi ayrıntısı (4 Aralık, `arazi-ayrinti` dalı, 5 Aralık main'e birleşti; sahibi: "zoom yapıldığında terrain detaylarını arttıracak bir şey"):** harita dokusu 0,033° ve sahibin 16k'sı 0,0284°, gerçek ayrıntı bitmiş; sığdırma ölçeğinin ~3 katından sonra görüntü yalnız büyüyordu. Doku pikseli ekranda 1 → 3 cihaz pikseline büyürken kabartma gölgesi editör görselinden yükseklikten hesaplanan gölgeye geçer (`uAyrT`) ve dağlara Johansen'in aşınma süzgeci (2026, MPL-2.0; gölgelendiricide `erozyon`, `#ifdef AYR` bölümü) eklenir: oluk yönü taban eğiminden, gücü yerel yükseklik farkından (`data/ayrinti.png`, `ayrinti.py`; ovalar düz kalır), ekranda 1,5 pikselden küçük kat çizilmez. Gölge süzülmüş yüksekliğin ekran türevinden (`dFdx`, `OES_standard_derivatives`; yoksa bölüm derlenmez): süzgecin analitik türevi yaklaşık, Python denemesinde lekeli çıktı. Özet Hoskins'in "hash without sine"i (Quilez'inki 32 bitte büyük hücre numaralarında tarak çizgisi veriyordu). Üretilmiş görüntüdür, veri değil: ölçüm, kart ve iklim gerçek yükseklikten okur; ayarlarda "Arazi ayrıntısı". Su ağını bilmez: üretilen vadiler nehirlerle örtüşmez. **Donma ve bulanıklık düzeltmesi (sahibi telefonda: "zoom yaptıkça donma artıyor", sonra "blurlu biraz… hareket ederken her dokunuşta sıfırdan çiziyor"):** süzgeç ayrı programda (`AYR_GECIS`), harita durunca görünmeyen tampona tam çözünürlükte şerit şerit hesaplanır (`ayrSerit`, çift tampon `ayrDur.goster`/`yap`) ve bitince tek seferde gösterilir. Gösterilen tampon hesaplandığı görünümle (`gosterGor`) tutulur; gölgelendirici onu bugünkü görünüme taşıyarak okur (`uAyrEski`), kaydırırken ve yakınlaşırken ayrıntı haritayla birlikte kayar, yalnız ekrana yeni giren kenar parmak kalkana kadar süzgeçsiz taban gölgesi (`ayrTaban`). Her şeritten sonra tek piksel okunur (`readPixels`): şerit kareleri ekrana yansımadığı için tarayıcı onları beklemiyor, GPU işi birikip tampon değişirken ~580 ms'lik kareler çıkarıyordu; şerit boyu ölçülen süreye göre ~8 ms'lik işe ayarlanır. Yazılımsal GPU'da kaydırırken ve sonra en uzun kare 83 ms (ayrıntı kapalı 67-83; ilk sürüm 683). Taban eğimi dokusu yarı çözünürlükte kaldı: tam çözünürlük 8,3 MB, kayıplı WEBP kanalları karıştırır. **Pikselleşme (5 Aralık, sahibi: "bazı yerlerde çok bariz pikseller… pikselleşme olmasın"):** üç kaynak giderildi. (1) `ayrinti.png` eğimi 8 bitlik karekök kodlu `yukseklik.png`'den türetiliyordu, basamakları doku pikseli boyunda kare sıçramalar yapıyordu; artık harita dokularıyla aynı yoldan ondalıklı ince yükseklikten (`doku._ince_metre`), güç kanalı kare yayma yerine Gauss (kıyıda kare platolar bırakıyordu). (2) Gölgelendirici `ayrinti.png`'yi, yakında kara maskesini (kıyı şeridinde) ve kıyıya yakın derinliği kübik B-spline örnekler (`kubik`, dört çift doğrusal okuma; Sigg ve Hadwiger, GPU Gems 2). (3) Köppen sınırı yakında dört komşu pikselin çift doğrusal ağırlıkları sınıf başına toplanıp en ağırı seçilerek çizilir (`sinifSec`): kare merdiven yerine eğri sınır, renk karışmaz. (2) ve (3) yalnız doku pikseli 1,25 cihaz pikselinden büyükken (`uYumusak`). Yazılımsal GPU koşullu dalları atlamadığı için orada ana çizim ~83 → ~117-150 ms ölçüldü (kod çalışmasa da); telefon GPU'sunda tek tip dallar atlanır, telefonda bakılacak. **Ölçüm (4 Aralık, sahibi: "alan ve mesafe ölçmek için… önerdiğin gibi yap"):** kip; sağ üstte cetvel düğmesi (`#olc-ac`) ya da ayrıntı kartında "Buradan ölç" (`#detay-olc`). Kipte dokunuş nokta koyar, köşe sürüklenince taşınır ve büyüteç açılır, uzun basış parmağın altına köşe koyup sürükletir, çift dokunuş yakınlaştırır (eklenen nokta geri alınır), ilk köşeye dokununca (3+) alan kapanır; Geri al, Alanı kapat / Yola çevir, Temizle; geri tuşu ve Escape kipi kapatır. Hesap küre üstünde (`radius_km`): mesafe büyük daire, alan büyük daire kenarlı küresel çokgen (yelpaze üçgenlerinin işaretli fazlası, Van Oosterom ve Strackee 1983); ekranda büyük daire yayı (`yay`). Kart (`#olc-kart`, kadranın yerinde): yolda yükseklik profili (denizde derinlik), Köppen şeridi, en yüksek, çıkış/iniş, İstanbul-Ankara (351 km) oranı; alanda kara payı, ilk üç Köppen sınıfı, yağış, sıcaklık, en yüksek, Türkiye (783.562 km²) oranı (~900 örnek, alan ağırlıklı). Seçenekler araştırmayla sunuldu: Google Haritalar/Earth nişangâh yerine Fulcrum'un dokun-sürükle yolu seçildi (büyüteç zaten vardı). **Su çizimi (3 Aralık, sahibi Gerçek Dünya ekran görüntüsüyle: "nehirler bu şekilde olsun… basit çizgiler, çok abartmadan"):** Gerçek Dünya'nınkiyle (Natural Earth) aynı: her kol tek kalınlıkta ince çizgi (kademe 1 ~1,25 px, 4 ~0,65 px, yakınlaşınca en çok 1,5 kat), açık mavi-gri, Köppen zemininde koyu; göl koyu dolgu (#1b3640), ince açık kıyı; "Ana kollar"da uzakta 1.000 km² altı göller çizilmez. Debiyle kalınlaşma, deniz renkli kollar (2 Aralık), delta çökel bulutu ve ana kipte delta çatalları kalktı. Dolaşım sekmesinde su çizilmez. Yeryüzü bölümünde "Yükseklik / Levhalar" seçimi: Levhalar'da levha renkleri, adları ve hızları, sınırlar (yakınsak kırmızı ve dişli, ıraksak yeşil, dönüşüm turuncu) ve volkan kuşakları (`data/tektonik.json`, `data/levha.png`; `tektonik/uygulama.py` üretir); dokununca kartta Levha/Sınır/Volkan satırı. Sonra "Kaya" (8 Aralık): tektonik hikâyeden kaya illeri ve 16 kaya grubu (mermer 8 Aralık'ta eklendi: yaşlı dağın kireçtaşı) (iki harita, sahibi gevşek örtü "bölgenin asıl kimliği olan kayaları" gizleyince: varsayılan "Ana kaya" `data/kaya.png` örtüsüz, seçenekle "Yüzey" `kaya_yuzey.png` gevşek çökel örtüsüyle; paletli, 1-16 grup, 17-32 il sınırındaki koyu ton; `kaya_veri.png` R = ana kaya + 1, G = il + 1, B = 255 örtülü; `kaya.json` `pay` yüzey, `pay_ana` ana kaya; `gorunum/kaya_taslak.py` yazar, veri.yml üretmez; tektonik, hikâye ya da İKLİM değişince elle: gevşek örtü Köppen'i (`doku.png`) ve son buzul çağı buzunu (`buzul/_izler.npz`) okur; bitki ve toprak da kayayı okur, o yüzden kayadan sonra bitki → toprak → tarım, hayvan. 8 Aralık tutarlılık turu: karadaki etkin volkan kuşağında ana kaya andezit, kristalin illerin alçak düzlüklerinde platform örtüsü, Derin Göl Yarığı varsayımla; `gorunum/ARASTIRMA.md`), toprakla aynı GL yolu (paletli katmanlar yakında, uYumusak, `katSec` sınıf seçimiyle: dört komşu indeksin ağırlığı, en ağırı; renk karıştırmak bulanık kare çiziyordu); ikinci kayalar ve örtü harita dokusunun ızgarasında, ince yükseklikten; balonda grup ve il, kartın Yeryüzü bölümünde Kaya satırı (grup, Dünya örneği, ilin hikâyesi, içindeki ikinci kayalar). Taslak: il yerleri sahibin etiketli haritasından, sınırlar kurallarla (`gorunum/ARASTIRMA.md`). Yaşam bölümünde "Bitki örtüsü": iklimden doğal biyom haritası (`data/bitki.png`, `bitki_veri.png`, `bitki.json`; `bitki/bitki.py`, BIOME1 eşikleri, `BITKI.md`), kabartmayla gölgeli; kartta biyom ve nedeni; ofiyolitte orman serpantin çalılığına döner (8 Aralık, kaya haritasından). Sonra "Toprak": bölgesel (zonal) WRB toprak türleri, biyom + ana kaya (8 Aralık: kireçtaşında rendzik Leptosol, bazaltta Vertisol, kurak tuzda Solonchak, çölde gevşek örtüde Arenosol, ofiyolitte Leptosol; `kaya_oku`) + eğim + önülke alüvyon ovası + volkan kuşağı + kapalı havza + nehir taşkın ovasından (`data/toprak.png`, `toprak_veri.png`, `toprak.json`; `toprak/toprak.py`, `TOPRAK.md`), aynı yoldan kabartmayla gölgeli; kartta toprak türü ve Dünya'daki örneği. (Yaşanabilirlik katmanı 2 Aralık'ta kaldırıldı, sahibi: "bu katmanı tamamen kaldıralım"; `yasam/yasam.py` yalnız Tarım ve Hayvanlar üreticilerinin ortak fonksiyonları için duruyor, `YASAM.md`.) **Yaşam katmanları ince ızgarada (5. aşama, 2 Aralık):** dördü de harita dokusunun ~0,033° ızgarasında (`yasam/ince.py`): sıcaklık ince yükseklikle (lapse), yağış 8 Aralık'tan beri Yağış ve Köppen katmanlarıyla aynı ince yağış (`doku._yagis_carpan`; rüzgâr `buzul/_iklim_bugun025.npz` U, V) ve su dengesi (gerçek buharlaşma, nem oranı, kalıcı kar) piksel başına (`ince.su_dengesi`; önce ~10 km'den ara değerdi), nehir koridorları `su.json` çizgisinden; eğim, alüvyon, havza, volkan maskeleri kaba ızgarada sahibin eşikleriyle hesaplanıp büyütülür (eşikler çözünürlüğe duyarlı, §7.2). Kara geneli paylar eskisinden en çok ~1 puan kaydı (Sulak alan %7,7 → %6,5). Kartın veri görselleri (~8 MB) açılıştan sonra boşta yüklenir (`veriGorsel`). **Gecikme düzeni (3 Aralık):** Yaşam katmanları ve kar ayları GL dokusu; görseller açılışta dilimli iş kuyruğunda (`isEkle`, en çok ~10 ms) 8 bit indeks + palete çevrilip GPU'da tutulur (`indeksle`, `katHazir`, `karHazirla`): görselden doğrudan doku yüklemek (renk profili kapalı) tarayıcıyı her geçişte görseli yeniden çözmeye zorluyordu (~250-300 ms, CPU x4). İnce doku ve yükseklik de diziye çıkarılır (`dokuKod`, `yukDizi`): büyük görselden tek piksel okumak çözüm önbelleğinden düşünce ~600 ms sürüyordu. Görünümler önbellekte (`gorAl`). Ölçüm yöntemi ve sayılar `DURUM.md` → "C tasarımı". Üretim sırası: `gorunum/kaya_taslak.py` → `bitki.py` (ince girdileri `bitki/_bitki_ince.npz`'e yazar) → `toprak.py` → `tarim.py`, `hayvan.py`; önbellekler (`buzul/_iklim_bugun025.npz`, `su/_akim.npz`, `su/_su.npz`, `su/_disa.pkl`) `SU.md`'deki zincirle main'in iklimiyle kurulur. Sonra "Tarım" (5 Aralık'tan beri ekin modeli; sahibi: "16-17. yy teknolojisi… en uygun ekin, ikinci ve üçüncü de olsun… yıllar arası değişkenliğe gerek yok"): 22 ekin tek tek (EcoCrop gereksinimleri, GAEZ v4'ün sadeleştirilmiş yöntemi: dekad su dengesi, büyüme sezonu, en iyi ekim zamanı, kışlık tahıllarda dinlenme ve vernalizasyon, ıslaklık, GAEZ düşük girdi toprak puanı, eğim; `tarim/ekin.py`, `tarim/ekinler.py`, araştırma `tarim/ARASTIRMA.md`, gerçek Dünya sınaması `tarim/dunya_sina.py` 33 noktada 31); iki harita, "En uygun ekin" (varsayılan, `tarim*_ekin.png`, indeks = ekin + 1) ve "Verimlilik" (viridis puan rampası, `tarim*.png`, indeks = puan + 1); iki su seçeneği, "Nehirle sulamalı" (varsayılan) ve "Yalnız yağmur"; en uygun ekin uygunluk × değer (gözlenen tercihten) × yılda hasatla seçilir (6 Aralık, `tarim/GERCEK_EKSIKLER.md`); kartta en uygun üç ekin ve puanları, en uygunun beş etkeni (ısı, su, ıslaklık, toprak, arazi), ekim zamanı, yılda ürün sayısı, nadas payı (`tarim*_veri.png` yarım çözünürlük, dikey 5 bölüm; `tarim.json`, `TARIM.md`). Sonra "Hayvanlar": iki okuma, "Topluluklar" (biyom + dağ + sulak alan; kartta Dünya'dan tipik hayvanlar, kurgu tür yok) ve "Tür zenginliği" (su-enerji, Hawkins vd. 2003; arazi çeşitliliği, Rahbek vd. 2019) (`data/hayvan*.png`, `hayvan_veri.png`, `hayvan.json`; `hayvan/hayvan.py`, `HAYVAN.md`). Veriyi `data/atlas.json`'dan,
  harita dokularını `data/doku.png`, `yukseklik.png`, `kabartma*.jpg`,
  `dolasim.png`'den okur.
- **Üretici** (`uret.py` + `motor/` + `dunya/`) — iklim motorunun ve dünya
  tanımının kopyası. O `data/atlas.json`'u üretir.

Motor bir GCM değil: akışkanlar dinamiği yok. Katmanlı, belirlenimci bir
hesap. Girdi bir yükseklik haritası ve gezegen parametreleri; çıktı 12 aylık
sıcaklık ve yağış alanları ile hücre başına bir Köppen-Geiger sınıfı.

Asıl proje ayrı bir klasörde (`Proje 3`, git'te değil). Orada motor Dünya
verisine karşı doğrulanıyor. **Bu repo o projeye bağımlı değildir** — burada
`numpy`, `scipy`, `pillow` yeter.

---

## 2. Dünyanın sahibinin istekleri

Bunlar oturumlar boyunca tekrarlanmış, kalıcı istekler. Bir değişiklik
önerirken bunlara çarpıyor mu diye bak.

### 2.1 Mimarî istekler

- **Hiçbir şey Dünya'ya özel sabitlenmeyecek.** Gezegen özellikleri
  `dunya/dunyam.json`'da, okyanus akıntıları `dunya/dunyam.currents.json`'da.
  Motorun içine "Dünya'da şöyledir" diye bir sayı gömmek yasak. Dünya, motorun
  *birinci test dünyası*; yerleşik değil.
- **Okyanus akıntıları elle tanımlanır.** Motor akıntı türetmez; dosyadaki
  yollar, genişlikler ve sıcaklık anomalileri kullanılır. Bu bir eksiklik
  değil, seçim: akıntı yerleşimi dünyanın sahibinin kurgusal kararı.
- **Repo tek başına yetmeli.** Kullanıcının kendi sözleriyle: *"sadece
  github reposundaki dosyaları kullanarak sistemde hesap gibi değişiklikler
  yapmak… şu an masaüstüne bağımlı, bunu istemiyorum."* Bu yüzden `motor/`
  ve `dunya/` burada kopya olarak duruyor ve GitHub Actions veriyi kendisi
  üretebiliyor.
- **Mobil uygulama hızlı güncellenebilir olmalı**, private repo. Cloudflare
  her push'ta yayınlar (sabit adres, önünde Access), telefondaki uygulama
  kendini günceller (§7.5). Veri değişince uygulama koduna dokunulmaz.

### 2.2 İklim istekleri (dünyanın nasıl hissettirmesi gerektiği)

Bunların her biri bir şikâyetten doğdu ve ölçülerek karşılandı. Gerekçeler ve
elenen kollar `dunya/dunyam.json` içindeki `_` ile başlayan notlarda.

| istek | nasıl karşılandı | not |
|---|---|---|
| "yağış olayları çok abartı, her yer muson/yağmur ormanı" | önce `convective_c` 0.42 → 0.12, `rh_ocean` 0.80 → 0.70; bayat eğriyle ayarlandığı anlaşılınca **şimdi 0.27 / 0.75** (yarı yol) | `_yagis_ayari`, `_params_notu` |
| "gerçek ve büyük bir Akdeniz kuşağı istiyordum, hiç yok" | `k_itcz` 0.20 → 0.60; muson o zaman kapatıldı, sonra **yeniden açıldı** (`monsoon_k_hpa_per_k` 1.3) | `_akdeniz`, `_muson` |
| "savan oranını azaltalım, yerine ılıman kuşak, ~%9" | deniz seviyesi sıcaklığı 20 → 14 °C, eksen eğikliği 23.44° → 28° | `_savan` |
| "orta hattında mor ok gibi bir kuşak var" | önce `moist_crit_soft` 0.10, `blocking_spread_km` 1600; arazi değişince ok geri gelmedi, **şimdi 0 / 1200** | `_ok_seridi` |
| "batıdaki kama da düzelsin" | önce `blocking_dz_m` 900 → 3600; **şimdi 900** (motor varsayılanı) | `_ok_seridi`, `_yagis_ayari` |
| "işaretli platoda at göçebesi bozkırı olsun, ortası hardcore çöl olmasın" | gün uzunluğu 15 saat | `_donus` |
| "dünya çok sert, yaşanabilir olsun" | kara 60°K..−7°K'ye taşındı | `_yumusatma` |
| "en üst 60 olsun, orta olsun" | `KUZEY_KARA, GUNEY_KARA = 60, -7` | `_mk_heightmap.py` |
| "sol üstteki bölge çok soğuk" | dünyanın sahibi araziyi kendisi alçalttı | `_bekleyen` |
| "kış yağışı dünya genelinde çok az, kar da" | fırtına yolu terimi, `storm_c` 60 (yeni parametre); 7 Aralık'tan beri **kapalı** (aşağıda, `_col_kusagi`) | `_firtina` |
| "kış yağışı kıta içine ulaşmıyor; kış yağışı öncelikli" (6 Aralık) | girdap nem karışımı baroklinikliğe bağlı ve sırtlarda engelli: `eddy_baro_k` 16, `eddy_baro_mevsim` 0.33, `eddy_engel_m` 1000, `eddy_engel_serbest_m` 600 (yeni anahtarlar, motorda 0 = kapalı); gerçek Dünya'da sınandı (Köppen ana 0,488 → 0,542). Bedeli Tuzak Çanağı bozkırı; bozkırı artırma yolları sonra. `deney-ruzgar`'da (7 Aralık, main'de) k 6, rüzgâr ve nem bütçesiyle birlikte | `_kis_girdabi`, `_ruzgar_ayari` |
| "12-30°K arası bozkır değil de çöl olsaydı" (7 Aralık) | muson `monsoon_k_hpa_per_k` 0,8 → 0,4: kuşakta çöl %16 → %28 (gerçek Dünya'da Köppen 0,599 → 0,611). Çoğunluğu çöl yapan kollar (muson 0, iç deniz ılık değil) kuzeyin yazını kurutuyordu; sahibi: "çok değiştiriyor". Sonra (sahibi: "hiç istemediğim yerler bozkır oldu") kış fırtınası `storm_c` 60 → 0: subtropiğe kış yağmuru ekleyip çölü bozkır yapıyordu; kuşakta çöl %45, karada bozkır %23 → %18. Yan etki: kış yağışı ve bozkır poligonunda otlak arttı (bozkır biyomu %44) | `_col_kusagi` |
| "kendi içinde tutarlı olsun" (su bütçesi Dünya'nın 2 katıydı) | nem korunumu (`conserve_moisture` 1, yeni anahtar), `land_recycle` 0.25 → 0.65, `eddy_blend` 0.005 → 0.02 (etkin difüzivite motor notundaki ~1e6 m²/s); sabit buharlaşma tavanı denenip **reddedildi** | `_su_butcesi` |

### 2.3 Çalışma biçimi istekleri

- **Ölçüt neyse o.** Bir keresinde sıcaklık yoluyla düzeltme önerildi ve
  cevap *"yağış oranı ile benim sorunum, sıcaklıkla değil ki"* oldu. Hangi
  eksende şikâyet varsa orada çalış; başka eksende kazanç sunma.
- **Kurgu fizikten önce gelir — istendiğinde.** Bir şey motorun kuralları
  içinde imkânsızsa "imkânsız" deyip durma: kuralı değiştirmeyi ve bedelini
  sun. `k_itcz`'yi Dünya-doğrulanmış 0.20'den 0.60'a çıkarmak böyle bir
  karardı; bedeli Af yağmur ormanının sıfırlanması oldu ve bilerek verildi.
- **Görselle sor, tabloyla değil.** Bir seçenek listesi sunarken haritayı
  PNG olarak karşılaştır. Bir kez sınıf tablosunda görünen kazanç haritada
  görünmedi: atlas paletinde Af/Am/Aw aynı turkuazın üç tonuydu (ton farkı
  8 derece). Karar yanlış ölçütle verilmişti.
- **Uzun koşu sırasında boş bekleme.** 0.25 derecelik koşu 4 çekirdekli bulut
  makinesinde ~16 dakika (25 Eylül, nem korunumu açık, aylar paralel;
  sıralıyken ~35 dk). Nem çözücüsü 12 ayı `fork` ile paralel çözer, sonuç bit
  bit aynı (`surum` doğrulandı); Windows'ta ya da `DUNYAM_ISCI=1` ile sıralı.
  Tek bir ayın yarıdan fazlası `grid.smooth`: korunum her adımda bir Gauss
  yumuşatması daha ekliyor.
  Arka plana al, o sırada bağımsız işi yap. Çıktıyı dosyaya yönlendirdiğinde
  tamponlanır — koşu bitene kadar dosya boş görünebilir, bu normal.
- **Yüzdeler alan ağırlıklı olacak.** Kullanıcıya gösterilen her oran.
  Gerekçe aşağıda (§7.1).

---

## 3. Repo düzeni

| yol | ne |
|---|---|
| `index.html`, `style.css`, `app.js` | uygulama (dokunmatik pan/pinch ve atalet, kadran, çağrı balonu, ayrıntı kartı, levhalar; yatay kısa ekranda ayrıntı ve levhalar sağda; harita için serbest alanı yalnız `gorunen()` hesaplar, değerleri `yerOlc` yazar) |
| `sw.js`, `manifest.webmanifest`, `icons/` | kurulum ve çevrimdışı çalışma |
| `data/atlas.json` | uygulamanın veri dosyası (yıllık alanlar, 12 aylık kara verisi, sınıflar) |
| `data/doku.png`, `yukseklik.png`, `kabartma.jpg`, `kabartma_gri.jpg`, `kabartma_bir.jpg`, `kar_yil.png`, `kar_01..12.png`, `yagis_yil.png`, `yagis_01..12.png` | harita dokuları, ~0.033° (2 Aralık'a kadar 0.066°; sahibi telefonda "görüntü blurlu"). Yükseklik tuvalin ara değeri + sahibin 16k Merak haritasının ince ayrıntısı (`doku._ince_metre`; kıyı ve kara maskesi tuvalden). Köppen sınıfı ve kar örtüsü piksel başına, araziye indirilmiş iklimden (`doku._ince_iklim`: sıcaklık deniz seviyesine indirilip ince yükseklikle kaldırılır; yağış 7 Aralık'tan beri hücre içinde yeniden dağıtılır, `doku._yagis_carpan`: rüzgâr yönüne göre yamaç etkisi, CHELSA tipi çarpan 0,7-1,3, ve yükseklik etkisi %6/100 m; hücre ortalaması korunur; sahibi: "yağmur haritası çok detaysız"; yağış dokuları yarım çözünürlük, atlas.json'la aynı bayt kodlaması, uygulama Yağış katmanında hücre alanı yerine bağlar, balon ince değeri gösterir; yaşam katmanları 8 Aralık'tan beri aynı ince yağıştan, kartın klimagramı hâlâ hücre yağışından); kar dokuları `karHesapla`'yla aynı kova, uygulama Kar katmanında hücre alanı yerine onları gösterir (ilk istekte yüklenir; kart hâlâ hücreden). Doku telefonun MAX_TEXTURE_SIZE'ını aşarsa `dokuSigdir` küçültür. (kıyı + okyanus uzaklığı + yumuşak sınıf; yükseklik; üç kabartma: editör görselinden, ince yükseklikten ve ikisinin birleşimi — büyük biçim griden, ince doku editörden; uygulamada varsayılan birleşik). Editör görseli sahibin KONTURSUZ çıktısı olmalı: konturlu görselde tırtık gölgeye geçiyor |
| `data/ayrinti.png`, `ayrinti.py` | arazi ayrıntısının girdisi, harita dokusunun kutusunda yarı çözünürlük: R, G = doğu ve kuzey eğimi (karekök kodlu, ±0,25), B = ayrıntı gücü (yerel yükseklik farkı / 250 m, Gauss); `ayrinti.py` harita dokularıyla aynı yoldan ondalıklı ince yükseklikten yazar (`doku._ince_metre`; dünya tanımı ve 16k gerekir; veri.yml üretmez; arazi değişince elle) |
| `data/derinlik.png` | deniz derinliği, harita dokusunun kutusunda yarı çözünürlük (~0,066°): R = 255·√(derinlik/7000 m), G = taban gölgesi; `tektonik/derinlik.py` yazar (veri.yml üretmez; levha modeli ya da kıyı değişirse elle) |
| `data/dolasim.png` | Dolaşım sekmesi: 12 ay alt alta, R/G = yüzey rüzgârı u/v, B = deniz yüzeyi sıcaklığı; ~0.75° bloklar. Akıntı yolları `atlas.json`'da, motora giren dosyadan olduğu gibi |
| `data/su.json` | su katmanı: nehir kolları (kademe 1-4, debi, fark kodlu 0.01° koordinat), göl kıyıları ve delta çatalları; 3 Aralık'tan beri `su/ince_ag.py` yazar (nehirler ve kıyılar ~0,033° ince arazide, göller ve su dengesi `su/uret_su.py`'nin kaba çözümünden; veri.yml ÜRETMEZ; iklim değişirse elle yeniden koşulur, `SU.md` → "İnce ağ") |
| `uret.py` | dünyayı koşup `data/`'yı yazan tek giriş noktası |
| `doku.py` | harita dokularını üretir (`uret.py` çağırır) |
| `kabartma_kaydet.py` | sahibin editör görselini kabartma kaynağı olarak repoya alır ve araziye oturtur |
| `data/kaya.png`, `data/kaya_yuzey.png`, `data/kaya_veri.png`, `data/kaya.json` | kaya illeri (ana kaya ve yüzey): harita dokusunun ızgarasında (~0,033°, 66°K..4°G, 48°B..42°D) paletli kaya grubu ve il sınırı; kart için R = grup + 1, G = il + 1; grup ve il adları, açıklamaları, Dünya örnekleri, payları. `gorunum/kaya_taslak.py` yazar (veri.yml üretmez; iklim değişince de yeniden koşulur, sonra bitki → toprak → tarım, hayvan) |
| `data/tektonik.json`, `data/levha.png` | tektonik katman: levhalar, sınır çizgileri, volkan kuşakları; harita kutusuna kırpılmış levha kimliği. `tektonik/uygulama.py` yazar (veri.yml üretmez) |
| `data/bitki.png`, `data/bitki_veri.png`, `data/bitki.json` | bitki örtüsü: paletli biyom haritası (2 Aralık'tan beri ~0.033°, harita dokusuyla aynı ızgara; `yasam/ince.py`); kart için aynı ızgarada R = biyom kodu, G = nem oranı, B = en soğuk ay; biyom adları, açıklamaları, renkleri, payları. `bitki/bitki.py` yazar (veri.yml üretmez) |
| `data/toprak.png`, `data/toprak_veri.png`, `data/toprak.json` | toprak türleri: paletli WRB haritası (~0.033°, bitki ile aynı ızgara); kart için aynı ızgarada R = toprak kodu; toprak adları, açıklamaları, renkleri, payları. `toprak/toprak.py` yazar (veri.yml üretmez) |
| `worldinfo/dunyam_ana_16k.png` | sahibin Merak ana haritası (16 bit, 16000×7719; 23 Kasım, Köprü Kıstağı'yla). Tuvale kaydı `tektonik/kaynak/kayit.json`; tektonik hikâyenin koordinatları bu görüntünün pikseli |
| `tektonik/`, `buzul/`, `su/`, `bitki/`, `toprak/`, `yasam/` (yalnız ortak fonksiyonlar), `tarim/`, `hayvan/` | levha modeli, buzul geçmişi, göl ve nehirler, bitki örtüsü, toprak türleri, yaşanabilirlik modelinin ortak fonksiyonları (katman kaldırıldı), tarımsal verimlilik, hayvanlar; giriş belgeleri `TEKTONIK.md` (özet `tektonik/OZET.md`), `BUZUL.md`, `SU.md`, `BITKI.md`, `TOPRAK.md`, `YASAM.md`, `TARIM.md`, `HAYVAN.md` |
| `motor/` | iklim motoru — asıl projedeki `climate/` kopyası |
| `dunya/` | `dunyam.json`, `dunyam.currents.json`, `dunyam_heightmap.png`, `kabartma_kaynak.jpg` |
| `requirements.txt` | numpy, scipy, pillow — hepsi bu |
| `.github/workflows/veri.yml` | değişiklikte veriyi GitHub'da yeniden üretir |
| `test/uygulama_test.js`, `.github/workflows/uygulama.yml` | tarayıcı testi: açılış (tek yükleme), okyanus koyu / kara belirgin, kadran ve ay cetveli, oynat, dokununca halka ve çağrı (açık katmanın değeri), ayrıntı kartı (yarı, tam, geri tuşu), halka sürükleme ve büyüteç, Bitki GL dokusu, nehir kuralı (ana kollar yakınlaşınca da yalnız 1. kademe), ayarlar, deniz çağrısı, Köppen sınıf seçimi, yatayda yan ayrıntı, gündüz sıcaklığı, kar, rüzgâr çizgileri ve parçacıklar, levhalar, tarım seçeneği, göl satırı, pan sınırı, WebGL yokken Canvas2D, güncelleme denetimi, çevrimdışı. GL tamponu korunmadığı için pikseller `__atlas.piksel` ile çizimle aynı karede okunur. `veri.yml` yeni veriyi bu test geçmeden commit etmez |
| `mevsim_olc.py` | yağışın mevsimselliğini ölçer (kara min/max ay oranı, 36°K kuzeyinde f/s/w payları, korunan istekler, yılda ≥3 kez dönen rüzgâr payı) ve harita çizer; `--p` ile params denemesi, `--kod`/`--kiyas` ile sınıfı değişen kara payı. Veri yazmaz |
| `_senkron_kontrol.py` | kopyalar asıl projeyle aynı mı |
| `yayinla.sh`, `wrangler.jsonc` | Cloudflare derleme komutu ve yayın ayarı: yalnız uygulama dosyalarını `site/`'ye kopyalar (motor ve dünya tanımı yayınlanmaz) |
| `baslat.bat` | yalnız bilgisayarda aç (http://localhost:8778) |
| `tunel.bat` | telefona kurmak için geçici HTTPS tünel (yedek yol; yalnız `yayinla.sh` kümesini `site/`den sunar, liste iki dosyada aynı olmalı) |

`motor/reference.py` **yoktur ve olmamalı**: o dosya Dünya doğrulamasına
özeldir, `rasterio` ister ve kurgusal dünyada hiç koşmaz.

---

## 4. İklimi değiştirmek

```bash
pip install -r requirements.txt
python uret.py --res 1.0 --ozet     # kaba deneme, ~1 dk
python uret.py --ozet               # gerçek çözünürlük (0.25), ~16 dk (GitHub'da ~12)
```

`uret.py` dünyayı `dunya/`'dan okur, motoru koşar, iç tutarlılık raporunu
basar, `data/atlas.json`'u yazar.

**İç tutarlılık kontrollerinden biri düşerse veri YAZILMAZ** (`--zorla` ile
geçilir). Bu kontroller modelin kendi fiziğiyle çelişip çelişmediğine bakar:
sıcaklık enlemle düşüyor mu, yükseklik sabitken yüksek yerler soğuk mu,
yarıkürelerin mevsimleri ters mi, okyanusun mevsim genliği karadan küçük mü,
sınıf dağılımı dejenere mi. Düşen bir kontrol neredeyse her zaman **bozuk
girdi** demektir — ters çevrilmiş yükseklik haritası, yanlış
`sea_level_value`, saçma bir parametre — model hatası değil.

### Neyi nereden değiştirirsin

| ne | yer |
|---|---|
| gün uzunluğu, eksen eğikliği, deniz seviyesi sıcaklığı, yıl | `dunya/dunyam.json` üst seviye |
| yağış, muson, kuşak salınımı, engellenme | `dunya/dunyam.json` → `params` |
| deniz seviyesi değeri, en yüksek nokta, yükseklik eğrisi | `dunya/dunyam.json` → `heightmap` |
| okyanus akıntıları | `dunya/dunyam.currents.json` |
| arazi | `dunya/dunyam_heightmap.png` (16 bit gri, 2:1 equirectangular) |
| hesaplama yöntemi | `motor/` — `moisture.py`, `temperature.py`, `circulation.py`, `koppen.py` … |

`dunyam.json`'daki `_` ile başlayan alanlar **karar günlüğüdür**: her ayarın
neden o değerde olduğu, hangi seçeneklerin ölçülüp elendiği orada yazılı.
Bir ayarı değiştirirken oradaki notu da güncelle — bu proje boyunca en çok
işe yarayan alışkanlık bu oldu. Notla veri çelişiyorsa bu bir hatadır.

### GitHub üzerinden, bilgisayar açmadan

`dunya/`, `motor/`, `uret.py` ya da `doku.py` değişip push edilince
`.github/workflows/veri.yml` `uret.py`'yi koşar, yeni veriyle uygulama testini
koşar ve test geçerse değişen `data/`'yı commit eder. Motor belirlenimci:
girdi aynıysa `surum` aynı çıkar ve commit atılmaz; test adımı da yalnız veri
değiştiğinde koşar (ilk kez 24 Eylül'de, rapor metni değişikliğinde koştu ve
geçti). Actions sekmesinden **atlas verisi → Run workflow** ile elle de
başlatılır (çözünürlük orada seçilir). Ölçüldü: 1365×682 hücre, 12/12
tutarlılık, GitHub koşucusunda ~12 dk (aylar paralel; sıralıyken ~20). Koşu sırasında dala başka commit
gelirse iş akışı push'tan önce `git pull --rebase` yapar.

---

## 5. Motorun yapısı

Katman numaraları özgün plandan gelir; **koşma sırası bağımlılıklara göredir
ve bilerek farklıdır.** Gerçek sırayı bilen tek yer `motor/model.py`:

```
dolasim -> SST -> taban kara sicakligi -> denizellik -> muson
                                            ^             |
                                            +-------------+   (TEK dongu)
                                  -> lapse -> nem -> koppen
```

### Kırılması kolay sıra kısıtları

- **Okyanus karadan önce çözülür.** Kara enerji dengesi okyanus çözümüne
  zayıf-sıcaklık-eğimi terimiyle bağlanır.
- **Denizellik lapse'ten önce koşar.** Hava kütlesi deniz seviyesinde
  değiştirilir, sonra kaldırılır. `apply_lapse` son sıcaklık adımıdır.
- **Denizellik rüzgâr ister, muson sıcaklık ister.** Bu yüzden tek geri
  besleme geçişi var: zonal rüzgâr → sıcaklık → basınç anomalisi →
  düzeltilmiş rüzgâr → yine sıcaklık. Sabit geçiş sayısı belirlenimciliği
  korur.
- **Küresel koşular boylamda sarmalanır.** Her katman `Grid.ddx` / `smooth` /
  `sample` / `wrap_j` üzerinden gider. Yeni bir katman eklemek bu yardımcıları
  kullanmak demektir, ham `np.gradient(..., axis=1)` değil.
- **Kara maskesi kaynak çözünürlüğünde, küçültmeden ÖNCE hesaplanır.**
  Tersi dar boğazları kapatır.

### Değişmezler

- `Grid.lat` **kuzeyden güneye, azalan.** Bütün meridyenel eğim işaretleri
  buna bağlı.
- `grid.elev` okyanus hücrelerinde **deniz tabanıdır.** Havanın üzerinde
  aktığı yüzeyi düşünen her şey kelepçelemeli:
  `np.maximum(elev, sea_level_m)`. Unutulduğunda her kıyıda sahte 3100 m'lik
  bir tırmanış çıkmıştı.
- **Rüzgâr hiçbir zaman kuralla dayatılmaz**, her zaman basınç eğiminden
  türetilir. `monsoon.py`'nin yalnızca bir basınç anomalisi eklemesi ve aynı
  fonksiyonun muson rüzgârını üretmesi bu yüzden.
- **Elle yazılan dünya dosyaları bir güven sınırıdır.** `load_currents` her
  akıntıyı doğrular (yol ≥ 2 nokta, `width_km` > 0), çünkü bir yazım hatası
  eskiden sessizce yutuluyordu. Aynı sebeple `uret.py` ve `mevsim_olc.py`
  motorun okumadığı `params` adında durur (`bilinmeyen_params`; `heightmap` anahtarlarında da; yeni bir
  parametre katmanın `DEFAULTS`'una ya da `params.get("..")` ile eklenmeli).
- Motor çekirdeği **saf numpy + scipy**. `grid.from_heightmap` bir zamanlar
  koşulsuz `import rasterio` yapıyordu ve bu repo GitHub Actions'ta tam o
  satırda düştü; artık `_heightmap_oku` Pillow'a düşüyor ve iki okuyucu
  birebir aynı diziyi veriyor.

---

## 6. Dünyanın kimliği

Bu sayılar dünyanın kendisidir; değiştirmek başka bir gezegen yapar.

**30 Kasım'dan beri gezegen Dünya değerleriyle koşuyor** (`deney-dunya`, `deney-dunya-k5` dalları main'e geçti;
`dunyam.json` → `_dunya_deneyi`, `DURUM.md`). Yayındaki veri: gün 23,934 saat, eğiklik 23,44°, yıl 365,25 gün,
deniz seviyesi sıcaklığı girdisi 13 °C; künyede kara payı %6,3, kara kuşağı 65°K-2°G, en yüksek nokta 5.440 m. Aşağıdaki
tablonun gün, eğiklik, sıcaklık ve kuşak satırları 15 saatlik dönemin kararlarıdır ve `_donus`, `_savan`, `_yumusatma`
notlarında duruyor; bugünkü değer değiller. Akıntılar 7 Aralık'ta 24 saatlik güne uyarlandı (aşağıda).

| ne | değer (15 saatlik dönem) | neden |
|---|---|---|
| gün uzunluğu | 15 saat (şimdi 23,934) | işaretli platoda bozkır isteniyordu; 24 saatlik günde orası %0 bozkırdı. Hızlı dönüş Hadley hücresini daraltır, iç kesimlere nem taşınımını zayıflatır |
| eksen eğikliği | 28° (şimdi 23,44°) | soğutmanın tundra bedelini ödüyor (yazları ısıtır) |
| deniz seviyesi ort. sıcaklık | 14 °C (şimdi 13 °C girdi) | savan payını %19'dan ~%9'a indirmek için. Fark akıntı ve denizellikten, 24 Eylül'den beri aynı; tutarlılık kontrolü ±3 °C ile geçer |
| kara kuşağı | 60°K .. −7°K (şimdi 65°K .. 2°G) | 40-70°K'de dünya çok sertti; tek işleyen kol karayı güneye taşımaktı |
| en yüksek nokta | 5500 m (tuvalde; Mor'un 16k'daki 6,4 km'lik tek doruğu ~10 km'lik hücrede yumuşuyor) | sahibin son Merak haritası (29 Kasım); önce 7000, 5490 |
| yükseklik eğrisi | doğrusal [0,0]-[1,5500] | sahibin haritası metreyi gri değerde doğrudan taşır (23 Kasım'dan beri; önceki çapalı PCHIP eğri geçersiz). Kıta **bilerek** Dünya'dan yüksek. Ayrıntı `_elev_curve` |
| kara payı | %6.7 (alan; şimdi %6,3) | hücre sayarak ~%5 — ikisi aynı şey değil (§7.1) |

### 6.1 Arazi ve bozkır (29 Kasım'da ölçüldü)

- **Kaynak:** arazi sahibin Merak ana haritası (`worldinfo/dunyam_ana_16k.png`, 16000 × 7719, 16 bit); atlas tuvali sahibin
  paketinden gelir, kayıt `tektonik/kaynak/kayit.json` (kara IoU 0.994). Merak görüntüsündeki enlem çizgileri atlasın çerçevesi
  DEĞİL: atlasta kıta 60°K..7°G; hikâyedeki yer adları (`tektonik/HIKAYE.md`) bu çerçevede.
- **Bozkır = Tuzak Çanağı.** Ölçüt sahibin çizdiği poligon: `deney/bozkir_hedef.json` (31-49°K, −8..35°D, 4.3 milyon km²;
  `deney/tara.py` ve `ciz.py` onu kullanır). Eski 37-49°K kutusu geçersiz. Çanak Kır Çekirdeği'nin üstünde, 30 MYÖ'de
  kıvrılmadan ~1 km kalkmış sert blok; batıda Kaynak Sırası, kuzeyde Çanak Sıraları, kuzeydoğuda Uzak Sıra, güneyde Mor.
  Taban iki katlı ve çok düz: batıda 550-750 m'lik kapalı çukur (~680 bin km², 170 m derin), doğuda 950-1000 m'lik masa;
  eğim medyanı 0.04°. Benzerleri Ordos, Colorado, Kalahari tipi kraton blokları.
- **Kaynak eşiği** (çanaktan iç denize en alçak geçit): 987 m, 36.2°K 0.3°D (model 0.25°'de 1004 m). Yöntem: tohum çanak
  tabanı 41.7°K 4.8°D, tam tuval, griden metreye doğrusal, 8 komşulu en-alçak-tepeli yol (öncelikli taşma); sahibin ölçümüyle
  birkaç metre içinde. Tohumu poligonun bütün alçak hücrelerinden almak YANLIŞ: poligonun güneybatı ucu geçidin deniz tarafına
  taşıyor (bir kez 550 m diye yanlış rapor edildi).
- **İklim etkisi:** eşik bozkırı değiştirmiyor (875 → 987 m'de poligon BS %41.3 → %41.3); bozkırı rüzgâr düzeni ve denizden
  uzaklık belirler. Kıyı alçaltması (29 Kasım) poligonda BS'yi ~2.5 puan düşürdü, Merak'taki bozkır ve Köprü düzenlemesi
  ~0.8 artırdı. Gerçek bozkırlar da çoğunlukla BSk değil: Avrasya bozkır ekobölgelerinin %25'i, Orta Anadolu bozkırının %68'i
  BSk (Beck 1991-2020 × RESOLVE 2017); tamamen BSk bir çanak hedeflemek gerçekçi değil.
- **Bölgeye özel kural YOK (sahibi, 30 Kasım):** "o bölgeye özel bir şey uydurduysan olmaz… bir şey oluyorsa dünyanın genelinde bir kural
  olmalı. Yoksa istediğim şeyi istediğim yere koymayı ben de biliyorum." Bir poligonda parametre değiştirmek (deney/tara.py `bolge`,
  `bolge_recycle`) ya da araziyi elle sırt eklemek ölçüt değildir; iklim yalnız gezegen çapında geçerli kurallarla değiştirilir.
- **Ölçüt (sahibi, 30 Kasım): "tamamen bozkır olmasına gerek yok, bozkır kültürü ağırlıklı olsun yeter".** Köppen BSk payı değil,
  poligonda açık otlak ve sürü hayvancılığının ağırlığı: bitki katmanında "Bozkır (serin otlak)", hayvan katmanında "Bozkır sürüleri"
  payı. Moğolistan Platosu da yalnız ~%34 BSk (%38 BWk, gerisi Dw). Ölçüldü: yayındaki iklimde poligonda bozkır biyomu %63,
  bozkır sürüleri %59; Dünya parametreleriyle (`deney-dunya`) %19 / %18, yerine serin karışık orman %59.
  6 Aralık kış girdabı (k 16) öncesi ve sonrası, ince ızgarada poligonda bozkır biyomu %42,9 → %13,4 (`DURUM.md`).
  8 Aralık (muson 0,4, kış fırtınası kapalı, `_col_kusagi`): bozkır biyomu %44, bozkır sürüleri %37; sahibi: "çanağın yeteri
  kadarı şu an bozkır bitki örtüsünde gösteriyor zaten". Bozkır isteği karşılandı.

Akıntılar (7 Aralık, sahibi: "akıntıları düzeltelim"): 24 saatlik günde okyanus üstü rüzgâr 27°K ve 62°K'de
dönüyor (ölçüldü), Dünya'daki gibi **iki jir**: subtropik jir ~10-45°K (kıtanın doğu kıyısı sıcak, batı kıyısı soğuk;
sahibin −5 °C'lik batı kıyısı Akdeniz'i korundu) ve kutup altı jir 45-62°K (doğu kıyısı soğuk, batı kıyısı sıcak).
15 saatlik dönemin üç jiri (kuşak sınırları 17/37/57°K) git geçmişinde. Gün uzunluğu değişirse kuşaklar yeniden
ölçülmeli. Ayrıntı `dunyam.currents.json` → `_neden_boyle`, `_hizalama_notu`.

---

## 7. Tuzaklar

### 7.1 Sınıf payları hücre sayısıdır, alan değil

Equirectangular gridde hücre alanı cos(enlem) ile küçülür; hücre saymak
yüksek enlemleri şişirir. Beck'in gözlem rasterinde ölçüldü: E sınıfı hücre
sayarak %30.0, alan ağırlıklı %11.6 (yayınlanan değer %12.8). Fark 37.5
puanken alan ağırlıklı fark 8.6 puana düşüyor.

**Kullanıcıya gösterilen her oran alan ağırlıklı olmalı.** `uret.py`'nin
künye ve özet fonksiyonları öyle. Bu bir kez atlanmıştı ve atlas kara
yağışını 1375 gösteriyordu; doğrusu 1492 idi.

### 7.2 Engellenme çözünürlüğe bağlı ve kaba tarama yanıltır

Akış engellenmesi **ilerletme adımı başına** (25 km) kazanılan yüksekliğe
bakar. Arazi ince gridde daha pürüzlüdür: ölçüldü, 25 km'lik adımda ortalama
tırmanış 0.5 derecede 152 m, 0.26 derecede **189 m**; eşiği aşan hücre payı
%14 → %20. Yani aynı `blocking_dz_m` ince çözünürlükte daha sert engeller.
0.5 derecelik bir tarama 1800 m demişti; 0.26'da o ayar hiçbir şeyi
düzeltmedi (kama payı %4.4 yerine %25).

**Engellenme ayarını koşacağın çözünürlükte seç.**

### 7.3 `uretim` damgası dosyayı her koşuda değiştirir

`data/atlas.json` bir zaman damgası taşır. `git diff` ile "değişti mi" diye
bakmak bu yüzden her zaman "evet" der ve 2 MB'lık boş commit'ler birikir.
İçerik özeti olan **`surum`** alanı karşılaştırılır. Workflow öyle yapıyor.

İki bağımsız üretici aynı sonucu veriyor: masaüstündeki `_atlas.py`
(viewer.json'dan) ve buradaki `uret.py` (kendi koşusundan) aynı içerik özetini
üretti, yalnız zaman damgası farklıydı.

### 7.4 Palet iki yerde duruyor

`app.js` içindeki `KPAL` (renkler) ve `KREF` (Dünya karşılıkları) blokları
masaüstü şablonuyla birebir aynı olmalıydı; asıl projedeki `_atlas.py` ikisini
karşılaştırır ve farklıysa durur. İki kopyanın sessizce ayrışması bu projede
zaten bir kez gerçek bir hataya yol açtı.

Eylül 2026'da koyu arayüz için `KPAL` düşük doygunluklu bir palete çevrilmişti.
**2 Aralık'ta (deney-dunya-k5, sahibi: "bizim renkleri bunun ile aynı yap")
`KPAL` yeniden Beck vd.'nin yayımladığı palete döndü**; `uret.py` `LEG` ve deney
panelleriyle aynı, gerçek Dünya haritalarıyla birebir karşılaştırılabilir.
`GRUP_RENK` de bu paletten (Am, BSk, Cfb, Dfb, ET). `KREF` 2 Aralık'tan beri Türkiye'de olan sınıflarda önce Türkiye örneği verir (Beck 1 km haritasından şehir çevresinde ölçüldü; sahibi: "Great Basin yerine doğu Anadolu de").

### 7.5 Kurulu PWA kurulduğu adrese bağlıdır

Geçici Cloudflare tünelleri her açılışta yeni adres verir. Telefondaki
uygulama hangi adresten kurulduysa ona bağlıdır — tarayıcılar her adresi ayrı
bir site sayar. Dünkü tünelden kurulan uygulama bugünkü tünelden habersizdir:
ölü adrese gider, 4 saniye sonra önbelleğe düşer ve **eski veriyi** gösterir.
Hata değil, tasarım. Kendini güncelleyebilmesi sabit bir adres ister.

**Eylül 2026: sabit adres Cloudflare ile KURULDU** (Workers, yalnız statik
dosya; `wrangler.jsonc`). Cloudflare private repoyu okur, her push'ta
`sh yayinla.sh` koşar ve `npx wrangler deploy` `site/`'yi yayınlar; diğer
dalların ayrı önizleme adresi olur. **Üretim dalı Cloudflare ayarıdır** (Settings → Build → Branch control): 26 Eylül'de `main` değildi ve `main` push'ları yalnız önizleme olarak derleniyordu; GitHub'daki "Workers Builds" onayı yine yeşildi. Telefona gelmeyen bir değişiklikte önce Cloudflare → Deployments'a bak. Önünde Cloudflare Access durur (yalnız
sahibin e-postası). Access'in çerezi manifest isteğine gitsin diye
`index.html`'de manifest bağlantısı `crossorigin="use-credentials"` taşır;
kaldırılırsa telefona kurulum sessizce bozulur. Access oturumu dolunca `sw.js`
sayfa isteğindeki yönlendirmeyi tarayıcıya bırakır (giriş sayfası açılır);
önbellekten eski sayfayı verseydi uygulama sessizce eski veride kalırdı.
İnternet yoksa önbellekten açılır. Tünel ve Termux yolu yedek
olarak duruyor.

### 7.6 Kopyalar ayrışabilir

`motor/` ve `dunya/` asıl projedeki dosyaların kopyasıdır. Kopyalama **tek
yönlüdür** (proje → repo, `_repo_senkron.py --yaz`) ve asıl projedeki
`_denetim.py` her koşuda farkı kontrol eder. Buradan da bakılabilir:

```bash
python _senkron_kontrol.py /asil/projenin/yolu
```

Bu repoda `motor/` ya da `dunya/` içinde değişiklik yaparsan asıl proje geride
kalır. Küçük bir düzeltme için sorun değil; kalıcı bir değişiklikse asıl
projeye de taşı.

**Şu an böyle bir ayrışma VAR** (motor tarafı): `motor/moisture.py` fırtına
yolu terimi (`storm_c`) ve karşıtlığın ay içi dağılımı (`storm_contrast_sigma_k`), `motor/grid.py` bölünmeyen kaynağı yeniden örnekleme
ve dikişte su kütlesi birleştirme, `motor/sanity.py` donmuş okyanus oranı ve
alan ağırlıklı kara yağışı / sınıf payı, `motor/maritime.py` hafif deniz buzu
(`sea_ice_air`), `motor/moisture.py` nem korunumu (`conserve_moisture`) ve ayların paralel
çözümü (`run`, sonucu değiştirmez) ve ay süresinin gezegen yılından alınması (`_saniye_ay`, Dünyam'da etkisiz), `motor/circulation.py` `belt_shift_decay` (kapalı) ve `motor/temperature.py` akıntı uzaklığında gezegen yarıçapı (111.32/110.57 sabiti kalktı) yalnız bu repoda. Asıl projeye
taşınmalı.

**Arazi tarafında da ayrışma VAR:** `dunya/dunyam_heightmap.png` (kara pikselleri
sahibin kendi PNG'sinden, kayıtla aktarıldı) ve `elev_curve` (sahibin çapaları)
yalnız bu repoda; 24 Eylül'de açılan kanal ve üç kıyı girintisi de
(`_heightmap_kaynak`), kontursuz editör görseli `kabartma_kaynak.jpg` ve
`heightmap.kabartma` kaydı da. Asıl projede `_repo_senkron.py --yaz`
koşulursa hepsini eski hâline döndürür; `_egri_kur.py --yaz` koşulursa eğriyi yeniden Dünya
hipsometrisine zorlar. Önce bu iki dosyayı asıl projeye taşı. Ayrıntı
`dunyam.json` → `_heightmap_kaynak`, `_elev_curve`.

### 7.7 Bulut makinesinde uygulama performansı yanıltır

Playwright'ın Chromium'u burada GPU'yu yazılımla taklit ediyor (SwiftShader).
Büyük bir SVG ya da tuval katmanını birleştirmek bu yüzden telefondakinden
çok pahalı görünür: Dolaşım'da sürükleme Iklim'in ~5 katı sürdü, ama JS
profili neredeyse boştu. Ölçerken ayır: JS maliyeti için CPU'yu 4 kat
yavaşlat (`Emulation.setCPUThrottlingRate`, orta sınıf telefon yaklaşığı) ve
CDP profilini oku; çizim maliyetini telefonda gözle doğrula. Açılış ölçümü
(25 Eylül, CPU ×4): `veriHazirla` 239 ms, toplam açılış ~2.3 s.

Aynı ortamda **çevrimdışı taklidi (`context.setOffline`) yeniden başlayan
service worker'a uygulanmıyor**: sayfa yeniden yüklenince SW sunucuya ulaşır.
Çevrimdışını sınarken sunucuyu da kapat; testte öyle (`uygulama_test.js`).

---

## 8. Motorun bilinen sınırları

Bunlar kurgusal dünyada da geçerli; bir sonucu "hata" diye kovalamadan önce
buraya bak.

- **Yağış zayıf katman.** Uzamsal korelasyon Dünya doğrulamasında 0.47.
  Yağışın yeri (hangi hücrenin ıslak olduğu) rüzgâr alanı ve nem taşınımıyla
  belirlenir; bir katsayıyla düzeltilemez.
- **Yağış zaman ekseninde iki kat fazla mevsimsel.** Şema `p ~ W^a · conv^b`
  olduğu için ulaşılabilecek en iyi mevsimsel oran çarpanların kendi
  oranlarının çarpımıdır. Yakınsama çekilince modelde devreye girecek başka
  bir mekanizma yok, o yüzden mevsim dışı yağış sıfıra çöküyor.
- **Gezici siklon / jet akımı yok — yalnız bir yaklaşığı var.** `storm_c`
  (motor/moisture.py) siklonları tek tek çözmez: kara-okyanus sıcaklık
  karşıtlığından bir kış yağışı kuşağı kurar ve okyanus havasını termal
  rüzgârdan türetilen üst seviye akışla, sırtlarda engellenerek taşır. Kıyı
  ve iç deniz çevresinin kışını ıslatır; kıta içini pek ıslatamaz (40-50°K
  kış ayı ~19 mm, Moskova 55). Varsayılan 0 = kapalı. Terim olmadan Akdeniz'in
  kış yağışı yalnız basınç kuşaklarının salınımından gelir ve kuşak lekeler
  hâlinde kalır. Ayrıntı ve elenen dört kol: `_firtina`.
  Karşıtlık aylık ortalamaya değil ay içi dağılıma uygulanır
  (`storm_contrast_sigma_k`, Dünyam'da 10 K, motor 0): ilkbaharda ortalama
  sıfıra inince terim tamamen sönüyordu ve 36°K kuzeyinde en kurak ay Mart
  çıkıyordu. Yalnız geçiş aylarına yağış ekler. Kıta içine yine ulaşmaz:
  orada darboğaz sırtlardaki engellenme.
  **6 Aralık'tan beri Dünyam'da ikinci bir yaklaşık açık:** girdap nem karışımı deniz seviyesine
  indirilmiş sıcaklığın kuzey-güney eğimiyle büyür (`eddy_baro_k` 16, Stone 1972), mevsimi atmosfer
  üstü ışınımın eğiminden alır (`eddy_baro_mevsim`) ve sırtlarda kısılır (`eddy_engel_m`,
  `eddy_engel_serbest_m`). Etkin difüzivite ~4e6 m²/s (fiziksel ~1e6): eksik siklonları büyütülmüş
  difüzyonla telafi eder. Gerçek Dünya sınaması `gorunum-arastirma` dalında (`dogrulama/`), kıta içi kış
  yağışı (kıyıdan 700-1200 km) gözlenenin %10'undan %71'ine; yıllık yağışın uzamsal korelasyonu
  0,29 → 0,24. Ayrıntı `_kis_girdabi`.
  **7 Aralık `deney-ruzgar` (main'e birleşti):** rüzgâr ve nem bütçesi gerçek Dünya'da birlikte yeniden ayarlandı:
  `c_eddy` 2 → 1,25 (orta enlem yüzey rüzgârı fazla güçlüydü, Temmuz kara 90. yüzdelik 17,5 m/s), `cloud_fall_tau_s`
  2000 → 0 (uç yağışın kaynağı), `convective_c` 1,0, `land_recycle` 0,6, `rh_ocean` 0,85, `storm_c` 60, muson 0,8,
  `eddy_baro_k` 6. Gerçek Dünya 1°: Köppen ana 0,585 → 0,599, yağışın yeri r 0,36 → 0,55, mevsimsellik 0,074 → 0,104;
  0,25°'de en yağışlı hücre 4.546 mm (gözlem 7.202). Ayrıntı `_ruzgar_ayari`.
- **Yağış hâlâ çok mevsimsel.** Kara min/max ay oranı 0.076 (Dünya gözlemi
  0.249); ılıman kuşakta Cf azınlık, Cw baskın. Yaz tepesini indirmek
  (`convective_c`, muson) karanın %13-16'sının sınıfını değiştirip bozkır
  üretiyor, o yüzden seçilmedi. Ölçmek için `mevsim_olc.py`. Önemli bir
  kaynak kuşak salınımı (aşağıda): 1 derecede `k_itcz` 0.2 ile oran 0.138,
  ama Akdeniz bandında Cs %47 → %7 ve B %9 → %22 (26 Eylül).
- **Basınç kuşakları ITCZ ile katı kayar.** `circulation._belt_nodes` bütün
  kuşakları (kutup yüksekleri dahil) ITCZ kadar kaydırır. Dünyam'da kuşak
  aralığı φ_H 18.8° (15 saatlik gün), ITCZ salınımı `k_itcz` 0.6 × 28° =
  ±16.8°: her enlem yılda neredeyse bir kuşak ileri geri geçer, okyanusun
  %77'sinde yüzey rüzgârı yılda 3-4 kez yön değiştirir (0.2 ile %0.1;
  26 Eylül ölçümü, `gece_resim/zonal_ruzgar.png`). Akdeniz kuşağı bu
  salınımdan gelir. Yıllık ortalama rüzgâr vektörü bu yüzden zayıftır;
  uygulama yıllık hız için aylık hızların ortalamasını kullanır.
  Deneme düğmesi `belt_shift_decay` (motor 0 = katı kayma, bit bit eski;
  Dünyam'da kapalı): 0.25'te dönüş %20 ama karanın %38'i sınıf değiştirir
  (`gece_resim/kusak_kaymasi.png`).
- **60-70° kuşağında mevsim genliği yetersiz** (en soğuk ay fazla ılık).
  `transport_seasonal_lat_deg` bunu düzeltir ama 70° üstünde aşırı büyütür;
  karası 70°'nin altında biten bir dünyada açmaya değer, büyük kutup kıtası
  varsa kapalı bırak. Varsayılan 0 = kapalı.
- **Deniz buzu yalnız hafif sürümde var.** Okyanus sıcaklığı donma noktasında
  kelepçelenir (okyanus-ayların ~%15'i; eşik %35). `sea_ice_air` (Dünyam'da
  1, motor varsayılanı 0) donmuş denizin kıyıya buz üstü havası taşımasını
  sağlar: kuzey kıyı şeridinin kışı soğur (en çok −18.6 °C), sınıflar
  neredeyse değişmez. Buz-albedo ve buharlaşma kesintisi **bilerek yok**
  (kendini besleyen döngü, Dünya doğrulaması). Ayrıntı: `_deniz_buzu`.
- **`gravity_ms2` hiçbir şey tarafından okunmuyor.** Bilerek: ait olduğu üç
  yer de Dünya'ya uydurulmuş sabitler taşıyor. `test_gravity_is_inert` yarım
  bağlamayı engelliyor.
- **Su bütçesi Dünya'nınkinin iki katıydı; Dünyam'da yarı yolda düzeltildi.**
  Yakınsama, girdap ve fırtına yağışı nemden düşülmüyordu (yağışın ~%30'u
  yoktan). `conserve_moisture` (motor 0, Dünyam 1) bunu düşer. Tek başına
  açmak dünyayı kurutur (B %6 → %43): nem karaya ulaşmıyordu. O yüzden
  birlikte `land_recycle` 0.65 ve `eddy_blend` 0.02. Sabit `evap_max`
  tavanı YANLIŞ: ortalama akışı her yerde üst sınır yapıyor, kuru havanın
  iç denizlerde nemlenmesini kesiyor. Küresel yağış hâlâ ~1540 mm (Dünya
  ~1015); kalan fazla `rh_ocean`'dan. Dünya doğrulamasında korunum açık
  denenmedi. Ayrıntı `_su_butcesi`.

---

## 9. Arazi değişince ne yapılır

Dünyanın sahibi araziyi MerakMapMaker'da düzenleyip yeni bir `.glb` verdiğinde
asıl projede şu zincir koşar:

1. `python _mk_heightmap.py` — `worldinfo/` içindeki **en yeni** arazi
   dosyasından (`.glb` varsa o, yoksa 16 bit PNG) gezegen tuvalini üretir ve
   `data/work/` altına yazar. Kıta, `KARA_MERKEZ_LON` ile boylamda sabitlenir
   — yoksa her yeni arazi sürümünde birkaç derece kayar ve akıntılar,
   işaretli bölge, notlardaki bütün boylamlar sessizce yanlış olur. Betik
   `file` / `sea_level_value` / `max_depth_m` alanlarını **kendi** yazar;
   bunlar elle taşınmaz.
2. **ŞU AN KOŞMA** (§6, §7.6): `elev_curve` artık sahibin çapalarıyla kurulu
   ve bu betik onu siler. Aşağıdaki yöntem eski yoldur, çapalar asıl projeye
   taşınmadan kullanılmaz.
   `python _egri_kur.py --yaz` — `elev_curve`'ü kurar. Yöntem: karanın alan
   ağırlıklı gri ton dağılımı, ETOPO'dan **ölçülmüş** gerçek Dünya buzsuz kara
   hipsometrisine nicelik eşlemesiyle oturtulur (`f = Q(F(v))`). Çizimin kendi
   biçimi korunur, yalnız ölçek gerçeğe oturur. Bölge kutusu yoktur ve elle
   taşınacak çapa yoktur.
3. `python _akinti_kur.py` — **yalnız kıyı değiştiyse**; akıntı yollarını
   gerçek kıyı çizgisinden yeniden türetir.
3b. **Kabartma görseli:** editörden aynı çerçevede yeni bir renkli görsel al
   (**konturlar kapalı**; konturlu görselde tırtık gölgeye geçer) ve
   bu repoda `python kabartma_kaydet.py <görsel>` koş. Görsel yenilenmezse
   uygulamadaki gölge eski dağları gösterir; `uret.py` görselin karaya
   oturmasını her koşuda ölçer ve %95'in altındaysa uyarır.
4. 0.26 derecelik koşu, `export_viewer.py --res 0.26`, `_atlas.py`,
   `_denetim.py`, `node _atlas_test.js`, `_repo_senkron.py --yaz`.
   **DİKKAT:** `_atlas.py` mobil `data/atlas.json`'u eski biçimde yazar (aylık
   veri ve dokular yok) ve yeni uygulama açılmaz. Mobil veri yalnız bu
   repodaki `uret.py`'den üretilir.
5. Bu repoda commit + push; workflow veriyi yeniden üretir.

**Sıra kuralı (sert):** eğri düzelmeden nem düğmesi (`convective_c`,
`rh_ocean`, `blocking_*`) ayarlanmaz. Bayat bir eşlemeyle ayarlanan düğme,
eğri düzelince yanlış kalır ve yanlışlığı *arazi kusuru gibi* görünür — bu bir
kez oldu, aynı çizim `convective_c`'ye göre kurak payını %42 ya da %8
veriyordu ve arada geçen sürede arazi suçlandı. Ayrıntı: `docs/08` 4.5.

Kaynak tercihen `.glb`'dir: orada z gerçek yüksekliktir. Sahibinin PNG çıktısı
da **desteklenir ve kullanıldı** — kıyı sahanlığı eğimleri vardır, ama derin
okyanus tabanı düz tek bir değerdir. Modelde neredeyse etkisiz (hava akışı
okyanus üzerinde deniz seviyesine kelepçelenir).
