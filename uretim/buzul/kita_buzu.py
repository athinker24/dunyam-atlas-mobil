"""Kıta buzu deneyleri (6 Aralık; sahibi: "kıta buzu olsun").

Bulgu (buzul.py'nin kütle dengesiyle, buzul çağı iklimi -6 °C ve eğiklik 22°): kuzey ovaları (55-66°K) çıplakken
eksi dengede (medyan -2,4 m/yıl, kurak ve yazı ılık), ama üstünde 1 km buz olsa yüzeyin %61'inde dengesi artı.
Buz örtüsü iki kararlı: kurulursa kendini taşır (yükseklik ve kütle dengesi geri beslemesi; Weertman 1961,
Abe-Ouchi vd. 2013). Dünya'da da büyük örtüler tek bir buzul doruğunda değil, birkaç eğiklik döngüsü boyunca
büyüdü. Kural (gezegen çapında, bölgeye özel değil): buzul döngüsünün soğuk bir başlangıç evresi (dT ek soğuma,
yağış Clausius-Clapeyron ile %7/K azalır) BAS yıl sürer, sonra buzul doruğu iklimi DORUK yıl; sonra bugünkü
iklimde ERIME yıl (buz çekiliyor mu).

    python uretim/buzul/kita_buzu.py            # bütün senaryolar, 4 süreç
Çıktı: uretim/buzul/_kita_<ad>.npz (H doruk sonu, Hmax, H bugün), uretim/buzul/kita_buzu.png (karşılaştırma).
"""
import os, sys
import numpy as np
from multiprocessing import Pool

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI); _Y.ekle("iklim")
import buzul as B

KABA = 6                                   # ızgarayı küçült (hız): ~0,53°; senaryo karşılaştırması için
                                           # (0,18° ve 0,35°'de 62 bin yıl 6 saati aşıyordu: buz kalınlaşınca adım 0,1 yıla iniyor)
BAS, DORUK, ERIME = 15000, 10000, 8000
EK = ("_" + os.environ["KITA_IKLIM"]) if os.environ.get("KITA_IKLIM") else ""   # iklim değişkesi (dogrulama/dunyam_etki.py)
SENARYO = [("kontrol", 0.0, 0, 0.0), ("bas2", -2.0, BAS, 0.0), ("bas3", -3.0, BAS, 0.0), ("bas4", -4.0, BAS, 0.0),
           ("bas6", -6.0, BAS, 0.0), ("tohum1", 0.0, 0, 1000.0), ("tohum2", 0.0, 0, 2000.0)]
# tohum: başlangıçta bütün kara o kalınlıkta buzla örtülü (önceki döngülerin en soğuk evresinin sonu varsayımı);
# buzul doruğu iklimi buzun kendini taşıyabildiği yeri seçer (iki kararlı durumun buzlu kolu)


