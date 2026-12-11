"""Toprağın bölgesel tabanı gerçek Dünya'da ayarlı (9 Aralık; sahibi: "Bu eksikleri, tam olmayanları, uyumluluk
sorunları üzerine çalışalım").

Eski taban biyomdan sabit bir eşlemeydi (tayga Podzol, çöl Calcisol, savan Lixisol...). Aynı kural gerçek Dünya'nın
iklimine uygulanınca SoilGrids 2.0 ile alan ağırlıklı uyumu %21 çıktı (sıcak çölde gerçek toprak Arenosol ve Leptosol,
taygada çoğu Cambisol). Yeni taban gerçek Dünya'dan öğrenilmiş bir koşullu tablo: her (biyom, nem oranı, en soğuk ay,
rölyef, gevşek örtü) kutusunda SoilGrids'in toprak dağılımı. Kutu seyrekse geri çekilir (önce gevşek örtü, sonra rölyef,
en soğuk ay, nem oranı bırakılır). Seçim olasılık × sınıf ağırlığı en büyük; ağırlıklar tahmin edilen payları gerçek
Dünya'nın paylarına eşitleyecek biçimde ayarlanır (yinelemeli). Azonal topraklar tabloya girmez, Dünyam'da kendi
kurallarıyla üstüne konur: Fluvisol (nehir), Andosol (volkan), rendzik Leptosol (kireçtaşı).

Girdiler, iki dünyada aynı tanımla:
  biyom       bitki.py kuralları (gerçek Dünya'da WorldClim 10' üstünde, uretim/bitki/yapi_ayar.py gercek_girdi)
  nem oranı   gerçek / olası buharlaşma (alfa)
  en soğuk ay °C
  rölyef      50 km'lik pencerede en yüksek - en düşük (gerçek Dünya'da Gerçek Dünya atlasının z4 yüksekliği, z3'e)
  gevşek örtü gerçek Dünya'da uretim/kaya/gevsek_ayar.py'nin lojistik kuralı, Dünyam'da kaya haritasının örtüsü

    python uretim/toprak/toprak_ayar.py gercek/_ham/yapi gercek/_ham/soilgrids_wrb_z4.npy     # ~2 dk

Çıktı: uretim/toprak/toprak_ayar.json (tablo, ağırlıklar, gerçek Dünya'daki uyum ve paylar).
"""
import json, os, sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
AYAR = os.path.join(BURASI, "toprak_ayar.json")
SG_AD = ["Acrisols", "Albeluvisols", "Alisols", "Andosols", "Arenosols", "Calcisols", "Cambisols", "Chernozems",
         "Cryosols", "Durisols", "Ferralsols", "Fluvisols", "Gleysols", "Gypsisols", "Histosols", "Kastanozems",
         "Leptosols", "Lixisols", "Luvisols", "Nitisols", "Phaeozems", "Planosols", "Plinthosols", "Podzols",
         "Regosols", "Solonchaks", "Solonetz", "Stagnosols", "Umbrisols", "Vertisols"]
# SoilGrids'in 30 türü -> Dünyam kodu (toprak.py TOPRAK). Yakın türler birleşir: Phaeozem Chernozem'e (çayır kara
# toprağı), Albeluvisol Luvisol'e, Alisol Acrisol'e, Nitisol ve Plinthosol Ferralsol'e, Gypsisol ve Durisol Calcisol'e,
# Solonetz Kastanozem'e, Stagnosol ve Planosol Gleysol'e (mevsimlik ıslak), Umbrisol Cambisol'e.
SG_DUNYAM = {"Ferralsols": 1, "Nitisols": 1, "Plinthosols": 1, "Lixisols": 2, "Acrisols": 3, "Alisols": 3, "Luvisols": 4,
             "Albeluvisols": 4, "Cambisols": 5, "Umbrisols": 5, "Podzols": 6, "Chernozems": 7, "Phaeozems": 7,
             "Kastanozems": 8, "Solonetz": 8, "Cryosols": 9, "Calcisols": 10, "Gypsisols": 10, "Durisols": 10,
             "Leptosols": 11, "Andosols": 12, "Solonchaks": 13, "Fluvisols": 14, "Vertisols": 16, "Arenosols": 17,
             "Regosols": 19, "Histosols": 20, "Gleysols": 21, "Stagnosols": 21, "Planosols": 21}
