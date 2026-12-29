# -*- coding: utf-8 -*-
"""Gerçek Dünya ulaşım katmanı (29 Aralık; sahibi: "Ulaşım katmanını gerçek dünyaya da ekle").

    python gercek/uret/ulasim.py          # ~8 dk, 4 çekirdek, ~9 GB bellek; önce nehir_rejim.py ve uretim/ulasim/ayar.json

Kurallar Dünyam'ınkinin aynısı (uretim/ulasim/kural.py, ayar.json); yalnız girdiler gerçek Dünya'dan ve ızgara bütün dünya
(1/8°, 60°G-84°K, 180° boylamında kapanır; Antarktika yok). Girdiler (veri/, hepsi atlasın öteki katmanlarının dosyaları):
  örtü       og (Ramankutty ve Foley potansiyel doğal örtü, yedi yapı) ve gt (görünüm türü: tuzla, kum denizi, sulak, buz)
  eğim       yuk z4 (ETOPO 2022, ~2,4 km); ölçek aynı yöntemle bu piksel boyunda yeniden uyduruldu (EGIM_OLCEK)
  kıyı       Natural Earth 1:10m kara çokgenleri (_ham/ne_10m_land.zip, ne_10m_minor_islands.zip), göller su.json
  aylar      p0-p3, t0-t3 (WorldClim), kar (karlı ay bitleri), deniz.png buz yoğunluğu (OISST; >= %50 kapalı)
  yelkenli   ruzgar.png, akinti.png: kutbun ayarlandığı alanların kendisi (ulasim_ayar.py)
  nehir      nehir.json (HydroRIVERS kolları), aylık rejim _ham/hydrorivers/rejim50.npz (nehir_rejim.py)

Dar boğazlar: 1/8° hücrede İstanbul Boğazı, Çanakkale gibi geçitler kara çıkar. Kural (dünyanın tamamında): kıyı 1/192°
çözünürlükte çizilir; kara sayılan hücrelerin içindeki deniz pikselleri en çok BOGAZ_HUCRE hücrelik bir zincirle iki deniz
hücresini birbirine bağlıyor, bu ikisi arasındaki deniz yolu da zincirin BOGAZ_KAT katından uzunsa zincir boğazdır. Boğaz
hücresi tekneye deniz, karada yürüyene kara sayılır (kayıkla geçiş; bekleme eklenmez, VARSAYIM).

Çıktılar (veri/): ulasim_a.png (R sınıf + 16 boğaz, G eğim x 255, B debi sınıfı), ulasim_b.png, ulasim_c.png (R, G; Dünyam'daki
bitler; B koridor), ulasim_nehir.json, ulasim.json (ızgara, kurallar, denetim süreleri)
"""
import importlib.util
import json
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402
import vektor as VK  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
UL = os.path.join(O.KOK, "..", "uretim", "ulasim")
sys.path.insert(0, UL)
import kural as KR  # noqa: E402
UD = _yukle("dunyam_ulasim", os.path.join(UL, "ulasim.py"))

BOLGE = [-180.0, -60.0, 180.0, 84.0]
EGIM_OLCEK = 2.05         # ulasim_ayar.egim_olcek, blok 2,44 km (yuk z4) ile; Dünyam'da 3,7 km'de 2,57
BUZ_YOGUN = 50.0          # deniz buzu yoğunluğu %; ulasim_ayar.py ile aynı
F = 24                    # kıyı çizimi: 1/8° hücre başına piksel (1/192°, 0,58 km; 1/120°'de İstanbul Boğazı kapalı çıkıyordu)
BOGAZ_HUCRE = 14
BOGAZ_KAT = 5.0
KORIDOR_SU_KM = 100.0     # kuş uçuşu çizgisi bundan uzun kesintisiz su kesen çift sayılmaz (VARSAYIM)
KORIDOR_KAYNAK = 1600     # Dünyam'ın 400 noktasının kara alanına oranla karşılığı (Dünya'nın karası ~4 kat)
REJIM_KM = 300.0          # rejim kol boyunca bu aralıkla


