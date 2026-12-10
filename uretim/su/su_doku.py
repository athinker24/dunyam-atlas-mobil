"""Suyun harita dokusu: nehir yatağı oyması ve göller (10 Aralık, SU_TASARIMI.md 1. ve 4. aşama).

    python uretim/su/su_doku.py      # data/su.json'dan (ince_ag.py'den sonra); ~30 sn

Yatak (sahibi: "Evet, hafifçe"):

Kabartma gölgesi tuvalden ve sahibin 16k haritasından (~3 km) gelir; nehir çizgisi ince ağın D8 yolundan. İkisi aynı
vadiyi göstermiyordu: yakında çizgi yamaçta kalıyordu (çizgi noktalarının ~%30'u vadi tabanında değil, 10 m
toleransla). Burada çizilen nehirlerin yatağı, harita dokusunun ızgarasında (doku.png ile aynı, ~0,033°) bir derinlik
alanı olarak yazılır; uygulama bunun eğiminden kabartma gölgesine yatak ekler (görüntüdür, veri değildir: ölçüm,
kart ve iklim gerçek yükseklikten okur). Girdi ve yükseklik dokuları değişmez.

Derinlik (0-1): d = 0,2 + 0,15 log10(Q / 50), en çok 1. Vadi yarı genişliği: 0,8 + 0,5 log10(Q / 50) piksel (~3-9 km).
İlk ayar (d 0,25 + 0,25 lq, yarı genişlik 1,2 + 1,3 lq, gölge katsayısı 0,9) sahibine göre "çok derin ve kalın". Kesit
yumuşak V: d (1 − (r / yarı genişlik)²), r kola uzaklık.

Göller (4. aşama): göl çokgenleri (su.json, uygulamanın önceki Canvas çizimiyle aynı) harita ızgarasında işaretli
uzaklık alanı olur; uygulama gölü haritanın içinde, denizle aynı derinlik renkleriyle, kıyı köpüğüyle ve her yakınlıkta
keskin kenarla çizer. Uzaklık 4 kat ince ızgarada ölçülür, doku pikseli biriminde. Göl derinliği kıyıdan içeri doğru
artar (en derin noktası gölün su dengesinden gelen derinlik).

Yazar: data/su_doku.png (RGB). R: yatak derinliği (0 = oyulmamış, 255 = en derin). G: göl kıyısına işaretli uzaklık,
128 + 16 × doku pikseli (içeride artı, ±8 piksel). B: gölün en büyük derinliği, 1 + 199 √(derin / 700 m); tuz gölü 255;
göl değilse 0. Tuz gölü uygulamada su renginde, hafif yeşil turkuaz (derin tuz gölleri koyu su görünür; ilk denemede
verilen açık tuz düzlüğü rengi 168 m derin bir gölde sis gibi duruyordu).
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)


def main():
    B = json.load(open(os.path.join(_Y.DATA, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    H, W = np.array(Image.open(os.path.join(_Y.DATA, "doku.png"))).shape[:2]
    su = json.load(open(os.path.join(_Y.DATA, "su.json"), encoding="utf-8"))
    piks = lambda lo, la: ((B[3] - la) / (B[3] - B[1]) * H - 0.5, (lo - B[0]) / (B[2] - B[0]) * W - 0.5)
    derin = np.zeros((H, W), np.float32); yari = np.zeros((H, W), np.float32)
    for n in su["nehirler"]:
        xy = np.cumsum(np.asarray(n["p"], float).reshape(-1, 2), axis=0) / 100.0
        Q = 10 ** (np.asarray(n["q"], float) / 10.0)
        for a in range(len(xy) - 1):
            q = max(Q[a], Q[min(a + 1, len(Q) - 1)])
            lq = np.log10(max(q, 50.0) / 50.0)
            d = min(1.0, 0.2 + 0.15 * lq); w = 0.8 + 0.5 * lq
            (i1, j1), (i2, j2) = piks(*xy[a]), piks(*xy[a + 1])
            m = int(max(abs(i2 - i1), abs(j2 - j1)) * 3) + 2
            ii = np.clip(np.round(np.linspace(i1, i2, m)).astype(int), 0, H - 1)
            jj = np.clip(np.round(np.linspace(j1, j2, m)).astype(int), 0, W - 1)
            derin[ii, jj] = np.maximum(derin[ii, jj], d); yari[ii, jj] = np.maximum(yari[ii, jj], w)
    r, (ri, rj) = ndimage.distance_transform_edt(derin <= 0, return_indices=True)
    d = derin[ri, rj]; w = np.maximum(yari[ri, rj], 1e-3)
    v = np.where(r < w, d * (1 - (r / w) ** 2), 0.0)
    kara = np.array(Image.open(os.path.join(_Y.DATA, "doku.png")))[..., 0] >= 128
    v = ndimage.gaussian_filter(v * kara, 0.5)
    sd, gd = goller(su, B, H, W)
    R = np.clip(np.round(v * 255), 0, 255).astype(np.uint8)
    G = np.clip(np.round(128 + 16 * sd), 0, 255).astype(np.uint8)
    yol = os.path.join(_Y.DATA, "su_doku.png")
    Image.fromarray(np.stack([R, G, gd], -1), "RGB").save(yol, optimize=True)
    print("su_doku.png %dx%d, oyulan kara %%%.1f, göl pikseli %d, %.0f KB" % (W, H, 100 * (v > 0.02)[kara].mean(),
                                                                         int((sd > 0).sum()), os.path.getsize(yol) / 1024))


def goller(su, B, H, W, S=4, PAY=10):
    """Göl çokgenlerinin işaretli uzaklık alanı (doku pikseli; içeride artı) ve derinlik kodu, gölün çevresinde S kat
    ince ızgarada."""
    from PIL import ImageDraw
    sd = np.full((H, W), -8.0, np.float32); gd = np.zeros((H, W), np.uint8)
    for g in su["goller"]:
        cs = [np.cumsum(np.asarray(c, float).reshape(-1, 2), axis=0) / 100.0 for c in g["c"]]
        X = np.concatenate([c[:, 0] for c in cs]); Y = np.concatenate([c[:, 1] for c in cs])
        j0 = int(np.floor((X.min() - B[0]) / (B[2] - B[0]) * W)) - PAY; j1 = int(np.ceil((X.max() - B[0]) / (B[2] - B[0]) * W)) + PAY
        i0 = int(np.floor((B[3] - Y.max()) / (B[3] - B[1]) * H)) - PAY; i1 = int(np.ceil((B[3] - Y.min()) / (B[3] - B[1]) * H)) + PAY
        i0, j0 = max(i0, 0), max(j0, 0); i1, j1 = min(i1, H), min(j1, W)
        im = Image.new("1", ((j1 - j0) * S, (i1 - i0) * S), 0); dr = ImageDraw.Draw(im)
        for c in cs:
            dr.polygon([(((lo - B[0]) / (B[2] - B[0]) * W - j0) * S, ((B[3] - la) / (B[3] - B[1]) * H - i0) * S) for lo, la in c], fill=1)
        m = np.array(im)
        ic = ndimage.distance_transform_edt(m); dis = ndimage.distance_transform_edt(~m)
        f = (np.where(m, ic - 0.5, -(dis - 0.5)) / S)[S // 2::S, S // 2::S][:i1 - i0, :j1 - j0]
        sd[i0:i1, j0:j1] = np.maximum(sd[i0:i1, j0:j1], f)
        kod = 255 if g["tuz"] else int(round(1 + 199 * np.sqrt(min(g["derin"], 700) / 700)))
        gd[i0:i1, j0:j1][f > -2] = kod
    return np.clip(sd, -8, 8), gd


if __name__ == "__main__":
    main()
