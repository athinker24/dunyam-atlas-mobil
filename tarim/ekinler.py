"""Ekin tablosu: 16-17. yüzyıl tarımının ekinleri ve gereksinimleri (5 Aralık).

Sahibi: "Gerçek dünya 16-17. yy teknolojisi olarak düşünüyorum genel olarak. En uygun ekin diye olsun.
İkinci ve üçüncü de olsun. Yıllar arası değişkenliğe çok gerek yok." Araştırma: tarim/ARASTIRMA.md.

Her değerin kaynağı alan adında ya da yorumda:
  ec   FAO EcoCrop (openclim/ecocrop'taki EcoCrop_DB.csv kopyası): sıcaklık TMIN, TOPMN, TOPMX, TMAX (büyüme
       dönemi ortalaması, °C), KTMP öldürücü sıcaklık, pH aralığı, kök derinliği sınıfı, drenaj. EcoCrop'un
       sıcaklıkları büyüme döneminin ortalama sıcaklığına uygulanır (Hijmans vd. 2001, DIVA-GIS EcoCrop modeli).
  gz   GAEZ v4 yöntem belgesi (Fischer vd. 2021): Ek 4-2 su katsayıları (aşama payları d1..d4 %, KcT, Ky3a çiçeklenme,
       KyT bütün döngü), Ek 4-1 döngü uzunlukları, Ek 4-4 vernalizasyon, Ek 6-7 su tutma, Ek 6-8 eğim grupları,
       Ek 6-10 nadas grupları, Tablo 5-1 ve 5-2 ıslaklık kısıtları.
  tz   FAO Sulama ve Drenaj Kitabı 29 (Ayers ve Westcot 1985) Tablo: tuz eşiği a (dS/m) ve verim kaybı b (%/dS/m),
       Maas ve Hoffman. Sayısı olmayan ekinlerde FAO'nun sınıfından (S, MS, MT, T) varsayılan (TUZ_SINIF).
  vr   varsayım: kaynakta sayı yok; gerekçe yorumda.

Döngü uzunlukları dekad (10 gün) cinsinden; model 36 dekadlık bir yılla çalışır (yıl uzunluğu gezegenden).
"""

# FAO 29 tuz sınıflarının tipik eşik ve eğimi (varsayım: sınıfın tablodaki temsilci ekinleri):
# S hassas (kuru fasulye 1.0/19), MS orta hassas (patates, mısır 1.7/12), MT orta dayanıklı (buğday 6.0/7.1),
# T dayanıklı (arpa 8.0/5.0)
TUZ_SINIF = {"S": (1.0, 19.0), "MS": (1.7, 12.0), "MT": (6.0, 7.1), "T": (8.0, 5.0)}

