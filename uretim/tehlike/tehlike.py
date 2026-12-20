# -*- coding: utf-8 -*-
"""Doğal tehlikeler katmanı (18 Aralık; sahibi: "3 mantıklı", "Başla"). Yöntem: README.md, belge/arastirma/TEHLIKE.md.

    python uretim/tehlike/tehlike.py      # ~2 dk; tektonik ve kaya katmanlarından sonra

Kurallar kural.py'de, katsayılar ve sınıf eşikleri ayar.json'da (gerçek Dünya'da uydurulur: gercek/uret/tehlike_ayar.py).
On tehlike: deprem, volkan, tsunami, heyelan, çığ, nehir taşkını, ani sel, tropik fırtına, orta enlem fırtınası,
orman yangını. Izgara: kaya katmanının ince ızgarası (data/kaya_veri.png, kesit data/kaya.json). Tehlike
göstergeleri 0,1°'lik kaba ızgarada hesaplanır (sınırdan yüzlerce km'lik çekirdekler; ince ızgarada fark yok), logaritması
ince ızgaraya iki doğrusal ara değerle taşınır ve orada sınıflanır.

Çıktı (yaz()):
  data/tehlike_<ad>.png    her tehlikenin renkli sınıf haritası (0 boş zemin, 1-5 açıktan koyuya), tehlike_birlesik.png
  data/tehlike_veri.png    kart için sınıflar, üçer üçer (tehlike.json "veri"); tehlike_veri2.png yangın
  data/tehlike.json        tehlikeler (ad, renk, tonlar, ne, kaynak, sınıf payları alan ağırlıklı), birleşik payları, kesit
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import kural as KR  # noqa: E402

KABA = 0.1   # derece
TSUNAMI_ICERI_KM = 10.0   # sahibinin kararı (19 Aralık, "10 km, 20 m kalsın"): kıyıdan bu kadar içeri, TSUNAMI_ALCAK_M altındaki kara da kıyının sınıfını alır
TSUNAMI_ALCAK_M = 20.0


def sinir_parcalari():
    """uretim/tektonik/sinirlar.geojson adımları -> kural.noktala girdisi. Hız cm/yıl -> mm/yıl."""
    G = json.load(open(_Y.U("tektonik", "sinirlar.geojson"), encoding="utf-8"))["features"]
    par = []
    for f in G:
        a = f["properties"]
        (x1, y1), (x2, y2) = f["geometry"]["coordinates"]
        u = 0
        if a["ust"]:
            u = 1 if a["ust"] == a["sol"] else -1 if a["ust"] == a["sag"] else 0
        par.append((x1, y1, x2, y2, float(np.hypot(a["yaklasma"], a["yanal"])) * 10, a["sinif"], u))
    return par


def nehir_noktalari():
    S = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
    X, Y, Q = [], [], []
    for n in S["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), 0) / 100
        q = 10 ** (np.asarray(n["q"], float) / 10)
        for i in range(len(xy) - 1):
            m = max(2, int(np.hypot(*(xy[i + 1] - xy[i])) / 0.01) + 1)
            t = np.linspace(0, 1, m)
            X.append(xy[i, 0] + t * (xy[i + 1, 0] - xy[i, 0])); Y.append(xy[i, 1] + t * (xy[i + 1, 1] - xy[i, 1]))
            Q.append(np.full(m, max(q[i], q[min(i + 1, len(q) - 1)])))
    return np.concatenate(X), np.concatenate(Y), np.concatenate(Q)


def taskin_sinif(A, flat, flon, kara, z):
    adim = float(flat[0] - flat[1])
    X, Y, Q = nehir_noktalari()
    Qr = KR.nehir_q(X, Y, Q, flat[0] + adim / 2, flon[0] - adim / 2, adim, kara.shape)
    m = KR.taskin_ham(KR.taskin_olc(z, kara, Qr, flat, adim), A)
    c = np.digitize(m, A["esik"]).astype(np.uint8)
    c[~kara] = 0
    return c


def yangin_sinif(A, flat, flon, kara):
    """Yangın: motorun 0,25° iklimi (uretim/buzul/_iklim_bugun025.npz), gerçek Dünya'daki gibi 0,25°'de hesaplanır,
    gösterge ince ızgaraya iki doğrusal ara değerle taşınır."""
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    la, lo = d["lat"], d["lon"]
    Py, ku, Tm = KR.yangin_girdi(d["T"], d["P"], la)
    m = KR.yangin_ham(Py, ku, Tm, A) + 1e-9 * Tm          # ayarla aynı: eşit değerleri en sıcak ay ayırır
    FI, FJ = np.meshgrid((flat - la[0]) / (la[1] - la[0]), (flon - lo[0]) / (lo[1] - lo[0]), indexing="ij")
    mf = ndimage.map_coordinates(m, [FI, FJ], order=1, mode="nearest")
    c = np.digitize(mf, A["esik"]).astype(np.uint8)
    c[~kara | (mf < 1e-6)] = 0                   # göstergesi sıfır (yakıt, kurak ay ya da sıcaklık yok) olan yer yanmaz
    return c


def tropik_sinif(A, flat, flon, kara, dkiyi):
    """Tropik fırtına: motorun aylık deniz yüzeyi sıcaklığı (data/dolasim.png B kanalı, atlas bölgesinde ~0,8°) 1°'lik
    küresel ızgaraya; bölge dışı ve kara doğum yeri değil (VARSAYIM değil, verinin sınırı: bölge kıyıdan ~1.500 km öteye
    uzanır). Gösterge ince ızgaraya iki doğrusal, okyanus kıyısından uzaklıkla söner."""
    R = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
    Dl = R["dolasim"]; Bb = R["bounds"]; w, h = Dl["w"], Dl["h"]
    im = np.asarray(Image.open(os.path.join(_Y.DATA, "dolasim.png"))).astype(float)[..., 2].reshape(12, h, w)
    sst = Dl["sst_lo"] + (im - 1) / 254 * (Dl["sst_hi"] - Dl["sst_lo"])
    lat1 = 90 - (np.arange(180) + 0.5); lon1 = -180 + (np.arange(360) + 0.5)
    adx = (Bb[2] - Bb[0]) / R["w"] * Dl["blok"]; ady = (Bb[3] - Bb[1]) / R["h"] * Dl["blok"]
    r = np.floor((Bb[3] - lat1) / ady).astype(int); c = np.floor((lon1 - Bb[0]) / adx).astype(int)
    ic = (r >= 0) & (r < h); jc = (c >= 0) & (c < w)
    S1 = np.full((12, 180, 360), np.nan)
    S1[:, np.ix_(ic, jc)[0], np.ix_(ic, jc)[1]] = sst[:, r[ic]][:, :, c[jc]]
    # 1° kara payı (kaya ızgarası); yarıdan çok kara olan hücre doğum yeri değil
    H, W = kara.shape
    ri = np.clip((90 - flat).astype(int), 0, 179); cj = np.clip((flon + 180).astype(int), 0, 359)
    k1 = np.zeros((180, 360)); n1 = np.zeros((180, 360))
    np.add.at(k1, (ri[:, None].repeat(W, 1), cj[None, :].repeat(H, 0)), kara)
    np.add.at(n1, (ri[:, None].repeat(W, 1), cj[None, :].repeat(H, 0)), 1)
    S1[:, (n1 > 0) & (k1 > 0.5 * n1)] = np.nan
    m1 = KR.tropik_ham(KR.tropik_dogum(S1, lat1, A), lat1, A)
    FI, FJ = np.meshgrid(90 - flat - 0.5, flon + 180 - 0.5, indexing="ij")
    m = ndimage.map_coordinates(m1, [FI, FJ], order=1, mode="nearest") * np.exp(-dkiyi / A["r_ic"])
    c_ = np.digitize(m, A["esik"]).astype(np.uint8)
    c_[~kara] = 0
    return c_


def heyelan_sinif(A, flat, flon, kara, z, V, P):
    """Heyelan: Stanley ve Kirschbaum (2017) yöntemi (kural.heyelan_ham). Kaya puanı ana kayadan; gevşek örtülü
    (data/kaya_veri.png B > 0) yerde örtünün (aluvyon) puanı. Eşikler gerçek Dünya'dan, mutlak."""
    import kaya_taslak as KT
    anah = list(KT.GRUP)
    lut = np.zeros(256, np.float32)
    for i, g in enumerate(anah):
        lut[i + 1] = KR.HEYELAN_DUNYAM[g]
    puan = np.where(V[..., 2] > 0, KR.HEYELAN_DUNYAM["aluvyon"], lut[V[..., 0]])
    H, W = kara.shape
    dy = np.radians(abs(flat[1] - flat[0])) * KR.R_KM * 1000; dx = np.radians(abs(flon[1] - flon[0])) * KR.R_KM * 1000 * np.cos(np.radians(flat))
    zz = np.where(kara, z, 0).astype(np.float32)
    egim = np.degrees(np.arctan(np.hypot(np.gradient(zz, axis=0) / dy, np.gradient(zz, axis=1) / dx[:, None])))
    ii, jj = np.where(kara)
    f = KR.fay_uzaklik(flat[ii], flon[jj], P)
    m = KR.heyelan_ham(egim[ii, jj], puan[ii, jj], f, A)
    c = np.zeros((H, W), np.uint8)
    c[ii, jj] = np.digitize(m, A["esik"])
    return c


