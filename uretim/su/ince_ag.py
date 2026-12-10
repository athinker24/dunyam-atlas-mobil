"""Nehir ağı ince arazide (3 Aralık, sahibi: "nehirlerin daha doğal görünümlü olması için çalış, sıfırdan").

    python uretim/su/ince_ag.py        # _akim.npz, _su.npz, _disa.pkl, uretim/buzul/_iklim_bugun025.npz gerekir; ~2 dk

Eski yol (uret_su.py + disa.py): su ~0,088°'lik (~10 km) ızgarada yönlendiriliyordu. Arazi o
ölçekte fırça izlerinden temizlenmek için yumuşatılıp rastgele gürültü ekleniyordu (duzelt.yumusat);
nehirlerin yeri o gürültüden, kıvrımları ise sonradan eklenen rastgele bir kaydırma alanından
(disa.KaydirmaAlani) geliyordu. Mor'un güney eteği gibi düzgün eğimli ovalarda 50-80 km arayla
denize paralel inen "dere tarağı" kalıyordu; çizgi arazinin vadilerini izlemiyordu.

Burada su, uygulamanın harita dokusuyla aynı ~0,033° (~3,7 km) ızgarada, ince yükseklikte
(tuvalin ara değeri + sahibin 16k Merak haritasının ayrıntısı, doku._ince_metre; Bitki/Toprak/Tarım
katmanlarıyla aynı yükseklik) yönlendirilir:

- Yüzey: ince yükseklik, YUMUŞATMA VE GÜRÜLTÜ YOK. Kaba ızgarada tasarım gereği oyulan yataklar
  (sahibin plato kolu boğazı, buzul olukları, tatlı ve tuz gölü havzaları; duzelt.py) aynen eklenir:
  oyuk = zr − yumusat(z), yalnız eksi kısmı.
- Göller ve su dengesi değişmez: gol.py'nin çözdüğü göller (_su.npz) ince ızgaraya taşınır (kıyı
  çizgisinin çizildiği 0,42 eşiğiyle), kaynak yine akim.py'nin akışı (yağış − buharlaşma).
- Yönlendirme nehir.yonlendir (öncelikli su basma, Barnes vd. 2014; çukurda dip ve tek çıkış).
  Paralel birleştirme ve yana katma YOK: ince arazinin kendi eğimi yeter (kaba ızgaradaki tarak
  D8'in ~10 km'de düzgün eğimi temsil edememesinden geliyordu).
- Çizgi: D8 basamakları yol boyunca Gauss ile düzlenir (σ 1,2 hücre ~4,5 km), birleşme
  noktaları ve uçlar yerinde kalır; sonra RDP. RASTGELE KIVRIM YOK: çizgi arazinin yolunu izler.
  Menderes (dalga boyu ~11 × yatak eni, Leopold ve Wolman 1960) en büyük nehirde bile birkaç
  km: bu ızgaranın altında, çizilmez.
- Kademe ve kol sınırları disa.py'deki gibi (Q ve boy). Boy D8 yolundan, basamak payı
  (~%8) düşülerek (BOY_DUZ).
- Aylık rejim (rejim.py yöntemi) ve delta çatalları (delta.py; deltaların kendisi ve türü kaba
  ağdan, deltalar.json) ince ağda yeniden kurulur.

Yazar: data/su.json (nehirler ince ağdan, göller kaba çözümden, deltalar), uretim/su/_ince_ag.npz.
"""
import heapq, json, os, sys, time
import numpy as np
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
for p in (BURASI, _Y.U("iklim"), _Y.U("ortak"), _Y.U("buzul")):
    if p not in sys.path:
        sys.path.insert(0, p)
import nehir, disa

GOL_ESIK = 0.42       # disa.goller_kiyi'nin kıyı eş değeri: nehir çizilen kıyıda biter
SIGMA = 1.2           # çizgi düzleme, hücre
BOY_DUZ = 0.92        # D8 yolu düz yoldan ~%8 uzun (basamak)


def yuzey():
    import ince, duzelt, uret_su
    k = np.load(os.path.join(BURASI, "_akim.npz")); s = np.load(os.path.join(BURASI, "_su.npz"))
    z, lat, lon = k["z"].astype(np.float64), k["lat"], k["lon"]
    G = ince.Izgara(lat, lon, z >= 0)
    zi, karai = G.arazi()
    _, _, zr, _, _, _, _ = uret_su.hazirla()
    oyuk = np.minimum(zr - duzelt.yumusat(z), 0)
    deniz = karai < 0.5
    zf = np.where(deniz, -1.0, np.maximum(zi.astype(np.float64) + G.ara(oyuk, doldur=False), 0.5))
    import pickle
    goller = pickle.load(open(os.path.join(BURASI, "_disa.pkl"), "rb"))["goller"]
    gm, sev, kap, maskeler = gol_ince(goller, z.shape, G, zf, deniz)
    return k, G, zf, deniz, gm, sev, kap, goller, maskeler


