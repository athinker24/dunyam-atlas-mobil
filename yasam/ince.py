"""İnce ızgara: Yaşam katmanlarını harita dokusuyla aynı ~0,033° ızgarada üretmek için ortak girdiler.

2 Aralık, arayüz yenileme 5. aşama (sahibi: "Evet, dördü de"). Önce dört katman su modelinin
~0,088° ızgarasında hesaplanıp 2 kat büyütülüyordu (~0,044°); dağ, vadi ve nehir koridorları
~10 km'lik basamaklarla çiziliyordu. Burada:

- Izgara: data/atlas.json'daki doku ızgarası (bölge kutusu / doku boyutu), kara kutusuna kırpılmış.
  Uygulamadaki Köppen ve kar dokularıyla piksel piksel aynı yer.
- Yükseklik: doku.py'nin ince yüksekliği (tuvalin ara değeri + 16k Merak haritasının ayrıntısı);
  kıyı çizgisi tuvalin kara maskesinden (haritadaki kıyı).
- Sıcaklık: su modelinin aylık sıcaklığı deniz seviyesine indirilip (motorun lapse'i, buzul.LAPSE)
  ara değerlenir, ince yükseklikle yeniden kaldırılır: ağaç sınırı, dağ tundrası, vadi tabanı
  ince arazide çıkar. Köppen ince dokusuyla aynı yöntem (doku._ince_iklim).
- Yağış, nem oranı (AET/PE), gerçek buharlaşma, buzul: ara değer. Yağışın YERİ ince değildir.
- Nehirler: data/su.json'un çizgileri (0,01° hassas) ince ızgaraya işlenir (yasam.nehir_sinifi).

Komşuluk ölçen maskeler (eğim, alüvyon yoğunluğu, kapalı havza, volkan) kaba ızgarada sahibin
onayladığı eşiklerle hesaplanır ve yumuşak ara değerle büyütülür: eşikleri ince ızgarada yeniden
kalibre etmek payları kaydırırdı (CLAUDE.md §7.2: eğim çözünürlüğe duyarlı). Hücre sayısıyla
tanımlı uzaklıklar (taşkın ovası, sulak alan, nehir koridoru) F = kaba/ince adım oranıyla çarpılır.
"""
import json, os, sys
import numpy as np
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(BURASI)
for p in (KOK, os.path.join(KOK, "buzul"), os.path.join(KOK, "su")):
    if p not in sys.path:
        sys.path.insert(0, p)


class Izgara:
    """Kaba su modeli ızgarası (lat azalan, lon artan) üstünde kurulan ince ızgara."""

    def __init__(self, lat, lon, kara_kaba):
        A = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
        B, Wd, Hd = A["bounds"], A["doku"]["w"], A["doku"]["h"]
        dl, dn = abs(lat[1] - lat[0]), lon[1] - lon[0]
        ii, jj = np.where(kara_kaba)
        la1, la0 = lat[ii.min()] + dl / 2, lat[ii.max()] - dl / 2
        lo0, lo1 = lon[jj.min()] - dn / 2, lon[jj.max()] + dn / 2
        flat = B[3] - (np.arange(Hd) + 0.5) * (B[3] - B[1]) / Hd
        flon = B[0] + (np.arange(Wd) + 0.5) * (B[2] - B[0]) / Wd
        r = np.where((flat <= la1) & (flat >= la0))[0]; c = np.where((flon >= lo0) & (flon <= lo1))[0]
        self.lat, self.lon = flat[r[0]:r[-1] + 1], flon[c[0]:c[-1] + 1]
        self.dl, self.dn = (B[3] - B[1]) / Hd, (B[2] - B[0]) / Wd
        self.shape = (len(self.lat), len(self.lon))
        self.F = dl / self.dl                       # kaba hücre / ince hücre (~2,67)
        self.kesit = [float(self.lon[0] - self.dn / 2), float(self.lat[-1] - self.dl / 2),
                      float(self.lon[-1] + self.dn / 2), float(self.lat[0] + self.dl / 2)]
        ci = ((lat[0] - self.lat) / (lat[0] - lat[1])).astype(np.float32)
        cj = ((self.lon - lon[0]) / dn).astype(np.float32)
        self.CI, self.CJ = np.meshgrid(ci, cj, indexing="ij")
        self._kara_kaba = kara_kaba
        self._dolu = None

    def ara(self, a, doldur=True, order=1):
        """Kaba alanı ince ızgaraya (çift doğrusal). doldur: deniz/göl hücreleri önce en yakın
        karanın değerini alır, kıyıda deniz değeri karaya sızmasın."""
        a = np.asarray(a, np.float32)
        if doldur:
            if self._dolu is None:
                _, self._dolu = ndimage.distance_transform_edt(~self._kara_kaba, return_indices=True)
            a = a[tuple(self._dolu)]
        return ndimage.map_coordinates(a, [self.CI, self.CJ], order=order, mode="nearest")

    def maske(self, m):
        """Kaba maske ince ızgaraya, yumuşak sınırla (ara değer >= 0,5)."""
        return self.ara(np.asarray(m, np.float32), doldur=False) >= 0.5

    def arazi(self):
        """İnce yükseklik (m, deniz seviyesine göre) ve haritanın kara oranı (0-1)."""
        import uret, doku
        w = uret.dunya_yukle()
        can, kara, metre = doku._tuval(w)
        CH, CW = can.shape
        LAT, LON = np.meshgrid(self.lat, self.lon, indexing="ij")
        cy = (90.0 - LAT) / 180.0 * CH - 0.5
        cx = (LON + 180.0) / 360.0 * CW - 0.5
        m, ince16 = doku._ince_metre(w, metre, cy, cx)
        kara_hi = ndimage.map_coordinates(kara.astype(np.float32), [cy, cx], order=1, mode="nearest")
        print("ince ızgara %dx%d (F %.2f), 16k ayrıntısı %s" % (self.shape[1], self.shape[0], self.F, "var" if ince16 else "YOK"))
        return m.astype(np.float32), kara_hi.astype(np.float32)

    def wgt(self, kara):
        return np.cos(np.radians(self.lat))[:, None] * kara


