# -*- coding: utf-8 -*-
"""Doğal tehlike kuralları: Dünyam'da (tehlike.py) ve gerçek Dünya'da (gercek/uret/tehlike_ayar.py) aynı kod.

Bir kural yalnız levha sınırı noktalarını ve hücre konumlarını görür; Dünya'ya özel sabit yok. Katsayılar gerçek Dünya'da
uydurulur ve ayar.json'a yazılır (belge/arastirma/TEHLIKE.md, uretim/tehlike/README.md).

Sınır noktası (N x 8): boylam, enlem, uzunluk km, göreli hız mm/yıl, sınıf sırası (SINIF), teğet doğu km, teğet kuzey km,
üst levha yanı (+1 sol, -1 sağ, 0 yok). Sınırlar ~10 km'lik adımlara bölünür.
"""
import numpy as np
from scipy.spatial import cKDTree

R_KM = 6371.0
SINIF = ["SUB", "CCB", "OCB", "CRB", "CTF", "OTF", "OSR"]   # Bird (2003) sınır sınıfları
ADIM_KM = 10.0
DEPREM_MENZIL = 700.0     # km; bundan uzak sınır noktası katkı vermez
VOLKAN_MENZIL = 600.0
GOZLEM_VOLKAN_KM = 50.0   # gözlenen (ya da sahibin koyduğu) volkanın etki çekirdeği
VOLKAN_ESIK_KM = [200, 150, 100, 50]   # VARSAYIM: "en yakın etkin volkana uzaklık" sınıfları 1-4; 5 = birden çok volkan yakın
VOLKAN_GOZLEM_ESIK = [float(np.exp(-k / GOZLEM_VOLKAN_KM)) for k in VOLKAN_ESIK_KM] + [1.5]
DEPREM_PGA_ESIK = [0.05, 0.1, 0.2, 0.4]   # VARSAYIM: GEM ivmesi (g) sınıf sınırları; sınıf 1-5


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def kiris(km):
    return 2 * np.sin(km / R_KM / 2)


def noktala(parcalar):
    """parcalar: (x1, y1, x2, y2, hiz_mm, sinif, ust_yani) dizisi -> sınır noktaları (N x 8)."""
    P = []
    for x1, y1, x2, y2, v, s, u in parcalar:
        if abs(x2 - x1) > 180 or s not in SINIF:
            continue
        c = np.cos(np.radians((y1 + y2) / 2))
        tx, ty = (x2 - x1) * c * 111.2, (y2 - y1) * 111.2
        km = float(np.hypot(tx, ty))
        if km == 0:
            continue
        m = max(1, int(np.ceil(km / ADIM_KM)))
        t = (np.arange(m) + 0.5) / m
        P.append(np.c_[x1 + t * (x2 - x1), y1 + t * (y2 - y1), np.full(m, km / m), np.full(m, v),
                       np.full(m, SINIF.index(s)), np.full(m, tx / km * 111.2), np.full(m, ty / km * 111.2), np.full(m, u)])
    return np.vstack(P)


class Ciftler:
    """Her hücre için menzildeki sınır noktaları: uzaklık, sınıf, hız, üst levha yanında mı."""

    def __init__(self, lat, lon, P, menzil):
        self.n = len(lat)
        S = cKDTree(xyz(lat, lon)).sparse_distance_matrix(cKDTree(xyz(P[:, 1], P[:, 0])), kiris(menzil),
                                                           output_type="coo_matrix")
        c, p = S.row, S.col
        q = P[p]
        self.c = c
        self.d = (2 * np.arcsin(np.clip(S.data / 2, 0, 1)) * R_KM).astype(np.float32)
        self.cls = q[:, 4].astype(np.int8)
        self.L = q[:, 2].astype(np.float32)
        self.lv = np.log(np.maximum(q[:, 3], 1.0)).astype(np.float32)
        dx = ((lon[c] - q[:, 0] + 180) % 360 - 180) * np.cos(np.radians(q[:, 1]))
        dy = lat[c] - q[:, 1]
        self.ust = (np.sign(q[:, 5] * dy - q[:, 6] * dx) * q[:, 7]).astype(np.int8)

    def topla(self, t, secim=None):
        if secim is None:
            return np.bincount(self.c, t, minlength=self.n)
        return np.bincount(self.c[secim], t[secim] if len(t) == len(secim) else t, minlength=self.n)