AZONAL = (12, 14)            # Andosol, Fluvisol: tabloya girmez, Dünyam'da volkan ve nehir kuralıyla
KUTU = dict(alfa=[0.05, 0.15, 0.3, 0.5, 0.7, 0.85], Tc=[-25.0, -15.0, -5.0, 2.0, 10.0, 18.0], rolyef=[100.0, 300.0, 700.0, 1500.0])
EN_AZ = float(os.environ.get("EN_AZ", 25.0))   # kutu alt sınırı (10' piksel, cos enlem ağırlıklı); 100, 400, 1500 bölge dışı uyumu artırmadı
SEVIYE = [(0, 1, 2, 3, 4), (0, 1, 2, 3), (0, 1, 2), (0, 1), (0,)]     # biyom, alfa, Tc, rölyef, gevşek; geri çekilme


def rolyef_km(z, km_y, kara, km=50.0):
    p = max(3, int(round(km / km_y)) | 1)
    # yuvarlak pencere (9 Aralık): kare pencere haritada kare rölyef basamakları, toprakta kare lekeler çiziyordu
    # (sahibi: "elle kabaca boyanmış gibi"); ayar ve Dünyam aynı pencereyi kullanır
    r = np.arange(p) - p // 2; disk = (r[:, None] ** 2 + r[None] ** 2) <= (p // 2 + 0.5) ** 2
    dol = np.where(kara, np.maximum(z, 0), 0.0); h = p // 2
    dolgu = lambda a: np.pad(np.pad(a, ((h, h), (0, 0)), mode="edge"), ((0, 0), (h, h)), mode="wrap")  # dikey kenar, yatay sarmal
    yuk = ndimage.maximum_filter(dolgu(np.where(kara, dol, -1e4)), footprint=disk)[h:-h, h:-h]
    alc = ndimage.minimum_filter(dolgu(np.where(kara, dol, 1e5)), footprint=disk)[h:-h, h:-h]
    return np.clip(yuk - alc, 0, 1e4)


def kodla(kb, alfa, Tc, rolyef, gevsek):
    """Kutu indeksleri (N, 5)."""
    return np.stack([kb.astype(np.int64), np.digitize(alfa, KUTU["alfa"]), np.digitize(Tc, KUTU["Tc"]),
                     np.digitize(rolyef, KUTU["rolyef"]), gevsek.astype(np.int64)], -1)


def anahtar(K, sev):
    k = np.zeros(K.shape[0], np.int64)
    for i in SEVIYE[sev]:
        k = k * 32 + K[:, i]
    return k * 8 + sev


def tablo_kur(K, y, w, siniflar):
    """Her seviyede kutu -> sınıf dağılımı (yalnız EN_AZ üstü kutular)."""
    T = {}
    ci = {c: i for i, c in enumerate(siniflar)}
    yi = np.array([ci.get(int(v), -1) for v in range(256)])[y]
    for sev in range(len(SEVIYE)):
        a = anahtar(K, sev)
        u, inv = np.unique(a, return_inverse=True)
        M = np.zeros((len(u), len(siniflar)))
        np.add.at(M, (inv[yi >= 0], yi[yi >= 0]), w[yi >= 0])
        for j in np.flatnonzero(M.sum(1) >= EN_AZ * np.median(w)):
            T[int(u[j])] = M[j] / M[j].sum()
    return T


def olasilik(K, T, n):
    P = np.zeros((K.shape[0], n)); dolu = np.zeros(K.shape[0], bool)
    for sev in range(len(SEVIYE)):
        a = anahtar(K, sev)
        for i in np.flatnonzero(~dolu):
            v = T.get(int(a[i]))
            if v is not None:
                P[i] = v; dolu[i] = True
    return P


def olasilik_hizli(K, T, n):
    """olasilik() ile aynı, benzersiz kutular üstünden."""
    u, inv = np.unique(K, axis=0, return_inverse=True)
    return olasilik(u, T, n)[inv.ravel()]


def sec(P, agirlik):
    return np.argmax(P * agirlik[None], 1)


def tablo_yukle():
    A = json.load(open(AYAR, encoding="utf-8"))
    T = {int(k): np.array(v) for k, v in A["tablo"].items()}
    return A, T