# Islaklık kısıt grupları (GAEZ 'b' zararlı ve hastalığın büyümeye, 'c' verim oluşumuna, 'd' işlenebilirlik etkisi).
# Değerler LGPagc gün sınıflarının orta noktalarında yüzde kayıp, düşük girdi. "serin": GAEZ Tablo A5-1.1 kışlık
# buğday (yıllık ort. > 20 °C) ve A5-1.2 (< 10 °C; arada doğrusal); "pamuk": Tablo 5-2 (tropik pamuk, düşük girdi);
# "sicak": Tablo 5-3'ün tropik mısır örneği (LGPagc 210'da 'b' %12,5) pamuk tablosunun yarısı olarak genellendi (vr);
# "nemli": nemli tropik ekinler (çeltik, manyok, yam, muz, şeker kamışı, tatlı patates): belgede tablo yok, uzun
# sezona dayanıklı oldukları için yalnız en uçta hafif kayıp (vr); "kurak_agac": zeytin, üzüm, nemde mantar
# hastalığı (vr); "hurma": hurma yağışlı ve nemli havada meyvesi çürür, kurak iklimin ekinidir (FAO, Zaid ve de Wet;
# eşikler vr).
LGP_ORTA = [0, 15, 45, 75, 105, 135, 165, 195, 225, 255, 285, 315, 347, 365, 366]
ISLAK = {
    "serin_sicak": {"b": [0, 0, 0, 0, 0, 0, 0, 0, 0, 25, 25, 25, 25, 25, 25],
                    "c": [25, 25, 25, 25, 25, 0, 0, 0, 0, 0, 0, 25, 25, 50, 50],
                    "d": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 30]},
    "serin_soguk": {"b": [0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10, 10, 10, 10],
                    "c": [10, 10, 10, 10, 10, 0, 0, 0, 0, 0, 0, 10, 10, 30, 30],
                    "d": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 30]},
    "pamuk": {"b": [0, 0, 0, 25, 25, 25, 25, 25, 25, 25, 25, 50, 50, 50, 50],
              "c": [0, 0, 0, 25, 25, 25, 25, 25, 25, 25, 50, 50, 50, 50, 50],
              "d": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 30, 30, 30]},
    "sicak": {"b": [0, 0, 0, 12.5, 12.5, 12.5, 12.5, 12.5, 12.5, 12.5, 12.5, 25, 25, 25, 25],
              "c": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 25, 25, 25, 25, 25],
              "d": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 30, 30, 30]},
    "nemli": {"b": [0] * 11 + [10, 10, 10, 10], "c": [0] * 15, "d": [0] * 12 + [10, 10, 10]},
    "kurak_agac": {"b": [0] * 7 + [10, 10, 25, 25, 25, 25, 25, 25], "c": [0] * 8 + [10, 25, 25, 50, 50, 50, 50],
                   "d": [0] * 15},
    "hurma": {"b": [0, 0, 10, 25, 50, 75, 90, 100, 100, 100, 100, 100, 100, 100, 100], "c": [0] * 15, "d": [0] * 15},
}

# Eğim grupları (GAEZ Ek 6-8, düşük girdi): yıllık tahıllar ve çoğu yıllık ekin S1 %16'ya kadar; çeltik %2-5'te
# düşmeye başlar (yaklaşık 3 kat hassas); şeker kamışı ve manyok (Çok yıllık 1) çeltikle tahıl arası; zeytin, yam,
# muz (Çok yıllık 2-3) tahıldan biraz toleranslı. Eşikler "m / kaba hücre" biriminde, Dünyam'ın kalibre edilmiş
# eşiğinden (tarim.py eski arazi etkeni ss(egim, 60, 300)) bu oranlarla türetildi; ince ızgarada GAEZ yüzdeleri
# doğrudan kullanılamıyor (CLAUDE.md §7.2, eğim çözünürlüğe duyarlı).
EGIM = {"tahil": (60, 300), "celtik": (20, 120), "cok1": (40, 220), "agac": (90, 450)}

# Nadas grubu (GAEZ Ek 6-10): 1 tahıl ve lif, 2 baklagil ve yağ, 3 kök ve yumru, 4 şeker kamışı ve muz,
# 0 nadas gerektirmeyen çok yıllık (zeytin, hurma, üzüm: GAEZ zeytin ve turunçgile nadas koymaz; hurma ve üzüm vr).

E = []


def ekin(**k):
    E.append(k)


# ---- tahıllar
ekin(ad="Buğday", kod="bugday", tur="yillik", kislik=True,
     # ec, TOPMN 15 -> 12: kardinal sıcaklık derlemesinde buğday optimumu 13,2 °C (Ramirez-Villegas)
     T=(5, 12, 23, 27), ktmp=0, dongu=12, kisp=dict(on=4, son=12, sert=-10, vn=(-1, 5, 15), vd=(10, 45)),
     asama=(15, 30, 0, 12, 23, 20), KcT=0.85, Ky3=0.60, KyT=1.05,       # gz kışlık buğday; yazlık KyT 1.15
     ph=(5.5, 6, 7, 8.5), derin=75, drenaj="iyi", tuz=(6.0, 7.1), sicak_cicek=31,   # ec, tz; Wheeler vd. 1996 31 °C
     islak="serin", egim="tahil", nadas=1)