def deprem_ham(C, A):
    """Sığ deprem tehlikesi göstergesi: taban + Σ L · e^(a_sınıf) · v^b · e^(-d / r_sınıf).
    Bird ve Kagan (2004): sismisite sınır türüne ve hıza bağlı, kuşak genişliği türe göre."""
    lw = np.array([A["log_agirlik"][s] for s in SINIF], np.float32)
    r = np.array([A["r_km"][s] for s in SINIF], np.float32)
    t = C.L * np.exp(lw[C.cls] + np.float32(A["b"]) * C.lv - C.d / r[C.cls])
    return A["taban"] + C.topla(t)


def yay_bilesen(C, mu, sigma, b):
    """Dalma yayı: üst levha yanında hendekten mu km geride, sigma genişlikte (Syracuse ve Abers 2006); ve dalan levha yanı."""
    sub = (C.cls == SINIF.index("SUB")) | (C.cls == SINIF.index("OCB"))
    yay = C.L * np.exp(b * (C.lv - 4) - (C.d - mu) ** 2 / (2 * sigma ** 2))
    return C.topla(np.where(sub & (C.ust > 0), yay, 0)), C.topla(np.where(sub & (C.ust <= 0), yay, 0))


def ustel_bilesen(C, sinif, r):
    return C.topla(np.where(C.cls == SINIF.index(sinif), C.L * np.exp(-C.d / r), 0))


def volkan_bilesenler(C, A):
    """Volkan yoğunluğunun bileşenleri: taban, dalma yayı (üst ve dalan yan), çarpışma, kıta yarığı, sırt."""
    u, a = yay_bilesen(C, A["mu_km"], A["sigma_km"], A["b"])
    return np.vstack([np.ones(C.n), u, a] + [ustel_bilesen(C, s, A["r_km"][s]) for s in ("CCB", "CRB", "OSR")])


def volkan_ham(C, A):
    return np.asarray(A["katsayi"]) @ volkan_bilesenler(C, A)


def volkan_gozlem(lat, lon, V):
    """Gözlenen volkanlardan çekirdek toplamı (V: N x 2 enlem, boylam)."""
    if not len(V):
        return np.zeros(len(lat))
    S = cKDTree(xyz(lat, lon)).sparse_distance_matrix(cKDTree(xyz(V[:, 0], V[:, 1])), kiris(300), output_type="coo_matrix")
    return np.bincount(S.row, np.exp(-(2 * np.arcsin(np.clip(S.data / 2, 0, 1)) * R_KM) / GOZLEM_VOLKAN_KM), minlength=len(lat))


def esik_pay(m, w, paylar):
    """Model değerinin alan ağırlıklı payları gözlemin sınıf paylarına eşit olsun diye eşikler."""
    o = np.argsort(m)
    cw = np.cumsum(w[o]) / w.sum()
    return [float(m[o][min(np.searchsorted(cw, k), len(m) - 1)]) for k in np.cumsum(paylar)[:-1]]


def uyum(a, b, w):
    return round(float(np.average(a == b, weights=w)), 3), round(float(np.average(abs(a - b) <= 1, weights=w)), 3)


# ---------------------------------------------------------------- tsunami
TSUNAMI_MENZIL = 2000.0   # km
TSUNAMI_UC_KM = 40.0      # yol denetiminde kaynak ve kıyı ucundan bu kadarı sayılmaz (kıyı kıvrımı, yay adaları)
TSUNAMI_OLAY_ESIK = [1, 2, 3, 5, 8]   # VARSAYIM: 1900'den beri 50 km içinde >= 1 m tırmanmalı ayrı olay sayısı, sınıf 1-5


