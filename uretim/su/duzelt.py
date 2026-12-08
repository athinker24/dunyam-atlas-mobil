"""Hidrolojik arazi: fırça izlerini silip suyun göreceği yüzeyi kurar.

Sahibin çizimi 10-30 km ölçeğinde fırça darbeleri taşıyor: dik yamaçlarda
paralel oluklar, ovalarda sığ lekeler. Su bunları izleyince nehirler cetvelle
çizilmiş paralel çizgiler, göller binlerce minik leke oluyordu. Burada:

1. Kara yüksekliği Gauss ile yumuşatılır (sigma 2 hücre ≈ 15-20 km):
   büyük vadiler, havzalar ve eşikler kalır, fırça ölçeği gider. Kıyı
   çizgisi değişmez (kara/deniz maskesi özgün arazinin).
2. Küçük, belirlenimci bir fraktal gürültü eklenir (en çok ±25 m, yamaçta
   eğimle artar): düz yamaçta D8'in paralel ışınları birbirine kavuşup
   ağaç biçimli kollar oluşturur. Tohum sabit, sonuç her koşuda aynı.
3. Buzul gölleri: buzul çağı doruğunda büyük vadi buzullarının dilinin
   arkasında oluk derinleşmesi (overdeepening) oyulur, dilde moren seti
   yükseltilir (uretim/buzul/izler.json'daki büyük ve orta adaylar). Garda 346 m,
   Como 410 m derinliğinde; burada taban dilden 250 m aşağıda, oluk boyunca
   buzul akısını geri izleyerek 4-7 hücre (40-70 km).
"""
import json, os, sys
import numpy as np
from scipy import ndimage
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
sys.path.insert(0, os.path.join(_Y.U("buzul")))

SIGMA = 2.0
GURULTU_M = 25.0
TOHUM = 1492
OYUK_M, MOREN_M = 250.0, 40.0