def kucult(a):
    h, w = a.shape[-2] // KABA * KABA, a.shape[-1] // KABA * KABA
    a = a[..., :h, :w]
    return a.reshape(a.shape[:-2] + (h // KABA, KABA, w // KABA, KABA)).mean((-3, -1))


def kos(sen):
    ad, dT, bas, tohum = sen
    z, lat, lon = B.arazi(-120)
    T0, P = B.iklim_indir(os.path.join(BURASI, "_iklim_6e22%s.npz" % EK), lat, lon)
    zb, lat, lon = kucult(z), lat[: len(lat) // KABA * KABA].reshape(-1, KABA).mean(1), lon[: len(lon) // KABA * KABA].reshape(-1, KABA).mean(1)
    T0, P = kucult(T0), kucult(P)
    H = np.where(zb >= 0, tohum, 0.0) if tohum else None
    if bas:
        print(ad, "başlangıç evresi", flush=True)
        H, _ = B.sia(zb, T0 + dT, P * np.exp(0.07 * dT), lat, lon, bas, kayit=1000)
    print(ad, "buzul doruğu", flush=True)
    H, Hmax = B.sia(zb, T0, P, lat, lon, DORUK if (bas or tohum) else DORUK + BAS, H0=H, kayit=1000)
    # bugün: deniz seviyesi 0, bugünkü iklim
    z0, _, _ = B.arazi(0.0)
    T1, P1 = B.iklim_indir(os.path.join(BURASI, "_iklim_bugun%s.npz" % EK), *B.arazi(0.0)[1:])
    z0, T1, P1 = kucult(z0), kucult(T1), kucult(P1)
    print(ad, "erime", flush=True)
    Hb, _ = B.sia(z0, T1, P1, lat, lon, ERIME, H0=H * (z0 + 0 >= -1e9), kayit=1000)
    np.savez_compressed(os.path.join(BURASI, "_kita_%s%s.npz" % (ad, EK)), H=H.astype(np.float32), Hmax=Hmax.astype(np.float32),
                        Hbugun=Hb.astype(np.float32), z=zb.astype(np.float32), z0=z0.astype(np.float32), lat=lat, lon=lon)
    if ad == "kontrol" and not EK:
        # izler.py'nin okuduğu buzul çağı doruğu örtüsü (git'te; 7 Aralık'tan beri buzul izleri bu örtüden)
        np.savez_compressed(os.path.join(BURASI, "kita_doruk.npz"), H=Hmax.astype(np.float32), lat=lat, lon=lon, kaba=np.int32(KABA))
    return ad


def bugun_sifirdan(ek, yil=15000):
    """Bugünkü iklimle (deniz 0) sıfırdan buz: o iklim bugün de buz büyütür mü."""
    z0, lat, lon = B.arazi(0.0)
    T1, P1 = B.iklim_indir(os.path.join(BURASI, "_iklim_bugun%s.npz" % ek), lat, lon)
    lat2 = lat[: len(lat) // KABA * KABA].reshape(-1, KABA).mean(1); lon2 = lon[: len(lon) // KABA * KABA].reshape(-1, KABA).mean(1)
    H, _ = B.sia(kucult(z0), kucult(T1), kucult(P1), lat2, lon2, yil, kayit=1000)
    np.savez_compressed(os.path.join(BURASI, "_kita_bugun0%s.npz" % ek), H=H.astype(np.float32), Hmax=H.astype(np.float32),
                        Hbugun=H.astype(np.float32), z=kucult(z0).astype(np.float32), z0=kucult(z0).astype(np.float32), lat=lat2, lon=lon2)


def ciz_liste(liste, cikti):
    """liste: [(npz adı, başlık), ...] -> karşılaştırma görseli."""
    global SENARYO, EK
    from PIL import Image, ImageDraw, ImageFont
    paf = []
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    for ad, baslik in liste:
        d = np.load(os.path.join(BURASI, "_kita_%s.npz" % ad))
        z, H, lat, lon = d["z"], d["H"], d["lat"], d["lon"]
        r = (lat <= 66) & (lat >= -4); c = (lon >= -48) & (lon <= 42)
        z, H, Hb = z[r][:, c], H[r][:, c], d["Hbugun"][r][:, c]
        la = lat[r]; kara = z >= 0
        aw = np.cos(np.radians(la))[:, None] * np.ones_like(z)
        pay = (aw * (kara & (H > 10))).sum() / (aw * kara).sum(); payb = (aw * (kara & (Hb > 10))).sum() / (aw * kara).sum()
        gy, gx = np.gradient(z + H)
        golge = np.clip(0.85 - 0.004 * (gx - gy), 0.5, 1.2)
        img = np.zeros(z.shape + (3,), np.float32); img[:] = (28, 40, 58)
        img[kara] = np.array((150, 140, 110)); img[kara & (z < 0)] = (120, 125, 105)
        buz = H > 10
        img[buz] = np.stack([235 - 0.02 * H[buz], 240 - 0.015 * H[buz], 250 - 0.01 * H[buz]], -1)
        img *= golge[..., None]
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((z.shape[1] * 5, z.shape[0] * 5), Image.BICUBIC)
        cv = Image.new("RGB", (im.width, im.height + 56), (20, 24, 32)); cv.paste(im, (0, 56))
        dr = ImageDraw.Draw(cv)
        dr.text((10, 6), baslik, font=fb, fill=(240, 240, 240))
        dr.text((10, 30), "karanın %%%.1f'i buz; sonra bugün %%%.1f; en kalın %.0f m" % (100 * pay, 100 * payb, H.max()), font=f, fill=(190, 190, 190))
        paf.append(cv)
    W = paf[0].width; Hh = paf[0].height; sat = (len(paf) + 1) // 2
    tv = Image.new("RGB", (W * 2 + 10, Hh * sat + 10 * (sat - 1)), (20, 24, 32))
    for i, p_ in enumerate(paf):
        tv.paste(p_, ((i % 2) * (W + 10), (i // 2) * (Hh + 10)))
    tv.save(os.path.join(BURASI, cikti), optimize=True)


def ciz():
    from PIL import Image, ImageDraw, ImageFont
    paf = []
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    for ad, dT, bas, tohum in SENARYO:
        if not os.path.exists(os.path.join(BURASI, "_kita_%s%s.npz" % (ad, EK))):
            continue
        d = np.load(os.path.join(BURASI, "_kita_%s%s.npz" % (ad, EK)))
        z, H, lat, lon = d["z"], d["H"], d["lat"], d["lon"]
        # kıta kutusu
        r = (lat <= 66) & (lat >= -4); c = (lon >= -48) & (lon <= 42)
        z, H, Hb = z[r][:, c], H[r][:, c], d["Hbugun"][r][:, c]
        la = lat[r]
        kara = z >= 0
        aw = np.cos(np.radians(la))[:, None] * np.ones_like(z)
        pay = (aw * (kara & (H > 10))).sum() / (aw * kara).sum()
        payb = (aw * (kara & (Hb > 10))).sum() / (aw * kara).sum()
        gy, gx = np.gradient(z + H)
        golge = np.clip(0.85 - 0.004 * (gx - gy), 0.5, 1.2)
        img = np.zeros(z.shape + (3,), np.float32); img[:] = (28, 40, 58)
        img[kara] = np.array((150, 140, 110))
        img[(z < 0) & (z > -120)] = (60, 80, 100)                   # açığa çıkan sahanlık
        img[kara & (z < 0)] = (120, 125, 105)
        buz = H > 10
        img[buz] = np.stack([235 - 0.02 * H[buz], 240 - 0.015 * H[buz], 250 - 0.01 * H[buz]], -1)
        img *= golge[..., None]
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((z.shape[1] * 5, z.shape[0] * 5), Image.BICUBIC)
        cv = Image.new("RGB", (im.width, im.height + 56), (20, 24, 32)); cv.paste(im, (0, 56))
        dr = ImageDraw.Draw(cv)
        bas_ad = ("soğuk başlangıç %+.0f K, %d bin yıl" % (dT, bas // 1000)) if bas else ("başta bütün kara %d m buz" % tohum if tohum else "başlangıç evresi yok")
        dr.text((10, 6), "%s: %s" % (ad, bas_ad), font=fb, fill=(240, 240, 240))
        dr.text((10, 30), "buzul doruğunda karanın %%%.1f'i buz; bugün %%%.1f; en kalın %.0f m" % (100 * pay, 100 * payb, H.max()), font=f, fill=(190, 190, 190))
        paf.append(cv)
    W = paf[0].width; Hh = paf[0].height; sut = 2; sat = (len(paf) + 1) // 2
    tv = Image.new("RGB", (W * sut + 10, Hh * sat + 10 * (sat - 1)), (20, 24, 32))
    for i, p in enumerate(paf):
        tv.paste(p, ((i % sut) * (W + 10), (i // sut) * (Hh + 10)))
    tv.save(os.path.join(BURASI, "gorsel", "kita_buzu%s.png" % EK), optimize=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "bugun0":
        bugun_sifirdan(EK)
    elif len(sys.argv) > 1 and sys.argv[1] == "ciz":
        ciz()
    else:
        with Pool(4) as h:
            for ad in h.imap_unordered(kos, [s_ for s_ in SENARYO if s_[0] in os.environ.get("KITA_SEN", s_[0]).split(",") and not os.path.exists(os.path.join(BURASI, "_kita_%s%s.npz" % (s_[0], EK)))]):
                print("bitti", ad, flush=True)
        ciz()
