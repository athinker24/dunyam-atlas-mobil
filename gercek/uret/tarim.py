# -*- coding: utf-8 -*-
"""Tarım katmanı (gerçek Dünya): doğal tarımsal elverişlilik, 0-100.

5 Aralık'tan beri uygulama ekin modelini kullanır (uret/tarim_ekin.py). Bu betiğin puan döşemeleri (tar, tary, tarv) silindi;
koşulursa yeniden yazar ama okunmaz. Hâlâ gerekli çıktıları: tara (toprak türü, ekin modelinin girdisi) ve tarim.json (toprak adları).

    python gercek/uret/toprak_ham.py   # önce: SoilGrids toprak sınıfı (ağ ister, ~15 dk)
    python gercek/uret/tarim.py        # ~5 dk, ~8 GB bellek; kop, iklim ve zemin döşemelerinden sonra

Dünyam'daki Tarım katmanının (uretim/tarim/tarim.py) gerçek veriyle karşılığı. Aynı dört etken, aynı birleşim,
aynı sınıf eşikleri; fark yalnız girdilerin kaynağı:

  ısı     büyüme derece günü (GDD5) ve en sıcak ay      WorldClim 2.1 aylık sıcaklık (veri/t0-t3, z3)
  su      gerçek / potansiyel buharlaşma (AET/PE), kurak ay sayısı, aşırı yağış: WorldClim yağış (veri/p0-p3);
          PE Oudin vd. 2005 (atmosfer üstü ışınım ve sıcaklık), kar ve toprak kovası uretim/su/akim.py ile aynı
          (150 mm, kar payı -2..+4 °C, erime 75 mm/°C/ay); sulamalı varyantta nehir ve göl kıyısında
          su eksiği kapanır (Natural Earth çizgileri, veri/su.json)
  toprak  WRB türü, SoilGrids 2.0 en olası sınıf (250 m → çoğunluk, HAM/soilgrids_wrb_z4.npy);
          türlerin tarımsal sırası SIRA'da (Dünyam'ın TOPRAK_VERIM'iyle aynı mantık, 30 tür)
  arazi   eğim ve yükseklik, ETOPO 2022 (veri/yuk, z4); eğim Dünyam'daki ölçekte (9,7 km'lik hücre başına metre)

Birleşim: karekök(en zayıf etken × dört etkenin geometrik ortalaması). Eşikler seçimdir. Ekin türü, gübre, makine,
mülkiyet ve bugünkü arazi kullanımı yok: yalnız doğal elverişlilik; gerçek tarım alanlarıyla birebir tutmaz.

Çıktı (veri/):
  tar/z/x_y.png, tary/z/x_y.png   paletli, indeks = round(puan) + 1 (1-101), 102 buz, 0 yok; z0-z4
                                  (tar: sulamalı, tary: yalnız yağmur)
  tarv/4/x_y.png                  RGB = ısı, su (yalnız yağmur), toprak  (0-255)
  tara/4/x_y.png                  R = arazi, G = toprak türü + 1 (31 = veri yok), B = su (sulamalı)
  tarim.json                      sınıflar, rampa, toprak türleri, alan ağırlıklı paylar
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

Z = 4
KM_PX = 40075.0 / (1024 * 2 ** Z)          # ekvatorda z4 pikseli, ~2,45 km

# kod: (ad, açıklama, Dünya'da örnek, renk, alt sınır puan); uretim/tarim/tarim.py ile aynı
SINIF = {
    1: ("Elverişsiz", "Ekin yetişmez: don, çöl, buz ya da çok dik ve yüksek arazi.",
        "Sahra'nın içi, Tibet Platosu, Sibirya'nın kuzeyi", (110, 84, 70), 0),
    2: ("Çok düşük", "Yalnız otlatma ya da riskli, kıt ekim yapılabilir; verim çoğu yıl yetersizdir.",
        "Sahel'in kuzeyi, İç Asya kurak bozkırı", (190, 128, 78), 15),
    3: ("Düşük", "Ağır bir kısıt var: kısa büyüme mevsimi, kuraklık, fakir toprak ya da eğim.",
        "Kanada Kalkanı'nın güneyi, Patagonya", (214, 176, 92), 35),
    4: ("Orta", "Ekim yapılır; belirgin bir kısıt verimi sınırlar.",
        "Orta Anadolu, Sahel, Amazon'un yıkanmış toprakları", (196, 206, 100), 55),
    5: ("Yüksek", "Büyüme mevsimi, su ve toprak büyük ölçüde uygun; kısıtlar hafif.",
        "Ukrayna, Paris Havzası, Kuzeydoğu ABD", (120, 184, 90), 78),
    6: ("Çok yüksek", "Dört etken de uygun: derin toprak, yeterli su, uzun büyüme mevsimi, düz arazi.",
        "Po Ovası, Kuzey Çin Ovası, Ganj Ovası", (38, 138, 82), 92),
    7: ("Buz", "Kalıcı buz örtüsü.", "Antarktika, Grönland", (232, 236, 240), None),
}
ESIKLER = [SINIF[c][4] for c in range(1, 7)]
ETKEN = [("Isı", "büyüme mevsiminin sıcaklığı ve en sıcak ay"),
         ("Su", "yağmur, kurak aylar ve sulamalı seçenekte nehre erişim"),
         ("Toprak", "toprak türünün tarıma uygunluğu"),
         ("Arazi", "eğim ve yükseklik")]
RAMPA = [(0, (68, 1, 84)), (12.5, (71, 45, 123)), (25, (59, 82, 139)), (37.5, (44, 114, 142)), (50, (33, 145, 140)),
         (62.5, (40, 174, 128)), (75, (94, 201, 98)), (87.5, (173, 220, 48)), (100, (253, 231, 37))]
BUZ_RENK = (232, 236, 240)

# SoilGrids WRB sınıfları (kod = alfabetik sıra, toprak_ham.ADLAR): ad, tarımsal sıra 0-1, açıklama.
# Sıra bir seçimdir (FAO WRB 2022 tanımları ve genel tarımsal uygunluk; Dünyam'ın TOPRAK_VERIM'iyle aynı ölçek:
# Chernozem 1, Fluvisol 0,95, Ferralsol 0,40, Podzol 0,35, Calcisol 0,30, Leptosol 0,20, Solonchak 0,10).
TOPRAK = [
    ("Acrisol", 0.45, "Nemli tropikal ve astropikal orman toprağı; asitli ve yıkanmıştır, baz doygunluğu düşüktür."),
    ("Albeluvisol", 0.50, "Soğuk ılıman orman toprağı; açık renkli kil yıkanma katmanı var, asitli, orta verimli."),
    ("Alisol", 0.40, "Asitli, alüminyumca zengin killi toprak; yıkanmış, nemli iklimde, verimi düşük."),
    ("Andosol", 0.80, "Volkanik külden oluşur; hafif ve süngerimsidir, suyu iyi tutar, genelde verimlidir."),
    ("Arenosol", 0.25, "Kumlu toprak; su ve besin tutmaz, kuraklığa açık."),
    ("Calcisol", 0.30, "Kurak bölge toprağı; buharlaşma kireci yüzeye yakın biriktirir, organik madde azdır."),
    ("Cambisol", 0.70, "Genç, az gelişmiş toprak; belirgin bir alt katman henüz oluşmamıştır, genelde iyi tarım toprağıdır."),
    ("Chernozem", 1.00, "Nemli bozkır toprağı; derin, siyah ve humusça çok zengindir. Dünyanın en verimli topraklarındandır."),
    ("Cryosol", 0.15, "Donmuş toprak; ilk 100 cm içinde kalıcı don (permafrost) bulunur, yazın yalnız üst katman çözülür."),
    ("Durisol", 0.20, "Kurak bölgede silisle çimentolanmış sert katmanlı toprak; kök ve su geçişi sınırlı."),
    ("Ferralsol", 0.40, "Şiddetle yıkanmış tropikal toprak; geriye demir ve alüminyum oksitleri kalır, besinlerin çoğu bitki örtüsündedir."),
    ("Fluvisol", 0.95, "Taşkın ovası toprağı; genç ve katmanlıdır, her taşkında yenilenir. Nehir tarımının temelidir."),
    ("Gleysol", 0.55, "Su altında kalan ya da yer altı suyu yüksek toprak; drenaj gerektirir, kurutulunca verimli olabilir."),
    ("Gypsisol", 0.20, "Alçıtaşı birikmiş kurak bölge toprağı; sulama ve işleme zor."),
    ("Histosol", 0.40, "Turba toprağı; organik maddece çok zengin ama sulak, drenajla sınırlı tarım yapılır."),
    ("Kastanozem", 0.85, "Kurak bozkır toprağı; kestane rengindedir, Chernozem'den az humus içerir ve kireç katmanı daha sığdır."),
    ("Leptosol", 0.20, "Sığ, taşlı dağ toprağı; ana kaya ilk 25 cm içindedir, aşınma toprağı sürekli yeniler."),
    ("Lixisol", 0.55, "Savan toprağı; kurak mevsimi belirgindir, kil alt katmanda (B ufku) birikir. Verimi orta."),
    ("Luvisol", 0.80, "Ilıman orman ya da Akdeniz toprağı; kil alt katmanda (B ufku) birikir, baz doygunluğu yüksektir."),
    ("Nitisol", 0.90, "Derin, kırmızı, iyi yapılı tropikal toprak; yüksek yaylalarda en verimli tropikal topraklardandır."),
    ("Phaeozem", 0.95, "Nemli bozkır ve çayır toprağı; koyu, humusça zengin, baz doygunluğu yüksek."),
    ("Planosol", 0.35, "Mevsimlik su tutan, geçirimsiz alt katmanlı toprak; ıslakken sulak, kuruyunca sert."),
    ("Plinthosol", 0.25, "Demirce zengin, kuruyunca taşlaşan tropikal toprak; işlemesi zor."),
    ("Podzol", 0.35, "İğne yapraklı orman toprağı; asitlidir, kül grisi bir yıkanma katmanının altında demir birikir."),
    ("Regosol", 0.35, "Gelişmemiş, gevşek malzemeli genç toprak; eğimli ve aşınmaya açık yerlerde."),
    ("Solonchak", 0.10, "Tuzlu toprak; dışa akışı olmayan havzalarda buharlaşma tuzu yüzeye taşır."),
    ("Solonetz", 0.20, "Sodyumca zengin toprak; ıslakken dağılır, kuruyunca sertleşir."),
    ("Stagnosol", 0.45, "Yağış suyunun üstte birikip kaldığı toprak; mevsimlik ıslak, drenaj gerekir."),
    ("Umbrisol", 0.45, "Asitli, humusça zengin dağ toprağı; serin ve nemli yerlerde, düşük baz doygunluğu."),
    ("Vertisol", 0.75, "Şişen killi toprak; verimli ama ıslakken yapışkan, kuruyunca çatlar, işlemesi zor."),
]
YOK = 30                      # toprak verisi yok (kaya, buz ya da çok uzak): sıra 0


def ss(x, a, b):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def etkenler(T, Tw, gdd5, alfa, P, kuru_ay, egim, z, toprak_f, w):
    """Dört etken (0-1); yapı uretim/tarim/tarim.py (Dünyam) ile aynı, eşikler gözlem ve GAEZ ile ayarlı (3 Aralık).
    w: nehir/göl erişimi 0-1.

    Ayar: tarim_kalibre.py, bölgesel çapraz doğrulama (12°'lik bloklar, yarısında ayarla yarısında sına). Dünyam'daki değerler
    parantezde. Her iki yarıda da sınama kümesi iyileşti; birleşik ölçüt (gözlenen tarım alanı ve GAEZ ile Spearman) +0,08 ve +0,06.
    Başlıca değişiklikler: eğim eşiği 60-300 → 150-800 (Dünyam'ın kurgusal arazisine göre ayarlı eşik, gerçek ETOPO arazisi için
    fazla sertti), ısı 800-2600 → 750-1650 GDD5, kuraklık cezası daha hafif (kurak ay 4-9 → 7-12; alfa 0,25-0,70 → 0,16-0,55),
    toprak ölçeği 0,05-0,90 → 0-0,65, kalıcı don cezası 0,7 → 1, en sıcak ay 34 → 38 °C'de sönmeye başlar."""
    isi = ss(gdd5, 750, 1650) * (1 - ss(Tw, 38, 41)) * (1 - 1.0 * ss(T, -1, -9))
    alfa_e = alfa + w * (1 - alfa)
    kuru_e = kuru_ay * (1 - w)
    su = ss(alfa_e, 0.16, 0.55) * (1 - 0.5 * ss(kuru_e, 7, 12)) * (1 - 0.3 * ss(P, 2500, 4500))
    toprak = ss(toprak_f, 0.0, 0.65)
    arazi = (1 - ss(egim, 150, 800)) * (1 - ss(z, 3000, 4200))
    return [isi, su, toprak, arazi]


def _donusum():
    yol = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tarim_donusum.json")
    return json.load(open(yol)) if os.path.exists(yol) else [[0.0, 0.0], [100.0, 100.0]]


DONUSUM = _donusum()


def kalibre(S):
    """Ham puanı (0-100) GAEZ'in yağmurla uygunluk dağılımına tekdüze eşler (tarim_kalibre.py donusum); sıralama değişmez, puan ve
    sınıf eşikleri GAEZ ölçeğiyle karşılaştırılabilir olur. app.js tarimHesap aynı çizelgeyi uygular."""
    x = np.array([d[0] for d in DONUSUM]); y = np.array([d[1] for d in DONUSUM])
    return np.interp(S, x, y).astype(np.float32)


def birlestir(f):
    a = np.stack([np.clip(x, 1e-3, 1) for x in f])
    return np.sqrt(a.min(0) * np.exp(np.log(a).mean(0)))


# ------------------------------------------------------------------ girdiler (döşemelerden)
def birlestir_doseme(kat, z, kanal=3, tur=np.uint8, uz="png"):
    nx, ny = O.doseme_sayisi(z)
    H, W = O.seviye_boyu(z)
    A = np.zeros((H, W, kanal) if kanal > 1 else (H, W), tur)
    for y in range(ny):
        for x in range(nx):
            yol = os.path.join(O.VERI, kat, str(z), "%d_%d.%s" % (x, y, uz))
            if not os.path.exists(yol):
                continue
            im = Image.open(yol)
            a = np.asarray(im if kanal > 1 else im)
            A[y * 512:(y + 1) * 512, x * 512:(x + 1) * 512] = a[..., :kanal] if kanal > 1 else a
    return A


def ay_gunleri():
    return 365.25 / 12


def atmosfer_ustu_isinim(lat, gun):
    """Günlük atmosfer üstü ışınım, MJ/m²/gün (Duffie ve Beckman); lat derece, gun yılın günü."""
    f = np.radians(lat)[None, :]
    n = np.asarray(gun)[:, None]
    dr = 1 + 0.033 * np.cos(2 * np.pi * n / 365.25)
    d = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365)
    ws = np.arccos(np.clip(-np.tan(f) * np.tan(d), -1, 1))
    return 37.586 * dr * (ws * np.sin(f) * np.sin(d) + np.cos(f) * np.cos(d) * np.sin(ws))