def hucre(la, lo):
    return UD.hucre(BOLGE, H, W, la, lo)


W = int(round((BOLGE[2] - BOLGE[0]) / KR.ADIM)); H = int(round((BOLGE[3] - BOLGE[1]) / KR.ADIM)); N = H * W
LAT = BOLGE[3] - (np.arange(H) + 0.5) * KR.ADIM; LON = BOLGE[0] + (np.arange(W) + 0.5) * KR.ADIM


def topla(A, z, yontem="ort"):
    """z ızgarasındaki (n, 2n) diziyi 1/8° hücreye: ortalama (piksel merkezi hücreye düşer)."""
    n = A.shape[0]
    la = 90 - (np.arange(n) + 0.5) * 180 / n; lo = -180 + (np.arange(2 * n) + 0.5) * 360 / (2 * n)
    i = np.floor((BOLGE[3] - la) / KR.ADIM).astype(int); j = np.floor((lo - BOLGE[0]) / KR.ADIM).astype(int)
    ok = (i >= 0) & (i < H)
    B = np.zeros((H, 2 * n)); np.add.at(B, i[ok], A[ok].astype(float))
    C = np.zeros((W, H)); np.add.at(C, j, B.T)
    say = np.bincount(i[ok], minlength=H)[:, None] * np.bincount(j, minlength=W)[None]
    return C.T / np.maximum(say, 1)


def cokgenler():
    """Natural Earth kara ve küçük ada halkaları: (nokta dizisi, delik mi, kuzey, güney enlem)."""
    out = []
    for ad in ("ne_10m_land.zip", "ne_10m_minor_islands.zip"):
        for _, halka in VK.oku(ad):
            for deg in halka:
                a = np.asarray(deg, float)
                alan = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - a[:, 1] * np.roll(a[:, 0], -1))
                out.append((a, alan > 0, a[:, 1].max(), a[:, 1].min()))    # dış halka saat yönünde, delik tersine
    return out


def kiyi_bant(P, r0, r1):
    """[r0, r1) hücre satırlarının kara maskesi, hücre başına F x F piksel (bool)."""
    im = Image.new("L", (W * F, (r1 - r0) * F), 0); dr = ImageDraw.Draw(im); s = F / KR.ADIM
    ust = BOLGE[3] - r0 * KR.ADIM; alt = BOLGE[3] - r1 * KR.ADIM
    for a, delik, k, g in P:
        if k < alt or g > ust:
            continue
        dr.polygon(list(map(tuple, np.stack([(a[:, 0] - BOLGE[0]) * s, (ust - a[:, 1]) * s], -1))), fill=0 if delik else 255)
    return np.asarray(im) > 0


