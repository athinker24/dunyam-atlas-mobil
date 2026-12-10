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

DOLGU_SIGMA = 1.5      # kaba hücre; deniz ve göl hücrelerinin kıyı dolgusu (ara, doldur)

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
for p in (_Y.U("iklim"), _Y.U("buzul"), _Y.U("su")):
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
                self._K = ndimage.gaussian_filter(self._kara_kaba.astype(np.float32), DOLGU_SIGMA)
            # deniz ve göl hücreleri çevredeki karanın yumuşak ortalamasıyla (normalleştirilmiş evrişim); kıyıdan uzakta en
            # yakın kara. 10 Aralık: yalnız en yakın kara değeri, büyütülünce eski göl hücrelerinin yerinde blok hâlinde başka
            # bir değer bırakıyordu (göl kıyısında dikdörtgen biyom ve görünüm lekeleri; sahibi: "Hala bariz sapmalar var")
            en = a[tuple(self._dolu)]
            ort = ndimage.gaussian_filter(np.where(self._kara_kaba, a, 0).astype(np.float32), DOLGU_SIGMA) / np.maximum(self._K, 1e-6)
            a = np.where(self._kara_kaba, a, np.where(self._K > 0.05, ort, en))
        return ndimage.map_coordinates(a, [self.CI, self.CJ], order=order, mode="nearest")

    def maske(self, m):
        """Kaba maske ince ızgaraya, yumuşak sınırla (ara değer >= 0,5)."""
        return self.ara(np.asarray(m, np.float32), doldur=False) >= 0.5

    def goller(self):
        """Göl maskesi uygulamanın çizdiği göl çokgenlerinden (data/su.json, 0,01° hassas). 10 Aralık: önceden kaba
        göl maskesi büyütülüyordu (maske); basamaklı kenarı çokgenden taşınca yaşam katmanlarında boş kalan şerit
        haritada göl kıyısında zemin rengiyle görünüyordu (sahibi: "Göllerin asıl şekli ile uygulamadaki şekli bazen
        eşleşmiyor"). Su zinciri bu dosyayı yazmamışsa hata verir (sessiz yedek yok)."""
        from PIL import Image, ImageDraw
        su = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
        H, W = len(self.lat), len(self.lon)
        la0, dla = self.lat[0], self.lat[1] - self.lat[0]; lo0, dlo = self.lon[0], self.lon[1] - self.lon[0]
        im = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(im)
        for g in su["goller"]:
            for c in g["c"]:
                X = np.cumsum(c[0::2]) / 100.0; Y = np.cumsum(c[1::2]) / 100.0
                # piksel merkezi PIL'de i + 0,5
                dr.polygon([((x - lo0) / dlo + 0.5, (y - la0) / dla + 0.5) for x, y in zip(X, Y)], fill=1)
        return np.array(im)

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


def _ince_yagis_carpani(G, z_ince, iklim_npz):
    """doku.py'deki ince yağışın hücre içi çarpanı (rüzgâr yönüne göre yamaç ve yükseklik; hücre ortalaması 1),
    aylık (12, h, w). Rüzgâr motorun koşusundan (iklim npz'sinde U, V); yoksa None (eski npz)."""
    import doku
    k = np.load(iklim_npz)
    if "U" not in k.files:
        print("UYARI: %s rüzgâr taşımıyor (eski önbellek): yaşam katmanları ince yağışsız" % os.path.basename(iklim_npz))
        return None
    lat, lon = k["lat"], k["lon"]
    ci = ((lat[0] - G.lat) / (lat[0] - lat[1])).astype(np.float32); cj = ((G.lon - lon[0]) / (lon[1] - lon[0])).astype(np.float32)
    CI, CJ = np.meshgrid(ci, cj, indexing="ij")
    olcek = max(1, int(round(abs(lat[1] - lat[0]) / G.dl)))              # motor hücresi / ince piksel (doku.py ile aynı)
    pxkm = G.dl * 111.2
    f = np.empty((12,) + G.shape, np.float32)
    for m in range(12):
        u = ndimage.map_coordinates(k["U"][m].astype(np.float32), [CI, CJ], order=1, mode="nearest")
        v = ndimage.map_coordinates(k["V"][m].astype(np.float32), [CI, CJ], order=1, mode="nearest")
        f[m] = doku._yagis_carpan(z_ince, u, v, olcek, pxkm)
    return f


