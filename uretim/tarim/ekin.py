"""Ekin uygunluğu: aylık iklimden ekine göre tarım puanı, en uygun üç ekin, yılda ürün sayısı (5 Aralık).

Dünyadan bağımsız bir hesap: girdi hücre başına aylık sıcaklık ve yağış, enlem, kıyıya uzaklık, yükseklik, toprak
türü, eğim ve sulama erişimi; gezegenden eksen eğikliği, yıl ve gün uzunluğu. Aynı kod Dünyam'da (uretim/tarim/tarim.py)
ve gerçek Dünya'da (doğrulama) koşar. Yöntem GAEZ v4'ün (Fischer vd. 2021) sadeleştirilmiş bir sürümü; ayrıntı ve
kaynaklar belge/arastirma/TARIM_ETKENLER.md, uretim/tarim/README.md, ekin gereksinimleri uretim/tarim/ekinler.py.

Zaman adımı dekad (yılın 36'da biri). Adımlar:
1. Aylıktan dekada: sıcaklık periyodik doğrusal ara değer, yağış ay içinde eşit; potansiyel buharlaşma Oudin vd.
   (2005), uretim/su/akim.py ile aynı formül (atmosfer üstü ışınım ve sıcaklık). Gündüz ve gece sıcaklığı uygulamanın
   gunlukHazirla modeli (209 ABD istasyonundan istatistiksel; app.js GS katsayıları).
2. Su dengesi: kar kovası (uretim/su/akim.py: kar payı -2..+4 °C, erime 75 mm/°C/ay) ve toprak kovası; gerçek buharlaşma
   toprak suyu kapasitenin yarısının altına inince doğrusal azalır (FAO 56, p = 0.5). Başvuru dengesi 100 mm (GAEZ
   LGP tanımı), ekin dengesi toprağın su tutmasıyla (GAEZ Ek 6-7).
3. Göstergeler: büyüme sezonu LGP (T > 5 °C ve ETa >= 0.4 ETo; GAEZ s. 38), LGPt5, LGPt10, sıcaklık toplamları,
   kalıcı donmuş toprak indeksi (Nelson ve Outcalt 1987), yılda ürün sayısı (GAEZ Tablo 3-6, 3-7).
4. Ekin başına, her ekim dekadı için: sıcaklık (EcoCrop yamuğu), don (EcoCrop KTMP, Hijmans'ın 4 °C payı), çiçeklenme
   sıcağı, su (GAEZ: 1 - Ky(1 - ETa/ETm), bütün döngü ve çiçeklenme), ekimde toprak nemi; en iyi ekim dekadı seçilir.
   Kışlık tahıllar dinlenme, kış dayanımı (kar örtüsüyle) ve vernalizasyonla (GAEZ Ek 4-4). Çok yıllıklar yıl boyu.
5. Hücreye bağlı çarpanlar: ıslaklık (zararlı, hastalık, işlenebilirlik; GAEZ 'b', 'c', 'd'), toprak (GAEZ düşük
   girdi: SQ1 x SQ3 x f(SQ4..SQ7)), eğim, nadas (16-17. yüzyıl için GAEZ orta girdi nadası), kalıcı donmuş toprak.
6. Sıralama (6 Aralık, gerçek Dünya sınamasından; belge/arastirma/TARIM_GERCEK_EKSIKLER.md): puan ekinin uygunluğudur, "en uygun
   ekin" ise uygunluk x değer (ekinler.DEGER, gözlenen tercihten kestirildi) x yılda hasat ile seçilir. Ayrıca:
   besin terimine ekin toleransı (asit, kum, kireç), patateste gece sıcaklığı, serin ekinlerde sıcak mevsim derece-günü.
"""
import numpy as np
import ekinler as EK

ND = 36
KAR_ALT, KAR_UST, ERIME_AY = -2.0, 4.0, 75.0
GS = dict(dtr=[11.942, -1.117, 2.417, 1.071, 0.833], ehi=[0.848, 0.292, -0.246, -0.207, 0.228],
          elo=[2.832, 0.195, -0.198, 0.622, 0.015])


def ss(x, a, b):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def yamuk(x, a, b, c, d):
    """0 (x <= a), 1 (b..c), 0 (x >= d); kenarlar doğrusal (EcoCrop)."""
    x = np.asarray(x, np.float32)
    return np.clip(np.minimum((x - a) / max(b - a, 1e-6), (d - x) / max(d - c, 1e-6)), 0, 1)


class Gezegen:
    def __init__(self, eksen_deg, yil_gun, ekinoks_gun, gun_saat, gunes=1361.0):
        self.eksen, self.yil, self.ekinoks, self.gun_saat, self.gunes = eksen_deg, yil_gun, ekinoks_gun, gun_saat, gunes


