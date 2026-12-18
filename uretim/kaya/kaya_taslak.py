"""Kaya illeri TASLAĞI (6 Aralık; 4. sürüm 8 Aralık: tektonik çizgiler, kıyı şeritleri, debiyle alüvyon, doğrultulu şeritler): tektonik hikâyedeki yer ve olaylar, etiketli
haritadaki konumlarla. 8 Aralık'tan beri uygulamada (Yeryüzü > Kaya): data/kaya.png, kaya_veri.png, kaya.json.

Yöntem (ızgara ~0,066°, ince yüksekliğin ikiye küçültülmüşü):
- DAĞ illeri gerçek yükseklikten: yerel yükseklik farkı ve yükseklikle "dağlık" maskesi;
  her dağlık piksel en yakın sıradağ çizgisine (250 km içinde, aynı levhada) gider.
- ŞERİT illeri (volkan yayı, yarık omzu) çizgi boyunca sabit genişlikte.
- ALAN illeri tohumlardan araziye göre yayılır: en ucuz yol uzaklığı (Dijkstra), adım
  maliyeti eğimle ve dağlık pikselde artar, bir de düşük frekanslı gürültüyle oynar (jeolojik
  sınırlar düz çizgi değildir; gürültü sabit tohumlu, bütün kıtada aynı kural). Sınırlar böylece
  sırtlara ve vadilere oturur. Her il yalnız kendi levhasında (uretim/tektonik/levha_kimlik.png).
- GENÇ ALÜVYON (yüzey çökeli) üste: 1-2. kademe nehirlerin düz koridorları ve deltalar
  (data/su.json).
Konumlar etiketli haritanın 2000 piksel genişlikteki görüntüsünden: boylam = (x - 1017) / 22.8,
enlem = (1367 - y) / 22.8, artı k5 kaydırması.

Çıktı: uretim/kaya/gorsel/kaya_taslak.png, uretim/kaya/kaya_veri.npz (toprak kalınlığı okur), data/kaya.png, data/kaya_veri.png, data/kaya.json
"""
import os, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "ortak")); from sade import ton as _ton  # noqa: E401,E402
KOK = _Y.KOK
R_KM = 6371.0


K5 = 57 * 180 / 2048      # etiketli harita ve hikâye tablosu k5 kaydırmasından önceki çerçevede (kara 60°K..7°G);
                          # atlas tuvali 57 satır (~5,0°) kuzeyde (DURUM.md, "Ana arazi 5")


def P(x, y):
    return ((1367 - y) / 22.8 + K5, (x - 1017) / 22.8)   # (atlas enlemi, boylam)


