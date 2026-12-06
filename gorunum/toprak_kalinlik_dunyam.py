"""Dünyam'ın kayalık ve toprak kalınlığı haritası (taslak; uygulamaya girmez).

Model gerçek Dünya'da kuruldu (toprak_kalinlik_ayar.py → toprak_kalinlik_ayar.json). Izgara: bitki ve toprak
katmanlarının ince ızgarası (bitki/_bitki_ince.npz: yükseklik, yıllık sıcaklık ve yağış, en soğuk ay).
Yer şekli yersekli_veri.png'den; son buzul çağı buzu buzul/_izler.npz 'ortu' (YALNIZ dağ buzulları: kıta buzunun
yayılımı henüz belirlenmedi, sahibi 6 Aralık'ta "kıta buzu olsun" dedi).

Çıktı: gorunum/toprak_kalinlik.png (görsel), toprak_kalinlik_veri.png (R = kayalık payı, G = sığ toprak payı, x255).
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(BURASI)
sys.path.insert(0, BURASI)
import yersekli as Y
import toprak_kalinlik as TK

SINIF = [
    ("Kayalık (kayaya < 10 cm çoğunlukta)", (120, 110, 115)),
    ("Sığ ve taşlı toprak (< 50 cm çoğunlukta)", (196, 160, 110)),
    ("Yer yer sığ (sığ pay %25-50)", (190, 200, 130)),
    ("Derin toprak", (110, 160, 90)),
]


def main():
    A = json.load(open(os.path.join(BURASI, "toprak_kalinlik_ayar.json"), encoding="utf-8"))
    C = np.load(os.path.join(KOK, "bitki", "_bitki_ince.npz"))
    lat, lon = C["lat"], C["lon"]; kara = C["kara"]; z = np.where(kara, C["z"], 0).astype(np.float32)
    H, W = kara.shape
    dy = np.radians(abs(lat[1] - lat[0])) * 6371000.0; dx = np.radians(abs(lon[1] - lon[0])) * 6371000.0 * np.cos(np.radians(lat))
    egim = Y.egim(z, dy, dx)
    fark = ndimage.maximum_filter(np.where(kara, z, -1e9), 5) - ndimage.minimum_filter(np.where(kara, z, 1e9), 5)
    # yer şekli: harita dokusunun kutusundan en yakın piksel
    B = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    ys = np.array(Image.open(os.path.join(BURASI, "yersekli_veri.png")))
    yi = np.clip(((B[3] - lat) / (B[3] - B[1]) * ys.shape[0]).astype(int), 0, ys.shape[0] - 1)
    yj = np.clip(((lon - B[0]) / (B[2] - B[0]) * ys.shape[1]).astype(int), 0, ys.shape[1] - 1)
    s4 = Y.dortlu(ys[yi][:, yj])
    s4 = np.where(kara & (s4 == 0), 1, s4)
    # buzul çağı buzu
    I = np.load(os.path.join(KOK, "buzul", "_izler.npz"))
    bi = np.clip(np.searchsorted(-I["lat"], -lat), 0, len(I["lat"]) - 1); bj = np.clip(np.searchsorted(I["lon"], lon), 0, len(I["lon"]) - 1)
    buz = I["ortu"][bi][:, bj]
    m = kara
    X = TK.ozellik(egim[m], fark[m], s4[m], z[m], C["P"][m], C["T"][m], C["Tc"][m], buz[m])
    K = np.zeros((H, W), np.float32); S = np.zeros((H, W), np.float32)
    K[m] = TK.tahmin(np.array(A["K"]["b"]), np.array(A["K"]["mu"]), np.array(A["K"]["sd"]), X)
    S[m] = TK.tahmin(np.array(A["S"]["b"]), np.array(A["S"]["mu"]), np.array(A["S"]["sd"]), X)
    S = np.maximum(S, K)
    Image.fromarray(np.stack([np.round(K * 255), np.round(S * 255), np.zeros_like(K)], -1).astype(np.uint8)).save(
        os.path.join(BURASI, "toprak_kalinlik_veri.png"), optimize=True)
    sinif = np.full((H, W), -1, int)
    sinif[m] = 3
    sinif[m & (S >= 0.25)] = 2
    sinif[m & (S >= 0.5)] = 1
    sinif[m & (K >= 0.5)] = 0
    aw = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    top = (aw * m).sum()
    pay = [float((aw * (sinif == k)).sum() / top) for k in range(4)]
    ortK = float((aw * K).sum() / top); ortS = float((aw * S).sum() / top)
    # Dünyam toprak katmanıyla kıyas: Leptosol + buz ve çıplak kaya
    tv = np.array(Image.open(os.path.join(KOK, "data", "toprak_veri.png")))[..., 0]
    lep = np.isin(tv, (11, 15)) & m
    print("ortalama kayalık %.3f (Dünya örneği %.3f), sığ %.3f (Dünya %.3f)" % (ortK, A["K"]["ortalama"], ortS, A["S"]["ortalama"]))
    print("sınıflar:", [round(100 * p, 1) for p in pay])
    print("toprak katmanında Leptosol + çıplak kaya %%%.1f; bu modelde sığ payın ortalaması %%%.1f" % (100 * (aw * lep).sum() / top, 100 * ortS))
    for ad, mm in (("ova", s4 == 1), ("masa", s4 == 2), ("tepe", s4 == 3), ("dağ", s4 == 4)):
        mm = mm & m
        print("  %-5s kayalık %.2f, sığ %.2f" % (ad, (aw * K * mm).sum() / (aw * mm).sum(), (aw * S * mm).sum() / (aw * mm).sum()))

    # görsel
    gy = np.gradient(z, axis=0) / (dy * 0.5); gx = np.gradient(z, axis=1) / (dx[:, None] * 0.5)
    golge = np.clip(0.85 + 1.4 * (-gx * 0.7 + gy * 0.7), 0.55, 1.2)
    img = np.zeros((H, W, 3), np.float32); img[:] = (28, 40, 58)
    for k, (_, renk) in enumerate(SINIF):
        img[sinif == k] = renk
    img[m] *= golge[m, None]
    OL = 0.75
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((int(W * OL), int(H * OL)), Image.LANCZOS)
    pan = 560
    tv_ = Image.new("RGB", (im.width + pan, im.height), (20, 24, 32)); tv_.paste(im, (0, 0))
    d = ImageDraw.Draw(tv_)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    x0 = im.width + 20; y = 20
    d.text((x0, y), "Kayalık ve toprak kalınlığı (taslak)", font=fb, fill=(240, 240, 240)); y += 32
    d.text((x0, y), "model gerçek Dünya'da kuruldu (HWSD 2.0)", font=f, fill=(180, 180, 180)); y += 34
    for k, (ad, renk) in enumerate(SINIF):
        d.rectangle([x0, y + 2, x0 + 26, y + 20], fill=renk, outline=(0, 0, 0))
        d.text((x0 + 36, y), ad, font=f, fill=(230, 230, 230))
        d.text((x0 + 36, y + 20), "karanın %%%.1f'i" % (100 * pay[k]), font=f, fill=(160, 160, 160))
        y += 50
    y += 10
    d.text((x0, y), "ortalama kayalık payı %%%.1f (Dünya %%%.1f)" % (100 * ortK, 100 * A["K"]["ortalama"]), font=f, fill=(200, 200, 200)); y += 24
    d.text((x0, y), "ortalama sığ pay %%%.1f (Dünya %%%.1f)" % (100 * ortS, 100 * A["S"]["ortalama"]), font=f, fill=(200, 200, 200)); y += 24
    tv_.save(os.path.join(BURASI, "toprak_kalinlik.png"), optimize=True)
    json.dump({"siniflar": {SINIF[k][0]: round(pay[k], 4) for k in range(4)}, "ort_kayalik": round(ortK, 4), "ort_sig": round(ortS, 4)},
              open(os.path.join(BURASI, "toprak_kalinlik_pay.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
