"""Yüzey çökel türü kurallarının (kaya_taslak.py ortu_turu) gerçek Dünya'da ayarı (9 Aralık; sahibi: "Bu eksikleri, tam
olmayanları, uyumluluk sorunları üzerine çalışalım").

Gözlem: GUM v1.0 (Börker, Hartmann, Amann, Romero-Mujalli 2018, PANGAEA doi:10.1594/PANGAEA.884822), 0,5° ızgara sürümü
(hücrenin baskın çökel sınıfı). Sınıf kodunun ilk harfi tür (öznitelik tablosunun açıklamalarından okundu): A alüvyon
(Ae nehir-rüzgâr, Af yelpaze, Al nehir-göl, Ap taşkın ovası, At taraça), C yamaç (Ca alüvyon-yamaç), E rüzgâr (Ed kumul,
Eu ayrılmamış rüzgâr kumu, El lös, Ea lösle alüvyon, Er rüzgâr-göl), G buzul (Gt till, Gf buzul-akarsu, Gl buzul gölü,
Gp buz önü, Gm buzul-deniz), L göl, P evaporit (Pp playa, Ps tuzla), O turba, I piroklastik, M deniz, Y kıyı, U ayrılmamış,
Du buz, W su, Z insan yapısı.

Model girdileri iki dünyada aynı tanımla: Köppen (çöl BW, bozkır BS, tropik A), yerel rölyef (~45 km pencere), son buzul
çağı buzu (gerçek Dünya'da gevsek_ayar.py'nin kaba kutuları), çukurluk. Nehir koridoru ve tuz gölü gerçek Dünya'da bu
ızgarada yok: alüvyon yalnız "nemli düz ova" koluyla, tuzla yalnız "çölde kapalı çukur" koluyla sınanır.
Ölçüt: gevşek örtü kuralının örttüğü ve GUM'un tanımlı olduğu (U, Du, W, Z dışı) hücrelerde alan ağırlıklı doğru tür payı eksi tür paylarının
sapması (toplam değişim uzaklığı); eşikler koordinat taramasıyla. Yalnız doğrulukla lös siliniyordu, tür başına isabetle
%5 yerine %19'a şişiyordu.

    python uretim/kaya/yuzey_ayar.py gercek/_ham/gum/GUM_v1.0     # ~1 dk; gum_v1.0_0point5deg.txt.asc ve classnames.txt

İndirme: https://hs.pangaea.de/Maps/Boerker-etal_2018/Boerker_et_al_GUM_v1.0.zip (1,4 GB) içindeki GUM_v1.0.zip'ten
yalnız bu iki dosya gerekir (~40 KB). Arşiv sıkıştırılmadan saklanmış (stored) iç içe zip olduğundan HTTP aralık
istekleriyle uzaktan okunabilir; 9 Aralık'ta böyle alındı. Gerçek Dünya atlasının z3 Köppen ve z4 yükseklik döşemeleri
(gercek/veri) de okunur.

Çıktı: uretim/kaya/yuzey_ayar.json (eşikler, gerçek Dünya'da tür payları ve doğruluk).
"""
import json, os, sys, csv
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
AYAR = os.path.join(BURASI, "yuzey_ayar.json")
TUR = ["", "aluvyon", "kumul", "los", "buzul", "yamac", "tuzla", "karisik"]
# GUM kodu -> tür (1-7); None: değerlendirme dışı
def gum_tur(kod):
    if kod in ("Ed", "Eu"): return 2
    if kod in ("El", "Ea"): return 3
    if kod == "Er": return 7
    t = kod[0]
    return {"A": 1, "Y": 1, "C": 5, "G": 4, "L": 6, "P": 6, "O": 7, "I": 7, "M": 7}.get(t)


def asc_oku(yol):
    bas = {}
    with open(yol) as f:
        for _ in range(6):
            k, v = f.readline().split(); bas[k.lower()] = float(v)
        a = np.loadtxt(f)
    return a, bas