def tsunami_kaynak(P):
    """Dalma (SUB, OCB) noktaları ~50 km'lik kümelere: boylam, enlem, uzunluk km, uzunluk ağırlıklı hız."""
    Q = P[np.isin(P[:, 4], [SINIF.index("SUB"), SINIF.index("OCB")])]
    g = np.round(Q[:, 1] / 0.45).astype(np.int64) * 100000 + np.round(Q[:, 0] / 0.45).astype(np.int64)
    _, inv = np.unique(g, return_inverse=True)
    n = np.bincount(inv); L = np.bincount(inv, Q[:, 2])
    return np.c_[np.bincount(inv, Q[:, 0]) / n, np.bincount(inv, Q[:, 1]) / n, L, np.bincount(inv, Q[:, 3] * Q[:, 2]) / L]


class TsunamiCiftler:
    """Kıyı hücresi ile kaynak arasındaki uzaklık ve açık deniz yolu (büyük daire üstünde, uçlar hariç kara yok)."""

    def __init__(self, lat, lon, K, kara_mi, adim=101):
        self.n = len(lat)
        S = cKDTree(xyz(lat, lon)).sparse_distance_matrix(cKDTree(xyz(K[:, 1], K[:, 0])), kiris(TSUNAMI_MENZIL),
                                                           output_type="coo_matrix")
        self.c, p = S.row, S.col
        self.d = 2 * np.arcsin(np.clip(S.data / 2, 0, 1)) * R_KM
        self.L, self.lv = K[p, 2], np.log(np.maximum(K[p, 3], 1.0))
        A, B = xyz(lat[self.c], lon[self.c]), xyz(K[p, 1], K[p, 0])
        acik = np.ones(len(self.c), bool)
        for f in np.linspace(0, 1, adim):
            m = (self.d * f > TSUNAMI_UC_KM) & (self.d * (1 - f) > TSUNAMI_UC_KM)
            if not m.any():
                continue
            X = A[m] * (1 - f) + B[m] * f
            X /= np.linalg.norm(X, axis=1)[:, None]
            acik[np.where(m)[0][kara_mi(np.degrees(np.arcsin(X[:, 2])), np.degrees(np.arctan2(X[:, 1], X[:, 0])))]] = False
        self.acik = acik


def tsunami_ham(T, A):
    """Kıyıya ulaşan dalma kaynaklı tsunami göstergesi: Σ açık yolda L · v^b · e^(-d / r)."""
    return 1e-6 + np.bincount(T.c, np.where(T.acik, T.L * np.exp(A["b"] * T.lv - T.d / A["r_km"]), 0), minlength=T.n)


# ---------------------------------------------------------------- nehir taşkını
TASKIN_BANT = (50.0, 200.0, 1000.0, 5000.0)   # m³/s; her bant kendi en yakın nehrine göre ölçülür
TASKIN_PAY_ESIK = [0.05, 0.15, 0.3, 0.5, 0.75]  # VARSAYIM: 100 yıllık taşkında su altında kalan hücre payı, sınıf 1-5


def nehir_q(xs, ys, qs, lat0, lon0, adim, shape):
    """Nehir noktalarını (boylam, enlem, debi) ızgaraya işler: hücreden geçen en büyük debi."""
    r = np.round((lat0 - ys) / adim - 0.5).astype(int)
    c = np.round((xs - lon0) / adim - 0.5).astype(int)
    ok = (r >= 0) & (r < shape[0]) & (c >= 0) & (c < shape[1])
    Q = np.zeros(shape, np.float32)
    np.maximum.at(Q, (r[ok], c[ok]), qs[ok])
    return Q