# Kaya grupları (GLiM sınıflarına yakın). Ad standardı (8 Aralık, sahibi: "bazılarında taş ismi, bazılarında kuşak, yay
# yazmışsın; bir standart belirle"): ad YALNIZ kaya adıdır (litoloji, GLiM'in yaptığı gibi; Hartmann ve Moosdorf 2012);
# oluştuğu ortam (kalkan, kuşak, yay, yarık) ikinci alanda. Ortamı il adı zaten taşır (Doğu Yay Dağları, Köz kıvrım kuşağı).
#           ad (kaya)                         ortam                                              renk          GLiM
GRUP = {
    "kalkan":   ("Gnays ve granit",              "kalkan: 2,5 milyar yıldan yaşlı kıta çekirdeği",  (233, 160, 178)),  # mt + pa
    "kok":      ("Şist ve gnays",                "aşınmış eski dağ kökü",                            (190, 100, 140)),  # mt
    "granit":   ("Granit",                       "derinde soğumuş magma kütlesi (pluton)",          (224, 80, 80)),    # pa
    "eskikiv":  ("Kuvarsit ve şist",             "eski kıvrım kuşağı",                              (150, 120, 190)),  # mt
    "kivrim":   ("Fliş",                         "genç kıvrım kuşağı",                              (120, 160, 215)),  # sm
    "karbonat": ("Kireçtaşı",                    "sığ deniz platformu; dağda kıvrımlı",             (90, 200, 220)),   # sc
    "mermer":   ("Mermer",                       "dağ oluşumunda gömülüp ısınmış kireçtaşı",        (240, 236, 250)),  # mt (GLiM ayırmaz)
    "ortu":     ("Kumtaşı ve şeyl",              "eski temelin üstünde yatay örtü",                 (215, 195, 130)),  # ss, sm
    "molas":    ("Çakıltaşı ve kumtaşı",         "dağ önündeki çöküntü havzası (molas)",            (240, 220, 100)),  # ss
    "tuz":      ("Kızıl kumtaşı ve kaya tuzu",   "kurak kapalı havza",                              (215, 120, 80)),   # ev + ss
    "bazalt":   ("Bazalt",                       "taşkın bazaltı basamakları",                      (110, 80, 120)),   # vb
    "yay":      ("Andezit ve tüf",               "volkan yayı",                                     (235, 140, 50)),   # vi + py
    "yarik":    ("Bazalt ve çakıltaşı",          "kıta yarığı",                                     (150, 70, 60)),    # vb + ss
    "yesiltas": ("Yeşil şist",                   "yeşil taş kuşağı: çok eski volkanik ve tortul",   (95, 160, 105)),   # mt
    "ofiyolit": ("Serpantinit ve peridotit",     "ofiyolit: karaya bindirmiş okyanus tabanı",       (40, 105, 80)),    # pu
    "aluvyon":  ("Çakıl, kum ve kil",            "gevşek çökel: ova, havza tabanı, delta, çöl kumu", (200, 214, 222)),  # su
}
GRUP = {k: v[:-1] + (_ton(v[-1]),) for k, v in GRUP.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 10 Aralık, KATMAN_TASARIMI 5. aşama (sahibi görselle: "Jeoloji geleneği"): jeoloji haritalarının renk geleneği; granit ve
# gnays pembe-kırmızı, şist leylak, kireçtaşı mavi, kumtaşı sarı ve bej, volkanik turuncu ve kızıl kahve, ofiyolit yeşil,
# gevşek çökel açık sarı; geniş bazalt platosu çamurlaşmasın diye açık kızıl gri
GRUP_RENK = {'kalkan': (214, 150, 160), 'kok': (176, 128, 180), 'granit': (222, 96, 96), 'eskikiv': (150, 130, 196), 'kivrim': (168, 172, 120), 'karbonat': (96, 160, 214), 'mermer': (190, 206, 230), 'ortu': (222, 200, 128), 'molas': (236, 212, 96), 'tuz': (206, 128, 92), 'bazalt': (166, 128, 132), 'yay': (232, 140, 64), 'yarik': (160, 84, 70), 'yesiltas': (110, 170, 120), 'ofiyolit': (50, 120, 96), 'aluvyon': (238, 232, 186)}
GRUP = {k: v[:-1] + (GRUP_RENK[k],) for k, v in GRUP.items()}

# Uygulamadaki kart için: grubun kısa açıklaması ve Dünya'dan örneği
GRUP_BILGI = {
    "kalkan":   ("Bantlı metamorfik kaya (gnays) ve granit. Kıtanın en yaşlı çekirdeğinde, derin aşınmış düz yüzeyde açığa çıkar.", "Kanada Kalkanı, Baltık Kalkanı"),
    "kok":      ("Yapraklanmış metamorfik kaya (şist, gnays), yer yer granit. Eski bir dağ kuşağının aşınmış kökünde.", "İskoç Dağlıkları, Apalaşlar'ın Piedmont'u"),
    "granit":   ("İri kristalli, açık renkli derinlik kayası. Derinde soğuyan magma aşınmayla yüzeye çıkmış.", "Sierra Nevada, Bohemya Masifi"),
    "eskikiv":  ("Kuvarsit, şist, yer yer mermer. Yüz milyonlarca yıl önce kıvrılıp hafif metamorfizmaya uğramış tortullar.", "Ural Dağları, Apalaşlar"),
    "kivrim":   ("Kumtaşı ve şeylin ardalandığı tortul (fliş). Genç dağ kuşağında kıvrılmış ve bindirmiş.", "Alpler, Kafkaslar"),
    "karbonat": ("Kalsiyum karbonattan tortul kaya. Sığ denizde birikir; platformda yatay, dağda kıvrımlı; mağara ve karst verir.", "Toroslar, Dinar Alpleri"),
    "mermer":   ("Kireçtaşının ısı ve basınçla yeniden kristalleşmesiyle oluşan iri taneli karbonat kayası. Kireçtaşı birikip sonra bir dağ oluşumunda gömüldüğü yerde, dağın aşınmış çekirdeğinde açığa çıkar.", "Menderes Masifi, Carrara (Apuan Alpleri), Marmara Adası"),
    "ortu":     ("Kumtaşı ve şeyl, yer yer kireçtaşı. Eski temelin üstünde yatay katmanlar hâlinde.", "Rus Platformu, Büyük Ovalar"),
    "molas":    ("Çakıltaşı ve kumtaşı. Dağdan aşınan malzeme önündeki çöküntü havzasında birikir.", "Po Havzası, Ganj Ovası'nın tabanı"),
    "tuz":      ("Demir oksitle kızarmış kumtaşı ve kalın kaya tuzu katmanları. Kurak, kapalı havzalarda birikir.", "Permiyen Havzası (ABD), Zechstein tuzları"),
    "bazalt":   ("Koyu, ince taneli volkanik kaya. Kısa sürede dökülen dev akıntılar basamaklı yayla kurar.", "Dekkan Yaylası, Sibirya Tuzakları"),
    "yay":      ("Andezit (orta bileşimli volkanik kaya) ve volkan külünden tüf. Dalma-batma kuşağının volkanlarında.", "And Dağları, Japonya"),
    "yarik":    ("Bazalt akıntıları ve aralarında karasal çakıltaşı. Kıtanın yarıldığı çukurlarda.", "Doğu Afrika Yarığı, Kızıldeniz kıyısı"),
    "yesiltas": ("Klorit ve epidotla yeşillenmiş metamorfik kaya (eski bazalt ve tortul). Kalkanların içindeki çok eski kuşaklarda; altın ve maden yatakları.", "Abitibi (Kanada), Barberton (Güney Afrika)"),
    "ofiyolit": ("Serpantinit ve peridotit (manto kayası). Karaya bindirmiş eski okyanus tabanında; toprağı cılız.", "Troodos (Kıbrıs), Umman"),
    "aluvyon":  ("Pekişmemiş çakıl, kum ve kil: genç örtü, altında ilin ana kayası durur. Düz ovalarda, havza tabanlarında, deltalarda ve çöllerde birikir.", "Nil Deltası, Kalahari kumları, Batı Sibirya Ovası"),
}

# İllerin içindeki ikinci (ve üçüncü) kayalar: (grup, ilin payı, yerleşim)
#   pluton  : yuvarlak sokulumlar (20-80 km)
#   kusak   : ilin uzun ekseni boyunca uzanan şeritler
#   pencere : örtünün aşınıp altındaki kayanın göründüğü yerler (yerel yükseklik farkı büyük: vadi ve yar)
#   yuksek  : dayanıklı kaya dorukta (yüksek yerler)
#   cukur   : en alçak düzlükler (tuz tavası, çökük havza)
# Paylar seçim; gerekçe hikâyedeki olay (sağda).
IKINCI = {
    "Ak Kalkan": [("granit", 0.15, "pluton"), ("yesiltas", 0.10, "kusak")],          # 3000 MYÖ Yeşiltaş kuşakları
    "Boz Kalkan": [("granit", 0.15, "pluton"), ("yesiltas", 0.10, "kusak")],
    "Ak güney platformu": [("karbonat", 0.20, "pluton"), ("kok", 0.12, "pencere")],  # sığ deniz; 1850 MYÖ yay kabuğu altta
    "Orta yay kökü (1'in güney kenarı)": [("granit", 0.20, "pluton")],
    "Ata kenarı tortulları": [("karbonat", 0.35, "kusak"), ("granit", 0.08, "pluton")],  # 600 MYÖ kireçtaşı; 1750 Kaynak granitleri
    "Ulu Dağlar": [("granit", 0.25, "yuksek")],                                     # 1080 MYÖ granitleri doruklarda
    "Mavi Dağlar": [("granit", 0.20, "yuksek"), ("ofiyolit", 0.08, "kusak"), ("karbonat", 0.10, "kusak")],  # 420 MYÖ granitleri; 490 Ata ofiyoliti; 600 MYÖ Ata kenarı kireçtaşı dikişte (mermere döner, MERMER)
    "Kaynak Sırası": [("granit", 0.20, "pluton")],                                  # 1750 MYÖ sokulumlar
    "Çanak Sıraları": [("granit", 0.10, "pluton")],
    "Uzak Sıra": [("granit", 0.10, "pluton")],
    "Tuzak Çanağı": [("kalkan", 0.08, "pencere"), ("tuz", 0.06, "cukur")],          # Kır Çekirdeği vadilerde; batıdaki kapalı çukur
    "Kum Havzası": [("tuz", 0.10, "cukur")],
    "Şerit Yaylası": [("kivrim", 0.15, "yuksek"), ("yay", 0.12, "pluton")],          # 210 MYÖ Şerit dağları; 240 ve 170 MYÖ yaylar
    "Mor Sıradağları": [("karbonat", 0.25, "kusak"), ("granit", 0.08, "yuksek"), ("ofiyolit", 0.06, "kusak")],  # 155, 70 MYÖ
    "Kızıl kuzey platformu": [("karbonat", 0.20, "pluton"), ("kok", 0.10, "pencere")],
    "Kızıl kenar kuşağı (güney)": [("kalkan", 0.15, "pluton"), ("granit", 0.12, "pluton")],  # 2900 MYÖ Kızıl Kalkan
    "Kızıl Basamaklar": [("kalkan", 0.08, "pencere")],                               # bazaltın altında Kızıl Kalkan
    "Güney omzu": [("kok", 0.30, "pencere")],                                        # yarık omzunda temel kaya
    "Köprü Dağları": [("karbonat", 0.20, "kusak")],
    "Köz kıvrım kuşağı": [("granit", 0.12, "pluton"), ("ofiyolit", 0.05, "kusak")],   # 335 MYÖ Köz ofiyolitleri
    "Köz ön ülke havzası": [("karbonat", 0.15, "pluton")],
    "Köz Masifleri": [("eskikiv", 0.30, "pluton")],                                  # granitlerin arasında kıvrımlı kaya
    "Köz mikro kıtası (güney)": [("granit", 0.15, "pluton")],
    "Sarı Sıradağları": [("molas", 0.15, "cukur"), ("tuz", 0.05, "pluton")],          # Zagros gibi: senklinlerde molas, tuz domları
    "Ada (6)": [("granit", 0.10, "pluton")],
}

# Mermer kuralı (8 Aralık, sahibi: "Bizde mermer hiç yok gibi"). Gezegen çapında: kireçtaşı, kendisinden SONRA gelen bir dağ
# oluşumunda gömülüp ısınırsa mermere döner; mermerin yüzeye çıkması için dağın çekirdeğinin aşınması gerekir. Yani bir dağ ilinde
# kireçtaşı varsa ve dağ oluşumu MERMER_YAS milyon yıldan eskiyse: eski dağ kökü illerinde (grup "kok", derin aşınmış) bütün
# kireçtaşı, daha genç dağlarda ilin en yüksek (en çok aşınmış çekirdek) %35'lik kireçtaşı kesimi mermer. Gerçekte: Menderes ve
# Alplerin çekirdeğinde mermer, genç Zagros'ta kıvrımlı ama metamorfizmaya uğramamış kireçtaşı. Yaşlar hikâyeden (HIKAYE.md);
# kireçtaşı olmayan dağ ilinde mermer çıkmaz (Ulu, Kaynak, Çanak, Uzak: dağ oluşumundan önce kireçtaşı birikmemiş).
OROJEN_YAS = {"Ulu Dağlar": 1100, "Mavi Dağlar": 430, "Kaynak Sırası": 2000, "Çanak Sıraları": 30, "Uzak Sıra": 28,
              "Mor Sıradağları": 50, "Doğu Yay Dağları": 60, "Köprü Dağları": 95, "Sarı Sıradağları": 8, "Uzun Yarımada Sırtı": 6}
MERMER_YAS = 30
PLATFORM = tuple(float(x) for x in os.environ.get("PLATFORM", "150,40,300").split(","))   # (Gauss km, alçaklık m, yerel fark m)
MERMER_CEKIRDEK = 0.35

# (ad, tür, noktalar [çizgiler ya da tohumlar], grup, levhalar, kuşak: (çekirdek km, en geniş km, eşik m), hikâye)
ILLER = [
    ('Ulu Dağlar', "dag", [[(190, 120), (150, 250), (130, 400), (110, 550)]], 'kok', [1], 350,
     '1100 MYÖ çarpışma kuşağı, 1080 MYÖ Ulu granitleri doruklarda'),
    ('Ak Kalkan', "alan", [(310, 250), (450, 190), (560, 140), (300, 130)], 'kalkan', [1], None,
     '3400 MYÖ granit ve gnays çekirdeği; kıtanın en yaşlı kayaları'),
    ('Ak güney platformu', "alan", [(380, 470), (520, 420), (300, 560)], 'ortu', [1], None,
     '1850 MYÖ eklenen yay kabuğunun üstünde 900 MYÖ düzlükleri ve 640 MYÖ sonrası sığ deniz tortulları'),
    ("Orta yay kökü (1'in güney kenarı)", "alan", [(330, 680), (480, 660), (560, 600)], 'kok', [1], None,
     '380 MYÖ volkan yayı; 380 milyon yılda volkanlar aşındı, kökündeki granit ve yeşil taşlar kaldı'),
    ("Ata kenarı tortulları", "alan", [(620, 230), (640, 430), (600, 120), (830, 200), (830, 400), (900, 120), (820, 500)], "ortu", [1], None,
     "600 MYÖ Ata Okyanusu'nun iki edilgen kenarı: kireçtaşı ve kumtaşı; doğuda 1750 MYÖ Kaynak granit sokulumları"),
    ('Mavi Dağlar', "dag", [[(715, 90), (735, 250), (745, 400), (760, 500)]], 'kok', [1], 250,
     "430 MYÖ 1 ile 2'nin dikişi, 420 MYÖ Mavi granitleri, batı yamacında 490 MYÖ Ata ofiyoliti"),
    ('Kaynak Sırası', "dag", [[(870, 525), (920, 420), (990, 330), (1060, 220)]], 'kok', [1], 250,
     '2000 MYÖ Kaynak dikişi; 1750 MYÖ granit sokulumları; 30 MYÖ yeniden sıkışma; 12 MYÖ Kaynak eşiği'),
    ('Çanak Sıraları', "dag", [[(1060, 215), (1250, 140), (1430, 70)], [(1100, 240), (1300, 215), (1450, 230)]], 'kok', [1], 250,
     "Kır Çekirdeği'nin kenarındaki eski dikişler; 30 MYÖ yükselir"),
    ('Uzak Sıra', "dag", [[(1450, 230), (1600, 300), (1720, 390), (1790, 410)]], 'kok', [1], 250,
     '28 MYÖ eski dikişler boyunca yeniden yükselme'),
    ('Tuzak Çanağı', "alan", [(1250, 380), (1450, 400), (1150, 320), (1600, 420)], 'bazalt', [1], None,
     "252 MYÖ Kuzey Tuzakları: Kır Çekirdeği'nin üstünde basamaklı bazalt yaylası"),
    ('Kum Havzası', "alan", [(1520, 165), (1380, 175)], 'molas', [1], None,
     '28 MYÖ Uzak Sıra ile Çanak Sıraları arasında çöküntü havzası'),
    ('Boz Kalkan', "alan", [(1470, 55), (1650, 120), (1850, 230), (1880, 380), (1950, 150), (950, 100), (1150, 90), (870, 60)], 'kalkan', [1], None,
     "3100 MYÖ, 2'nin doğu yarısının çekirdeği; en geniş kalkan"),
    # Derin Göl Yarığı (8 Aralık varsayımdı; 18 Aralık sahibi görselle onayladı: "Bugünkü yer kalsın"): hikâye yalnız "2'nin içinde, kuzeydoğu güneybatı uzanan" diyor, yer vermiyor.
    # Adı derin gölden; 2'nin içindeki en derin göl (su.json, bugün 674 m, 57°K 29°D, Boz Kalkan) yarığın çukuru sayıldı,
    # eksen gölün ortasından KD-GB, ~700 km (Baykal gibi)
    ('Derin Göl Yarığı', "serit", [[(1576, 230), (1669, 179), (1763, 129)]], 'yarik', [1], 55,
     "30 MYÖ Mor çarpışmasının uzak etkisiyle açılan yarık; çukurunda Derin Göl"),
    ('Şerit Yaylası', "alan", [(1250, 500), (1450, 505), (1650, 520), (1850, 450)], 'tuz', [1], None,
     '210 MYÖ İnce Şerit eklenir; 205 MYÖ kapalı havzalarda kalın tuz; 240 ve 170 MYÖ yay volkanları'),
    ('Mor Sıradağları', "dag", ("tek", "mor_carpisma"), 'kivrim', [1, 2], 300,
     "50 MYÖ'den beri 3 ile 2'nin çarpışması; 155 MYÖ kireçtaşı platformları, güney yamaçta 70 MYÖ ofiyolitler"),
    ('Mor Ön Ovası', "alan", [(1200, 660), (1400, 690), (1650, 720), (1100, 640)], 'molas', [2], None,
     '42 MYÖ sıradağın yükü altında esneyen ön ova'),
    ('Kızıl kuzey platformu', "alan", [(1450, 790), (1330, 790), (1250, 760)], 'ortu', [2], None,
     '1800 MYÖ Kızıl kenar kuşağının üstünde yatay tortul örtü'),
    ('Kızıl kenar kuşağı (güney)', "alan", [(1380, 1200), (1420, 1350), (1330, 1120)], 'kok', [2], None,
     '1800 MYÖ Kızıl Kalkan çevresine eklenen kuşak; 15 MYÖ güney kubbesiyle kalkıp açığa çıkar'),
    ('Kızıl Basamaklar', "alan", [(1170, 910), (1230, 960)], 'bazalt', [2], None,
     '66 MYÖ sıcak nokta taşkın bazaltları; altında 2900 MYÖ Kızıl Kalkan'),
    # tektonik modelin Doğu Hendeği kuşağı karada (hendek paketle kıyının ~90 km açığında): il onun cephesini izler
    ('Doğu Yay Dağları', "dag", ("kusak", "dogu_hendegi"), 'yay', [2], 250,
     "60 MYÖ'den beri Doğu dalmasının volkan yayı"),
    ('Güney omzu', "kiyi", ("tek", ("gd_kanal", "gd_kanal_guney")), 'yarik', [2], (130, 220),
     '9 MYÖ kanala bakan dik basamak (Asir gibi)'),
    ('Köprü Dağları', "dag", [[(40, 780), (100, 795), (170, 820)]], 'kivrim', [1], 250,
     '130-55 MYÖ kara köprüsünde bindirmeler'),
    ('Batı Körfezi tuzları', "alan", [(250, 860), (330, 870)], 'tuz', [1], None,
     '125 MYÖ dar körfezde tuz'),
    ('Köz kıvrım kuşağı', "alan", [(200, 990), (300, 930), (150, 1120), (380, 900)], 'eskikiv', [1], None,
     "320 MYÖ Köz orojeni 4'ün tamamını kıvırır; 335 MYÖ ofiyolitler"),
    ('Köz ön ülke havzası', "alan", [(450, 1000), (470, 1150)], 'ortu', [1], None,
     '305 MYÖ kömür bataklıkları: kumtaşı, şeyl, kömür'),
    ('Köz Masifleri', "alan", [(300, 1250), (250, 1350), (350, 1300)], 'granit', [1], None,
     '300 MYÖ Köz granitleri'),
    ('Batı kıyısı (Batı yarığı)', "kiyi", [[(60, 940), (75, 1050), (90, 1150), (130, 1280), (170, 1380)]], 'yarik', [1], (90, 150),
     '195 MYÖ Batı yarığı bazaltları; 180 MYÖ kıyı havzalarında tuz ve organik çamur'),
    ('Köz mikro kıtası (güney)', "alan", [(420, 1420), (560, 1400), (330, 1450)], 'kok', [1], None,
     "345 MYÖ 4'ün güneyine eklenen kıta parçası; 7 bin yıl önce boğulmuş vadiler"),
    ('Sarı yayı', "serit", [[(610, 990), (585, 1120), (585, 1260)]], 'yay', [1], 45,
     "14 MYÖ 4'ün doğu kenarında volkanlar"),
    ('Sarı Sıradağları', "dag", ("tek", "sari_carpisma"), 'karbonat', [1, 3], 250,
     "8 MYÖ'den beri 5 ile 4'ün çarpışması; Zagros gibi"),
    ('Sarı Ön Havzası', "alan", [(830, 1200), (880, 1080), (930, 1300)], 'molas', [3], None,
     "Sarı Sıradağları'nın önündeki havza"),
    ('Ada (6)', "alan", [(730, 780), (800, 800), (690, 860)], 'eskikiv', [5], None,
     "18 MYÖ 4'ten kopan Köz kayaları; horst ve graben; 10 MYÖ güney açığında volkan adaları"),
    ('Uzun Yarımada Sırtı', "dag", [[(900, 1180), (1000, 1230), (1130, 1280)]], 'kivrim', [4], 250,
     "6 MYÖ 7'nin 5'e bastırmasıyla dar sırt"),
]


def main():
    B = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    hm = json.load(open(os.path.join(_Y.GIRDI, "dunyam.json"), encoding="utf-8"))["heightmap"]
    Image.MAX_IMAGE_PIXELS = None
    Y = np.array(Image.open(os.path.join(KOK, "data", "yukseklik.png"))).astype(np.float32)
    FH, FW = Y.shape
    la0, la1, lo0, lo1 = 66.0, -4.0, -48.0, 42.0
    r0 = int((B[3] - la0) / (B[3] - B[1]) * FH); r1 = int((B[3] - la1) / (B[3] - B[1]) * FH)
    c0 = int((lo0 - B[0]) / (B[2] - B[0]) * FW); c1 = int((lo1 - B[0]) / (B[2] - B[0]) * FW)
    r1 = r0 + (r1 - r0) // 2 * 2; c1 = c0 + (c1 - c0) // 2 * 2
    Yf = Y[r0:r1, c0:c1]
    # ince yükseklik karekök ölçekte 0..ust; ust'u kaba tuvalle eşle (kara medyanı)
    G = np.array(Image.open(os.path.join(_Y.GIRDI, "dunyam_heightmap.png"))).astype(np.float32)
    ny, nx = G.shape
    sl = float(hm["sea_level_value"])
    latf = B[3] - (np.arange(r0, r1) + 0.5) * (B[3] - B[1]) / FH
    lonf = B[0] + (np.arange(c0, c1) + 0.5) * (B[2] - B[0]) / FW
    gi = np.clip(((90 - latf) / 180 * ny).astype(int), 0, ny - 1)
    gj = np.clip(((lonf + 180) / 360 * nx).astype(int), 0, nx - 1)
    zg = (G[gi][:, gj] - sl) / (65535 - sl) * float(hm["max_elev_m"])
    karaf = np.array(Image.open(os.path.join(KOK, "data", "doku.png")))[r0:r1, c0:c1, 0] >= 128   # kara oranı (tuvalden)
    ust = np.median(zg[karaf & (zg > 300)] / (Yf[karaf & (zg > 300)] / 255) ** 2)
    zf = np.where(karaf, (Yf / 255) ** 2 * ust, 0)
    LVf = np.array(Image.open(os.path.join(_Y.U("tektonik"), "levha_kimlik.png")))[gi][:, gj]
    # çalışma ızgarası: 2x küçült
    h, w = zf.shape[0] // 2, zf.shape[1] // 2
    z = zf.reshape(h, 2, w, 2).mean((1, 3))
    kara = karaf.reshape(h, 2, w, 2).mean((1, 3)) >= 0.5
    LV = LVf[::2, ::2]
    lat = latf.reshape(h, 2).mean(1); lon = lonf.reshape(w, 2).mean(1)
    dlat = (latf[0] - latf[2]); dlon = (lonf[2] - lonf[0])
    dy = np.radians(dlat) * R_KM
    dxr = np.radians(dlon) * R_KM * np.cos(np.radians(lat))          # satır başına
    dx0 = float(np.radians(dlon) * R_KM * np.cos(np.radians(35)))

    def piks(la, lo):
        return int(round((la0 - la) / (la0 - la1) * h)), int(round((lo - lo0) / (lo1 - lo0) * w))

    # tektonik modelin çizgileri (data/tektonik.json, atlas çerçevesi; lon, lat × 100 fark kodlu)
    TK = json.load(open(os.path.join(KOK, "data", "tektonik.json"), encoding="utf-8"))
    def coz(kod):
        x = np.cumsum(kod[0::2]) / 100.0; y = np.cumsum(kod[1::2]) / 100.0
        return list(zip(y, x))
    def eksen(nokta):
        """İlin çizgileri (enlem, boylam): etiketli haritadan okunan pikseller ya da tektonik modelden ("tek", anahtar ya da
        anahtar listesi) sınır, ("kusak", anahtar) volkan kuşağının cephesi."""
        if isinstance(nokta, tuple) and nokta[0] == "tek":
            # 18 Aralık üçüncü tur: sınır paketin kalıcı "anahtar"ıyla aranır (ad sürümden sürüme değişti, Mor ve Sarı bu yüzden
            # bir kez sessizce kayboldu). Kendi adı olan ayrı kesim (ör. "Orta Doğu Dil güney açığı") anahtarsız yazılır, dahil değil.
            an = nokta[1] if isinstance(nokta[1], (list, tuple)) else (nokta[1],)
            c_ = [coz(b["p"]) for b in TK["sinirlar"] if b.get("anahtar") in an]
            assert c_, "data/tektonik.json'da anahtarı %s olan sınır yok" % (an,)
            return c_
        if isinstance(nokta, tuple) and nokta[0] == "kusak":
            c_ = [coz(k["on"]) for k in TK["kusaklar"] if k.get("anahtar") == nokta[1]]
            assert c_, "data/tektonik.json'da anahtarı '%s' olan volkan kuşağı yok" % nokta[1]
            return c_
        return [[P(*q) for q in c] for c in nokta]

    def cizgi_maske(cizgiler, ll=False):
        m = np.zeros((h, w), bool)
        for c in cizgiler:
            pts = [piks(*(p if ll else P(*p))) for p in c]
            if len(pts) == 1:
                i, j = pts[0]; m[np.clip(i, 0, h - 1), np.clip(j, 0, w - 1)] = True
            for (a, b), (c_, d) in zip(pts[:-1], pts[1:]):
                n = max(abs(c_ - a), abs(d - b)) + 1
                m[np.clip(np.round(np.linspace(a, c_, n)).astype(int), 0, h - 1),
                  np.clip(np.round(np.linspace(b, d, n)).astype(int), 0, w - 1)] = True
        return m

    # eğim (m/km) ve dağlık maske
    gy, gx = np.gradient(z, dy, axis=0), np.gradient(z, axis=1) / dxr[:, None]
    egim = np.hypot(gy, gx)
    fark = ndimage.maximum_filter(z, 7) - ndimage.minimum_filter(np.where(kara, z, 0), 7)
    def dag_maske(f_esik, z_esik):
        m = kara & (((fark > f_esik) & (z > z_esik)) | (z > 2000))
        m = ndimage.binary_closing(m, iterations=2) & kara
        et, n = ndimage.label(m)
        boy = ndimage.sum(m, et, np.arange(1, n + 1))
        m &= np.isin(et, np.nonzero(boy >= 25)[0] + 1)
        return ndimage.binary_dilation(m, iterations=1) & kara
    # eski, aşınmış sıradağlar alçak: eşikleri düşük (yerel fark m, yükseklik m)
    ESIK = {"Ulu Dağlar": (200, 150), "Mavi Dağlar": (300, 250), "Köprü Dağları": (400, 300),
            "Doğu Yay Dağları": (400, 300), "Uzun Yarımada Sırtı": (300, 200)}
    maske = {e: dag_maske(*e) for e in set(ESIK.values()) | {(700, 800)}}
    dag = np.zeros((h, w), bool)

    N = len(ILLER)
    sec = np.full((h, w), -1, int)
    izin = [np.isin(LV, il[4]) for il in ILLER]
    # dağ illeri
    Dd = np.full((N, h, w), np.inf, np.float32)
    for k, il in enumerate(ILLER):
        if il[1] == "dag":
            d = ndimage.distance_transform_edt(~cizgi_maske(eksen(il[2]), ll=True), sampling=(dy, dx0))
            mk = maske[ESIK.get(il[0], (700, 800))]
            Dd[k] = np.where(izin[k] & (d < il[5]) & mk, d, np.inf)
    en = Dd.min(0)
    al = np.isfinite(en)
    sec[al] = Dd.argmin(0)[al]
    dag |= al
    rng = np.random.default_rng(7)
    gur = sum(ndimage.gaussian_filter(rng.standard_normal((h, w)), s_) * s_ for s_ in (4, 10, 25))
    gur = (gur - gur.mean()) / gur.std()
    # şerit illeri: genişlik gürültüyle oynar (yarı genişliğin %40-160'ı)
    for k, il in enumerate(ILLER):
        if il[1] == "serit":
            d = ndimage.distance_transform_edt(~cizgi_maske(eksen(il[2]), ll=True), sampling=(dy, dx0))
            sec[kara & izin[k] & (d < il[5] * np.clip(1 + 0.6 * gur, 0.4, 1.6)) & (sec < 0)] = k
    # kıyı şeritleri (4. sürüm): yarık kenarı kıyıdan içeri W km, eksen çizgisinin R km yakınındaki kıyıda. Çizgi denizde
    # kaldığı için önceki şerit neredeyse görünmüyordu (Batı kıyısı %0,1)
    kiyi_km = ndimage.distance_transform_edt(kara, sampling=(dy, dx0))
    for k, il in enumerate(ILLER):
        if il[1] == "kiyi":
            W_, R_ = il[5]
            d = ndimage.distance_transform_edt(~cizgi_maske(eksen(il[2]), ll=True), sampling=(dy, dx0))
            sec[kara & izin[k] & (d < R_) & (kiyi_km < W_ * np.clip(1 + 0.5 * gur, 0.5, 1.5)) & (sec < 0)] = k

    # alan illeri: maliyetli uzaklık
    maliyet = (1 + egim / 15.0) * np.exp(0.45 * gur) * np.where(dag, 4.0, 1.0)
    alan_k = [k for k, il in enumerate(ILLER) if il[1] == "alan"]
    for lv in np.unique(LV[kara]):
        bolge = kara & (LV == lv)
        kaynak = []
        for k in alan_k:
            if lv in ILLER[k][4]:
                m = cizgi_maske([[p] for p in ILLER[k][2]]) & bolge
                kaynak += [(k, q) for q in np.flatnonzero(m)]
        if not kaynak:
            continue
        idx = np.full(h * w, -1, np.int64); dug = np.flatnonzero(bolge); idx[dug] = np.arange(len(dug))
        satir = dug // w
        A, Bn, W_ = [], [], []
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
            ii, jj = dug // w + di, dug % w + dj
            ok = (ii < h) & (jj >= 0) & (jj < w)
            q = np.where(ok, ii * w + np.clip(jj, 0, w - 1), 0)
            ok &= idx[q] >= 0
            uz = np.hypot(di * dy, dj * dxr[satir])
            ml = 0.5 * (maliyet.ravel()[dug] + maliyet.ravel()[q])
            A.append(idx[dug][ok]); Bn.append(idx[q][ok]); W_.append((uz * ml)[ok])
        A, Bn, W_ = np.concatenate(A), np.concatenate(Bn), np.concatenate(W_)
        Gr = sparse.coo_matrix((W_, (A, Bn)), shape=(len(dug), len(dug))).tocsr()
        kay = np.array([idx[q] for _, q in kaynak]); hangi = np.array([k for k, _ in kaynak])
        dist, _, src = dijkstra(Gr, directed=False, indices=kay, min_only=True, return_predecessors=True)
        ulas = np.isfinite(dist) & (src >= 0)
        lut = {int(a): int(b) for a, b in zip(kay, hangi)}
        hedef = dug[ulas & (sec.ravel()[dug] < 0)]
        sec.ravel()[hedef] = [lut[int(t)] for t in src[idx[hedef]]]
        print("levha %d: %d piksel, %d tohum" % (lv, len(dug), len(kay)), flush=True)
    # ulaşılmayan kara (küçük adalar): en yakın atanmış komşu
    bos = kara & (sec < 0)
    if bos.any():
        _, (ii, jj) = ndimage.distance_transform_edt(sec < 0, return_indices=True)
        sec[bos] = sec[ii[bos], jj[bos]]
    sec[~kara] = -1

    # genç alüvyon
    su = json.load(open(os.path.join(KOK, "data", "su.json"), encoding="utf-8"))
    alv = np.zeros((h, w), bool)
    # 4. sürüm: koridor eni kolun o kesimdeki debisinden (yarı genişlik 4 km + 6 km × log10(Q / 300 m³/s), en çok 25 km),
    # 300 m³/s altı kollar alüvyon bırakmaz; yalnız alçak rölyefte (~25 km'de yükseklik farkı < 250 m). Önceki sürüm 1-2.
    # kademenin bütün kollarına 15-30 km veriyordu: platoların ve bazalt yaylasının içinde damar damar alüvyon çıkıyordu
    yaricap = np.zeros((h, w), np.float32)
    for kol in su["nehirler"]:
        p = kol["p"]; X = np.cumsum(p[0::2]) / 100.0; Yy = np.cumsum(p[1::2]) / 100.0
        Q = 10 ** (np.asarray(kol["q"], float) / 10.0)
        for a in range(len(X) - 1):
            qa = max(Q[a], Q[min(a + 1, len(Q) - 1)])
            if qa < 300:
                continue
            rk = min(25.0, 4.0 + 6.0 * np.log10(qa / 300.0))
            (i1, j1), (i2, j2) = piks(Yy[a], X[a]), piks(Yy[a + 1], X[a + 1])
            n = max(abs(i2 - i1), abs(j2 - j1)) + 1
            ii = np.clip(np.round(np.linspace(i1, i2, n)).astype(int), 0, h - 1)
            jj = np.clip(np.round(np.linspace(j1, j2, n)).astype(int), 0, w - 1)
            yaricap[ii, jj] = np.maximum(yaricap[ii, jj], rk)
    # her piksel en yakın kol pikselinin yarıçapı içindeyse alüvyon
    uz, (ii, jj) = ndimage.distance_transform_edt(yaricap <= 0, sampling=(dy, dx0), return_indices=True)
    alv |= uz < yaricap[ii, jj]
    for dl in su.get("deltalar", []):
        for c in dl["c"]:
            X = np.cumsum(c[0::2]) / 100.0; Yy = np.cumsum(c[1::2]) / 100.0
            poly = [piks(a, b)[::-1] for a, b in zip(Yy, X)]
            im_ = Image.new("1", (w, h), 0); ImageDraw.Draw(im_).polygon(poly, fill=1)
            alv |= np.array(im_)
    alv_uygun = kara & ~dag & (egim < 4.0) & (fark < 250)     # alüvyon olabilecek alçak, düz kara (kaba eşikler)
    alv &= alv_uygun
    alv = ndimage.binary_opening(alv, iterations=1)

    # Gevşek çökel örtüsü (8 Aralık, sahibi: "tutmayan oranlar varsa düzeltelim"): yalnız nehir koridoru %2,5 veriyordu,
    # GLiM'de kıtalar %14,5-63. Gerçek Dünya'da ayarlanmış lojistik kural (gevsek_ayar.py, gevsek_ayar.json): eğim, rölyef,
    # yükseklik, havza dibi, çöl/bozkır, son buzul çağı buzu. Katsayı ve eşik olduğu gibi; pay Dünyam'ın arazisinden çıkar.
    GA = json.load(open(os.path.join(_Y.U("kaya"), "gevsek_ayar.json"), encoding="utf-8"))
    import importlib.util as _iu
    _s = _iu.spec_from_file_location("gevsek_ayar", os.path.join(_Y.U("kaya"), "gevsek_ayar.py")); GV = _iu.module_from_spec(_s); _s.loader.exec_module(GV)
    kb = np.array(Image.open(os.path.join(KOK, "data", "doku.png")))[r0:r1, c0:c1, 2][::2, ::2][:h, :w]
    BZ = np.load(os.path.join(_Y.U("buzul"), "_izler.npz"))
    bi = np.clip(np.searchsorted(-BZ["lat"], -lat), 0, len(BZ["lat"]) - 1); bj = np.clip(np.searchsorted(BZ["lon"], lon), 0, len(BZ["lon"]) - 1)
    buz_lgm = BZ["ortu"][bi][:, bj]
    Xg = GV.ozellik(z, dy, dxr, kara, np.isin(kb, (4, 5)), np.isin(kb, (6, 7)), buz_lgm)
    Pg = 1 / (1 + np.exp(-np.clip(Xg @ np.array(GA["katsayi"]), -30, 30)))
    esik_g = GA["esik"]
    if os.environ.get("GEVSEK_PAY"):                        # deneme: Dünyam'ın payını sabitleyen eşik
        aw_ = np.cos(np.radians(lat))[:, None] * kara; srt = np.argsort(-Pg[kara]); kum = np.cumsum(aw_[kara][srt]) / aw_.sum()
        esik_g = float(Pg[kara][srt][np.searchsorted(kum, float(os.environ["GEVSEK_PAY"]))])
    gevsek = kara & (Pg >= esik_g)

    # kaya grubu haritası: ilin ana kayası, sonra ikinci kayalar, en üstte alüvyon
    GAD = list(GRUP)
    grp = np.full((h, w), -1, int)
    for k, il in enumerate(ILLER):
        grp[sec == k] = GAD.index(il[3])
    # 8 Aralık (sahibi: "çok kaba gözüküyor, özellikle zoom yapınca"): il haritası ve ikinci kayalar harita dokusunun
    # ızgarasında (~0,033°, ince yükseklik). Dorukta granit, vadide pencere, çukurda tuz ince araziden; gürültü bir ince
    # oktavla (kenarlar düzgün leke değil). Kaba sürüm yalnız tohum ve il ataması için.
    sf = ince_il(sec, kara, karaf)
    HF, WF = karaf.shape
    zF = np.where(karaf, zf, 0.0)
    dyF = dy / 2; dxF = np.radians(dlon / 2) * R_KM * np.cos(np.radians(latf))
    farkF = ndimage.maximum_filter(zF, 13) - ndimage.minimum_filter(np.where(karaf, zF, 0), 13)
    egimF = np.hypot(np.gradient(zF, dyF, axis=0), np.gradient(zF, axis=1) / dxF[:, None])
    alvF = alv_ince(su, alv_uygun, latf, lonf, karaf, dyF)
    grpF = np.full((HF, WF), -1, int)
    for k, il in enumerate(ILLER):
        grpF[sf == k] = GAD.index(il[3])
    rng2 = np.random.default_rng(11)

    def gurultu(sig):
        g_ = ndimage.gaussian_filter(rng2.standard_normal((HF, WF)), 2 * sig)
        g2 = ndimage.gaussian_filter(rng2.standard_normal((HF, WF)), 1.2)
        g_ = g_ / g_.std() + 0.3 * g2 / g2.std()
        return (g_ - g_.mean()) / g_.std()

    def norm(a_, m_):
        v = a_[m_]
        return (a_ - v.mean()) / (v.std() + 1e-9)

    # kayaçların doğrultusu (4. sürüm): şerit hâlindeki ikinci kayalar (yeşil taş, ofiyolit, kıvrımlı kireçtaşı) en yakın
    # dağ, dikiş ya da yay çizgisine paralel bantlar; çizgi kıvrıldıkça bantlar da kıvrılır. Önceki sürüm ilin uzun ekseni
    # boyunca tek yönlü gürültüydü, tarama çizgisi gibi görünüyordu. Bant aralığı ~90 km, gürültüyle bükülür.
    tum = np.zeros((h, w), bool)
    for il in ILLER:
        if il[1] in ("dag", "serit", "kiyi"):
            tum |= cizgi_maske(eksen(il[2]), ll=True)
    d_eksen = ndimage.zoom(ndimage.distance_transform_edt(~tum, sampling=(dy, dx0)), 2, order=1, grid_mode=True, mode="nearest")[:HF, :WF]
    BANT_KM = 90.0
    for k, il in enumerate(ILLER):
        m = (sf == k) & karaf
        if m.sum() < 80 or il[0] not in IKINCI:
            continue
        bos_ = m.copy()
        for g, pay, tur in IKINCI[il[0]]:
            if tur == "pluton":
                sk = 0.7 * gurultu(3) + 0.5 * gurultu(6)
            elif tur == "kusak":
                faz = rng2.uniform(0, 2 * np.pi)
                bant = 200.0 if g == "karbonat" else BANT_KM               # kireçtaşı geniş katman kuşakları, ofiyolit ve yeşil taş ince
                sk = np.cos(2 * np.pi * (d_eksen + 0.35 * bant * gurultu(10)) / bant + faz) + 0.4 * gurultu(2) + 0.4 * gurultu(12)
            elif tur == "pencere":
                sk = gurultu(3) + 1.5 * norm(farkF, m)
            elif tur == "yuksek":
                sk = 0.6 * gurultu(3) + 1.5 * norm(zF, m)
            else:                                                  # cukur
                sk = 0.6 * gurultu(3) - 1.5 * norm(zF, m) - 0.8 * norm(egimF, m)
            hedef_n = int(round(pay * m.sum()))
            aday = bos_ & np.isfinite(sk)
            if hedef_n < 3 or aday.sum() < hedef_n:
                continue
            esik = np.sort(sk[aday])[-hedef_n]
            sec_ = aday & (sk >= esik)
            sec_ = ndimage.binary_opening(sec_)                  # tek piksellik kırıntıları at
            et_, n_ = ndimage.label(sec_)                          # ~100 km²'den küçük parçaları da (8 ince piksel)
            if n_:
                boy_ = ndimage.sum(sec_, et_, np.arange(1, n_ + 1))
                sec_ &= np.isin(et_, np.nonzero(boy_ >= 8)[0] + 1)
            grpF[sec_] = GAD.index(g)
            bos_ &= ~sec_
    # mermer (yukarıda MERMER kuralı): yaşlı dağ ilinin kireçtaşı kesimi
    kc, mc = GAD.index("karbonat"), GAD.index("mermer")
    for k, il in enumerate(ILLER):
        if OROJEN_YAS.get(il[0], 0) < MERMER_YAS:
            continue
        m = (sf == k) & karaf & (grpF == kc)
        if m.sum() < 20:
            continue
        if il[3] == "kok":
            grpF[m] = mc
        else:
            grpF[m & (zF >= np.quantile(zF[m], 1 - MERMER_CEKIRDEK))] = mc
    # Platform örtüsü (8 Aralık, sahibi "hepsini yap"; kristalin %33, gerçek kıtaların en çoğu Afrika %28,5, GLiM): kalkanlar
    # ve aşınmış eski kuşaklar gerçekte her yerde açıkta değil; alçak, düz kesimlerinde genç yatay tortul örtü (kumtaşı, şeyl)
    # korunur (Rus Platformu Baltık Kalkanı'nın, Batı Sibirya Sibirya Kalkanı'nın üstünde), kristalin kaya yalnız kalkmış ve
    # aşınmış kesimde açığa çıkar. Gezegen çapında kural: ALAN türü ilde kristalin ana kaya (kalkan, dağ kökü, granit, eski
    # kıvrım) bölgesel ortalamasından (Gauss PLATFORM_SIGMA_KM) PLATFORM_DZ_M alçak ve yerel farkı PLATFORM_FARK_M'den küçükse
    # kumtaşı ve şeyl. Dağ illerinde uygulanmaz (dağ kalkıp aşınır). Yeşil taş ve mermer şeritleri korunur.
    PLATFORM_SIGMA_KM, PLATFORM_DZ_M, PLATFORM_FARK_M = PLATFORM
    zort = ndimage.gaussian_filter(zF * karaf, PLATFORM_SIGMA_KM / dyF) / np.maximum(ndimage.gaussian_filter(karaf.astype(np.float32), PLATFORM_SIGMA_KM / dyF), 1e-3)
    # alçaklık ve fark ~15 km'de yumuşatılır: örtü geniş, bütün levhalar hâlinde kalır (ince arazide tek tek çukurlar benek veriyordu)
    yum = lambda a_: ndimage.gaussian_filter(a_ * karaf, 15 / dyF) / np.maximum(ndimage.gaussian_filter(karaf.astype(np.float32), 15 / dyF), 1e-3)
    platform = karaf & (yum(zF) - zort < -PLATFORM_DZ_M) & (yum(farkF) < PLATFORM_FARK_M) & np.isin(grpF, [GAD.index(g) for g in ("kalkan", "kok", "granit", "eskikiv")])
    alan_il = np.isin(sf, [k for k, il in enumerate(ILLER) if il[1] == "alan"])
    platform &= alan_il
    platform = ndimage.binary_opening(platform, iterations=2)
    et_, n_ = ndimage.label(platform)
    if n_:                                                          # ~800 km²'den küçük parçalar atılır (60 ince piksel)
        platform &= np.isin(et_, np.nonzero(ndimage.sum(platform, et_, np.arange(1, n_ + 1)) >= 60)[0] + 1)
    grpF[platform] = GAD.index("ortu")
    # Volkan yayı (8 Aralık): tektonik modelin etkin kuşağı karadaysa (data/tektonik.json, uretim/toprak/toprak.py Andosol'u aynı
    # çokgenden koyar) ana kaya genç andezit ve tüftür; altındaki temel yalnız derin vadilerde çıkar, bu ölçekte çizilmez.
    # Bazik kayalar (bazalt, yarık, ofiyolit) korunur. Önceki sürümde kuşağın %74'ü kalkan, tuz, molas gibi volkansız kayaydı.
    sys.path.insert(0, os.path.join(_Y.U("toprak")))
    import toprak as _tp
    TK_ = dict(TK); TK_["yariklar"] = []
    volkan = _tp._volkan_maske(latf, lonf, (HF, WF), TK_) & karaf
    grpF[volkan & ~np.isin(grpF, [GAD.index(g) for g in ("bazalt", "yarik", "ofiyolit")])] = GAD.index("yay")
    gf_ana = np.where(karaf, grpF, -1)
    grp = gf_ana[::2, ::2][:h, :w].copy(); grp[~kara] = -1        # kaba özet (toprak kalınlığı ve eski çizim için)
    grp_ana = grp.copy()                                     # örtünün altındaki ana kaya (kaba özet)

    # ince ızgara (harita dokusu, ~0,033°): kaya ve il sınırları araziye oturur, örtü ince araziden
    kbf = np.array(Image.open(os.path.join(KOK, "data", "doku.png")))[r0:r1, c0:c1, 2]
    fi_ = np.clip(np.searchsorted(-BZ["lat"], -latf), 0, len(BZ["lat"]) - 1); fj_ = np.clip(np.searchsorted(BZ["lon"], lonf), 0, len(BZ["lon"]) - 1)
    of = ince_gevsek(alvF, zf, karaf, latf, lonf, kbf, BZ["ortu"][fi_][:, fj_])
    ot = ortu_turu(of, alvF, zF, farkF, karaf, latf, lonf, kbf, BZ["ortu"][fi_][:, fj_], su, dyF, dxF)
    gf_yuz = np.where(of, GAD.index("aluvyon"), gf_ana)
    ortu_k = of[::2, ::2][:h, :w] & kara
    grp[ortu_k] = GAD.index("aluvyon")

    # paylar (ince ızgarada, alan ağırlıklı)
    awf = np.cos(np.radians(latf))[:, None] * karaf
    top = awf.sum()
    pay_il = {il[0]: float((awf * (sf == k)).sum() / top) for k, il in enumerate(ILLER)}
    pay_gr = {g: float((awf * (gf_yuz == i)).sum() / top) for i, g in enumerate(GAD)}
    pay_ana = {g: float((awf * (gf_ana == i)).sum() / top) for i, g in enumerate(GAD)}
    aw = np.cos(np.radians(lat))[:, None] * np.ones((1, w))
    print("dağlık kara %%%.1f" % (100 * (aw * dag).sum() / (aw * kara).sum()))

    # çizim, ince ızgarada
    S = 2
    secf = sf
    karaF = karaf[:secf.shape[0], :secf.shape[1]]
    zF = zf[:secf.shape[0], :secf.shape[1]]
    gyF = np.gradient(zF, axis=0) / (dy * 500); gxF = np.gradient(zF, axis=1) / (dx0 * 500)
    golge = np.clip(0.82 + 1.6 * (-gxF * 0.7 + gyF * 0.7), 0.5, 1.2)
    img = np.zeros(secf.shape + (3,), np.float32); img[:] = (28, 40, 58)
    grpf = gf_ana                                                  # taslak görseli ana kaya (uygulamanın varsayılanı)
    for i, g in enumerate(GAD):
        img[(grpf == i) & karaF] = GRUP[g][2]
    img[karaF] *= golge[karaF, None]
    sinir = karaF & (ndimage.maximum_filter(secf, 3) != ndimage.minimum_filter(secf, 3))
    img[sinir] = img[sinir] * 0.35
    OL = 0.62
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    im = im.resize((int(im.width * OL), int(im.height * OL)), Image.LANCZOS)
    pan = 560
    tuval = Image.new("RGB", (im.width + pan, im.height), (20, 24, 32)); tuval.paste(im, (0, 0))
    d = ImageDraw.Draw(tuval)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    olc = S * OL
    for k, il in enumerate(ILLER):
        m = (sec == k)
        if m.sum() < 30:
            continue
        et_, n_ = ndimage.label(m)
        buyuk = 1 + int(np.argmax(ndimage.sum(m, et_, np.arange(1, n_ + 1))))
        icd = ndimage.distance_transform_edt(np.pad(et_ == buyuk, 1))[1:-1, 1:-1]
        i, j = np.unravel_index(np.argmax(icd), icd.shape)
        x, y = j * olc, i * olc
        bw = d.textlength(il[0], font=f)
        d.text((x - bw / 2, y - 9), il[0], font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    x0 = im.width + 20; y = 20
    d.text((x0, y), "Kaya illeri taslağı (4. sürüm)", font=fb, fill=(240, 240, 240)); y += 34
    d.text((x0, y), "il sınırları koyu çizgi; içinde ikinci kayalar", font=f, fill=(180, 180, 180)); y += 36
    for g, (ad, ortam, renk) in GRUP.items():
        if pay_ana.get(g, 0) <= 0:
            continue
        d.rectangle([x0, y + 2, x0 + 26, y + 20], fill=renk, outline=(0, 0, 0))
        d.text((x0 + 36, y), ad, font=f, fill=(230, 230, 230))
        alt = "%s · %%%.1f" % (ortam.split(":")[0].split(";")[0], 100 * pay_ana[g])
        alt = alt if len(alt) < 50 else alt[:47].rsplit(" ", 1)[0] + "…"
        d.text((x0 + 36, y + 20), alt, font=f, fill=(160, 160, 160))
        y += 50
    tuval.save(_Y.U("kaya", "gorsel", "kaya_taslak.png"), optimize=True)
    # veri: kaya grubu (GRUP sırası, 255 deniz) ve il; toprak kalınlığı modeli okur
    np.savez_compressed(os.path.join(_Y.U("kaya"), "kaya_veri.npz"), grup=np.where(grp < 0, 255, grp).astype(np.uint8),
                        il=np.where(sf[::2, ::2][:h, :w] < 0, 255, sf[::2, ::2][:h, :w]).astype(np.uint8), lat=lat, lon=lon, grup_ad=np.array(GAD),
                        ana=np.where(grp_ana < 0, 255, grp_ana).astype(np.uint8), ortu=ortu_k,
                        golge=np.clip(0.82 + 1.6 * (-np.gradient(z, axis=1) / (dx0 * 500) * 0.7 + np.gradient(z, axis=0) / (dy * 500) * 0.7), 0.5, 1.2).astype(np.float32))
    uygulama_yaz(gf_ana, of, ot, sf, karaf, GAD, pay_gr, pay_ana, pay_il, B, FH, FW, r0, c0)
    print("gruplar:", {g: round(100 * v, 1) for g, v in sorted(pay_gr.items(), key=lambda t: -t[1])})
    print("iller:", {k: round(100 * v, 1) for k, v in sorted(pay_il.items(), key=lambda t: -t[1])})
    print("ust %.0f m, ızgara %dx%d" % (ust, w, h))


def ince_il(sec, kara, karaf):
    """Kaba il haritasını harita dokusunun ızgarasına (~0,033°) taşır: her ilin göstergesi Gauss (0,7 kaba piksel) ve çift
    doğrusal büyütülür, hafif ince gürültüyle en büyüğü seçilir. Sınır yumuşak bir eğri olur, kare basamak kalmaz."""
    H, W = karaf.shape
    _, (ir, ic) = ndimage.distance_transform_edt(~kara, return_indices=True)
    s0 = sec[ir, ic]
    rng = np.random.default_rng(23)
    gur = ndimage.gaussian_filter(rng.standard_normal((H, W)), 1.5); gur = (gur / gur.std()).astype(np.float32)
    en = np.full((H, W), -9.0, np.float32); out = np.zeros((H, W), np.int32)
    for c in np.unique(s0):
        f = ndimage.gaussian_filter((s0 == c).astype(np.float32), 0.7)
        fi = ndimage.zoom(f, 2, order=1, grid_mode=True, mode="nearest")[:H, :W]
        skor = fi + 0.08 * gur * np.minimum(fi * 4, 1)
        b = skor > en; en[b] = skor[b]; out[b] = c
    return np.where(karaf, out, -1)


def alv_ince(su, uygun_kaba, latf, lonf, karaf, dyF):
    """Nehir alüvyonu ince ızgarada, çizilen nehirden (10 Aralık, SU_TASARIMI.md 2. aşama). Önce kaba ızgarada çizilip
    2 kat büyütülüyordu: yakında koridor nehir çizgisinden kayıyor, kenarı basamaklıydı. Kural aynı: kolun o kesimdeki
    debisinden yarı genişlik 4 km + 6 km × log10(Q / 300 m³/s), en çok 25 km; 300 m³/s altı alüvyon bırakmaz; delta
    kolları; yalnız alçak, düz karada (kaba eşiklerin yumuşak büyütmesi; eğim eşiği çözünürlüğe duyarlı, CLAUDE.md §6)."""
    H, W = karaf.shape
    la0, dla = latf[0], latf[1] - latf[0]; lo0, dlo = lonf[0], lonf[1] - lonf[0]
    piks = lambda la, lo: ((la - la0) / dla, (lo - lo0) / dlo)
    dxF0 = float(np.radians(abs(dlo)) * R_KM * np.cos(np.radians(35)))
    yaricap = np.zeros((H, W), np.float32)
    for kol in su["nehirler"]:
        p = kol["p"]; X = np.cumsum(p[0::2]) / 100.0; Yy = np.cumsum(p[1::2]) / 100.0
        Q = 10 ** (np.asarray(kol["q"], float) / 10.0)
        for a in range(len(X) - 1):
            qa = max(Q[a], Q[min(a + 1, len(Q) - 1)])
            if qa < 300:
                continue
            rk = min(25.0, 4.0 + 6.0 * np.log10(qa / 300.0))
            (i1, j1), (i2, j2) = piks(Yy[a], X[a]), piks(Yy[a + 1], X[a + 1])
            n = int(max(abs(i2 - i1), abs(j2 - j1)) * 2) + 2
            ii = np.clip(np.round(np.linspace(i1, i2, n)).astype(int), 0, H - 1)
            jj = np.clip(np.round(np.linspace(j1, j2, n)).astype(int), 0, W - 1)
            yaricap[ii, jj] = np.maximum(yaricap[ii, jj], rk)
    uz, (ii, jj) = ndimage.distance_transform_edt(yaricap <= 0, sampling=(dyF, dxF0), return_indices=True)
    alv = uz < yaricap[ii, jj]
    for dl in su.get("deltalar", []):
        for c in dl["c"]:
            X = np.cumsum(c[0::2]) / 100.0; Yy = np.cumsum(c[1::2]) / 100.0
            poly = [piks(a, b)[::-1] for a, b in zip(Yy, X)]
            im_ = Image.new("1", (W, H), 0); ImageDraw.Draw(im_).polygon(poly, fill=1)
            alv |= np.array(im_)
    uygun = ndimage.zoom(uygun_kaba.astype(np.float32), 2, order=1, grid_mode=True, mode="nearest")
    uygun = np.pad(uygun, ((0, max(0, H - uygun.shape[0])), (0, max(0, W - uygun.shape[1]))), mode="edge")[:H, :W] > 0.5
    alv &= karaf & uygun
    return ndimage.binary_opening(alv, iterations=1)


def ince_gevsek(alv, zf, karaf, latf, lonf, kbf, buz_ince):
    """Gevşek çökel örtüsü ince arazide (gevsek_ayar.py, gerçek Dünya katsayıları); nehir alüvyonu ince (alv_ince)."""
    H, W = zf.shape
    dyf = abs(latf[0] - latf[1]) * np.pi / 180 * R_KM
    dxf = np.radians(abs(lonf[1] - lonf[0])) * R_KM * np.cos(np.radians(latf))
    GA = json.load(open(os.path.join(_Y.U("kaya"), "gevsek_ayar.json"), encoding="utf-8"))
    import importlib.util as _iu
    _s = _iu.spec_from_file_location("gevsek_ayar", os.path.join(_Y.U("kaya"), "gevsek_ayar.py")); GV = _iu.module_from_spec(_s); _s.loader.exec_module(GV)
    X = GV.ozellik(np.where(karaf, zf, 0), dyf, dxf, karaf, np.isin(kbf, (4, 5)), np.isin(kbf, (6, 7)), buz_ince)
    P = 1 / (1 + np.exp(-np.clip(X @ np.array(GA["katsayi"], np.float32), -30, 30)))
    gev = ndimage.binary_opening(karaf & (P >= GA["esik"]))
    gev |= alv
    return gev & karaf


def _yumusak_buyut(k, n, maske):
    """Sınıf haritasını (kaba, -1 deniz) iki kat büyütür: deniz en yakın sınıfla doldurulur, her sınıfın göstergesi
    çift doğrusal büyütülüp en ağır sınıf seçilir (kare basamak yerine yuvarlak sınır), sonra ince kara maskesi."""
    _, (ir, ic) = ndimage.distance_transform_edt(k < 0, return_indices=True)
    k = k[ir, ic]
    en = np.full((k.shape[0] * 2, k.shape[1] * 2), -1.0, np.float32); out = np.zeros(en.shape, np.int16)
    for c in range(n):
        if not (k == c).any():
            continue
        f = ndimage.zoom((k == c).astype(np.float32), 2, order=1, grid_mode=True, mode="nearest")
        b = f > en; out[b] = c; en[b] = f[b]
    out[~maske] = -1
    return out


# Yüzey çökel türleri (9 Aralık, sahibi "1 2 3 ü yap"): gevşek örtü tek renk "çakıl, kum ve kil" idi; GLiM'in gevşek tortul
# alt sınıfları (ad alüvyon, ds kumul, lo lös, gl buzul, ev evaporit) ve GUM'un (Börker vd. 2018) köken sınıfları (alüvyal,
# rüzgâr, buzul, yamaç) ayrımına göre yedi tür. Kural gezegen çapında, öncelik sırasıyla: nehir koridoru ve delta alüvyon;
# kurak iklimde tuz gölü çevresi ve kapalı çukur dibi tuzla; son buzul çağı buzunun altı ve önündeki ~60 km'lik alçak
# kuşak buzul çökeli; çölün iç kesimi (kenarından ~80 km içeri) kumul kumu; toz kaynağının (kum denizi, buz) ~250 km
# çevresinde tropik ve çöl dışı lös; yerel rölyefi büyük yer yamaç molozu; nemli iklimde düz ova alüvyon; kalanı karışık. Eşikler gerçek Dünya'da piksel piksel ayarlanmadı (GLiM su alt sınıfları birçok
# kıtada "mx" karışık olarak kodlu); paylar GUM ile karşılaştırılır (README).
# Renkler ana kaya paletinden ayrı, soluk bir aile (ana kayanın doygun renkleriyle karışmasın)
ORTU_TUR = [
    ("aluvyon", "Alüvyon", "Nehrin taşıyıp yatağına ve taşkın ovasına bıraktığı çakıl, kum ve mil.", (170, 214, 190)),
    ("kumul", "Kumul kumu", "Rüzgârın taşıyıp yığdığı ince, iyi boylanmış kum; çöllerde kum denizleri.", (250, 238, 196)),
    ("los", "Lös", "Rüzgârın taşıdığı sarımsı toz (silt); bozkırda ve buzul önünde kalın örtüler, verimli toprak.", (204, 182, 160)),
    ("buzul", "Buzul çökeli", "Buzulun bıraktığı moren ve tilit, önündeki eriyik suyunun çakıl düzlükleri.", (196, 200, 234)),
    ("yamac", "Yamaç molozu", "Dik yamaçlardan kayıp yığılan köşeli moloz (kolüvyon), dağ eteklerinde.", (150, 138, 128)),
    ("tuzla", "Göl ve tuzla çökeli", "Kurak kapalı havzalarda buharlaşan suyun bıraktığı tuz, alçı ve kil.", (255, 255, 242)),
    ("karisik", "Karışık ova çökeli", "Kökeni karışık, ince taneli ova örtüsü: eski taşkın, rüzgâr ve yamaç çökellerinin karışımı.", (218, 218, 210)),
]
ORTU_TUR = [v[:-1] + (_ton(v[-1]),) for v in ORTU_TUR]  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
ORTU_RENK = {'aluvyon': (236, 230, 184), 'kumul': (248, 226, 150), 'los': (228, 206, 152), 'buzul': (196, 200, 206), 'yamac': (200, 186, 164), 'tuzla': (242, 242, 236), 'karisik': (222, 214, 186)}
ORTU_TUR = [v[:-1] + (ORTU_RENK[v[0]],) for v in ORTU_TUR]
ORTU_AYAR = dict(buz_on_km=60.0, buz_on_fark=150.0, tuz_gol_km=25.0, cukur_km=60.0, cukur_dz=40.0, cukur_fark=80.0,
                 kumul_ic_km=80.0, kumul_fark=150.0, los_kaynak_km=250.0, ova_fark=60.0, yamac_fark=150.0)
# 9 Aralık: eşikler gerçek Dünya'da GUM'a göre ayarlı (yuzey_ayar.py -> yuzey_ayar.json); dosya yoksa yukarıdaki elle seçilmişler
ORTU_AYAR_EL = dict(ORTU_AYAR)
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yuzey_ayar.json")):
    ORTU_AYAR.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yuzey_ayar.json"), encoding="utf-8"))["esik"])


def ortu_turu(of, alv, zF, farkF, karaf, latf, lonf, kbf, buz_ince, su, dyF, dxF):
    """Gevşek örtü maskesinin (of) her pikseline tür (1-7, ORTU_TUR sırası). Ince ızgarada."""
    A = ORTU_AYAR
    H, W = of.shape
    sx = float(np.mean(dxF))
    tur = np.zeros((H, W), np.uint8)
    bos = of.copy()
    def ata(maske, t):
        m_ = bos & maske; tur[m_] = t; bos[m_] = False
    alvf = alv
    kurak = np.isin(kbf, (4, 5, 6, 7)); col = np.isin(kbf, (4, 5)); tropik = np.isin(kbf, (1, 2, 3))
    # tuz gölleri (su.json, tuz=True) ince ızgaraya
    tg = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(tg)
    la0, dla = latf[0], latf[1] - latf[0]; lo0, dlo = lonf[0], lonf[1] - lonf[0]
    for g in su.get("goller", []):
        if not g.get("tuz"):
            continue
        for c in g["c"]:
            X = np.cumsum(c[0::2]) / 100.0; Yy = np.cumsum(c[1::2]) / 100.0
            dr.polygon([((x - lo0) / dlo, (y - la0) / dla) for x, y in zip(X, Yy)], fill=1)
    tg = np.array(tg)
    uzak = lambda m_: ndimage.distance_transform_edt(~m_, sampling=(dyF, sx)) if m_.any() else np.full((H, W), 1e9)
    d_tuz = uzak(tg)
    # kapalı çukur dibi: ~60 km çevresinin ortalamasından alçak ve düz
    yum = ndimage.gaussian_filter(zF * karaf, A["cukur_km"] / dyF) / np.maximum(ndimage.gaussian_filter(karaf.astype(np.float32), A["cukur_km"] / dyF), 1e-3)
    cukur = (zF - yum < -A["cukur_dz"]) & (farkF < A["cukur_fark"])
    d_buz = uzak(buz_ince)
    col_ic = col & (uzak(~col & karaf) > A["kumul_ic_km"])          # çölün iç kesimi (kenarından ~80 km içeri)
    kaynak = col_ic | buz_ince                                       # toz kaynağı: kum denizi ve buzul önü
    ata(alvf, 1)
    ata(kurak & ((d_tuz < A["tuz_gol_km"]) | (col & cukur)), 6)
    ata(buz_ince | ((d_buz < A["buz_on_km"]) & (farkF < A["buz_on_fark"])), 4)
    ata(col_ic & (farkF < A["kumul_fark"]), 2)
    ata(~tropik & ~col & (uzak(kaynak) < A["los_kaynak_km"]) & (farkF < A["buz_on_fark"]), 3)
    ata(farkF >= A["yamac_fark"], 5)
    ata((~kurak | (A.get("ova_kurakta", 0) > 0)) & (farkF < A["ova_fark"]), 1)   # düz ova: taşkın ovası, kurakta yelpaze ve havza dolgusu
    ata(np.ones_like(of), 7)
    return tur


def uygulama_yaz(grp, ortu, ot, sec, karaf, GAD, pay_gr, pay_ana, pay_il, B, FH, FW, r0, c0):
    """Uygulamanın Yeryüzü > Kaya katmanı (8 Aralık): harita dokusunun ızgarasında (~0,033°). İki harita (sahibi: gevşek
    örtü "ilk bakışta bölgenin asıl kimliği olan kayaları" gizliyordu; seçtiği yol: varsayılan ana kaya, seçenekle yüzey):
    data/kaya.png ana kaya (örtüsüz), data/kaya_yuzey.png yüzey (gevşek çökel örtüsüyle). Paletli: 1-16 kaya grubu, 17-32
    aynı grubun il sınırındaki koyu tonu, 0 deniz. data/kaya_veri.png: R = ana kaya + 1, G = il + 1, B = 255 örtülü
    (yüzey = çakıl, kum ve kil). data/kaya.json: kesit, gruplar (pay yüzey, pay_ana ana kaya), iller.
    grp: ana kaya (örtüsüz), ortu: gevşek çökel maskesi, sec: il; üçü de ince ızgarada (ince_kur)."""
    h2, w2 = grp.shape
    m = karaf[:h2, :w2]
    gf = np.where(m, grp, -1); of = ortu & m
    sf = np.where(m, sec, -1)
    gf[m & (gf < 0)] = GAD.index("ortu")
    sinir = m & ((sf != np.roll(sf, 1, 0)) | (sf != np.roll(sf, 1, 1)))
    pal = [0, 0, 0] * 256
    for i, g in enumerate(GAD):
        r = GRUP[g][2]
        pal[3 * (i + 1):3 * (i + 2)] = list(r)
        pal[3 * (i + 17):3 * (i + 18)] = [int(v * 0.55) for v in r]
    for t, (kod, ad_, ne_, renk) in enumerate(ORTU_TUR):                # 33-39 örtü türü, 40-46 il sınırındaki koyu tonu
        pal[3 * (33 + t):3 * (34 + t)] = list(renk)
        pal[3 * (40 + t):3 * (41 + t)] = [int(v * 0.55) for v in renk]
    otm = np.where(of, ot, 0)
    for ad, k in (("kaya.png", gf), ("kaya_yuzey.png", None)):
        if k is None:
            idx = np.where(m, gf + 1, 0).astype(np.uint8)
            idx[sinir & (gf >= 0)] += 16
            ix2 = (32 + otm).astype(np.uint8); ix2[sinir] += 7
            idx = np.where(of & (otm > 0), ix2, idx).astype(np.uint8)
        else:
            idx = np.where(m, k + 1, 0).astype(np.uint8)
            idx[sinir & (k >= 0)] += 16
        im = Image.fromarray(idx, "P"); im.putpalette(pal)
        im.save(os.path.join(KOK, "data", ad), optimize=True, transparency=0)
    veri = np.zeros((h2, w2, 3), np.uint8)
    veri[..., 0] = np.where(m, gf + 1, 0); veri[..., 1] = np.where(m, sf + 1, 0); veri[..., 2] = np.where(of & (otm > 0), 200 + otm, 0)
    Image.fromarray(veri, "RGB").save(os.path.join(KOK, "data", "kaya_veri.png"), optimize=True)
    lat_ = B[3] - (r0 + np.arange(h2) + 0.5) * (B[3] - B[1]) / FH
    aw_ = np.cos(np.radians(lat_))[:, None] * m
    pay_ot = {t: float((aw_ * (of & (otm == t))).sum() / aw_.sum()) for t in range(1, len(ORTU_TUR) + 1)}
    print("örtü türleri (kara payı %):", {ORTU_TUR[t - 1][0]: round(100 * v, 1) for t, v in pay_ot.items()},
          "örtü içinde %:", {ORTU_TUR[t - 1][0]: round(100 * v / max(sum(pay_ot.values()), 1e-9), 1) for t, v in pay_ot.items()})
    dla, dlo = (B[3] - B[1]) / FH, (B[2] - B[0]) / FW
    kesit = [B[0] + c0 * dlo, B[3] - (r0 + h2) * dla, B[0] + (c0 + w2) * dlo, B[3] - r0 * dla]
    J = dict(ne="Dünyam kaya illeri (gorunum/kaya_taslak.py); yöntem gorunum/ARASTIRMA.md \"Kaya illeri taslağı\"",
             kesit=[round(v, 6) for v in kesit],
             gruplar={str(i + 1): dict(kod=g, ad=GRUP[g][0], ortam=GRUP[g][1],
                                       ne=GRUP_BILGI[g][0], ornek=GRUP_BILGI[g][1], renk=list(GRUP[g][2]),
                                       pay=round(pay_gr.get(g, 0.0), 4), pay_ana=round(pay_ana.get(g, 0.0), 4)) for i, g in enumerate(GAD)},
             iller={str(k + 1): dict(ad=il[0], grup=GAD.index(il[3]) + 1, ne=il[6],
                                     ikinci=[GAD.index(x[0]) + 1 for x in IKINCI.get(il[0], [])],
                                     pay=round(pay_il.get(il[0], 0.0), 4)) for k, il in enumerate(ILLER)},
             ortu_turleri={str(t + 1): dict(kod=kod, ad=ad_, ne=ne_, renk=list(renk), pay=round(pay_ot[t + 1], 4))
                           for t, (kod, ad_, ne_, renk) in enumerate(ORTU_TUR)})
    with open(os.path.join(KOK, "data", "kaya.json"), "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("kaya.png (ana) %dx%d %.0f KB, kaya_yuzey.png %.0f KB, kaya_veri.png %.0f KB" % (w2, h2, os.path.getsize(os.path.join(KOK, "data", "kaya.png")) / 1024,
                                                           os.path.getsize(os.path.join(KOK, "data", "kaya_yuzey.png")) / 1024,
                                                           os.path.getsize(os.path.join(KOK, "data", "kaya_veri.png")) / 1024))


if __name__ == "__main__":
    main()
