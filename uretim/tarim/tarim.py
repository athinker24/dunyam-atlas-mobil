"""Tarımsal verimlilik ve en uygun ekinler (5 Aralık, ekin modeli), 0-100.

    python uretim/tarim/tarim.py            # ~15 dk; data/tarim*.png, tarim*_veri.png, tarim.json yazar

Sahibi: "Bizim dünyanın tarım hesaplaması üzerine çalışalım… daha detaylı", sonra "16-17. yy teknolojisi… en uygun
ekin, ikinci ve üçüncü de olsun… yıllar arası değişkenliğe gerek yok". Araştırma belge/arastirma/TARIM_ETKENLER.md; yöntem
uretim/tarim/ekin.py (GAEZ v4'ün sadeleştirilmiş sürümü), ekin gereksinimleri uretim/tarim/ekinler.py (EcoCrop, GAEZ, FAO 29).
Gerçek Dünya sınaması uretim/tarim/dunya_sina.py (WorldClim, 33 nokta).

Her kara hücresinde 22 ekin değerlendirilir; puan en uygun ekinin uygunluğu x ürün ağırlığı. Kart: ilk üç ekin ve
puanları, en uygunun beş etkeni (ısı, su, ıslaklık, toprak, arazi), ekim zamanı, yılda ürün sayısı, nadas payı.
İki varyant: nehirle sulamalı (varsayılan; yasam.su_agirligi) ve yalnız yağmur. Girdiler ince ızgarada
(uretim/ortak/ince.py): aylık sıcaklık ince yükseklikle, yağış ara değer, toprak türü uretim/toprak/_toprak_ince.npz, eğim kaba
ızgarada (sahibinin onayladığı eşik) hesaplanıp büyütülür.
"""
import json, os, sys, time
import numpy as np
from PIL import Image
from scipy import ndimage
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
sys.path.insert(0, BURASI)
sys.path.insert(0, os.path.join(_Y.U("ortak"))); sys.path.insert(0, os.path.join(_Y.U("su"))); _Y.ekle("iklim")
sys.path.insert(0, os.path.join(_Y.U("toprak")))
import akim
import toprak as tp
import yasam as ys
import ekin as M
import ekinler as EK

# kod: (ad, açıklama, Dünya'da örnek, renk, alt sınır puan)
# Sınıflar (5 Aralık): GAEZ v4 uygunluk sınıfları, en yüksek ulaşılabilir verimin yüzdesi (Tablo, s. 128): çok uygun
# 80-100, uygun 60-80, orta 40-60, marjinal 20-40, çok marjinal < 20; puanımız aynı ölçekte (ekinin en iyi koşuldaki
# değerinin yüzdesi x ürün ağırlığı). 10'un altı "elverişsiz" (ekin haritasında "ekilmez"). Eski eşikler (15, 35, 55,
# 78, 92) eski modelin GAEZ dağılımına kalibre puanı içindi.
SINIF = {
    1: ("Elverişsiz", "Ekin yetişmez: don, çöl, buz ya da çok dik ve yüksek arazi.",
        "Sahra'nın içi, Tibet Platosu, Sibirya'nın kuzeyi", (110, 84, 70), 0),
    2: ("Çok düşük", "Yalnız otlatma ya da riskli, kıt ekim yapılabilir; verim çoğu yıl yetersizdir.",
        "Sahel'in kuzeyi, İç Asya kurak bozkırı", (190, 128, 78), 10),
    3: ("Düşük", "Ağır bir kısıt var: kısa büyüme mevsimi, kuraklık, fakir toprak ya da eğim.",
        "Kanada Kalkanı'nın güneyi, Patagonya", (214, 176, 92), 20),
    4: ("Orta", "Ekim yapılır; belirgin bir kısıt verimi sınırlar.",
        "Orta Anadolu, Sahel, Amazon'un yıkanmış toprakları", (196, 206, 100), 40),
    5: ("Yüksek", "Büyüme mevsimi, su ve toprak büyük ölçüde uygun; kısıtlar hafif.",
        "Ukrayna, Paris Havzası, Kuzeydoğu ABD", (120, 184, 90), 60),
    6: ("Çok yüksek", "Dört etken de uygun: derin toprak, yeterli su, uzun büyüme mevsimi, düz arazi.",
        "Po Ovası, Kuzey Çin Ovası, Ganj Ovası", (38, 138, 82), 80),
    7: ("Buz", "Kalıcı buz örtüsü.", "Antarktika, Grönland", (232, 236, 240), None),
}
ESIKLER = [SINIF[c][4] for c in range(1, 7)]