def gol_ince(goller, kshape, G, zf, deniz):
    """Göl kıyısı ince arazide: gölün seviyesi (gol.py'nin su dengesinden) ince yükseklikte eş
    yükselti çizgisi olur. Bölge kaba gölün ~18 km çevresi; kaba gölün çekirdeği (2 piksel
    içeride) her zaman göl kalır, seviyenin altındaki komşu ince hücreler eklenir, seviyenin
    üstündekiler çıkar. Kaba hücrelerden yuvarlanmış kıyı vadiye oturmuyordu."""
    ny, nx = zf.shape
    gm = np.zeros((ny, nx), bool); sev = np.full((ny, nx), np.nan); kap = np.zeros((ny, nx), bool)
    maskeler = []
    for g in goller:
        cm = np.zeros(kshape[0] * kshape[1], np.float32); cm[g["hucreler"]] = 1
        cm = cm.reshape(kshape)
        r, c = np.where(cm > 0)
        # yalnız gölün çevresi ince ızgaraya (hız)
        ci, cj = G.CI[:, 0], G.CJ[0, :]
        ri = np.where((ci >= r.min() - 3) & (ci <= r.max() + 3))[0]; rj = np.where((cj >= c.min() - 3) & (cj <= c.max() + 3))[0]
        if not len(ri) or not len(rj):
            maskeler.append(None); continue
        i0, i1, j0, j1 = ri[0], ri[-1] + 1, rj[0], rj[-1] + 1
        cekirdek = ndimage.map_coordinates(cm, [G.CI[i0:i1, j0:j1], G.CJ[i0:i1, j0:j1]], order=1) >= GOL_ESIK
        cekirdek &= ~deniz[i0:i1, j0:j1]
        if not cekirdek.any():
            maskeler.append(None); continue
        # kaba gölün en alçak ince hücresinden öncelikli su basma: hep en alçak komşu eklenir,
        # su dengesinin verdiği alana (alan_km2) ulaşınca durur. Kıyı ince arazinin eş yükseltisi
        # olur, alan korunur. (Seviyeyle kesmek küçük gölleri 2-4 kat büyütüyordu: kaba seviye
        # yumuşatılmış araziye göre, ince vadi daha derin.)
        bolge = ndimage.binary_dilation(cekirdek, iterations=8) & ~deniz[i0:i1, j0:j1] & ~gm[i0:i1, j0:j1]
        zz = zf[i0:i1, j0:j1]
        ha = (6371 * np.radians(G.dl)) * (6371 * np.radians(G.dn) * np.cos(np.radians(G.lat[i0:i1])))
        h_, w_ = zz.shape
        # tohum: çekirdeğin her parçasının en alçak hücresi (kaba göl dar boğazla bağlı
        # parçalardan oluşabilir; tek tohum büyük gölü %10'a indiriyordu)
        m = np.zeros_like(cekirdek); gor = np.zeros_like(cekirdek); yig = []; A = 0.0
        lab, n = ndimage.label(cekirdek & bolge)
        for e in range(1, n + 1):
            bas = np.unravel_index(np.argmin(np.where(lab == e, zz, np.inf)), zz.shape)
            yig.append((float(zz[bas]), int(bas[0]), int(bas[1]))); gor[bas] = True
        heapq.heapify(yig)
        while yig and A < g["alan_km2"]:
            _, a, b_ = heapq.heappop(yig)
            m[a, b_] = True; A += ha[a]
            for da, db in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
                x, y = a + da, b_ + db
                if 0 <= x < h_ and 0 <= y < w_ and not gor[x, y] and bolge[x, y]:
                    gor[x, y] = True; heapq.heappush(yig, (float(zz[x, y]), x, y))
        m = ndimage.binary_fill_holes(m)
        m &= ~gm[i0:i1, j0:j1]                     # önce yazılan göl kalır
        gm[i0:i1, j0:j1] |= m
        sev[i0:i1, j0:j1][m] = g["seviye"]
        if not g["cikisli"]:
            kap[i0:i1, j0:j1] |= m
        maskeler.append((i0, j0, m))
    return gm, sev, kap, maskeler