def cig_sinif(flat, flon, kara, z):
    """Çığ (kural.cig_ham, VARSAYIM): motorun 0,25° iklimi ince ızgaraya iki doğrusal, sıcaklık yükseklik farkıyla
    motorun kendi düşüş oranından düzeltilir (atlas.json lapse_k_per_km). Eğim heyelanla aynı."""
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    la, lo = d["lat"], d["lon"]
    lapse = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["lapse_k_per_km"]
    FI, FJ = np.meshgrid((flat - la[0]) / (la[1] - la[0]), (flon - lo[0]) / (lo[1] - lo[0]), indexing="ij")
    ara = lambda a: ndimage.map_coordinates(a, [FI, FJ], order=1, mode="nearest").astype(np.float32)
    zz = np.where(kara, z, 0).astype(np.float32)
    dz = (zz - ara(np.where(d["land"], d["elev"], 0).astype(np.float32))) / 1000.0
    K = np.zeros(kara.shape, np.float32)
    for m in range(12):
        K += np.where(ara(d["T"][m]) - lapse * dz < 0, ara(d["P"][m]), 0)
    dy = np.radians(abs(flat[1] - flat[0])) * KR.R_KM * 1000; dx = np.radians(abs(flon[1] - flon[0])) * KR.R_KM * 1000 * np.cos(np.radians(flat))
    egim = np.degrees(np.arctan(np.hypot(np.gradient(zz, axis=0) / dy, np.gradient(zz, axis=1) / dx[:, None])))
    c = np.digitize(KR.cig_ham(egim, K, KR.CIG_A), KR.CIG_ESIK).astype(np.uint8)
    c[~kara] = 0
    return c


