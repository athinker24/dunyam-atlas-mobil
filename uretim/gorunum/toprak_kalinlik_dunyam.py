"""Dünyam'ın kayalık ve toprak kalınlığı haritası (taslak; uygulamaya girmez).

Model gerçek Dünya'da kuruldu (toprak_kalinlik_ayar.py → toprak_kalinlik_ayar.json). Izgara: bitki ve toprak
katmanlarının ince ızgarası (uretim/bitki/_bitki_ince.npz: yükseklik, yıllık sıcaklık ve yağış, en soğuk ay).
Yer şekli yersekli_veri.png'den; kaya türü kaya_veri.npz'den (kaya_taslak.py); son buzul çağı buzu uretim/buzul/_izler.npz 'ortu' (YALNIZ dağ buzulları: kıta buzunun
yayılımı henüz belirlenmedi, sahibi 6 Aralık'ta "kıta buzu olsun" dedi).

Çıktı: uretim/gorunum/toprak_kalinlik.png (görsel), toprak_kalinlik_veri.png (R = kayalık payı, G = sığ toprak payı, x255).
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = _Y.KOK
sys.path.insert(0, BURASI)
import yersekli as Y
import toprak_kalinlik as TK

SINIF = TK.SINIF


def main():
    A = json.load(open(os.path.join(BURASI, "toprak_kalinlik_ayar.json"), encoding="utf-8"))
    C = np.load(os.path.join(_Y.U("bitki"), "_bitki_ince.npz"))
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
    I = np.load(os.path.join(_Y.U("buzul"), "_izler.npz"))
    bi = np.clip(np.searchsorted(-I["lat"], -lat), 0, len(I["lat"]) - 1); bj = np.clip(np.searchsorted(I["lon"], lon), 0, len(I["lon"]) - 1)
    buz = I["ortu"][bi][:, bj]
    # kaya türü: kaya taslağının grubu (uretim/kaya/kaya_veri.npz), en yakın piksel
    KV = np.load(os.path.join(_Y.U("kaya"), "kaya_veri.npz"))
    gad = [str(x) for x in KV["grup_ad"]]
    lut = np.array([TK.LIT.index(TK.DUNYAM_LIT[g]) for g in gad] + [0] * (256 - len(gad)))
    ki = np.clip(np.searchsorted(-KV["lat"], -lat), 0, len(KV["lat"]) - 1); kj = np.clip(np.searchsorted(KV["lon"], lon), 0, len(KV["lon"]) - 1)
    lit = lut[KV["grup"][ki][:, kj]]
    m = kara
    X = TK.ozellik(egim[m], fark[m], s4[m], z[m], C["P"][m], C["T"][m], C["Tc"][m], buz[m], lit[m])
    K = np.zeros((H, W), np.float32); S = np.zeros((H, W), np.float32)
    K[m] = TK.tahmin(np.array(A["K"]["b"]), np.array(A["K"]["mu"]), np.array(A["K"]["sd"]), X)
    S[m] = TK.tahmin(np.array(A["S"]["b"]), np.array(A["S"]["mu"]), np.array(A["S"]["sd"]), X)
    S = np.maximum(S, K)
    Image.fromarray(np.stack([np.round(K * 255), np.round(S * 255), np.zeros_like(K)], -1).astype(np.uint8)).save(
        os.path.join(BURASI, "toprak_kalinlik_veri.png"), optimize=True)
    sinif = np.full((H, W), -1, int)
    sinif[m] = TK.sinifla(K[m], S[m], A["esik_K"], A["esik_S"])
    aw = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    top = (aw * m).sum()
    pay = [float((aw * (sinif == k)).sum() / top) for k in range(3)]
    ortK = float((aw * K).sum() / top); ortS = float((aw * S).sum() / top)
    # Dünyam toprak katmanıyla kıyas: Leptosol + buz ve çıplak kaya
    tv = np.array(Image.open(os.path.join(KOK, "data", "toprak_veri.png")))[..., 0]
    lep = np.isin(tv, (11, 15)) & m
    print("ortalama kayalık %.3f (Dünya örneği %.3f), sığ %.3f (Dünya %.3f)" % (ortK, A["K"]["ortalama"], ortS, A["S"]["ortalama"]))
    print("sınıflar:", [round(100 * p, 1) for p in pay])
    print("toprak katmanında Leptosol + çıplak kaya %%%.1f; bu modelde sığ payın ortalaması %%%.1f" % (100 * (aw * lep).sum() / top, 100 * ortS))
    for ad, mm in [("ova", s4 == 1), ("masa", s4 == 2), ("tepe", s4 == 3), ("dağ", s4 == 4)] + [(l, lit == i) for i, l in enumerate(TK.LIT)]:
        mm = mm & m
        print("  %-9s kayalık %.2f, sığ %.2f" % (ad, (aw * K * mm).sum() / (aw * mm).sum(), (aw * S * mm).sum() / (aw * mm).sum()))

    # görsel: iki pafta, sürekli paylar (modelin asıl çıktısı); sınıflar yalnız json'da
    gy = np.gradient(z, axis=0) / (dy * 0.5); gx = np.gradient(z, axis=1) / (dx[:, None] * 0.5)
    golge = np.clip(0.85 + 1.4 * (-gx * 0.7 + gy * 0.7), 0.55, 1.2)

    def rampa(v, duraklar):
        xs = [a for a, _ in duraklar]; cs = np.array([c for _, c in duraklar], np.float32)
        return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1)
    S_DUR = [(0.0, (70, 130, 70)), (0.10, (120, 170, 90)), (0.20, (200, 205, 120)), (0.35, (215, 165, 95)), (0.55, (170, 105, 80))]
    K_DUR = [(0.0, (60, 70, 85)), (0.02, (95, 105, 120)), (0.05, (150, 150, 160)), (0.10, (205, 200, 205)), (0.20, (250, 250, 250))]
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 19)
    OL = 0.5
    paftalar = []
    for baslik, v, dur, ort, dun in (("Sığ toprak payı (kayaya < 50 cm)", S, S_DUR, ortS, A["S"]["ortalama"]),
                                     ("Kayalık payı (kayaya < 10 cm, çıplak kaya)", K, K_DUR, ortK, A["K"]["ortalama"])):
        img = np.zeros((H, W, 3), np.float32); img[:] = (28, 40, 58)
        img[m] = rampa(v[m], dur) * golge[m, None]
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((int(W * OL), int(H * OL)), Image.LANCZOS)
        cv_ = Image.new("RGB", (im.width, im.height + 90), (20, 24, 32)); cv_.paste(im, (0, 60))
        d = ImageDraw.Draw(cv_)
        d.text((14, 10), baslik, font=fb, fill=(240, 240, 240))
        d.text((14, 36), "karanın ortalaması %%%.1f (gerçek Dünya örneği %%%.1f)" % (100 * ort, 100 * dun), font=f, fill=(180, 180, 180))
        x = 14
        for a, c in dur:
            d.rectangle([x, im.height + 66, x + 22, im.height + 84], fill=c)
            d.text((x + 28, im.height + 66), "%%%d" % round(100 * a), font=f, fill=(210, 210, 210)); x += 90
        paftalar.append(cv_)
    tv_ = Image.new("RGB", (sum(p_.width for p_ in paftalar) + 10, paftalar[0].height), (20, 24, 32))
    tv_.paste(paftalar[0], (0, 0)); tv_.paste(paftalar[1], (paftalar[0].width + 10, 0))
    tv_.save(os.path.join(BURASI, "gorsel", "toprak_kalinlik.png"), optimize=True)
    json.dump({"siniflar": {SINIF[k][0]: round(pay[k], 4) for k in range(3)}, "ort_kayalik": round(ortK, 4), "ort_sig": round(ortS, 4)},
              open(os.path.join(BURASI, "toprak_kalinlik_pay.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