def isinim(lat, gunler, g):
    """Günlük ortalama atmosfer üstü ışınım W/m², (len(gunler), len(lat)). app.js gunlukHazirla ile aynı formül."""
    f = np.radians(np.asarray(lat, np.float64))[None, :]
    dec = np.radians(g.eksen) * np.sin(2 * np.pi * (np.asarray(gunler, np.float64)[:, None] - g.ekinoks) / g.yil)
    h0 = np.arccos(np.clip(-np.tan(f) * np.tan(dec), -1, 1))
    return (g.gunes / np.pi * (h0 * np.sin(f) * np.sin(dec) + np.cos(f) * np.cos(dec) * np.sin(h0))).astype(np.float32)


def dekadla(a):
    """(12, n) aylık ortalama -> (36, n) dekad, periyodik doğrusal ara değer (ay ortaları arasında)."""
    x = (np.arange(ND) + 0.5) / 3.0 - 0.5
    i0 = np.floor(x).astype(int); f = (x - i0).astype(np.float32)[:, None]
    return a[i0 % 12] * (1 - f) + a[(i0 + 1) % 12] * f


def orta(x, Tr):
    """Optimum aralığının ortasına yakınlık: ortada 1, optimum kenarında 0.9 (eşit uygun ekinleri ayırır; vr)."""
    a, b, c, d = Tr
    m, h = (b + c) / 2, max((c - b) / 2, 1e-6)
    return (1 - 0.1 * np.clip(((x - m) / h) ** 2, 0, 1)).astype(np.float32)


def su_carpan(e, rt, rf):
    """GAEZ fc2 = min(1 - KyT(1 - ETa/ETm), 1 - Ky3a(1 - çiçeklenmede ETa/ETm)); Ky < 1 ekinlerde formül susuzlukta
    sıfıra inmez, o yüzden karşılanma %15-35'in altına düşünce ekin yaşamaz (vr)."""
    f = np.clip(np.minimum(1 - e["KyT"] * (1 - rt), 1 - e["Ky3"] * (1 - rf)), 0, 1)
    return (f * ss(rt, 0.15, 0.35)).astype(np.float32)


def pencere_topla(X, L):
    """(36, n) dekad dizisinde s'den başlayan L uzunluğunda dairesel toplamlar, (36, n)."""
    S = np.concatenate([np.zeros_like(X[:1]), np.cumsum(np.concatenate([X, X]), axis=0)])
    return S[L:L + ND] - S[:ND]


def pencere_min(X, L):
    M = X.copy()
    for l in range(1, L):
        M = np.minimum(M, np.roll(X, -l, axis=0))
    return M


def gunluk_aralik(Tm, Pm, lat, kiyi_km, z_m, g):
    """Aylık ortalama gündüz ve gece sıcaklığı ve ayın tipik en düşüğü (app.js gunlukHazirla, GS katsayıları)."""
    gunler = (np.arange(12) + 0.5) * g.yil / 12
    Q = isinim(lat, gunler, g) / 100.0
    kk = 1 - np.exp(-np.asarray(kiyi_km, np.float32) / 150.0)
    z = np.maximum(z_m, 0) / 1000.0
    A = Tm.max(0) - Tm.min(0); Tort = Tm.mean(0)
    don = np.sqrt(g.gun_saat / 24.0)
    k = GS
    dtr = np.clip(k["dtr"][0] + k["dtr"][1] * np.log(Pm + 5) + k["dtr"][2] * z + k["dtr"][3] * kk + k["dtr"][4] * Q, 3, 22) * don
    dT = Tm - Tort
    elo = np.clip(k["elo"][0] + k["elo"][1] * A + k["elo"][2] * dT + k["elo"][3] * kk + k["elo"][4] * Q, 1, 20)
    gunduz = Tm + dtr / 2; gece = Tm - dtr / 2
    return gunduz.astype(np.float32), gece.astype(np.float32), (gece - elo).astype(np.float32)