def firtina_sinif(A, flat, flon, kara):
    """Orta enlem fırtınası (kural.firtina_*): motorun 0,25° iklimi (sıcaklık, yüzey rüzgârı) gerçek Dünya ayarının
    ölçeğine (NCEP, 1,875°) blok ortalamasıyla toplanır; gösterge ince ızgaraya iki doğrusal, kıyıdan uzaklık
    (her sudan, gerçek Dünya'daki gibi) ince ızgarada."""
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    la, lo = d["lat"], d["lon"]
    adim = abs(la[1] - la[0]); f = max(1, int(round(KR.FIRTINA_ADIM / adim)))
    h, w = len(la) // f, len(lo) // f
    blok = lambda a: a[..., :h * f, :w * f].reshape(a.shape[:-2] + (h, f, w, f)).mean(axis=(-3, -1))
    lab = la[:h * f].reshape(h, f).mean(1); lob = lo[:w * f].reshape(w, f).mean(1)
    fg, W = KR.firtina_girdi(blok(d["T"]), blok(d["U"]), blok(d["V"]), lab, adim * f, blok(d["land"].astype(float)) > 0.5)
    FI, FJ = np.meshgrid((flat - lab[0]) / (lab[1] - lab[0]), (flon - lob[0]) / (lob[1] - lob[0]), indexing="ij")
    ara = lambda a: ndimage.map_coordinates(a, [FI, FJ], order=1, mode="nearest")
    px_km = abs(flat[1] - flat[0]) * 111.2
    dk = ndimage.distance_transform_edt(kara) * px_km
    m = KR.firtina_ham(ara(fg), ara(W), dk, A)
    c = np.digitize(m + 1e-9 * ara(W), A["esik"]).astype(np.uint8)
    c[~kara] = 0
    return c


def sel_sinif(flat, flon, kara, z):
    """Ani sel (kural.sel_ham, VARSAYIM): motorun 0,25° iklimi ince ızgaraya iki doğrusal; eğim ince ızgarada,
    SEL_KOMSU_KM içindeki en büyüğü."""
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    la, lo = d["lat"], d["lon"]
    FI, FJ = np.meshgrid((flat - la[0]) / (la[1] - la[0]), (flon - lo[0]) / (lo[1] - lo[0]), indexing="ij")
    pm = ndimage.map_coordinates(d["P"].max(0), [FI, FJ], order=1, mode="nearest")
    zz = np.where(kara, z, 0).astype(np.float32)
    dy = np.radians(abs(flat[1] - flat[0])) * KR.R_KM * 1000; dx = np.radians(abs(flon[1] - flon[0])) * KR.R_KM * 1000 * np.cos(np.radians(flat))
    egim = np.degrees(np.arctan(np.hypot(np.gradient(zz, axis=0) / dy, np.gradient(zz, axis=1) / dx[:, None])))
    r = max(1, int(round(KR.SEL_KOMSU_KM / (dy / 1000))))
    egim = ndimage.maximum_filter(np.where(kara, egim, 0), 2 * r + 1)
    c = np.digitize(KR.sel_ham(pm, egim, KR.SEL_A), KR.SEL_ESIK).astype(np.uint8)
    c[~kara] = 0
    return c