def taskin_olc(z, kara, Q, lat, adim):
    """Her debi bandı için: en yakın nehre uzaklık (km) ve nehre göre yükseklik (m; HAND benzeri, en yakın nehir
    pikselinin yüksekliği). Pahalı kısım; katsayılar taskin_ham'da."""
    from scipy import ndimage
    km_y = adim * 111.2
    km_x = km_y * np.maximum(np.cos(np.radians(lat)), 0.05)[:, None]
    out = []
    for b in TASKIN_BANT:
        m = Q >= b
        if not m.any():
            out.append(None); continue
        _, (pi, pj) = ndimage.distance_transform_edt(~m, return_indices=True)
        ii, jj = np.indices(m.shape, sparse=True)
        d = np.hypot((pi - ii) * km_y, (pj - jj) * km_x).astype(np.float32)
        h = (z - z[pi, pj]).astype(np.float32)
        out.append((d, h, Q[pi, pj]))
        del pi, pj
    return out


def taskin_ham(olc, A):
    """Taşkın göstergesi: bantların en büyüğü, w(Q) · e^(-max(h,0) / h(Q)) · e^(-d / D(Q));
    h(Q) = h0 (Q/1000)^c (taşkın derinliği debiyle büyür), D(Q) = d0 (Q/1000)^e, w(Q) = (Q/1000)^g."""
    m = None
    for o in olc:
        if o is None:
            continue
        d, h, q = o
        s = q / 1000.0
        v = s ** A["g"] * np.exp(-np.maximum(h, 0) / (A["h0"] * s ** A["c"]) - d / (A["d0"] * s ** A["e"]))
        m = v if m is None else np.maximum(m, v)
    return m


# ---------------------------------------------------------------- yangın
YANGIN_PAY_ESIK = [0.001, 0.01, 0.03, 0.1, 0.3]   # VARSAYIM: yıllık yanan alan payı (sınıf 1-5; ~1000, 100, 33, 10, 3 yılda bir)
AY_GUN = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def atmosfer_ustu(lat):
    """Aylık ortalama atmosfer üstü ışınım (MJ/m²/gün), FAO-56 (Allen vd. 1998) denklem 21; ay ortası günü."""
    J = np.cumsum(AY_GUN) - AY_GUN / 2
    phi = np.radians(np.asarray(lat, float))[None, :]
    dr = 1 + 0.033 * np.cos(2 * np.pi * J / 365.25)[:, None]
    d = 0.409 * np.sin(2 * np.pi * J / 365.25 - 1.39)[:, None]
    ws = np.arccos(np.clip(-np.tan(phi) * np.tan(d), -1, 1))
    return 24 * 60 / np.pi * 0.082 * dr * (ws * np.sin(phi) * np.sin(d) + np.cos(phi) * np.cos(d) * np.sin(ws))


def yangin_girdi(T, P, lat):
    """T, P (12, ny, nx) °C ve mm/ay; lat (ny,). Dönüş: yıllık yağış, kurak büyüme ayı sayısı (T > 5, P < PE/2;
    PE Oudin vd. 2005), en sıcak ay."""
    Ra = atmosfer_ustu(lat)[:, :, None]
    PE = np.where(T > -5, Ra / 2.45 * (T + 5) / 100, 0) * AY_GUN[:, None, None]
    kurak = ((T > 5) & (P < 0.5 * PE)).sum(0)
    return P.sum(0), kurak, T.max(0)