def su_dengesi(T, P, lat):
    """T, P: (12, h, w) aylık; lat: (h,) derece. Dönüş: yıllık PE, AET (mm)."""
    TOP, KA, KU, ER = 150.0, -2.0, 4.0, 75.0
    ay = ay_gunleri()
    Re = atmosfer_ustu_isinim(lat, (np.arange(12) + 0.5) * ay)[:, :, None].astype(np.float32)
    PE = np.where(T > -5, Re / 2.45 * (T + 5) / 100, 0).astype(np.float32) * ay
    h, w = T.shape[1:]
    kar = np.zeros((h, w), np.float32); top = np.full((h, w), TOP, np.float32); AET = np.zeros((h, w), np.float32)
    for tur in range(4):
        if tur == 3:
            AET[:] = 0
        for m in range(12):
            fr = np.clip((KU - T[m]) / (KU - KA), 0, 1)
            kar += P[m] * fr
            er = np.minimum(kar, ER * np.maximum(T[m], 0)); kar -= er
            su = P[m] * (1 - fr) + er
            fazla = su - PE[m]
            et = np.where(fazla >= 0, PE[m], su + top * (1 - np.exp(fazla / TOP)))
            top = np.where(fazla >= 0, top + fazla, top * np.exp(fazla / TOP))
            top = np.minimum(top, TOP)
            if tur == 3:
                AET += et
    return PE.sum(0), AET


