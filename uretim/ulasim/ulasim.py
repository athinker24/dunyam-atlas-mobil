# -*- coding: utf-8 -*-
"""Dünyam ulaşım katmanı (20 Aralık; sahibi: "Başla"; kararlar belge/arastirma/ULASIM.md §6.1).

    python uretim/ulasim/ulasim.py        # ~3 dk; önce gercek/uret/ulasim_ayar.py (ayar.json), kaya, bitki, gorunum, su

Uygulama konan noktalar arasındaki yolu telefonda kendisi hesaplar (app.js, ulasim
bölümü); bu betik onun okuduğu hücre özelliklerini 1/8° ızgarada üretir, aynı kuralla doğal koridorları önceden
hesaplar. Kurallar kural.py'de (Python) ve app.js'te (aynı formüller); data/ulasim.json'daki "denetim" süreleri
uygulama testinde JS hesabıyla karşılaştırılır.

Çıktılar (atlas bölgesi, satır kuzeyden, 1/8° hücre):
  data/ulasim_a.png  R = sınıf (kural.SINIF), G = eğim çarpanı x 255, B = nehir akış yönü (0 yok, 1-8: K, KD, D, ...)
  data/ulasim_b.png  24 bit: bit m (0-11) = ıslak ay (yağış >= ISLAK_MM), bit 12+m = karlı ay
  data/ulasim_c.png  R, G 12 bit: kara hücresinde su donuk değil (aylık sıcaklık >= DON_C; nehir kenarı iki ucunda da
                     açık olmalı); su hücresinde (deniz, göl) açık ay (buzsuz). B = nehir debisi sınıfı (0 yok; 1 >= 100,
                     2 >= 600, 3 >= 2000 m³/s yıllık)
  data/ulasim_koridor.png  L, doğal koridor yoğunluğu (yaya, yılın her ayı)
  data/ulasim.json   ızgara, kurallar, sınıf adları ve payları, nehir ağı özeti, denetim
  data/ulasim_nehir.json  nehir ağı (nehir_ag): tekne kolun kendi hücre sırasıyla gider; akış hızı ve tekne hızı aylık,
                     uygulamada ve kural.Hucreler.nehir_kenar'da aynı formülle
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import kural as KR  # noqa: E402


def izgara():
    R = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
    B = R["bounds"]
    W = int(round((B[2] - B[0]) / KR.ADIM)); H = int(round((B[3] - B[1]) / KR.ADIM))
    dx = (B[2] - B[0]) / W; dy = (B[3] - B[1]) / H
    lat = B[3] - (np.arange(H) + 0.5) * dy; lon = B[0] + (np.arange(W) + 0.5) * dx
    return R, B, H, W, lat, lon


def hucre(B, H, W, la, lo):
    i = np.floor((B[3] - la) / (B[3] - B[1]) * H).astype(int); j = np.floor((lo - B[0]) / (B[2] - B[0]) * W).astype(int)
    ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
    return i, j, ok


def kesit_izgara(K, h, w):
    return K[3] - (np.arange(h) + 0.5) * (K[3] - K[1]) / h, K[0] + (np.arange(w) + 0.5) * (K[2] - K[0]) / w


def main():
    t0 = time.time()
    AY = json.load(open(os.path.join(BURASI, "ayar.json"), encoding="utf-8"))
    R, B, H, W, lat, lon = izgara()
    N = H * W
    print("ızgara %d x %d" % (W, H), flush=True)

    # --- kara ve yükseklik (kaya ızgarası, ~0,033°) ---
    _Y.ekle("maden")
    import maden
    KJ, flat, flon, _, _, _, fkara, z = maden.oku()
    fi, fj, fok = hucre(B, H, W, flat[:, None].repeat(len(flon), 1), flon[None, :].repeat(len(flat), 0))
    idx = np.where(fok, fi * W + fj, N)
    say = np.bincount(idx.ravel(), minlength=N + 1)[:N]
    karasay = np.bincount(idx.ravel(), weights=fkara.ravel(), minlength=N + 1)[:N]
    kara = (karasay >= 0.5 * np.maximum(say, 1)) & (say > 0)
    # eğim: Tobler'in iki yönlü ortalaması, düzlüğe göre; hücrenin kara piksellerinin ortalaması
    dyk = (flat[0] - flat[1]) * 111.2e3
    dxk = (flon[1] - flon[0]) * 111.2e3 * np.cos(np.radians(flat))[:, None]
    gy, gx = np.gradient(z, axis=0), np.gradient(z, axis=1)
    s = np.hypot(gy / dyk, gx / dxk)
    f = np.minimum(KR.tobler_cift(AY["egim_olcek"] * s), 1.0)     # ölçek gerçek Dünya'da (ulasim_ayar.egim_olcek)
    egim = np.bincount(idx.ravel(), weights=(f * fkara).ravel(), minlength=N + 1)[:N] / np.maximum(karasay, 1)
    egim = np.where(kara, egim, 1.0)
    del gy, gx, s, f

    # --- örtü sınıfı (görünüm türleri ızgarası) ---
    GJ = json.load(open(os.path.join(_Y.DATA, "gorunum.json"), encoding="utf-8"))
    GV = np.array(Image.open(os.path.join(_Y.DATA, "gorunum_veri.png")))
    gla, glo = kesit_izgara(GJ["kesit"], *GV.shape[:2])
    tur = GV[..., 0].astype(int); yapi = GV[..., 1].astype(int) % 8
    kod = {v["kod"]: int(k) for k, v in GJ["turler"].items()}
    sin = np.zeros(tur.shape, np.uint8)
    sin[np.isin(yapi, (4, 5, 6))] = KR.SINIF_KOD["acik"]
    sin[np.isin(yapi, (1, 2, 3))] = KR.SINIF_KOD["kapali"]
    sin[yapi == 7] = KR.SINIF_KOD["ciplak"]
    sin[tur == kod["tuzla"]] = KR.SINIF_KOD["acik"]
    sin[tur == kod["erg"]] = KR.SINIF_KOD["kum"]
    sin[np.isin(tur, [kod[k] for k in ("turbalik", "bataklik", "mangrov", "delta")])] = KR.SINIF_KOD["sulak"]
    sin[tur == kod["buz"]] = KR.SINIF_KOD["buz"]
    sin[tur == 0] = 0
    gi, gj, gok = hucre(B, H, W, gla[:, None].repeat(len(glo), 1), glo[None, :].repeat(len(gla), 0))
    gidx = np.where(gok & (sin > 0), gi * W + gj, N)
    sayac = np.zeros((len(KR.SINIF), N + 1))
    for k in range(2, len(KR.SINIF)):
        sayac[k] = np.bincount(gidx.ravel(), weights=(sin == k).ravel(), minlength=N + 1)
    sinif = np.argmax(sayac[:, :N], 0).astype(np.uint8)
    # görünüm kesitinin dışında kalan kara (yok denecek kadar az): açık sayılır
    sinif[kara & (sinif < 2)] = KR.SINIF_KOD["acik"]

    # --- göller ---
    S = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
    F = 4
    im = Image.new("L", (W * F, H * F), 0); dr = ImageDraw.Draw(im)
    for g in S["goller"]:
        for c in g["c"]:
            xy = np.cumsum(np.asarray(c, float).reshape(-1, 2), 0) / 100
            px = (xy[:, 0] - B[0]) / (B[2] - B[0]) * W * F; py = (B[3] - xy[:, 1]) / (B[3] - B[1]) * H * F
            dr.polygon(list(zip(px, py)), fill=255)
    ort = np.asarray(im).reshape(H, F, W, F).mean((1, 3))
    gol = (ort >= 127.5).ravel()
    # yarım hücreden küçük kalan göl de kaybolmasın (tekne göle girebilsin): en çok kapladığı hücre göl (21 Aralık; önce
    # 65 gölden biri, 292 km², ızgarada yoktu)
    for g in S["goller"]:
        im1 = Image.new("L", (W * F, H * F), 0); d1 = ImageDraw.Draw(im1)
        for c in g["c"]:
            xy = np.cumsum(np.asarray(c, float).reshape(-1, 2), 0) / 100
            d1.polygon(list(zip((xy[:, 0] - B[0]) / (B[2] - B[0]) * W * F, (B[3] - xy[:, 1]) / (B[3] - B[1]) * H * F)), fill=255)
        o1 = np.asarray(im1).reshape(H, F, W, F).mean((1, 3)).ravel()
        if o1.max() > 0 and not gol[o1 > 0].any():
            gol[int(o1.argmax())] = True
    gol &= kara | ndimage_komsu(kara.reshape(H, W)).ravel()
    kara &= ~gol
    sinif[~kara] = 0
    sinif[gol] = KR.SINIF_KOD["gol"]

    # --- iklim: aylık yağış ve sıcaklık (0,25°), kar (doku ızgarası) ---
    d = np.load(_Y.U("buzul", "_iklim_bugun025.npz"))
    ci = np.clip(np.round((d["lat"][0] - lat) / (d["lat"][0] - d["lat"][1])).astype(int), 0, len(d["lat"]) - 1)
    cj = np.clip(np.round((lon - d["lon"][0]) / (d["lon"][1] - d["lon"][0])).astype(int), 0, len(d["lon"]) - 1)
    P = d["P"][:, ci][:, :, cj].reshape(12, N); T = d["T"][:, ci][:, :, cj].reshape(12, N)
    islak = P >= KR.ISLAK_MM
    karli = np.zeros((12, N), bool)
    kh, kw = R["doku"]["h"], R["doku"]["w"]
    kla, klo = kesit_izgara(B, kh, kw)
    ki, kj, kok = hucre(B, H, W, kla[:, None].repeat(kw, 1), klo[None, :].repeat(kh, 0))
    kidx = np.where(kok, ki * W + kj, N).ravel()
    ksay = np.bincount(kidx, minlength=N + 1)[:N]
    for m in range(12):
        k = np.array(Image.open(os.path.join(_Y.DATA, "kar_%02d.png" % (m + 1)))).ravel()
        karli[m] = np.bincount(kidx, weights=(k >= KR.KAR_ESIK_BAYT), minlength=N + 1)[:N] >= 0.5 * np.maximum(ksay, 1)

    # --- nehirler: 0,01° örnekler, akış yönü ve aylık debi ---
    nyon = np.zeros(N, np.uint8); nQ = np.zeros(N); nQay = np.zeros((12, N))
    for n in S["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), 0) / 100
        q = 10 ** (np.asarray(n["q"], float) / 10)
        r = np.asarray(n.get("r") or [100] * 12, float) / 100
        for a in range(len(xy) - 1):
            m_ = max(2, int(np.hypot(*(xy[a + 1] - xy[a])) / 0.01) + 1)
            t = np.linspace(0, 1, m_, endpoint=False)
            x = xy[a, 0] + t * (xy[a + 1, 0] - xy[a, 0]); y = xy[a, 1] + t * (xy[a + 1, 1] - xy[a, 1])
            ii, jj, ok = hucre(B, H, W, y, x)
            c = (ii * W + jj)[ok]
            qa = max(q[a], q[min(a + 1, len(q) - 1)])
            dog = (xy[a + 1, 0] - xy[a, 0]) * np.cos(np.radians(xy[a, 1])); kuz = xy[a + 1, 1] - xy[a, 1]
            yon = int(np.round((np.degrees(np.arctan2(dog, kuz)) % 360) / 45)) % 8 + 1
            yeni = c[qa > nQ[c]]
            nQ[yeni] = qa; nyon[yeni] = yon; nQay[:, yeni] = qa * r[:, None]
    nyon[~kara] = 0; nQ[~kara] = 0
    gez = (T >= KR.DON_C) & kara[None]       # karada bit: su donuk değil (nehir kenarı iki ucunda da açık olmalı)
    nsinif = np.digitize(nQ, [KR.NEHIR_Q, 600, 2000]).astype(np.uint8)

    # --- su: deniz buzu (motorun aylık deniz yüzeyi sıcaklığı), göl donması (hava sıcaklığı) ---
    Dl = R["dolasim"]
    dimg = np.asarray(Image.open(os.path.join(_Y.DATA, "dolasim.png"))).astype(float).reshape(12, Dl["h"], Dl["w"], 3)
    bi = np.clip(((B[3] - lat) / ((B[3] - B[1]) / R["h"] * Dl["blok"])).astype(int), 0, Dl["h"] - 1)
    bj = np.clip(((lon - B[0]) / ((B[2] - B[0]) / R["w"] * Dl["blok"])).astype(int), 0, Dl["w"] - 1)
    sst = (Dl["sst_lo"] + (dimg[..., 2] - 1) / 254 * (Dl["sst_hi"] - Dl["sst_lo"]))[:, bi][:, :, bj].reshape(12, N)
    su = ~kara
    acik = np.where(gol.ravel()[None], T >= KR.DON_C, sst >= AY["deniz"]["buz_sst"]) & su[None]

    # --- yaz ---
    a = np.stack([sinif.reshape(H, W), np.round(np.clip(egim, 0, 1) * 255).astype(np.uint8).reshape(H, W),
                  nyon.reshape(H, W)], -1)
    Image.fromarray(a).save(os.path.join(_Y.DATA, "ulasim_a.png"), optimize=True)
    bit = np.zeros(N, np.uint32)
    for m in range(12):
        bit |= islak[m].astype(np.uint32) << m
        bit |= (karli[m] & kara).astype(np.uint32) << (12 + m)
    b = np.stack([(bit >> 16) & 255, (bit >> 8) & 255, bit & 255], -1).astype(np.uint8).reshape(H, W, 3)
    Image.fromarray(b).save(os.path.join(_Y.DATA, "ulasim_b.png"), optimize=True)
    bit2 = np.zeros(N, np.uint32)
    for m in range(12):
        bit2 |= (np.where(kara, gez[m], acik[m])).astype(np.uint32) << m
    c = np.stack([(bit2 >> 8) & 255, bit2 & 255, nsinif], -1).astype(np.uint8).reshape(H, W, 3)
    Image.fromarray(c).save(os.path.join(_Y.DATA, "ulasim_c.png"), optimize=True)

    # --- nehir ağı: kolun kendi çizgisi boyunca hücreden hücreye ---
    def zbul(la, lo):
        i = np.clip(np.round((flat[0] - la) / (flat[0] - flat[1])).astype(int), 0, len(flat) - 1)
        j = np.clip(np.round((lo - flon[0]) / (flon[1] - flon[0])).astype(int), 0, len(flon) - 1)
        return z[i, j].astype(float)
    NE = nehir_ag(S, B, H, W, lat, lon, zbul, sinif)
    print("nehir ağı: %d düğüm, %d kenar, %d su bağı" % (len(NE["hucre"]), len(NE["a"]), len(NE["bag"])), flush=True)

    # --- Python hesabı (kural.Hucreler) aynı PNG'lerden: JS ile aynı girdi ---
    Hc = KR.Hucreler.oku(_Y.DATA, R)
    Hc.nehir = NE
    w_ = np.cos(np.radians(lat))[:, None].repeat(W, 1).ravel()
    pay = {KR.SINIF[k]: round(float(w_[(sinif == k) & kara].sum() / w_[kara].sum()), 4) for k in range(2, len(KR.SINIF))}
    print("sınıf payları (alan)", pay, flush=True)
    kor, kor_bilgi = koridor(Hc, kara, w_)
    Image.fromarray(kor).save(os.path.join(_Y.DATA, "ulasim_koridor.png"), optimize=True)
    den = denetim(Hc, kara)
    J = {"ne": "Dünyam ulaşımı (uretim/ulasim/ulasim.py); yöntem uretim/ulasim/README.md",
         "izgara": {"w": W, "h": H, "bounds": B, "adim": KR.ADIM},
         "kodlar": "ulasim_a.png R sınıf, G eğim x 255, B nehir yönü (0 yok, 1-8 K'den saat yönünde 45°); ulasim_b.png 24 bit "
                   "(bit m ıslak ay, 12+m karlı ay; R en anlamlı bayt); ulasim_c.png R, G 12 bit (karada su donuk değil, "
                   "suda buzsuz), B nehir debi sınıfı; ulasim_koridor.png L koridor yoğunluğu. ulasim_nehir.json: kol kenarları akış "
                   "yönünde a -> b (nehir düğümü; hucre[a] ızgara hücresi), km x100, q yıllık debi m³/s, s eğim x1e6, kol su.json "
                   "sırası, u0 u1 çizgideki yer (köşe sırası x100), rejim kolun aylık debi yüzdesi; bag [düğüm, su hücresi, "
                   "km x100, yön x1000]",
         "kurallar": KR.kurallar_json(AY), "nehir_bilgi": nehir_bilgi(NE), "sinif_pay": pay, "koridor": kor_bilgi, "denetim": den,
         "kaynak": AY.get("sinama", {})}
    json.dump(J, open(os.path.join(_Y.DATA, "ulasim.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    # nehir ağı ayrı dosyada: uygulama yalnız ulaşım katmanı açılınca indirir (~1 MB, sıkıştırılmış ~0,4 MB)
    json.dump(NE, open(os.path.join(_Y.DATA, "ulasim_nehir.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print("bitti %.0f sn" % (time.time() - t0))


def nehir_profil(yay, zz):
    """Kolun akış yönünde azalan yükseklik profili. İnce yükseklik nehir boyunca basamaklıdır (900 m dolayında ~20 m
    adımlar): ham profilden pencereyle eğim alınca kenarların çoğu sıfır, basamakta bir kenar dik çıkıyordu (örnek kol:
    2.800 km'de 40 m düşen yayla nehri, 50 km pencerede 0 ile 4e-4 arası testere dişi). Önce çukur ve tümsek düzlenir
    (yukarıdan aşağı en düşük ile aşağıdan yukarı en yüksek yüksekliğin ortası), sonra her düz basamağın ortası bir
    düğüm sayılıp düğümler arası doğrusal: basamaklar eğime yayılır, gerçek düşüşler (yayladan ovaya iniş) kalır."""
    zm = (np.minimum.accumulate(zz) + np.maximum.accumulate(zz[::-1])[::-1]) / 2
    if len(zm) < 3:
        return zm
    deg = np.flatnonzero(np.diff(zm) != 0)
    bas = np.r_[0, deg + 1]; son = np.r_[deg, len(zm) - 1]
    return np.interp(yay, (yay[bas] + yay[son]) / 2, zm[bas])


def nehir_ag(S, B, H, W, lat, lon, zbul, sinif, pencere_km=20.0):
    """su.json kollarından nehir düğümleri ve kenarları. Kol 0,01° adımla örneklenir; örnek yeni bir 1/8° hücreye
    girince önceki hücreden bu hücreye akış yönünde bir kenar. Kenarın km'si çizginin o hücredeki boyu (kıvrımlarıyla),
    debisi kenarın ortasında köşe debilerinden (log doğrusal), eğimi kolun yükseklik profilinden pencere_km boyunca.
    Profil (nehir_profil) ince arazinin çukurlarını ve basamaklarını düzler; düz basamakta eğim NEHIR_EGIM_ALT. Kolların ucu (ağız) çevresindeki göl ve deniz hücrelerine, başı (göl çıkışı) göle bağlanır.
    Aynı hücre çifti iki kolda varsa debisi büyük olan kalır."""
    dugum = {}; hucreler = []; kenar = {}; bag = {}
    def dug(c):
        if c not in dugum:
            dugum[c] = len(hucreler); hucreler.append(int(c))
        return dugum[c]
    rejim = []
    for k, n in enumerate(S["nehirler"]):
        rejim.append(n.get("r"))
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), 0) / 100
        m = len(xy)
        if m < 2:
            continue
        ql = np.asarray(n["q"], float) / 10.0
        seg = np.hypot(np.diff(xy[:, 0]) * np.cos(np.radians((xy[1:, 1] + xy[:-1, 1]) / 2)), np.diff(xy[:, 1])) * 111.2
        yay = np.r_[0.0, np.cumsum(seg)]
        zm = nehir_profil(yay, zbul(xy[:, 1], xy[:, 0]))
        us = np.concatenate([a + np.linspace(0, 1, max(2, int(np.hypot(*(xy[a + 1] - xy[a])) / 0.01) + 1), endpoint=False)
                             for a in range(m - 1)] + [np.array([m - 1.0])])
        x = np.interp(us, np.arange(m), xy[:, 0]); y = np.interp(us, np.arange(m), xy[:, 1])
        ii, jj, ok = hucre(B, H, W, y, x)
        us, c = us[ok], (ii * W + jj)[ok]
        if len(c) == 0:
            continue
        yeni = np.r_[0, np.flatnonzero(c[1:] != c[:-1]) + 1]
        for t in range(len(yeni) - 1):
            A, Bc = int(c[yeni[t]]), int(c[yeni[t + 1]])
            u0, u1 = us[yeni[t]], us[yeni[t + 1]]
            y0, y1 = np.interp([u0, u1], np.arange(m), yay)
            ym = (y0 + y1) / 2
            lo_, hi_ = max(ym - pencere_km / 2, 0.0), min(ym + pencere_km / 2, yay[-1])
            za, zb = np.interp([lo_, hi_], yay, zm)
            sl = max(za - zb, 0.0) / (hi_ - lo_ + 1e-9) / 1000.0
            Q = 10 ** np.interp((u0 + u1) / 2, np.arange(m), ql)
            key = (dug(A), dug(Bc))
            if key not in kenar or kenar[key][1] < Q:
                kenar[key] = [y1 - y0, Q, sl, k, u0, u1]
        # ağız: son hücrenin çevresindeki göl ve deniz; baş: yalnız göl (göl çıkışı)
        for uc, sinir in ((int(c[-1]), (0, 1)), (int(c[0]), (1,))):
            ui, uj = divmod(uc, W)
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    i2, j2 = ui + di, uj + dj
                    if 0 <= i2 < H and 0 <= j2 < W and sinif[i2 * W + j2] in sinir:
                        la = np.radians((lat[ui] + lat[i2]) / 2)
                        ku = (lat[i2] - lat[ui]) * 111.2; do = (lon[j2] - lon[uj]) * 111.2 * np.cos(la)
                        bag[(dug(uc), i2 * W + j2)] = (int(round(np.hypot(ku, do) * 100)),
                                                         int(round((np.arctan2(do, ku) % (2 * np.pi)) * 1000)))
    K = list(kenar.items())
    return {"hucre": hucreler, "a": [k[0] for k, _ in K], "b": [k[1] for k, _ in K],
            "km": [int(round(v[0] * 100)) for _, v in K], "q": [int(round(v[1])) for _, v in K],
            "s": [int(round(v[2] * 1e6)) for _, v in K], "kol": [v[3] for _, v in K],
            "u0": [int(round(v[4] * 100)) for _, v in K], "u1": [int(round(v[5] * 100)) for _, v in K],
            "rejim": rejim, "bag": [[a, w_, km_, yn] for (a, w_), (km_, yn) in bag.items()]}


def nehir_bilgi(NE):
    """Kenarların km ağırlıklı akış hızı ve tekne hızı dağılımı (yıllık debiyle)."""
    km = np.asarray(NE["km"]) / 100; Q = np.asarray(NE["q"], float); S_ = np.asarray(NE["s"]) / 1e6
    gez = Q >= KR.NEHIR_Q
    u = KR.akis_hizi(Q, S_)
    p = lambda v, w: [float("%.3g" % x) for x in np.interp([0.1, 0.5, 0.9], np.cumsum(w[np.argsort(v)]) / w.sum(), np.sort(v))]
    acik = gez & (u <= KR.NEHIR_V_UST)
    return {"kenar": len(km), "km": round(float(km.sum())), "gezilir_km": round(float(km[acik].sum())),
            "caglayan_km": round(float(km[gez & (u > KR.NEHIR_V_UST)].sum())),
            "akis_ms_p10_50_90": p(u[acik], km[acik]), "egim_p10_50_90": p(S_[acik], km[acik]),
            "asagi_kmgun_p10_50_90": p(KR.tekne_kmgun(u[acik], True), km[acik]),
            "yukari_kmgun_p10_50_90": p(KR.tekne_kmgun(u[acik], False), km[acik])}


def ndimage_komsu(m):
    from scipy import ndimage
    return ndimage.binary_dilation(m, np.ones((3, 3), bool))


def koridor(Hc, kara, w_):
    """Doğal koridorlar: karada rastgele KORIDOR_KAYNAK nokta (alan ağırlıklı). Birbirine KORIDOR_KM'den yakın her nokta
    çifti için en ucuz koridor (Pinto ve Keitt 2009): d_a(x) + d_b(x) <= (1 + KORIDOR_PAY) x d_ab olan hücreler. Hücrenin
    değeri, içinden koridor geçen çift sayısı. Tek yol saymak düz arazide eşit maliyetli yolların keyfi seçimini
    çiziyordu (ızgara çizgileri). Süre: yaya, Ocak, Nisan, Temmuz ve Ekim kenar sürelerinin ortalaması. Gerçek yolların
    yeri değil, yatkınlık (ULASIM.md §4)."""
    from scipy.sparse.csgraph import dijkstra
    H, W = Hc.H, Hc.W
    rng = np.random.default_rng(11)
    ks = np.flatnonzero(kara)
    k = rng.choice(ks, KR.KORIDOR_KAYNAK, replace=False, p=w_[ks] / w_[ks].sum())
    ki, kj = np.divmod(k, W)
    la = np.radians(Hc.lat[ki]); lo = np.radians(Hc.lon[kj])
    xyz = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    yakin = (xyz @ xyz.T) >= np.cos(KR.KORIDOR_KM / KR.R_KM)
    G = sum(Hc.graf("yaya", ay) for ay in (0, 3, 6, 9)) / 4.0
    D = np.zeros((len(k), len(ks)), np.float32)
    for a in range(0, len(k), 25):
        D[a:a + 25] = dijkstra(G, directed=True, indices=k[a:a + 25])[:, ks]
    yer = np.searchsorted(ks, k)
    toplam = np.zeros(len(ks))
    ciftler = 0
    for a in range(len(k)):
        for b in np.flatnonzero(yakin[a] & (np.arange(len(k)) > a)):
            dab = D[a, yer[b]]
            if not np.isfinite(dab):
                continue
            toplam += (D[a] + D[b]) <= (1 + KR.KORIDOR_PAY) * dab
            ciftler += 1
    y = np.zeros(H * W)
    y[ks] = toplam
    ust = float(np.percentile(toplam, 99.5))
    L = np.round(np.clip(y / max(ust, 1e-6), 0, 1) * 255).astype(np.uint8).reshape(H, W)
    return L, {"kaynak": int(len(k)), "cift": int(ciftler), "km": KR.KORIDOR_KM, "pay": KR.KORIDOR_PAY,
               "aylar": [1, 4, 7, 10], "olcek": "çift sayısı / %%99,5 değeri (%.0f çift)" % ust}


def denetim(Hc, kara):
    """Uygulama testinin JS ile karşılaştıracağı süreler: birkaç kaynaktan araç ve ay başına birkaç hedefe gün."""
    rng = np.random.default_rng(3)
    k = np.flatnonzero(kara)
    out = []
    for arac in KR.ARACLAR:
        for ay in (0, 6):
            G = Hc.graf(arac, ay)
            from scipy.sparse.csgraph import dijkstra
            a = int(rng.choice(k))
            d = dijkstra(G, directed=True, indices=a)
            ok = np.flatnonzero(np.isfinite(d))
            for h in rng.choice(ok, 4, replace=False):
                out.append({"arac": arac, "ay": ay, "kaynak": a, "hedef": int(h), "gun": round(float(d[h]), 4)})
            if arac == "su" and Hc.nehir:
                # en çok kenarlı kol boyunca: baştan aşağı ve ağza yakın yerden yukarı (tekne kenarları, biniş, göl bağı)
                NE = Hc.nehir; kol = np.asarray(NE["kol"]); kk = np.bincount(kol).argmax()
                e = np.flatnonzero(kol == kk); e = e[np.argsort(np.asarray(NE["u0"])[e])]
                hc = np.asarray(NE["hucre"]); yol = [int(hc[NE["a"][x]]) for x in e]
                yol = [c for c in yol if kara[c]]
                for bas, hedef in ((yol[0], yol[len(yol) // 4::max(1, len(yol) // 4)][:4]), (yol[-1], yol[:3 * len(yol) // 4:max(1, len(yol) // 4)][:4])):
                    d = dijkstra(G, directed=True, indices=bas)
                    for h in hedef:
                        if np.isfinite(d[h]):
                            out.append({"arac": arac, "ay": ay, "kaynak": int(bas), "hedef": int(h), "gun": round(float(d[h]), 4)})
    return out


if __name__ == "__main__":
    main()