def yangin_ham(Pyil, kurak, Tmax, A):
    """Yangın göstergesi: yakıt (yağışla artar) x kurak mevsim x sıcaklık; çok yağışlı yerde kurak ay yoksa sıfıra iner."""
    def ss(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    return ss(Pyil, A["p1"], A["p2"]) * ss(kurak, A["k1"], A["k2"]) * ss(Tmax, A["t1"], A["t2"])


# ---------------------------------------------------------------- tropik fırtına
TROPIK_ESIK = [0.1, 0.5, 1, 2, 4]   # VARSAYIM: 100 km içinden geçen kasırga gücünde (>= 64 kn) fırtına, on yılda; sınıf 1-5


def tropik_dogum(SST, lat, A):
    """Aylık deniz yüzeyi sıcaklığından (12, ny, nx; kara NaN) yıllık doğum göstergesi: Gray (1968) koşullarından motorun
    bildikleri, deniz sıcaklığı ve ekvatordan uzaklık (girdap kuvveti)."""
    def ss(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    e = np.abs(np.asarray(lat))[:, None]
    return np.nansum(ss(SST, A["s1"], A["s2"]), axis=0) * ss(e, A.get("e1", 4), A.get("e2", 8)) * (1 - ss(e, 25, 35))


def tropik_ham(G, lat1, A):
    """1° ızgarada (G: 180 x 360, kuzey üstte, boylam -180'den) doğum göstergesinin fırtına yollarıyla taşınması:
    alize kuşağında batıya, sonra kutba (Kuzey'de kuzeye, Güney'de güneye) kayan Gauss çekirdek; boylamda dolanır."""
    from scipy.signal import fftconvolve
    sg = A["sigma"]; n = int(3 * sg + max(abs(A["bati"]), abs(A["kutup"]))) + 2
    dy, dx = np.mgrid[-n:n + 1, -n:n + 1]
    out = np.zeros_like(G)
    for yari, isaret in ((lat1 >= 0, 1), (lat1 < 0, -1)):
        # hedef - kaynak = (kutup * işaret, -bati): satır ekseni kuzey üstte olduğundan kuzey = -satır
        K = np.exp(-((dx + A["bati"]) ** 2 + (dy + isaret * A["kutup"]) ** 2) / (2 * sg * sg))
        Gy = np.where(yari[:, None], G, 0)
        Gp = np.concatenate([Gy[:, -n:], Gy, Gy[:, :n]], axis=1)
        out += fftconvolve(Gp, K, mode="same")[:, n:-n]
    return out


# ------------------------------------------------------------------ heyelan
# Stanley ve Kirschbaum (2017, Nat Hazards 87, 145-164; NASA'nın küresel heyelan yatkınlığı haritası) yöntemi: kaya
# türü ve faya uzaklık bulanık gama birleşimiyle (gama 0,9), eğim çarpımla girer (düz yer hiç yatkın olmaz). Orman
# kaybı ve yol 21. yüzyılın insan etkisi: Dünyam'da karşılığı yok, ikisi de alınmadı. Sınıf sınırları makaleninki
# sınıf payları (her sınıf bir üsttekinin ~2 katı, en yüksek ~%3): eşikler gerçek Dünya'da bu paylara göre konur
# (tehlike_ayar.py). Makalenin bulanık eşikleri (0,11, 0,49, 0,67, 0,75) kullanılamaz: makalenin eğimi 90 m'lik
# eğimin 1 km'deki en büyüğü, buradaki 1/30° (~3,7 km) ortalama eğim; gerçek Dünya karasında ortancası 0,36°.
# Sınıf 0 çok düşük, 1 düşük, 2 orta, 3 yüksek, 4 çok yüksek.
HEYELAN_PAY = [16 / 31, 8 / 31, 4 / 31, 2 / 31, 1 / 31]   # makalede her sınıf bir üsttekinin ~2 katı, en yüksek ~%3
HEYELAN_GAMA = 0.9
HEYELAN_A = dict(s_orta=3.0, s_yay=2.0, fay_km=400.0)   # VARSAYIM (gözlemsiz; aşağıdaki tehlike_ayar.py denetimine bak)
# VARSAYIM: kaya puanı, makalenin Tablo 3'ü (Nadim vd. 2006; genç volkanik 1,0, tortul 0,6-0,8, eski derinlik ve
# metamorfik 0,2-0,4) yaş bilgisi olmadan kaya türüne indirgenmiş
HEYELAN_GLIM = {"su": 0.8, "ss": 0.7, "sm": 0.7, "sc": 0.5, "ev": 0.6, "py": 1.0, "va": 0.8, "vi": 0.9, "vb": 0.6,
                "pa": 0.4, "pi": 0.4, "pb": 0.4, "mt": 0.3, "ig": 0.1}
HEYELAN_DUNYAM = {"kalkan": 0.2, "kok": 0.3, "granit": 0.4, "eskikiv": 0.4, "kivrim": 0.7, "karbonat": 0.5,
                  "mermer": 0.3, "ortu": 0.7, "molas": 0.7, "tuz": 0.6, "bazalt": 0.6, "yay": 0.9, "yarik": 0.6,
                  "yesiltas": 0.3, "ofiyolit": 0.6, "aluvyon": 0.8}
# faya uzaklık üyeliği 1/(1+(d/fay_km)^2); fay yerine levha sınırları (makalenin GMW fayları kıta içinde de sık: bu
# seyrekliği fay_km'nin ayarı karşılar)


def fay_uzaklik(lat, lon, P):
    """Her hücrenin en yakın sınır noktasına uzaklığı, km."""
    d, _ = cKDTree(xyz(P[:, 1], P[:, 0])).query(xyz(lat, lon))
    return 2 * R_KM * np.arcsin(np.clip(d / 2, 0, 1))


def heyelan_ham(egim_der, kaya, fay_km, A):
    """egim_der: eğim (derece), kaya: kaya puanı 0-1, fay_km: sınıra uzaklık. Bulanık yatkınlık 0-1."""
    ms = 1.0 / (1.0 + (np.maximum(egim_der, 1e-3) / A["s_orta"]) ** (-A["s_yay"]))   # ArcGIS "large"
    mf = 1.0 / (1.0 + (fay_km / A["fay_km"]) ** 2)                               # ArcGIS "small"
    g = HEYELAN_GAMA
    return ms * (1 - (1 - kaya) * (1 - mf)) ** g * (kaya * mf) ** (1 - g)


# ---------------------------------------------------------------------- çığ
# Gözlem yok (küresel bir çığ kataloğu ya da haritası bulunamadı): kural VARSAYIM. Çığ eğimli yerde ve kalın kar
# örtüsünde olur; ikisinin bulanık çarpımı. Kar: ortalaması 0 °C'nin altındaki ayların yağışı (mm su). Eğim üyeliği
# heyelanınkiyle aynı ızgarada ve aynı biçimde. Gerçek Dünya'da bilinen çığ bölgelerinde denetlenir (tehlike_ayar.py).
CIG_A = dict(s_orta=3.0, s_yay=2.0, kar_orta=300.0, kar_yay=2.0)   # VARSAYIM
CIG_ESIK = [0.05, 0.15, 0.3, 0.5, 0.7]                              # VARSAYIM: gösterge sınıf 1-5


def kar_suyu(T, P):
    """T, P: 12 aylık (12 x ...). Ortalaması 0 °C altındaki ayların yağış toplamı, mm."""
    return np.where(T < 0, P, 0).sum(0)


def cig_ham(egim_der, kar_mm, A):
    ms = 1.0 / (1.0 + (np.maximum(egim_der, 1e-3) / A["s_orta"]) ** (-A["s_yay"]))
    mk = 1.0 / (1.0 + (np.maximum(kar_mm, 1e-3) / A["kar_orta"]) ** (-A["kar_yay"]))
    return ms * mk


# ------------------------------------------------------- orta enlem fırtınası
# Gözlem: NCEP/NCAR yeniden analizinin 6 saatlik 10 m rüzgârı (2011-2020), ızgara kutusu ortalaması 12 m/s'yi aşan
# gün sayısı (yılda). Tahmin: Eady büyümesinin kaba karşılığı f·|∂T/∂y| (en baroklin ayın meridyen sıcaklık eğimi,
# K/1000 km, |sin enlem| ile), en rüzgârlı ayın ortalama rüzgâr vektörünün boyu (m/s) ve kıyıdan içeri uzaklık.
# Girdiler NCEP ızgarasının ölçeğinde (FIRTINA_ADIM) hesaplanır; Dünyam'da da aynı ölçeğe toplanır.
FIRTINA_ADIM = 1.875
FIRTINA_ESIK = [0.5, 2, 5, 15, 40]   # VARSAYIM: 12 m/s üstü rüzgârlı gün, yılda; sınıf 1-5


def firtina_girdi(T, U, V, lat, adim, kara):
    """T, U, V: 12 x H x W (°C, m/s), lat: satır enlemleri, adim: satır aralığı (°), kara: H x W. -> (f·|dT/dy|, W).
    Rüzgâr karada en yakın deniz hücresinden alınır: Dünyam motoru karada yüzey pürüzlülüğüyle yavaşlatmaz (orta
    enlem karasında ortanca 5,7 m/s, NCEP'te 2,7), içeri sönümü kıyıdan uzaklık terimi taşır."""
    from scipy import ndimage
    dy = np.radians(adim) * R_KM / 1000.0      # 1000 km
    gy = np.abs(np.gradient(T, axis=1) / dy).max(0)
    W = np.hypot(U, V).max(0)
    _, (i, j) = ndimage.distance_transform_edt(kara, return_indices=True)
    return np.abs(np.sin(np.radians(lat)))[:, None] * gy, W[i, j]


def firtina_ham(fg, W, dk_km, A):
    """Rüzgârlı gün tahmini (yılda): log(gün + 0,5) doğrusal."""
    return np.maximum(np.exp(A["a"] + A["b"] * fg + A["c"] * W + A["d"] * dk_km / 1000.0) - 0.5, 0)


# ---------------------------------------------------------------------- sel
# Ani sel (dar vadide kısa sürede kabaran su; nehir taşkınından ayrı). Küresel bir ani sel kataloğu ya da haritası
# bulunamadı: kural VARSAYIM. Şiddetli yağış ve dik, küçük havza: en yağışlı ayın yağışı ile çevredeki (SEL_KOMSU_KM)
# en dik eğimin bulanık çarpımı. Kurak bölgelerin vadi selleri (vadi, sağanak) aylık yağışla görülmez: eksik kalır.
SEL_A = dict(p_orta=150.0, p_yay=2.0, s_orta=3.0, s_yay=2.0)   # VARSAYIM
SEL_KOMSU_KM = 10.0
SEL_ESIK = [0.05, 0.15, 0.3, 0.5, 0.7]                          # VARSAYIM: gösterge sınıf 1-5


def sel_ham(pmax_mm, egim_der, A):
    mp = 1.0 / (1.0 + (np.maximum(pmax_mm, 1e-3) / A["p_orta"]) ** (-A["p_yay"]))
    ms = 1.0 / (1.0 + (np.maximum(egim_der, 1e-3) / A["s_orta"]) ** (-A["s_yay"]))
    return mp * ms


# ------------------------------------------------------------------ deprem fayları (20 Aralık)
# Sahibi: "Depremleri gerçekçi fay hattı şeklinde yapmayı deneyelim"; görselle "D". Deprem göstergesi = levha sınırı
# terimi (deprem_ham) + fay terimi Σ L · e^a · s^b · e^(-√(d² + h²) / r), s faylın kayma hızı (mm/yıl). Fay terimi
# gerçek Dünya'da GEM küresel etkin fay veritabanıyla (GAF-DB) GEM tehlike haritasına ayarlı. Dünyam'da fay izi yok:
# (1) kıtasal levha sınırları (CCB, CRB, CTF) fay sayılır; (2) deformasyon kuşağında dağ önü kenarları (kabartmanın
# Canny kenarı) fay sayılır. Kayma, Dünya'daki "sınıra uzaklığa göre fay kayması yoğunluğu" tablosundan dağıtılır.
FAY_MENZIL = 100.0        # km
FAY_BIN_KM = [0, 25, 50, 100, 200, 300, 500, 800, 1200]


def fay_terim(lat, lon, F, A):
    """F: (boylam, enlem, uzunluk km, kayma mm/yıl) dizisi; her hücreye fay katkısı."""
    S = cKDTree(xyz(lat, lon)).sparse_distance_matrix(cKDTree(xyz(F[:, 1], F[:, 0])), kiris(FAY_MENZIL),
                                                      output_type="coo_matrix")
    d = 2 * np.arcsin(np.clip(S.data / 2, 0, 1)) * R_KM
    t = F[S.col, 2] * np.exp(A["a"] + A["b"] * np.log(np.maximum(F[S.col, 3], 1e-3)) - np.sqrt(d * d + A["h_km"] ** 2) / A["r_km"])
    return np.bincount(S.row, t, minlength=len(lat))


def fay_yogunluk(P, A, d_km, k):
    """Sınıra d_km uzaklıkta, en yakın sınır noktası k olan yerde beklenen fay kayması yoğunluğu (mm/yıl·km / km²):
    Dünya tablosu (sınıf, uzaklık) × sınırın hızı."""
    merk = (np.array(FAY_BIN_KM[:-1]) + np.array(FAY_BIN_KM[1:])) / 2
    r = np.zeros(d_km.shape)
    for s, ad in enumerate(SINIF):
        m = P[k, 4] == s
        r[m] = np.interp(d_km[m], merk, A["yogunluk"][ad], right=0) * P[k[m], 3]
    return r


def sinir_faylari(P, A):
    """Levha sınırı noktaları fay: kayma = hız × Dünya'da sınırın 25 km içindeki fayların payı (sınıfa göre)."""
    pay = np.array([A["yogunluk"][s][0] * 2 * FAY_BIN_KM[1] for s in SINIF])
    F = np.c_[P[:, 0], P[:, 1], P[:, 2], P[:, 3] * pay[P[:, 4].astype(int)]]
    return F[F[:, 3] > 0]


def kenar(z, kara, lat, sigma):
    """Canny benzeri kenar: düzgünleştirilmiş yükseltinin eğim büyüklüğü ve eğim yönünde yerel en büyükler."""
    from scipy import ndimage
    zz = ndimage.gaussian_filter(np.where(kara, z, 0).astype(np.float32), sigma)
    gy, gx = np.gradient(zz)
    gx = gx / np.maximum(np.cos(np.radians(lat)), 0.1)[:, None]
    g = np.hypot(gx, gy)
    q = (((np.degrees(np.arctan2(gy, gx)) + 180) % 180 + 22.5) // 45).astype(int) % 4
    nms = np.zeros(g.shape, bool)
    for kk, (dy, dx) in {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (1, -1)}.items():
        nms |= (q == kk) & (g >= np.roll(np.roll(g, dy, 0), dx, 1)) & (g >= np.roll(np.roll(g, -dy, 0), -dx, 1))
    return g, nms


def kenar_faylari(z, kara, lat, lon, P, A):
    """Deformasyon kuşağında (sınırdan 25 km öte, beklenen kayma yoğunluğu > 0) güçlü ve uzun dağ önü kenarları.
    z, kara, lat, lon: yaklaşık 1/15°'lik ızgara. Döner: F dizisi ve kenar maskesi."""
    from scipy import ndimage
    K = A["kenar"]
    px = abs(lat[1] - lat[0]) * 111.2
    g, nms = kenar(z, kara, lat, K["sigma"])
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    dd, kp = cKDTree(xyz(P[:, 1], P[:, 0])).query(xyz(LA.ravel(), LO.ravel()))
    dd = (2 * np.arcsin(dd / 2) * R_KM).reshape(kara.shape); kp = kp.reshape(kara.shape)
    rho = fay_yogunluk(P, A, dd, kp)
    alan = kara & (rho > 0) & (dd > FAY_BIN_KM[1])
    e = nms & alan & (g > np.percentile(g[alan], K["yuzdelik"]))
    lab, _ = ndimage.label(e, np.ones((3, 3)))
    e &= np.bincount(lab.ravel())[lab] * px >= K["en_kisa_km"]
    # yerel kenar payı: kayma yoğunluğu yakındaki kenarlara paylaştırılır
    fr = ndimage.gaussian_filter(e.astype(float), 10) / np.maximum(ndimage.gaussian_filter(alan.astype(float), 10), 1e-3)
    ei, ej = np.where(e)
    s = rho[ei, ej] * px / np.maximum(fr[ei, ej], 0.01)
    return np.c_[LO[ei, ej], LA[ei, ej], np.full(len(ei), px), s], e