def su_dengesi(Tay, Pay, lat, w):
    """uretim/su/akim.py hesapla'daki kova, ince ızgarada (piksel başına): Oudin PE, 150 mm toprak, kar -2..+4 °C,
    erime 75 mm/°C/ay, dört yıl dönülür. Dönüş: PEay (12, h, w), AET, buzul (yıl boyu biriken kar)."""
    import akim
    from motor import temperature
    gunler, ay_gun = akim.ay_gunleri(w)
    Re = (temperature.daily_insolation(lat, gunler, w) * 0.0864).astype(np.float32)          # (12, nlat)
    PE = np.where(Tay > -5, Re[:, :, None] / 2.45 * (Tay + 5) / 100, 0.0).astype(np.float32) * np.float32(ay_gun)
    sh = Tay.shape[1:]
    kar = np.zeros(sh, np.float32); top = np.full(sh, akim.TOPRAK, np.float32); AET = np.zeros(sh, np.float32)
    for tur in range(4):
        if tur == 3:
            AET[:] = 0; kar0 = kar.copy()
        for m in range(12):
            fr = np.clip((akim.KAR_UST - Tay[m]) / (akim.KAR_UST - akim.KAR_ALT), 0, 1)
            kar += Pay[m] * fr
            er = np.minimum(kar, akim.ERIME * np.maximum(Tay[m], 0)); kar -= er
            su = Pay[m] * (1 - fr) + er
            fazla = su - PE[m]
            et = np.where(fazla >= 0, PE[m], su + top * (1 - np.exp(fazla / akim.TOPRAK)))
            top = np.minimum(np.where(fazla >= 0, top + fazla, top * np.exp(fazla / akim.TOPRAK)), akim.TOPRAK)
            if tur == 3:
                AET += et
    return PE, AET, (kar - kar0) > 0


def iklim(d, G, z_ince, su=True):
    """Su modelinin aylık iklimi (akim.hesapla) ince ızgarada: Tay, Pay (12, h, w), alfa, AET, PEay, buzul.

    8 Aralık'tan beri (sahibi: "İnce yağışı yaşam katmanlarına ver, düzelt"): yağış Yağış ve Köppen katmanlarıyla
    aynı ince yağış (doku.py _yagis_carpan: hücre içinde rüzgâr yönüne göre yamaç ve yükseklik), su dengesi (gerçek
    buharlaşma, nem oranı, kalıcı kar) her pikselde ince sıcaklık ve ince yağışla yeniden. Önce yağış ve nem oranı
    su modelinin ~10 km'lik ızgarasından ara değerdi: ıslak ve kuru yamaç bitki örtüsünde ayrılmıyordu.
    su=False: yalnız Tay, Pay (tarım kendi dekad su dengesini kurar)."""
    import buzul as BZ
    s = np.maximum(d["z"], 0)
    Tay = np.empty((12,) + G.shape, np.float32); Pay = np.empty((12,) + G.shape, np.float32)
    zi = np.maximum(z_ince, 0)
    f = _ince_yagis_carpani(G, z_ince, os.path.join(_Y.U("buzul"), "_iklim_bugun025.npz"))
    for m in range(12):
        Tay[m] = G.ara(d["Tay"][m] + BZ.LAPSE * s) - BZ.LAPSE * zi
        Pay[m] = np.maximum(G.ara(d["Pay"][m]), 0)
        if f is not None:
            Pay[m] *= f[m]
    if not su:
        return dict(Tay=Tay, Pay=Pay)
    import uret
    PE, AET, buz = su_dengesi(Tay, Pay, G.lat, uret.dunya_yukle())
    PEy = PE.sum(0)
    alfa = np.clip(np.where(PEy > 1, AET / np.maximum(PEy, 1), 1.0), 0, 1).astype(np.float32)
    return dict(Tay=Tay, Pay=Pay, alfa=alfa, AET=AET, PEay=PE, buzul=buz)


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


GOL_KENAR_PX = 3   # ince piksel; çizim görsellerinde göl içine taşan kara şeridi
_GOL = {}


def gol_kenari(a, gol=None, n=GOL_KENAR_PX):
    """Yalnız çizim görselleri (data/<katman>.png) için: göl piksellerinin kıyıdan n piksellik şeridi en yakın kara
    sınıfını alır. 10 Aralık (sahibi: "Hala bariz sapmalar var"): uygulama kıyıda kara oranını bir doku pikseli (~3,7 km)
    boyunca yumuşak saydamlaştırıyor; göl çokgeninin dışında kalan bu geçişte alttaki yükseklik rengi kahverengi bir kenar
    gibi görünüyordu. Şerit göl çokgeninin altında kalır; veri görselleri (kart) değişmez, göl orada yine boştur."""
    if gol is None:
        if "g" not in _GOL:
            _GOL["g"] = ince_oku()["gol"]
        gol = _GOL["g"]
    a = np.array(a)
    assert gol.shape == a.shape, "göl maskesi ile görsel aynı ızgarada değil"
    bos = a == 0
    d, idx = ndimage.distance_transform_edt(bos, return_indices=True)
    m = gol & bos & (d <= n)
    a[m] = a[tuple(idx)][m]
    return a


def ince_oku():
    """uretim/bitki/bitki.py'nin yazdığı ince girdiler (uretim/bitki/_bitki_ince.npz) ve aynı ızgara."""
    return dict(np.load(os.path.join(_Y.U("bitki"), "_bitki_ince.npz")))
