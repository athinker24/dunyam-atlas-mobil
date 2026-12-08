"""Gevşek çökel kuralının gerçek Dünya'da ayarı (8 Aralık).

Sahibi: "Son kez teyit et bizimkileri gerçek dünya ile karşılaştırarak. Yanlış olan, tutmayan oranlar varsa onları
düzeltelim." Kaya taslağında gevşek çökel (çakıl, kum, kil) karanın %2,5'iydi; GLiM'de (Hartmann ve Moosdorf 2012) dünya
%27, kıtalar %14,5 (K. Amerika) - %63 (Avustralya). Taslak yalnız büyük nehir koridorlarını alüvyon yapıyordu; gerçekte
ovaları, havza tabanlarını, çölleri ve buzul düzlüklerini örtüyor.

Model: gevşek çökel olasılığı arazinin ve iklimin lojistik fonksiyonu (IRLS, alan ağırlıklı örneklem). Girdiler,
iki dünyada aynı km ölçeğiyle:
  rölyef     50 km'lik pencerede en yüksek - en düşük (log)
  eğim       metre / km, 10 km Gauss (log)
  yükseklik  km
  çukurluk   200 km'lik pencerede (z - en düşük) / (en yüksek - en düşük): havzanın dibi 0
  çöl, bozkır  Köppen BW, BS
  buzul      son buzul çağı buz örtüsü. Gerçek Dünya'da kaba kutular (Laurentide, İskandinav, Barents; ayrıntı aşağıda),
             Dünyam'da uretim/buzul/_izler.npz 'ortu'.
Eşik, tahmin edilen pay gözlenen paya (alan ağırlıklı) eşit olacak biçimde seçilir.

    python uretim/kaya/gevsek_ayar.py <Gerçek Dünya çalışma kopyası (gercek/veri ve gercek/uret/_kaya_gozlem.npz)>

Çıktı: uretim/kaya/gevsek_ayar.json (katsayılar, eşik, gerçek Dünya'daki uyum).
"""
import os, sys, json, importlib.util
import numpy as np
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
GIRDI = ["sabit", "log_rolyef", "log_egim", "z_km", "cukur", "col", "bozkir", "buzul", "col_x_duz"]


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def ozellik(z, km_y, km_x, kara, col, bozkir, buzul):
    """z: metre (deniz 0); km_y: piksel boyu km (sayı), km_x: satır başına km (dizi). Çıktı: (H, W, len(GIRDI))."""
    zz = np.where(kara, np.maximum(z, 0), np.nan)
    dol = np.where(kara, zz, 0.0)
    def pencere(km):
        return max(3, int(round(km / km_y)) | 1)
    p50 = pencere(50); p200 = pencere(200)
    yuk = ndimage.maximum_filter(np.where(kara, dol, -1e4), (p50, p50), mode=["nearest", "wrap"])
    alc = ndimage.minimum_filter(np.where(kara, dol, 1e5), (p50, p50), mode=["nearest", "wrap"])
    rolyef = np.clip(yuk - alc, 0, 1e4)
    yuk2 = ndimage.maximum_filter(np.where(kara, dol, -1e4), (p200, p200), mode=["nearest", "wrap"])
    alc2 = ndimage.minimum_filter(np.where(kara, dol, 1e5), (p200, p200), mode=["nearest", "wrap"])
    cukur = np.clip((dol - alc2) / np.maximum(yuk2 - alc2, 50.0), 0, 1)
    gy, gx = np.gradient(dol)
    egim = np.hypot(gx / km_x[:, None], gy / km_y)
    s = max(1.0, 10.0 / km_y)
    egim = ndimage.gaussian_filter(egim, s, mode=["nearest", "wrap"])
    duz = (np.log1p(rolyef) < np.log1p(150)).astype(np.float32)
    X = np.stack([np.ones_like(dol), np.log1p(rolyef), np.log1p(egim), dol / 1000.0, cukur,
                  col.astype(np.float32), bozkir.astype(np.float32), buzul.astype(np.float32), col * duz], -1).astype(np.float32)
    return X


def irls(X, y, w, l2=1e-3, tur=30):
    b = np.zeros(X.shape[1])
    for _ in range(tur):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        W = w * p * (1 - p) + 1e-9
        H = X.T @ (X * W[:, None]) + l2 * np.eye(X.shape[1])
        g = X.T @ (w * (y - p)) - l2 * b
        d = np.linalg.solve(H, g); b += d
        if np.abs(d).max() < 1e-6:
            break
    return b