# Uygulamadaki sıra ve gruplar (sahibi 19 Aralık, "Gruplu iki satır"): Birleşik | Yer | Su | Hava. Birleşik haritada eşitlikte
# bu sıra önce gelir (sahibi: "En yüksek tehlike"; deprem, tsunami, volkan, tropik fırtına, taşkın, sel, heyelan, çığ,
# yangın, fırtına).
GRUPLAR = [("yer", "Yer", ["deprem", "volkan", "tsunami", "heyelan", "cig"]), ("su", "Su", ["taskin", "sel"]),
           ("hava", "Hava", ["tropik", "firtina", "yangin"])]
ESITLIK = ["deprem", "tsunami", "volkan", "tropik", "taskin", "sel", "heyelan", "cig", "yangin", "firtina"]
SINIF_AD = ["yok", "çok düşük", "düşük", "orta", "yüksek", "çok yüksek"]
# Görünüm (sahibi 19 Aralık, görselle: tek tehlikede "B", birleşikte "C"; belge/arastirma/TEHLIKE.md "Görselleştirme"):
# çok düşük ve yok boyanmaz, açık gri zemin kabartmayı gösterir (IAVCEI volkan tehlikesi haritaları: kabartma en yaygın
# zemin); sınıflar açıktan koyuya, en koyu en yüksek (Schneider vd. 2023, IAVCEI). Birleşik yalnız yüksek ve çok yüksek.
BOS = (176, 172, 164)
BIRLESIK_ESIK = 4
# deprem haritasındaki fay izleri (sahibi 20 Aralık, görselle "D"); fay sayılan levha sınırı sınıfları
FAY_CIZ = ["CCB", "CRB", "CTF", "SUB", "OCB"]
FAY_RENK = [("Dağ önü fayı (VARSAYIM)", (92, 40, 30)), ("Levha sınırı", (40, 12, 18))]
# ad, kısa ad, renk (çok yüksek sınıfın tonu), ne ölçülür, kaynak / ayar, sınıf ölçütü
TEHLIKE = {
    "deprem": ("Deprem", "Deprem", (178, 24, 43), "Yer sarsıntısı: 475 yılda bir (50 yılda %10 olasılıkla) aşılan en büyük yer ivmesi.",
               "Levha sınırları ve faylar: kıtasal levha sınırları ve deformasyon kuşağındaki dağ önleri fay sayılır, kayma hızları gerçek Dünya'nın fay yoğunluğundan; GEM küresel deprem tehlikesi haritasına ve GEM etkin fay veritabanına ayarlı. Dağ önü fayları VARSAYIM: gerçek fayları rastgeleden yalnız iki kat iyi bulur.",
               "ivme 0,05 g, 0,1 g, 0,2 g, 0,4 g (VARSAYIM)"),
    "volkan": ("Volkan", "Volkan", (214, 72, 20), "Etkin volkana yakınlık: lav, kül ve volkanik çamur akıntısı tehlikesi.",
               "Dalma-batma yayının ve yarıkların volkan dağılımı (Smithsonian GVP volkanlarına ayarlı) ve sahibinin volkanları.",
               "en yakın volkan 200, 150, 100, 50 km; en yüksekte birden çok volkan (VARSAYIM)"),
    "tsunami": ("Tsunami", "Tsunami", (0, 95, 115), "Okyanus kıyısında tsunami: açık denizden yolu olan dalma-batma kaynaklarından.",
                "NOAA tsunami tırmanma kayıtlarına (1900'den beri) ayarlı. Kıyıdan 10 km içeri, 20 m altındaki kara (sahibinin kararı).",
                "50 km içinde 1 m üstü tırmanmalı olay sayısı 1, 2, 3, 5, 8 (VARSAYIM)"),
    "heyelan": ("Heyelan", "Heyelan", (120, 72, 20), "Heyelan yatkınlığı: eğim, kaya türü ve faylara yakınlık.",
                "NASA'nın küresel heyelan yatkınlığı yöntemi (Stanley ve Kirschbaum 2017); sınıf payları makaledeki gibi.",
                "yatkınlık sıralaması: her sınıf bir üsttekinin iki katı alan (makale)"),
    "cig": ("Çığ", "Çığ", (106, 81, 163), "Kar örtüsü kalın, eğimi dik dağlarda çığ.",
            "VARSAYIM kural: donlu ayların yağışı ve eğim. Küresel çığ gözlemi yok; gerçek Dünya'da Alpler, Kafkas, İskandinav ile denetlendi.",
            "gösterge 0,05, 0,15, 0,3, 0,5, 0,7 (VARSAYIM)"),
    "taskin": ("Nehir taşkını", "Taşkın", (33, 102, 172), "Büyük nehirlerin taşması: 100 yılda bir taşkında su altında kalan alan payı.",
               "Nehre uzaklık, nehirden yükseklik ve debiyle; JRC küresel 100 yıllık taşkın haritasına ayarlı.",
               "su altında kalan pay %5, %15, %30, %50, %75 (VARSAYIM)"),
    "sel": ("Ani sel", "Sel", (27, 150, 160), "Dar vadilerde şiddetli yağışla kısa sürede kabaran sel.",
            "VARSAYIM kural: en yağışlı ayın yağışı ve çevredeki en dik eğim. Küresel ani sel gözlemi yok; kurak bölgelerin sağanak selleri eksik.",
            "gösterge 0,05, 0,15, 0,3, 0,5, 0,7 (VARSAYIM)"),
    "tropik": ("Tropik fırtına", "Tropik", (197, 27, 125), "Kasırga ve tayfun: kasırga gücündeki (saatte 119 km üstü) fırtınaların sıklığı.",
               "Sıcak denizde doğum, batıya ve kutba sürüklenme, karada sönüm; IBTrACS fırtına izlerine (1980'den beri) ayarlı.",
               "100 km içinden geçen kasırga, on yılda 0,1, 0,5, 1, 2, 4 (VARSAYIM)"),
    "firtina": ("Fırtına", "Fırtına", (52, 68, 120), "Orta enlem fırtınaları: kuvvetli rüzgârlı gün sayısı.",
                "Sıcaklık eğimi (cephe kuşağı), denizden esen rüzgâr ve kıyıdan uzaklıkla; NCEP rüzgârına (2011-2020) ayarlı. Uyum zayıf.",
                "12 m/s üstü rüzgârlı gün, yılda 0,5, 2, 5, 15, 40 (VARSAYIM)"),
    "yangin": ("Orman yangını", "Yangın", (232, 150, 10), "Doğal örtü yangını: her yıl yanan alan payı.",
               "Yağış, kurak ay sayısı ve sıcaklıkla; GFED5 uydu yanan alanına (2001-2020, tarım yangınları hariç) ayarlı.",
               "yılda yanan pay ‰1, %1, %3, %10, %30 (VARSAYIM)"),
}