def turle(E, col, bozkir, tropik, kurak, buz, fark, cukur, km_y, km_x):
    """ortu_turu'nun nehir ve tuz gölü dışındaki kolları; E eşikler. Bütün hücreler için tür."""
    H, W = fark.shape
    tur = np.zeros((H, W), np.uint8); bos = np.ones((H, W), bool)
    def ata(m, t):
        m_ = bos & m; tur[m_] = t; bos[m_] = False
    s = (km_y, float(np.mean(km_x)))
    uzak = lambda m_: ndimage.distance_transform_edt(~m_, sampling=s) if m_.any() else np.full((H, W), 1e9)
    d_buz = uzak(buz)
    col_ic = col & (uzak(~col) > E["kumul_ic_km"])
    kaynak = col_ic | buz
    ata(col & cukur, 6)
    ata(buz | ((d_buz < E["buz_on_km"]) & (fark < E["buz_on_fark"])), 4)
    ata(col_ic & (fark < E["kumul_fark"]), 2)
    ata(~tropik & ~col & (uzak(kaynak) < E["los_kaynak_km"]) & (fark < E["buz_on_fark"]), 3)
    ata(fark >= E["yamac_fark"], 5)
    ata((~kurak | (E.get("ova_kurakta", 0) > 0)) & (fark < E["ova_fark"]), 1)
    ata(np.ones((H, W), bool), 7)
    return tur