def gurultu(shape, tohum=TOHUM):
    rng = np.random.default_rng(tohum)
    out = np.zeros(shape)
    for oktav, genlik in ((24, 1.0), (12, 0.5), (6, 0.25), (3, 0.125)):
        k = rng.standard_normal((shape[0] // oktav + 2, shape[1] // oktav + 2))
        out += genlik * ndimage.zoom(k, oktav, order=3)[:shape[0], :shape[1]]
    return out / np.abs(out).max()


def yumusat(z):
    kara = z >= 0
    # denizi kıyıdaki kara yüksekliğiyle doldurup yumuşat: kıyı dibe çekilmesin
    idx = ndimage.distance_transform_edt(~kara, return_distances=False, return_indices=True)
    dolgu = z[tuple(idx)]
    ys = ndimage.gaussian_filter(np.where(kara, z, dolgu), SIGMA)
    egim = np.hypot(*np.gradient(ys)) / 100.0            # ~ m/m, hücre ~10 km
    g = gurultu(z.shape) * GURULTU_M * (0.4 + np.clip(egim * 20, 0, 1.6))
    zr = np.where(kara, np.maximum(ys + g, 0.5), z)
    return zr


def buzul_golleri(zr, lat, lon):
    """Moren seti gölü adaylarını oyar. Döner: oyulmuş arazi, göl kimlikleri."""
    import izler
    oz = json.load(open(os.path.join(_Y.U("buzul"), "izler.json"), encoding="utf-8"))
    L = izler.kos("6e22", izler.DENIZ_DUSUS)
    ii, jj, Q, ortu = L["ii"], L["jj"], L["Q"], L["ortu"]
    ny, nx = zr.shape
    # akış geri izleme: her hücreye akan komşular içinde en büyük akılı
    gelen_en = np.full(ny * nx, -1, dtype=np.int64); gelen_q = np.zeros(ny * nx)
    hedef = (ii * nx + jj).ravel(); qf = Q.ravel(); of = ortu.ravel()
    for c in np.where(of)[0]:
        h = hedef[c]
        if h != c and qf[c] > gelen_q[h]:
            gelen_q[h] = qf[c]; gelen_en[h] = c
    z2 = zr.copy().ravel(); kim = np.zeros(ny * nx, dtype=np.int32)
    for g in oz["goller"]:
        if g["boy"] == "küçük":
            continue
        la, lo = g["enlem_boylam"]
        i = int(np.argmin(np.abs(lat - la))); j = int(np.argmin(np.abs(lon - lo)))
        c = i * nx + j
        dil_z = z2[c]
        uz = 7 if g["boy"] == "büyük" else 4
        yol = []
        k = gelen_en[c]
        while k >= 0 and len(yol) < uz:
            yol.append(k); k = gelen_en[k]
        if len(yol) < 2:
            continue
        for s, k in enumerate(yol):
            # oluk tabanı: dile yakın en derin, yukarı doğru sığlaşır
            d = OYUK_M * (1 - s / (len(yol) + 1)) ** 0.5
            z2[k] = min(z2[k], dil_z - d)
            kim[k] = g["no"]
        z2[c] = max(z2[c], dil_z + MOREN_M)
    return z2.reshape(ny, nx), kim.reshape(ny, nx)


# --- Sahibin istediği nehirler (kurgu; 27 Eylül) ------------------------------
# "Bozkırda platoya büyük bir kol istiyorum, o kadar dağ var oralarda": plato
# doğusundan (9'un batı eteği) batıya plato boyunca, sonra güneybatıya 1'in
# güney ucu ile Duvar'ın batı ucu arasındaki sırtı keserek iç denize.
# Nokta dizisi sahibin haritaya çizdiği hattan (enlem, boylam); yol bu
# koridorun içinde en alçak geçitten geçer. Sırtta açılan boğaz: nehir
# sırt yükselmeden önce de oradaydı ve yükselirken yatağını kazdı (öncül
# nehir: İndus, Arun, Kolorado gibi). Buzul erimesinde taşan plato suyu da
# boğazı derinleştirdi.
KURGU_NEHIRLER = {
    "plato_kolu": [(54.45, 17.45), (52.69, 12.61), (52.25, 7.25), (52.78, 1.1),
                   (51.46, -2.5), (49.18, -5.14), (46.10, -7.16), (43.37, -8.04), (40.74, -8.31)],
}
KORIDOR_HUCRE = 10       # çizilen hattan en çok ~100 km sapabilir
# Platoda yatak bu seviyenin altına inmez: plato çanağının dibindeki tuz
# gölü (seviye ~788 m) nehre boşalmasın (sahibi: "ikisi birlikte").
PLATO_TABAN_M = 795.0     # tatlı gölün (792 m) hemen üstü: göl yukarıdaki yatağa geri taşmasın
BOGAZ_ESIK_M = 1200.0    # yol boyunca özgün arazi bunu ilk aşınca boğaz başlar
# Tatlı göl (sahibi: 10.000 km²): boğaz ağzının önünde, nehrin üstünde.
# Plato kenarında bir çöküntü havzası; boğaz ağzında sert kaya eşiği onu
# tutar. Göl dolar, taşar, boğaza akar (Baykal -> Angara gibi). Seviye
# plato tabanının hemen altında, en derin yeri eşiğin 250 m altında
# (eşik aşınması kuralı 200 m'den sığ çukuru boşaltırdı).
TATLI_GOL = dict(nehir="plato_kolu", alan_km2=10000.0, seviye_m=792.0, derinlik_m=250.0,
                 bogazdan_uzak_hucre=4, boy_hucre=9)
# Yedek (14 Kasım, alçak arazi denemesi): yol boyunca özgün arazi BOGAZ_ESIK_M'yi hiç
# aşmıyorsa boğaz yolun en yüksek noktasında (sırt) başlar ve plato tabanı kısıtı
# uygulanmaz; bkz. kurgu_nehirler, tatli_gol. Eski arazide eşik aşıldığı için etkisiz.
SIRT = {}


def bogaz_baslangici(yol, z):
    """Boğazın başladığı yol indeksi: kaynağın kendisi dağdaysa (eşiğin üstünde)
    o ilk yüksek kesim atlanır; ondan sonra eşiğin ilk aşıldığı yer. Yoksa None.
    Kaynak eşiğin altındaysa eski kuralla ("ilk aşılan yer") birebir aynı."""
    k = 0
    while k < len(yol) and z[yol[k]] > BOGAZ_ESIK_M:
        k += 1
    return next((i for i in range(k, len(yol)) if z[yol[i]] > BOGAZ_ESIK_M), None)


def _en_alcak_yol(z, a, b, maske):
    """a'dan b'ye, maske içinde; maliyet = mesafe × (1 + aşılan yükseklik/200 m)."""
    import heapq
    ny, nx = z.shape
    en = {a: 0.0}; geri = {}; h = [(0.0, a)]
    taban = min(z[a], z[b])
    while h:
        d, c = heapq.heappop(h)
        if c == b:
            break
        if d > en.get(c, np.inf):
            continue
        i, j = c
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di == dj == 0:
                    continue
                n = (i + di, j + dj)
                if not (0 <= n[0] < ny and 0 <= n[1] < nx) or not maske[n]:
                    continue
                m = np.hypot(di, dj) * (1 + max(z[n] - taban, 0) / 200.0)
                if d + m < en.get(n, np.inf):
                    en[n] = d + m; geri[n] = c; heapq.heappush(h, (d + m, n))
    yol = [b]
    while yol[-1] != a:
        yol.append(geri[yol[-1]])
    return yol[::-1]


def kurgu_nehirler(zr, z, lat, lon):
    """Sahibin nehirlerini yatağa oyar: yol boyunca yükseklik denize doğru
    hiç artmaz (gerekirse boğaz açılır), yatak iki yanından 10 m alçak."""
    ny, nx = zr.shape
    z2 = zr.copy(); yatak = np.zeros(zr.shape, bool); yollar = {}
    for ad, noktalar in KURGU_NEHIRLER.items():
        hc = [(int(np.argmin(np.abs(lat - la))), int(np.argmin(np.abs(lon - lo)))) for la, lo in noktalar]
        yol = []
        for a, b in zip(hc[:-1], hc[1:]):
            # koridor: iki nokta arasındaki doğruya uzaklık
            ii, jj = np.indices(zr.shape)
            d = np.array(b) - np.array(a); L = max(np.hypot(*d), 1)
            t = np.clip(((ii - a[0]) * d[0] + (jj - a[1]) * d[1]) / L**2, 0, 1)
            uz = np.hypot(ii - (a[0] + t * d[0]), jj - (a[1] + t * d[1]))
            maske = uz <= KORIDOR_HUCRE
            parca = _en_alcak_yol(z2, a, b, maske)
            yol += parca if not yol else parca[1:]
        seviye = np.inf; bogaz = False
        kara_yol = [n for n in yol if z[n] >= 0]
        i_bogaz = bogaz_baslangici(kara_yol, z)
        esikli = i_bogaz is not None
        if not esikli:
            SIRT[ad] = int(np.argmax([z[n] for n in kara_yol]))
            print("UYARI: %s yolunda arazi %d m'yi asmiyor; bogaz sirtta (%d m) baslar, plato tabani kisiti yok"
                  % (ad, BOGAZ_ESIK_M, max(z[n] for n in kara_yol)))
        for k_, n in enumerate(yol):
            if z[n] < 0:
                break
            bogaz = bogaz or k_ >= (i_bogaz if esikli else SIRT[ad])
            seviye = min(seviye - 0.5, z2[n] - 10.0)
            if PLATO_TABAN_M is not None and esikli and not bogaz and seviye < PLATO_TABAN_M:
                seviye = max(seviye, min(PLATO_TABAN_M, z2[n]))
            z2[n] = min(z2[n], seviye); yatak[n] = True
        yollar[ad] = [n for n in yol if z[n] >= 0]
        # vadi: yatağın yanları yatağa doğru eğimli olsun
        for n in yol:
            if not yatak[n]:
                continue
            i, j = n
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    a_, b_ = i + di, j + dj
                    if 0 <= a_ < ny and 0 <= b_ < nx and not yatak[a_, b_] and z[a_, b_] >= 0:
                        z2[a_, b_] = min(z2[a_, b_], z2[n] + 150.0)
    return z2, yatak, yollar


def tatli_gol(z2, z, yol, lat, lon):
    """Boğaz ağzının önünde, nehir yolunun iki yanına yayılan göl havzası.

    Göl maskesi: yolun boğazdan 'bogazdan_uzak_hucre' ile 'boy_hucre' kadar
    yukarısındaki parçasına uzaklığı r'den az olan hücreler (+ belirlenimci
    gürültülü kıyı). r, alan hedefe oturana kadar ayarlanır. İç: seviye −
    derinlik × (kıyıdan uzaklık oranı)^0.5; çevre halkası seviyenin üstünde;
    çıkış (eşik) boğaz yönündeki yol hücresi, tam seviyede.
    """
    g = TATLI_GOL
    ny, nx = z.shape
    i0 = bogaz_baslangici(yol, z)
    if i0 is None:                                   # alçak arazi: boğaz sırtta (SIRT)
        i0 = max(SIRT.get(g["nehir"], len(yol) - 1), g["bogazdan_uzak_hucre"] + 1)
    esik = yol[i0 - g["bogazdan_uzak_hucre"]]
    if z2[esik] < g["seviye_m"] - 50:
        # arazi göl seviyesinin altında: göl çıkış eşiğindeki yatak seviyesine oturur
        g = dict(g, seviye_m=float(z2[esik]))
        print("UYARI: tatli gol seviyesi %.0f m (yatak esigi), tasarim 792 m" % g["seviye_m"])
    eksen = yol[max(0, i0 - g["bogazdan_uzak_hucre"] - g["boy_hucre"]):i0 - g["bogazdan_uzak_hucre"]]
    dyk = 6371 * np.radians(abs(lat[1] - lat[0]))
    dxk = (6371 * np.radians(lon[1] - lon[0]) * np.cos(np.radians(lat)))[:, None] * np.ones((1, nx))
    alan = dxk * dyk
    ii, jj = np.indices(z.shape)
    uz = np.full(z.shape, np.inf)
    for (a, b) in eksen:
        uz = np.minimum(uz, np.hypot((ii - a) * dyk, (jj - b) * dxk))
    uz = uz + gurultu(z.shape, TOHUM + 7) * 18.0
    r_lo, r_hi = 5.0, 200.0
    for _ in range(40):
        r = (r_lo + r_hi) / 2
        m = (uz <= r) & (z >= 0)
        if alan[m].sum() > g["alan_km2"]:
            r_hi = r
        else:
            r_lo = r
    from scipy import ndimage as nd
    m = nd.binary_fill_holes((uz <= r) & (z >= 0))
    lab, n = nd.label(m)
    if not eksen or lab[esik] == 0:
        # göl ekseni boş (boğaz yolun başında): göl kurulamaz. Önce etiket 0 (maske
        # dışı) seçiliyor, bütün gezegen göl sayılıyordu (ikinci deneme, 14 Kasım).
        print("UYARI: tatli gol kurulamadi (bogaz yolun basinda, eksen bos)")
        return z2, np.zeros(z.shape, bool), 0.0
    m = lab == lab[esik]
    oran = np.clip((r - uz) / r, 0, 1)
    z3 = z2.copy()
    z3[m] = g["seviye_m"] - g["derinlik_m"] * oran[m] ** 0.5 - 5.0
    halka = nd.binary_dilation(m, np.ones((3, 3))) & ~m
    z3[halka] = np.maximum(z3[halka], g["seviye_m"] + 20.0)
    # çıkış: eşikten boğaza giden ilk yol hücresi tam seviyede, sonrası
    # denize kadar hiç yükselmez (platoda yatak tabanı 800 m'ydi; gölün
    # altında kalınca çıkışı tıkıyordu)
    k = yol.index(esik)
    sev = g["seviye_m"]; cikti = False
    for n in yol[k:]:
        if m[n] and not cikti:
            continue
        cikti = True
        sev = min(sev - 0.5, z3[n]) if sev != g["seviye_m"] else g["seviye_m"]
        z3[n] = min(z3[n], sev)
    # giriş: yukarıdan gelen yatak halkayı delsin
    for n in yol[:k]:
        if halka[n]:
            z3[n] = min(z2[n], g["seviye_m"] + 5.0)
    return z3, m, float(alan[m].sum())


# Tuz gölü (sahibi, 27 Eylül: "1 olsun, küçük tuz gölü"): kuzeydeki
# dağlardan (2) inen ve plato koluna katılan kolun aşağı ucunda kapalı bir
# çöküntü. Kol yılda ~4 km³ getirir; göl, buharlaşması bunu karşılayacak
# büyüklükte dengelenir (~5.800 km², Büyük Tuz Gölü türü) ve taşmaz. Kolun
# gölden sonraki kısmı kurur; plato koluna katılmaz. Havza bu dengeden
# büyük oyulur (tam dolu alanı ~9.000 km²): göl seviyesini su belirler.
TUZ_GOLU = dict(merkez=(53.31, 14.5), havza_km2=9000.0, derinlik_m=250.0, yataktan_uzak_hucre=3)


def tuz_golu(z2, z, yatak, lat, lon):
    g = TUZ_GOLU
    from scipy import ndimage as nd
    ny, nx = z.shape
    i0 = int(np.argmin(np.abs(lat - g["merkez"][0]))); j0 = int(np.argmin(np.abs(lon - g["merkez"][1])))
    dyk = 6371 * np.radians(abs(lat[1] - lat[0]))
    dxk = (6371 * np.radians(lon[1] - lon[0]) * np.cos(np.radians(lat)))[:, None] * np.ones((1, nx))
    ii, jj = np.indices(z.shape)
    uz = np.hypot((ii - i0) * dyk, (jj - j0) * dxk) + gurultu(z.shape, TOHUM + 11) * 15.0
    yasak = nd.binary_dilation(yatak, np.ones((3, 3)), iterations=g["yataktan_uzak_hucre"])
    lo, hi = 5.0, 300.0
    for _ in range(40):
        r = (lo + hi) / 2
        m = (uz <= r) & (z >= 0) & ~yasak
        if (dxk * dyk)[m].sum() > g["havza_km2"]:
            hi = r
        else:
            lo = r
    m = nd.binary_fill_holes((uz <= r) & (z >= 0)) & ~yasak
    lab, _ = nd.label(m); m = lab == lab[i0, j0]
    halka = nd.binary_dilation(m, np.ones((3, 3))) & ~m
    kenar = float(z2[halka].min())
    oran = np.clip((r - uz) / r, 0, 1)
    z3 = z2.copy()
    z3[m] = np.minimum(z2[m], kenar - 5.0 - g["derinlik_m"] * oran[m] ** 0.5)
    return z3, m