def lgm_kutu(lat, lon):
    """Son buzul çağı buz örtüsünün KABA kutuları (yalnız ayar için): Laurentide ve Kordilyera (49°K kuzeyi, 140-52°B;
    95-68°B arasında 40°K'ye iner), İskandinav ve Britanya (52°K kuzeyi, 10°B-30°D; 30-65°D arasında 56°K), Barents-Kara
    (66°K kuzeyi, 65-100°D). Beringia ve Sibirya'nın içi buzsuzdu; kutular onu dışarıda bırakır."""
    L, O = np.meshgrid(lat, lon, indexing="ij")
    return (((L >= 49) & (O > -140) & (O < -52)) | ((L >= 40) & (O > -95) & (O < -68)) |
            ((L >= 52) & (O > -10) & (O < 30)) | ((L >= 56) & (O >= 30) & (O < 65)) | ((L >= 66) & (O >= 65) & (O < 100)))


def main():
    gd = sys.argv[1]
    sys.path.insert(0, os.path.join(gd, "gercek", "uret"))
    GT = _yukle("gercek_tarim", os.path.join(gd, "gercek", "uret", "tarim.py"))
    import ortak as O
    import json as _j
    z4, _ = GT.yukseklik_z4()
    H4, W4 = z4.shape
    z = z4.reshape(H4 // 2, 2, W4 // 2, 2).mean((1, 3))
    H, W = z.shape
    k = np.load(os.path.join(gd, "gercek", "uret", "_kaya_gozlem.npz"))["k"]
    kop = GT.birlestir_doseme("kop", 3, kanal=1)
    adlar = _j.load(open(os.path.join(gd, "gercek", "veri", "kop.json")))["adlar"]
    kod = np.array(adlar)[kop]
    lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
    km_y = 180 / H * 111.2; km_x = km_y * np.maximum(np.cos(np.radians(lat)), 0.05)
    kara = (k > 0) & (k != 14) & (np.abs(lat)[:, None] < 72)          # buz ve kutup dışı
    col = np.char.startswith(kod, "BW"); bozkir = np.char.startswith(kod, "BS")
    buz = lgm_kutu(lat, lon)
    X = ozellik(z, km_y, km_x, k > 0, col, bozkir, buz)
    y = (k == 1).astype(np.float64)
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    rng = np.random.default_rng(3)
    ii = np.flatnonzero(kara.ravel()); sec = rng.choice(ii, 600000, replace=False)
    Xs = X.reshape(-1, X.shape[-1])[sec].astype(np.float64); ys = y.ravel()[sec]; ws = wgt.ravel()[sec]
    b = irls(Xs, ys, ws)
    P = 1 / (1 + np.exp(-np.clip(X.reshape(-1, X.shape[-1]).astype(np.float64) @ b, -30, 30))).reshape(H, W)
    gozlenen = float((wgt * y)[kara].sum() / wgt[kara].sum())
    pk = P[kara]; wk = wgt[kara]
    sira = np.argsort(-pk); kum = np.cumsum(wk[sira]) / wk.sum()
    esik = float(pk[sira][np.searchsorted(kum, gozlenen)])
    tah = (P >= esik) & kara
    dogru = float((wgt * (tah == (y > 0)))[kara].sum() / wgt[kara].sum())
    po = gozlenen; pe = po * po + (1 - po) * (1 - po)
    kappa = (dogru - pe) / (1 - pe)
    kesisim = float((wgt * (tah & (y > 0)))[kara].sum() / (wgt * y)[kara].sum())
    sonuc = dict(girdi=GIRDI, katsayi=[round(float(v), 4) for v in b], esik=round(esik, 4), gozlenen_pay=round(gozlenen, 4),
                 dogruluk=round(dogru, 4), kappa=round(float(kappa), 4), gevsegin_bulunan_payi=round(kesisim, 4),
                 not_="GLiM su sınıfı, z3 (~4,9 km), 72°K-72°G, buzsuz kara; eşik payı eşitler")
    json.dump(sonuc, open(os.path.join(BURASI, "gevsek_ayar.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(sonuc, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