def iklim_alanlari():
    """z3 ızgarasında yıllık alanlar: T, Tw, gdd5, alfa, kuru_ay, P, geçerli."""
    H, W = O.seviye_boyu(3)
    T = np.zeros((12, H, W), np.float32); P = np.zeros((12, H, W), np.float32)
    var = np.zeros((H, W), bool)
    for q in range(4):
        t = birlestir_doseme("t%d" % q, 3); p = birlestir_doseme("p%d" % q, 3)
        for i in range(3):
            T[3 * q + i] = t[..., i].astype(np.float32) / 2 - 60
            P[3 * q + i] = np.where(p[..., i] > 0, ((p[..., i].astype(np.float32) - 1) / 5.68) ** 2, 0)
        var |= t[..., 0] > 0
        del t, p
    print("iklim döşemeleri okundu, veri payı %.3f" % var.mean(), flush=True)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    ay = ay_gunleri()
    PEy = np.zeros((H, W), np.float32); AET = np.zeros((H, W), np.float32)
    for i0 in range(0, H, 256):
        s = slice(i0, i0 + 256)
        PEy[s], AET[s] = su_dengesi(T[:, s], P[:, s], lat[s])
    alfa = np.where(PEy > 1, AET / np.maximum(PEy, 1), 1.0).clip(0, 1).astype(np.float32)
    gdd5 = (np.maximum(T - 5, 0) * ay).sum(0)
    kuru = ((P < 25) & (T > 5)).sum(0).astype(np.float32)
    A = dict(T=T.mean(0), Tw=T.max(0), gdd5=gdd5, alfa=alfa, kuru_ay=kuru, P=P.sum(0))
    del T, P
    # kıyıda iklim verisi olmayan kara pikselleri için en yakın geçerli değer
    _, (ii, jj) = ndimage.distance_transform_edt(~var, return_indices=True)
    for k in A:
        A[k] = A[k][ii, jj]
    return A, var


