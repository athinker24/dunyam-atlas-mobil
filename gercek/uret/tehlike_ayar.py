# -*- coding: utf-8 -*-
"""Doğal tehlike kurallarının gerçek Dünya'da ayarı: deprem ve volkan (18 Aralık; sahibi: "Evet, kurallar orada ayarlansın").

    python -I gercek/uret/tehlike_ayar.py      # ~20 dk; çıktı uretim/tehlike/ayar.json

Kurallar uretim/tehlike/kural.py'de, Dünyam ile ortak. Girdiler:
  sınırlar   Bird (2003) PB2002 adımları (veri/levha.json: sınıf, hız mm/yıl, üst levha yanı)
  deprem     GEM Küresel Deprem Tehlike Haritası v2023.1, 475 yıl, kaya zemin PGA (g), 3 dakika
             (_ham/gem/v2023_1_pga_475_rock_3min.tif; Zenodo 10.5281/zenodo.8409647; CC BY-NC-SA 4.0). 0,25°'ye ortalanır;
             GEM'in kapsadığı kara (değeri olan, > 0) ayar alanıdır.
  volkan     Smithsonian GVP Holosen volkanları (veri/levha.json volkanlar)
  faylar     --fay: GEM Küresel Etkin Fay veritabanı GAF-DB (_ham/gaf/gaf.geojson; github.com/GEMScienceTools/
             gem-global-active-faults, geojson/gem_active_faults_harmonized.geojson; CC BY-SA 4.0). Deprem fay terimi.
Deprem: kural.deprem_ham'ın günlük katsayıları, log(PGA) ile log(gösterge) arasındaki doğrusal bağın alan ağırlıklı
kalanını en aza indiren Powell aramasıyla. Volkan: volkanlar bir Poisson nokta süreci sayılır; yay şekli (mu, sigma, hız
üssü) ve üstel menziller ızgarada taranır, her şekilde katsayılar negatif olmayan EM ile (en büyük olabilirlik).
Sınıf eşikleri: model gözlemin alan ağırlıklı sınıf paylarına getirilir; aynı eşikler Dünyam'da kullanılır.
"""
import itertools
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402
sys.path.insert(0, os.path.join(O.KOK, "..", "uretim", "tehlike"))
import kural as KR  # noqa: E402

AYAR = os.path.join(O.KOK, "..", "uretim", "tehlike", "ayar.json")
ADIM = 0.25


def gem_oku(kara_maske=False):
    import tifffile
    a = tifffile.imread(os.path.join(O.HAM, "gem", "v2023_1_pga_475_rock_3min.tif"))[:3000, :7200]
    # 0,05° piksel; üst kenar 89,99°K, 3000 satır ~60°G'ye iner: 5 x 5 blok = 0,25°
    if kara_maske:
        k = np.zeros((720, 1440), bool)
        k[:600] = np.isfinite(a).reshape(600, 5, 1440, 5).sum((1, 3)) >= 13
        return k
    ok = np.isfinite(a) & (a > 0)
    s = np.where(ok, a, 0).reshape(600, 5, 1440, 5).sum((1, 3)); n = ok.reshape(600, 5, 1440, 5).sum((1, 3))
    g = np.full((720, 1440), np.nan, np.float32)
    g[:600] = np.where(n >= 13, s / np.maximum(n, 1), np.nan)
    return g


def tsunami(P, gem, J):
    """Kıyı hücreleri (0,25°, GEM'in karası denize komşu): NOAA NCEI tarihsel tsunami tırmanmaları (1900 ve sonrası,
    deprem kaynaklı, geçerlilik >= 3, tırmanma >= 1 m; _ham/tsunami/r_*.json, hazard-service API). Gözlem: 50 km içinde
    ayrı olay sayısı. Model kural.tsunami_ham; r ve b Spearman ile taranır."""
    import glob
    from scipy import ndimage
    from scipy.spatial import cKDTree
    from scipy.stats import spearmanr
    kara = gem_oku(kara_maske=True)      # GEM'in kapsadığı her hücre (değeri 0 olanlar da) kara
    deniz = ~kara
    kiyi = kara & ndimage.binary_dilation(deniz, np.ones((3, 3)))
    ii, jj = np.where(kiyi)
    lat = 90 - (ii + 0.5) * ADIM; lon = -180 + (jj + 0.5) * ADIM; w = np.cos(np.radians(lat))
    R = []
    for f in sorted(glob.glob(os.path.join(O.HAM, "tsunami", "r_*.json"))):
        R += json.load(open(f, encoding="utf-8"))["items"]
    E = np.array([(r["latitude"], r["longitude"], r["tsunamiEventId"]) for r in R
                  if r.get("sourceCauseCode") in (1, 3) and r.get("sourceEventValidity", 0) >= 3 and r.get("year", 0) >= 1900
                  and (r.get("runupHt") or 0) >= 1 and r.get("latitude") is not None and r.get("longitude") is not None], float)
    S = cKDTree(KR.xyz(lat, lon)).sparse_distance_matrix(cKDTree(KR.xyz(E[:, 0], E[:, 1])), KR.kiris(50), output_type="coo_matrix")
    ob = np.zeros(len(ii))
    for c_, _ in set(zip(S.row.tolist(), E[S.col, 2].astype(int).tolist())):
        ob[c_] += 1
    def kara_mi(la, lo):
        r_ = np.clip(((90 - la) / ADIM).astype(int), 0, 719); q_ = np.clip(((lo + 180) / ADIM).astype(int), 0, 1439)
        return kara[r_, q_]
    T = KR.TsunamiCiftler(lat, lon, KR.tsunami_kaynak(P), kara_mi)
    en = None
    for r_ in (40, 60, 100, 150, 250):
        for b in (1, 2, 3, 4):
            s_ = spearmanr(KR.tsunami_ham(T, dict(r_km=r_, b=b)), ob)[0]
            if en is None or s_ > en[0]:
                en = (s_, r_, b)
    A = dict(r_km=en[1], b=en[2])
    m = KR.tsunami_ham(T, A)
    oc = np.digitize(ob, KR.TSUNAMI_OLAY_ESIK)
    pay = [float(np.average(oc == k, weights=w)) for k in range(6)]
    e = KR.esik_pay(m, w, pay); mc = np.digitize(m, e)
    J["tsunami"] = dict(A, esik=e, gozlem_pay=[round(p, 4) for p in pay], uyum=KR.uyum(mc, oc, w),
                        uyum_olayli=KR.uyum(mc[oc > 0], oc[oc > 0], w[oc > 0]), spearman=round(float(en[0]), 3),
                        kiyi_hucre=int(len(ii)), olay=int(len(set(E[:, 2]))), kayit=int(len(E)))
    print("tsunami", json.dumps(J["tsunami"], ensure_ascii=False), flush=True)