def su_dengesi(T, P, ETo, Smax, tur=3):
    """Dekad su dengesi. Döner: r = ETa/ETo (36, n), kar suyu (36, n), toprağı aşan fazla su mm (36, n)."""
    n = T.shape[1]
    kar = np.zeros(n, np.float32); W = 0.5 * Smax.astype(np.float32)
    r = np.ones((ND, n), np.float32); swe = np.zeros((ND, n), np.float32); faz = np.zeros((ND, n), np.float32)
    erime = ERIME_AY / 3.0
    yari = np.maximum(0.5 * Smax, 1.0)
    for t in range(tur):
        for k in range(ND):
            fr = np.clip((KAR_UST - T[k]) / (KAR_UST - KAR_ALT), 0, 1)
            kar += P[k] * fr
            m = np.minimum(kar, erime * np.maximum(T[k], 0)); kar -= m
            su = W + P[k] * (1 - fr) + m
            et = np.where(su >= yari, np.minimum(ETo[k], su), ETo[k] * su / yari)
            et = np.minimum(et, su)
            W = np.minimum(Smax, su - et)
            if t == tur - 1:
                r[k] = np.where(ETo[k] > 0.5, et / np.maximum(ETo[k], 1e-6), 1.0)
                swe[k] = kar; faz[k] = np.maximum(su - et - Smax, 0)
    return np.clip(r, 0, 1), swe, faz


def islak_carpan(grup, lgpagc, Tyil, w):
    """GAEZ 'b', 'c', 'd' ıslaklık kayıpları (düşük girdi). Kısa sezondaki 'c' (su stresi kalitesi) sulamada yok."""
    x = np.array(EK.LGP_ORTA, np.float32)
    def tablo(ad):
        t = EK.ISLAK[ad]
        b = np.interp(lgpagc, x, t["b"]); c = np.interp(lgpagc, x, t["c"]); d = np.interp(lgpagc, x, t["d"])
        return b, c, d
    if grup == "serin":
        b1, c1, d1 = tablo("serin_sicak"); b0, c0, d0 = tablo("serin_soguk")
        a = np.clip((Tyil - 10) / 10, 0, 1)
        b, c, d = b0 + a * (b1 - b0), c0 + a * (c1 - c0), d0 + a * (d1 - d0)
    else:
        b, c, d = tablo(grup)
        if grup in ("sicak", "pamuk"):
            # tropik örneklerden; serin iklimde zararlı ve hastalık baskısı az: GAEZ kışlık buğday tablolarında
            # yıllık ort. < 10 °C kayıpları > 20 °C'nin ~%40'ı (25 -> 10), aynı oran (vr)
            k = 0.4 + 0.6 * np.clip((Tyil - 10) / 10, 0, 1)
            b, c, d = b * k, c * k, d * k
    c = np.where(lgpagc < 150, c * (1 - w), c)
    return ((1 - b / 100) * (1 - c / 100) * (1 - d / 100)).astype(np.float32)


def vernal_hiz(T, vn):
    """GAEZ Ek 4-4 vernalizasyon hızı (VD/gün), kardinal sıcaklıklar (Tvn, Tvopt, Tvx)."""
    tn, to, tx = vn
    a = np.log(2) / np.log((tx - tn) / (to - tn))
    u = np.clip(T - tn, 0, None)
    v = (2 * u ** a * (to - tn) ** a - u ** (2 * a)) / (to - tn) ** (2 * a)
    return np.where((T > tn) & (T < tx), np.clip(v, 0, 1), 0).astype(np.float32)