ekin(ad="Arpa", kod="arpa", tur="yillik", kislik=True,
     T=(2, 15, 20, 40), ktmp=0, dongu=10, kisp=dict(on=4, son=11, sert=-8, vn=(0, 4, 12), vd=(8, 35)),
     asama=(15, 25, 0, 13, 27, 20), KcT=0.85, Ky3=0.65, KyT=1.15,
     ph=(6, 6.5, 7.5, 8), derin=75, drenaj="iyi", tuz=(8.0, 5.0), sicak_cicek=31,   # derin: EcoCrop "çok derin" tutarsız, buğdayla aynı
     islak="serin", egim="tahil", nadas=1)
# çavdar: kışa en dayanıklı tahıl; GAEZ kışlık çavdar vernalizasyonu (Ek 4-4); en düşük ortalama sıcaklık vr (-14)
ekin(ad="Çavdar", kod="cavdar", tur="yillik", kislik=True,
     T=(3, 15, 20, 31), ktmp=-1, dongu=12, kisp=dict(on=4, son=12, sert=-14, vn=(-2, 5, 15), vd=(10, 45)),
     asama=(15, 30, 0, 12, 23, 20), KcT=0.85, Ky3=0.60, KyT=1.05,
     ph=(4.5, 5.5, 6, 8.2), derin=75, drenaj="iyi", tuz=(11.4, 10.8), sicak_cicek=31,
     islak="serin", egim="tahil", nadas=1)
ekin(ad="Yulaf", kod="yulaf", tur="yillik", kislik=False,
     T=(5, 16, 20, 30), ktmp=-1, dongu=11,
     asama=(15, 25, 0, 13, 27, 20), KcT=0.85, Ky3=0.65, KyT=1.15,
     ph=(4.5, 5, 6, 7.5), derin=75, drenaj="iyi", tuz=TUZ_SINIF["T"], sicak_cicek=31,
     islak="serin", egim="tahil", nadas=1)
# mısır: EcoCrop TMAX 47 °C büyüme dönemi ortalaması için aşırı; çiçeklenme sıcağı ayrıca (35 °C, polen) sınırlar
ekin(ad="Mısır", kod="misir", tur="yillik", kislik=False,
     T=(10, 18, 33, 47), ktmp=0, dongu=12,
     asama=(20, 30, 0, 12, 23, 15), KcT=0.85, Ky3=1.50, KyT=1.25,
     ph=(4.5, 5, 7, 8.5), derin=75, drenaj="iyi", tuz=(1.7, 12.0), sicak_cicek=35,
     islak="sicak", egim="tahil", nadas=1)
ekin(ad="Çeltik", kod="celtik", tur="yillik", kislik=False,
     T=(10, 20, 30, 36), ktmp=0, dongu=13,
     asama=(15, 10, 10, 15, 30, 20), KcT=1.10, Ky3=2.50, KyT=2.00,       # gz indica sulak çeltik
     ph=(4.5, 5.5, 7, 9), derin=75, drenaj="kotu", tuz=(3.0, 12.0), sicak_cicek=35,   # Yoshida 1981 35 °C
     islak="nemli", egim="celtik", nadas=1)
ekin(ad="Sorgum", kod="sorgum", tur="yillik", kislik=False,
     T=(8, 22, 35, 40), ktmp=0, dongu=12,
     asama=(10, 25, 0, 40, 0, 25), KcT=0.80, Ky3=0.55, KyT=0.90,
     ph=(5, 5.5, 7.5, 8), derin=75, drenaj="iyi", tuz=(6.8, 16.0), sicak_cicek=None,
     islak="sicak", egim="tahil", nadas=1)