def gol_kiyi_ince(goller, maskeler, lat, lon, S=2):
    """disa.goller_kiyi'nin ince maskeyle olanı: S kat büyütülüp hafif yumuşatılır, 0,5 eş değeri."""
    out = []
    dl, dn = lat[1] - lat[0], lon[1] - lon[0]
    for g, mk in zip(goller, maskeler):
        if mk is None:
            continue
        i0, j0, m = mk
        sub = np.pad(m.astype(float), 2)
        f = ndimage.gaussian_filter(ndimage.zoom(sub, S, order=1), S * 0.75)
        cokgen = []
        for h in disa.es_egri(f, 0.5):
            if len(h) < 6:
                continue
            h = disa.rdp(h, 0.3)
            if len(h) < 4:
                continue
            satir = i0 - 2 + (h[:, 0] + 0.5) / S - 0.5; sutun = j0 - 2 + (h[:, 1] + 0.5) / S - 0.5
            X = np.round((lon[0] + sutun * dn) * 100).astype(int); Y = np.round((lat[0] + satir * dl) * 100).astype(int)
            kod = [int(X[0]), int(Y[0])]
            for i in range(1, len(X)):
                kod += [int(X[i] - X[i - 1]), int(Y[i] - Y[i - 1])]
            cokgen.append(kod)
        if cokgen:
            out.append(dict(c=cokgen, tuz=not g["cikisli"], alan=int(g["alan_km2"]), derin=int(g["derin_m"]),
                            sev=int(g["seviye"]), koken=g.get("koken", ""), giren=round(g["giren_km3_yil"], 2)))
    return out


def boy_hesapla(alici, sira, shape, lat, dl, dn):
    ny, nx = shape
    dyk = 6371 * np.radians(dl); dxk = 6371 * np.radians(dn) * np.cos(np.radians(lat))
    c = np.arange(ny * nx); r = np.maximum(alici, 0)
    i1, j1 = np.divmod(c, nx); i2, j2 = np.divmod(r, nx)
    adim = np.where(alici >= 0, np.hypot((i2 - i1) * dyk, (j2 - j1) * dxk[i1]), 0) * BOY_DUZ
    boy = np.zeros(ny * nx)
    al = alici.tolist(); ad = adim.tolist(); b = boy.tolist()
    for x in sira[::-1].tolist():
        y = al[x]
        if y >= 0:
            v = b[x] + ad[x]
            if v > b[y]:
                b[y] = v
    return np.array(b).reshape(ny, nx)


YATAK_SIGMA = 1.2     # hücre; D8 basamaklarını yumuşatır
YATAK_SAPMA = 0.5     # hücre; düzlenen çizgi D8 yolundan en çok bu kadar ayrılır (vadi tabanında kalır)
YATAK_RDP = 0.06      # hücre; yalnız neredeyse doğrusal noktalar atılır


def yatakta(p):
    """D8 yolu (n, 2) Gauss ile düzlenir, her nokta kendi hücresinden en çok YATAK_SAPMA uzaklaşır; uçlar sabit."""
    g = duzle(p, YATAK_SIGMA)
    d = g - p; r = np.hypot(d[:, 0], d[:, 1])
    k = np.minimum(1.0, YATAK_SAPMA / np.maximum(r, 1e-9))[:, None]
    return p + d * k


def duzle(p, sigma=SIGMA):
    """Yol (n, 2) Gauss ile düzlenir, uçlar sabit (ağırlık uçta 0, iki σ içinde 1'e çıkar)."""
    n = len(p)
    if n < 4:
        return p
    g = ndimage.gaussian_filter1d(p, sigma, axis=0, mode="nearest")
    s = np.arange(n); w = np.clip(np.minimum(s, n - 1 - s) / (2 * sigma), 0, 1)[:, None]
    w = w * w * (3 - 2 * w)
    return p * (1 - w) + g * w