def yukseklik_z4():
    """z4 kart yüksekliği (WebP), metre; döşemesi olmayan yer (deniz) 0, ve göl bayrağı."""
    H, W = O.seviye_boyu(Z)
    z = np.zeros((H, W), np.float32); gol = np.zeros((H, W), bool)
    nx, ny = O.doseme_sayisi(Z)
    ofs = json.load(open(os.path.join(O.VERI, "zemin.json")))["yuk_ofset"]
    for y in range(ny):
        for x in range(nx):
            yol = os.path.join(O.VERI, "yuk", str(Z), "%d_%d.webp" % (x, y))
            if not os.path.exists(yol):
                continue
            a = np.asarray(Image.open(yol).convert("RGB")).astype(np.int32)
            kara = (a[..., 2] & 128) > 0
            v = a[..., 0] * 256 + a[..., 1] - ofs
            sl = (slice(y * 512, (y + 1) * 512), slice(x * 512, (x + 1) * 512))
            z[sl] = np.where(kara, v, 0); gol[sl] = (a[..., 2] & 64) > 0
    return z, gol


def egim_olc(z):
    """Dünyam'daki ölçekte eğim: 9,7 km'lik hücre başına metre (yumuşatma yarıçapı 2 hücre = ~19 km).
    z4 pikselinde metre / km hesaplanır, 8 piksel (~19 km) Gauss, sonra x 9,7."""
    H, W = z.shape
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    dx = KM_PX * np.maximum(np.cos(np.radians(lat)), 0.05)[:, None]
    zz = np.maximum(z, 0)
    gy, gx = np.gradient(zz)
    g = np.hypot(gx / dx, gy / KM_PX)                       # m / km
    return ndimage.gaussian_filter(g, 8).astype(np.float32) * 9.7