def taskin_hazirla():
    """_ham/taskin/rp100_30.npz (JRC GloFAS v2.1.2 RP100 sınıflı derinlik, 271 parça -> 1/30° su basan piksel sayısı)
    ve _ham/hydrorivers/nehir50.npz (HydroRIVERS v1.0, ortalama debi >= 50 m³/s kolların köşe noktaları)."""
    import subprocess
    H = os.path.join(O.HAM, "taskin")
    hedef = os.path.join(H, "rp100_30.npz")
    if not os.path.exists(hedef):
        import tifffile
        url = "https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/"
        if not os.path.exists(os.path.join(H, "tile_extents.geojson")):
            os.makedirs(H, exist_ok=True)
            subprocess.run(["curl", "-s", "-o", os.path.join(H, "tile_extents.geojson"), url + "tile_extents.geojson"], check=True)
        N = 30; S = np.zeros((180 * N, 360 * N), np.float32)
        for f in json.load(open(os.path.join(H, "tile_extents.geojson")))["features"]:
            ad = "ID%d_%s_RP100_depth_reclass.tif" % (f["properties"]["id"], f["properties"]["name"])
            yol = os.path.join(H, ad)
            if not os.path.exists(yol):
                subprocess.run(["curl", "-s", "--retry", "3", "-o", yol, url + "RP100/" + ad], check=True)
            p = tifffile.TiffFile(yol).pages[0]; a = p.asarray()
            tp, sc = p.tags["ModelTiepointTag"].value, p.tags["ModelPixelScaleTag"].value
            r = np.clip(((90 - (tp[4] - (np.arange(a.shape[0]) + 0.5) * sc[1])) * N).astype(int), 0, 180 * N - 1)
            c = np.clip(((tp[3] + (np.arange(a.shape[1]) + 0.5) * sc[0] + 180) * N).astype(int), 0, 360 * N - 1)
            fl = ((a >= 1) & (a <= 4)).astype(np.uint16)       # 1-4 su derinliği sınıfı, 255 su basmaz / kalıcı su
            rs = np.add.reduceat(fl, np.r_[0, np.where(np.diff(r))[0] + 1], axis=0)
            cs = np.add.reduceat(rs.astype(np.uint32), np.r_[0, np.where(np.diff(c))[0] + 1], axis=1)
            S[np.ix_(np.unique(r), np.unique(c))] += cs
            os.remove(yol)
        np.savez_compressed(hedef, S=S)
    nehir = os.path.join(O.HAM, "hydrorivers", "nehir50.npz")
    if not os.path.exists(nehir):
        import shapefile                                     # pyshp
        r = shapefile.Reader(os.path.join(O.HAM, "hydrorivers", "HydroRIVERS_v10_shp", "HydroRIVERS_v10"))
        X, Y, Q = [], [], []
        for i, rec in enumerate(r.iterRecords(fields=["DIS_AV_CMS"])):
            if rec[0] >= KR.TASKIN_BANT[0]:
                p = np.array(r.shape(i).points); X.append(p[:, 0]); Y.append(p[:, 1]); Q.append(np.full(len(p), rec[0]))
        np.savez_compressed(nehir, x=np.concatenate(X), y=np.concatenate(Y), q=np.concatenate(Q))
    return np.load(hedef)["S"], np.load(nehir)


def dunya30():
    """1/30° (Dünyam'ın ince ızgarasına yakın) yükseklik, kara, göl, enlem: ETOPO 2022 (veri/yuk z4, en yakın)."""
    import tarim as TR
    from PIL import Image
    N = 30
    z4, gol4 = TR.yukseklik_z4()
    H4, W4 = z4.shape
    ri = ((np.arange(180 * N) + 0.5) / (180 * N) * H4).astype(int); ci = ((np.arange(360 * N) + 0.5) / (360 * N) * W4).astype(int)
    kara4 = np.zeros((H4, W4), bool)
    nx, ny = O.doseme_sayisi(4)
    for y in range(ny):
        for x in range(nx):
            yol = os.path.join(O.VERI, "yuk", "4", "%d_%d.webp" % (x, y))
            if os.path.exists(yol):
                kara4[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = (np.asarray(Image.open(yol).convert("RGB"))[..., 2] & 128) > 0
    z = z4[ri][:, ci]; kara = kara4[ri][:, ci]; gol = gol4[ri][:, ci]
    del z4, kara4, gol4
    return z, kara, gol, 90 - (np.arange(180 * N) + 0.5) / N


def pb2002():
    L = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))
    par = []
    for s in L["sinirlar"]:
        k = np.array(s["p"]).reshape(-1, 2).cumsum(0) / 100.0      # levha.py: 0,01° farklar
        for (x1, y1), (x2, y2) in zip(k[:-1], k[1:]):
            par.append((x1, y1, x2, y2, s["v"], s["s"], s["u"]))
    return KR.noktala(par)


def heyelan(J):
    """Heyelan yatkınlığı: Stanley ve Kirschbaum (2017) yöntemi, 1/30°. Kaya GLiM (veri/ky z3, en yakın), fay yerine
    PB2002 sınırları. Gözlem haritası indirilemedi (NASA NCCS harita sunucusuna erişilemiyor); ayar ölçütü makalenin
    yayımladığı sınıf payları: her sınıf bir üsttekinin ~2 katı, en yüksek ~%3 (piksel sayısıyla, buzsuz kara, 60°G-72°K).
    Eğim fonksiyonunun orta noktası ve yayılımı bu paylara uydurulur."""
    import itertools
    import tarim as TR
    z, kara, gol, lat = dunya30()
    del gol
    N = 30
    ky = TR.birlestir_doseme("ky", 3, kanal=1)
    H3, W3 = ky.shape
    ri = ((np.arange(180 * N) + 0.5) / (180 * N) * H3).astype(int); ci = ((np.arange(360 * N) + 0.5) / (360 * N) * W3).astype(int)
    ky = ky[ri][:, ci]
    KG = json.load(open(os.path.join(O.VERI, "kaya_gozlem.json"), encoding="utf-8"))["siniflar"]
    lut = np.zeros(256, np.float32)
    for c, v in KG.items():
        lut[int(c)] = KR.HEYELAN_GLIM[v["glim"]]
    dy = np.radians(1.0 / N) * KR.R_KM * 1000; dx = dy * np.cos(np.radians(lat))
    gy = np.gradient(z.astype(np.float32), axis=0) / dy; gx = np.gradient(z.astype(np.float32), axis=1) / dx[:, None]
    egim = np.degrees(np.arctan(np.hypot(gx, gy)))
    del gx, gy
    alan = kara & (ky > 0) & (ky != 14) & (lat[:, None] > -60) & (lat[:, None] < 72)
    ii, jj = np.where(alan)
    e = egim[ii, jj]; k = lut[ky[ii, jj]]
    del egim, z, ky
    f = KR.fay_uzaklik(lat[ii], -180 + (jj + 0.5) / N, pb2002())
    print("heyelan: hücre %d" % len(ii), flush=True)
    from scipy.spatial import cKDTree
    lo = -180 + (jj + 0.5) / N; la = lat[ii]
    # denetim noktaları: makalenin "çok yüksek" bulduğu dağ kuşakları ve düz kalkanlar (Stanley ve Kirschbaum 2017, Şekil 4)
    NOK = {"Himalaya": (28, 85), "And (Peru)": (-10, -76), "Apalaş": (37.5, -81), "Doğu Brezilya": (-21, -43),
           "Alpler": (46.5, 10), "Japonya": (36, 138), "Kafkas": (43, 43), "Sahra": (23, 10), "Amazon": (-5, -62),
           "Kanada Kalkanı": (55, -90), "Sibirya ovası": (62, 75)}
    S = cKDTree(np.c_[la, lo])
    deneme = []
    for so, sy, fk in ((1.5, 2, 400), (3, 2, 400), (5, 2, 400), (3, 3, 400), (3, 2, 200), (3, 2, 800)):
        A = dict(s_orta=so, s_yay=sy, fay_km=fk)
        m = KR.heyelan_ham(e, k, f, A).astype(np.float64)
        esik = KR.esik_pay(m, np.ones_like(m), KR.HEYELAN_PAY)
        c = np.digitize(m, esik)
        ort = {ad: round(float(c[S.query_ball_point(p_, 1.0)].mean()), 2) for ad, p_ in NOK.items()}
        print(A, ort, flush=True)
        deneme.append((A, esik, ort))
    A = dict(KR.HEYELAN_A)
    m = KR.heyelan_ham(e, k, f, A).astype(np.float64)
    esik = KR.esik_pay(m, np.ones_like(m), KR.HEYELAN_PAY)
    c = np.digitize(m, esik)
    ort = {ad: round(float(c[S.query_ball_point(p_, 1.0)].mean()), 2) for ad, p_ in NOK.items()}
    J["heyelan"] = dict(A, esik=esik, pay=[round(float(x), 4) for x in np.bincount(c, minlength=5) / len(c)],
                        denetim=ort, egim_medyan=round(float(np.median(e)), 2))
    g = np.full((180 * N, 360 * N), 255, np.uint8); g[ii, jj] = c
    np.save(os.path.join(O.HAM, "heyelan", "heyelan30.npy"), g[::3, ::3])


