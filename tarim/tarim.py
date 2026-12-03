"""Tarımsal verimlilik: bir hücrede ekin yetiştirmenin ne kadar kolay ve verimli olduğu, 0-100.

    python tarim/tarim.py            # ~1 dk; data/tarim*.png, tarim.json yazar

Yaşanabilirlikteki "gıda" etkeninin tek başına bir katmanı değil; orada toprak yalnız
bir çarpandı. Burada sahibinin sorusu cevaplanıyor ("verimliliği yalnız toprak türü
belirlemez"): dört etken, her biri 0-1, en zayıf halka belirleyici (Liebig):

  0 ısı     büyüme derece günü (GDD5) ve en sıcak ay (ekinler 34-41 °C arasında söner)
  1 su      yağmurdan gelen nem oranı (AET/PE), kurak ay sayısı, aşırı yağışta toprak yıkanması;
            sulamalı varyantta nehir ve göl kıyısında su eksiği kapanır
  2 toprak  WRB türünün tarımsal sırası (yasam.TOPRAK_VERIM, toprak/toprak.py)
  3 arazi   eğim (sürülebilirlik) ve yükseklik (ekin sınırı)

Birleşim: karekök(en zayıf etken × dört etkenin geometrik ortalaması). Yalnız ortalama
telafi eder (verimli toprak kuraklığı kapatmaz); yalnız minimum tek bir iyi etkeni
yok sayar. Sınıflar mutlak eşiklerle; eşikler seçimdir (YASAM.md ve TARIM.md'de Dünya
örnekleriyle sağlama). Ekin türü ayrımı, gübre, makine ve mülkiyet yok: yalnız doğal
elverişlilik. İki varyant: sulamalı (varsayılan; nehir ve göl kıyısı) ve yalnız yağmur.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURASI)
sys.path.insert(0, os.path.join(KOK, "yasam")); sys.path.insert(0, os.path.join(KOK, "su")); sys.path.insert(0, KOK)
sys.path.insert(0, os.path.join(KOK, "toprak"))
import akim
import toprak as tp
import yasam as ys
from yasam import ss

# kod: (ad, açıklama, Dünya'da örnek, renk, alt sınır puan)
SINIF = {
    1: ("Elverişsiz", "Ekin yetişmez: don, çöl, buz ya da çok dik ve yüksek arazi.",
        "Sahra'nın içi, Tibet Platosu, Sibirya'nın kuzeyi", (110, 84, 70), 0),
    2: ("Çok düşük", "Yalnız otlatma ya da riskli, kıt ekim yapılabilir; verim çoğu yıl yetersizdir.",
        "Sahel'in kuzeyi, İç Asya kurak bozkırı", (190, 128, 78), 15),
    3: ("Düşük", "Ağır bir kısıt var: kısa büyüme mevsimi, kuraklık, fakir toprak ya da eğim.",
        "Kanada Kalkanı'nın güneyi, Patagonya", (214, 176, 92), 35),
    4: ("Orta", "Ekim yapılır; belirgin bir kısıt verimi sınırlar.",
        "Orta Anadolu, Sahel, Amazon'un yıkanmış toprakları", (196, 206, 100), 55),
    5: ("Yüksek", "Büyüme mevsimi, su ve toprak büyük ölçüde uygun; kısıtlar hafif.",
        "Ukrayna, Paris Havzası, Kuzeydoğu ABD", (120, 184, 90), 78),
    6: ("Çok yüksek", "Dört etken de uygun: derin toprak, yeterli su, uzun büyüme mevsimi, düz arazi.",
        "Po Ovası, Kuzey Çin Ovası, Ganj Ovası", (38, 138, 82), 92),
    7: ("Buz", "Kalıcı buz örtüsü.", "Antarktika, Grönland", (232, 236, 240), None),
}
ESIKLER = [SINIF[c][4] for c in range(1, 7)]

ETKEN = [
    ("Isı", "büyüme mevsiminin sıcaklığı ve en sıcak ay"),
    ("Su", "yağmur, kurak aylar ve sulamalı seçenekte nehre erişim"),
    ("Toprak", "toprak türünün tarıma uygunluğu"),
    ("Arazi", "eğim ve yükseklik"),
]


def etkenler(T, Tw, gdd5, alfa, P, kuru_ay, egim, z, toprak_f, w):
    """Dört etken (0-1). w: nehir/göl erişimi 0-1 (yağmur varyantında 0).

    3 Aralık: ısı, su ve toprak eşikleri gerçek Dünya'da gözlenen tarım alanı (Potapov vd. 2021) ve FAO/IIASA GAEZ v4 ile
    bölgesel çapraz doğrulamayla ayarlandı (gercek/uret/tarim_kalibre.py); iki yarıda da sınama kümesi iyileşti. Eski değerler
    parantezde. Eğim ve yükseklik eşiklerine dokunulmadı: Dünyam'ın kurgusal arazisine göre ayarlı (gerçek ETOPO için 150-800
    gerekti, burada 60-300 kaldı)."""
    # kalıcı donmuş toprak: yıllık ortalama -1 °C altında başlar, -9 °C'de sürekli olur
    # (Yakutsk -8.8 °C; yaz sıcak olsa da kök bölgesi ve drenaj sınırlı). Yoksa Yakutsk 32 çıkıyordu. Ceza 0.7 → 1.
    isi = ss(gdd5, 750, 1650) * (1 - ss(Tw, 38, 41)) * (1 - 1.0 * ss(T, -1, -9))               # (800-2600, 34-41, 0.7)
    alfa_e = alfa + w * (1 - alfa)
    kuru_e = kuru_ay * (1 - w)
    su = ss(alfa_e, 0.16, 0.55) * (1 - 0.5 * ss(kuru_e, 7, 12)) * (1 - 0.3 * ss(P, 2500, 4500))   # (0.25-0.70, 4-9)
    # toprak sırası 0-0.65 arasında 0-1'e açılır (eski 0.05-0.9): Çernozem 1, Acrisol (0.45) ~0.77, Podzol (0.3) ~0.45.
    toprak = ss(toprak_f, 0.0, 0.65)
    arazi = (1 - ss(egim, 60, 300)) * (1 - ss(z, 2500, 4500))
    return [isi, su, toprak, arazi]


def _donusum():
    yol = os.path.join(BURASI, "tarim_donusum.json")
    return json.load(open(yol)) if os.path.exists(yol) else [[0.0, 0.0], [100.0, 100.0]]


DONUSUM = _donusum()


def kalibre(S):
    """Ham puanı (0-100) GAEZ'in yağmurla uygunluk dağılımına tekdüze eşler: Dünya'nın ham puan dağılımından türetilmiş çizelge
    (gercek/uret/tarim_kalibre.py donusum, burada tarim_donusum.json). Sıralama değişmez; Dünyam ile Gerçek Dünya atlasının puanı ve
    sınıfı aynı ölçekte, yani karşılaştırılabilir olur."""
    x = np.array([d[0] for d in DONUSUM]); y = np.array([d[1] for d in DONUSUM])
    return np.interp(S, x, y).astype(np.float32)


def birlestir(f):
    a = np.stack([np.clip(x, 1e-3, 1) for x in f])
    return np.sqrt(a.min(0) * np.exp(np.log(a).mean(0)))


def orneklerden():
    """Yaşanabilirliğin Dünya bölgeleri (yasam.DUNYA_ORNEKLERI) üzerinde aynı etkenler,
    hem sulamalı hem yalnız yağmur. Girdiler kaba normallerdir (ezbere)."""
    out = {}
    for ad, v in ys.DUNYA_ORNEKLERI.items():
        T, Tc, Tw, g5, al, P, ae, pe, dm, p3, eg, z, tf, kk, th, w, alan = [np.array([float(x)]) for x in v[:17]]
        r = []
        for ww in (w, np.zeros(1)):
            r.append(float(kalibre(birlestir(etkenler(T, Tw, g5, al, P, dm, eg, z, tf, ww))[0] * 100)))
        out[ad] = tuple(r)
    return out


# Sürekli puan rampası (2 Aralık, 5. aşama; sahibi "sürekli puan, sıralı rampa"): tarim.png paletli,
# indeks = round(puan) + 1 (1..101), 102 = buz, 0 = boş; renk palette. Sıralı veri sıralı renk ister
# (Brewer; kategorik palet yüksek/alçağı okutmaz). Sahibi üç rampadan viridis'i seçti (algısal olarak
# düzgün, renk körü dostu; van der Walt ve Smith 2015), kabartma karışımı çarpma kaldı. Duraklar
# matplotlib viridis'inin 8 eşit aralıktaki değerleri.
RAMPA = [(0, (68, 1, 84)), (12.5, (71, 45, 123)), (25, (59, 82, 139)), (37.5, (44, 114, 142)), (50, (33, 145, 140)),
         (62.5, (40, 174, 128)), (75, (94, 201, 98)), (87.5, (173, 220, 48)), (100, (253, 231, 37))]   # #440154 … #fde725
BUZ_RENK = (232, 236, 240)


def rampa_paleti(rampa=None):
    rampa = rampa or RAMPA
    x = np.array([r[0] for r in rampa], float); c = np.array([r[1] for r in rampa], float)
    pal = [12, 24, 34] * 256
    for v in range(101):
        pal[3 * (v + 1):3 * (v + 2)] = [int(round(np.interp(v, x, c[:, i]))) for i in range(3)]
    pal[3 * 102:3 * 103] = list(BUZ_RENK)
    return pal


def varyant(ad, sulamali, G, olcek=1.0):
    w = ys.su_agirligi(G["sinif"], G["gol"], True, olcek) * G["kara"] if sulamali else np.zeros(G["z"].shape, np.float32)
    f = etkenler(G["T"], G["Tw"], G["gdd5"], G["alfa"], G["P"], G["kuru_ay"], G["egim"], G["z"], G["toprak_f"], w)
    S = kalibre(100 * birlestir(f))
    sinir = np.argmin(np.stack(f), axis=0).astype(np.uint8)
    k = np.clip(np.digitize(S, ESIKLER), 1, 6).astype(np.uint8)
    k[G["buzul"]] = 7
    k[~G["kara"]] = 0
    wgt = G["wgt"]
    pay = {c: float(wgt[k == c].sum() / wgt.sum()) for c in SINIF}
    ort = float((S * wgt).sum() / wgt.sum())
    sulanan = (w >= 0.25) & G["kara"]
    print("== su:", "sulamalı (nehir ve göl kıyısı)" if sulamali else "yalnız yağmur")
    for c, (a_, *_r) in SINIF.items():
        print("%d %-12s %%%5.1f" % (c, a_, 100 * pay[c]))
    print("kara ortalaması puan %.1f" % ort)
    ind = np.clip(np.round(S), 0, 100).astype(np.uint8) + 1
    ind[G["buzul"]] = 102
    ind[~G["kara"]] = 0
    im = Image.fromarray(ind, "P")
    im.putpalette(rampa_paleti())
    im.save(os.path.join(KOK, "data", "tarim%s.png" % ad), optimize=True, transparency=0)
    # kart verisi, dikey 3 bölüm (aynı ızgarada, h yüksekliğinde):
    #   0: R = sınıf + 16 * sulanan, G = puan * 2.5, B = en zayıf etken (0-3)
    #   1: RGB = ısı, su, toprak (0-1 → 0-255);  2: R = arazi
    b0 = np.stack([k + 16 * sulanan, np.clip(np.round(S * 2.5), 0, 250), sinir], -1)
    fb = [np.clip(np.round(x * 255), 0, 255) for x in f]
    b1 = np.stack(fb[0:3], -1)
    b2 = np.stack([fb[3], np.zeros_like(fb[3]), np.zeros_like(fb[3])], -1)
    Image.fromarray(np.concatenate([b0, b1, b2], 0).astype(np.uint8), "RGB").save(
        os.path.join(KOK, "data", "tarim%s_veri.png" % ad), optimize=True)
    return pay, ort, ind.shape, f, S


def main():
    print("Dünya bölgeleri: puan (sulamalı / yalnız yağmur)")
    for ad, (a, b) in orneklerden().items():
        print("  %-31s %5.1f / %5.1f" % (ad, a, b))
    d = akim.hesapla(os.path.join(KOK, "buzul", "_iklim_bugun025.npz"))
    z, lat, lon = d["z"], d["lat"], d["lon"]
    su = np.load(os.path.join(KOK, "su", "_su.npz"))
    gol = np.isfinite(su["sev"])
    kara = (z >= 0) & ~gol
    tv = np.zeros(256, np.float32)
    for c, v in ys.TOPRAK_VERIM.items():
        tv[c] = v
    # İnce ızgara (2 Aralık, 5. aşama; yasam/ince.py): girdiler bitki ve toprağın ince çıktısından,
    # eğim kaba ızgarada (kalibre eşik) hesaplanıp büyütülür, nehir koridoru su.json çizgisinden.
    import ince
    Gz = ince.Izgara(lat, lon, kara)
    I = ince.ince_oku()
    tk = np.load(os.path.join(KOK, "toprak", "_toprak_ince.npz"))["k"]
    assert I["k"].shape == Gz.shape == tk.shape, "ince girdiler eski: önce bitki/bitki.py, toprak/toprak.py"
    G = dict(T=I["T"], Tw=I["Tw"], gdd5=I["gdd5"], alfa=I["alfa"], P=I["P"], kuru_ay=I["kuru_ay"],
             egim=Gz.ara(tp._egim(z), doldur=False), z=I["z"], toprak_f=tv[tk], gol=I["gol"], kara=I["kara"],
             buzul=I["buzul"], sinif=ince.nehirler(Gz, (0.0, 200.0, 2000.0)), wgt=Gz.wgt(I["kara"]))
    pay, ort, sek, f, S = varyant("", True, G, Gz.F)
    wgt = G["wgt"]
    print("etken ortalamaları (kara, alan ağırlıklı):", " ".join(
        "%s %.2f" % (n, float((x * wgt).sum() / wgt.sum())) for n, x in zip([e[0] for e in ETKEN], f)))
    sn = np.argmin(np.stack(f), axis=0)
    print("sınırlayıcı etken payı:", " ".join("%s %%%.0f" % (e[0], 100 * float(wgt[sn == i].sum() / wgt.sum())) for i, e in enumerate(ETKEN)))
    pay_y, ort_y, _, _, _ = varyant("_yagmur", False, G, Gz.F)
    kesit = Gz.kesit
    veri = dict(ne="Dünyam tarımsal verimlilik endeksi (tarim/tarim.py); yöntem TARIM.md",
                kesit=kesit, ortalama=round(ort, 1), ortalama_yagmur=round(ort_y, 1), yukseklik=int(sek[0]),
                rampa=[[v, list(c)] for v, c in RAMPA], buz_indeks=102,
                kodlar="tarim.png (sulamalı, varsayılan) ve tarim_yagmur.png (yalnız yağmur): paletli, indeks = puan + 1 (1-101, renk rampadan), 102 buz, ince ızgara (~0,033°); tarim*_veri.png dikey 3 bölüm: 0 = R sınıf + 16 * sulanan, G puan * 2.5, B en zayıf etken (0-3); 1 = RGB ısı, su, toprak 0-255; 2 = R arazi",
                etkenler=[dict(ad=a, ne=n) for a, n in ETKEN],
                siniflar={str(c): dict(ad=a, ne=nn, ornek=o, renk=list(rr), alt=e, pay=round(pay[c], 4), pay_yagmur=round(pay_y[c], 4))
                          for c, (a, nn, o, rr, e) in SINIF.items()})
    with open(os.path.join(KOK, "data", "tarim.json"), "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, indent=1)
    print("tarim.png %dx%d %.0f KB, tarim_veri.png %.0f KB" % (sek[1], sek[0], os.path.getsize(os.path.join(KOK, "data", "tarim.png")) / 1024,
                                                          os.path.getsize(os.path.join(KOK, "data", "tarim_veri.png")) / 1024))


if __name__ == "__main__":
    main()