def nehir_gol_agirligi(kara):
    """Nehir ve göl kıyısı erişimi 0-1 (z4 ızgarası): su.json çizgileri ve göl çokgenleri."""
    from PIL import ImageDraw
    H, W = kara.shape
    d = json.load(open(os.path.join(O.VERI, "su.json")))
    olc = d.get("olcek", 100)

    def coz(p):
        x = np.cumsum(p[0::2]) / olc; y = np.cumsum(p[1::2]) / olc
        return [((a + 180) / 360 * W, (90 - b) / 180 * H) for a, b in zip(x, y)]
    nh = Image.new("L", (W, H), 0); gl = Image.new("L", (W, H), 0)
    dn, dg = ImageDraw.Draw(nh), ImageDraw.Draw(gl)
    for n in d["nehirler"]:
        pts = coz(n["p"])
        if len(pts) > 1:
            dn.line(pts, fill=255, width=1)
    for g in d["goller"]:
        pts = coz(g["p"])
        if len(pts) > 2:
            dg.polygon(pts, fill=255)
    nh = np.asarray(nh) > 0; gl = np.asarray(gl) > 0
    R_NEHIR, R_GOL = 20.0 / KM_PX, 15.0 / KM_PX            # piksel; cos profili (Dünyam'daki "geniş" profil)
    dist_n = ndimage.distance_transform_edt(~nh).astype(np.float32)
    w = np.where(dist_n < R_NEHIR, 0.5 * (1 + np.cos(np.pi * dist_n / R_NEHIR)), 0).astype(np.float32)
    del dist_n
    dist_g = ndimage.distance_transform_edt(~gl).astype(np.float32)
    w = np.maximum(w, np.where(dist_g < R_GOL, 0.5 * (1 + np.cos(np.pi * dist_g / R_GOL)), 0).astype(np.float32))
    return w * kara


