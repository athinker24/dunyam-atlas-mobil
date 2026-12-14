"""Deniz derinliği (batimetri) (3 Aralık, sahibi: "deniz derinlik ile birlikte"; sonra "batimetri heightmapte var").

BİRİNCİL KAYNAK sahibin 16k Merak haritası (`haritadan`): deniz seviyesinin (16k grisi 15.000) altındaki
gri, karadaki ölçekle metreye. Aşağıdaki tektonik model yalnız 16k ya da kayıt yoksa kullanılır
(ilk sürüm; o gün haritadaki deniz tabanı fark edilmemişti).

    python uretim/tektonik/derinlik.py      # data/derinlik.png; ~30 sn

Sahibin haritalarında deniz tabanı YOK: tuvalde okyanus tek değer, 16k Merak haritasında düz bir
zemin ve editör fırça izleri. Derinlik bu yüzden levha modelinden kurulur; bölgeye özel elle bir
şey konmaz (CLAUDE.md §6.1). Üç kural, hepsi Dünya'da ölçülmüş bağıntılar:

1. Okyanus tabanı yaşla çöker (levha soğuması). Yaş = en yakın okyanus sırtına (OSR) uzaklık /
   o sırtın yarı açılma hızı (sinirlar.geojson 'yaklasma', eksi = açılma; cm/yıl = 10 km/My).
   Derinlik GDH1 (Stein ve Stein 1992): t < 20 My: 2600 + 365·√t; t ≥ 20: 5651 − 2473·e^(−0,0278 t).
   Sırt tepesi ~2,6 km, 100 My'lık taban ~5,5 km.
2. Kıta kenarı: kıyıdan sahanlık kırığına kadar 20 → 140 m (sahanlık; Dünya'da kırık ortalama
   ~130-140 m). Genişlik kıyının ~100 km çevresindeki kara yüksekliğinden: alçak kıyı ovası denizin
   altında sürer (~250 km), dağlık kıyıda ~25 km; dalma-batma kıyısında %70 daha dar; geniş ölçekli
   ±%40 düzensizlik. Kırıktan sonra kıta yamacı ~100 km'de okyanus tabanına iner.
3. Hendek: dalma-batma ve okyanusal yakınsama sınırlarında (SUB, OCB) taban ~40 km genişlikte
   yakınsama hızıyla orantılı derinleşir (en çok +3 km; Dünya'da hendekler 7-11 km).

Ayrıca ±120 m'lik çok ölçekli "abisal tepe" pürüzü (belirlenimci tohum): kabartma gölgesinde
taban dümdüz durmasın. Kaba bir model: kıta içi denizlerde sırt yoksa taban yaşlı okyanus
derinliğine iner (Akdeniz 1,5 km ortalama, 5 km en derin; burada geniş iç havzalar ~5 km olabilir).

Çıktı: data/derinlik.png, RGB, harita dokusunun kutusunda yarı çözünürlükte (~0,066°); R = 255 · √(derinlik
/ 7000 m) (karada 0), G = taban gölgesi (128 nötr), B boş. Kutunun kenarında abisal derinliğe yaklaşır. Uygulama Gerçek Dünya'nın deniz renkleriyle boyar.
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
EN_DERIN = 7000.0
TOHUM = 1492


def birim(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def km(kiris):
    return 2 * 6371.0 * np.arcsin(np.clip(kiris / 2, 0, 1))


def sik(coords, adim=0.08):
    """LineString noktalarını ~adim derece aralıkla sıklaştırır."""
    out = []
    for (x0, y0), (x1, y1) in zip(coords[:-1], coords[1:]):
        n = max(1, int(np.hypot(x1 - x0, y1 - y0) / adim))
        t = np.arange(n) / n
        out += list(zip(y0 + (y1 - y0) * t, x0 + (x1 - x0) * t))
    out.append((coords[-1][1], coords[-1][0]))
    return out


def gdh1(t):
    t = np.maximum(t, 0)
    return np.where(t < 20, 2600 + 365 * np.sqrt(t), 5651 - 2473 * np.exp(-0.0278 * t))


def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


ANA_16K = os.path.join(_Y.GIRDI, "dunyam_ana_16k.png")
KAYIT = os.path.join(_Y.GIRDI, "tektonik", "kayit.json")
DENIZ_16K = 15000.0                       # 16k'da deniz seviyesi grisi (kara eşiği; kayıt IoU 0,99)
M_GRI = 1.0702 * 5500.0 / (65535.0 - 11934.0)   # m / 16k grisi: doku._ince_metre'nin eğimi (~0,11)


def haritadan(LAT, LON):
    """Sahibin 16k Merak haritasındaki deniz tabanı (3 Aralık, sahibi: "batimetri heightmapte var").
    Deniz seviyesinin altındaki gri, karadaki ölçekle (doku._ince_metre) metreye: sahanlık 13-14 bin gri
    ~110-170 m, derin taban ~2.300 gri ~1,4 km. Dünya'nın okyanusundan sığ (Dünya ~3,7 km ortalama);
    sahibin verisi olduğu gibi kullanılır. 16k ya da kayıt yoksa None (tektonik model)."""
    if not (os.path.exists(ANA_16K) and os.path.exists(KAYIT)):
        return None
    k = json.load(open(KAYIT, encoding="utf-8"))
    Image.MAX_IMAGE_PIXELS = None
    s = np.asarray(Image.open(ANA_16K), np.float32)
    piks = abs((LAT[1, 0] - LAT[0, 0]) / (180.0 / 2048) / k["sy"])         # bir derinlik hücresi kaç 16k pikseli
    s = ndimage.gaussian_filter(s, 0.45 * piks)
    satir = (90.0 - LAT) / 180.0 * 2048 - 0.5; sutun = (LON + 180.0) / 360.0 * 4096 - 0.5
    Y = (satir - k["oy"]) / k["sy"]; X = (sutun - k["ox"]) / k["sx"]
    g = ndimage.map_coordinates(s, [Y, X], order=1, mode="nearest")
    e = k.get("egri_16k")
    if e:   # sahibin eğrisi (14 Aralık, atlas_ana_paket_6 EGRI.md): m = -derin_m x (1 - g / deniz)^(1 / derin_us)
        d = float(e["derin_m"]) * np.clip(1.0 - g / float(e["deniz"]), 0.0, 1.0) ** (1.0 / float(e["derin_us"]))
        return np.clip(d, 0, EN_DERIN).astype(np.float32)
    return np.clip((DENIZ_16K - g) * M_GRI, 0, EN_DERIN).astype(np.float32)


def main():
    A = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]
    B = A["bounds"]
    W, H = A["doku"]["w"] // 2, A["doku"]["h"] // 2
    lat = B[3] - (np.arange(H) + 0.5) * (B[3] - B[1]) / H
    lon = B[0] + (np.arange(W) + 0.5) * (B[2] - B[0]) / W
    # kara: harita dokusunun R kanalı (kara oranı), 2x2 ortalama
    R = np.asarray(Image.open(os.path.join(KOK, "data", "doku.png")).convert("RGB"))[..., 0].astype(np.float32) / 255
    kara = R[:H * 2, :W * 2].reshape(H, 2, W, 2).mean((1, 3)) >= 0.5
    LAT, LON = np.meshgrid(lat, lon, indexing="ij")
    deniz = ~kara
    D16 = haritadan(LAT, LON)
    if D16 is not None:
        yaz(np.where(deniz, np.maximum(D16, 5), 0), deniz, LAT, B, H, W, "sahibin haritası (16k)")
        return
    P = birim(LAT[deniz], LON[deniz])

    # kıyıya uzaklık: kara kenar hücreleri
    kenar = kara & ~ndimage.binary_erosion(kara)
    ki, kj = np.where(kenar)
    d_kiyi, i_k = cKDTree(birim(lat[ki], lon[kj])).query(P, workers=-1)
    d_kiyi = km(d_kiyi)
    # kıyı ovası denizin altında sürer: alçak, düz kıyının sahanlığı geniş, dağlık kıyınınki dar
    # (Dünya'da Sibirya, Patagonya, Sunda ~300-1000 km; And, Kaliforniya ~10-30 km). Ölçü: kıyı
    # noktasının ~100 km çevresindeki kara yüksekliği ortalaması.
    ust = float(A["doku"]["yukseklik_ust"])
    Y = np.asarray(Image.open(os.path.join(KOK, "data", "yukseklik.png")), np.float32)[:H * 2, :W * 2]
    Y = ((Y / 255) ** 2 * ust).reshape(H, 2, W, 2).mean((1, 3))
    agir = ndimage.gaussian_filter(kara.astype(np.float32), 6)
    kara_yuk = ndimage.gaussian_filter(np.where(kara, Y, 0), 6) / np.maximum(agir, 1e-3)
    kiyi_yuk = kara_yuk[ki, kj][i_k]

    g = json.load(open(os.path.join(BURASI, "sinirlar.geojson"), encoding="utf-8"))
    sirt, sirt_v, hendek, hendek_v = [], [], [], []
    for f in g["features"]:
        p = f["properties"]; c = f["geometry"]["coordinates"]
        if p["sinif"] == "OSR":
            n = sik(c); sirt += n; sirt_v += [max(-p["yaklasma"], 0.3) / 2] * len(n)       # yarı açılma, cm/yıl
        elif p["sinif"] in ("SUB", "OCB"):
            n = sik(c); hendek += n; hendek_v += [max(p["yaklasma"], 0.0)] * len(n)
    sirt = np.array(sirt); hendek = np.array(hendek)
    d_s, i_s = cKDTree(birim(sirt[:, 0], sirt[:, 1])).query(P, workers=-1)
    yas = km(d_s) / (np.array(sirt_v)[i_s] * 10.0)                 # My
    taban = np.zeros((H, W), np.float32); taban[deniz] = gdh1(yas)
    # farklı hızlı iki sırtın etki sınırında yaş sıçrar (Voronoi kenarı): taban ~25 km'de yumuşar
    agr = ndimage.gaussian_filter(deniz.astype(np.float32), 3)
    taban = (ndimage.gaussian_filter(np.where(deniz, taban, 0), 3) / np.maximum(agr, 1e-3))[deniz]
    d_h, i_h = cKDTree(birim(hendek[:, 0], hendek[:, 1])).query(P, workers=-1)
    d_h = km(d_h)
    hiz_h = np.array(hendek_v)[i_h]
    # kenar türü: kıyının yakınında dalma-batma varsa dar sahanlık
    aktif = ss(1 - (d_h - d_kiyi - 150) / 250) * ss(hiz_h / 2)
    # geniş ölçekli düzensizlik (0,6-1,4 kat): sahanlık her yerde aynı enli bir hale olmasın
    rng0 = np.random.default_rng(TOHUM + 1)
    gz = ndimage.zoom(rng0.standard_normal((H // 60 + 2, W // 60 + 2)).astype(np.float32), 60, order=3)[:H, :W]
    gz = 1 + 0.4 * np.clip(gz / 1.5, -1, 1)
    W_sah = (25 + 225 * (1 - ss(kiyi_yuk / 1200))) * (1 - 0.7 * aktif) * gz[deniz]        # km
    sahanlik = 20 + 120 * ss(d_kiyi / W_sah)
    yamac = ss((d_kiyi - W_sah) / 100.0)
    d = sahanlik * (1 - yamac) + np.maximum(taban, sahanlik) * yamac
    # hendek: kıyıdan uzakta (yamacın dibinde) derinleşir
    d = d + np.minimum(3000, 600 * hiz_h) * np.exp(-(d_h / 40.0) ** 2) * yamac
    # abisal tepe pürüzü (yalnız derin tabanda)
    rng = np.random.default_rng(TOHUM); pz = np.zeros((H, W), np.float32)
    for olcek, gen in ((24, 1.0), (10, 0.6), (4, 0.35)):
        k = rng.standard_normal((H // olcek + 2, W // olcek + 2)).astype(np.float32)
        pz += gen * ndimage.zoom(k, olcek, order=3)[:H, :W]
    pz /= np.abs(pz).max()
    d = d + 120 * pz[deniz] * yamac
    D = np.zeros((H, W), np.float32); D[deniz] = np.clip(d, 0, EN_DERIN)
    D = np.where(deniz, ndimage.gaussian_filter(D, 0.8), 0)        # basamak yumuşasın, kıyı sıfıra inmesin
    D[deniz] = np.maximum(D[deniz], 15)
    # kutunun kenarında (uygulamada kutu dışı düz derin deniz) ~40 hücrede abisal derinliğe yaklaşır
    ii, jj = np.indices((H, W))
    ken = ss(np.minimum.reduce([ii, jj, H - 1 - ii, W - 1 - jj]) / 40.0)
    D = np.where(deniz, D * ken + np.maximum(D, 5300) * (1 - ken), 0)
    yaz(D, deniz, LAT, B, H, W, "tektonik model")


def yaz(D, deniz, LAT, B, H, W, kaynak):
    L = np.clip(np.round(255 * np.sqrt(D / EN_DERIN)), 0, 255).astype(np.uint8)
    L[deniz & (L == 0)] = 1
    # G: taban gölgesi (128 nötr), Gerçek Dünya'nın zemin.py'si gibi dört yönden, denizde 0,35 güçte
    hucre = (B[3] - B[1]) / H * 111320.0
    nyv = np.gradient(-D, axis=0) / hucre * 2.0
    nxv = -np.gradient(-D, axis=1) / (hucre * np.maximum(np.cos(np.radians(LAT)), 0.05)) * 2.0
    nn = np.sqrt(nxv * nxv + nyv * nyv + 1)
    alt = np.radians(45); sh = 0
    for az, w_ in ((315, 0.5), (270, 0.2), (0, 0.2), (225, 0.1)):
        a_ = np.radians(az)
        sh = sh + w_ * (np.sin(alt) + np.cos(alt) * (nxv * np.sin(a_) + nyv * np.cos(a_))) / nn
    Gk = np.where(deniz, np.clip(128 + (sh - np.sin(alt)) * 260 * 0.35, 0, 255), 128).astype(np.uint8)
    yol = os.path.join(KOK, "data", "derinlik.png")
    Image.fromarray(np.dstack([L, Gk, np.zeros_like(L)])).save(yol, optimize=True)
    w = np.cos(np.radians(LAT))[deniz]
    dd = D[deniz]
    print(kaynak + ": derinlik.png %dx%d, %.0f KB; deniz ortalama %.0f m (alan ağırlıklı), %%%.1f sahanlık (<200 m), en derin %.0f m"
          % (W, H, os.path.getsize(yol) / 1024, (dd * w).sum() / w.sum(), 100 * (w * (dd < 200)).sum() / w.sum(), dd.max()))


if __name__ == "__main__":
    main()