ekin(ad="Darı", kod="dari", tur="yillik", kislik=False,                  # inci darı (Pennisetum glaucum)
     T=(12, 25, 35, 40), ktmp=0, dongu=9,
     asama=(10, 25, 0, 13, 27, 25), KcT=0.80, Ky3=0.60, KyT=0.90,      # KyT gz tabloda sütun kesik: sorgumdan (vr)
     ph=(4.5, 5, 6.5, 8.3), derin=120, drenaj="iyi", tuz=TUZ_SINIF["MS"], sicak_cicek=None,
     islak="sicak", egim="tahil", nadas=1)
# ---- kök ve yumru
ekin(ad="Patates", kod="patates", tur="yillik", kislik=False,
     T=(7, 15, 25, 30), ktmp=0, dongu=12,
     asama=(20, 12, 13, 0, 35, 20), KcT=0.85, Ky3=0.70, KyT=1.10,
     ph=(4.2, 5, 6.2, 8.5), derin=75, drenaj="iyi", tuz=(1.7, 12.0), sicak_cicek=None,
     islak="serin", egim="tahil", nadas=3)
ekin(ad="Tatlı patates", kod="tpatates", tur="yillik", kislik=False,
     T=(10, 18, 28, 38), ktmp=5, dongu=12,
     asama=(15, 10, 10, 0, 40, 25), KcT=0.85, Ky3=0.70, KyT=1.10,
     ph=(4, 5, 7, 8.7), derin=75, drenaj="iyi", tuz=(1.5, 11.0), sicak_cicek=None,
     islak="sicak", egim="tahil", nadas=3)
# manyok: GAEZ Ek 4-2'de yok (çok yıllık sayılır); kuraklığa dayanıklı: KcT 0.80, Ky 0.70 (vr)
ekin(ad="Manyok", kod="manyok", tur="yillik", kislik=False,
     T=(10, 20, 29, 35), ktmp=0, dongu=30,
     asama=(15, 25, 0, 0, 40, 20), KcT=0.80, Ky3=0.70, KyT=0.70,
     ph=(4, 5.5, 8, 9), derin=75, drenaj="iyi", tuz=TUZ_SINIF["MS"], sicak_cicek=None,
     islak="nemli", egim="cok1", nadas=3)
ekin(ad="Yam", kod="yam", tur="yillik", kislik=False,                    # Dioscorea alata
     T=(14, 20, 32, 40), ktmp=9, dongu=24,
     asama=(20, 30, 0, 0, 30, 20), KcT=0.85, Ky3=0.70, KyT=1.10,       # gz greater yam
     ph=(4.8, 5.5, 6.5, 8.5), derin=120, drenaj="iyi", tuz=TUZ_SINIF["MS"], sicak_cicek=None,
     islak="nemli", egim="agac", nadas=3)
# ---- baklagiller
ekin(ad="Nohut ve mercimek", kod="nohut", tur="yillik", kislik=False,    # nohut (Cicer arietinum)
     T=(7, 15, 29, 35), ktmp=0, dongu=12,
     asama=(20, 30, 0, 10, 15, 20), KcT=0.70, Ky3=1.10, KyT=1.15,
     ph=(4.7, 6, 8.5, 9.5), derin=75, drenaj="iyi", tuz=(3.4, 10.6), sicak_cicek=None,   # tz bezelye (MS)
     islak="serin", egim="tahil", nadas=2)
ekin(ad="Bakla ve bezelye", kod="bezelye", tur="yillik", kislik=False,   # bezelye (Pisum sativum)
     T=(4, 10, 24, 30), ktmp=0, dongu=10,
     asama=(20, 30, 0, 15, 20, 15), KcT=0.80, Ky3=0.90, KyT=1.10,
     ph=(4.5, 5.5, 7, 8.3), derin=75, drenaj="iyi", tuz=(3.4, 10.6), sicak_cicek=None,
     islak="serin", egim="tahil", nadas=2)
ekin(ad="Börülce", kod="borulce", tur="yillik", kislik=False,
     T=(15, 25, 35, 40), ktmp=0, dongu=9,
     asama=(20, 30, 0, 12, 18, 20), KcT=0.75, Ky3=1.10, KyT=1.15,
     ph=(4, 5.5, 7.5, 8.8), derin=75, drenaj="iyi", tuz=(4.9, 12.0), sicak_cicek=None,
     islak="sicak", egim="tahil", nadas=2)