def bogazlar(P):
    """Döner: kara payı >= 0,5 olan hücreler ve dar boğaz hücreleri, (H, W) bool (yöntem yukarıda). İnce maskede deniz pikselleri hücre içinde bileşenlere ayrılır;
    bileşen düğümdür, komşu hücrelerin bileşenleri kenardan değiyorsa bağlıdır."""
    cift = []; yer = {}; BANT = 32; dpay = np.zeros((H, W))
    kara = np.zeros((H, W), bool)
    ii = np.arange((BANT + 1) * F); jj = np.arange(W * F); bj = jj + jj // F
    for r0 in range(0, H, BANT):                     # bantla (bellek); bir sonraki bandın ilk hücre satırıyla birlikte
        r1 = min(r0 + BANT + 1, H); h = r1 - r0
        ince = kiyi_bant(P, r0, r1); dpay[r0:r1] = 1 - ince.reshape(h, F, W, F).mean((1, 3)); kr = kara[r0:r1] = dpay[r0:r1] <= 0.5; deniz = ~ince; del ince
        aday = kr & deniz.reshape(h, F, W, F).any((1, 3))
        # hücre içi bileşen: hücre sınırlarına duvar konup etiketlenir
        bi = ii[:h * F] + ii[:h * F] // F
        b = np.zeros((h * (F + 1), W * (F + 1)), bool)
        b[np.ix_(bi, bj)] = deniz & np.repeat(np.repeat(aday, F, 0), F, 1)
        et, _ = ndimage.label(b, np.ones((3, 3), int)); del b
        e = et[np.ix_(bi, bj)]; del et
        # bileşenin kimliği: ilk pikselinin dünya sırası (bant değişince aynı kalır)
        ilk = np.zeros(e.max() + 1, np.int64); d = e.ravel(); p = np.flatnonzero(d)[::-1]; ilk[d[p]] = p
        kim = N + ilk.astype(np.int64) + r0 * F * W * F
        for k, x in zip(kim[1:], ilk[1:]):
            yer[int(k)] = (r0 + x // (W * F) // F) * W + x % (W * F) // F
        ix = np.arange(r0 * W, r1 * W).reshape(h, W)
        K = np.where(e > 0, kim[e], np.where(np.repeat(np.repeat(~kr, F, 0), F, 1) & deniz, np.repeat(np.repeat(ix, F, 0), F, 1), -1))
        del e
        for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
            a = K[:h * F - di or None, max(0, -dj):W * F - max(0, dj)]; c = K[di:, max(0, dj):W * F - max(0, -dj)]
            q = (a != c) & (a >= 0) & (c >= 0) & ((a >= N) | (c >= N))
            cift.append(np.unique(np.stack([a[q], c[q]], -1), axis=0))
        del K
    C = np.unique(np.concatenate(cift), axis=0)
    kom = {}
    for a, c in C:
        kom.setdefault(int(a), []).append(int(c)); kom.setdefault(int(c), []).append(int(a))
    # deniz hücreleri arasındaki kaba deniz yolu: 8 yönlü, hücre sayısıyla, sınırlı BFS
    su = ~kara

    def deniz_adim(a, hedef, ust):
        gor = {a}; uc = [a]
        for t in range(1, ust + 1):
            yeni = []
            for c in uc:
                y, x = divmod(c, W)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        y2 = y + dy; x2 = (x + dx) % W
                        if 0 <= y2 < H and su[y2, x2] and (su[y, x2] or su[y2, x]):      # köşeden kara aşılmaz
                            d = y2 * W + x2
                            if d not in gor:
                                if d == hedef:
                                    return t
                                gor.add(d); yeni.append(d)
            uc = yeni
            if not uc:
                break
        return 10 ** 6
    bog = np.zeros(N, bool)
    for a in [k for k in kom if k < N]:
        once = {a: -1}; uc = [a]
        for t in range(1, BOGAZ_HUCRE + 2):
            yeni = []
            for c in uc:
                for d in kom[c]:
                    if d in once:
                        continue
                    if d < N:
                        if d > a and t > 1 and deniz_adim(a, d, int(BOGAZ_KAT * t)) > BOGAZ_KAT * t:
                            z = c; zin = [d]
                            while z != a:
                                bog[yer[z]] = True; zin.append(yer[z]); z = once[z]
                            zin.append(a)
                            for g, h2 in zip(zin, zin[1:]):       # çapraz adımda köşe hücresi de açılır (denizi çok olan)
                                (y, x), (y2, x2) = divmod(g, W), divmod(h2, W)
                                if y != y2 and x != x2 and not (su[y, x2] or su[y2, x]) and not (bog[y * W + x2] or bog[y2 * W + x]):
                                    ky, kx = max((y, x2), (y2, x), key=lambda q: dpay[q]); bog[ky * W + kx] = True
                        continue
                    once[d] = c; yeni.append(d)
            uc = yeni
    return kara, bog.reshape(H, W)


def en_yakin(A, gecerli):
    ii, jj = ndimage.distance_transform_edt(~gecerli, return_distances=False, return_indices=True)
    return A[..., ii, jj]


def egim_hesapla(kara):
    z, _ = GT.yukseklik_z4(); n = z.shape[0]; kr = z != 0
    dy = 180 / n * 111.2e3; f = np.ones(z.shape, np.float32)
    # doğu-batı eğimi de ~2,4 km üstünden: enlemle daralan piksel birleştirilir (yoksa kutba yakın yerler dik çıkar)
    la = 90 - (np.arange(n) + 0.5) * 180 / n; adim = np.clip(np.round(1 / np.cos(np.radians(la))), 1, 12).astype(int)
    for k in np.unique(adim):
        r = np.flatnonzero(adim == k)
        for par in np.split(r, np.flatnonzero(np.diff(r) != 1) + 1):
            a0 = max(par[0] - 1, 0); a1 = min(par[-1] + 2, n)
            zz = ndimage.uniform_filter1d(z[a0:a1], k, axis=1, mode="wrap") if k > 1 else z[a0:a1]
            gx = (np.roll(zz, -k, 1) - np.roll(zz, k, 1)) / (2 * k * dy * np.cos(np.radians(la[a0:a1]))[:, None])
            gy = np.gradient(zz, dy, axis=0)
            f[par] = np.minimum(KR.tobler_cift(EGIM_OLCEK * np.hypot(gx, gy)), 1.0)[par[0] - a0:par[-1] + 1 - a0]
    say = topla(kr, 4); e = topla(np.where(kr, f, 0), 4) / np.maximum(say, 1e-9)
    return np.where(say > 0, e, 1.0), z


def rejim_bagla(NE, S):
    """Nehir kenarlarına aylık rejim: kol boyunca REJIM_KM'lik parçaların ortasındaki kenara en yakın, debisi en uyumlu
    HydroRIVERS parçasının rejimi (nehir_rejim.py)."""
    from scipy.spatial import cKDTree
    d = dict(np.load(os.path.join(O.HAM, "hydrorivers", "rejim50.npz")))      # dict: npz her erişimde yeniden açılır
    nk = lambda la, lo: np.stack([np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)),
                                  np.sin(np.radians(la))], -1)
    T = cKDTree(nk(d["lat"], d["lon"]))
    kol = np.asarray(NE["kol"]); u0 = np.asarray(NE["u0"]); km = np.asarray(NE["km"]) / 100.0; q = np.asarray(NE["q"], float)
    hc = np.asarray(NE["hucre"]); a = hc[np.asarray(NE["a"])]
    o = np.lexsort((u0, kol)); rej = np.zeros(len(kol), int); tablo = []
    bas = np.flatnonzero(np.r_[True, kol[o][1:] != kol[o][:-1]])
    for b0, b1 in zip(bas, np.r_[bas[1:], len(o)]):
        e = o[b0:b1]; y = np.cumsum(km[e]); par = (y / REJIM_KM).astype(int)
        for p in np.unique(par):
            f = e[par == p]; m = f[len(f) // 2]
            _, ix = T.query(nk(LAT[a[m] // W], LON[a[m] % W]), k=40)
            i = ix[np.argmin(np.abs(np.log(d["Q"][ix] / q[m])))]
            rej[f] = len(tablo); tablo.append([int(round(x * 100)) for x in d["r"][:, i]])
    NE["rej"] = rej.tolist(); NE["rejim"] = tablo


_KG = None


def _koridor_is(p):
    from scipy.sparse.csgraph import dijkstra
    G, UST, yer, yakin = _KG; d = dijkstra(G, directed=True, indices=yer[p], limit=UST); c = []
    for a, x in zip(p, d):
        # en uzak eşinin süresinden (paylı) uzak hücre hiçbir çiftin bandına giremez: saklanmaz (bellek)
        e = x[yer[yakin[a]]]; e = e[np.isfinite(e)]; i = np.flatnonzero(x <= (1 + KR.KORIDOR_PAY) * e.max() + 1e-3); c.append((i.astype(np.int32), x[i].astype(np.float32)))
    return c


def koridor(Hc, kara):
    """uretim/ulasim/ulasim.py koridor ile aynı yöntem; dünya büyük olduğu için kaynak başına yalnız ulaşılan hücreler tutulur."""
    import multiprocessing as mp
    global _KG
    w = (np.cos(np.radians(LAT))[:, None].repeat(W, 1)).ravel(); rng = np.random.default_rng(11)
    ks = np.flatnonzero(kara & (Hc.sinif != KR.SINIF_KOD["buz"]))
    k = rng.choice(ks, KORIDOR_KAYNAK, replace=False, p=w[ks] / w[ks].sum())
    la = np.radians(LAT[k // W]); lo = np.radians(LON[k % W])
    xyz = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    yakin = (xyz @ xyz.T) >= np.cos(KR.KORIDOR_KM / KR.R_KM)
    G = sum(Hc.graf("yaya", ay) for ay in (0, 3, 6, 9)) / 4.0
    kk = np.flatnonzero(kara); G = G[kk][:, kk]; yer = np.searchsorted(kk, k)
    tab = np.zeros(len(kk)); cift = 0
    UST = 400.0       # gün: bundan uzun süren çift (dağ, buz çevresi) sayılmaz
    _KG = (G, UST, yer, yakin)                                       # dört süreç: graf fork ile paylaşılır
    with mp.get_context("fork").Pool(4) as hv:
        D = [x for c in hv.imap(_koridor_is, [np.arange(a, min(a + 8, len(k))) for a in range(0, len(k), 8)]) for x in c]
    _KG = None
    tam = np.full(len(kk), np.inf, np.float32)
    # denizin karşı kıyısındaki çift (Mısır-Arabistan) sayılmaz: yürüyen bütün denizi dolaşmaz; uzun yolun %5 payı da kıyıyı baştan
    # başa boyuyordu (Kızıldeniz çevresi tek parça leke çıktı). Ölçüt kuş uçuşu çizgisindeki en uzun kesintisiz su
    al = np.triu(yakin, 1); A, B = np.nonzero(al); m = 121; en = np.zeros(len(A)); ard = np.zeros(len(A))
    aci = np.arccos(np.clip((xyz[A] * xyz[B]).sum(1), -1, 1))
    for t in np.linspace(0, 1, m):
        v = xyz[A] * (np.sin((1 - t) * aci) / np.sin(aci))[:, None] + xyz[B] * (np.sin(t * aci) / np.sin(aci))[:, None]
        i = np.clip(((BOLGE[3] - np.degrees(np.arcsin(v[:, 2]))) / KR.ADIM).astype(int), 0, H - 1)
        j = ((np.degrees(np.arctan2(v[:, 1], v[:, 0])) - BOLGE[0]) / KR.ADIM).astype(int) % W
        ard = np.where(kara[i * W + j], 0, ard + aci * KR.R_KM / (m - 1)); en = np.maximum(en, ard)
    al[A[en > KORIDOR_SU_KM], B[en > KORIDOR_SU_KM]] = False; elenen = int((en > KORIDOR_SU_KM).sum())
    for a in range(len(k)):
        ia, da = D[a]; tam[ia] = da
        for b in np.flatnonzero(al[a]):
            if not np.isfinite(tam[yer[b]]):
                continue
            ib, db = D[b]; t = tam[ib] + db
            tab[ib[t <= (1 + KR.KORIDOR_PAY) * tam[yer[b]]]] += 1; cift += 1
        tam[ia] = np.inf
    ust = float(np.percentile(tab, 99.5)); y = np.zeros(N); y[kk] = tab
    return np.round(np.clip(y / ust, 0, 1) * 255).astype(np.uint8).reshape(H, W), {
        "kaynak": int(len(k)), "cift": int(cift), "elenen": elenen, "su_km": KORIDOR_SU_KM, "km": KR.KORIDOR_KM, "pay": KR.KORIDOR_PAY, "aylar": [1, 4, 7, 10],
        "olcek": "çift sayısı / %%99,5 değeri (%.0f çift)" % ust}


def alan_doldur(Hc):
    """Rüzgâr (1°) ve akıntı (0,5°): hücreye en yakın blok, uygulama (ulasim.js) ile aynı."""
    V = O.VERI
    R = np.asarray(Image.open(os.path.join(V, "ruzgar.png"))).astype(float).reshape(12, 180, 360, 3)
    ri = np.floor(90 - LAT).astype(int); rj = np.floor(LON + 180).astype(int)
    Hc.u = (R[..., 0] / 4 - 32)[:, ri][:, :, rj].reshape(12, -1); Hc.v = (R[..., 1] / 4 - 32)[:, ri][:, :, rj].reshape(12, -1)
    K = np.asarray(Image.open(os.path.join(V, "akinti.png"))).astype(float).reshape(12, 316, 720, 3)
    ai = np.floor((85 - LAT) / 0.5).astype(int); aj = np.floor((LON + 180) / 0.5).astype(int)
    ic = (ai >= 0) & (ai < 316); ai = np.clip(ai, 0, 315)
    var = (K[..., 2] > 0)[:, ai][:, :, aj] & ic[None, :, None]
    Hc.cu = np.where(var, (K[..., 0] / 50 - 2.5)[:, ai][:, :, aj], 0).reshape(12, -1)
    Hc.cv = np.where(var, (K[..., 1] / 50 - 2.5)[:, ai][:, :, aj], 0).reshape(12, -1)


def kur():
    t0 = time.time(); say = lambda *a: print("%5.0f sn" % (time.time() - t0), *a, flush=True)
    AY = json.load(open(os.path.join(UL, "ayar.json"), encoding="utf-8"))
    kara, bog = bogazlar(cokgenler()); say("kıyı; boğaz hücresi", int(bog.sum()))
    # göller
    S = json.load(open(os.path.join(O.VERI, "su.json"), encoding="utf-8")); f4 = 8
    im = Image.new("L", (W * f4, H * f4), 0); dr = ImageDraw.Draw(im)
    for g in S["goller"]:
        xy = np.cumsum(np.asarray(g["p"], float).reshape(-1, 2), 0) / 100
        if len(xy) > 2:
            dr.polygon(list(map(tuple, np.stack([(xy[:, 0] - BOLGE[0]) * f4 / KR.ADIM, (BOLGE[3] - xy[:, 1]) * f4 / KR.ADIM], -1))), fill=255)
    gol = (np.asarray(im).reshape(H, f4, W, f4).mean((1, 3)) >= 127.5) & kara
    kara &= ~gol; say("göl hücresi", int(gol.sum()))
    # örtü sınıfı
    og = GT.birlestir_doseme("og", 3, 1); gt = GT.birlestir_doseme("gt", 3, 1)
    kod = {v["kod"]: int(k) for k, v in json.load(open(os.path.join(O.KOK, "..", "data", "gorunum.json"), encoding="utf-8"))["turler"].items()}
    C = KR.SINIF_KOD; sin = np.zeros(og.shape, np.uint8)
    sin[np.isin(og, (4, 5, 6))] = C["acik"]; sin[np.isin(og, (1, 2, 3))] = C["kapali"]; sin[og == 7] = C["ciplak"]
    sin[gt == kod["tuzla"]] = C["acik"]; sin[gt == kod["erg"]] = C["kum"]
    sin[np.isin(gt, [kod[k] for k in ("turbalik", "bataklik", "mangrov", "delta")])] = C["sulak"]; sin[gt == kod["buz"]] = C["buz"]
    P = np.stack([topla(sin == k, 3) for k in range(2, len(KR.SINIF))]); var = P.sum(0) > 0
    sinif = en_yakin(P.argmax(0) + 2, var)
    sinif = np.where(kara, sinif, np.where(gol, C["gol"], C["deniz"])).astype(np.uint8); del og, gt, sin, P
    egim, z = egim_hesapla(kara); egim = np.where(kara, egim, 1.0); say("örtü ve eğim")
    # aylık iklim, kar
    T = np.zeros((12, H, W)); Y = np.zeros((12, H, W))
    for q in range(4):
        a = GT.birlestir_doseme("t%d" % q, 3); b = GT.birlestir_doseme("p%d" % q, 3)
        for c in range(3):
            m = 3 * q + c; g = a[..., c] > 0; s = topla(g, 3); ok = s > 0
            T[m] = en_yakin(topla(np.where(g, a[..., c] / 2.0 - 60, 0), 3) / np.maximum(s, 1e-9), ok)
            g = b[..., c] > 0; s = topla(g, 3); ok = s > 0
            Y[m] = en_yakin(topla(np.where(g, ((b[..., c] - 1.0) / 5.68) ** 2, 0), 3) / np.maximum(s, 1e-9), ok)
    k = GT.birlestir_doseme("kar", 3); v = (k[..., 2] & 1) > 0; bit = k[..., 0].astype(int) | ((k[..., 1].astype(int) & 15) << 8)
    s = np.maximum(topla(v, 3), 1e-9)
    kar = np.stack([topla(((bit >> m) & 1).astype(bool) & v, 3) / s >= 0.5 for m in range(12)]) & kara
    D = np.asarray(Image.open(os.path.join(O.VERI, "deniz.png"))).astype(float).reshape(12, 360, 720, 3)
    var = D[0, ..., 2] > 0; buz = en_yakin(D[..., 1] / 2.5, var)
    di = np.floor((90 - LAT) / 0.5).astype(int); dj = np.floor((LON + 180) / 0.5).astype(int); buz = buz[:, di][:, :, dj]
    acik = np.where((~kara & ~gol) | bog, buz < BUZ_YOGUN, T >= KR.DON_C); say("iklim, kar, buz")

    Hc = KR.Hucreler(); Hc.sar = True; Hc.kose = True; Hc.H, Hc.W, Hc.B = H, W, BOLGE; Hc.lat, Hc.lon = LAT, LON
    Hc.sinif = sinif.ravel(); Hc.bogaz = bog.ravel(); Hc.nyon = None
    Hc.egim = np.round(np.clip(egim, 0, 1) * 255).ravel() / 255.0
    Hc.bit = sum(((Y[m] >= KR.ISLAK_MM) & kara).astype(np.int64) << m | kar[m].astype(np.int64) << (12 + m) for m in range(12)).ravel()
    Hc.bit2 = sum(acik[m].astype(np.int64) << m for m in range(12)).ravel()
    alan_doldur(Hc)
    # nehir ağı: Dünyam'ın kurucusu; boğaz hücresi su sayılır, göl ve boğaz içinden geçen her düğüm suya bağlı
    NJ = json.load(open(os.path.join(O.VERI, "nehir.json"), encoding="utf-8")); n4 = z.shape[0]
    zbul = lambda la, lo: z[np.clip(((90 - la) / 180 * n4).astype(int), 0, n4 - 1), np.clip(((lo + 180) / 180 * n4).astype(int), 0, 2 * n4 - 1)].astype(float)
    ss = np.where(bog, 0, sinif).ravel()
    NE = UD.nehir_ag(NJ, BOLGE, H, W, LAT, LON, zbul, ss)
    rejim_bagla(NE, NJ)
    var = {(b[0], b[1]) for b in NE["bag"]}
    NE["bag"] += [[k, c, 0, 0] for k, c in enumerate(NE["hucre"]) if ss[c] < 2 and (k, c) not in var]
    # hiçbir ay eşik debiye çıkmayan kenar atılır (uygulamada zaten kapalı; dosya küçülür). Düğüm sırası korunur
    rj = np.asarray(NE["rejim"]); tut = np.asarray(NE["q"]) * rj[np.asarray(NE["rej"])].max(1) / 100 >= KR.NEHIR_Q
    e = np.flatnonzero(tut)
    for a in ("a", "b", "km", "q", "s", "kol", "u0", "u1", "rej"):
        NE[a] = np.asarray(NE[a])[e].tolist()
    kul = np.unique(NE["a"] + NE["b"]); yeni = np.full(len(NE["hucre"]), -1); yeni[kul] = np.arange(len(kul))
    NE["hucre"] = np.asarray(NE["hucre"])[kul].tolist(); NE["a"] = yeni[NE["a"]].tolist(); NE["b"] = yeni[NE["b"]].tolist()
    NE["bag"] = [[int(yeni[b[0]])] + b[1:] for b in NE["bag"] if yeni[b[0]] >= 0]
    ru = np.unique(NE["rej"]); NE["rej"] = np.searchsorted(ru, NE["rej"]).tolist(); NE["rejim"] = rj[ru].tolist()
    Hc.nehir = NE; Hc.deniz_ayar = lambda: AY["deniz"]
    say("nehir: %d düğüm, %d kenar, %d bağ, %d rejim" % (len(NE["hucre"]), len(NE["a"]), len(NE["bag"]), len(NE["rejim"])))
    return AY, Hc, kara, gol, bog, NE, say


def main():
    AY, Hc, kara, gol, bog, NE, say = kur()
    kor, kb = koridor(Hc, kara.ravel()); say("koridor", kb)
    dq = np.zeros(N); hc = np.asarray(NE["hucre"])
    for u in ("a", "b"):
        np.maximum.at(dq, hc[np.asarray(NE[u])], NE["q"])
    a = np.stack([Hc.sinif + 16 * Hc.bogaz, np.round(Hc.egim * 255), np.digitize(dq, [KR.NEHIR_Q, 600, 2000])], -1)
    b = np.stack([Hc.bit >> 16, (Hc.bit >> 8) & 255, Hc.bit & 255], -1); c = np.stack([Hc.bit2 >> 8, Hc.bit2 & 255, kor.ravel()], -1)
    for ad, x in (("a", a), ("b", b), ("c", c)):
        Image.fromarray(x.astype(np.uint8).reshape(H, W, 3)).save(os.path.join(O.VERI, "ulasim_%s.png" % ad), optimize=True)
    w = np.cos(np.radians(LAT))[:, None].repeat(W, 1).ravel(); kr = kara.ravel()
    pay = {KR.SINIF[k]: round(float(w[(Hc.sinif == k) & kr].sum() / w[kr].sum()), 4) for k in range(2, len(KR.SINIF))}
    say("sınıf payları", pay)
    # denetim: Dünyam'dakinin aynısı (uygulama testi JS süreleriyle karşılaştırır)
    den = UD.denetim(Hc, kr); say("denetim", len(den))
    J = {"ne": "Gerçek Dünya ulaşımı (gercek/uret/ulasim.py); yöntem gercek/README.md ve uretim/ulasim/README.md",
         "izgara": {"w": W, "h": H, "bounds": BOLGE, "adim": KR.ADIM}, "kurallar": KR.kurallar_json(AY),
         "nehir_bilgi": UD.nehir_bilgi(NE), "sinif_pay": pay, "koridor": kb, "denetim": den, "bogaz": int(bog.sum())}
    json.dump(J, open(os.path.join(O.VERI, "ulasim.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(NE, open(os.path.join(O.VERI, "ulasim_nehir.json"), "w", encoding="utf-8"), separators=(",", ":"))
    say("bitti", J["nehir_bilgi"])


if __name__ == "__main__":
    main()