def cig(J):
    """Çığ: gözlemsiz VARSAYIM kural (kural.cig_ham), gerçek Dünya'da yalnız denetlenir. z3 (~4,9 km): iklim WorldClim 2.1
    (yasam_model.iklim), yükseklik ETOPO 2022 (z4'ten her ikinci piksel)."""
    from scipy.spatial import cKDTree
    import tarim as TR
    import yasam_model as YM
    T3, P3, kara3 = YM.iklim()
    K = KR.kar_suyu(T3, P3); del T3, P3
    z4, _ = TR.yukseklik_z4()
    z = z4[::2, ::2].astype(np.float32); del z4
    H3, W3 = z.shape
    lat = 90 - (np.arange(H3) + 0.5) * 180 / H3
    dy = np.radians(180 / H3) * KR.R_KM * 1000; dx = dy * np.cos(np.radians(lat))
    egim = np.degrees(np.arctan(np.hypot(np.gradient(z, axis=0) / dy, np.gradient(z, axis=1) / dx[:, None])))
    alan = kara3 & (lat[:, None] > -60)
    m = np.where(alan, KR.cig_ham(egim, K, KR.CIG_A), 0)
    c = np.digitize(m, KR.CIG_ESIK)
    ii, jj = np.where(alan)
    w = np.cos(np.radians(lat[ii]))
    pay = np.bincount(c[ii, jj], weights=w, minlength=6) / w.sum()
    NOK = {"Alpler": (46.5, 10), "Kayalık (Colorado)": (39.5, -106), "Himalaya": (28, 85), "Kafkas": (43, 43),
           "İskandinav": (61.5, 8), "Japon Alpleri": (36.3, 137.6), "Tien Şan": (42, 80), "And (Şili orta)": (-33, -70),
           "Sahra": (23, 10), "Amazon": (-5, -62), "Sibirya ovası": (62, 75)}
    S = cKDTree(np.c_[lat[ii], -180 + (jj + 0.5) * 360 / W3])
    cc = c[ii, jj]
    ort = {ad: (round(float(cc[S.query_ball_point(p_, 0.7)].mean()), 2), int(cc[S.query_ball_point(p_, 0.7)].max()))
           for ad, p_ in NOK.items()}
    print("çığ: pay", np.round(pay, 4), "\n", ort, flush=True)
    J["cig"] = dict(KR.CIG_A, esik=KR.CIG_ESIK, pay=[round(float(x), 4) for x in pay], denetim=ort)
    np.save(os.path.join(O.HAM, "heyelan", "cig_z3.npy"), np.where(alan, c, 255).astype(np.uint8)[::2, ::2])


def firtina(J):
    """Orta enlem fırtınası (kural.firtina_*). Gözlem ve tahmin girdileri NCEP/NCAR Reanalysis 1 (Kalnay vd. 1996; NOAA
    PSL): 6 saatlik 10 m rüzgâr 2011-2020 (surface_gauss/uwnd, vwnd), aylık 2 m sıcaklık (air.2m.mon.mean), kara maskesi
    (land.sfc.gauss). Kıyıdan uzaklık WorldClim kara maskesinden (z3), NCEP hücresindeki kara piksellerinin ortalaması.
    Katsayılar log(gün + 0,5) üstünde alan ağırlıklı en küçük kareler."""
    import glob
    import netCDF4
    from scipy import ndimage
    from scipy.stats import spearmanr
    import yasam_model as YM
    H = os.path.join(O.HAM, "ncep")
    on = os.path.join(H, "firtina.npz")
    if not os.path.exists(on):
        fs = sorted(glob.glob(os.path.join(H, "uwnd.10m.gauss.20[12]*.nc")))
        gun = 0; U = 0; V = 0; n = np.zeros(12)
        for f in fs:
            du = netCDF4.Dataset(f); u = du["uwnd"][:].filled(np.nan)
            v = netCDF4.Dataset(f.replace("uwnd", "vwnd"))["vwnd"][:].filled(np.nan)
            ay = np.array([x.month - 1 for x in netCDF4.num2date(du["time"][:], du["time"].units)])
            s_ = np.hypot(u, v); nd = len(s_) // 4
            gun = gun + (s_[:nd * 4].reshape(nd, 4, *s_.shape[1:]).max(1) >= 12).sum(0)
            U = U + np.stack([u[ay == m].sum(0) for m in range(12)]); V = V + np.stack([v[ay == m].sum(0) for m in range(12)])
            n += np.bincount(ay, minlength=12)
        np.savez(on, gun=gun / len(fs), U=U / n[:, None, None], V=V / n[:, None, None], lat=du["lat"][:], lon=du["lon"][:])
    d = np.load(on); lat = np.asarray(d["lat"]); gun = d["gun"]
    A_ = netCDF4.Dataset(os.path.join(H, "air.2m.mon.mean.nc"))
    t = netCDF4.num2date(A_["time"][:], A_["time"].units)
    sec = np.array([2011 <= x.year <= 2020 for x in t]); ay = np.array([x.month - 1 for x in t])[sec]
    Ta = A_["air"][sec].filled(np.nan)
    T = np.stack([Ta[ay == m].mean(0) for m in range(12)]) - 273.15
    L = netCDF4.Dataset(os.path.join(H, "land.sfc.gauss.nc"))["land"][0] > 0.5
    fg, W = KR.firtina_girdi(T, d["U"], d["V"], lat, KR.FIRTINA_ADIM, L)
    _, _, kara3 = YM.iklim()
    h3, w3 = kara3.shape
    dk3 = ndimage.distance_transform_edt(kara3) * (180.0 / h3 * 111.2)
    la3 = 90 - (np.arange(h3) + 0.5) * 180 / h3; lo3 = (np.arange(w3) + 0.5) * 360 / w3      # 0-360, NCEP gibi
    ri = np.abs(la3[:, None] - lat[None, :]).argmin(1); ci = (lo3 / KR.FIRTINA_ADIM).round().astype(int) % len(d["lon"])
    RR = np.repeat(ri, w3).reshape(h3, w3); CC = np.tile(ci, (h3, 1))
    sd = np.zeros(L.shape); sn = np.zeros(L.shape)
    np.add.at(sd, (RR[kara3], CC[kara3]), dk3[kara3]); np.add.at(sn, (RR, CC), 1)
    dk = sd / np.maximum(sn, 1)                    # deniz pikselleri 0 sayılır: kıyı hücresinde ortalama küçük
    w = np.cos(np.radians(lat))[:, None] * np.ones(W.shape)
    kara = L & (lat[:, None] < 72) & (lat[:, None] > -56)
    # uydurma deniz ve karada birlikte: yalnız karada uydurulunca katsayılar fiziğe ters döner (içeri gidildikçe
    # fırtına artar, deniz rüzgârı etkisizleşir), çünkü NCEP'in yüksek yayla rüzgârı (Tibet, Moğolistan) karayı belirler
    ok = (np.abs(lat) < 80)[:, None] & np.isfinite(fg) & np.isfinite(W)
    y = np.log(gun + 0.5)
    X = np.c_[np.ones(ok.sum()), fg[ok], W[ok], dk[ok] / 1000.0]
    b = np.linalg.lstsq(X * np.sqrt(w[ok])[:, None], y[ok] * np.sqrt(w[ok]), rcond=None)[0]
    A = dict(a=float(b[0]), b=float(b[1]), c=float(b[2]), d=float(b[3]))
    p = KR.firtina_ham(fg, W, dk, A)
    co = np.digitize(gun, KR.FIRTINA_ESIK)
    wk = w[kara]
    gp = np.bincount(co[kara], weights=wk, minlength=6) / wk.sum()
    esik = KR.esik_pay(p[kara] + 1e-9 * W[kara], wk, gp)    # model eşikleri: karada gözlenen sınıf payları
    cm = np.digitize(p + 1e-9 * W, esik)
    J["firtina"] = dict(A, esik=esik, gun_esik=KR.FIRTINA_ESIK, gozlem_pay=[round(float(x), 4) for x in gp],
                        model_pay=[round(float(x), 4) for x in np.bincount(cm[kara], weights=wk, minlength=6) / wk.sum()],
                        uyum=KR.uyum(co[kara], cm[kara], wk), spearman=round(float(spearmanr(p[kara], gun[kara])[0]), 3),
                        spearman_hepsi=round(float(spearmanr(p[ok], gun[ok])[0]), 3))
    print("fırtına:", J["firtina"], flush=True)
    np.savez(os.path.join(H, "firtina_kiyas.npz"), gun=gun, p=p, kara=kara, lat=lat, lon=d["lon"])