# ---- lif
ekin(ad="Pamuk", kod="pamuk", tur="yillik", kislik=False,
     T=(15, 22, 36, 42), ktmp=0, dongu=18,
     asama=(15, 25, 0, 33, 17, 10), KcT=0.85, Ky3=0.50, KyT=0.85,
     ph=(5, 6, 7.5, 9.5), derin=120, drenaj="iyi", tuz=(7.7, 5.2), sicak_cicek=None,
     islak="pamuk", egim="tahil", nadas=1)
ekin(ad="Keten", kod="keten", tur="yillik", kislik=False,
     T=(5, 16, 24, 30), ktmp=-1, dongu=12,
     asama=(15, 25, 0, 23, 12, 25), KcT=0.75, Ky3=0.80, KyT=0.95,
     ph=(5.5, 6, 6.5, 7), derin=30, drenaj="iyi", tuz=(1.7, 12.0), sicak_cicek=None,
     islak="serin", egim="tahil", nadas=1)
# ---- çok yıllık. Sıcaklık: "yil" bütün yılın ortalaması, "sicak" yılın en sıcak yarısının ortalaması (EcoCrop'un
# sıcaklıkları büyüme dönemi içindir; zeytin, üzüm ve hurma kışın dinlenir). kis: (öldürücü, zararın başladığı) tipik
# yıllık en düşük gece sıcaklığı. Kc ve Ky: FAO 56 ve Doorenbos ve Kassam (1979) mertebesinde (vr, sayılar kaynaktan
# okunmadı).
# zeytin: -10 °C öldürücü sınır (ticari üretim bunun altına düşmeyen yerlerde), -6/-7 °C orta zarar (Cold Stress...
# Olea europaea, Plants 2022); çiçeklenme kış serinliği ister: sabit 18 °C'de hiç çiçek yok, 10-13 °C'de 112 gün
# hafif azalma (Hackett ve Hartmann; ASHS) -> en soğuk ay ortalaması 12 °C altı tam, 18 °C'de sıfır
ekin(ad="Zeytin", kod="zeytin", tur="cok", donem="sicak", T=(5, 20, 34, 40), kis=(-10, -6), serin=(12, 18),
     KcT=0.70, Ky3=0.6, KyT=0.6,
     ph=(5.3, 6, 7, 8.5), derin=120, drenaj="iyi", tuz=TUZ_SINIF["MT"], islak="kurak_agac", egim="agac", nadas=0)
# üzüm (V. vinifera): kış tomurcuğu -15..-21 °C'de kritik (Texas A&M, hassas ve çok hassas sınıflar)
ekin(ad="Üzüm", kod="uzum", tur="cok", donem="sicak", T=(10, 18, 30, 38), kis=(-21, -15),
     KcT=0.70, Ky3=0.85, KyT=0.85,
     ph=(4.5, 5.5, 7.5, 8.5), derin=120, drenaj="iyi", tuz=(1.5, 9.6), islak="kurak_agac", egim="agac", nadas=0)
# hurma: EcoCrop KTMP -4; olgunlaşmak için çiçekten hasada >2000 ısı birimi (günlük en yüksek - 18 °C; Kuzey
# Avustralya tarım bakanlığı); suyu yer altından ya da sulamadan alır (yağmurla ancak çok kurak iklimde yaşar)
ekin(ad="Hurma", kod="hurma", tur="cok", donem="sicak", T=(10, 26, 45, 52), kis=(-8, -4), isi=(1000, 2000),
     KcT=0.90, Ky3=0.8, KyT=0.8,
     ph=(6, 6.5, 8, 8.5), derin=120, drenaj="iyi", tuz=(4.0, 3.6), islak="hurma", egim="agac", nadas=0)