ETKEN = [
    ("Isı", "büyüme döneminin sıcaklığı, don, çiçeklenmede sıcak, kış dayanımı"),
    ("Su", "yağmur ve toprakta tutulan suyun ekinin ihtiyacını karşılaması; sulamalı seçenekte nehre erişim"),
    ("Islaklık", "uzun ve nemli sezonun zararlı, hastalık ve toprak işleme kaybı"),
    ("Toprak", "toprak türünün besin, derinlik, drenaj, tuz ve pH uygunluğu"),
    ("Arazi", "eğim"),
]
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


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


def girdiler():
    d = akim.hesapla(os.path.join(_Y.U("buzul"), "_iklim_bugun025.npz"))
    z, lat, lon = d["z"], d["lat"], d["lon"]
    su = np.load(os.path.join(_Y.U("su"), "_su.npz"))
    gol = np.isfinite(su["sev"])
    kara = (z >= 0) & ~gol
    import ince
    Gz = ince.Izgara(lat, lon, kara)
    I = ince.ince_oku()
    tk = np.load(os.path.join(_Y.U("toprak"), "_toprak_ince.npz"))["k"]
    assert I["k"].shape == Gz.shape == tk.shape, "ince girdiler eski: önce bitki/bitki.py, toprak/toprak.py"
    C = ince.iklim(d, Gz, I["z"], su=False)
    sinif = ince.nehirler(Gz, (0.0, 200.0, 2000.0))
    w = ys.su_agirligi(sinif, I["gol"], True, Gz.F) * I["kara"]
    km_y = Gz.dl * 111.32; km_x = Gz.dn * 111.32 * np.cos(np.radians(np.mean(Gz.lat)))
    kiyi = ndimage.distance_transform_edt(I["kara"] > 0, sampling=[km_y, km_x]).astype(np.float32)
    return dict(Tay=C["Tay"], Pay=C["Pay"], lat=Gz.lat, z=I["z"], toprak=tk, egim=Gz.ara(tp._egim(z), doldur=False),
                w=w.astype(np.float32), kiyi=kiyi, kara=I["kara"], buzul=I["buzul"], wgt=Gz.wgt(I["kara"]), Gz=Gz)


ONBELLEK = os.path.join(BURASI, "_tarim_ekin.npz")      # hesap (~15 dk) önbelleği: --ciz yalnız görselleri yeniden yazar
EKILMEZ, BUZ_E = len(EK.EKINLER) + 1, len(EK.EKINLER) + 2
EKILMEZ_RENK = (78, 70, 64)


def ekin_paleti():
    pal = [12, 24, 34] * 256
    for i, e in enumerate(EK.EKINLER):
        pal[3 * (i + 1):3 * (i + 2)] = list(e["renk"])
    pal[3 * EKILMEZ:3 * EKILMEZ + 3] = list(EKILMEZ_RENK); pal[3 * BUZ_E:3 * BUZ_E + 3] = list(BUZ_RENK)
    return pal


def gezegen():
    import uret
    W = uret.dunya_yukle()
    return M.Gezegen(eksen_deg=W.axial_tilt_deg, yil_gun=W.year_length_days, ekinoks_gun=W.northward_equinox_doy,
                     gun_saat=W.rotation_period_h, gunes=getattr(W, "solar_constant_wm2", 1361.0))


def hesapla(G, g, parca=150000):
    h, wd = G["kara"].shape
    m = G["kara"] & ~G["buzul"]
    ii, jj = np.where(m); n = len(ii)
    K = len(EK.EKINLER)
    cikti = {}
    for ad, sul in (("", True), ("_yagmur", False)):
        cikti[ad] = dict(puan=np.zeros((K, n), np.float16), sira=np.zeros((K, n), np.float16), ekim=np.zeros((K, n), np.uint8),
                         etken=np.zeros((K, 6, n), np.float16), urun=np.zeros(n, np.float32))
    t0 = time.time()
    for a in range(0, n, parca):
        b = min(n, a + parca); r_, c_ = ii[a:b], jj[a:b]
        args = (G["Tay"][:, r_, c_], G["Pay"][:, r_, c_], G["lat"][r_], G["kiyi"][r_, c_], G["z"][r_, c_],
                G["toprak"][r_, c_], G["egim"][r_, c_])
        for ad, sul in (("", True), ("_yagmur", False)):
            w = G["w"][r_, c_] if sul else np.zeros(b - a, np.float32)
            r = M.hesapla(*args, w, g)
            o = cikti[ad]
            o["puan"][:, a:b] = r["puan"]; o["sira"][:, a:b] = r["sira"]; o["ekim"][:, a:b] = r["ekim"]; o["etken"][:, :, a:b] = r["etken"]
            o["urun"][a:b] = r["gosterge"]["urun"]
        print("  %d / %d hücre, %.0f s" % (b, n, time.time() - t0), flush=True)
    np.savez_compressed(ONBELLEK, ii=ii, jj=jj, **{"%s%s" % (k, ad): v for ad, o in cikti.items() for k, v in o.items()})
    return ii, jj, cikti