# deprem: ColorBrewer YlOrRd'den dört ton (sahibinin seçtiği görseldeki); öbürleri kendi renginin açıktan koyuya dizisi
DEPREM_TON = [[254, 217, 118], [253, 141, 60], [227, 26, 28], [128, 0, 38]]


def tonlar(k):
    """Sınıf 0 ve 1 zemin (boyanmaz); 2-5 açıktan koyuya: beyazla %30 ve %62 karışık, rengin kendisi, %60'a koyulaşmış."""
    r = TEHLIKE[k][2]
    t = DEPREM_TON if k == "deprem" else (
        [[int(round(255 + (c - 255) * a)) for c in r] for a in (0.30, 0.62)] + [list(r), [int(round(c * 0.6)) for c in r]])
    return [list(BOS), list(BOS)] + [list(c) for c in t]


def birlesik_ton(k):
    """Birleşikte yüksek ve çok yüksek: zeminle %80 karışık renk, rengin kendisi."""
    r = TEHLIKE[k][2]
    return [[int(round(b + (c - b) * 0.8)) for b, c in zip(BOS, r)], list(r)]


def paletli(ind, renkler, yol):
    """ind: 0 deniz (saydam), 1.. renkler sırası. Öbür katmanlar gibi paletli PNG, 0 saydam."""
    im = Image.fromarray(ind.astype(np.uint8), "P")
    im.putpalette([0, 0, 0] + [c for r in renkler for c in r] + [0, 0, 0] * (255 - len(renkler)))
    im.save(yol, optimize=True, transparency=0)


