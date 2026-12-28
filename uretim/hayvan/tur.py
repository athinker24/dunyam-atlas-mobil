"""Dünyam'ın kendi hayvanları: atlasın okuduğu dosyalar (önce tur_al.py). ~15 sn, veri.yml ÜRETMEZ.

    python uretim/hayvan/tur.py && python uretim/ortak/sade.py

- `data/tur.json`: 120 kara, 23 deniz türünün kartı (ad, sınıf, beden, yurt, tarif, dönem dönem alan, tarih), sayı haritasının sınıfları,
  her hayvan topluluğunun en belirgin türleri, boy (`boy`, tur_kesim.py), besin, av ve düşmanlar (beslenme.py), yaşayış künyesi (tur/kunye.txt).
- `data/hayvan_tur.png`: bugün aynı yerde kaç tür yaşıyor (paletli, `hayvan.png` ile aynı kesit ve kıyı).
- `data/deniz_bugun.bin`, `deniz_kara.bin`: deniz türleri (deniz.py). Aşağıdakiler kara türleri:
- `data/tur_bugun.bin`: 118 yaşayan türün bugünkü yeri; `data/tur/<id>.bin`: bir türün 17 dönemi ve bugünü (donem.py);
  `data/tur_kara.bin`: aynı 18 anın karası.

Maske kodu: satır satır, 0'dan başlayan ardışık uzunluklar; her uzunluk 7 bitlik parçalar (küçük parça önce, 128 = devamı var).
"""
import json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
from beslenme import zincir  # noqa: E402
from iz import iz  # noqa: E402
from deniz import deniz  # noqa: E402
from gol import gol  # noqa: E402
from donem import N  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
# sınıf: alt sınır (tür), ad, renk; sahibinin onayladığı örnek ekranla aynı
SAYI = [(0, "Hiç", (20, 34, 42)), (1, "1 ile 2", (24, 62, 72)), (3, "3 ile 4", (31, 95, 98)), (5, "5 ile 7", (56, 134, 120)),
        (8, "8 ile 10", (116, 174, 135)), (11, "11 ile 13", (186, 210, 150)), (14, "14 ve üstü", (245, 240, 190))]


def kunye():
    """tur/kunye.txt: id -> [etkin, topluluk, yurt, avlanma/korunma, hız, ömür, yavru, sesi, zayıf yanı, ürkeklik 1-5, insana tehlike 1-5]"""
    o = {}
    for l in open(os.path.join(BURASI, "tur", "kunye.txt"), encoding="utf-8"):
        if l[0] != "#" and l.strip():
            i, *r = l.rstrip("\n").split("|"); assert len(r) == 11 and i not in o and r[3][:2] in ("A ", "K "), l
            o[i] = r[:4] + [int(r[4]), int(r[5])] + r[6:9] + [int(r[9]), int(r[10])]; assert all(1 <= x <= 5 for x in o[i][9:]), l
    return o


def kodla(m):
    d = m.ravel().astype(np.int8); s = np.flatnonzero(np.diff(d)) + 1
    u = np.diff(np.concatenate([[0], s, [d.size]])); u = np.concatenate([[0], u]) if d[0] else u
    o = bytearray()
    for v in u.tolist():
        while v >= 128:
            o.append(v & 127 | 128); v >>= 7
        o.append(v)
    return bytes(o)


def coz(b, n):
    m = np.zeros(n, bool); i = p = 0; dolu = False
    while i < n:
        v = k = 0
        while True:
            x = b[p]; p += 1; v |= (x & 127) << k; k += 7
            if x < 128:
                break
        m[i:i + v] = dolu; i += v; dolu = not dolu
    return m, p


def kutle(t):
    """ortalama kütle (kg) ve kartta yazılan kısa beden"""
    m = re.search(r"([\d,]+)(?: ile ([\d,]+))? (kg|g|ton)\b", t["beden"])
    if not m:
        return float(np.mean(t["kutle"])), t["beden"]
    s = [float(x.replace(",", ".")) for x in m.groups()[:2] if x]; v = sum(s) / len(s) * {"kg": 1, "g": 1e-3, "ton": 1e3}[m[3]]
    y = lambda x, b: ("%.1f" % x).rstrip("0").rstrip(".").replace(".", ",") + b
    return v, y(v / 1000, " ton") if v >= 2000 else "%d kg" % round(v) if v >= 10 else y(v, " kg") if v >= 0.5 else "%d g" % round(v * 1000)