# muz: büyüme 9-10 °C altında durur (NSW tarım bakanlığı), don bitkiyi öldürür
ekin(ad="Muz", kod="muz", tur="cok", donem="yil", T=(12, 23, 33, 42), kis=(-1, 2), soguk_ay=(9, 14),
     KcT=1.05, Ky3=1.3, KyT=1.3,
     ph=(4, 5.5, 7.5, 8.4), derin=120, drenaj="iyi", tuz=TUZ_SINIF["S"], islak="nemli", egim="agac", nadas=4)
ekin(ad="Şeker kamışı", kod="seker", tur="cok", donem="yil", T=(15, 24, 37, 41), kis=(-3, 0), soguk_ay=(10, 15),
     KcT=1.00, Ky3=1.2, KyT=1.2,
     ph=(4.5, 5, 8, 9), derin=120, drenaj="iyi", tuz=TUZ_SINIF["MS"], islak="nemli", egim="cok1", nadas=4)

# Ürün ağırlığı: "en uygun ekin" sorusunda çiftçinin ölçütü verimdir; GAEZ de ekinleri ulaşılabilir verimle karşılaştırır
# ama ekin başına verim tavanları belgenin Excel ekinde. Yerine küresel hasat alanı (GAEZ Tablo A7-1.1, FAOSTAT
# 2009-2011): tahıllar (buğday 220, mısır 165, çeltik 159, arpa 50, sorgum 42, darı 35 milyon ha) ekin alanının büyük
# kısmı, kuru fasulye 29, manyok 20, patates 18,5. Ağırlıklar bu sıradan kaba bir seçim (vr): eşit uygun yerde tahıl
# öne geçer. Puan = uygunluk x ağırlık.
AGIRLIK = {"tahil": 1.0, "kok": 0.95, "agac": 0.9, "baklagil": 0.85, "lif": 0.85}
GRUP = {"bugday": "tahil", "arpa": "tahil", "cavdar": "tahil", "yulaf": "tahil", "misir": "tahil", "celtik": "tahil",
        "sorgum": "tahil", "dari": "tahil", "patates": "kok", "tpatates": "kok", "manyok": "kok", "yam": "kok",
        "nohut": "baklagil", "bezelye": "baklagil", "borulce": "baklagil", "pamuk": "lif", "keten": "lif",
        "zeytin": "agac", "uzum": "agac", "hurma": "agac", "muz": "agac", "seker": "agac"}
# harita renkleri (en uygun ekin): tahıllar sarı-turuncu, çeltik mavi, kök ve yumru mor-yeşil, baklagil açık yeşil,
# lif beyaz-mavi, ağaçlar koyu zeytin, şarap, hardal
RENK = {"bugday": (226, 186, 70), "arpa": (196, 158, 96), "cavdar": (150, 118, 78), "yulaf": (184, 196, 120),
        "misir": (238, 128, 48), "celtik": (64, 168, 216), "sorgum": (186, 84, 64), "dari": (226, 146, 120),
        "patates": (150, 96, 170), "tpatates": (214, 110, 160), "manyok": (52, 128, 72), "yam": (98, 166, 88),
        "nohut": (232, 222, 150), "bezelye": (156, 214, 150), "borulce": (232, 196, 190), "pamuk": (236, 236, 236),
        "keten": (124, 144, 222), "zeytin": (112, 122, 58), "uzum": (134, 52, 96), "hurma": (178, 138, 48),
        "muz": (244, 228, 80), "seker": (104, 214, 190)}
for e_ in E:
    e_["grup"] = GRUP[e_["kod"]]; e_["agirlik"] = AGIRLIK[e_["grup"]]; e_["renk"] = RENK[e_["kod"]]

EKINLER = E
KOD = {e["kod"]: i for i, e in enumerate(E)}