def yaz(S, kara, flat, B, AY, kiyi_pay, fay_kenar, fay_sinir):
    """data/tehlike_<ad>.png (görünüm başına renkli harita), data/tehlike_birlesik.png, data/tehlike_veri.png ve
    data/tehlike_veri2.png (kart), data/tehlike.json."""
    w = np.cos(np.radians(flat))[:, None] * kara
    pay = lambda c: [round(float(w[c == k].sum() / w.sum()), 4) for k in range(6)]
    J = dict(ne="Doğal tehlikeler (uretim/tehlike/tehlike.py). Sınıf 0 yok, 1 çok düşük ... 5 çok yüksek; paylar kara alanına göre.",
             kesit=B, sinif_ad=SINIF_AD, bos=list(BOS), gruplar=[dict(k=k, ad=a, tehlikeler=t) for k, a, t in GRUPLAR],
             veri="tehlike_veri.png R = deprem·36 + volkan·6 + tsunami, G = heyelan·36 + çığ·6 + taşkın, "
                  "B = sel·36 + tropik·6 + fırtına; tehlike_veri2.png R = yangın", tehlikeler={})
    for k, (ad, kisa, r, ne, kaynak, olcut) in TEHLIKE.items():
        t = tonlar(k)
        ind = np.where(kara, S[k] + 1, 0)
        if k == "deprem":                 # fay izleri: 7 dağ önü fayı, 8 levha sınırı fayı (deniz dahil)
            ind[fay_kenar] = 7; ind[fay_sinir] = 8
            t = t + [list(c) for _, c in FAY_RENK]
        paletli(ind, t, os.path.join(_Y.DATA, "tehlike_%s.png" % k))
        J["tehlikeler"][k] = dict(ad=ad, kisa=kisa, renk=list(r), tonlar=t[:6], ne=ne, kaynak=kaynak, olcut=olcut, pay=pay(S[k]),
                                  **({"uyum": AY[k]["uyum"]} if k in AY and "uyum" in AY[k] else {}))
    J["tehlikeler"]["tsunami"]["kiyi_pay"] = [kiyi_pay[k] for k in range(6)]
    J["tehlikeler"]["deprem"]["cizgi"] = [dict(ad=a_, renk=list(c_)) for a_, c_ in FAY_RENK]
    # birleşik: en yüksek sınıflı tehlike (yalnız yüksek ve çok yüksek), eşitlikte ESITLIK sırası
    en = np.zeros(kara.shape, np.uint8); hangi = np.full(kara.shape, -1, np.int8)
    for i, k in enumerate(ESITLIK):
        c = np.where(S[k] >= BIRLESIK_ESIK, S[k], 0)
        ust = c > en
        en[ust] = c[ust]; hangi[ust] = i
    ind = np.where(kara, 1, 0).astype(np.uint8)          # 1 boş zemin, 2 + 2·i + (sınıf - 4) tehlikenin tonu
    renkler = [list(BOS)]
    bp = {}
    for i, k in enumerate(ESITLIK):
        renkler += birlesik_ton(k)
        m = hangi == i
        ind[m] = 2 + 2 * i + en[m] - BIRLESIK_ESIK
        bp[k] = [round(float(w[m & (en == c)].sum() / w.sum()), 4) for c in range(6)]
    ind[~kara] = 0
    paletli(ind, renkler, os.path.join(_Y.DATA, "tehlike_birlesik.png"))
    J["birlesik"] = dict(sira=ESITLIK, esik=BIRLESIK_ESIK, tonlar={k: birlesik_ton(k) for k in ESITLIK}, pay={k: round(sum(v), 4) for k, v in bp.items()}, sinif_pay=bp,
                         yok=round(float(w[kara & (hangi < 0)].sum() / w.sum()), 4))
    v = np.dstack([S["deprem"] * 36 + S["volkan"] * 6 + S["tsunami"], S["heyelan"] * 36 + S["cig"] * 6 + S["taskin"],
                   S["sel"] * 36 + S["tropik"] * 6 + S["firtina"]]).astype(np.uint8)
    Image.fromarray(v, "RGB").save(os.path.join(_Y.DATA, "tehlike_veri.png"), optimize=True)
    Image.fromarray(S["yangin"].astype(np.uint8), "L").save(os.path.join(_Y.DATA, "tehlike_veri2.png"), optimize=True)
    with open(os.path.join(_Y.DATA, "tehlike.json"), "w", encoding="utf-8") as fh:
        json.dump(J, fh, ensure_ascii=False, separators=(",", ":"))
    return J