def main(gum_dizin):
    gd = _Y.GERCEK
    sys.path.insert(0, os.path.join(gd, "uret"))
    _Y.ekle("kaya", "iklim")
    import gevsek_ayar as GV
    from kaya_taslak import ORTU_AYAR_EL as ORTU_AYAR
    adlar = {}
    with open(os.path.join(gum_dizin, "classnames.txt"), encoding="latin1") as f:
        for r in csv.DictReader(f, delimiter=";"):
            adlar[int(r["Value"])] = r["XX"]
    g, bas = asc_oku(os.path.join(gum_dizin, "gum_v1.0_0point5deg.txt.asc"))
    g = g[::-1]                                                        # güneyden kuzeye
    nr, nc = g.shape
    lat = bas["yllcorner"] + (np.arange(nr) + 0.5) * bas["cellsize"]; lon = bas["xllcorner"] + (np.arange(nc) + 0.5) * bas["cellsize"]
    gozlem = np.zeros((nr, nc), np.uint8)
    for v, kod in adlar.items():
        t = gum_tur(kod)
        if t: gozlem[g == v] = t
    # gerçek Dünya girdileri (z3 -> 0,5°): Köppen, yükseklik
    GT = GV._yukle("gercek_tarim", os.path.join(gd, "uret", "tarim.py"))
    z4, _ = GT.yukseklik_z4()
    z3 = z4.reshape(z4.shape[0] // 2, 2, z4.shape[1] // 2, 2).mean((1, 3)); del z4
    H3, W3 = z3.shape
    lat3 = 90 - (np.arange(H3) + 0.5) * 180 / H3; lon3 = -180 + (np.arange(W3) + 0.5) * 360 / W3
    kop = GT.birlestir_doseme("kop", 3, kanal=1)
    kod = np.array(json.load(open(os.path.join(gd, "veri", "kop.json")))["adlar"])[kop]
    kara3 = kop > 0
    km3 = 180 / H3 * 111.2
    # yerel rölyef ~45 km (Dünyam'da 13 ince piksel × 3,7 km): z3 4,9 km'de 9 piksel
    zz = np.where(kara3, z3, 0.0)
    fark3 = ndimage.maximum_filter(zz, 9) - ndimage.minimum_filter(zz, 9)
    yum = ndimage.gaussian_filter(zz * kara3, 60 / km3) / np.maximum(ndimage.gaussian_filter(kara3.astype(np.float32), 60 / km3), 1e-3)
    cuk3 = (zz - yum < -ORTU_AYAR["cukur_dz"]) & (fark3 < ORTU_AYAR["cukur_fark"])
    ii = np.clip(((90 - lat) / 180 * H3).astype(int), 0, H3 - 1); jj = np.clip(((lon + 180) / 360 * W3).astype(int), 0, W3 - 1)
    def ort(a):                                                       # 0,5° hücresinin (~11 × 11 z3 pikseli) ortalaması
        return ndimage.uniform_filter(a.astype(np.float32), 11)[ii][:, jj]
    col = ort(np.char.startswith(kod, "BW")) >= 0.5; bozkir = ort(np.char.startswith(kod, "BS")) >= 0.5
    tropik = ort(np.char.startswith(kod, "A")) >= 0.5
    kurak = ort(np.char.startswith(kod, "B")) >= 0.5
    fark = ndimage.uniform_filter(fark3, 11)[ii][:, jj]
    cukur = ort(cuk3) >= 0.3
    buz = GV.lgm_kutu(lat, lon)
    kara = ort(kara3) >= 0.5
    km_y = 0.5 * 111.2; km_x = km_y * np.maximum(np.cos(np.radians(lat)), 0.05)
    # kapsam Dünyam'la aynı: yalnız gevşek örtü kuralının (gevsek_ayar.py) örttüğü hücreler. GUM ızgarası dağlardaki yamaç
    # çökelini de sayar; Dünyam'da türler yalnız gevşek örtünün içinde dağıtılır (ilk ayar bu yüzden alüvyonu %57'ye çıkardı)
    X = GV.ozellik(z3, km3, km3 * np.maximum(np.cos(np.radians(lat3)), 0.05), kara3, np.char.startswith(kod, "BW"),
                   np.char.startswith(kod, "BS"), GV.lgm_kutu(lat3, lon3))
    GA = json.load(open(os.path.join(BURASI, "gevsek_ayar.json")))
    gev3 = kara3 & (1 / (1 + np.exp(-np.clip(X @ np.array(GA["katsayi"], np.float32), -30, 30))) >= GA["esik"]); del X
    gevsek = ort(gev3) >= 0.5
    gec = kara & gevsek & (gozlem > 0) & (np.abs(lat)[:, None] < 72)
    w = np.cos(np.radians(lat))[:, None] * gec

    def uyum(E):
        t = turle(E, col, bozkir, tropik, kurak, buz, fark, cukur, km_y, km_x)
        return float((w * (t == gozlem)).sum() / w.sum()), t

    def olcut(E):
        # doğruluk eksi pay sapması (toplam değişim uzaklığı): yalnız doğrulukla küçük türler (lös) siliniyor, tür başına
        # isabetle de lös %5 yerine %19'a şişiyordu
        u, t = uyum(E)
        sap = 0.5 * sum(abs(float((w * (t == c)).sum() - (w * (gozlem == c)).sum())) for c in range(1, 8)) / w.sum()
        return u - sap

    ANAH = ["buz_on_km", "buz_on_fark", "kumul_ic_km", "kumul_fark", "los_kaynak_km", "ova_fark", "yamac_fark"]
    E = {k: float(ORTU_AYAR[k]) for k in ANAH}
    ANAH = ANAH + ["ova_kurakta"]; E["ova_kurakta"] = 0.0
    once, t0 = uyum(E)
    IZ = {"buz_on_km": [0, 30, 60, 120, 200, 300], "buz_on_fark": [100, 150, 200, 300, 500],
          "kumul_ic_km": [0, 40, 80, 150, 250, 400], "kumul_fark": [80, 150, 250, 400],
          "los_kaynak_km": [100, 250, 400, 600, 900], "ova_fark": [30, 60, 100, 150, 250],
          "yamac_fark": [100, 150, 250, 400, 600, 900, 1500], "ova_kurakta": [0, 1]}
    for tur in range(5):
        for k in ANAH:
            en, ei = -1, E[k]
            for v in IZ[k]:
                E2 = dict(E, **{k: float(v)})
                u = olcut(E2)
                if u > en + 1e-6: en, ei = u, float(v)
            E[k] = ei
        print("tur %d: ölçüt %.3f uyum %.3f %s" % (tur, olcut(E), uyum(E)[0], E), flush=True)
    son, t = uyum(E)
    top = w.sum()
    pay_g = {TUR[c]: round(float((w * (gozlem == c)).sum() / top), 4) for c in range(1, 8)}
    pay_m = {TUR[c]: round(float((w * (t == c)).sum() / top), 4) for c in range(1, 8)}
    pay_0 = {TUR[c]: round(float((w * (t0 == c)).sum() / top), 4) for c in range(1, 8)}
    dogru = {TUR[c]: round(float((w * (gozlem == c) * (t == c)).sum() / max((w * (gozlem == c)).sum(), 1e-9)), 3) for c in range(1, 8)}
    # yazı tura düzeyi: her hücreye en yaygın tür
    taban = max(pay_g.values())
    print("uyum: önceki eşikler %.3f, ayarlı %.3f (hep en yaygın tür %.3f)" % (once, son, taban))
    for c in range(1, 8):
        print("  %-8s gözlem %%%4.1f  önceki %%%4.1f  ayarlı %%%4.1f  doğru %%%3.0f" % (TUR[c], 100 * pay_g[TUR[c]], 100 * pay_0[TUR[c]], 100 * pay_m[TUR[c]], 100 * dogru[TUR[c]]))
    json.dump(dict(ne="Yüzey çökel türü eşikleri, gerçek Dünya'da ayarlı (uretim/kaya/yuzey_ayar.py)",
                   kaynak="GUM v1.0 0,5° (Börker vd. 2018); Gerçek Dünya atlasının z3 Köppen ve yüksekliği",
                   esik=E, uyum=round(son, 4), uyum_onceki=round(once, 4), uyum_en_yaygin=round(taban, 4),
                   pay_gozlem=pay_g, pay_onceki=pay_0, pay_model=pay_m, dogru=dogru),
              open(AYAR, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