def hesapla(Tm, Pm, lat, kiyi_km, z_m, toprak, egim, w, g, ekinler=None, toprak_oz=None, bos=15):
    """Hücre dizileri (n,) ve aylık (12, n) girdilerle bütün ekinler. w: sulama erişimi 0-1 (yağmur varyantında 0).
    toprak_oz: toprak kodu -> özellikler (varsayılan Dünyam'ın ekinler.TOPRAK_OZ'u; gerçek Dünya SoilGrids'in 30 türünü
    verir, gercek/uret/tarim_ekin.py); bos: toprağı olmayan kod (buz, kaya), 0 ve bilinmeyen kodlar da ona gider.
    Döner: dict(puan (k, n) 0-1, ekim (k, n) dekad, etken (k, 6, n), gosterge dict)."""
    E = ekinler or EK.EKINLER
    n = Tm.shape[1]
    dek_gun = g.yil / ND
    T = dekadla(Tm).astype(np.float32)
    P = (np.repeat(Pm, 3, axis=0) / 3.0).astype(np.float32)
    gun = (np.arange(ND) + 0.5) * dek_gun
    Re = isinim(lat, gun, g) * 0.0864                      # MJ/m²/gün
    ETo = np.where(T > -5, Re / 2.45 * (T + 5) / 100, 0).astype(np.float32) * dek_gun
    gunduz_m, gece_m, dip_m = gunluk_aralik(Tm, Pm, lat, kiyi_km, z_m, g)
    gunduz, gece = dekadla(gunduz_m), dekadla(gece_m)
    dip_yil = dip_m.min(0)

    TO = toprak_oz or EK.TOPRAK_OZ
    nk = max(max(TO), bos) + 1
    anahtar = set().union(*[set(v) for v in TO.values()])
    oz = {k: np.array([TO.get(int(c), TO[bos]).get(k, 0.0) for c in range(nk)], np.float32) for k in anahtar}
    tp = toprak.astype(int); tp[(tp <= 0) | (tp >= nk)] = bos
    awc = oz["awc"][tp] * np.minimum(oz["der"][tp], 100) / 100.0
    r_ref, swe, _ = su_dengesi(T, P, ETo, np.full(n, 100.0, np.float32))
    r_ekin, _, faz = su_dengesi(T, P, ETo, np.maximum(awc, 20.0))

    # göstergeler
    lgp_d = ((T > 5) & (r_ref >= 0.4)).sum(0)
    LGP = lgp_d * dek_gun
    LGPt5 = (T > 5).sum(0) * dek_gun; LGPt10 = (T > 10).sum(0) * dek_gun
    TS0 = (np.maximum(T, 0)).sum(0) * dek_gun; TS10 = np.where(T >= 10, T, 0).sum(0) * dek_gun
    gp = (T > 5) & (r_ref >= 0.4)
    TSG5 = np.where(gp & (T >= 5), T, 0).sum(0) * dek_gun; TSG10 = np.where(gp & (T >= 10), T, 0).sum(0) * dek_gun
    PE_yil = ETo.sum(0); P_yil = P.sum(0)
    x = np.minimum(P_yil / np.maximum(PE_yil, 1), 2.4)
    LGPeq = np.where(P_yil / np.maximum(PE_yil, 1) < 2.4, 14.0 + 293.66 * x - 61.25 * x * x, 366)
    LGPagc = np.where(LGP <= 120, np.minimum(120, np.maximum(LGP, LGPeq)),
                      np.where(LGP <= 210, LGP, np.maximum(210, np.minimum(LGP, LGPeq)))).astype(np.float32)
    ay_gun = g.yil / 12
    DDF = np.where(Tm <= 0, -Tm, 0).sum(0) * ay_gun; DDT = np.where(Tm > 0, Tm, 0).sum(0) * ay_gun
    FI = np.sqrt(DDF) / np.maximum(np.sqrt(DDF) + np.sqrt(DDT), 1e-6)
    f_pf = 1 - ss(FI, 0.55, 0.60)
    Tyil = Tm.mean(0)
    # yılda ürün: GAEZ Tablo 3-7 (diğer ısı bölgeleri) ve 3-6 (tropik ova: ayların hepsi 18 °C üstü, yıllık > 20)
    urun = np.zeros(n, np.float32)
    tropik = (Tm.min(0) > 18) & (Tyil > 20)
    kosul = [(1, 45, 120, 90, 1600, 1200, 0, 0), (1.5, 180, 200, 120, 3600, 3000, 3200, 2700),
             (2, 210, 240, 165, 4500, 3600, 4000, 3200), (2, 240, 270, 180, 4800, 4500, 4300, 4000),
             (2.5, 300, 300, 240, 5400, 5100, 5100, 4800), (3, 330, 330, 270, 5700, 5500, 0, 0),
             (3, 360, 360, 330, 7200, 7000, 0, 0)]
    for v, a1, a2, a3, a4, a5, a6, a7 in kosul:
        ok = (LGP >= a1) & (LGPt5 >= a2) & (LGPt10 >= a3) & (TS0 >= a4) & (TS10 >= a5) & (TSG5 >= a6) & (TSG10 >= a7)
        urun = np.where(ok, v, urun)
    kosul_t = [(1, 45, 120, 90, 1600, 1200, 0, 0), (1.5, 200, 200, 120, 6400, 0, 3200, 2700),
               (2, 240, 240, 165, 6400, 0, 4000, 3200), (2.5, 300, 300, 240, 7200, 0, 5100, 4800),
               (3, 360, 360, 360, 7200, 7000, 0, 0)]
    urun_t = np.zeros(n, np.float32)
    for v, a1, a2, a3, a4, a5, a6, a7 in kosul_t:
        ok = (LGP >= a1) & (LGPt5 >= a2) & (LGPt10 >= a3) & (TS0 >= a4) & (TS10 >= a5) & (TSG5 >= a6) & (TSG10 >= a7)
        urun_t = np.where(ok, v, urun_t)
    urun = np.where(tropik, urun_t, urun)
    # sulamada yalnız sıcaklık ölçütleri (GAEZ s. 44): LGP yerine LGPt5
    urun_s = np.zeros(n, np.float32)
    for v, a1, a2, a3, a4, a5, a6, a7 in kosul:
        ok = (LGPt5 >= a2) & (LGPt10 >= a3) & (TS0 >= a4) & (TS10 >= a5)
        urun_s = np.where(ok, v, urun_s)
    urun = np.where(w >= 0.5, np.maximum(urun, urun_s), urun)

    # sıcak mevsimin derece-günü (taban 5 ve 10 °C): T > taban olan en uzun kesintisiz dekad dizisinde (dairesel) toplam
    GDD = {}
    for taban in (5, 10):
        gt = np.maximum(T - taban, 0) * dek_gun
        run = np.zeros(n, np.float32); en_ = np.zeros(n, np.float32)
        for k in range(2 * ND):
            run = np.where(T[k % ND] > taban, run + gt[k % ND], 0); en_ = np.maximum(en_, np.minimum(run, gt.sum(0)))
        GDD[taban] = en_
    GDD5 = GDD[5]
    K = len(E)
    puan = np.zeros((K, n), np.float32); ekim = np.zeros((K, n), np.uint8); etk = np.zeros((K, 6, n), np.float32)
    hasat = np.ones((K, n), np.float32)
    def arz_al(Kc, perk=0.0):
        """Ekinin su karşılanma oranı dekad başına: (ETa + toprağı aşan su) / (Kc ETo); Kc > 1 ekin (çeltik) fazla
        sudan yararlanır, Kc < 1 ekin başvurudan az susar. Sulamalı varyantta eksik w kadar kapanır."""
        # perk: çeltik tarlasının sızma kaybı mm/gün (ekinler.PERK_GUN), ihtiyaca eklenir
        a = np.clip((r_ekin * ETo + faz) / np.maximum(Kc * ETo + perk * dek_gun, 1e-6), 0, 1)
        a = np.where(ETo > 0.5, a, 1.0)
        return (a + w[None] * (1 - a)).astype(np.float32)
    f_bas = np.maximum(ss(r_ref, 0.2, 0.5), w[None])                  # ekimde toprak nemi (yağmurla ekim LGP içinde)
    gece_min = {}
    for ki, e in enumerate(E):
        if e["tur"] == "yillik":
            L = e["dongu"]
            Tw = pencere_topla(T, L) / L
            f_T = yamuk(Tw, *e["T"]) * orta(Tw, e["T"])
            if L not in gece_min:
                gece_min[L] = pencere_min(gece, L)
            f_K = yamuk(gece_min[L], e["ktmp"] - 1, e["ktmp"] + 1, 99, 100)   # Recocrop: KTMP-1 .. KTMP+1
            d1, d2a, d2b, d3a, d3b, d4 = e["asama"]
            o = int(round((d1 + d2a + d2b) / 100 * L)); fl = max(1, int(round(max(d3a, d3b * 0.5) / 100 * L)))
            if e.get("sicak_cicek"):
                Gf = np.roll(pencere_topla(gunduz, fl) / fl, -o, axis=0)
                f_H = 1 - ss(Gf, e["sicak_cicek"], e["sicak_cicek"] + 5)
            else:
                f_H = 1.0
            if e.get("gece_ust"):                      # yumru bağlama sıcak gecede durur (patates)
                f_T = f_T * (1 - ss(pencere_topla(gece, L) / L, *e["gece_ust"]))
            if e.get("gdd"):                           # serin uçta olgunlaşacak kadar sıcak mevsim
                tb, gr = e["gdd"]
                f_T = f_T * ss(GDD[tb], 0.7 * gr, gr)[None]
            arz = arz_al(e["KcT"], e.get("perk", 0.0))
            num = pencere_topla(ETo * arz, L); den = pencere_topla(ETo, L)
            rt = np.where(den > 1, num / np.maximum(den, 1e-6), 1.0)
            numf = np.roll(pencere_topla(ETo * arz, fl), -o, axis=0)
            denf = np.roll(pencere_topla(ETo, fl), -o, axis=0)
            rf = np.where(denf > 0.3, numf / np.maximum(denf, 1e-6), 1.0)
            if e.get("set"):
                # seddeli tarla (çeltik): yağmur ve akış fazlası set içinde birikir (en çok e["set"] mm), döngünün sonraki
                # dekadlarında kullanılır; ekimde set boş (6 Aralık)
                dem = e["KcT"] * ETo + e.get("perk", 0.0) * dek_gun; sup = r_ekin * ETo + faz
                RT = np.ones((ND, n), np.float32)
                for s0 in range(ND):
                    pond = np.zeros(n, np.float32); nu = np.zeros(n, np.float32); de = np.zeros(n, np.float32)
                    for d_ in range(L):
                        k_ = (s0 + d_) % ND
                        av = sup[k_] + pond; us = np.minimum(av, dem[k_]); pond = np.minimum(av - us, e["set"])
                        fr = np.where(dem[k_] > 0.5, us / np.maximum(dem[k_], 1e-6), 1.0); fr = fr + w * (1 - fr)
                        nu += ETo[k_] * fr; de += ETo[k_]
                    RT[s0] = np.where(de > 1, nu / np.maximum(de, 1e-6), 1.0)
                rt = RT; rf = RT
            f_W = su_carpan(e, rt, rf) * f_bas
            isi = f_T * f_K * f_H
            s_ = isi * f_W
            # yılda ikinci hasat: en iyi ekimle örtüşmeyen ikinci döngünün uygunluğu (GAEZ çoklu ekim)
            en1 = np.argmax(s_, axis=0); ii1 = np.arange(n); s1 = s_[en1, ii1]
            if ND - 2 * L >= 0:
                s2h = np.max(np.stack([s_[(en1 + d) % ND, ii1] for d in range(L, ND - L + 1)]), axis=0)
                hasat[ki] = 1 + EK.IKINCI_HASAT * np.where(s1 > 0, np.minimum(s2h / np.maximum(s1, 1e-6), 1), 0)
            if e.get("kislik") and e.get("kisp"):
                kp = e["kisp"]
                s2, isi2, su2 = kislik(T, gunduz, swe, ETo, arz, f_bas, e, kp, dek_gun)
                daha = s2 > s_
                s_ = np.where(daha, s2, s_); isi = np.where(daha, isi2, isi); f_W = np.where(daha, su2, f_W)
                hasat[ki] = np.where(daha.any(0) & (s2.max(0) > s1), 1.0, hasat[ki])   # kışlık tarlayı yıl boyu tutar
            en = np.argmax(s_, axis=0); ii = np.arange(n)
            puan[ki] = s_[en, ii]; ekim[ki] = en
            etk[ki, 0] = isi[en, ii]; etk[ki, 1] = f_W[en, ii]
        else:
            if e["donem"] == "sicak":
                Tw = np.sort(T, axis=0)[ND // 2:].mean(0)
            else:
                Tw = T.mean(0)
            f_T = yamuk(Tw, *e["T"]) * ss(dip_yil, e["kis"][0], e["kis"][1])
            if "soguk_ay" in e:
                f_T = f_T * ss(T.min(0), *e["soguk_ay"])
            if "serin" in e:
                f_T = f_T * (1 - ss(Tm.min(0), *e["serin"]))
            if "isi" in e:
                HU = (np.maximum(gunduz - 18, 0)).sum(0) * dek_gun
                f_T = f_T * ss(HU, *e["isi"])
            arz = arz_al(e["KcT"])
            rt = (ETo * arz).sum(0) / np.maximum(ETo.sum(0), 1e-6)
            # ağaç bütün yıl yaşamalı: yıllık karşılanma %25-45'in altında yağmurla tutunamaz (vr; EcoCrop zeytin
            # en az 200 mm, hurma 100 mm yıllık yağış ister, kurak iklimde de suyu yer altından ya da sulamadan alır)
            f_W = su_carpan(e, rt, rt) * ss(rt, 0.25, 0.45)
            puan[ki] = f_T * f_W; etk[ki, 0] = f_T; etk[ki, 1] = f_W
        # hücreye bağlı çarpanlar
        f_isl = islak_carpan(e["islak"], LGPagc, Tyil, w)
        f_tp = toprak_puani(e, tp, oz, bos)
        a, b = EK.EGIM[e["egim"]]
        f_eg = 1 - ss(egim, a, b)
        f_nd = 1 - (oz["nad"][tp] / EK.NADAS_BOLEN / 100.0 if e["nadas"] else 0.0)
        etk[ki, 2] = f_isl; etk[ki, 3] = f_tp; etk[ki, 4] = f_eg; etk[ki, 5] = f_nd
        # nadas puana girmez (arazi kullanım yoğunluğu, bilgi)
        puan[ki] = puan[ki] * f_isl * f_tp * f_eg * f_pf
    # yılda hasat hücrenin çoklu ekim sınırını aşamaz (GAEZ Tablo 3-6, 3-7; urun): Iowa'da iki arpa hasadı sayılıyordu
    hasat = np.minimum(hasat, np.maximum(urun, 1.0)[None])
    # sıralama (6 Aralık): uygunluk x değer (ekinler.DEGER, gözlenen tercihten) x yılda hasat; uygunluğu 0,10'un altındaki
    # ekin sıraya girmez
    V = np.array([e.get("deger", 1.0) for e in E], np.float32)[:, None]
    sira = np.where(puan >= 0.10, puan * V * hasat, 0).astype(np.float32)
    gosterge = dict(LGP=LGP, LGPt5=LGPt5, LGPt10=LGPt10, TS0=TS0, FI=FI, urun=urun, r_ref=r_ref, T=T, GDD5=GDD5)
    return dict(puan=puan, ekim=ekim, etken=etk, gosterge=gosterge, sira=sira, hasat=hasat)


def kislik(T, gunduz, swe, ETo, r, f_bas, e, kp, dek_gun):
    """Kışlık tahıl: ekim s, 'on' dekad kuruluş (5 °C üstü), dinlenme (art arda 5 °C altı, en çok 20 dekad = 200 gün,
    GAEZ), sonra 'son' dekad. Kış dayanımı: dinlenmedeki en düşük dekad ortalaması kp['sert'] üstünde olmalı (GAEZ
    kışlık buğday -8..-11 °C); kar örtüsü korur (Lethbridge: -20 °C havada kar altında toprak donma noktasında;
    Aase ve Siddoway: ~7 cm kar -40 °C'de bile korur) -> ortalama kar suyu 5-30 mm arasında eşik 8 °C'ye kadar iner.
    Vernalizasyon GAEZ Ek 4-4 (dinlenme + 6 dekad). Döner (36, n) puan, ısı, su."""
    n = T.shape[1]; on, son = kp["on"], kp["son"]
    TT = np.concatenate([T, T, T]); idx = np.arange(3 * ND)
    soguk = TT < 5
    # her dekaddan itibaren art arda soğuk dekad sayısı (geriye tarama)
    ard = np.zeros((3 * ND, n), np.int16)
    for k in range(3 * ND - 2, -1, -1):
        ard[k] = np.where(soguk[k], ard[k + 1] + 1, 0)
    fv = vernal_hiz(TT, kp["vn"]) * dek_gun
    Sv = np.concatenate([np.zeros_like(fv[:1]), np.cumsum(fv, axis=0)])
    def topla(S, a, b):
        return np.take_along_axis(S, b[None], 0)[0] - np.take_along_axis(S, a[None], 0)[0]
    ST = np.concatenate([np.zeros_like(TT[:1]), np.cumsum(TT, axis=0)])
    GG = np.concatenate([gunduz, gunduz, gunduz]); SG = np.concatenate([np.zeros_like(GG[:1]), np.cumsum(GG, axis=0)])
    EE = np.concatenate([ETo, ETo, ETo]); RR = np.concatenate([r, r, r])
    SW = np.concatenate([np.zeros_like(EE[:1]), np.cumsum(EE * RR, axis=0)])
    SE = np.concatenate([np.zeros_like(EE[:1]), np.cumsum(EE, axis=0)])
    KK = np.concatenate([swe, swe, swe]); SK = np.concatenate([np.zeros_like(KK[:1]), np.cumsum(KK, axis=0)])
    puan = np.zeros((ND, n), np.float32); isi = np.zeros((ND, n), np.float32); su = np.zeros((ND, n), np.float32)
    d1, d2a, d2b, d3a, d3b, d4 = e["asama"]
    for s, son in [(s, son_) for son_ in (son, son + 3) for s in range(ND)]:
        o = int(round((d1 + d2a + d2b) / 100 * son)); fl = max(1, int(round(d3a / 100 * son)))
        d0 = s + on
        D = ard[d0].astype(np.int64)
        Tpre = (ST[d0] - ST[s]) / on
        f_pre = yamuk(Tpre, 3, 8, 18, 25)
        var = (D >= 1) & (D <= 20)
        Dc = np.clip(D, 1, 20)
        a0 = np.full(n, d0); e0 = d0 + Dc
        Tmin = np.full(n, 99.0, np.float32)
        for l in range(20):
            Tmin = np.where(l < Dc, np.minimum(Tmin, TT[d0 + l]), Tmin)
        kar = topla(SK, a0, e0) / Dc
        sert = kp["sert"] - 8 * ss(kar, 5, 30)
        f_sert = ss(Tmin, sert - 3, sert)
        VD = topla(Sv, a0, np.minimum(e0 + 6, 3 * ND))
        vd0, vd100 = kp["vd"]
        f_vn = np.where(VD >= vd0, VD ** 5 / ((vd100 / 2) ** 5 + VD ** 5), 0)
        # sıcaklık tane dolumu yarısında (dinlenme sonrası dönemin ikinci yarısı): EcoCrop'un sezon ortalaması
        # yazlık tipin sıcak dönemine karşılık gelir, kışlığın ilkbahar başı onu düşürmesin (vr)
        Tpost = topla(ST, e0 + son // 2, e0 + son) / (son - son // 2)
        f_T = yamuk(Tpost, *e["T"]) * orta(Tpost, e["T"])
        G = topla(SG, e0 + o, e0 + o + fl) / fl
        f_H = 1 - ss(G, e["sicak_cicek"], e["sicak_cicek"] + 5) if e.get("sicak_cicek") else 1.0
        num = (SW[d0] - SW[s]) + topla(SW, e0, e0 + son); den = (SE[d0] - SE[s]) + topla(SE, e0, e0 + son)
        rt = np.where(den > 1, num / np.maximum(den, 1e-6), 1.0)
        numf = topla(SW, e0 + o, e0 + o + fl); denf = topla(SE, e0 + o, e0 + o + fl)
        rf = np.where(denf > 0.3, numf / np.maximum(denf, 1e-6), 1.0)
        f_W = su_carpan(e, rt, rf) * f_bas[s]
        h = np.where(var & (e0 + son <= s + ND), f_pre * f_sert * f_vn * f_T * f_H, 0)
        p_ = h * f_W
        daha = p_ > puan[s]
        isi[s] = np.where(daha, h, isi[s]); su[s] = np.where(daha, f_W, su[s]); puan[s] = np.maximum(puan[s], p_)
    return puan, isi, su


def toprak_puani(e, tp, oz, bos=15):
    """GAEZ düşük girdi toprak puanı SR = SQ1 x SQ3 x f(SQ4, SQ5, SQ6, SQ7), f = (en kötü + diğerlerinin ort.) / 2."""
    # besin terimi ekine göre (6 Aralık): dayanıklı ekin asitli, kumlu ya da kireçli toprakta kaybın bir kısmını geri alır
    t = e.get("tol", {})
    kurtar = np.maximum.reduce([t.get(k, 0.0) * oz[k][tp] if k in oz else np.zeros_like(oz["sq1"][tp]) for k in ("asit", "kum", "kirec")])
    sq1 = oz["sq1"][tp] + (1 - oz["sq1"][tp]) * EK.TOL_PAY * kurtar
    der = oz["der"][tp]; ist = float(e["derin"])
    sq3 = np.clip((der - 0.25 * ist) / (0.75 * ist), 0.1, 1.0)
    dren = oz["dren"][tp]
    if e["drenaj"] == "kotu":
        sq4 = np.where(dren >= 1, 1.0, 0.85)                   # çeltik: su tutan toprak iyi, süzek toprak setle
    else:
        sq4 = np.choose(np.clip(dren, 0, 2).astype(int), [1.0, 0.8, 0.4])
    a, b = e["tuz"]
    sq5 = np.clip(1 - b * np.maximum(oz["ec"][tp] - a, 0) / 100.0, 0, 1)
    # pH: asit tarafı sert (alüminyum zehiri, fosfor; GAEZ bunu SQ1-SQ2'de sayar), alkali taraf hafif (kireçli
    # toprakta mikro besin eksikliği; GAEZ SQ6 ayrı ve ekine göre değişir): EcoCrop'un üst pH sınırları kaba (buğday
    # en uygun 7'ye kadar, arpa 7,5) ve Calcisol'ü Orta Doğu buğdayına kapatıyordu; en çok %50 kayıp (vr)
    ph = oz["ph"][tp]; p0, p1, p2, p3 = e["ph"]
    if e.get("set"):
        # su altındaki çeltik tarlasında asitli toprağın pH'ı birkaç haftada 6,5-7'ye çıkar, kalkerli toprağınki iner
        # (Ponnamperuma 1972, su altındaki toprakların kimyası): pH nötre %70 yaklaştırılır (6 Aralık)
        ph = ph + 0.7 * (7.0 - ph)
    kirec_t = t.get("kirec", 0.0) * (oz["kirec"][tp] if "kirec" in oz else 0)
    sq6 = np.where(ph < p1, np.maximum(yamuk(ph, p0, p1, 99, 100), 0.2), 1 - 0.5 * ss(ph, p2, p3 + 0.5) * (1 - kirec_t))
    sq7 = oz["isle"][tp]
    q = np.stack([sq4, sq5, sq6, sq7]).astype(np.float32)
    en = q.min(0); ort = (q.sum(0) - en) / 3
    sr = sq1 * sq3 * (en + ort) / 2
    return np.where(tp == bos, 0, sr).astype(np.float32)
