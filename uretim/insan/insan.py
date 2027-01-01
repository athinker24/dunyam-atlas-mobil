"""İnsanın bugünkü yeri ve yoğunluğu: atlasın okuduğu dosyalar. ~10 sn. İklim, bitki ya da arazi değişince eskir (iz).

    python uretim/insan/insan.py && python uretim/ortak/sade.py
    python uretim/insan/insan.py --kaynak ../goc-ve-evrim-simulasyonu      # yalnız tür reposundaki hesap değişince

Hesap burada değil, sahibin `goc-ve-evrim-simulasyonu` reposunda (`insan-46-insan.md`, `insan-49-soguk-kurali.md`; `tools/atlas/insan_dunya.py`).
`--kaynak` onu `kaynak.npz` ve `kaynak.json`'a alır; bu ikisi repoda olduğu için betik tek başına koşar. Çıktı:
- `data/insan.png`: 100 km²'ye düşen kişi, sınıflı ve paletli (`hayvan.png` ile aynı kesit ve kıyı)
- `data/insan_veri.png`: R yoğunluk × 10 (3 kişiden sonra tam sayıya yuvarlı), G boş yerin nedeni (NEDEN); balon ve kart okur
- `data/insan.json`: sınıflar, toplamlar, insan sayfasının künyesi, geçmişi ve on bir halk (halk.py)
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
_Y.ekle("hayvan")
from donem import ZAMAN  # noqa: E402
from iz import iz  # noqa: E402
from halk import GOZ, HALK, nufus  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
# alt sınır (100 km²'de kişi), ad, renk. İlk sınıf boş yer
SINIF = [(None, "İnsan yok", (44, 46, 54)), (0, "1'den az", (92, 52, 72)), (1, "1 ile 3", (140, 62, 74)), (3, "3 ile 7", (190, 88, 64)),
         (7, "7 ile 15", (230, 146, 74)), (15, "15 ve üstü", (250, 212, 136))]
NEDEN = {1: "çok kurak: su uzak ya da yiyecek az", 2: "çok soğuk", 3: "buz", 4: "yaşanabilir, ama ulaşılmamış ada ya da kıyı"}
# insan-46-insan.md künyesi. Boylar, görünüş, alet, topluluk ve konuşma hesap değil VARSAYIM
KUNYE = [["Ne yer", "Kök, meyve, av eti; pişirerek", 1], ["Topluluk", "Birkaç ailelik gruplar; yemeği ve yavru bakımını paylaşır", 1], ["Avlanma", "Grupla, mızrakla", 1],
         ["Alet", "Yontma taş, kazma değneği, mızrak, su kabı, dikilmiş örtü, ateş", 1], ["İlk doğum", "19 yaş"], ["Doğum aralığı", "3,3 yıl"],
         ["Sesi", "Konuşma", 1], ["Zayıf yanı", "Yavrusu uzun yıllar bakıma muhtaç. Çıplak kalırsa üşür, susuzluğa dayanamaz.", 1]]
GORUNUS = "Uzun bacaklı, kısa kollu. Dişleri küçük, kılı seyrek. Boyu, teni ve saçı halktan halka değişir: kadın 151 ile 160, erkek 164 ile 173 cm."
# insan soyunun geçmişi: dönem, beyin (cm³; o dönemin en gelişmiş biçimi), ne oldu (insan-05, 14, 16, 22, 27, 33, 36..46)
GECMIS = [[1, "360 ile 400", "Atası güneydoğuda, ağaçları aralıklı savanda iki ayak üstünde yürüyordu. Geceyi ağaçta geçiriyordu."],
          [3, "", "Kuzeydoğuda kırılan taşın keskin parçasını kullanmaya başladı."],
          [4, "", "Taşı bilerek yonttu, sırtlandan kalan eti kesip taşıdı."],
          [6, "", "Buzulda deniz çekilince güney kapısından karşı kıtaya geçti."],
          [8, "400 ile 440", "Taş yontan doğuda dişi küçüldü, beyni ilk kez büyüdü."],
          [10, "", "Batıdakiler yontmayı ikinci kez, kendileri buldu."],
          [12, "440 ile 480", "Karşı kıtadakilerin kış kürkü kalınlaştı."],
          [13, "550 ile 600", "Yavruya anneden başkaları da bakmaya başladı."],
          [14, "690 ile 750", "Büyük beyinliler iki kıtaya yayıldı."],
          [15, "860 ile 940", "Yangından aldığı ateşi taşıyıp korudu."],
          [16, "1075 ile 1170", "Ateşi kendisi yaktı, yiyeceğini pişirdi, mızrakla avlandı."],
          [17, "1340 ile 1460", "İnsan. Su kabıyla çölleri geçti, dikilmiş örtüyle kuzeye yayıldı."]]


def al(kaynak):
    Z = np.load(os.path.join(kaynak, "veri-donem", "insan", "d17-dunya.npz")); H = np.load(_Y.U("hayvan", "tur", "yerler.npz"))
    sh = tuple(int(x) for x in Z["sekil"]); assert sh == tuple(int(x) for x in H["sh"]), "insan ile hayvan ızgarası farklı"
    kes = [Z["lon"][0], Z["lat"][-1], Z["lon"][-1], Z["lat"][0]]; d = abs(Z["lon"][1] - Z["lon"][0]) / 2; k = [kes[0] - d, kes[1] - d, kes[2] + d, kes[3] + d]
    assert np.abs(np.array(k) - H["kesit"]).max() < d, (k, H["kesit"])
    np.savez_compressed(os.path.join(BURASI, "kaynak.npz"), yer=Z["yer"], neden=Z["neden"], bin_birey=Z["bin_birey"])
    json.dump(dict(ne="tür reposundan (insan.py --kaynak)", iz=iz()), open(os.path.join(BURASI, "kaynak.json"), "w", encoding="utf-8"), ensure_ascii=False)


def main():
    p = argparse.ArgumentParser(); p.add_argument("--kaynak"); a = p.parse_args()
    if a.kaynak:
        al(a.kaynak)
    Z = np.load(os.path.join(BURASI, "kaynak.npz")); H = np.load(_Y.U("hayvan", "tur", "yerler.npz")); J = json.load(open(os.path.join(BURASI, "kaynak.json"), encoding="utf-8"))
    sh = tuple(int(x) for x in H["sh"]); n = sh[0] * sh[1]; kesit = [float(x) for x in H["kesit"]]; alan = H["alan"][:, None]      # bin km²
    yer = np.unpackbits(Z["yer"])[:n].reshape(sh).astype(bool); N = Z["bin_birey"].astype(np.float32); neden = Z["neden"]; kara = yer | (neden > 0)
    yog = 100 * N / alan          # 100 km²'de kişi
    HJ = json.load(open(os.path.join(_Y.DATA, "hayvan.json"), encoding="utf-8")); top = np.array(Image.open(os.path.join(_Y.DATA, "hayvan_veri.png")))[..., 0]
    K = HJ["kesit"]; H2, W2 = top.shape
    lon = K[0] + (np.arange(W2) + .5) * (K[2] - K[0]) / W2; lat = K[3] - (np.arange(H2) + .5) * (K[3] - K[1]) / H2
    x = (lon - kesit[0]) / (kesit[2] - kesit[0]) * sh[1] - .5; y = (kesit[3] - lat) / (kesit[3] - kesit[1]) * sh[0] - .5
    yx = np.meshgrid(y, x, indexing="ij")
    # kıyı ince haritanın kıyısı: yaşanan/boş sınırı en yakın kara hücresinden taşırılıp ara değerle (>= 0,5); yoğunluk yalnız yaşanan hücrelerden
    en = lambda m: ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True)
    i, j = en(kara); var = ndimage.map_coordinates(yer[i, j].astype(np.float32), yx, order=1, mode="nearest") >= .5
    i2, j2 = en(yer); d = ndimage.map_coordinates(yog[i2, j2], yx, order=1, mode="nearest")
    i3, j3 = en(neden > 0); nd = neden[i3, j3][np.clip(np.round(yx[0]).astype(int), 0, sh[0] - 1), np.clip(np.round(yx[1]).astype(int), 0, sh[1] - 1)]
    k = top > 0; var &= k
    s = np.where(var, np.digitize(d, [e for e, _, _ in SINIF[2:]]) + 2, 1).astype(np.uint8); s[~k] = 0
    im = Image.fromarray(s, "P"); pal = [12, 24, 34] * 256
    for c, (_, _, r) in enumerate(SINIF, 1):
        pal[3 * c:3 * c + 3] = r
    im.putpalette(pal); im.save(os.path.join(_Y.DATA, "insan.png"), optimize=True, transparency=0)
    v = np.zeros((H2, W2, 3), np.uint8); v[..., 0] = np.where(var, np.clip(np.where(d < 3, np.round(d * 10), np.round(d) * 10), 1, 255), 0); v[..., 1] = np.where(k & ~var, nd, 0)
    Image.fromarray(v).save(os.path.join(_Y.DATA, "insan_veri.png"), optimize=True)
    w = np.cos(np.radians(lat))[:, None] * k; pay = [float(w[s == c].sum() / w.sum()) for c in range(1, len(SINIF) + 1)]
    hlat = kesit[3] - (np.arange(sh[0]) + .5) * (kesit[3] - kesit[1]) / sh[0]; hlon = kesit[0] + (np.arange(sh[1]) + .5) * (kesit[2] - kesit[0]) / sh[1]
    halk = nufus(N, hlat, hlon); print("halklar, bin kişi:", halk, sum(halk))
    kisi, km2 = float(N.sum()), float((alan * yer).sum())
    json.dump(dict(ne="İnsan (uretim/insan/insan.py)", iz=J["iz"], kesit=K, kisi_bin=round(kisi), alan_bin_km2=round(km2), kara_payi=round(km2 / float((alan * kara).sum()), 3),
                   siniflar={str(c): dict(ad=ad, renk=list(r), pay=round(pay[c - 1], 4)) for c, (_, ad, r) in enumerate(SINIF, 1)}, neden=NEDEN, kunye=KUNYE, gorunus=GORUNUS,
                   gecmis=[[ZAMAN[f - 1], b, m] for f, b, m in GECMIS],
                   goz=GOZ, halklar=[dict(h, bin=b) for h, b in zip(HALK, halk)]),
              open(os.path.join(_Y.DATA, "insan.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    ince = float((w * np.where(var, d, 0)).sum() / w.sum()); kaba = float(N.sum() / (alan * kara).sum() * 100)
    print("%.0f bin kişi, %.0f bin km², karanın %%%.0f'i; sınıflar %s" % (kisi, km2, 100 * km2 / (alan * kara).sum(), " ".join("%s %%%.1f" % (SINIF[c][1], 100 * q) for c, q in enumerate(pay))))
    print("ince haritada ortalama yoğunluk %.2f, kaynakta %.2f; insan.png %.0f KB, insan_veri.png %.0f KB" % (ince, kaba, *(os.path.getsize(os.path.join(_Y.DATA, f)) / 1024 for f in ("insan.png", "insan_veri.png"))))
    assert abs(ince / kaba - 1) < .02
    if iz() != J["iz"]:
        print("UYARI: insanın yeri ESKİ bir atlastan; uygulama bunu ekranda yazar")


if __name__ == "__main__":
    main()