# Toprak türlerinin (toprak/toprak.py kodları) tipik özellikleri. WRB tanımlarından ve GAEZ'den; tek bir değer her
# türün ortası (vr), çünkü Dünyam'da yalnız tür var:
#   ph    tipik üst toprak pH'ı
#   dren  0 iyi, 1 orta, 2 kötü drenaj
#   der   etkili kök derinliği, cm (Leptosol WRB tanımıyla < 25 cm; GAEZ Ek 6-7 Leptosol başvuru derinliği 30)
#   ec    tuzluluk dS/m (Solonchak WRB tanımı: salik ufuk >= 15 dS/m)
#   awc   su tutma mm/m (GAEZ Ek 6-7, orta doku)
#   sq1   doğal besin varlığı, düşük girdi (GAEZ SQ1: pH, baz, organik karbon, doku; mevcut TOPRAK_VERIM sırası
#         derinlik ve tuz ayrı sayıldığı için Leptosol, Solonchak, Cryosol'da yükseltildi)
#   isle  işlenebilirlik (GAEZ SQ7; taşlı sığ toprak elle zor)
#   nad   düşük girdide nadas payı % (GAEZ Ek 6-10 grupları: Gleysol/Fluvisol 40, Luvisol-Cambisol-Chernozem
#         grubu 60-75, Ferralsol-Acrisol-Podzol-Andosol grubu 70-85; grup ortası)
TOPRAK_OZ = {
    1: dict(ph=4.8, dren=0, der=150, ec=0.3, awc=162, sq1=0.40, isle=1.0, nad=80),   # Ferralsol
    2: dict(ph=6.0, dren=0, der=120, ec=0.3, awc=162, sq1=0.55, isle=1.0, nad=78),   # Lixisol
    3: dict(ph=4.8, dren=0, der=120, ec=0.3, awc=162, sq1=0.45, isle=1.0, nad=80),   # Acrisol
    4: dict(ph=6.5, dren=0, der=120, ec=0.3, awc=180, sq1=0.80, isle=1.0, nad=68),   # Luvisol
    5: dict(ph=6.0, dren=0, der=80, ec=0.3, awc=180, sq1=0.70, isle=1.0, nad=68),    # Cambisol
    6: dict(ph=4.8, dren=0, der=80, ec=0.2, awc=180, sq1=0.35, isle=1.0, nad=80),    # Podzol (işlenen üst toprak)
    7: dict(ph=7.2, dren=0, der=150, ec=0.4, awc=180, sq1=1.00, isle=1.0, nad=68),   # Chernozem
    8: dict(ph=7.8, dren=0, der=120, ec=0.8, awc=180, sq1=0.85, isle=1.0, nad=68),   # Kastanozem
    9: dict(ph=6.0, dren=2, der=50, ec=0.3, awc=180, sq1=0.50, isle=0.8, nad=80),    # Cryosol (etkin katman)
    10: dict(ph=8.2, dren=0, der=100, ec=2.0, awc=180, sq1=0.45, isle=0.9, nad=68),  # Calcisol
    11: dict(ph=6.5, dren=0, der=25, ec=0.3, awc=180, sq1=0.55, isle=0.6, nad=68),   # Leptosol
    12: dict(ph=5.8, dren=0, der=120, ec=0.2, awc=200, sq1=0.55, isle=1.0, nad=78),  # Andosol (fosfor bağlar)
    13: dict(ph=8.3, dren=1, der=100, ec=15.0, awc=180, sq1=0.45, isle=0.9, nad=68), # Solonchak
    14: dict(ph=7.0, dren=1, der=150, ec=0.4, awc=250, sq1=0.90, isle=1.0, nad=40),  # Fluvisol
    15: dict(ph=7.0, dren=0, der=0, ec=0.0, awc=0, sq1=0.0, isle=0.0, nad=100),      # buz, kaya
}
# 16-17. yüzyıl: gübre olarak hayvan gübresi ve ekim nöbeti (üç tarla); GAEZ orta girdide nadası düşük girdinin üçte
# biri sayar (Ek 6-10); sahibinin seçtiği dönem için bu kullanıldı (yaklaşık üç tarlada bir nadas, %20-27)
NADAS_BOLEN = 3.0