def main():
    t0 = time.time()
    AY = json.load(open(os.path.join(BURASI, "ayar.json"), encoding="utf-8"))
    KJ = json.load(open(os.path.join(_Y.DATA, "kaya.json"), encoding="utf-8"))
    B = KJ["kesit"]
    V = np.array(Image.open(os.path.join(_Y.DATA, "kaya_veri.png")))
    kara = V[..., 0] > 0
    H, W = kara.shape
    flat = B[3] - (np.arange(H) + 0.5) * (B[3] - B[1]) / H
    flon = B[0] + (np.arange(W) + 0.5) * (B[2] - B[0]) / W
    # kaba ızgara: kesiti örten 0,1° hücreler; karaya 3 hücre yakın olanlar hesaplanır
    klat = np.arange(B[3] - KABA / 2, B[1] - KABA, -KABA)
    klon = np.arange(B[0] + KABA / 2, B[2] + KABA, KABA)
    ki = np.clip(((B[3] - flat) / KABA).astype(int), 0, len(klat) - 1)
    kj = np.clip(((flon - B[0]) / KABA).astype(int), 0, len(klon) - 1)
    kk = np.zeros((len(klat), len(klon)), bool)
    kk[ki[:, None].repeat(W, 1)[kara], kj[None, :].repeat(H, 0)[kara]] = True
    kk = ndimage.binary_dilation(kk, iterations=3)
    ii, jj = np.where(kk)
    lat, lon = klat[ii], klon[jj]
    P = KR.noktala(sinir_parcalari())
    print("sınır noktası %d, kaba hücre %d" % (len(P), len(ii)), flush=True)

    C = KR.Ciftler(lat, lon, P, KR.DEPREM_MENZIL)
    D = KR.deprem_ham(C, AY["deprem"])
    del C
    C = KR.Ciftler(lat, lon, P, KR.VOLKAN_MENZIL)
    Vm = KR.volkan_ham(C, AY["volkan"])
    del C
    sv = json.load(open(os.path.join(_Y.GIRDI, "tektonik", "tarih.json"), encoding="utf-8"))["yer_sekilleri"]["volkanlar"]
    Ov = KR.volkan_gozlem(lat, lon, np.array(sv["enlem_boylam"], float))

    def ince(a):
        g = np.zeros(kk.shape, np.float32); g[ii, jj] = np.log(a)
        _, (pi, pj) = ndimage.distance_transform_edt(~kk, return_indices=True)
        g = g[pi, pj]
        ci = ((klat[0] - flat) / KABA).astype(np.float32); cj = ((flon - klon[0]) / KABA).astype(np.float32)
        CI, CJ = np.meshgrid(ci, cj, indexing="ij")
        return np.exp(ndimage.map_coordinates(g, [CI, CJ], order=1, mode="nearest"))
    # deprem fayları (20 Aralık, sahibi görselle "D"): levha sınırı terimine kıtasal sınır fayları ve dağ önü fayları eklenir
    _Y.ekle("maden")
    import maden
    z = maden.oku()[-1]
    AF = AY["deprem_fay"]
    Fs = KR.sinir_faylari(P, AF)
    Fk, ek = KR.kenar_faylari(z[::2, ::2], kara[::2, ::2], flat[::2], flon[::2], P, AF)
    print("sınır fayı noktası %d, dağ önü fayı noktası %d" % (len(Fs), len(Fk)), flush=True)
    D = D + KR.fay_terim(lat, lon, Fs, AF) + KR.fay_terim(lat, lon, Fk, AF)
    dc = (np.digitize(ince(D), AF["esik"]) + 1).astype(np.uint8)
    # çizilecek fay izleri: dağ önü fayları (ince ızgarada) ve fay sayılan sınırlar (denizde de)
    fay_kenar = np.zeros(kara.shape, bool)
    ei, ej = np.where(ek)
    fay_kenar[np.minimum(2 * ei, H - 1), np.minimum(2 * ej, W - 1)] = True
    fay_kenar = ndimage.binary_dilation(fay_kenar, np.ones((2, 2), bool)) & kara
    fay_sinir = np.zeros(kara.shape, bool)
    q = P[np.isin(P[:, 4], [KR.SINIF.index(c_) for c_ in FAY_CIZ])]
    for t_ in np.linspace(-0.5, 0.5, 5):        # sınır noktaları ~10 km arayla: aralarını doldur
        qi = ((B[3] - (q[:, 1] + t_ * q[:, 6] * q[:, 2] / 111.2 / 111.2)) / (B[3] - B[1]) * H).astype(int)
        qj = ((q[:, 0] + t_ * q[:, 5] * q[:, 2] / 111.2 / 111.2 / np.cos(np.radians(q[:, 1])) - B[0]) / (B[2] - B[0]) * W).astype(int)
        ok = (qi >= 0) & (qi < H) & (qj >= 0) & (qj < W)
        fay_sinir[qi[ok], qj[ok]] = True
    fay_sinir = ndimage.binary_dilation(fay_sinir, np.ones((2, 2), bool))
    # volkan: modelin yayı ya da sahibin volkanları (gözlenen volkan gibi), hangisi yüksekse
    vc = np.maximum(np.digitize(ince(Vm), AY["volkan"]["esik"]),
                    np.digitize(ince(Ov + 1e-9), KR.VOLKAN_GOZLEM_ESIK)).astype(np.uint8)
    # tsunami: kaba ızgarada okyanusa komşu kara hücreleri; yol denetimi kaba karayla (kesit dışı deniz)
    kf = np.zeros(kk.shape); kn = np.zeros(kk.shape)
    np.add.at(kf, (ki[:, None].repeat(W, 1), kj[None, :].repeat(H, 0)), kara)
    np.add.at(kn, (ki[:, None].repeat(W, 1), kj[None, :].repeat(H, 0)), 1)
    kkara = kf > 0.5 * np.maximum(kn, 1)
    lab, _ = ndimage.label(~kkara)
    kenar = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    okyanus = np.isin(lab, list(kenar))
    kiyi = kkara & ndimage.binary_dilation(okyanus, np.ones((3, 3), bool))
    ti, tj = np.where(kiyi)

    def kara_mi(la, lo):
        r_ = ((B[3] - la) / KABA).astype(int); q_ = ((lo - B[0]) / KABA).astype(int)
        icinde = (r_ >= 0) & (r_ < kk.shape[0]) & (q_ >= 0) & (q_ < kk.shape[1])
        out = np.zeros(len(la), bool)
        out[icinde] = kkara[r_[icinde], q_[icinde]]
        return out
    T = KR.TsunamiCiftler(klat[ti], klon[tj], KR.tsunami_kaynak(P), kara_mi)
    tk = np.zeros(kk.shape, np.uint8)
    tk[ti, tj] = np.digitize(KR.tsunami_ham(T, AY["tsunami"]), AY["tsunami"]["esik"])
    # ince ızgara: okyanusa komşu kara pikseli ve TSUNAMI_ICERI_KM içindeki alçak kara, en yakın kaba kıyı hücresinin sınıfı
    okf = okyanus[ki][:, kj] & ~kara
    px_km = (B[3] - B[1]) / H * 111.2
    dkiyi = ndimage.distance_transform_edt(~okf) * px_km
    _, (pi, pj) = ndimage.distance_transform_edt(~kiyi, return_indices=True)
    tc = tk[pi, pj][ki][:, kj]
    tc[~(kara & ((dkiyi <= px_km * 1.5) | ((dkiyi <= TSUNAMI_ICERI_KM) & (z < TSUNAMI_ALCAK_M))))] = 0
    dc[~kara] = 0; vc[~kara] = 0
    # nehir taşkını: su.json'un ince nehirleri debileriyle (data/su.json, 0,01° fark kodlu, tepe başına 10·log10 Q)
    nc = taskin_sinif(AY["taskin"], flat, flon, kara, z) if "taskin" in AY else np.zeros_like(dc)
    yc = yangin_sinif(AY["yangin"], flat, flon, kara) if "yangin" in AY else np.zeros_like(dc)
    _Y.ekle("kaya")
    hc = heyelan_sinif(AY["heyelan"], flat, flon, kara, z, V, P) if "heyelan" in AY else np.zeros_like(dc)
    gc = cig_sinif(flat, flon, kara, z)
    sc = sel_sinif(flat, flon, kara, z)
    fc = firtina_sinif(AY["firtina"], flat, flon, kara) if "firtina" in AY else np.zeros_like(dc)
    rc = tropik_sinif(AY["tropik"], flat, flon, kara, dkiyi) if "tropik" in AY else np.zeros_like(dc)
    kp = kara & (dkiyi <= px_km * 1.5)       # okyanus kıyısı pikselleri: tsunami payı kıyı uzunluğuna göre de verilir
    wk = np.cos(np.radians(flat))[:, None] * kp
    kiyi_pay = {int(k): round(float(wk[tc == k].sum() / wk.sum()), 4) for k in range(6)}
    w = np.cos(np.radians(flat))[:, None] * np.ones(W)
    pay = lambda c, ks: {int(k): round(float(w[kara & (c == k)].sum() / w[kara].sum()), 4) for k in ks}
    S = dict(deprem=dc, volkan=vc, tsunami=tc, heyelan=hc + kara, cig=gc, taskin=nc, sel=sc, tropik=rc, firtina=fc, yangin=yc)
    for a in S.values():
        a[~kara] = 0
    np.savez_compressed(os.path.join(BURASI, "_siniflar.npz"), **S)  # izlenmez
    J = yaz(S, kara, flat, B, AY, kiyi_pay, fay_kenar, fay_sinir)
    print(json.dumps({k: v["pay"] for k, v in J["tehlikeler"].items()}, ensure_ascii=False))
    print("birleşik", json.dumps(J["birlesik"]["pay"], ensure_ascii=False))
    print("%.0f sn" % (time.time() - t0))


if __name__ == "__main__":
    main()