def sel(J):
    """Ani sel: gözlemsiz VARSAYIM kural (kural.sel_ham), gerçek Dünya'da yalnız denetlenir. z3 (~4,9 km): iklim
    WorldClim 2.1, yükseklik ETOPO 2022."""
    from scipy import ndimage
    from scipy.spatial import cKDTree
    import tarim as TR
    import yasam_model as YM
    T3, P3, kara3 = YM.iklim()
    pm = P3.max(0); del T3, P3
    z4, _ = TR.yukseklik_z4()
    z = z4[::2, ::2].astype(np.float32); del z4
    H3, W3 = z.shape
    lat = 90 - (np.arange(H3) + 0.5) * 180 / H3
    dy = np.radians(180 / H3) * KR.R_KM * 1000; dx = dy * np.cos(np.radians(lat))
    egim = np.degrees(np.arctan(np.hypot(np.gradient(z, axis=0) / dy, np.gradient(z, axis=1) / dx[:, None])))
    r = max(1, int(round(KR.SEL_KOMSU_KM / (dy / 1000))))
    egim = ndimage.maximum_filter(np.where(kara3, egim, 0), 2 * r + 1)
    alan = kara3 & (lat[:, None] > -60)
    c = np.digitize(np.where(alan, KR.sel_ham(pm, egim, KR.SEL_A), 0), KR.SEL_ESIK)
    ii, jj = np.where(alan)
    w = np.cos(np.radians(lat[ii]))
    pay = np.bincount(c[ii, jj], weights=w, minlength=6) / w.sum()
    NOK = {"Liguria": (44.3, 9), "Tayvan": (23.8, 121), "Teksas Tepe Ülkesi": (30, -98.5), "Apalaş": (37.5, -81),
           "Himalaya eteği": (27.5, 85), "Kerala Ghatları": (10, 77), "Doğu Karadeniz": (40.9, 40.5),
           "Umman dağları": (23, 57.5), "Sahra": (23, 10), "Sibirya ovası": (62, 75), "Amazon ovası": (-5, -62)}
    S = cKDTree(np.c_[lat[ii], -180 + (jj + 0.5) * 360 / W3])
    cc = c[ii, jj]
    ort = {ad: (round(float(cc[S.query_ball_point(p_, 0.5)].mean()), 2), int(cc[S.query_ball_point(p_, 0.5)].max()))
           for ad, p_ in NOK.items()}
    print("sel: pay", np.round(pay, 4), "\n", ort, flush=True)
    J["sel"] = dict(KR.SEL_A, esik=KR.SEL_ESIK, pay=[round(float(x), 4) for x in pay], denetim=ort)
    np.save(os.path.join(O.HAM, "heyelan", "sel_z3.npy"), np.where(alan, c, 255).astype(np.uint8)[::2, ::2])


def taskin(J):
    """Nehir taşkını: 1/30° (Dünyam'ın ince ızgarasına yakın). Yükseklik ETOPO 2022 (veri/yuk z4, en yakın), nehirler
    HydroRIVERS (Lehner ve Grill 2013) debi >= 50 m³/s, gözlem JRC 100 yıllık taşkında su altında kalan hücre payı
    (Baugh vd. 2024). Kurallar kural.taskin_*; katsayılar ızgarada Spearman ile, alan ağırlıklı örneklemde."""
    import itertools
    from scipy.stats import spearmanr
    import tarim as TR
    S, R = taskin_hazirla()
    N = 30
    z, kara, gol, lat = dunya30()
    Q = KR.nehir_q(R["x"], R["y"], R["q"], 90.0, -180.0, 1.0 / N, z.shape)
    olc = KR.taskin_olc(z, kara, Q, lat, 1.0 / N)
    alan = kara & ~gol & (np.abs(lat)[:, None] < 72) & (lat[:, None] > -56)
    ii, jj = np.where(alan)
    w = np.cos(np.radians(lat[ii]))
    sec = np.random.default_rng(1).random(len(ii)) < 0.03 * w     # alan ağırlıklı örneklem
    ii, jj = ii[sec], jj[sec]
    y = np.clip(S[ii, jj] / 1600.0, 0, 1)                         # 1/30° = 40 x 40 piksel (3″)
    Ob = [None if o is None else tuple(a[ii, jj] for a in o) for o in olc]
    en = None
    for h0, c, d0, e, g in itertools.product((3, 5, 8), (0, 0.15, 0.3), (10, 20, 40, 80), (0, 0.2, 0.4), (0, 0.2, 0.4, 0.6)):
        A = dict(h0=h0, c=c, d0=d0, e=e, g=g)
        sp = spearmanr(KR.taskin_ham(Ob, A), y)[0]
        if en is None or sp > en[0]:
            en = (sp, A)
    A = en[1]
    m = KR.taskin_ham(Ob, A); w1 = np.ones(len(y))
    oc = np.digitize(y, KR.TASKIN_PAY_ESIK)
    pay = [float(np.mean(oc == k)) for k in range(6)]
    e_ = KR.esik_pay(m, w1, pay); mc = np.digitize(m, e_)
    J["taskin"] = dict(A, esik=e_, gozlem_pay=[round(p, 4) for p in pay], uyum=KR.uyum(mc, oc, w1),
                       uyum_taskinli=KR.uyum(mc[oc > 0], oc[oc > 0], w1[oc > 0]), spearman=round(float(en[0]), 3),
                       orneklem=int(len(y)), su_basan_pay=round(float(y.mean()), 4))
    print("taskin", json.dumps(J["taskin"], ensure_ascii=False), flush=True)