def yaz(ad, G, ii, jj, o):
    import ince
    h, wd = G["kara"].shape
    K = len(EK.EKINLER)
    pu = o["puan"].astype(np.float32)
    sira = np.argsort(-o["sira"].astype(np.float32), axis=0)[:3]   # ilk üç ekin: uygunluk x değer x yılda hasat (6 Aralık)
    k1, k2, k3 = sira
    ar = np.arange(pu.shape[1])
    p1, p2, p3 = pu[k1, ar], pu[k2, ar], pu[k3, ar]
    et = o["etken"][k1, :, ar].astype(np.float32)               # (n, 6)
    S = np.zeros((h, wd), np.float32); S[ii, jj] = 100 * p1
    def alan(v, dt=np.float32):
        A = np.zeros((h, wd), dt); A[ii, jj] = v; return A
    k = np.clip(np.digitize(S, ESIKLER), 1, 6).astype(np.uint8)
    k[G["buzul"]] = 7; k[~G["kara"]] = 0
    wgt = G["wgt"]
    pay = {c: float(wgt[k == c].sum() / wgt.sum()) for c in SINIF}
    ort = float((S * wgt).sum() / wgt.sum())
    print("== su:", "sulamalı (nehir ve göl kıyısı)" if ad == "" else "yalnız yağmur")
    for c, (a_, *_r) in SINIF.items():
        print("%d %-12s %%%5.1f" % (c, a_, 100 * pay[c]))
    print("kara ortalaması puan %.1f" % ort)
    wk = wgt[ii, jj]
    ekin_pay = {}
    for c, e in enumerate(EK.EKINLER):
        sec = (k1 == c) & (p1 >= 0.10)
        ekin_pay[e["kod"]] = float(wk[sec].sum() / wgt.sum())
    print("en uygun ekin payı:", ", ".join("%s %%%.1f" % (e["ad"], 100 * ekin_pay[e["kod"]]) for e in EK.EKINLER
                                           if ekin_pay[e["kod"]] >= 0.002))
    ind = np.clip(np.round(S), 0, 100).astype(np.uint8) + 1
    ind[G["buzul"]] = 102; ind[~G["kara"]] = 0
    im = Image.fromarray(ince.gol_kenari(ind), "P"); im.putpalette(rampa_paleti())
    im.save(os.path.join(KOK, "data", "tarim%s.png" % ad), optimize=True, transparency=0)
    # en uygun ekin haritası: indeks = ekin + 1; puanı 10'un altındaki yer "ekilmez"
    ek = alan(np.where(p1 >= 0.10, k1 + 1, EKILMEZ), np.uint8)
    ek[G["buzul"]] = BUZ_E; ek[~G["kara"]] = 0
    im = Image.fromarray(ince.gol_kenari(ek), "P"); im.putpalette(ekin_paleti())
    im.save(os.path.join(KOK, "data", "tarim%s_ekin.png" % ad), optimize=True, transparency=0)
    # kart verisi: yarım çözünürlük (~0,066°; telefonda açılınca ~27 MB yerine tam çözünürlükte ~110 MB), dikey 5 bölüm
    #  0: R = sınıf | sulanan << 3 | en zayıf etken << 4, G = puan x 2,5, B = 1. ekin + 1
    #  1: R, G, B = 1. ekinin ısı, su, ıslaklık (0-255)
    #  2: R = toprak, G = arazi (0-255), B = yılda ürün x 50
    #  3: R = 2. ekin + 1, G = 3. ekin + 1, B = 1. ekinin ekim dekadı (0-35; 255 çok yıllık)
    #  4: R = 2. ekin puanı x 2,5, G = 3. ekin puanı x 2,5, B = nadas payı %
    zayif = np.argmin(et[:, :5], axis=1).astype(np.uint8)
    sulanan = (G["w"][ii, jj] >= 0.25) & (ad == "")
    tur = np.array([e["tur"] == "cok" for e in EK.EKINLER])
    ekim = np.where(tur[k1], 255, o["ekim"][k1, ar]).astype(np.uint8)
    nadas = np.where(tur[k1] & (np.array([e["nadas"] for e in EK.EKINLER])[k1] == 0), 0, np.round(100 * (1 - et[:, 5])))
    q = lambda v: np.clip(np.round(v * 255), 0, 255)
    b0 = [alan(k[ii, jj] | (sulanan.astype(np.uint8) << 3) | (zayif << 4), np.uint8),
          alan(np.clip(np.round(250 * p1), 0, 250), np.uint8), alan(k1 + 1, np.uint8)]
    b0[0][~(G["kara"] & ~G["buzul"])] = k[~(G["kara"] & ~G["buzul"])]
    b1 = [alan(q(et[:, 0]), np.uint8), alan(q(et[:, 1]), np.uint8), alan(q(et[:, 2]), np.uint8)]
    b2 = [alan(q(et[:, 3]), np.uint8), alan(q(et[:, 4]), np.uint8), alan(np.round(o["urun"] * 50), np.uint8)]
    b3 = [alan(k2 + 1, np.uint8), alan(k3 + 1, np.uint8), alan(ekim, np.uint8)]
    b4 = [alan(np.clip(np.round(250 * p2), 0, 250), np.uint8), alan(np.clip(np.round(250 * p3), 0, 250), np.uint8),
          alan(nadas, np.uint8)]
    bol = [np.stack(b, -1)[::2, ::2] for b in (b0, b1, b2, b3, b4)]
    Image.fromarray(np.concatenate(bol, 0), "RGB").save(os.path.join(KOK, "data", "tarim%s_veri.png" % ad), optimize=True)
    return pay, ort, ind.shape, bol[0].shape[0], ekin_pay