def iklim(d, G, z_ince):
    """Su modelinin aylık iklimi (akim.hesapla) ince ızgarada: Tay, Pay (12, h, w), alfa, AET, buzul."""
    import buzul as BZ
    kara = d["z"] >= 0
    s = np.maximum(d["z"], 0)
    Tay = np.empty((12,) + G.shape, np.float32); Pay = np.empty((12,) + G.shape, np.float32)
    zi = np.maximum(z_ince, 0)
    for m in range(12):
        Tay[m] = G.ara(d["Tay"][m] + BZ.LAPSE * s) - BZ.LAPSE * zi
        Pay[m] = np.maximum(G.ara(d["Pay"][m]), 0)
    alfa = np.where(d["PE"] > 1, d["AET"] / np.maximum(d["PE"], 1), 1.0)
    return dict(Tay=Tay, Pay=Pay, alfa=np.clip(G.ara(np.clip(alfa, 0, 1)), 0, 1), AET=np.maximum(G.ara(d["AET"]), 0),
                buzul=G.maske(d["buzul"] & kara))


def yumusak_argmax(k, sigma=0.7):
    """Sınıf haritasında tek piksellik tuz-biberi siler, sınırları yuvarlar (yeni sınıf uydurmaz)."""
    en = None; secim = np.zeros(k.shape, np.uint8)
    for c in np.unique(k):
        if c == 0:
            continue
        g = ndimage.gaussian_filter((k == c).astype(np.float32), sigma)
        if en is None:
            en = g; secim[:] = c
        else:
            b = g > en; en[b] = g[b]; secim[b] = c
    secim[k == 0] = 0
    return secim


def nehirler(G, esikler=(50.0,)):
    """data/su.json çizgileri ince ızgarada: her hücreye geçen en büyük debinin sınıfı
    (0 = nehir yok, 1 = esikler[0] üstü, 2 = esikler[1] üstü ...). Çizgi 0,01° hassas."""
    j = json.load(open(os.path.join(KOK, "data", "su.json"), encoding="utf-8"))
    sinif = np.zeros(G.shape, np.uint8)
    lat0, lon0 = G.lat[0], G.lon[0]
    for n in j["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), axis=0) / 100.0
        Q = 10 ** (np.asarray(n["q"], float) / 10.0)
        for i in range(len(xy) - 1):
            qa = max(Q[i], Q[min(i + 1, len(Q) - 1)])
            c = int(np.searchsorted(esikler, qa, side="right"))
            if c == 0:
                continue
            (x0, y0), (x1, y1) = xy[i], xy[i + 1]
            adim = max(2, int(np.hypot(x1 - x0, y1 - y0) / (0.4 * G.dn)) + 1)
            t = np.linspace(0, 1, adim)
            r = np.round((lat0 - (y0 + t * (y1 - y0))) / G.dl).astype(int)
            k = np.round(((x0 + t * (x1 - x0)) - lon0) / G.dn).astype(int)
            ok = (r >= 0) & (r < G.shape[0]) & (k >= 0) & (k < G.shape[1])
            sinif[r[ok], k[ok]] = np.maximum(sinif[r[ok], k[ok]], c)
    return sinif


def ince_oku():
    """bitki/bitki.py'nin yazdığı ince girdiler (bitki/_bitki_ince.npz) ve aynı ızgara."""
    return dict(np.load(os.path.join(KOK, "bitki", "_bitki_ince.npz")))
