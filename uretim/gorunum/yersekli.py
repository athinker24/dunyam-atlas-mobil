"""Yer şekli sınıflaması (Hammond 1964; otomatik sürümü Dikau vd. 1991, küresel sürümü Karagulle vd. 2017).

Her piksel için kare bir pencerede üç ölçü:
  1. hafif eğimli alan payı (eğim < esik): A > %80, B %50-80, C %20-50, D < %20
  2. yerel yükseklik farkı (en yüksek - en alçak): 1 < 30 m, 2 < 91, 3 < 152, 4 < 305, 5 < 914, 6 >= 914
     (Hammond'un 100, 300, 500, 1000, 3000 fit sınırları)
  3. profil: hafif eğimli alanın pencerenin alt yarısında mı üst yarısında mı olduğu
     (yaklaşık: hafif eğimli piksellerin ortalama yüksekliği pencere ortasının altında mı)

Sınıflar WTE 2020'nin dört yer şekline (ova, masa, tepe, dağ) toplanır. "Dağınık tepeler/dağlar" Hammond'un
"tepeli/dağlı ova"sı (hafif eğimli alan çok, ama yükseklik farkı büyük); Esri'nin geliştirilmiş Hammond
katmanındaki "scattered hills/mountains" adlandırmasına uyularak tepe ve dağa sayıldı (seçim).
"""
import numpy as np
from scipy import ndimage

SINIF = [
    # (kod, ad, WTE dörtlüsü, renk)
    (1, "Düz ova", "ova", (190, 222, 150)),
    (2, "Dalgalı ova", "ova", (150, 200, 120)),
    (3, "Dağınık tepeler", "tepe", (238, 214, 105)),
    (4, "Dağınık dağlar", "dag", (232, 150, 70)),
    (5, "Masa ve plato", "masa", (110, 185, 200)),
    (6, "Açık tepeler", "tepe", (215, 185, 80)),
    (7, "Açık dağlar", "dag", (200, 105, 65)),
    (8, "Tepeler", "tepe", (190, 160, 60)),
    (9, "Alçak dağlar", "dag", (160, 75, 60)),
    (10, "Yüksek dağlar", "dag", (115, 50, 55)),
]
DORTLU = {k: d for k, _, d, _ in SINIF}
FARK_SINIR = (30.0, 91.0, 152.0, 305.0, 914.0)


def egim(z, dy, dx):
    """Eğim (m/m). dy: satır aralığı (m), dx: sütun aralığı (m), satır başına dizi ya da sayı."""
    gy = np.gradient(z, axis=0) / dy
    gx = np.gradient(z, axis=1) / (np.asarray(dx)[:, None] if np.ndim(dx) else dx)
    return np.hypot(gx, gy)


def siniflandir(z, kara, dy, dx, pencere, esik=0.08, fark_carpan=1.0, cogunluk=0):
    """z (m), kara (bool), dy, dx (m), pencere (piksel, tek sayı), esik: hafif eğim sınırı (m/m),
    fark_carpan: kaba ızgarada eksik ölçülen yükseklik farkını düzeltme çarpanı. Sonuç: sınıf kodu (0 deniz)."""
    z = np.where(kara, z, np.nan)
    zf = np.where(kara, z, 0.0)
    e = egim(zf, dy, dx)
    hafif = (e < esik) & kara
    karaf = kara.astype(np.float32)
    n = ndimage.uniform_filter(karaf, pencere)
    pay = ndimage.uniform_filter(hafif.astype(np.float32), pencere) / np.maximum(n, 1e-6)
    zmax = ndimage.maximum_filter(np.where(kara, zf, -1e9), pencere)
    zmin = ndimage.minimum_filter(np.where(kara, zf, 1e9), pencere)
    fark = (zmax - zmin) * fark_carpan
    orta = 0.5 * (zmax + zmin)
    hz = ndimage.uniform_filter(np.where(hafif, zf, 0.0), pencere)
    hn = ndimage.uniform_filter(hafif.astype(np.float32), pencere)
    hafif_ort = np.where(hn > 0, hz / np.maximum(hn, 1e-9), orta)
    ust = hafif_ort > orta                         # hafif eğimli alan üst yarıda: masa

    fs = np.digitize(fark, FARK_SINIR) + 1          # 1..6
    s = np.zeros(z.shape, np.uint8)
    AB = pay >= 0.5
    C = (pay >= 0.2) & ~AB
    D = pay < 0.2
    s[AB & (pay >= 0.8) & (fs <= 2)] = 1
    s[AB & (pay < 0.8) & (fs <= 2)] = 2
    s[AB & (fs >= 3) & ~ust & (fs <= 4)] = 3
    s[AB & (fs >= 5) & ~ust] = 4
    s[AB & (fs >= 3) & ust] = 5
    s[C & (fs <= 4)] = 6
    s[C & (fs >= 5)] = 7
    s[D & (fs <= 4)] = 8
    s[D & (fs == 5)] = 9
    s[D & (fs == 6)] = 10
    s[~kara] = 0
    if cogunluk > 1:
        s = cogunluk_suz(s, kara, cogunluk)
    return s


def cogunluk_suz(s, kara, n):
    """Pikseli n x n penceredeki en sık sınıfa çevirir (Karagulle vd. 2017'nin "bölge" fikrine yakın:
    tek tek piksel değil, çevresinin baskın yer şekli). Deniz sayılmaz."""
    en = np.full(s.shape, -1.0, np.float32); sec = s.copy()
    for k in range(1, 11):
        v = ndimage.uniform_filter((s == k).astype(np.float32), n)
        b = v > en
        en[b] = v[b]; sec[b] = k
    sec[~kara] = 0
    return sec


def dortlu(s):
    """Sınıf kodundan WTE dörtlüsü: 0 deniz, 1 ova, 2 masa, 3 tepe, 4 dağ."""
    lut = np.zeros(11, np.uint8)
    for k, d in DORTLU.items():
        lut[k] = {"ova": 1, "masa": 2, "tepe": 3, "dag": 4}[d]
    return lut[s]