def main():
    J = json.load(open(os.path.join(BURASI, "tur", "turler.json"), encoding="utf-8"))
    Z = np.load(os.path.join(BURASI, "tur", "yerler.npz")); sh = tuple(int(x) for x in Z["sh"]); n = sh[0] * sh[1]
    ac = lambda b: np.unpackbits(b)[:(N + 1) * n].reshape((N + 1,) + sh).astype(bool)
    alan = Z["alan"][:, None]; kara = ac(Z["kara"]); kesit = [round(float(x), 4) for x in Z["kesit"]]
    M = {str(k): ac(b) for k, b in zip(Z["kimlik"], Z["yer"])}
    # açılan deniz tabanının iklimi en yakın karadan kopyalandığı için türün yeri orada tek hücrelik çizgilerle bitiyor:
    # yalnız o tabanda 7 × 7 hücrenin çoğunluğu alınır. Alanlar ham maskeden.
    ALAN = {k: [round(float((alan * q).sum()), 1) for q in m] for k, m in M.items()}
    for f in range(N):
        taban = kara[f] & ~kara[N]
        pk = np.maximum(ndimage.uniform_filter(kara[f].astype(np.float32), 7), 1e-6)
        for m in M.values():
            if (m[f] & taban).any():
                m[f][taban] = (ndimage.uniform_filter(m[f].astype(np.float32), 7) / pk >= 0.5)[taban]
    yas = [t for t in J["turler"] if not t["sondu"]]
    HJ = json.load(open(os.path.join(_Y.DATA, "hayvan.json"), encoding="utf-8")); top = np.array(Image.open(os.path.join(_Y.DATA, "hayvan_veri.png")))[..., 0]
    # yer ızgarasının ince ızgaradaki karşılığı (iki ızgara ayrı kesitte; en yakın hücre)
    K = HJ["kesit"]; H2, W2 = top.shape
    lon = K[0] + (np.arange(W2) + .5) * (K[2] - K[0]) / W2; lat = K[3] - (np.arange(H2) + .5) * (K[3] - K[1]) / H2
    x = (lon - kesit[0]) / (kesit[2] - kesit[0]) * sh[1] - .5; y = (kesit[3] - lat) / (kesit[3] - kesit[1]) * sh[0] - .5
    # sayı haritası: ara değer alınır, sonra sınıflanır; kıyı ince haritanın kıyısı, denize en yakın kara hücresi taşar
    say = np.sum([M[t["id"]][N] for t in yas], 0).astype(np.float32)
    _, (ii, jj) = ndimage.distance_transform_edt(~kara[N], return_indices=True)
    yy, xx = np.meshgrid(y, x, indexing="ij")
    ince = ndimage.map_coordinates(say[ii, jj], [yy, xx], order=1, mode="nearest")
    sinif = (np.digitize(np.round(ince), [a for a, _, _ in SAYI[1:]]) + 1).astype(np.uint8); sinif[top == 0] = 0
    im = Image.fromarray(sinif, "P"); pal = [12, 24, 34] * 256
    for c, (_, _, r) in enumerate(SAYI, 1):
        pal[3 * c:3 * c + 3] = r
    im.putpalette(pal); im.save(os.path.join(_Y.DATA, "hayvan_tur.png"), optimize=True, transparency=0)
    w = np.cos(np.radians(lat))[:, None] * (top > 0)
    pay = {c: float(w[sinif == c].sum() / w.sum()) for c in range(1, len(SAYI) + 1)}
    # topluluğun en belirgin dört türü: topluluğun içinde yaygın ve yurdunun çoğu orada olan (iki payın çarpımı)
    kt = top[np.clip(np.round((np.arange(sh[0]) + .5) / sh[0] * H2 - .5).astype(int), 0, H2 - 1)][:, np.clip(np.round((np.arange(sh[1]) + .5) / sh[1] * W2 - .5).astype(int), 0, W2 - 1)]
    topluluk = {}
    for c in HJ["topluluklar"]:
        wc = alan * ((kt == int(c)) & kara[N]); s = float(wc.sum())
        p = sorted(((float((wc * M[t["id"]][N]).sum()) ** 2 / max(s, 1e-9) / float((alan * M[t["id"]][N]).sum()), t["id"]) for t in yas), reverse=True)[:4]
        topluluk[c] = [k for v, k in p if c != "11" and v >= 0.005]
    KUN = kunye(); assert set(KUN) == {t["id"] for t in J["turler"]}
    T = []; BOY = json.load(open(os.path.join(BURASI, "tur", "boy.json")))
    ZIN = zincir([{**t, "kg": kutle(t)[0]} for t in J["turler"]], M, alan)
    for t in J["turler"]:
        kg, kisa = kutle(t); m = M[t["id"]]
        T.append({**{k: v for k, v in t.items() if k not in ("kutle", "alan", "alan_yazi")}, "kg": round(kg, 2), "kisa": kisa,
                  "alanlar": ALAN[t["id"]], "boy": BOY[t["id"]], "kunye": KUN[t["id"]], **dict(zip(("besin", "av", "dusman"), ZIN[t["id"]]))})
        b = b"".join(kodla(q) for q in m); open(os.path.join(_Y.DATA, "tur", t["id"] + ".bin"), "wb").write(b)
    b = b"".join(kodla(M[t["id"]][N]) for t in yas); open(os.path.join(_Y.DATA, "tur_bugun.bin"), "wb").write(b)
    # denetim: kod geri çözülünce sayı haritası aynı çıkmalı
    p = 0; g = np.zeros(n, int)
    for _ in yas:
        q, u = coz(b[p:p + 200000], n); p += u; g += q
    assert p == len(b) and (g.reshape(sh) == say).all()
    open(os.path.join(_Y.DATA, "tur_kara.bin"), "wb").write(b"".join(kodla(q) for q in kara))
    DT, DB, diz = deniz(kodla, _Y.DATA); GT, gav, giz = gol(kodla, _Y.DATA, sh, kesit)
    for t in T:                                  # göl hayvanını avlayan kara türleri (karşılıklı)
        t["av"] = t["av"] + gav.pop(t["id"], [])
    assert not gav, gav
    if {diz, giz} != {J["iz"]}:
        print("UYARI: kara, deniz ve göl türlerinin yeri ayrı atlaslardan; uygulama yerleri eski sayar")
    json.dump(dict(ne="Dünyam'ın kendi hayvanları (uretim/hayvan/tur.py)", iz=J["iz"] if {diz, giz} == {J["iz"]} else "farklı", w=sh[1], h=sh[0], kesit=kesit, siniflar=J["siniflar"] + [["deniz", "Deniz hayvanları"], ["gol", "Göl hayvanları"]], zaman=J["zaman"], deniz=J["deniz"],
                   sayi={str(c): dict(ad=a, renk=list(r), pay=round(pay[c], 4)) for c, (_, a, r) in enumerate(SAYI, 1)}, topluluk=topluluk, denizler=DB, turler=T + DT + GT),
              open(os.path.join(_Y.DATA, "tur.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    if iz() != J["iz"]:
        print("UYARI: hayvanların yeri ESKİ bir atlastan (uretim/hayvan/iz.py); uygulama bunu ekranda yazar")
    kb = lambda *a: os.path.getsize(os.path.join(_Y.DATA, *a)) / 1024
    print("en çok %d tür; paylar %s" % (say.max(), " ".join("%s %%%.0f" % (SAYI[c - 1][1], 100 * v) for c, v in pay.items())))
    print("tur.json %.0f KB, hayvan_tur.png %.0f KB, tur_bugun.bin %.0f KB, tur_kara.bin %.0f KB, tür dosyaları toplam %.0f, en büyük %.0f KB" % (
        kb("tur.json"), kb("hayvan_tur.png"), kb("tur_bugun.bin"), kb("tur_kara.bin"), sum(kb("tur", t["id"] + ".bin") for t in T), max(kb("tur", t["id"] + ".bin") for t in T)))
    for c, l in topluluk.items():
        print(" ", HJ["topluluklar"][c]["ad"], l)


if __name__ == "__main__":
    main()
