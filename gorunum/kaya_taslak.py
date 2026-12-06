"""Kaya illeri TASLAĞI (6 Aralık): tektonik hikâyedeki yer ve olaylar, etiketli haritadaki
konumlarla. Uygulamaya girmez; sahibine göstermek ve sınırları tartışmak için.

Yöntem: her il ya bir KUŞAK (sıradağ boyunca çizgi; çizgiye yakın ya da biraz uzak ama
yüksek yerler) ya da bir ALAN (bir ya da birkaç tohum nokta). Önce kuşaklar kendi
bantlarını alır, kalan kara en yakın ile gider; her il yalnız kendi levhasında
(tektonik/levha_kimlik.png). Konumlar etiketli haritanın 2000 piksel genişlikteki
görüntüsünden okundu: boylam = (x - 1017) / 22.8, enlem = (1367 - y) / 22.8
(hikâye tablosundaki ad konumlarıyla denetlendi: Boz Kalkan, Köz Masifleri, Ulu, Mor), artı k5 kaydırması.

Çıktı: gorunum/kaya_taslak.png
"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R_KM = 6371.0


K5 = 57 * 180 / 2048      # etiketli harita ve hikâye tablosu k5 kaydırmasından önceki çerçevede (kara 60°K..7°G);
                          # atlas tuvali 57 satır (~5,0°) kuzeyde (DURUM.md, "Ana arazi 5")


def P(x, y):
    return ((1367 - y) / 22.8 + K5, (x - 1017) / 22.8)   # (atlas enlemi, boylam)


# kaya grupları (GLiM sınıflarına yakın)
GRUP = {
    "kalkan":   ("Granit ve gnays (kalkan, 2,5 milyar yıldan yaşlı)", (233, 160, 178)),
    "kok":      ("Metamorfik ve granit (aşınmış eski dağ kökü)", (190, 100, 140)),
    "granit":   ("Granit masifi", (224, 80, 80)),
    "eskikiv":  ("Eski kıvrım kuşağı (şist, kuvarsit, kireçtaşı)", (150, 120, 190)),
    "kivrim":   ("Genç kıvrım kuşağı (kıvrımlı tortul, metamorfik)", (120, 160, 215)),
    "karbonat": ("Kıvrımlı kireçtaşı (Zagros gibi)", (90, 200, 220)),
    "ortu":     ("Yatay tortul örtü (kumtaşı, şeyl, kireçtaşı)", (215, 195, 130)),
    "molas":    ("Ön havza ve çöküntü tortulu (kumtaşı, çakıltaşı)", (240, 220, 100)),
    "tuz":      ("Kızıl kumtaşı ve tuz", (215, 120, 80)),
    "bazalt":   ("Bazalt basamakları (taşkın bazaltı)", (110, 80, 120)),
    "yay":      ("Volkan yayı (andezit, kül)", (235, 140, 50)),
    "yarik":    ("Yarık (bazalt ve karasal tortul)", (150, 70, 60)),
}

# (ad, tür, noktalar [çizgiler ya da tohumlar], grup, levhalar, kuşak: (çekirdek km, en geniş km, eşik m), hikâye)
ILLER = [
    # ---- 1 (kuzeybatı)
    ("Ulu Dağlar", "kusak", [[(190, 120), (150, 250), (130, 400), (110, 550)]], "kok", [1], (70, 150, 600),
     "1100 MYÖ çarpışma kuşağı, 1080 MYÖ Ulu granitleri doruklarda"),
    ("Ak Kalkan", "alan", [(310, 250), (450, 190), (560, 140), (300, 130)], "kalkan", [1], None,
     "3400 MYÖ granit ve gnays çekirdeği; kıtanın en yaşlı kayaları"),
    ("Ak güney platformu", "alan", [(380, 470), (520, 420), (300, 560)], "ortu", [1], None,
     "1850 MYÖ eklenen yay kabuğunun üstünde 900 MYÖ düzlükleri ve 640 MYÖ sonrası sığ deniz tortulları"),
    ("Orta yay kökü (1'in güney kenarı)", "alan", [(330, 680), (480, 660), (560, 600)], "kok", [1], None,
     "380 MYÖ volkan yayı; 380 milyon yılda volkanlar aşındı, kökündeki granit ve yeşil taşlar kaldı"),
    ("Ata kenarı tortulları", "kusak", [[(715, 90), (735, 250), (745, 400), (760, 500)]], "ortu", [1], (260, 260, 0),
     "600 MYÖ Ata Okyanusu'nun iki edilgen kenarı: kireçtaşı ve kumtaşı; doğuda 1750 MYÖ Kaynak granit sokulumları"),
    ("Mavi Dağlar", "kusak", [[(715, 90), (735, 250), (745, 400), (760, 500)]], "kok", [1], (60, 120, 500),
     "430 MYÖ 1 ile 2'nin dikişi, 420 MYÖ Mavi granitleri, batı yamacında 490 MYÖ Ata ofiyoliti"),
    # ---- 2 (kuzey)
    ("Kaynak Sırası", "kusak", [[(870, 525), (920, 420), (990, 330), (1060, 220)]], "kok", [1], (50, 110, 1500),
     "2000 MYÖ Kaynak dikişi; 1750 MYÖ granit sokulumları; 30 MYÖ yeniden sıkışma; 12 MYÖ Kaynak eşiği"),
    ("Çanak Sıraları", "kusak", [[(1060, 215), (1250, 140), (1430, 70)], [(1100, 240), (1300, 215), (1450, 230)]], "kok", [1],
     (50, 110, 1500), "Kır Çekirdeği'nin kenarındaki eski dikişler; 30 MYÖ yükselir"),
    ("Uzak Sıra", "kusak", [[(1450, 230), (1600, 300), (1720, 390), (1790, 410)]], "kok", [1], (70, 140, 1500),
     "28 MYÖ eski dikişler boyunca yeniden yükselme"),
    ("Tuzak Çanağı", "alan", [(1250, 380), (1450, 400), (1150, 320), (1600, 420)], "bazalt", [1], None,
     "252 MYÖ Kuzey Tuzakları: Kır Çekirdeği'nin üstünde basamaklı bazalt yaylası"),
    ("Kum Havzası", "alan", [(1520, 165), (1380, 175)], "molas", [1], None,
     "28 MYÖ Uzak Sıra ile Çanak Sıraları arasında çöküntü havzası"),
    ("Boz Kalkan", "alan", [(1470, 55), (1650, 120), (1850, 230), (1880, 380), (1950, 150), (950, 100), (1150, 90), (870, 60)], "kalkan", [1], None,
     "3100 MYÖ, 2'nin doğu yarısının çekirdeği; en geniş kalkan"),
    ("Şerit Yaylası", "alan", [(1250, 500), (1450, 505), (1650, 520), (1850, 450)], "tuz", [1], None,
     "210 MYÖ İnce Şerit eklenir; 205 MYÖ kapalı havzalarda kalın tuz; 240 ve 170 MYÖ yay volkanları"),
    ("Mor Sıradağları", "kusak", [[(1120, 585), (1300, 565), (1450, 590), (1600, 640), (1750, 590), (1850, 525), (1930, 500)]],
     "kivrim", [1, 2], (70, 150, 1800),
     "50 MYÖ'den beri 3 ile 2'nin çarpışması; 155 MYÖ kireçtaşı platformları, güney yamaçta 70 MYÖ ofiyolitler"),
    # ---- 3 (doğu dil)
    ("Mor Ön Ovası", "alan", [(1200, 660), (1400, 690), (1650, 720), (1100, 640)], "molas", [2], None,
     "42 MYÖ sıradağın yükü altında esneyen ön ova"),
    ("Kızıl kuzey platformu", "alan", [(1450, 790), (1330, 790), (1250, 760)], "ortu", [2], None,
     "1800 MYÖ Kızıl kenar kuşağının üstünde yatay tortul örtü"),
    ("Kızıl kenar kuşağı (güney)", "alan", [(1380, 1200), (1420, 1350), (1330, 1120)], "kok", [2], None,
     "1800 MYÖ Kızıl Kalkan çevresine eklenen kuşak; 15 MYÖ güney kubbesiyle kalkıp açığa çıkar"),
    ("Kızıl Basamaklar", "alan", [(1170, 910), (1230, 960)], "bazalt", [2], None,
     "66 MYÖ sıcak nokta taşkın bazaltları; altında 2900 MYÖ Kızıl Kalkan"),
    ("Doğu Yay Dağları", "kusak", [[(1580, 780), (1510, 950), (1480, 1080)]], "yay", [2], (70, 140, 300),
     "60 MYÖ'den beri Doğu dalmasının volkan yayı"),
    ("Güney omzu", "kusak", [[(1080, 1060), (1200, 1180), (1330, 1320)]], "yarik", [2], (60, 130, 500),
     "9 MYÖ kanala bakan dik basamak (Asir gibi)"),
    # ---- 4 (güneybatı)
    ("Köprü Dağları", "kusak", [[(40, 780), (100, 795), (170, 820)]], "kivrim", [1], (50, 110, 600),
     "130-55 MYÖ kara köprüsünde bindirmeler"),
    ("Batı Körfezi tuzları", "alan", [(250, 860), (330, 870)], "tuz", [1], None,
     "125 MYÖ dar körfezde tuz"),
    ("Köz kıvrım kuşağı", "alan", [(200, 990), (300, 930), (150, 1120), (380, 900)], "eskikiv", [1], None,
     "320 MYÖ Köz orojeni 4'ün tamamını kıvırır; 335 MYÖ ofiyolitler"),
    ("Köz ön ülke havzası", "alan", [(450, 1000), (470, 1150)], "ortu", [1], None,
     "305 MYÖ kömür bataklıkları: kumtaşı, şeyl, kömür"),
    ("Köz Masifleri", "alan", [(300, 1250), (250, 1350), (350, 1300)], "granit", [1], None,
     "300 MYÖ Köz granitleri"),
    ("Batı kıyısı (Batı yarığı)", "alan", [(70, 1000), (90, 1150), (110, 1280)], "yarik", [1], None,
     "195 MYÖ Batı yarığı bazaltları; 180 MYÖ kıyı havzalarında tuz ve organik çamur"),
    ("Köz mikro kıtası (güney)", "alan", [(420, 1420), (560, 1400), (330, 1450)], "kok", [1], None,
     "345 MYÖ 4'ün güneyine eklenen kıta parçası; 7 bin yıl önce boğulmuş vadiler"),
    ("Sarı yayı", "kusak", [[(610, 990), (585, 1120), (585, 1260)]], "yay", [1], (60, 60, 0),
     "14 MYÖ 4'ün doğu kenarında volkanlar"),
    ("Sarı Sıradağları", "kusak", [[(740, 980), (705, 1100), (690, 1250), (720, 1340)]], "karbonat", [1, 3], (80, 160, 900),
     "8 MYÖ'den beri 5 ile 4'ün çarpışması; Zagros gibi"),
    # ---- 5, 6, 7
    ("Sarı Ön Havzası", "alan", [(830, 1200), (880, 1080), (930, 1300)], "molas", [3], None,
     "Sarı Sıradağları'nın önündeki havza"),
    ("Ada (6)", "alan", [(730, 780), (800, 800), (690, 860)], "eskikiv", [5], None,
     "18 MYÖ 4'ten kopan Köz kayaları; horst ve graben; 10 MYÖ güney açığında volkan adaları"),
    ("Uzun Yarımada Sırtı", "kusak", [[(900, 1180), (1000, 1230), (1130, 1280)]], "kivrim", [4], (60, 120, 300),
     "6 MYÖ 7'nin 5'e bastırmasıyla dar sırt"),
]


def main():
    hm = json.load(open(os.path.join(KOK, "dunya", "dunyam.json"), encoding="utf-8"))["heightmap"]
    H = np.array(Image.open(os.path.join(KOK, "dunya", "dunyam_heightmap.png"))).astype(np.float32)
    LV = np.array(Image.open(os.path.join(KOK, "tektonik", "levha_kimlik.png")))
    ny, nx = H.shape
    la0, la1, lo0, lo1 = 66.0, -4.0, -48.0, 42.0
    i0, i1 = int((90 - la0) / 180 * ny), int((90 - la1) / 180 * ny)
    j0, j1 = int((lo0 + 180) / 360 * nx), int((lo1 + 180) / 360 * nx)
    H = H[i0:i1, j0:j1]; LV = LV[i0:i1, j0:j1]
    sl = float(hm["sea_level_value"])
    z = (H - sl) / (65535 - sl) * float(hm["max_elev_m"])
    kara = H > sl
    h, w = H.shape
    lat = 90 - (np.arange(i0, i1) + 0.5) * 180 / ny
    lon = -180 + (np.arange(j0, j1) + 0.5) * 360 / nx
    dy = 180 / ny * np.pi / 180 * R_KM
    dx = 360 / nx * np.pi / 180 * R_KM * np.cos(np.radians(35))   # taslak için tek ölçek

    def piks(la, lo):
        return int(round((la0 - la) / (la0 - la1) * h)), int(round((lo - lo0) / (lo1 - lo0) * w))

    def uzaklik(il):
        m = np.zeros((h, w), bool)
        cizgiler = il[2] if il[1] == "kusak" else [[p] for p in il[2]]
        for c in cizgiler:
            pts = [piks(*P(*p)) for p in c]
            if len(pts) == 1:
                i, j = pts[0]; m[np.clip(i, 0, h - 1), np.clip(j, 0, w - 1)] = True
            for (a, b), (c_, d) in zip(pts[:-1], pts[1:]):
                n = max(abs(c_ - a), abs(d - b)) + 1
                ii = np.clip(np.round(np.linspace(a, c_, n)).astype(int), 0, h - 1)
                jj = np.clip(np.round(np.linspace(b, d, n)).astype(int), 0, w - 1)
                m[ii, jj] = True
        return ndimage.distance_transform_edt(~m, sampling=(dy, dx))

    D = np.stack([uzaklik(il) for il in ILLER])
    izin = np.stack([np.isin(LV, il[4]) for il in ILLER])
    D = np.where(izin, D, np.inf)
    sec = np.full((h, w), -1, int)
    # kuşaklar önce (dar olan üstte kalsın diye genişten dara)
    kus = [k for k, il in enumerate(ILLER) if il[1] == "kusak"]
    for k in sorted(kus, key=lambda k: -ILLER[k][5][1]):
        c, g, e = ILLER[k][5]
        al = kara & np.isfinite(D[k]) & ((D[k] < c) | ((D[k] < g) & (z > e)))
        sec[al] = k
    # kalan kara en yakın ALAN iline; levhasında alan ili yoksa (7) kuşağa
    alan = np.array([il[1] == "alan" for il in ILLER])
    alan_var = np.any(izin & alan[:, None, None], axis=0)
    DA = np.where(alan[:, None, None] | ~alan_var[None], D, np.inf)
    kalan = kara & (sec < 0)
    sec[kalan] = np.argmin(DA[:, kalan], axis=0)
    # levhası izin vermeyen kara (küçük adalar): en yakın her şey
    yok = kara & ~np.isfinite(np.min(D, axis=0))
    sec[yok] = -1

    # alan payları (alan ağırlıklı)
    aw = np.cos(np.radians(lat))[:, None] * np.ones((1, w))
    top = (aw * kara).sum()
    pay_il = {il[0]: float((aw * (sec == k)).sum() / top) for k, il in enumerate(ILLER)}
    pay_gr = {}
    for k, il in enumerate(ILLER):
        pay_gr[il[3]] = pay_gr.get(il[3], 0) + pay_il[il[0]]

    # çizim: grup rengi × kabartma gölgesi
    gy, gx = np.gradient(np.where(kara, z, 0), dy * 1000, dx * 1000)
    golge = np.clip(0.75 + 2.5 * (-gx * 0.7 + gy * 0.7), 0.45, 1.15)
    img = np.zeros((h, w, 3), np.float32); img[:] = (28, 40, 58)
    for k, il in enumerate(ILLER):
        img[sec == k] = GRUP[il[3]][1]
    img[kara] *= golge[kara, None]
    # il sınırları
    sinir = kara & (ndimage.maximum_filter(sec, 3) != ndimage.minimum_filter(sec, 3))
    img[sinir] = (30, 30, 30)
    S = 2
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((w * S, h * S), Image.LANCZOS)
    pan = 560
    tuval = Image.new("RGB", (w * S + pan, h * S), (20, 24, 32)); tuval.paste(im, (0, 0))
    d = ImageDraw.Draw(tuval)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    for k, il in enumerate(ILLER):
        m = sec == k
        if not m.any():
            continue
        ii, jj = np.nonzero(m)
        # en kalabalık noktaya yakın etiket: ağırlık merkezine en yakın il pikseli
        ci, cj = ii.mean(), jj.mean(); t = np.argmin((ii - ci) ** 2 + (jj - cj) ** 2)
        x, y = jj[t] * S, ii[t] * S
        metin = il[0]
        bw = d.textlength(metin, font=f)
        d.text((x - bw / 2, y - 9), metin, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    x0 = w * S + 20; y = 20
    d.text((x0, y), "Kaya illeri taslağı", font=fb, fill=(240, 240, 240)); y += 34
    d.text((x0, y), "hikâye + etiketli harita, kurallarla", font=f, fill=(180, 180, 180)); y += 36
    for g, (ad, renk) in GRUP.items():
        if pay_gr.get(g, 0) <= 0:
            continue
        d.rectangle([x0, y + 2, x0 + 26, y + 20], fill=renk, outline=(0, 0, 0))
        sat = ad if len(ad) < 44 else ad[:44].rsplit(" ", 1)[0] + "…"
        d.text((x0 + 36, y), sat, font=f, fill=(230, 230, 230))
        d.text((x0 + 36, y + 20), "karanın %%%.1f'i" % (100 * pay_gr[g]), font=f, fill=(160, 160, 160))
        y += 50
    tuval.save(os.path.join(KOK, "gorunum", "kaya_taslak.png"), optimize=True)
    print("gruplar:", {g: round(100 * v, 1) for g, v in sorted(pay_gr.items(), key=lambda t: -t[1])})
    print("iller:", {k: round(100 * v, 1) for k, v in sorted(pay_il.items(), key=lambda t: -t[1])})
    rk = 6371.0
    try:
        rk = float(json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["radius_km"])
    except Exception:
        pass
    piks_km2 = (dy * (360 / nx * np.pi / 180 * rk)) * aw
    print("kara %.1f milyon km²" % ((piks_km2 * kara).sum() / 1e6))
    print("atanmamış kara %.2f%%" % (100 * (aw * yok).sum() / top))


if __name__ == "__main__":
    main()