def main(ham_yapi, sg_yol):
    t0 = time.time()
    _Y.ekle("bitki", "ortak", "su", "iklim", "kaya")
    import yapi_ayar
    import gevsek_ayar as GV
    G = yapi_ayar.gercek_girdi(ham_yapi, rf_oku=False)
    kb, alfa, Tc, lat, kara = G["kb"], G["alfa"], G["Tc"], G["lat"], G["kara"]
    H, W = kb.shape
    # SoilGrids z4 -> 10' çoğunluk
    sg4 = np.load(sg_yol, mmap_mode="r"); Hs, Ws = sg4.shape
    sg = np.full((H, W), 255, np.uint8); ci = np.arange(Ws) * W // Ws
    for r in range(H):
        blk = np.asarray(sg4[r * Hs // H:(r + 1) * Hs // H])
        c = np.bincount((np.broadcast_to(ci, blk.shape).ravel() * 32 + np.where(blk == 255, 31, blk).ravel()), minlength=W * 32).reshape(W, 32)
        c[:, 31] = 0
        sg[r] = np.where(c.sum(1) > 0, c.argmax(1), 255)
    y = np.zeros((H, W), np.uint8)
    for i, a in enumerate(SG_AD):
        y[sg == i] = SG_DUNYAM[a]
    # rölyef ve gevşek örtü: Gerçek Dünya atlasının z4 yüksekliği z3'e, Köppen z3 (gevsek_ayar.py ile aynı)
    gd = _Y.GERCEK
    sys.path.insert(0, os.path.join(gd, "uret"))
    GT = GV._yukle("gercek_tarim", os.path.join(gd, "uret", "tarim.py"))
    z4, _ = GT.yukseklik_z4()
    z3 = z4.reshape(z4.shape[0] // 2, 2, z4.shape[1] // 2, 2).mean((1, 3)); del z4
    H3, W3 = z3.shape
    lat3 = 90 - (np.arange(H3) + 0.5) * 180 / H3; lon3 = -180 + (np.arange(W3) + 0.5) * 360 / W3
    km_y = 180 / H3 * 111.2; km_x = km_y * np.maximum(np.cos(np.radians(lat3)), 0.05)
    kop = GT.birlestir_doseme("kop", 3, kanal=1)
    adlar = json.load(open(os.path.join(gd, "veri", "kop.json")))["adlar"]
    kod = np.array(adlar)[kop]
    kara3 = (z3 > 0) | (kop > 0)
    X = GV.ozellik(z3, km_y, km_x, kara3, np.char.startswith(kod, "BW"), np.char.startswith(kod, "BS"), GV.lgm_kutu(lat3, lon3))
    GA = json.load(open(os.path.join(_Y.U("kaya"), "gevsek_ayar.json")))
    pg = 1 / (1 + np.exp(-np.clip(X @ np.array(GA["katsayi"], np.float32), -30, 30)))
    gev3 = kara3 & (pg >= GA["esik"])
    rol3 = rolyef_km(z3, km_y, kara3)
    ii = ((np.arange(H) + 0.5) * H3 / H).astype(int); jj = ((np.arange(W) + 0.5) * W3 / W).astype(int)
    gevsek = ndimage.uniform_filter(gev3.astype(np.float32), 4)[ii][:, jj] >= 0.5
    rolyef = ndimage.maximum_filter(rol3, 3)[ii][:, jj]
    del X, pg, rol3, gev3, z3
    print("girdiler %.0f s" % (time.time() - t0), flush=True)

    gec = (kb > 0) & (y > 0) & (lat[:, None] > -60)
    w = (np.cos(np.radians(lat))[:, None] * np.ones((1, W)))[gec]
    K = kodla(kb[gec], alfa[gec], Tc[gec], rolyef[gec], gevsek[gec])
    yy = y[gec]
    egit = ~np.isin(yy, AZONAL)
    siniflar = sorted(set(SG_DUNYAM.values()) - set(AZONAL))
    n = len(siniflar)
    yi = np.searchsorted(siniflar, yy)

    def kur_ve_degerlendir(m_egit, m_test):
        T = tablo_kur(K[m_egit], yy[m_egit], w[m_egit], siniflar)
        P = olasilik_hizli(K, T, n)
        hedef = np.array([w[m_egit & (yy == c)].sum() for c in siniflar]); hedef /= hedef.sum()
        ag = np.ones(n)
        for _ in range(40):
            s = sec(P[m_egit], ag)
            pay = np.bincount(s, weights=w[m_egit], minlength=n); pay /= pay.sum()
            ag *= np.clip((hedef / np.maximum(pay, 1e-6)) ** 0.5, 0.5, 2.0)
        s = sec(P, ag)
        mt = m_test & egit
        return T, ag, s, float((w[mt] * (s[mt] == yi[mt])).sum() / w[mt].sum())

    # bölge dışı sınama: batı ve doğu yarıküre birbirini tahmin eder
    lon = -180 + (np.arange(W) + 0.5) * 360 / W
    bati = (np.ones((H, 1)) * (lon[None] < 20))[gec].astype(bool)
    _, _, _, u_bd = kur_ve_degerlendir(egit & bati, ~bati)
    _, _, _, u_db = kur_ve_degerlendir(egit & ~bati, bati)
    T, ag, s, u = kur_ve_degerlendir(egit, np.ones_like(egit))
    # eski taban (biyom eşlemesi) aynı yerde
    BOLGESEL = {1: 1, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 6, 9: 4, 10: 8, 12: 9, 13: 10, 14: 10, 15: 9, 16: 2, 17: 11}
    eski = np.full(kb.shape, 10, np.uint8)
    for a, b in BOLGESEL.items():
        eski[kb == a] = b
    P_ = sum(G["P"])
    eski[(kb == 11) & (P_ >= 400)] = 7; eski[(kb == 11) & (P_ < 400)] = 8
    eski[(kb == 10) & (P_ < 500)] = 10; eski[(kb == 10) & (P_ >= 500)] = 2
    eski = eski[gec]
    u_eski = float((w[egit] * (eski[egit] == yy[egit])).sum() / w[egit].sum())
    tah = np.array(siniflar)[s]
    pay_g = {int(c): round(float(w[egit & (yy == c)].sum() / w[egit].sum()), 4) for c in siniflar}
    pay_m = {int(c): round(float(w[egit & (tah == c)].sum() / w[egit].sum()), 4) for c in siniflar}
    dogru = {int(c): round(float(w[egit & (yy == c) & (tah == c)].sum() / max(w[egit & (yy == c)].sum(), 1e-9)), 3) for c in siniflar}
    print("uyum: eski taban %.3f, yeni %.3f; bölge dışı batı->doğu %.3f, doğu->batı %.3f" % (u_eski, u, u_bd, u_db))
    for c in siniflar:
        print("  %2d gözlem %%%5.1f  model %%%5.1f  doğru %%%4.0f" % (c, 100 * pay_g[c], 100 * pay_m[c], 100 * dogru[c]))
    json.dump(dict(ne="Toprağın bölgesel tabanı, gerçek Dünya'da ayarlı (uretim/toprak/toprak_ayar.py)",
                   kaynak="SoilGrids 2.0 WRB en olası sınıf (Poggio vd. 2021) z4 -> 10' çoğunluk; WorldClim 2.1 10'",
                   kutu=KUTU, seviye=SEVIYE, siniflar=siniflar, agirlik=[round(float(v), 4) for v in ag],
                   uyum=round(u, 4), uyum_eski=round(u_eski, 4), uyum_bolge_disi=[round(u_bd, 4), round(u_db, 4)],
                   pay_gozlem=pay_g, pay_model=pay_m, dogru=dogru,
                   azonal_gozlem={int(c): round(float(w[yy == c].sum() / w.sum()), 4) for c in AZONAL},
                   tablo={str(k): [round(float(x), 3) for x in v] for k, v in T.items()}),
              open(AYAR, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("toprak_ayar.json %.0f KB, %d kutu" % (os.path.getsize(AYAR) / 1024, len(T)))
    if os.environ.get("TOPRAK_HARITA"):
        # Gerçek Dünya atlasının Toprak katmanındaki "model" seçeneği (gercek/uret/toprak_gozlem.py okur):
        # tablonun gerçek Dünya'daki tahmini, 10' ızgarada; 0 = tahmin yok (deniz, buz, 60°G güneyi)
        M = np.zeros((H, W), np.uint8); M[gec] = tah
        np.save(os.environ["TOPRAK_HARITA"], M)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