def toprak_z4(kara):
    yol = os.path.join(O.HAM, "soilgrids_wrb_z4.npy")
    s = np.load(yol).astype(np.int16)
    s[s > 29] = -1
    # SoilGrids kentte, kayada ve buzda boş: kara pikseline en yakın dolu pikselin türü (en çok ~70 km),
    # daha uzağı "veri yok" (sıra 0)
    bos = (s < 0) & kara
    if bos.any():
        d, (ii, jj) = ndimage.distance_transform_edt(s < 0, return_indices=True)
        dol = bos & (d <= 30)
        s[dol] = s[ii[dol], jj[dol]]
    s[(s < 0) & kara] = YOK
    return s


def doseme_yaz(img, kat, z, palet=None, bos=None):
    def yaz(p, yol):
        if palet is not None:
            im = Image.fromarray(p.astype(np.uint8), "P"); im.putpalette(palet)
            im.save(yol + ".png", optimize=True, transparency=0)
        else:
            Image.fromarray(p.astype(np.uint8)).save(yol + ".png", optimize=True)
    return O.dosemele(img, z, kat, yaz, bos or (lambda p: not p.any()))


def paletli():
    x = np.array([r[0] for r in RAMPA], float); c = np.array([r[1] for r in RAMPA], float)
    pal = [12, 24, 34] * 256
    for v in range(101):
        pal[3 * (v + 1):3 * (v + 2)] = [int(round(np.interp(v, x, c[:, i]))) for i in range(3)]
    pal[3 * 102:3 * 103] = list(BUZ_RENK)
    return pal