def yangin(J):
    """Yangın: 0,25°. İklim WorldClim 2.1 (veri/t0-t3, p0-p3; yasam_model.iklim, z3 -> 0,25° kara ortalaması);
    gözlem GFED5 yanan alanı (Chen vd. 2023; Zenodo 10.5281/zenodo.7668424, BA.zip), 2001-2020, tarım ve ormansızlaştırma
    yangınları çıkarılmış (Total - Crop - Defo), yıllık yanan pay. Katsayılar ızgarada Spearman ile."""
    import glob
    import itertools
    import netCDF4
    from scipy.stats import spearmanr
    import yasam_model as YM
    H = os.path.join(O.HAM, "gfed5")
    fs = sorted(f for f in glob.glob(os.path.join(H, "ba", "BA*.nc")) if "2001" <= os.path.basename(f)[2:6] <= "2020")
    B = np.zeros((720, 1440))
    for f in fs:
        d = netCDF4.Dataset(f)
        B += (d["Total"][0] - d["Crop"][0] - d["Defo"][0]).filled(0)       # km²; enlem güneyden kuzeye
    lat = 90 - (np.arange(720) + 0.5) * 0.25
    fr = (B / (len(fs) / 12))[::-1] / ((0.25 * 111.2) ** 2 * np.cos(np.radians(lat))[:, None])
    T3, P3, kara3 = YM.iklim()
    h3, w3 = kara3.shape
    R = np.repeat(np.arange(h3) * 720 // h3, w3).reshape(h3, w3)[kara3]
    C = np.tile(np.arange(w3) * 1440 // w3, (h3, 1))[kara3]
    n = np.zeros((720, 1440)); np.add.at(n, (R, C), 1)
    T = np.zeros((12, 720, 1440), np.float32); P = np.zeros_like(T)
    for m in range(12):
        a = np.zeros((720, 1440)); np.add.at(a, (R, C), T3[m][kara3]); T[m] = a / np.maximum(n, 1)
        a = np.zeros((720, 1440)); np.add.at(a, (R, C), P3[m][kara3]); P[m] = a / np.maximum(n, 1)
    del T3, P3
    Py, ku, Tm = KR.yangin_girdi(T, P, lat)
    alan = (n / ((h3 / 720) * (w3 / 1440)) > 0.5) & (lat[:, None] > -56)
    ii, jj = np.where(alan); w = np.cos(np.radians(lat[ii])); y = fr[ii, jj]
    a, b, c = Py[ii, jj], ku[ii, jj], Tm[ii, jj]
    en = None
    for p1, p2, k1, k2, t1, t2 in itertools.product((100, 200, 300), (700, 1000, 1500, 2000), (0, 1), (4, 6, 8, 10),
                                                     (10, 15), (18, 20, 22, 24)):
        A = dict(p1=p1, p2=p2, k1=k1, k2=k2, t1=t1, t2=t2)
        sp = spearmanr(KR.yangin_ham(a, b, c, A), y)[0]
        if en is None or sp > en[0]:
            en = (sp, A)
    A = en[1]
    m = KR.yangin_ham(a, b, c, A) + 1e-9 * c          # eşit değerleri en sıcak ay ayırır
    oc = np.digitize(y, KR.YANGIN_PAY_ESIK)
    pay = [float(np.average(oc == k, weights=w)) for k in range(6)]
    e = KR.esik_pay(m, w, pay); mc = np.digitize(m, e)
    J["yangin"] = dict(A, esik=e, gozlem_pay=[round(p, 4) for p in pay], uyum=KR.uyum(mc, oc, w),
                       uyum_yanan=KR.uyum(mc[oc > 0], oc[oc > 0], w[oc > 0]), spearman=round(float(en[0]), 3))
    print("yangin", json.dumps(J["yangin"], ensure_ascii=False), flush=True)


def tropik(J):
    """Tropik fırtına: doğum göstergesi 1°'de NOAA OISST v2.1 aylık deniz sıcaklığından (veri/deniz.png), kara hücreleri
    0,25° (yasam_model.iklim karası). Gözlem IBTrACS v04r01 (Knapp vd. 2010), 1980-2023, NATURE = TS ve rüzgâr >= 64 kn
    (USA_WIND, yoksa WMO_WIND): hücrenin 100 km içinden geçen ayrı fırtına, on yılda. _ham/ibtracs/since1980.csv."""
    import csv
    import itertools
    from PIL import Image
    from scipy import ndimage
    from scipy.spatial import cKDTree
    from scipy.stats import spearmanr
    import yasam_model as YM
    f = open(os.path.join(O.HAM, "ibtracs", "since1980.csv"), encoding="utf-8")
    r = csv.reader(f); h = next(r); next(r)
    I = {k: h.index(k) for k in ("SID", "SEASON", "NATURE", "LAT", "LON", "USA_WIND", "WMO_WIND")}
    Pt, sid = [], {}
    for row in r:
        try:
            v = row[I["USA_WIND"]].strip() or row[I["WMO_WIND"]].strip()
            if not v or float(v) < 64 or row[I["NATURE"]] != "TS" or int(row[I["SEASON"]]) > 2023:
                continue
            Pt.append((float(row[I["LAT"]]), float(row[I["LON"]]), sid.setdefault(row[I["SID"]], len(sid))))
        except ValueError:
            pass
    Pt = np.array(Pt)
    a = np.asarray(Image.open(os.path.join(O.VERI, "deniz.png"))).astype(float).reshape(12, 360, 720, 3)
    sst = np.where(a[..., 2] > 0, a[..., 0] / 7 - 3, np.nan)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sst1 = np.nanmean(sst.reshape(12, 180, 2, 360, 2), axis=(2, 4))
    lat1 = 90 - (np.arange(180) + 0.5)
    _, _, kara3 = YM.iklim()
    h3, w3 = kara3.shape
    n = np.zeros((720, 1440))
    np.add.at(n, (np.repeat(np.arange(h3) * 720 // h3, w3).reshape(h3, w3)[kara3],
                  np.tile(np.arange(w3) * 1440 // w3, (h3, 1))[kara3]), 1)
    kara = n / ((h3 / 720) * (w3 / 1440)) > 0.5
    lat = 90 - (np.arange(720) + 0.5) * 0.25; lon = -180 + (np.arange(1440) + 0.5) * 0.25
    dk = ndimage.distance_transform_edt(kara) * 0.25 * 111.2
    ii, jj = np.where(kara & (np.abs(lat)[:, None] < 50)); w = np.cos(np.radians(lat[ii]))
    S = cKDTree(KR.xyz(lat[ii], lon[jj])).sparse_distance_matrix(cKDTree(KR.xyz(Pt[:, 0], Pt[:, 1])), KR.kiris(100),
                                                                  output_type="coo_matrix")
    ob = np.zeros(len(ii))
    for c_, _ in set(zip(S.row.tolist(), Pt[S.col, 2].astype(int).tolist())):
        ob[c_] += 1
    ob = ob / 44 * 10
    ri = (90 - lat[ii]).astype(int); ci = (lon[jj] + 180).astype(int)
    en = None
    for s1, s2, e1, e2 in ((26, 28, 4, 8), (26, 28, 6, 12), (26, 28, 8, 15), (26.5, 28.5, 8, 15), (26, 28, 10, 18)):
        G = KR.tropik_dogum(sst1, lat1, dict(s1=s1, s2=s2, e1=e1, e2=e2))
        for bati, kutup, sg in itertools.product((0, 5, 10), (5, 10, 15, 20), (5, 8)):
            H = KR.tropik_ham(G, lat1, dict(bati=bati, kutup=kutup, sigma=sg))
            for rin in (100, 200, 400):
                sp = spearmanr(H[ri, ci] * np.exp(-dk[ii, jj] / rin), ob)[0]
                if en is None or sp > en[0]:
                    en = (sp, dict(s1=s1, s2=s2, e1=e1, e2=e2, bati=bati, kutup=kutup, sigma=sg, r_ic=rin))
    A = en[1]
    m = KR.tropik_ham(KR.tropik_dogum(sst1, lat1, A), lat1, A)[ri, ci] * np.exp(-dk[ii, jj] / A["r_ic"])
    oc = np.digitize(ob, KR.TROPIK_ESIK)
    pay = [float(np.average(oc == k, weights=w)) for k in range(6)]
    e = KR.esik_pay(m, w, pay); mc = np.digitize(m, e)
    J["tropik"] = dict(A, esik=e, gozlem_pay=[round(p, 4) for p in pay], uyum=KR.uyum(mc, oc, w),
                       uyum_firtinali=KR.uyum(mc[oc > 0], oc[oc > 0], w[oc > 0]), spearman=round(float(en[0]), 3),
                       firtina=int(len(sid)))
    print("tropik", json.dumps(J["tropik"], ensure_ascii=False), flush=True)



def gaf_noktalari():
    """GEM Küresel Etkin Fay veritabanı (GAF-DB, _ham/gaf/gaf.geojson): sırt ve dalma arayüzü dışındaki faylar ~5 km
    noktalara; kayma hızı net_slip_rate'in ilk değeri, yoksa veritabanının ortancası."""
    G = json.load(open(os.path.join(O.HAM, "gaf", "gaf.geojson"), encoding="utf-8"))["features"]
    X = []
    for f in G:
        p = f["properties"]
        if p.get("slip_type") in ("Spreading_Ridge", "Subduction_Thrust") or not f["geometry"]:
            continue
        try:
            sr = float(str(p.get("net_slip_rate")).strip("()").split(",")[0])
        except ValueError:
            sr = np.nan
        c = np.array(f["geometry"]["coordinates"])[:, :2]
        for (x1, y1), (x2, y2) in zip(c[:-1], c[1:]):
            if abs(x2 - x1) > 180:
                continue
            km = np.hypot((x2 - x1) * np.cos(np.radians((y1 + y2) / 2)) * 111.2, (y2 - y1) * 111.2)
            m = max(1, int(np.ceil(km / 5))); t = (np.arange(m) + 0.5) / m
            X.append(np.c_[x1 + t * (x2 - x1), y1 + t * (y2 - y1), np.full(m, km / m), np.full(m, sr)])
    F = np.vstack(X)
    med = float(np.nanmedian(F[:, 3]))
    F[np.isnan(F[:, 3]) | (F[:, 3] <= 0), 3] = med
    return F, med


def deprem_fay(J):
    """Deprem fay terimi (kural.fay_terim): GAF-DB fayları + mevcut levha sınırı terimi, GEM PGA'ya 0,1°'de (her 4.
    hücre) ayarlı; Dünya'da sınırdan uzaklığa göre fay kayması yoğunluğu; dağ önü kenarı kuralının sınaması."""
    import tifffile
    from scipy import ndimage
    from scipy.stats import spearmanr, rankdata
    from scipy.spatial import cKDTree
    a = tifffile.imread(os.path.join(O.HAM, "gem", "v2023_1_pga_475_rock_3min.tif"))[:3000, :7200]
    ok = np.isfinite(a) & (a > 0)
    g = np.where(ok, a, 0).reshape(1500, 2, 3600, 2).sum((1, 3)) / np.maximum(ok.reshape(1500, 2, 3600, 2).sum((1, 3)), 1)
    g = np.where(ok.reshape(1500, 2, 3600, 2).sum((1, 3)) >= 3, g, np.nan)
    ii, jj = np.where(np.isfinite(g)); ii, jj = ii[::4], jj[::4]
    lat = 90 - (ii + 0.5) * 0.1; lon = -180 + (jj + 0.5) * 0.1
    y = np.log(g[ii, jj]); w = np.cos(np.radians(lat)); n = len(y)
    # levha sınırı terimi 0,25°'de (ayar.json deprem), 0,1°'ye büyütülür
    P = pb2002()
    g25 = gem_oku(); m25 = ndimage.binary_dilation(np.isfinite(g25), iterations=2); i2, j2 = np.where(m25)
    C = KR.Ciftler(90 - (i2 + 0.5) * ADIM, -180 + (j2 + 0.5) * ADIM, P, KR.DEPREM_MENZIL)
    koor = [(90 - lat) / ADIM - 0.5, (lon + 180) / ADIM - 0.5]

    def sinir_terimi(AD):
        b = KR.deprem_ham(C, AD)
        Bl = np.full((720, 1440), np.log(b.min()), np.float32); Bl[i2, j2] = np.log(b)
        return np.exp(ndimage.map_coordinates(Bl, koor, order=1, mode="nearest"))
    AD0 = J["deprem"]
    taban = sinir_terimi(AD0); taban0 = taban.copy()
    F, med = gaf_noktalari()
    print("GAF noktası %d, ortanca kayma %.2f mm/yıl" % (len(F), med), flush=True)
    S = cKDTree(KR.xyz(lat, lon)).sparse_distance_matrix(cKDTree(KR.xyz(F[:, 1], F[:, 0])), KR.kiris(KR.FAY_MENZIL),
                                                         output_type="coo_matrix")
    c, p = S.row, S.col
    d = (2 * np.arcsin(np.clip(S.data / 2, 0, 1)) * KR.R_KM).astype(np.float32)
    L = F[p, 2].astype(np.float32); ls = np.log(F[p, 3]).astype(np.float32)

    def fay(x):
        return np.bincount(c, L * np.exp(x[0] + x[2] * ls - np.sqrt(d * d + x[3] ** 2) / np.exp(x[1])), minlength=n)

    def ham(x):
        return taban + fay(x)

    def kalan(h):
        M = np.c_[np.ones(n), h] * np.sqrt(w)[:, None]
        k = np.linalg.lstsq(M, y * np.sqrt(w), rcond=None)[0]
        e = y - (k[0] + k[1] * h)
        return float((w * e * e).sum() / w.sum())
    v0 = np.average((y - np.average(y, weights=w)) ** 2, weights=w)
    r = minimize(lambda x: kalan(np.log(ham(x))), [-4, np.log(20), 0.5, 10], method="Powell",
                 options=dict(maxiter=300, xtol=1e-2, ftol=1e-4))
    x = r.x
    R2_once = 1 - r.fun / v0
    print("yalnız fay terimi: R² %.3f" % R2_once, flush=True)
    # birlikte ayar (sahibi 20 Aralık: "Levha sınırı kuralını fay terimiyle birlikte yeniden ayarla"): levha sınırı
    # teriminin ağırlıkları, menzilleri, hız üssü ve tabanı fay terimiyle aynı aramada; SUB ağırlığı ölçek (0), OCB
    # ağırlığı ilk ayardaki gibi sıfır (e^-44) kalır
    # yalnız --birlikte ile (sonuç README'de: bantlar daralmadı, fay menzili kesmeyi aştı; sahibi "Öncekine dön")
    BIRLIKTE = "--birlikte" in sys.argv
    SER = ["CCB", "CRB", "CTF", "OTF", "OSR"]; RS = ["SUB", "CCB", "CRB", "CTF", "OTF", "OSR"]

    def AD_(u):
        lw = dict(AD0["log_agirlik"]); lw.update(zip(SER, u[0:5]))
        rr = dict(AD0["r_km"]); rr.update(zip(RS, np.exp(u[5:11])))
        return dict(log_agirlik=lw, r_km=rr, b=float(u[11]), taban=float(np.exp(u[12])))
    u0 = np.r_[[AD0["log_agirlik"][k] for k in SER], np.log([AD0["r_km"][k] for k in RS]), AD0["b"], np.log(AD0["taban"]), x]
    if BIRLIKTE:
        r2 = minimize(lambda u: kalan(np.log(sinir_terimi(AD_(u)) + fay(u[13:]))), u0, method="Powell",
                      options=dict(maxiter=3000, xtol=1e-2, ftol=1e-5))
        print("birlikte: R² %.3f (%d değerlendirme)" % (1 - r2.fun / v0, r2.nfev), flush=True)
        AD = AD_(r2.x); x = r2.x[13:]
        taban = sinir_terimi(AD)
    m = taban + fay(x)
    oc = np.digitize(np.exp(y), KR.DEPREM_PGA_ESIK)
    pay = [float(np.average(oc == k, weights=w)) for k in range(5)]
    es = KR.esik_pay(m, w, pay)
    # fay kayması yoğunluğu: sınıf ve sınıra uzaklık dilimine göre Σ L·s / alan / sınır hızı
    t = cKDTree(KR.xyz(P[:, 1], P[:, 0]))
    df, kf = t.query(KR.xyz(F[:, 1], F[:, 0])); df = 2 * np.arcsin(df / 2) * KR.R_KM
    ia, ja = np.where(np.isfinite(g)); la_, lo_ = 90 - (ia + 0.5) * 0.1, -180 + (ja + 0.5) * 0.1
    dc, kc = t.query(KR.xyz(la_, lo_)); dc = 2 * np.arcsin(dc / 2) * KR.R_KM
    al = (111.2 * 0.1) ** 2 * np.cos(np.radians(la_))
    yog = {}
    for s_, ad in enumerate(KR.SINIF):
        sat = []
        for a0, a1 in zip(KR.FAY_BIN_KM[:-1], KR.FAY_BIN_KM[1:]):
            mf = (P[kf, 4] == s_) & (df >= a0) & (df < a1); mc = (P[kc, 4] == s_) & (dc >= a0) & (dc < a1)
            A_ = al[mc].sum()
            sat.append(0.0 if A_ < 5e4 else round(float((F[mf, 2] * F[mf, 3]).sum() / A_ / np.average(P[kc[mc], 3], weights=al[mc])), 6))
        yog[ad] = sat
    # dağ önü kenarı kuralı: 1/15°'de kenar, GAF fayına 10 km içinde olma payı (isabet) ve fayların yakalanma payı
    z, kara, _, lat30 = dunya30(); z = z[::2, ::2].astype(np.float32); kara = kara[::2, ::2]; la15 = lat30[::2]
    H, W = z.shape
    fay = np.zeros((H, W), bool)
    fay[((90 - F[:, 1]) * 15).astype(int).clip(0, H - 1), ((F[:, 0] + 180) * 15).astype(int).clip(0, W - 1)] = True
    dfay = ndimage.distance_transform_edt(~fay) / 15 * 111
    alan = kara & (dfay < 300) & (np.abs(la15)[:, None] < 70)
    KEN = dict(sigma=3.0, yuzdelik=85, en_kisa_km=60)
    gg, nms = KR.kenar(z, kara, la15, KEN["sigma"])
    e = nms & alan & (gg > np.percentile(gg[alan], KEN["yuzdelik"]))
    lab, _ = ndimage.label(e, np.ones((3, 3))); e &= np.bincount(lab.ravel())[lab] * 111 / 15 >= KEN["en_kisa_km"]
    de = ndimage.distance_transform_edt(~e) / 15 * 111
    KEN.update(isabet=round(float((dfay[e] <= 10).mean()), 3), rastgele=round(float((dfay[alan] <= 10).mean()), 3),
               yakalama=round(float((de[fay & alan] <= 10).mean()), 3))
    del z, gg, nms, dfay, de
    J["deprem_fay"] = dict(a=round(float(x[0]), 4), r_km=round(float(np.exp(x[1])), 1), b=round(float(x[2]), 4),
                           h_km=round(float(x[3]), 2), esik=es, gozlem_pay=[round(v, 4) for v in pay],
                           uyum=KR.uyum(np.digitize(m, es), oc, w), spearman=round(float(spearmanr(m, y)[0]), 3),
                           R2=round(1 - kalan(np.log(m)) / v0, 3), R2_fay_sinir_sabit=round(R2_once, 3),
                           R2_yalniz_sinir=round(1 - kalan(np.log(taban0)) / v0, 3),
                           spearman_yalniz_sinir=round(float(spearmanr(taban0, y)[0]), 3),
                           sinir_birlikte=BIRLIKTE,
                           gaf_ortanca_kayma=round(med, 2), yogunluk=yog, kenar=KEN)
    # levha sınırı teriminin yeni katsayıları deprem bölümüne (eşik ve uyum yalnız-sınır ayarından kalır, Dünyam
    # deprem_fay eşiğini kullanır)
    if BIRLIKTE:
        J["deprem"].update(log_agirlik={k: round(float(v), 4) for k, v in AD["log_agirlik"].items()},
                           r_km={k: round(float(v), 1) for k, v in AD["r_km"].items()}, b=AD["b"], taban=AD["taban"],
                           not_="20 Aralık: katsayılar deprem_fay ile birlikte ayarlı; esik, uyum, spearman, R2 eski yalnız-sınır ayarından")
    print("deprem_fay", json.dumps(J["deprem_fay"], ensure_ascii=False), flush=True)


def main():
    t0 = time.time()
    for bolum, fn in (("--taskin", taskin), ("--yangin", yangin), ("--tropik", tropik), ("--heyelan", heyelan), ("--cig", cig), ("--firtina", firtina), ("--sel", sel), ("--fay", deprem_fay)):
        if bolum in sys.argv:            # yalnız bir bölüm: ayar.json'un öbür bölümleri korunur
            J = json.load(open(AYAR, encoding="utf-8")); fn(J)
            with open(AYAR, "w", encoding="utf-8") as fh:
                json.dump(J, fh, ensure_ascii=False, indent=1)
            return
    if "--tsunami" in sys.argv:          # yalnız tsunami: ayar.json'un öbür bölümleri korunur
        J = json.load(open(AYAR, encoding="utf-8"))
        L = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))
        par = []
        for s in L["sinirlar"]:
            k = np.array(s["p"]).reshape(-1, 2).cumsum(0) / 100.0
            for (x1, y1), (x2, y2) in zip(k[:-1], k[1:]):
                par.append((x1, y1, x2, y2, s["v"], s["s"], s["u"]))
        tsunami(KR.noktala(par), None, J)
        with open(AYAR, "w", encoding="utf-8") as fh:
            json.dump(J, fh, ensure_ascii=False, indent=1)
        return
    L = json.load(open(os.path.join(O.VERI, "levha.json"), encoding="utf-8"))
    par = []
    for s in L["sinirlar"]:
        k = np.array(s["p"]).reshape(-1, 2).cumsum(0) / 100.0      # levha.py: 0,01° farklar
        for (x1, y1), (x2, y2) in zip(k[:-1], k[1:]):
            par.append((x1, y1, x2, y2, s["v"], s["s"], s["u"]))
    P = KR.noktala(par)
    gem = gem_oku()
    ii, jj = np.where(np.isfinite(gem))
    lat = 90 - (ii + 0.5) * ADIM; lon = -180 + (jj + 0.5) * ADIM
    w = np.cos(np.radians(lat)); y = np.log(gem[ii, jj]); n = len(ii)
    print("kara hücresi %d, sınır noktası %d" % (n, len(P)), flush=True)

    # ---------------------------------------------------------------- deprem
    C = KR.Ciftler(lat, lon, P, KR.DEPREM_MENZIL)

    def A_(x):
        return dict(log_agirlik=dict(zip(KR.SINIF, [0.0] + list(x[0:6]))), r_km=dict(zip(KR.SINIF, np.exp(x[6:13]))),
                    b=float(x[13]), taban=float(np.exp(x[14])))

    def kayip(x):
        h = np.log(KR.deprem_ham(C, A_(x)))
        M = np.c_[np.ones(n), h] * np.sqrt(w)[:, None]
        k = np.linalg.lstsq(M, y * np.sqrt(w), rcond=None)[0]
        e = y - (k[0] + k[1] * h)
        return float((w * e * e).sum() / w.sum())
    x0 = np.r_[np.zeros(6), np.log([150, 250, 150, 100, 80, 40, 30]), 1.0, 0.0]
    r = minimize(kayip, x0, method="Powell", options=dict(maxiter=4000, xtol=1e-2, ftol=1e-4))
    AD = A_(r.x)
    m = KR.deprem_ham(C, AD)
    oc = np.digitize(np.exp(y), KR.DEPREM_PGA_ESIK)
    payD = [float(np.average(oc == k, weights=w)) for k in range(5)]
    eD = KR.esik_pay(m, w, payD)
    mc = np.digitize(m, eD)
    from scipy.stats import spearmanr
    v0 = np.average((y - np.average(y, weights=w)) ** 2, weights=w)
    deprem = dict(AD, r_km={k: round(float(v), 1) for k, v in AD["r_km"].items()},
                  log_agirlik={k: round(float(v), 4) for k, v in AD["log_agirlik"].items()}, esik=eD,
                  gozlem_pay=[round(p, 4) for p in payD], uyum=KR.uyum(mc, oc, w),
                  spearman=round(float(spearmanr(m, y)[0]), 3), R2=round(1 - r.fun / v0, 3))
    print("deprem", json.dumps(deprem, ensure_ascii=False), "%.0f sn" % (time.time() - t0), flush=True)
    del C

    # ---------------------------------------------------------------- volkan
    V = np.array([[v[1], v[0]] for v in L["volkanlar"]])          # enlem, boylam
    Og = KR.volkan_gozlem(lat, lon, V)
    from scipy.spatial import cKDTree
    dd, k = cKDTree(KR.xyz(lat, lon)).query(KR.xyz(V[:, 0], V[:, 1]))
    ok = dd * KR.R_KM < 50
    N = np.bincount(k[ok], minlength=n).astype(float)
    C = KR.Ciftler(lat, lon, P, KR.VOLKAN_MENZIL)

    def em(F, it):
        sc = F.mean(1); F = F / sc[:, None]; Fw = (F * w).sum(1)
        a = np.full(len(F), N.sum() / (w.sum() * len(F)))
        for _ in range(it):
            a = a * (F @ (N / (a @ F + 1e-12))) / Fw
        lam = a @ F + 1e-12
        return float((lam * w).sum() - (N * np.log(lam * w)).sum()), a / sc
    en_iyi = None
    RR = (25, 50, 100, 200)
    UST = {(s_, r_): KR.ustel_bilesen(C, s_, r_) for s_ in ("CCB", "CRB", "OSR") for r_ in RR}
    for mu, sg, b in itertools.product((150, 200, 250, 300, 350), (50, 75, 100), (0.5, 1.0, 1.5, 2.0)):
        u, al = KR.yay_bilesen(C, mu, sg, b)
        for rC, rR, rO in itertools.product(RR, RR, RR):
            nll, a = em(np.vstack([np.ones(n), u, al, UST["CCB", rC], UST["CRB", rR], UST["OSR", rO]]), 150)
            if en_iyi is None or nll < en_iyi[0]:
                en_iyi = (nll, dict(mu_km=mu, sigma_km=sg, b=b, r_km=dict(CCB=rC, CRB=rR, OSR=rO)))
        print("  yay", mu, sg, b, round(en_iyi[0], 1), flush=True)
    AV = en_iyi[1]
    F = KR.volkan_bilesenler(C, AV)
    nll, a = em(F, 1000)
    AV["katsayi"] = [float(v) for v in a]
    lam = a @ F
    ov = np.digitize(Og, KR.VOLKAN_GOZLEM_ESIK)
    payV = [float(np.average(ov == k, weights=w)) for k in range(6)]
    eV = KR.esik_pay(lam, w, payV)
    vc = np.digitize(lam, eV)
    volkan = dict(AV, esik=eV, gozlem_pay=[round(p, 4) for p in payV], uyum=KR.uyum(vc, ov, w),
                  uyum_volkanli=KR.uyum(vc[ov > 0], ov[ov > 0], w[ov > 0]), nll=round(nll, 1),
                  spearman=round(float(spearmanr(lam, Og)[0]), 3), volkan_sayisi=int(len(V)), karada=int(ok.sum()))
    print("volkan", json.dumps(volkan, ensure_ascii=False), "%.0f sn" % (time.time() - t0), flush=True)
    J = dict(ne="Doğal tehlike kurallarının gerçek Dünya ayarı (gercek/uret/tehlike_ayar.py). Elle düzenlenmez.",
             deprem=deprem, volkan=volkan)
    tsunami(P, gem, J)
    taskin(J)
    yangin(J)
    tropik(J)
    with open(AYAR, "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("yazıldı", AYAR)


if __name__ == "__main__":
    main()