def rejim_kur(k, G, alici, sira, gm, deniz, boy):
    """rejim.py'nin yöntemi ince ağda: her ay ayrı biriktirilir, aşağı uçta iki hazne."""
    import akim, rejim as RJ
    d = akim.hesapla(os.path.join(_Y.U("buzul"), "_iklim_bugun025.npz"))
    dy = 6371e3 * np.radians(G.dl); dx = (6371e3 * np.radians(G.dn) * np.cos(np.radians(G.lat)))[:, None]
    alan = dx * dy * np.ones(gm.shape)
    ay_s = nehir.SANIYE_YIL / 12
    Qay = []
    for m in range(12):
        kay = np.where(gm, G.ara(d["Pay"][m]) - G.ara(d["Egolay"][m], doldur=False), np.maximum(G.ara(d["Ray"][m]), 0)) * alan / 1000
        kay[deniz] = 0
        Qay.append(nehir.debi(alici, sira, kay, gm) / ay_s)
    Qay = np.array(Qay, np.float32)
    gol_ust = nehir.debi(alici, sira, np.where(gm, alan, 0)) / 1e6
    havza = nehir.debi(alici, sira, np.where(deniz, 0, alan)) / 1e6
    tau = 0.5 + boy.ravel() / 2000.0 + 4 * RJ.ss(gol_ust / np.maximum(havza, 1), 0.005, 0.05)

    def rejim(h):
        g = np.maximum(Qay[:, h], 0); t = float(tau[h])
        q = (1 - RJ.TABAN) * RJ.hazne(g, t) + RJ.TABAN * RJ.hazne(g, t + RJ.YERALTI_TAU)
        o = max(q.mean(), 1e-9)
        return [int(round(100 * v / o)) for v in np.maximum(q, 0)]
    return rejim