def main():
    t0 = time.time()
    G = girdiler(); g = gezegen()
    print("girdiler %.0f s; gezegen: gün %.2f saat, eğiklik %.2f°, yıl %.1f gün" % (time.time() - t0, g.gun_saat, g.eksen, g.yil))
    if "--ciz" in sys.argv and os.path.exists(ONBELLEK):
        D = np.load(ONBELLEK); ii, jj = D["ii"], D["jj"]
        C = {ad: {k: D[k + ad] for k in ("puan", "sira", "ekim", "etken", "urun")} for ad in ("", "_yagmur")}
    else:
        ii, jj, C = hesapla(G, g)
    pay, ort, sek, yv, ep = yaz("", G, ii, jj, C[""])
    pay_y, ort_y, _, _, ep_y = yaz("_yagmur", G, ii, jj, C["_yagmur"])
    veri = dict(ne="Dünyam tarımsal verimlilik ve en uygun ekinler (tarim/tarim.py, tarim/ekin.py); yöntem TARIM.md",
                kesit=G["Gz"].kesit, ortalama=round(ort, 1), ortalama_yagmur=round(ort_y, 1), yukseklik=int(yv),
                rampa=[[v, list(c)] for v, c in RAMPA], buz_indeks=102, surum=2,
                kodlar="tarim.png (sulamalı) ve tarim_yagmur.png: paletli, indeks = puan + 1, 102 buz, ince ızgara; "
                       "tarim*_veri.png yarım çözünürlük, dikey 5 bölüm (yukseklik): 0 R sınıf | sulanan<<3 | zayıf etken<<4, "
                       "G puan*2,5, B 1. ekin+1; 1 RGB ısı, su, ıslaklık; 2 R toprak, G arazi, B yılda ürün*50; "
                       "3 R 2. ekin+1, G 3. ekin+1, B ekim dekadı (255 çok yıllık); 4 R 2. puan*2,5, G 3. puan*2,5, B nadas %",
                etkenler=[dict(ad=a, ne=n) for a, n in ETKEN],
                ekilmez=dict(indeks=EKILMEZ, ad="Ekilmez", ne="Hiçbir ekin için uygunluk 10 puanın altında: çok kurak, çok soğuk ya da çok dik.",
                             renk=list(EKILMEZ_RENK)), buz_ekin=BUZ_E,
                ekinler=[dict(kod=e["kod"], ad=e["ad"], grup=e["grup"], cok_yillik=e["tur"] == "cok", renk=list(e["renk"]), deger=e["deger"],
                              pay=round(ep[e["kod"]], 4), pay_yagmur=round(ep_y[e["kod"]], 4)) for e in EK.EKINLER],
                aylar=AYLAR,
                siniflar={str(c): dict(ad=a, ne=nn, ornek=o, renk=list(rr), alt=e, pay=round(pay[c], 4), pay_yagmur=round(pay_y[c], 4))
                          for c, (a, nn, o, rr, e) in SINIF.items()})
    with open(os.path.join(KOK, "data", "tarim.json"), "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, indent=1)
    for f in ("tarim.png", "tarim_veri.png", "tarim_ekin.png", "tarim_yagmur.png", "tarim_yagmur_veri.png", "tarim_yagmur_ekin.png"):
        print("%s %.0f KB" % (f, os.path.getsize(os.path.join(KOK, "data", f)) / 1024))
    print("toplam %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
