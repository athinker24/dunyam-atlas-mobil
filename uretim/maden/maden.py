"""Maden yatakları katmanı (Yeryüzü > Maden; 17 Aralık).

    python uretim/maden/maden.py          # ~1 dk; kaya, buzul (_izler, _iklim_bugun025), su zincirinden sonra

Sahibi: "Mineral ve maden katmanı yapmayı düşünüyorum", araştırmadan sonra (belge/arastirma/MADEN.md) kararları:
tek katman; petrol ve büyük demir havzası girer (demir havzası "Ak Kalkan güney kenarı"); Tuzak Çanağı'nın altı "Sen
karar ver, VARSAYIM yaz"; sonra "Başla". İlk sürümden sonra (17 Aralık): görünümler "İller | Yataklar | Damarlar",
"modern-17.yy ayrımına gerek yok. Sadece güncel bilinenler olsun yeter"; yakınlaşınca ayrıntı bitki ve görünüm
katmanlarındaki gibi ortaya çıksın, doygunluk değişmesin; "boyamaları düz çizgiler şeklinde yapma, alternatif şeyler
yap" (şerit gibi alanlar ve düz renk dolgusu ikisi de); damar tipi yataklar çizgi olarak.

Yöntem (maden sistemleri yaklaşımı, McCuaig vd. 2010; bilgiye dayalı kurallar, MADEN.md §9-10): her yatak ailesi için
0-1 olasılık = süreç (ilin tektonik ortamı ve yaşı) × tuzak (yan kaya, bitişiklik) × korunma (yaş, aşınma, buzul).
Kurallar gezegen çapında; yer seçimini hikâye yapar (kaya katmanıyla aynı biçimde). İllerin ortamı ve yaşı burada
(`IL_ORTAM`, il adıyla; kaya_taslak.py'deki `ILLER` sırası değişse de bozulmaz). Ayrıntı ve gerekçeler README.md.

Doku (görüntü, kural değil): olasılık alanları sabit tohumlu, çok ölçekli gürültüyle hafifçe bükülür (sınırlar il
sınırının düz çizgisini izlemesin) ve aile başına bir yoğunlaşma alanıyla çarpılır (cevher bölgeleri gerçekte kümelenir;
bant düz renkli şerit değil, kümeler ve boşluklar olur). Alan üç tonla boyanır: çekirdek, orta, kenar.

Girdi: data/kaya_veri.png ve data/kaya.json (ince ızgara ~0,033°, ana kaya, il, yüzey çökel türü), data/yukseklik.png
(ince yükseklik, kaya_taslak.py'deki ölçekle), uretim/buzul/_iklim_bugun025.npz (aylık sıcaklık ve yağış),
uretim/buzul/_izler.npz (son buzul çağı buzu), data/su.json (nehirler, uretim/ortak/yasam.py).

Çıktı (data/):
  maden.png         yakın görünüm, paletli: 0 deniz, 1 belirgin maden ili yok, aile başına üç ton (çekirdek, orta, kenar)
  maden_genel.png   uzak görünüm: aynı renkler, yumuşatılmış ve küçük parçaları ayıklanmış (bitki ve görünüm gibi)
  maden_veri.png    R = aile kodu (maden.json aileler anahtarı), G = olasılık × 200
  maden.json        kesit, aileler (tonlarıyla), türler, yataklar (noktalar), damarlar (çizgiler), paylar
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
import yasam  # noqa: E402

KOK = _Y.KOK
BURASI = os.path.dirname(os.path.abspath(__file__))
R_KM = 6371.0
TOHUM = 2026

# Kaya grupları (data/kaya.json gruplar, 1'den; kaya_veri.png R = grup)
GRUPLAR = ("kalkan", "kok", "granit", "eskikiv", "kivrim", "karbonat", "mermer", "ortu", "molas", "tuz",
           "bazalt", "yay", "yarik", "yesiltas", "ofiyolit", "aluvyon")

# İllerin maden açısından ortamı (hikâyeden, girdi/tektonik/HIKAYE.md ve data/kaya.json "ne"):
#   ortam: kalkan (Arkeen), orojen, genc_yay, eski_yay, havza, platform, yarik, tasma (taşkın bazaltı), dikis
#   yas: ilin ana olayının yaşı (MYÖ)
IL_ORTAM = {
    "Ulu Dağlar": ("orojen", 1100), "Ak Kalkan": ("kalkan", 3400), "Ak güney platformu": ("platform", 1850),
    "Orta yay kökü (1'in güney kenarı)": ("eski_yay", 380), "Ata kenarı tortulları": ("platform", 600),
    "Mavi Dağlar": ("orojen", 430), "Kaynak Sırası": ("orojen", 2000), "Çanak Sıraları": ("dikis", 30),
    "Uzak Sıra": ("dikis", 28), "Tuzak Çanağı": ("tasma", 252), "Kum Havzası": ("havza", 28),
    "Boz Kalkan": ("kalkan", 3100), "Derin Göl Yarığı": ("yarik", 30), "Şerit Yaylası": ("eski_yay", 205),
    "Mor Sıradağları": ("orojen", 50), "Mor Ön Ovası": ("havza", 42), "Kızıl kuzey platformu": ("platform", 1800),
    "Kızıl kenar kuşağı (güney)": ("orojen", 1800), "Kızıl Basamaklar": ("tasma", 66), "Doğu Yay Dağları": ("genc_yay", 60),
    "Güney omzu": ("yarik", 9), "Köprü Dağları": ("orojen", 55), "Batı Körfezi tuzları": ("havza", 125),
    "Köz kıvrım kuşağı": ("orojen", 320), "Köz ön ülke havzası": ("havza", 305), "Köz Masifleri": ("orojen", 300),
    "Batı kıyısı (Batı yarığı)": ("yarik", 195), "Köz mikro kıtası (güney)": ("orojen", 345), "Sarı yayı": ("genc_yay", 14),
    "Sarı Sıradağları": ("orojen", 8), "Sarı Ön Havzası": ("havza", 8), "Ada (6)": ("genc_yay", 10),
    "Uzun Yarımada Sırtı": ("orojen", 6),
}
ARKEEN = ("Ak Kalkan", "Boz Kalkan", "Tuzak Çanağı")   # kalkan ana kayası 2,5 milyar yıldan yaşlı (Kır Çekirdeği Tuzak'ın altında)


# Yatak türleri: kod → (ad, aile, metaller, cevher mineralleri, süreç, Dünya örneği, 17. yy durumu, 17. yy notu, yoğunluk)
# 17. yy alanları (2 işlenir, 1 kısmen, 0 bilinmez; MADEN.md §12) araştırma kaydıdır; uygulamada gösterilmez (sahibi,
# 17 Aralık: "modern-17.yy ayrımına gerek yok").
# yoğunluk: olasılığı 1 olan 10.000 km² başına beklenen yatak (simge) sayısı
TURLER = {
    "porfiri": ("Porfiri bakır", "yay", "bakır, molibden, altın", "kalkopirit, bornit, molibdenit",
                "Dalma zonunun üstündeki yay magmasının sığ sokulumu çevresinde sıcak suyun kayaya yaydığı ince damarcıklar; "
                "büyük, düşük tenörlü kütle.", "Bingham Canyon (ABD), Chuquicamata (Şili); Türkiye'de Halilağa (Çanakkale)",
                1, "Yalnız yükseltgenmiş ve zenginleşmiş üst zon işlenir; düşük tenörlü ana kütle açık ocak ister (20. yüzyıl).", 1.2),
    "supergen": ("Zenginleşmiş bakır (süperjen)", "yay", "bakır", "kalkosin, malakit, azurit, kuprit",
                 "Kurak iklimde porfirinin üst kısmı yükseltgenir; bakır yeraltı su tablasına süzülüp zengin bir örtü olarak çöker, "
                 "üstte demirli şapka kalır.", "Atacama (Şili) yatakları; Rio Tinto'nun üst zonu (İspanya)",
                 2, "Zengin ve sığ; yeşil malakit ve demirli şapka yüzeyden görünür.", 0.0),
    "epitermal": ("Epitermal altın ve gümüş", "yay", "altın, gümüş, cıva", "doğal altın, elektrum, arjantit, zinober",
                  "Yay volkanlarının altında yüzeye yakın (1-2 km) sıcak su damarları; porfirinin sığ ucu. Genç yaylarda "
                  "korunur, yaşlılarda aşınıp gider.", "Comstock (ABD), Potosí'nin gümüşü (Bolivya); Türkiye'de Ovacık (İzmir)",
                  2, "Yüzeyde görünen zengin damar; 1554'ten beri civalı amalgamla düşük tenörlü gümüş de işlenir.", 1.8),
    "skarn": ("Temas yatağı (skarn)", "skarn", "demir, bakır, çinko, kurşun (tungsten, molibden)",
              "manyetit, kalkopirit, sfalerit, galen, şelit", "Magma kireçtaşına sokulunca temas zonunda kireçtaşı metalce "
              "zengin silikatlara ve cevhere dönüşür.", "Divriği demiri (Sivas); Ely (ABD)",
              2, "Demir, bakır, kurşun ve çinko işlenir; tungsten ve molibden tanınmıyor (1781-1783).", 1.6),
    "vms": ("Masif sülfür (ofiyolit, Kıbrıs türü)", "ofiyolit", "bakır, çinko, altın, gümüş", "pirit, kalkopirit, sfalerit",
            "Okyanus tabanındaki sıcak su çıkışlarında çöken sülfür yığını; dağ oluşumuyla ofiyolitle birlikte karaya taşınır.",
            "Kıbrıs (bakırın adını aldığı ada), Ergani (Diyarbakır)", 1,
            "Yüzeydeki demirli şapka (gossan) ve üst kısım işlenir; derin masif sülfür su altında kalır.", 1.4),
    "kromit": ("Kromit (podiform)", "ofiyolit", "krom", "kromit",
               "Ofiyolitin manto kesiminde, eriyiğin peridotitle tepkimesinden doğan kromit merceği.",
               "Guleman (Elazığ), Kef (Fethiye); Kempirsay (Kazakistan)", 0, "Krom 1797'de tanındı; 17. yüzyılda değersiz.", 1.6),
    "orojenik_au": ("Damar altını (orojenik)", "altin", "altın", "doğal altın (kuvars damarında), arsenopirit",
                    "Dağ oluşumu sırasında kabuğun derininden yükselen sıcak su, yeşil şist kuşaklarında kuvars damarına altın "
                    "bırakır.", "Kalgoorlie (Avustralya), Abitibi (Kanada); Bendigo (Avustralya)",
                    2, "Kuvars damarı yüzeyde görünür; aşınmasından plaser doğar.", 1.6),
    "algoma": ("Yeşil taş demiri (Algoma türü)", "altin", "demir", "manyetit, hematit (bantlı)",
               "Arkeen volkanik kuşaklarında deniz tabanında çöken bantlı demir ve çört.", "Abitibi kuşağı (Kanada); Temagami",
               2, "Yüzeydeki zengin kesim işlenir.", 0.5),
    "kalay": ("Granit kalayı", "kalay", "kalay, tungsten", "kasiterit, volframit",
              "Tortul kökenli (peralüminli) granitin tepesinde, soğuyan magmanın sıvısı damar ve greisen bırakır.",
              "Cornwall (İngiltere), Erzgebirge (Almanya-Çekya)", 2,
              "Kalay işlenir (tunç ve kalaylı kap için); tungsten tanınmıyor, volfram cevheri atılır.", 1.6),
    "pegmatit": ("Pegmatit", "kalay", "mika, değerli taş (lityum, tantal, sezyum)", "muskovit, beril, turmalin, spodümen",
                 "Granitin son kristallenen, iri taneli sıvısı; nadir elementleri toplar.", "Kings Mountain (ABD), Tanco (Kanada)",
                 1, "Mika ve değerli taş işlenir; lityum ve tantal değersiz.", 0.8),
    "mvt": ("Kurşun ve çinko (karbonat içinde)", "pbzn", "kurşun, çinko, gümüş", "galen, sfalerit",
            "Dağ kuşağının sıkıştırdığı havza tuzlu suyu platform kireçtaşının içine kurşun ve çinko bırakır (Mississippi "
            "Vadisi türü).", "Mississippi Vadisi (ABD), Silezya (Polonya); Keban (Elazığ)",
            2, "Kurşun ve gümüşü işlenir; çinko metal olarak bilinmez, cevheri (kalamin) pirinç için kullanılır.", 1.0),
    "sedex": ("Kurşun ve çinko (kırıntılı havzada)", "pbzn", "kurşun, çinko, gümüş", "galen, sfalerit, pirit",
              "Yarık havzasının tabanına sızan metalce zengin tuzlu su, organik çamurda çöker.",
              "Rammelsberg (Almanya), Mount Isa (Avustralya)", 2, "Rammelsberg 10. yüzyıldan beri işlenir.", 0.8),
    "tortul_cu": ("Tortul bakır (Kupferschiefer)", "tortul_cu", "bakır, gümüş, kobalt", "kalkosin, bornit, kalkopirit",
                  "Kızıl kumtaşından süzülen oksitli tuzlu su, üstteki organik şeylin sınırında bakırı bırakır; tuz katmanları "
                  "sıvıyı besler.", "Mansfeld (Almanya), Lubin (Polonya), Afrika Bakır Kuşağı",
                  2, "İnce bakırlı şeyl katmanı işlenir (Mansfeld, 16. yüzyıl).", 1.0),
    "tuz": ("Kaya tuzu", "tuz", "tuz, alçı (potas)", "halit, alçıtaşı, silvin",
            "Kurak iklimde kapalı havzada buharlaşan denizden çöken tuz katmanı.", "Wieliczka (Polonya), Hallstatt (Avusturya); "
            "Çankırı tuz mağarası", 2, "Kaya tuzu işlenir; potas değersiz.", 0.8),
    "tuzla": ("Tuzla (göl tuzu)", "tuz", "tuz, soda", "halit, trona",
              "Bugünkü kurak iklimde kapalı gölün ya da çukurun buharlaşmasıyla biriken tuz.", "Tuz Gölü (Konya-Aksaray)",
              2, "Yüzeyden toplanır.", 0.0),
    "komur": ("Taşkömürü", "komur", "kömür", "taşkömürü",
              "Sıcak nemli bataklık turbası havza çöktükçe gömülür, ısı ve basınçla kömürleşir.",
              "Ruhr (Almanya), Galler; Zonguldak", 2, "Yüzeye çıkan ve sığ damarlar işlenir; odun pahalılaştıkça yayılır.", 1.0),
    "petrol": ("Petrol ve gaz", "petrol", "petrol, gaz", "",
               "Organik çamur gömülüp ısınınca petrol olur, kumtaşı ya da kireçtaşında birikir; tuz örtüsü kaçmasını önler.",
               "Basra Körfezi havzası, Kuzey Denizi; Batman", 1, "Yalnız zift ve katran sızıntısı toplanır.", 0.6),
    "nikel": ("Nikel, bakır, platin (sülfür)", "nikel", "nikel, bakır, platin grubu, kobalt", "pentlandit, kalkopirit, pirotin",
              "Taşkın bazaltını besleyen magma, alttaki tuzlu tortuldan kükürt alınca sülfür sıvısı ayrışır ve derin fay "
              "boyunca sokulumlarda toplanır. VARSAYIM: Tuzak Çanağı'nın altında ince tuzlu platform örtüsü (MADEN.md §11).",
              "Norilsk (Rusya), Sudbury (Kanada)", 1, "Bakır işlenir; nikel (1751) ve platin (~1741) tanınmıyor.", 1.6),
    "bif": ("Bantlı demir havzası (Superior türü)", "bif", "demir", "hematit, manyetit (bantlı)",
            "Oksijenlenme döneminde (~2400-1900 MYÖ) kalkan kıyısındaki sığ denizde çöken bantlı demir; sonra yay eklenmesiyle "
            "kıvrılmış. VARSAYIM: Ak Kalkan'ın güney kenarı (sahibinin seçimi; hikâyede yok, MADEN.md §11).",
            "Lake Superior (ABD), Hamersley (Avustralya), Kiruna'nın çevresi", 2, "Yüzeydeki zengin demir cevheri işlenir.", 1.4),
    "kimberlit": ("Kimberlit (elmas)", "elmas", "elmas", "elmas, piroп granat", "", "", 0, "", 0.0),
    "boksit": ("Boksit", "laterit", "alüminyum", "gibsit, böhmit",
               "Sıcak, yağışlı iklimde uzun süre ayrışan kayadan silis yıkanır, alüminyum oksit kalır; düz, iyi drene "
               "platolarda kalın.", "Fouta Djallon (Gine), Weipa (Avustralya); Seydişehir (Konya)",
               0, "Alüminyum 1825'te tanındı; 17. yüzyılda değersiz (laterit yer yer demir cevheri ve yapı taşı).", 0.6),
    "ni_laterit": ("Nikel lateriti", "laterit", "nikel, kobalt", "garnierit, nikelli goetit",
                   "Ofiyolitin peridotiti sıcak nemli iklimde ayrışınca nikel aşağıda saprolitte toplanır.",
                   "Yeni Kaledonya, Sulawesi; Çaldağ (Manisa)", 0, "Nikel 1751'de tanındı.", 1.6),
    "plaser_au": ("Plaser altın", "plaser", "altın", "doğal altın", "Altın damarının aşınmasıyla nehre taşınan ağır taneler, "
                  "akışın yavaşladığı yerde çakılda birikir.", "Klondike (Kanada), Sakarya ve Paktolos (Gediz) kumları",
                  2, "Tavayla ve oluklarla yıkanır; en eski ve en kolay altın.", 0.7),
    "plaser_sn": ("Dere kalayı", "plaser", "kalay", "kasiterit", "Granit kalayının aşınmasıyla dere çakılında biriken ağır kasiterit.",
                  "Cornwall'ın dere kalayı, Malaya", 2, "Dere yatağından yıkanır (Cornwall'da 'streaming').", 0.7),
    "plaser_el": ("Plaser elmas", "plaser", "elmas", "elmas", "Kimberlitin aşınmasıyla nehre taşınan elmas.",
                  "Golconda (Hindistan), Minas Gerais (Brezilya)", 2, "Nehir çakılından toplanır (Golconda).", 0.3),
    "bataklik_fe": ("Bataklık demiri", "bataklik", "demir", "limonit (goetit)",
                    "Demirli yeraltı suyu bataklıkta yüzeye çıkınca yükseltgenip limonit yumruları bırakır; serin nemli ovalarda.",
                    "İsveç ve Finlandiya'nın bataklık cevheri", 2, "Köylü demirinin kaynağı; düşük teknikle eritilir.", 0.8),
}
# kimberlit: tek tanım burada (sözlükte yer tutucu)
TURLER["kimberlit"] = ("Kimberlit (elmas)", "elmas", "elmas", "elmas, pirop granat",
                       "Derin mantodan (150 km+) hızla yükselen magma borusu; elmas ancak 2,5 milyar yıldan yaşlı kalkanların "
                       "kalın kökünde kararlı (Clifford kuralı).", "Kimberley (Güney Afrika), Mir (Rusya)",
                       0, "Boru 19. yüzyılda bulundu; 17. yüzyılda yalnız nehirdeki elmas (plaser) toplanır.", 0.25)

# Aileler (alan ve simge rengi): kod → (ad, renk, açıklama). Sıra: lejant sırası.
# Renkler (17 Aralık, sahibi: "Renkleri daha uygun yapalım") maden haritalarının alışılmış eşleşmesine göre: altın sarı,
# bakır turuncu, tortul bakır malakit yeşili, krom ve ofiyolit serpantin yeşili, kurşun gri, kalay mor, demir hematit
# kırmızısı, kömür siyah, petrol kahve, tuz buz mavisi, boksit pas rengi; aynı tonlar komşu ailelere verilmedi.
AILELER = {
    "yay": ("Porfiri ve epitermal: bakır, altın, gümüş", (224, 112, 48), "Genç volkan yaylarının porfiri bakırı ve epitermal altın-gümüşü."),
    "skarn": ("Temas yatakları", (196, 72, 132), "Granit ya da yay magmasının kireçtaşına değdiği temas zonu."),
    "ofiyolit": ("Ofiyolit: krom, bakır", (52, 110, 74), "Karaya taşınmış okyanus kabuğu: kromit ve masif sülfür."),
    "altin": ("Damar altını", (226, 178, 24), "Yeşil şist kuşaklarının ve dağ kuşaklarının altın damarları; yeşil taş demiri."),
    "kalay": ("Kalay ve tungsten", (118, 88, 190), "Granit tepesinde kalay ve tungsten; pegmatit."),
    "pbzn": ("Kurşun ve çinko", (122, 128, 140), "Havza tuzlu suyunun kireçtaşına ya da yarık çamuruna bıraktığı kurşun ve çinko."),
    "tortul_cu": ("Tortul bakır", (46, 158, 128), "Kızıl kumtaşı ile organik şeyl sınırındaki bakır (malakit yeşili)."),
    "tuz": ("Tuz", (168, 206, 224), "Eski tuz havzaları ve bugünkü tuzlalar."),
    "komur": ("Kömür", (48, 46, 46), "Karbon dönemi benzeri bataklık havzasının kömürü."),
    "petrol": ("Petrol ve gaz", (112, 78, 46), "Organik çamurlu, tuz örtülü havzalar."),
    "nikel": ("Nikel, bakır, platin", (64, 112, 176), "Taşkın bazaltının derin fay boyunca sülfür sokulumları (VARSAYIM)."),
    "bif": ("Bantlı demir", (156, 44, 44), "Oksijenlenme döneminin bantlı demiri (VARSAYIM)."),
    "elmas": ("Kimberlit (elmas)", (150, 206, 236), "Yaşlı kalkanlarda elmaslı kimberlit boruları."),
    "laterit": ("Laterit: boksit, nikel", (182, 98, 58), "Sıcak yağışlı iklimde ayrışma örtüsü."),
    "plaser": ("Plaser: altın, kalay, elmas", (236, 214, 120), "Nehir çakılında biriken ağır taneler."),
    "bataklik": ("Bataklık demiri", (132, 108, 58), "Serin nemli ovaların limonit yumruları."),
}
AILE_SIRA = list(AILELER)
# alanın önceliği (eşit olasılıkta önce gelen kazanır): küçük ve özgül aileler önce
ONCELIK = ["nikel", "kalay", "skarn", "ofiyolit", "yay", "tortul_cu", "bif", "altin", "pbzn", "komur", "petrol", "tuz",
           "laterit", "plaser"]
# alanı çizilmeyen, yalnız simgesi olan aileler: kimberlit (boru birkaç yüz metre), bataklık demiri (her serin nemli ovada
# dağınık, düşük tenörlü; alan olarak kuzey ovalarının nehir ağını kaplıyordu, maden ili değil)
YALNIZ_SIMGE = ("elmas", "bataklik")
ESIK = 0.35   # alanın çizildiği en düşük olasılık
# boş zemin (maden ili yok): 18 Aralık açık gri (sahibi: "belli birşey olmayan yerler şuan beyaz, çok göz alıyor"; görselle
# seçti: "B: Açık gri", 150; sonra "Bir ton daha karart"). Ailelerin kenar tonları önceki krem zemine karışır (TON_ZEMIN), renkleri değişmedi.
BOS_RENK = (128, 128, 126)
TON_ZEMIN = (232, 228, 219)
TON = (0.0, 0.32, 0.58)   # çekirdek, orta, kenar: TON_ZEMIN'e karışma payı
# damar tipi yataklar (Damarlar görünümü): tür → (uzunluk medyanı km, doğrultu sapması derece, yoğunluk / 10.000 km²)
# Doğrultu: orojenik altın kayma zonlarıyla dağ kuşağına koşut (sapma küçük); epitermal ve kalay damarları fay ve granit
# tavanı denetiminde daha dağınık; pegmatit dayklarında doğrultu zayıf. Uzunluk harita ölçeğinde damar kuşağıdır
# (tek damar 0,1-3 km; bir lode sistemi 10-40 km; Mother Lode kuşağı ~190 km).
DAMAR = {"orojenik_au": (20.0, 12, 5.0), "epitermal": (10.0, 35, 6.0), "kalay": (12.0, 30, 4.5), "pegmatit": (6.0, 55, 3.0)}


def gurultu(shape, sigmalar, tohum):
    """Çok ölçekli, sabit tohumlu yumuşak gürültü; ortalama 0, std 1."""
    rng = np.random.default_rng(tohum)
    g = np.zeros(shape, np.float32)
    for k, s in enumerate(sigmalar):
        a = ndimage.gaussian_filter(rng.standard_normal(shape).astype(np.float32), s, mode="wrap")
        g += a / (a.std() + 1e-9) / (k + 1)
    return (g - g.mean()) / (g.std() + 1e-9)


def ss(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def oku():
    """İnce ızgara: kaya katmanının uygulama haritasıyla aynı (data/kaya_veri.png, kesit data/kaya.json)."""
    KJ = json.load(open(os.path.join(_Y.DATA, "kaya.json"), encoding="utf-8"))
    V = np.array(Image.open(os.path.join(_Y.DATA, "kaya_veri.png")))
    h, w = V.shape[:2]
    K = KJ["kesit"]
    lat = K[3] - (np.arange(h) + 0.5) * (K[3] - K[1]) / h
    lon = K[0] + (np.arange(w) + 0.5) * (K[2] - K[0]) / w
    grup = V[..., 0].astype(np.int16) - 1          # -1 deniz
    il = V[..., 1].astype(np.int16) - 1
    ortu = np.where(V[..., 2] >= 200, V[..., 2].astype(np.int16) - 200, 0)
    kara = grup >= 0
    # ince yükseklik (kaya_taslak.py ile aynı ölçek: karekök kodlu, kaba tuvalin kara medyanıyla eşlenir)
    B = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    hm = json.load(open(os.path.join(_Y.GIRDI, "dunyam.json"), encoding="utf-8"))["heightmap"]
    Image.MAX_IMAGE_PIXELS = None
    Y = np.array(Image.open(os.path.join(_Y.DATA, "yukseklik.png"))).astype(np.float32)
    FH, FW = Y.shape
    r0 = int(round((B[3] - K[3]) / (B[3] - B[1]) * FH)); c0 = int(round((K[0] - B[0]) / (B[2] - B[0]) * FW))
    Yf = Y[r0:r0 + h, c0:c0 + w]
    G = np.array(Image.open(os.path.join(_Y.GIRDI, "dunyam_heightmap.png"))).astype(np.float32)
    ny, nx = G.shape
    gi = np.clip(((90 - lat) / 180 * ny).astype(int), 0, ny - 1)
    gj = np.clip(((lon + 180) / 360 * nx).astype(int), 0, nx - 1)
    sl = float(hm["sea_level_value"])
    zg = (G[gi][:, gj] - sl) / (65535 - sl) * float(hm["max_elev_m"])
    sec = kara & (zg > 300)
    ust = np.median(zg[sec] / np.maximum(Yf[sec] / 255, 1e-3) ** 2)
    z = np.where(kara, (Yf / 255) ** 2 * ust, 0).astype(np.float32)
    return KJ, lat, lon, grup, il, ortu, kara, z


def iklim(lat, lon):
    """Aylık sıcaklık ve yağış, 0,25° ızgaradan ince ızgaraya iki doğrusal."""
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    la, lo = d["lat"], d["lon"]
    fi = (lat - la[0]) / (la[1] - la[0]); fj = (lon - lo[0]) / (lo[1] - lo[0])
    FI, FJ = np.meshgrid(fi, fj, indexing="ij")

    def ara(a):
        return ndimage.map_coordinates(a, [FI, FJ], order=1, mode="nearest")
    T = np.stack([ara(d["T"][m]) for m in range(12)])
    P = np.stack([ara(d["P"][m]) for m in range(12)])
    return T.min(0), T.max(0), P.sum(0), P.min(0)


def buz_son(lat, lon):
    d = np.load(_Y.U("buzul", "_izler.npz"))
    la, lo = d["lat"], d["lon"]
    i = np.clip(np.round((lat - la[0]) / (la[1] - la[0])).astype(int), 0, len(la) - 1)
    j = np.clip(np.round((lon - lo[0]) / (lo[1] - lo[0])).astype(int), 0, len(lo) - 1)
    return d["ortu"][np.ix_(i, j)]


def main():
    KJ, lat, lon, grup, il, ortu, kara, z = oku()
    H, W = grup.shape
    dy = np.radians(abs(lat[1] - lat[0])) * R_KM
    dx = np.radians(abs(lon[1] - lon[0])) * R_KM * np.cos(np.radians(lat))[:, None]
    dxo = float(np.radians(abs(lon[1] - lon[0])) * R_KM * np.cos(np.radians(np.mean(lat))))
    aw = np.cos(np.radians(lat))[:, None] * kara

    IL_AD = {int(k) - 1: v["ad"] for k, v in KJ["iller"].items()}
    eksik = set(IL_AD.values()) - set(IL_ORTAM)
    assert not eksik, "IL_ORTAM'da olmayan il: %s" % eksik
    ILN = {v: k for k, v in IL_AD.items()}
    A = {g: grup == i for i, g in enumerate(GRUPLAR)}

    def IL(ad):
        return il == ILN[ad]

    def ORT(*o):
        return np.isin(il, [k for k, v in IL_AD.items() if IL_ORTAM[v][0] in o])

    def uzak(m):
        """km olarak m'ye uzaklık (doğu-batı adımı ortalama enlemde; ~±15 % hata, kurallar için yeter)."""
        if not m.any():
            return np.full(m.shape, 1e9, np.float32)
        return ndimage.distance_transform_edt(~m, sampling=(dy, dxo)).astype(np.float32)

    Tmin, Tmax, Pyil, Pmin = iklim(lat, lon)
    rel = ndimage.maximum_filter(z, 7) - ndimage.minimum_filter(z, 7)      # ~25 km'de yerel rölyef (m)
    buz = buz_son(lat, lon)
    ns = yasam.nehir_sinifi(lat, lon, (H, W))
    yas = np.zeros((H, W), np.float32)
    for k, v in IL_AD.items():
        yas[il == k] = IL_ORTAM[v][1]

    F = {}   # aile → olasılık; T → tür olasılığı (simgeler için)
    T = {}
    # --- genç yay: porfiri + epitermal (+ kurakta süperjen). Korunma: yaş (MYÖ) büyüdükçe azalır (Kesler ve Wilkinson)
    yay_il = ORT("genc_yay", "eski_yay")
    korunma = np.exp(-yas / 120.0)
    T["porfiri"] = (A["yay"] & yay_il) * np.maximum(korunma, 0.25)
    T["epitermal"] = (A["yay"] & yay_il) * np.exp(-yas / 40.0)
    F["yay"] = np.maximum(T["porfiri"], T["epitermal"])
    # --- skarn: granit ya da yay magması kireçtaşına (mermere) 8 km'den yakın; kontağın iki yanı
    kirec = A["karbonat"] | A["mermer"]
    magma = A["granit"] | A["yay"]
    T["skarn"] = (((kirec & (uzak(magma) < 8)) | (magma & (uzak(kirec) < 8)))).astype(np.float32)
    F["skarn"] = T["skarn"]
    # --- ofiyolit: kromit ve Kıbrıs türü masif sülfür
    T["kromit"] = A["ofiyolit"].astype(np.float32)
    T["vms"] = A["ofiyolit"].astype(np.float32)
    F["ofiyolit"] = T["kromit"]
    # --- damar altını: yeşil taş (Arkeen kuşakları) ve orojen içinde granite 25 km'den yakın şist-fliş kuşakları
    sist = (A["eskikiv"] | A["kivrim"] | A["kok"]) & ORT("orojen")
    T["orojenik_au"] = np.maximum(A["yesiltas"] * 1.0, (sist & (uzak(A["granit"]) < 25)) * 0.6)
    T["algoma"] = A["yesiltas"] & np.isin(il, [ILN[a] for a in ARKEEN])
    T["algoma"] = T["algoma"].astype(np.float32)
    F["altin"] = T["orojenik_au"]
    # --- granit kalayı: Fanerozoyik çarpışma granitleri güçlü (Köz Masifleri), yaşlı granitler aşınmış kök
    gr_or = A["granit"] & ORT("orojen")
    T["kalay"] = gr_or * np.where(yas <= 500, 1.0, 0.4)
    T["pegmatit"] = gr_or * np.where(yas <= 500, 0.6, 0.8)
    F["kalay"] = T["kalay"]
    # --- kurşun-çinko: MVT = platform kireçtaşı, 200 km içinde dağ kuşağı (havza suyunu süren sıkışma);
    #     SEDEX = yarık ilinin tortul havzası
    orojen = ORT("orojen")
    T["mvt"] = (A["karbonat"] & ~orojen) * ss(uzak(orojen), 200, 40) + (A["karbonat"] & orojen) * 0.5
    T["sedex"] = (ORT("yarik") & (A["ortu"] | A["molas"] | A["kivrim"] | A["tuz"])) * 0.8
    F["pbzn"] = np.maximum(T["mvt"], T["sedex"])
    # --- tortul bakır: tuz grubunun (kızıl kumtaşı ve kaya tuzu) başka tortulla değdiği 12 km'lik kenar (redoks sınırı)
    tortul = A["ortu"] | A["molas"] | A["karbonat"] | A["kivrim"]
    T["tortul_cu"] = ((A["tuz"] & (uzak(tortul) < 12)) | (tortul & (uzak(A["tuz"]) < 6))).astype(np.float32)
    F["tortul_cu"] = T["tortul_cu"]
    # --- tuz: tuz grubunun içi ve bugünkü tuzla (yüzey türü 6 göl ve tuzla, kurak iklimde)
    T["tuz"] = (A["tuz"] & (uzak(~A["tuz"] & kara) >= 12)).astype(np.float32)
    T["tuzla"] = ((ortu == 6) & (Pyil < 600)).astype(np.float32)
    F["tuz"] = np.maximum(T["tuz"], T["tuzla"])
    # --- kömür: Köz ön ülke havzasının kömürlü dizisi, kıvrım kuşağına 150 km içinde açıkta (cephe yakını kalkmış;
    #     uzakta genç örtünün altında derin)
    kom_il = IL("Köz ön ülke havzası")
    T["komur"] = (kom_il & (A["ortu"] | A["molas"])) * ss(uzak(IL("Köz kıvrım kuşağı")), 220, 120)
    F["komur"] = T["komur"]
    # --- petrol: 180 MYÖ organik çamur ve tuz (Batı kıyısı), Batı Körfezi tuzları, Sarı Ön Havzası'nın dağ önü
    #     (Zagros gibi, sıradağa 250 km içinde)
    T["petrol"] = ((IL("Batı kıyısı (Batı yarığı)") | IL("Batı Körfezi tuzları")) & ~A["bazalt"] & ~A["yarik"]) * 0.9 \
        + IL("Sarı Ön Havzası") * ss(uzak(IL("Sarı Sıradağları")), 250, 60)
    F["petrol"] = T["petrol"]
    # --- nikel (VARSAYIM): Tuzak Çanağı'nda Çanak Sıraları'nın eski dikişine (derin fay) ~150 km içi (Norilsk'in
    #     sokulumları Norilsk-Kharaelakh fayının ~50 km iki yanında; ilk sürümün 70 km'si haritada ince şerit veriyordu)
    T["nikel"] = IL("Tuzak Çanağı") * ss(uzak(IL("Çanak Sıraları")), 170, 20)
    F["nikel"] = T["nikel"]
    # --- bantlı demir havzası (VARSAYIM): Ak güney platformunun Ak Kalkan'a ~140 km içi (Hamersley havzası ~400 km,
    #     Superior'un demir kuşakları 100-200 km genişlikte bir şeritte) ve kalkanın platforma ~100 km'lik kenarı (Hamersley
    #     dizisi Pilbara kalkanının üstünde durur; platform ili tek başına haritada ince şerit veriyordu)
    T["bif"] = IL("Ak güney platformu") * ss(uzak(IL("Ak Kalkan")), 140, 30) \
        + IL("Ak Kalkan") * ss(uzak(IL("Ak güney platformu")), 110, 20)
    F["bif"] = T["bif"]
    # --- kimberlit: Arkeen kalkan ana kayası (simge; alan çizilmez)
    T["kimberlit"] = (A["kalkan"] & np.isin(il, [ILN[a] for a in ARKEEN])).astype(np.float32)
    # --- laterit: en soğuk ay 15-18 °C üstü, yıllık yağış 1000-1600 mm rampa, aşırı engebeli olmayan (rölyef 700-300 m
    #     rampa) kara; alüminyumca zengin ana kaya (bazalt, kalkan, granit, gnays) boksit, ofiyolit nikel lateriti.
    #     Gerçek Dünya'da sınandı (gercek_sina.py, README.md): iklim terimi MRDS laterit boksit ve nikel lateriti
    #     noktalarının %64'ünü kara alanının %22'sinde yakalıyor (2,9 kat); ilk taslaktaki "yükseklik > 60-200 m" (iyi
    #     drenaj) terimi kıyı lateritlerini (Weipa, Boké) dışarıda bırakıp isabeti %41'e düşürdü, kaldırıldı; rölyef
    #     terimi kaldıraç eklemedi, gevşetildi.
    trop = ss(Tmin, 15, 18) * ss(Pyil, 1000, 1600) * ss(rel, 700, 300) * ss(z, 0, 30)
    al = A["bazalt"] | A["kalkan"] | A["granit"] | A["kok"] | A["yarik"]
    T["boksit"] = trop * (al & (ortu == 0))
    T["ni_laterit"] = trop * A["ofiyolit"]
    F["laterit"] = np.maximum(T["boksit"], T["ni_laterit"])
    # --- plaser: nehir hücresi, kaynağa (altın, kalay, kimberlit) 180 km içinde, rölyef azalmış (< 900 m), son buzul
    #     örtüsünün dışında (buz kazır ve gömer; Klondike buzdan kurtulduğu için zengin)
    # nehir koridoru: tek hücrelik çizgi değil, akarsuyun taşkın ve teras çakılı (yan derelerle) ~10-20 km genişlikte;
    #     büyük nehirde geniş (sınıf 1-3)
    #     yalnız orta ve büyük nehirler (sınıf ≥ 2): akış yavaşlayıp çakılın biriktiği yer; küçük dereler haritada
    #     dallanan bir ağ çiziyordu
    nehir = np.clip(ndimage.gaussian_filter((ns >= 2).astype(np.float32), 3.5) * 4.0, 0, 1)
    acik = (~buz) * ss(rel, 1200, 500)
    kaynak = {"plaser_au": (T["orojenik_au"] > 0.5) | (T["epitermal"] > 0.3),
              "plaser_sn": T["kalay"] > 0.5, "plaser_el": T["kimberlit"] > 0.5}
    for t, m in kaynak.items():
        T[t] = nehir * acik * ss(uzak(m), 180, 25)
    T["plaser_el"] *= 0.8
    F["plaser"] = np.maximum.reduce([T["plaser_au"], T["plaser_sn"], T["plaser_el"]])
    # --- bataklık demiri: serin nemli (en sıcak ay 10-22 °C, en soğuk < 5 °C, yağış > 500 mm), düz (rölyef < 120 m),
    #     gevşek örtü (alüvyon, buzul çökeli, karışık ova) ve nehir ya da göl yakını
    serin = ss(Tmax, 9, 12) * (1 - ss(Tmax, 21, 24)) * (1 - ss(Tmin, 3, 6)) * ss(Pyil, 450, 600)
    T["bataklik_fe"] = serin * ss(rel, 200, 80) * np.isin(ortu, [1, 4, 7]) * (uzak(ns > 0) < 20)
    F["bataklik"] = T["bataklik_fe"]
    # --- süperjen zenginleşme: porfiri × yarı kurak ve kurak (yağış < 600 mm); ayrı simge türü
    T["supergen"] = T["porfiri"] * (1 - ss(Pyil, 450, 700))

    for k in list(F):
        F[k] = np.where(kara, F[k], 0).astype(np.float32)
    for k in list(T):
        T[k] = np.where(kara, T[k], 0).astype(np.float32)

    # --- doku: bükme (sınırlar düz çizgi olmasın) ve aile başına yoğunlaşma alanı (kümeler ve boşluklar)
    bx = 4.0 * gurultu((H, W), (6, 16), TOHUM + 1) + 1.5 * gurultu((H, W), (1.5,), TOHUM + 2)
    by = 4.0 * gurultu((H, W), (6, 16), TOHUM + 3) + 1.5 * gurultu((H, W), (1.5,), TOHUM + 4)
    II, JJ = np.meshgrid(np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32), indexing="ij")
    koord = [II + by, JJ + bx]

    def buk(a):
        return np.where(kara, ndimage.map_coordinates(a, koord, order=1, mode="nearest"), 0).astype(np.float32)
    M = {}
    for i, a in enumerate(AILE_SIRA):
        g = gurultu((H, W), (2.5, 7, 18), TOHUM + 100 + i)
        # şerit biçimli kurallı aileler (nehir koridoru, fay kuşağı, havza kenarı) daha iri ve güçlü kümelere bölünür
        guc = 0.5 if a in ("plaser", "nikel", "bif", "komur", "petrol") else 0.32
        M[a] = np.clip(0.78 + guc * g, 0.2, 1.4).astype(np.float32)
    for a in list(F):
        F[a] = buk(F[a]) * M[a]
    tur_aile = {t: v[1] for t, v in TURLER.items()}
    for t in list(T):
        T[t] = buk(T[t]) * M[tur_aile.get(t, "yay")]

    aile_kod = {a: i + 2 for i, a in enumerate(AILE_SIRA)}      # maden.json aileler anahtarı ve maden_veri R

    def siniflandir(Fd, en_kucuk):
        st = np.stack([Fd[a] + 1e-3 * (len(ONCELIK) - i) for i, a in enumerate(ONCELIK)])
        en, deger = st.argmax(0), st.max(0)
        s = np.where(kara, 1, 0).astype(np.uint8)
        ust = kara & (deger >= ESIK)
        s[ust] = np.array([aile_kod[a] for a in ONCELIK], np.uint8)[en[ust]]
        for a in ONCELIK:
            m = s == aile_kod[a]
            lb, n = ndimage.label(m)
            if n:
                boy = ndimage.sum(m, lb, range(1, n + 1))
                s[np.isin(lb, np.nonzero(boy < en_kucuk)[0] + 1)] = 1
        return s, np.where(s >= 2, deger, 0)
    sinif, deger = siniflandir(F, 8)
    # uzak görünüm: olasılık yumuşatılıp sınıflanır, ~500 km²'den küçük parçalar ayıklanır (sade.py'nin yaptığı gibi
    # genelleştirme; renkler aynı)
    Fg = {a: np.where(kara, ndimage.gaussian_filter(F[a], 2.5), 0) for a in ONCELIK}
    sinif_g, deger_g = siniflandir(Fg, 40)

    # --- tonlar: çekirdek, orta, kenar. Yakında olasılık ve ince gürültüyle (benekli, alacalı dolgu); uzakta yalnız
    #     yumuşatılmış olasılıkla (iki ton)
    ince = gurultu((H, W), (1.4, 3), TOHUM + 7)
    v = deger + 0.08 * ince
    ton = np.where(v >= 0.85, 0, np.where(v >= 0.58, 1, 2)).astype(np.uint8)
    ton_g = np.where(deger_g >= 0.62, 0, 1).astype(np.uint8)

    def indeks(s, t):
        o = s.copy()
        m = s >= 2
        o[m] = 2 + (s[m].astype(np.int32) - 2) * 3 + t[m]
        return o.astype(np.uint8)
    yakin, genel = indeks(sinif, ton), indeks(sinif_g, ton_g)

    # --- yataklar (noktalar): her tür için olasılıktan belirlenimci örnekleme, alan ağırlıklı yoğunluk; aralık ≥ 3 hücre
    rng = np.random.default_rng(TOHUM)
    hucre_km2 = dy * dx
    adaylar = []
    for t, v_ in TURLER.items():
        yog = v_[8]
        if t == "supergen":
            continue
        p = T[t] * yog * hucre_km2 / 10000.0
        if t == "tuzla":   # tuzla: her tuz gölü ya da çukuru kümesine bir nokta
            lb, n = ndimage.label(T["tuzla"] > 0.3)
            for i in range(1, n + 1):
                rr, cc = np.nonzero(lb == i)
                if len(rr) >= 20:
                    k = len(rr) // 2
                    adaylar.append((rr[k], cc[k], t, rng.lognormal(0, 0.6)))
            continue
        rr, cc = np.nonzero(rng.random((H, W)) < p)
        for r, c in zip(rr, cc):
            tt = t
            if t == "porfiri" and rng.random() < T["supergen"][r, c] / max(T["porfiri"][r, c], 1e-6):
                tt = "supergen"
            adaylar.append((r, c, tt, rng.lognormal(0, 1.0)))
    adaylar.sort(key=lambda x: -x[3])
    dolu = np.zeros((H, W), bool)
    yataklar = []
    for r, c, t, b in adaylar:
        if dolu[max(0, r - 3):r + 4, max(0, c - 3):c + 4].any():
            continue
        dolu[r, c] = True
        boy = 1 if b < 0.6 else 2 if b < 1.6 else 3 if b < 4.0 else 4
        yataklar.append([round(float(lon[c]), 3), round(float(lat[r]), 3), t, boy, int(il[r, c]) + 1])
    yataklar.sort(key=lambda y: (y[2], y[1]))

    # --- damarlar (çizgiler): damar tipi türlerin olasılığından tohum; doğrultu yerel yapı doğrultusu (yükseklik
    #     alanının yapı tensörü: sıradağ ve kıvrım eksenine koşut), tutarlılığı düşük (düz) yerde yumuşak rastgele alan.
    #     Her tohumdan 1-4 koşut damar (kademeli, en echelon), aralık 2-5 km.
    zs = ndimage.gaussian_filter(z, 4)
    gy, gx = np.gradient(zs)
    gx, gy = gx / dxo, -gy / dy                       # doğu ve kuzey yönünde m/km
    Jxx, Jyy, Jxy = (ndimage.gaussian_filter(q, 8) for q in (gx * gx, gy * gy, gx * gy))
    egim_aci = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy)   # en dik değişimin yönü (doğudan, saat yönü tersine)
    tutarlik = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (Jxx + Jyy + 1e-6)
    rast_aci = np.pi * (0.5 + 0.5 * np.tanh(gurultu((H, W), (25,), TOHUM + 9)))
    dogrultu = np.where(tutarlik > 0.3, egim_aci + np.pi / 2, rast_aci)
    rng = np.random.default_rng(TOHUM + 50)
    damarlar = []
    tohum_yer = np.zeros((H, W), bool)
    for t, (uz, sap, yog) in DAMAR.items():
        p = T[t] * yog * hucre_km2 / 10000.0
        rr, cc = np.nonzero(rng.random((H, W)) < p)
        sira = rng.permutation(len(rr))
        for k in sira:
            r, c = rr[k], cc[k]
            if tohum_yer[max(0, r - 2):r + 3, max(0, c - 2):c + 3].any():
                continue
            tohum_yer[r, c] = True
            aci0 = dogrultu[r, c] + np.radians(rng.normal(0, sap))
            L0 = uz * rng.lognormal(0, 0.55)
            n = 1 + min(3, rng.poisson(1.0))
            aralik = rng.uniform(2.0, 5.0)
            for j in range(n):
                kay = (j - (n - 1) / 2) * aralik             # doğrultuya dik kayma (km)
                boyuna = rng.uniform(-0.3, 0.3) * L0         # kademeli kayma
                ex, ey = np.cos(aci0), np.sin(aci0)
                ox_ = boyuna * ex - kay * ey
                oy_ = boyuna * ey + kay * ex
                la = float(lat[r]) + oy_ / 111.2
                lo = float(lon[c]) + ox_ / (111.2 * np.cos(np.radians(la)))
                L = L0 * (rng.uniform(0.55, 1.0) if j else 1.0)
                # iki ucu da karada olmalı (göl ve deniz üstünde damar yok)
                uc = [(la + sg * L / 2 * ey / 111.2, lo + sg * L / 2 * ex / (111.2 * np.cos(np.radians(la)))) for sg in (-1, 1)]
                if not all(0 <= (ri := int((lat[0] - a_) / (lat[0] - lat[1]))) < H and 0 <= (ci := int((b_ - lon[0]) / (lon[1] - lon[0]))) < W
                           and kara[ri, ci] for a_, b_ in uc):
                    continue
                aci = np.degrees(aci0 + rng.normal(0, 0.08)) % 180
                kalin = 3 if L > 2.2 * uz else 2 if L > uz else 1
                damarlar.append([round(lo, 3), round(la, 3), int(round(aci)), round(float(L), 1),
                                 round(float(rng.uniform(-0.6, 0.6)), 2), t, kalin])
    damarlar.sort(key=lambda d: (d[5], -d[3]))

    # --- paylar (alan ağırlıklı, kara; yakın görünüm)
    paylar = {a: float((aw * (sinif == aile_kod[a])).sum() / aw.sum()) for a in AILE_SIRA}

    # --- yaz
    def tonlar(a):
        r = np.array(AILELER[a][1], float)
        return [[int(round(x)) for x in r * (1 - k) + np.array(TON_ZEMIN) * k] for k in TON]
    pal = [0, 0, 0] * 256
    pal[3:6] = list(BOS_RENK)
    for a in AILE_SIRA:
        for j, rk in enumerate(tonlar(a)):
            i = 2 + (aile_kod[a] - 2) * 3 + j
            pal[3 * i:3 * i + 3] = rk
    for ad, s_ in (("maden.png", yakin), ("maden_genel.png", genel)):
        im = Image.fromarray(s_, "P"); im.putpalette(pal)
        im.save(os.path.join(_Y.DATA, ad), optimize=True, transparency=0)
    for eski in ("maden_17.png", "maden_17_genel.png"):            # 17. yüzyıl görünümü kalktı (17 Aralık)
        if os.path.exists(os.path.join(_Y.DATA, eski)):
            os.remove(os.path.join(_Y.DATA, eski))
    veri = np.zeros((H, W, 3), np.uint8)
    veri[..., 0] = sinif
    veri[..., 1] = (np.clip(deger, 0, 1) * 20).round().astype(np.uint8) * 10   # 10'luk adım: dosya küçük kalır
    Image.fromarray(veri, "RGB").save(os.path.join(_Y.DATA, "maden_veri.png"), optimize=True)

    say = {t: sum(1 for y in yataklar if y[2] == t) for t in TURLER}
    dsay = {t: sum(1 for d in damarlar if d[5] == t) for t in DAMAR}
    J = dict(
        ne="Maden yatakları (uretim/maden/maden.py; araştırma belge/arastirma/MADEN.md). İller: maden ili (kuraldan, "
           "dokusu gürültüyle); yataklar ve damarlar: olasılıktan belirlenimci tohumla çekilir (yeri VARSAYIM).",
        kesit=KJ["kesit"], esik=ESIK, bos=dict(ad="Belirgin maden ili yok", renk=list(BOS_RENK)),
        aileler={str(aile_kod[a]): dict(kod=a, ad=AILELER[a][0], renk=list(AILELER[a][1]), tonlar=tonlar(a),
                                        ne=AILELER[a][2], turler=[t for t in TURLER if TURLER[t][1] == a],
                                        pay=round(paylar[a], 4), alan=a not in YALNIZ_SIMGE,
                                        yatak=sum(say[t] for t in TURLER if TURLER[t][1] == a),
                                        damar=sum(dsay.get(t, 0) for t in TURLER if TURLER[t][1] == a))
                 for a in AILE_SIRA},
        turler={t: dict(ad=v_[0], aile=aile_kod[v_[1]], metal=v_[2], mineral=v_[3], ne=v_[4], ornek=v_[5],
                        sayi=say.get(t, 0), damar=dsay.get(t, 0)) for t, v_ in TURLER.items()},
        boy_ad={"1": "küçük", "2": "orta", "3": "büyük", "4": "dev"},
        yataklar=yataklar,
        damar_alan=["lon", "lat", "doğrultu (derece, doğudan saat yönü tersine)", "uzunluk km", "kıvrım", "tür", "kalınlık"],
        damarlar=damarlar)
    with open(os.path.join(_Y.DATA, "maden.json"), "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(BURASI, "_maden_T.npz"), "wb") as fh:
        np.savez_compressed(fh, **{k: (np.clip(v_, 0, 1.27) * 200).astype(np.uint8) for k, v_ in T.items()},
                            sinif=sinif, lat=lat, lon=lon)

    print("ızgara %dx%d, yatak %d, damar %d" % (W, H, len(yataklar), len(damarlar)))
    for a in AILE_SIRA:
        print("  %-42s %%%5.2f" % (AILELER[a][0], 100 * paylar[a]))
    print("  türler:", {t: n for t, n in say.items() if n})
    print("  damarlar:", dsay)
    for ad in ("maden.png", "maden_genel.png", "maden_veri.png", "maden.json"):
        print("  %s %.0f KB" % (ad, os.path.getsize(os.path.join(_Y.DATA, ad)) / 1024))


if __name__ == "__main__":
    main()
