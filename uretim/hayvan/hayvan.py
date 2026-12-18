"""Hayvanlar: iki okuma, ikisi de iklimden ve araziden türetilir (kurgu tür yok).

    python uretim/hayvan/hayvan.py          # ~1 dk; data/hayvan*.png, hayvan.json yazar

1. Topluluklar: bir hücrede hangi hayvan topluluğu yaşar. Taban biyomdur
   (uretim/bitki/bitki.py, BIOME1): savan sürüleri, bozkır sürüleri, kuzey ormanı...
   Üstüne iki yerel yaşam alanı biner: dağ (yükseklik >= 2200 m ve dik) ve
   sulak alan (büyük nehir yatağı ve göl kıyısı, ya da çok düz alçak ova). Kartta Dünya'dan
   tipik hayvanlar örnek olarak verilir; Dünyam'ın türleri tanımlı değil.

2. Tür zenginliği: ne kadar çok tür yaşar, 0-1. Kaba ölçekte en iyi açıklayıcı
   su-enerji dengesidir (Hawkins vd. 2003, Ecology: gerçek buharlaşma AET ve net
   birincil üretim; sıcak bölgelerde su, soğukta enerji sınırlar). Dağlık ve
   parçalı arazi türleşmeyi artırır (Rahbek vd. 2019, Science: dağlar ve
   topoğrafik çeşitlilik). Formül: ss(AET, 50, 1200)^0.6 (azalan getiri) ×
   (0.35 + 0.65 ss(T, -8, 18)) (soğukta enerji) × (1 + 0.45 ss(yerel yükseklik
   std, 50, 700 m)) × (1 + 0.15 sulak), 1.3'e bölünüp 0-1'e kırpılır.
   Sınıflar 0.2 adımlarla. Eşikler seçimdir; Dünya örnekleri uretim/hayvan/README.md'de.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
sys.path.insert(0, os.path.join(_Y.U("ortak"))); sys.path.insert(0, os.path.join(_Y.U("su"))); _Y.ekle("iklim")
sys.path.insert(0, os.path.join(_Y.U("toprak")))
import akim
import toprak as tp
import yasam as ys
from yasam import ss
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "ortak")); from sade import ton as _ton  # noqa: E401,E402

# kod: (ad, açıklama, Dünya'da tipik hayvanlar, Dünya'da örnek yer, renk)
TOPLULUK = {
    1: ("Tropikal orman", "Katmanlı, her mevsim yeşil orman: ağaçta yaşayan türler baskın, tür sayısı en yüksek.",
        "primatlar, papağan ve tukanlar, ağaç kurbağaları, jaguar ya da leopar", "Amazon, Kongo Havzası", (30, 110, 70)),
    2: ("Savan sürüleri", "Otlak ve seyrek ağaç: büyük otobur sürüleri ve onları izleyen yırtıcılar; sürüler yağmuru izleyerek göç eder.",
        "zebra ve antiloplar, fil, zürafa, aslan, sırtlan, akbaba", "Serengeti, Sahel'in güneyi, Cerrado", (196, 170, 80)),
    3: ("Ilıman orman", "Mevsimli yaprak döken ya da karışık orman: orta boy memeliler ve ötücü kuşlar.",
        "kızıl geyik, yaban domuzu, boz ayı, kurt, porsuk, ağaçkakan", "Orta Avrupa, Doğu ABD, Kuzeydoğu Çin", (92, 150, 90)),
    4: ("Maki", "Kurak yazlı sert yapraklı çalılık: kuraklığa dayanıklı küçük memeliler ve sürüngenler.",
        "yaban keçisi, tavşan, kertenkele ve yılanlar, kartal", "Akdeniz kıyıları, Kaliforniya", (160, 150, 90)),
    5: ("Bozkır sürüleri", "Ağaçsız serin otlak: hızlı koşan otoburlar, yuva kazan kemiriciler, açık alan yırtıcıları.",
        "yaban atı, saiga antilobu, bizon, dağ sıçanı ve yer sincabı, step kartalı", "Kazak bozkırı, Moğolistan, Büyük Ovalar", (214, 196, 120)),
    6: ("Kuzey ormanı", "İğne yapraklı tayga: kış uzun, tür az; büyük memeliler geniş alanlarda dolaşır.",
        "sığın, kurt, vaşak, samur, boz ayı, orman tavuğu", "Sibirya taygası, Kanada", (52, 96, 92)),
    7: ("Tundra göçmenleri", "Ağaçsız soğuk ova: yazın göçmen kuşlar ve sürüler gelir, kışın çok azı kalır.",
        "ren geyiği, kutup tilkisi, leming, kar baykuşu, göçmen kazlar", "Kuzey Kanada, Yamal", (150, 170, 170)),
    8: ("Çöl", "Kurak ve seyrek bitkili: geceleri etkin, susuzluğa dayanıklı küçük hayvanlar.",
        "deve, çöl tilkisi, araptavşanı, akrep, kertenkele", "Sahra, Gobi", (222, 190, 140)),
    9: ("Dağ", "Yüksek ve dik arazi: kayalıklara uyum sağlamış otoburlar ve geniş alanda avlanan yırtıcılar; topluluk yükseklikle kuşak kuşak değişir.",
        "yaban keçisi, dağ koyunu, kar leoparı, yak, akbaba", "Himalaya, Alpler, And Dağları", (130, 110, 120)),
    10: ("Sulak alan, nehir", "Büyük nehir yatağı ve göl kıyısı: su kuşları, balıklar ve suya bağlı memeliler; göçmen kuşların yolu üzerinde.",
         "balıkçıl ve flamingolar, ördek ve kazlar, su samuru, sıcak bölgelerde timsah ve su aygırı", "Okavango, Tuna Deltası, Pantanal", (70, 140, 190)),
    11: ("Buz", "Kalıcı buz örtüsü: kara hayvanı yok denecek kadar az.", "kıyıda fok ve deniz kuşları", "Antarktika, Grönland'ın içi", (232, 236, 240)),
}
TOPLULUK = {k: v[:-1] + (_ton(v[-1]),) for k, v in TOPLULUK.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 9 Aralık, KATMAN_TASARIMI 3. aşama (sahibi görselle: "Yeni paleti al"): Görünüm'ün doğal renk aileleri; aynı ailedeki
# sınıflar yakın tonlarda (ılıman orman taze yeşiller, kuzey ormanı koyu deniz yeşili, çöl kum, bozkır saman)
TOPLULUK_RENK = {1: (14, 88, 60), 2: (150, 148, 58), 3: (84, 140, 44), 4: (128, 120, 56), 5: (214, 186, 104), 6: (26, 66, 62), 7: (150, 152, 142), 8: (238, 212, 150), 9: (150, 112, 104), 10: (60, 130, 140), 11: (244, 247, 250)}
TOPLULUK = {k: v[:-1] + (_ton(TOPLULUK_RENK[k], 0.8, 0.0),) for k, v in TOPLULUK.items()}   # 10 Aralık, sahibi: "Doygunluğu biraz azaltabiliriz"
BIYOM_TOPLULUK = {1: (1, 2), 2: (3, 10, 16), 3: (4, 5, 6, 8), 4: (9, 17), 5: (11,), 6: (7,), 7: (12,), 8: (13, 14), 11: (15,)}
# lejant için kısa ad (dar ekranda üç sütun)
KISA = {2: "Savan", 5: "Bozkır", 7: "Tundra", 10: "Sulak alan"}
ZENGIN = {1: ("Çok düşük", (70, 60, 90)), 2: ("Düşük", (70, 100, 150)), 3: ("Orta", (60, 150, 140)),
          4: ("Yüksek", (120, 190, 90)), 5: ("Çok yüksek", (230, 210, 80)), 6: ("Buz", (232, 236, 240))}
ZENGIN = {k: (v[0], _ton(v[1])) for k, v in ZENGIN.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 18 Aralık (sahibi görselle seçti: "B: Dünya'ya ayarlı"): eşikler gerçek Dünya'da gözlenen sınıf paylarına ayarlı (gercek/README.md,
# Jenkins vd. 2013 bileşik indeksi 0,2 adımla sınıflanınca yüksek ve çok yüksek %6); sınıf uyumu %51 -> %65. Önce 0,2 adım.
ZENGIN_ESIK = [0.30, 0.77, 0.82, 0.92]
# Sulak alan (8 Aralık, gerçek Dünya'da GLWD v2 sulak alan haritasıyla sınandı, Lehner vd. 2025; gercek/README.md):
# büyük nehir (>= 200 m³/s) ya da göl kıyısında eğim < SULAK_EGIM_KIYI (önce 80) ve < 1200 m, YA DA çok düz alçak ova
# (eğim < SULAK_EGIM_OVA, yükseklik < SULAK_OVA_M). Gözlenen sulak alan (taşkın ovası, göl kıyısı, bataklık, delta,
# mangrov) en çok bu ikisinde: eğim < 5'te karanın %22'si, 100 m altında %18'i, büyük nehre 5 km'de %21'i (kara geneli
# %5,5). Önceki kural GLWD ile kesişim / birleşim %10, bu %17; sulak alan payı gözlenene yakın (%5,3, gözlem %5,5).
SULAK_EGIM_KIYI, SULAK_EGIM_OVA, SULAK_OVA_M = 20.0, 5.0, 100.0


def zenginlik(aet, T, het, sulak):
    r = ss(aet, 50, 1200) ** 0.6 * (0.35 + 0.65 * ss(T, -8, 18)) * (1 + 0.45 * ss(het, 50, 700)) * (1 + 0.15 * sulak)
    return np.clip(r / 1.3, 0, 1)


# Dünya sağlaması: kaba normaller (ezbere): AET mm, yıllık ort. °C, yerel yükseklik std m, sulak 0-1
DUNYA = {
    "Amazon (Manaus)": (1400, 27.5, 30, 0.5), "Kuzey And yamacı (Ekvador)": (1100, 18, 900, 0.2),
    "Kongo havzası": (1250, 25, 60, 0.4), "Serengeti": (650, 21, 150, 0.1), "Orta Avrupa": (500, 9, 120, 0.2),
    "Kazak bozkırı": (300, 5, 60, 0.0), "Sibirya taygası (Yakutsk)": (150, -8.8, 80, 0.1), "Kuzey Kanada tundrası": (150, -12, 40, 0.1),
    "Sahra içi": (15, 24, 100, 0.0), "Himalaya eteği (Nepal)": (900, 16, 1000, 0.1), "Akdeniz (Yunanistan)": (450, 17, 500, 0.0),
}


def main():
    print("Dünya bölgeleri: tür zenginliği (0-1)")
    for ad, (a, t, h, s) in DUNYA.items():
        print("  %-28s %.2f" % (ad, float(zenginlik(np.array(a, float), np.array(t, float), np.array(h, float), np.array(s, float)))))
    d = akim.hesapla(os.path.join(_Y.U("buzul"), "_iklim_bugun025.npz"))
    z, lat, lon = d["z"], d["lat"], d["lon"]
    su = np.load(os.path.join(_Y.U("su"), "_su.npz"))
    gol = np.isfinite(su["sev"]); kara = (z >= 0) & ~gol
    bk = np.load(os.path.join(_Y.U("bitki"), "_bitki.npz"))["k"]
    egim = tp._egim(z)
    T = d["Tay"].mean(0)
    # sulak alan: debi sınıfı >= 2 nehir (>= 200 m³/s) ve göl kıyısı, alçak ve düz
    sinif = ys.nehir_sinifi(lat, lon, kara.shape)
    sulak = (((ndimage.binary_dilation(sinif >= 2, iterations=1) | (ndimage.distance_transform_edt(~gol) <= 1.5)) & (z < 1200) & (egim < SULAK_EGIM_KIYI))
             | ((egim < SULAK_EGIM_OVA) & (z < SULAK_OVA_M))) & kara
    zs = np.where(kara, z, 0).astype(float)
    m1 = ndimage.uniform_filter(zs, 7); m2 = ndimage.uniform_filter(zs * zs, 7)
    het = np.sqrt(np.maximum(m2 - m1 * m1, 0))
    buz = (bk == 15) | d["buzul"]
    R = zenginlik(d["AET"], T, het, ndimage.gaussian_filter(sulak.astype(np.float32), 1.5))
    top = np.zeros(z.shape, np.uint8)
    for c, bs in BIYOM_TOPLULUK.items():
        for b in bs:
            top[bk == b] = c
    top[(z >= 2200) & (egim >= 120) & ~buz] = 9
    top[sulak & ~buz] = 10
    top[buz] = 11
    top[~kara] = 0
    zc = np.clip(np.digitize(R, ZENGIN_ESIK) + 1, 1, 5).astype(np.uint8)
    zc[buz] = 6; zc[~kara] = 0
    # İnce ızgara (2 Aralık, 5. aşama; uretim/ortak/ince.py): topluluk ince biyomdan, dağ ince yükseklikten
    # (eğim kaba ızgarada kalibre eşikle, büyütülür), sulak alan su.json'un ince nehir çizgisinden;
    # hücre sayısıyla tanımlı uzaklıklar F ile çarpılır. Zenginlikte arazi çeşitliliği kaba (7 hücre
    # penceresi, Rahbek vd. ölçeği) ara değerle.
    sys.path.insert(0, os.path.join(_Y.U("ortak")))
    import ince
    Gz = ince.Izgara(lat, lon, kara)
    I = ince.ince_oku()
    assert I["k"].shape == Gz.shape, "bitki/_bitki_ince.npz eski: önce bitki/bitki.py"
    F = Gz.F
    kbf, zf, karaf, golf = I["k"], I["z"], I["kara"], I["gol"]
    egimf = Gz.ara(egim, doldur=False)
    sinf = ince.nehirler(Gz, (0.0, 200.0, 2000.0))
    sulakf = (((ndimage.binary_dilation(sinf >= 2, iterations=int(round(F))) | (ndimage.distance_transform_edt(~golf) <= 1.5 * F)) & (zf < 1200) & (egimf < SULAK_EGIM_KIYI))
              | ((egimf < SULAK_EGIM_OVA) & (zf < SULAK_OVA_M))) & karaf
    buzf = (kbf == 15) | I["buzul"]
    wk = np.cos(np.radians(lat))[:, None] * kara
    pay_t_kaba = {c: float(wk[top == c].sum() / wk.sum()) for c in TOPLULUK}
    R = zenginlik(I["AET"], I["T"], Gz.ara(het), ndimage.gaussian_filter(sulakf.astype(np.float32), 1.5 * F))
    top = np.zeros(Gz.shape, np.uint8)
    for c, bs in BIYOM_TOPLULUK.items():
        for b_ in bs:
            top[kbf == b_] = c
    top[(zf >= 2200) & (egimf >= 120) & ~buzf] = 9
    top[sulakf & ~buzf] = 10
    top[buzf] = 11
    top[~karaf] = 0
    top = ince.yumusak_argmax(top); top[~karaf] = 0
    zc = np.clip(np.digitize(R, ZENGIN_ESIK) + 1, 1, 5).astype(np.uint8)
    zc[buzf] = 6; zc[~karaf] = 0
    zc = ince.yumusak_argmax(zc); zc[~karaf] = 0
    wgt = Gz.wgt(karaf)
    pay_t = {c: float(wgt[top == c].sum() / wgt.sum()) for c in TOPLULUK}
    pay_z = {c: float(wgt[zc == c].sum() / wgt.sum()) for c in ZENGIN}
    print("topluluklar (ince, kaba):", " ".join("%s %%%.1f (%.1f)" % (TOPLULUK[c][0], 100 * p, 100 * pay_t_kaba[c]) for c, p in pay_t.items()))
    print("zenginlik:", " ".join("%s %%%.1f" % (ZENGIN[c][0], 100 * p) for c, p in pay_z.items()))

    def yaz(k, renkler, ad):
        im = Image.fromarray(ince.gol_kenari(k), "P")
        pal = [12, 24, 34] * 256
        for c, r in renkler.items():
            pal[3 * c:3 * c + 3] = list(r)
        im.putpalette(pal)
        im.save(os.path.join(KOK, "data", ad), optimize=True, transparency=0)
        return k.shape
    sek = yaz(top, {c: v[4] for c, v in TOPLULUK.items()}, "hayvan.png")
    yaz(zc, {c: v[1] for c, v in ZENGIN.items()}, "hayvan_zengin.png")
    # kart verisi (aynı ızgarada): R = topluluk, G = zenginlik sınıfı, B = zenginlik × 250
    v = np.stack([top, zc, np.clip(np.round(R * 250), 0, 250).astype(np.uint8)], -1)
    Image.fromarray(v.astype(np.uint8), "RGB").save(os.path.join(KOK, "data", "hayvan_veri.png"), optimize=True)
    kesit = Gz.kesit
    veri = dict(ne="Dünyam hayvan toplulukları ve tür zenginliği (hayvan/hayvan.py); yöntem HAYVAN.md",
                kesit=kesit, kodlar="hayvan.png (topluluk), hayvan_zengin.png (zenginlik sınıfı); hayvan_veri.png R topluluk, G zenginlik sınıfı, B zenginlik × 250",
                topluluklar={str(c): dict(ad=a, kisa=KISA.get(c, a), ne=n, hayvanlar=h, ornek=o, renk=list(r), pay=round(pay_t[c], 4))
                             for c, (a, n, h, o, r) in TOPLULUK.items()},
                zenginlik={str(c): dict(ad=a, renk=list(r), pay=round(pay_z[c], 4)) for c, (a, r) in ZENGIN.items()})
    with open(os.path.join(KOK, "data", "hayvan.json"), "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, indent=1)
    print("hayvan.png %dx%d %.0f KB, hayvan_zengin.png %.0f KB, hayvan_veri.png %.0f KB" % (
        sek[1], sek[0], *(os.path.getsize(os.path.join(KOK, "data", f)) / 1024 for f in ("hayvan.png", "hayvan_zengin.png", "hayvan_veri.png"))))


if __name__ == "__main__":
    main()