def blok_ort(a, k, gecerli):
    H, W = a.shape
    s = (a * gecerli).reshape(H // k, k, W // k, k).sum((1, 3)); n = gecerli.reshape(H // k, k, W // k, k).sum((1, 3))
    return np.where(n > 0, s / np.maximum(n, 1), 0), n > 0


def main():
    Image.MAX_IMAGE_PIXELS = None
    H, W = O.seviye_boyu(Z)
    kop = birlestir_doseme("kop", Z, kanal=1, uz="png")
    # kop paletli PNG: indeks okunur (np.asarray paletli görüntüde indeks verir)
    kara = kop > 0
    buzul = kop == 30
    print("kara payı %.3f, buz payı %.3f" % (kara.mean(), buzul.mean()), flush=True)
    A, var3 = iklim_alanlari()
    z, gol = yukseklik_z4()
    egim = egim_olc(z)
    print("eğim hazır", flush=True)
    top = toprak_z4(kara)
    tv = np.zeros(32, np.float32)
    for i, (_, v, _) in enumerate(TOPRAK):
        tv[i] = v
    tf = tv[np.clip(top, 0, 31)]
    w = nehir_gol_agirligi(kara)
    lat = (90 - (np.arange(H) + 0.5) * 180 / H).astype(np.float32)
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W), np.float32)

    def up(a):                                    # z3 -> z4, en yakın komşu
        return np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    sonuc = {}
    for ad, sul in (("tar", True), ("tary", False)):
        f_all = []
        S = np.zeros((H, W), np.float32)
        for i0 in range(0, H, 1024):                       # bellek için şeritler
            s = slice(i0, i0 + 1024); s3 = slice(i0 // 2, (i0 + 1024) // 2)
            ww = w[s] if sul else np.zeros_like(w[s])
            f = etkenler(up(A["T"][s3]), up(A["Tw"][s3]), up(A["gdd5"][s3]), up(A["alfa"][s3]), up(A["P"][s3]),
                         up(A["kuru_ay"][s3]), egim[s], z[s], tf[s], ww)
            S[s] = kalibre(100 * birlestir(f))
            if not sul:
                f_all.append(np.stack([np.clip(np.round(x * 255), 0, 255) for x in f]).astype(np.uint8))
        sonuc[ad] = S
        if not sul:
            sonuc["f_yagmur"] = np.concatenate(f_all, axis=1)
        print(ad, "puan hesaplandı", flush=True)
    # sulamalı su etkeni (kart için)
    su_sul = np.zeros((H, W), np.uint8)
    for i0 in range(0, H, 1024):
        s = slice(i0, i0 + 1024); s3 = slice(i0 // 2, (i0 + 1024) // 2)
        f = etkenler(up(A["T"][s3]), up(A["Tw"][s3]), up(A["gdd5"][s3]), up(A["alfa"][s3]), up(A["P"][s3]),
                     up(A["kuru_ay"][s3]), egim[s], z[s], tf[s], w[s])
        su_sul[s] = np.clip(np.round(f[1] * 255), 0, 255)
    del A
    pal = paletli()
    pay, ort = {}, {}
    for ad, S in (("tar", sonuc["tar"]), ("tary", sonuc["tary"])):
        k = np.clip(np.digitize(S, ESIKLER), 1, 6).astype(np.uint8)
        k[buzul] = 7; k[~kara] = 0
        pay[ad] = {c: float(wgt[k == c].sum() / wgt[kara].sum()) for c in SINIF}
        ort[ad] = float((S * wgt)[kara & ~buzul].sum() / wgt[kara & ~buzul].sum())
        ind = np.clip(np.round(S), 0, 100).astype(np.uint8) + 1
        ind[buzul] = 102; ind[~kara] = 0
        n = {}
        for zz in range(Z, -1, -1):
            k_ = 2 ** (Z - zz)
            if zz == Z:
                im = ind
            else:                                           # üst seviyeler: geçerli piksellerin ortalaması
                gec = kara & ~buzul
                m, v = blok_ort(np.where(gec, S, 0), k_, gec)
                bz = blok_ort(buzul.astype(np.float32), k_, np.ones_like(buzul))[0] > 0.5
                kr = blok_ort(kara.astype(np.float32), k_, np.ones_like(kara))[0] > 0.5
                im = np.where(v, np.clip(np.round(m), 0, 100) + 1, 0).astype(np.uint8)
                im[bz & kr] = 102; im[~kr] = 0
            n[zz] = len(doseme_yaz(im, ad, zz, pal))
        print(ad, "döşemeler", n, "ortalama puan %.1f" % ort[ad], flush=True)
    # kart verisi (yalnız z4)
    fy = sonuc["f_yagmur"]                                  # (4, H, W) ısı, su, toprak, arazi
    tarv = np.stack([fy[0], fy[1], fy[2]], -1)
    tara = np.stack([fy[3], np.where(kara, top + 1, 0).astype(np.uint8), su_sul], -1)
    tarv[~kara] = 0; tara[~kara] = 0
    # PNG'de tamamı sıfır olan piksel "veri yok" sayılır: kara pikselinde G >= 1 olduğu için tara güvenli
    doseme_yaz(tarv, "tarv", Z); doseme_yaz(tara, "tara", Z)
    # alan ağırlıklı toprak payları
    tp_pay = {i: float(wgt[kara & (top == i)].sum() / wgt[kara].sum()) for i in range(31)}
    veri = dict(ust=Z, donusum=DONUSUM, rampa=[[v, list(c)] for v, c in RAMPA], buz_indeks=102, esikler=ESIKLER,
                ortalama=round(ort["tar"], 1), ortalama_yagmur=round(ort["tary"], 1),
                etkenler=[dict(ad=a, ne=n) for a, n in ETKEN],
                siniflar={str(c): dict(ad=a, ne=nn, ornek=o, renk=list(rr), alt=e, pay=round(pay["tar"][c], 4),
                                       pay_yagmur=round(pay["tary"][c], 4)) for c, (a, nn, o, rr, e) in SINIF.items()},
                topraklar=[dict(ad=a, verim=v, ne=n, pay=round(tp_pay[i], 4)) for i, (a, v, n) in enumerate(TOPRAK)]
                + [dict(ad="Toprak verisi yok", verim=0.0, ne="Çıplak kaya, buz ya da kent; toprak sayılmaz.", pay=round(tp_pay[YOK], 4))],
                kaynak="Isı ve su: WorldClim 2.1 (1970-2000); arazi: ETOPO 2022; toprak: SoilGrids 2.0 WRB (Poggio vd. 2021); "
                       "nehir ve göl: Natural Earth 1:10 milyon. Yöntem gercek/uret/tarim.py")
    with open(os.path.join(O.VERI, "tarim.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    # sağlama: Dünya bölgeleri (puan sulamalı / yalnız yağmur)
    print("Sağlama (puan, sulamalı / yalnız yağmur; toprak, ısı su toprak arazi):")
    for ad, la, lo in [("Po Ovası", 45.0, 11.0), ("Ukrayna (çernozem)", 49.5, 32.0), ("Paris Havzası", 48.5, 2.5),
                       ("Kuzey Çin Ovası", 36.0, 115.0), ("Ganj Ovası", 26.0, 83.0), ("Nil Deltası", 31.0, 31.0),
                       ("Orta Anadolu", 39.0, 33.0), ("Kuzeydoğu ABD", 42.0, -75.0), ("Iowa", 42.0, -93.5),
                       ("Pampalar", -34.0, -61.0), ("Murray Havzası", -34.5, 144.0), ("Amazon", -3.0, -60.0),
                       ("Kongo Havzası", 0.5, 23.0), ("Sahel (Niger)", 14.0, 4.0), ("Sahra", 23.0, 10.0),
                       ("Arabistan", 24.0, 45.0), ("Tibet Platosu", 33.0, 88.0), ("Orta Sibirya", 64.0, 100.0),
                       ("Kanada Kalkanı", 50.0, -85.0), ("Patagonya", -45.0, -70.0), ("Gobi", 43.0, 105.0),
                       ("Grönland", 72.0, -40.0), ("Etiyopya Yaylası", 9.0, 39.0), ("Cerrado", -15.0, -47.0)]:
        y = int((90 - la) / 180 * H); x = int((lo + 180) / 360 * W)
        print("  %-22s %5.1f / %5.1f  %-12s %s" % (ad, sonuc["tar"][y, x], sonuc["tary"][y, x],
              (TOPRAK + [("yok", 0, "")])[top[y, x]][0], " ".join("%.2f" % (v[y, x] / 255) for v in (fy[0], fy[1], fy[2], fy[3]))))


if __name__ == "__main__":
    main()