def nehirler(alici, q, boy, gm, deniz, lat, lon, rejim):
    """disa.nehirler'in kol çıkarımı; çizgi rastgele kaydırma yerine yol boyu düzlemeyle."""
    ny, nx = q.shape
    qf, bf = q.ravel(), boy.ravel()
    # ada: 2,5 milyon km²'den küçük kara parçası (Grönland ~2,2, Avustralya kıtası 7,7). Önce "en büyük
    # parça dışındaki her şey" idi; Köprü Kıstağı kalkınca 9,4 milyon km²'lik güney kıtası ada sayılıp
    # 3 m³/s'lik ada eşiğiyle kol sayısı 1.839'dan 2.903'e çıkıyordu (3 Aralık, köprüsüz dal).
    lab, _ = ndimage.label(~deniz, np.ones((3, 3)))
    hk = (6371 * np.radians(abs(lat[1] - lat[0]))) * (6371 * np.radians(abs(lon[1] - lon[0])) * np.cos(np.radians(lat)))
    alan = np.bincount(lab.ravel(), weights=(hk[:, None] * np.ones((1, len(lon)))).ravel())
    ada = ((alan[lab] < 2.5e6) & ~deniz).ravel()
    nm = (qf >= np.where(ada, disa.ADA_Q, disa.NEHIR_Q)) & ~gm.ravel() & ~deniz.ravel()
    g = nm[np.maximum(alici, 0)] & (alici >= 0) & nm
    cc = np.where(g)[0]; o = np.argsort(alici[cc], kind="stable"); cc = cc[o]; ust = alici[cc]
    bas = np.searchsorted(ust, np.arange(ny * nx)); son = np.searchsorted(ust, np.arange(ny * nx), side="right")
    cocuk = lambda c: cc[bas[c]:son[c]]
    agizlar = [int(c) for c in np.where(nm)[0] if alici[c] < 0 or not nm[alici[c]]]
    agizlar.sort(key=lambda c: -qf[c])
    # gölden çıkan kolun başı: gölün ona akan hücresi başa eklenir (10 Aralık, 5. aşama: çizgi göl kıyısından başlar;
    # önce ilk kara hücresinden başlıyordu, kıyıyla arasında bir hücrelik boşluk kalıyordu)
    gmf = gm.ravel(); gy = np.where(gmf & (alici >= 0))[0]
    gol_cikis = {int(alici[y]): int(y) for y in gy if not gmf[alici[y]]}
    kollar = []; yig = [(c, 1, None) for c in agizlar]
    while yig:
        c, ust_k, katilim = yig.pop()
        stem = [c]; x = c
        while True:
            ch = cocuk(x)
            if len(ch) == 0:
                break
            x = int(ch[np.argmax(bf[ch])]); stem.append(x)
        L = bf[c]
        if ada[c]:
            if L < (disa.ADA_BOY if katilim is None else disa.ADA_KOL_BOY):
                continue
            kk = max(ust_k if katilim is not None else 1, disa.kademe_ada(qf[c], L))
        else:
            kk = max(ust_k if katilim is not None else 1, disa.kademe(qf[c], L))
        stem = stem[::-1]
        if stem[0] in gol_cikis:
            stem.insert(0, gol_cikis[stem[0]])
        uc = katilim if katilim is not None else (int(alici[c]) if alici[c] >= 0 else None)
        if uc is not None:
            stem.append(int(uc))
        kollar.append(dict(k=kk, hucre=stem, katilim=katilim))
        anas = set(stem)
        for s_ in (stem[:-1] if uc is not None else stem):
            for ch in cocuk(s_):
                if int(ch) not in anas:
                    yig.append((int(ch), kk, int(s_)))
    sabit = set(kol["katilim"] for kol in kollar if kol["katilim"] is not None)
    dl, dn = lat[1] - lat[0], lon[1] - lon[0]
    cikis = []
    for kol in kollar:
        h = np.array(kol["hucre"])
        p = np.column_stack([h % nx, h // nx]).astype(float)
        qq = qf[h]
        kes = [0] + [i for i in range(1, len(h) - 1) if int(h[i]) in sabit] + [len(h) - 1]
        pts, qs = [p[0]], [qq[0]]
        for a, b in zip(kes[:-1], kes[1:]):
            # çizgi vadide (10 Aralık, SU_TASARIMI.md 1. aşama): düzleme yoldan en çok YATAK_SAPMA hücre ayırır,
            # sadeleştirme yalnız doğrusal noktaları atar. Önce σ debiyle 1,2-2,6 hücre ve RDP 0,18 hücreydi: noktaların
            # %43'ü vadi tabanının dışında, noktalar arası medyan 6,9 km (en çok 73 km) idi.
            parca = disa.rdp(yatakta(p[a:b + 1]), YATAK_RDP)
            for v in parca[1:]:
                j = a + int(np.argmin(np.hypot(*(p[a:b + 1] - v).T)))
                pts.append(v); qs.append(qq[j])
        pts = np.array(pts)
        X = np.round((lon[0] + pts[:, 0] * dn) * 100).astype(int); Y = np.round((lat[0] + pts[:, 1] * dl) * 100).astype(int)
        kod = [int(X[0]), int(Y[0])]
        for i in range(1, len(X)):
            if X[i] != X[i - 1] or Y[i] != Y[i - 1]:
                kod += [int(X[i] - X[i - 1]), int(Y[i] - Y[i - 1])]
        if len(kod) < 4:
            continue
        uc = int(h[-2] if len(h) > 1 else h[-1])
        o_ = dict(k=kol["k"], p=kod, q=[int(round(10 * np.log10(max(v, 1)))) for v in qs], L=int(bf[uc]), Q=int(qf[uc]))
        if rejim is not None:
            o_["r"] = rejim(uc)
        cikis.append(o_)
    return cikis


def deltalar(alici, q, deniz, gm, lat, lon):
    """Delta türü ve büyüklüğü kaba ağdan (deltalar.json); çatallar ince ağın ağzında."""
    import delta
    tut = json.load(open(os.path.join(BURASI, "deltalar.json"), encoding="utf-8"))["deltalar"]
    ny, nx = q.shape
    qf = q.ravel(); df = deniz.ravel(); gmf = gm.ravel()
    nm = (qf >= 50) & ~gmf & ~df
    agiz = np.array([c for c in np.where(nm)[0] if alici[c] >= 0 and (df[alici[c]] or gmf[alici[c]])])
    ai, aj = np.divmod(agiz, nx)
    yeni = []
    for t in tut:
        la, lo = t["enlem_boylam"]
        d = np.hypot((lat[ai] - la) * 111.2, (lon[aj] - lo) * 111.2 * np.cos(np.radians(la)))
        aday = np.where(d < 40)[0]
        if not len(aday):
            continue
        c = int(agiz[aday[np.argmax(qf[agiz[aday]])]])
        t = dict(t); t["hucre"] = c; t["enlem_boylam"] = [round(float(lat[c // nx]), 2), round(float(lon[c % nx]), 2)]
        yeni.append(t)
    return delta.catallar(yeni, alici, q, deniz, gm, lat, lon)


def _coz(p):
    xy = np.cumsum(np.asarray(p, float).reshape(-1, 2), axis=0) / 100.0
    return xy[:, 0], xy[:, 1]


def _kodla(lo, la):
    X = np.round(np.asarray(lo) * 100).astype(int); Y = np.round(np.asarray(la) * 100).astype(int)
    kod = [int(X[0]), int(Y[0])]
    for m in range(1, len(X)):
        if X[m] != X[m - 1] or Y[m] != Y[m - 1]:
            kod += [int(X[m] - X[m - 1]), int(Y[m] - Y[m - 1])]
    return kod


DELTA_R_UST = 25.0    # km; delta yarıçapının üst sınırı: kıyı çizgisi delta çıkıntısı çizmediği için yelpaze ağza yakın
                      # kalır (45 km'de ve sınırsızken kollar karada uzun yol alıp kıyıya paralel dolaşıyordu)


def deltalar_cizgiden(n, deniz, gm, lat, lon):
    """Delta çatalları ÇİZİLEN nehirden (10 Aralık, sahibi: "Delta ağızlarına bak"). Önceki yol (delta.catallar) tepeyi
    akış ağının hücresinden, hedefi herhangi bir kıyı hücresinden (başka koy ya da göl dahil) seçip karanın üstünden
    100 km'yi aşan eğriler çekiyordu: kollar karada bitiyor, ana nehrin ağzından uzakta başlıyor, biri hiçbir nehre
    değmiyordu. Burada:
    - ana kol: deltanın kaba ağızına 80 km içinde, deltanın döküldüğü suya (deniz ya da göl) dökülen, delta debisinin
      en az %30'unu taşıyan çizilen en büyük nehir; ağız onun son noktası; kolun debisi çataldaki debinin kol sayısına bölümü;
    - r = 8·Qs^0,45 km (delta.py), en çok DELTA_R_UST ve nehir boyunun %60'ı;
    - yan kollar ana kolun son r km'sinde sırayla 0,5 r, 0,75 r, 1,0 r ... yukarıdan, iki yana dönüşümlü çatallanır;
      her biri ağzın o yanındaki, aynı su kütlesinin kıyısına iner (ağızdan çatal uzaklığının 0,25-1,0 katı ötede);
      önce nehrin yönünde çıkar, kıyıya kıvrılır;
    - aynı yandaki sonraki kol öncekinden uzağa iner (kesişmezler), kol ana kolu kesmez; kol yolunun %75'inden önce
      suya girerse ya da başka kolun ağzına 4 km'den yakın biterse atılır; ilk su hücresinde
      kesilir (kıyıya değer).
    Kol çizilemeyen delta (kıyı ya da yol koşulu tutmaz) listede kolsuz kalır. Delta türü, çökel ve büyüklük kaba
    ağdan (deltalar.json)."""
    tut = json.load(open(os.path.join(BURASI, "deltalar.json"), encoding="utf-8"))["deltalar"]
    su_ = deniz | gm
    lab, _ = ndimage.label(su_, structure=np.ones((3, 3)))
    kiyi = ~su_ & ndimage.binary_dilation(su_, structure=np.ones((3, 3)))
    ki, kj = np.where(kiyi)
    _, (wi, wj) = ndimage.distance_transform_edt(~su_, return_indices=True)
    kiyi_lab = lab[wi[ki, kj], wj[ki, kj]]
    dl, dn = lat[1] - lat[0], lon[1] - lon[0]
    ij = lambda lo, la: ((la - lat[0]) / dl, (lo - lon[0]) / dn)
    km_y = 111.2 * abs(dl)
    uclar = []
    for x in n:
        lo, la = _coz(x["p"])
        i, j = ij(lo[-1], la[-1]); i = int(np.clip(round(i), 0, len(lat) - 1)); j = int(np.clip(round(j), 0, len(lon) - 1))
        w = np.argwhere(su_[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2])
        if len(w):
            a, b = max(i - 1, 0) + w[0][0], max(j - 1, 0) + w[0][1]
            uclar.append((x, lo, la, lab[a, b], bool(deniz[a, b])))
    rng = np.random.default_rng(1492)
    out = []
    for t in tut:
        la0, lo0 = t["enlem_boylam"]; kx0 = np.cos(np.radians(la0))
        denize = t["hedef"] == "deniz"
        # ana kol: deltanın debisinin en az %30'unu taşıyan, 80 km içinde aynı suya dökülen en büyük nehir (10 Aralık;
        # önce 40 km içindeki en büyük nehirdi: büyük nehrin ağzı uzak kalınca 487 m³/s'lik dereye 27.804 m³/s'lik delta
        # kolu bağlanıyordu, sahibi: "Sorun var"). Yoksa delta kolsuz kalır.
        aday = [u for u in uclar if u[4] == denize and u[0]["Q"] >= 0.3 * t["debi_m3s"]
                and np.hypot((u[2][-1] - la0) * 111.2, (u[1][-1] - lo0) * 111.2 * kx0) < 80]
        if not aday:
            out.append(dict(c=[], tur=t["tur"], Qs=t["cokel_mt_yil"], hedef=t["hedef"], q=t["debi_m3s"], r=0, agiz=[la0, lo0]))
            continue
        x, lo, la, hedef_lab, _ = max(aday, key=lambda u: u[0]["Q"])
        Qx = 10 ** (np.asarray(x["q"], float) / 10.0)
        seg = np.hypot(np.diff(la) * 111.2, np.diff(lo) * 111.2 * np.cos(np.radians(la[1:])))
        geri = np.concatenate([[0], np.cumsum(seg[::-1])])[::-1]          # ağızdan geriye km
        r_km = min(8 * t["cokel_mt_yil"] ** 0.45, DELTA_R_UST, 0.6 * geri[0])
        if r_km < 8:
            continue
        mi, mj = ij(lo[-1], la[-1]); kx = np.cos(np.radians(la[-1]))
        nk = {"nehir": 4, "yay": 3, "küçük,": 2}[t["tur"].split()[0]] + (1 if t["cokel_mt_yil"] > 200 else 0)
        hedef = kiyi_lab == hedef_lab
        d_agiz = np.hypot((ki - mi) * km_y, (kj - mj) * km_y * kx)
        yollar_ = []; qk = []; bitis = [(mi, mj)]; yan_uzak = {1: 0.0, -1: 0.0}
        # ana kolun hücreleri (kol onu kesmesin): son 1,3 r km, ince ızgarada
        ana = np.zeros(su_.shape, bool)
        tq_ = np.linspace(0, min(1.3 * r_km, geri[0]), 400)
        ai_, aj_ = ij(np.interp(tq_, geri[::-1], lo[::-1]), np.interp(tq_, geri[::-1], la[::-1]))
        ana[np.clip(np.round(ai_).astype(int), 0, len(lat) - 1), np.clip(np.round(aj_).astype(int), 0, len(lon) - 1)] = True
        for b in range(nk - 1):
            f = r_km * (0.5 + 0.25 * b)
            if f > geri[0] * 0.9:
                break
            flo = np.interp(f, geri[::-1], lo[::-1]); fla = np.interp(f, geri[::-1], la[::-1])
            fi, fj = ij(flo, fla)
            # nehrin çatal noktasındaki yönü (biraz aşağısına bakarak)
            g2 = max(f - 0.3 * r_km, 0)
            yi, yj = ij(np.interp(g2, geri[::-1], lo[::-1]), np.interp(g2, geri[::-1], la[::-1]))
            yon = np.array([yi - fi, (yj - fj) * kx]); yon /= max(np.hypot(*yon), 1e-9)
            yan = 1 if b % 2 == 0 else -1
            # ağızdan bakınca bu yan: nehir yönüne dik bileşenin işareti
            dik = ((ki - mi) * km_y) * (-yon[1]) + ((kj - mj) * km_y * kx) * yon[0]
            uy = np.where(hedef & (np.sign(dik) == yan) & (d_agiz > max(0.25 * f, yan_uzak[yan] + 3)) & (d_agiz < 1.0 * f))[0]
            if not len(uy):
                continue
            for h in uy[np.argsort(np.abs(d_agiz[uy] - 0.6 * f))][:15]:
                if min(np.hypot((ki[h] - a) * km_y, (kj[h] - c) * km_y * kx) for a, c in bitis) < 4:
                    continue
                p0 = np.array([fj, fi]); p1 = np.array([kj[h], ki[h]], float)
                L = np.hypot(*(p1 - p0))
                kontrol = p0 + np.array([yon[1] / kx, yon[0]]) / np.hypot(yon[1] / kx, yon[0]) * 0.45 * L
                tt = np.linspace(0, 1, 16)[:, None]
                p = (1 - tt) ** 2 * p0 + 2 * (1 - tt) * tt * kontrol + tt ** 2 * p1
                p = disa.yumusak_kivrim(p, rng, egim=0.0)
                s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
                tq = np.linspace(0, s_[-1], max(int(s_[-1] * 3), 4))
                px = np.interp(tq, s_, p[:, 0]); py = np.interp(tq, s_, p[:, 1])
                ii = np.clip(np.round(py).astype(int), 0, len(lat) - 1); jj = np.clip(np.round(px).astype(int), 0, len(lon) - 1)
                w = np.flatnonzero(su_[ii, jj])
                if not len(w) or tq[w[0]] < 0.75 * s_[-1] or lab[ii[w[0]], jj[w[0]]] != hedef_lab:
                    continue
                if ana[ii[int(0.5 * w[0]):int(0.9 * w[0])], jj[int(0.5 * w[0]):int(0.9 * w[0])]].sum() > 2:   # ana kolu kesmez
                    continue
                son = w[0] + 1
                sec = np.unique(np.r_[np.arange(0, son, 5), son - 1])   # ~0,6 hücre aralık: 0,01° yuvarlama basamak yapmasın
                yollar_.append(_kodla(lon[0] + px[sec] * dn, lat[0] + py[sec] * dl))
                # kolun debisi: ana kolun çataldaki debisinin kol sayısına (ana kol dahil) bölünmüşü
                qk.append(int(np.interp(f, geri[::-1], Qx[::-1]) / nk))
                bitis.append((py[son - 1], px[son - 1])); yan_uzak[yan] = d_agiz[h]
                break
        # kol çizilemeyen delta da listede kalır (c boş): kartın Delta satırı ağızdan bulur
        out.append(dict(c=yollar_, qk=qk, tur=t["tur"], Qs=t["cokel_mt_yil"], hedef=t["hedef"], q=t["debi_m3s"],
                        r=int(r_km), agiz=[round(float(la[-1]), 2), round(float(lo[-1]), 2)]))
    return out


def sadece_deltalar():
    """su.json'un yalnız deltalarını yeniden kurar (_ince_ag.npz ve su.json'daki nehirlerden)."""
    d = np.load(os.path.join(BURASI, "_ince_ag.npz"))
    yol = os.path.join(KOK, "data", "su.json")
    S = json.load(open(yol, encoding="utf-8"))
    S["deltalar"] = deltalar_cizgiden(S["nehirler"], d["deniz"], d["gm"], d["lat"], d["lon"])
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(S, fh, ensure_ascii=False, separators=(",", ":"))
    print("su.json: %d delta, %d tanesi kollu, %d kol" % (len(S["deltalar"]), sum(bool(x["c"]) for x in S["deltalar"]), sum(len(x["c"]) for x in S["deltalar"])))


def main():
    t0 = time.time()
    k, G, zf, deniz, gm, sev, kap, goller, maskeler = yuzey()
    print("yüzey %.0f s" % (time.time() - t0))
    alici, sira = nehir.yonlendir(zf, deniz, sev, kap)
    dy = 6371e3 * np.radians(G.dl); dx = (6371e3 * np.radians(G.dn) * np.cos(np.radians(G.lat)))[:, None]
    alan = dx * dy * np.ones(zf.shape)
    kaynak = np.where(gm, G.ara(k["P"]) - G.ara(k["Egol"], doldur=False), G.ara(k["R"])) * alan / 1000
    kaynak[deniz] = 0
    q = (nehir.debi(alici, sira, kaynak, gm) / nehir.SANIYE_YIL).reshape(zf.shape)
    boy = boy_hesapla(alici, sira, zf.shape, G.lat, G.dl, G.dn)
    print("yönlendirme ve debi %.0f s; en büyük debi %.0f m³/s" % (time.time() - t0, q.max()))
    np.savez_compressed(os.path.join(BURASI, "_ince_ag.npz"), alici=alici, q=q.astype(np.float32), boy=boy.astype(np.float32),
                        gm=gm, deniz=deniz, lat=G.lat, lon=G.lon)
    rejim = rejim_kur(k, G, alici, sira, gm, deniz, boy)
    n = nehirler(alici, q, boy, gm, deniz, G.lat, G.lon, rejim)
    l = gol_kiyi_ince(goller, maskeler, G.lat, G.lon)
    cat = deltalar_cizgiden(n, deniz, gm, G.lat, G.lon)
    veri = dict(ne="Dünyam gölleri ve nehirleri (nehirler su/ince_ag.py, ~0,033° ince arazide; göller su/uret_su.py)",
                kademe_esikleri=dict(k1="Q>=2000 m3/s ya da boy>=1500 km", k2="Q>=600 ya da >=600 km",
                                     k3="Q>=200 ya da >=250 km", k4="Q>=50"),
                nehirler=n, goller=l, deltalar=cat)
    yol = os.path.join(KOK, "data", "su.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    print("su.json: %d kol %s, %d göl, %d delta, %.0f KB; %.0f s" % (len(n), dict(sorted(Counter(x["k"] for x in n).items())),
          len(l), len(cat), os.path.getsize(yol) / 1024, time.time() - t0))


if __name__ == "__main__":
    if "--deltalar" in sys.argv:
        sadece_deltalar()
    else:
        main()
