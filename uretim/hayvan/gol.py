"""Göl hayvanlarının atlasın okuduğu dosyaları; `tur.py` çağırır, tek başına koşulmaz (veri: gol_al.py).

Bugünkü yer atlasın yayımladığı göl ve ırmaklardan (`data/su.json`) kurulur: tropik tuz gölü, onun yanındaki tatlı göl, Doğu gölü ile denize inen
ırmağı, kuğu için kışın donan ama en çok yedi ayı 0 °C'nin altında kalan göller (`yazlik`: tür reposunun ince ızgarasından) ile adadaki göl. `data/tur/<id>.bin`: 18 an (donem.py), kara ızgarasında.
"""
import base64, json, os
import numpy as np
from PIL import Image, ImageDraw
from donem import N as DON

BURASI = os.path.dirname(os.path.abspath(__file__)); LAPSE = 5.2
YER = {"tuz": (10.53, -20.75), "tatli": (9.64, -18.75), "dogu": (41.87, 32.95), "ada": (32.07, -9.51)}


def atlas_goller(data):
    """atlasın gölleri: parçalar, kutu merkezi, alan, aylık sıcaklık (göl yüzeyinin yüksekliğine indirilmiş); ve ırmaklar"""
    ac = lambda ad: json.load(open(os.path.join(data, ad), encoding="utf-8")); s, g = ac("su.json"), ac("atlas.json")["data"]["regions"]["global"]
    cz = lambda c: np.cumsum(np.array(c, float).reshape(-1, 2), 0) / 100; w, h, B = g["w"], g["h"], g["bounds"]; b8 = lambda x: np.frombuffer(base64.b64decode(x), np.uint8)
    kara = np.flatnonzero(np.unpackbits(b8(g["land"]))[:w * h]); t, e = g["aylik"]["T"], g["elev"]; ac8 = lambda k, v: k["lo"] + (v - 1.) / 254 * (k["hi"] - k["lo"])
    T = ac8(t, b8(t["data"]).reshape(12, -1)); E = ac8(e, b8(e["data"]))[kara]; y, x = np.divmod(kara, w); la = B[3] - (y + .5) * (B[3] - B[1]) / h; lo = B[0] + (x + .5) * (B[2] - B[0]) / w; L = []
    for q in s["goller"]:
        P = [cz(c) for c in q["c"]]; p = np.concatenate(P); m = (p.min(0) + p.max(0)) / 2; j = np.hypot(la - m[1], (lo - m[0]) * np.cos(np.radians(m[1]))).argmin()
        L.append(dict(P=P, m=m, alan=q["alan"] / 1e3, T=T[:, j] - LAPSE * (q["sev"] - E[j]) / 1000))
    return L, [dict(p=cz(n["p"]), L=n["L"]) for n in s["nehirler"]]


def gol(kodla, data, sh, kesit):
    J = json.load(open(os.path.join(BURASI, "tur", "gol.json"), encoding="utf-8")); Z = np.load(os.path.join(BURASI, "tur", "gol_yerler.npz")); G, N = atlas_goller(data); h, w = sh; K = 4
    en = lambda k: min(G, key=lambda g: np.hypot(g["m"][1] - YER[k][0], g["m"][0] - YER[k][1])); assert [t["id"] for t in J["turler"]] == Z["kimlik"].tolist()
    P = lambda p: [((x - kesit[0]) / (kesit[2] - kesit[0]) * w * K, (kesit[3] - y) / (kesit[3] - kesit[1]) * h * K) for x, y in p]

    def ciz(goller, irmak):
        """göl çokgenleri ve ırmak çizgisi; hücrenin herhangi bir yeri değerse dolu"""
        I = Image.new("1", (w * K, h * K)); d = ImageDraw.Draw(I)
        for g in goller:
            for p in g["P"]:
                d.polygon(P(p), fill=1)
        if irmak is not None:
            d.line(P(irmak), fill=1, width=K)
        return np.array(I).reshape(h, K, w, K).any((1, 3))
    for t, y in zip(J["turler"], Z["yer"]):
        k = t.pop("kural"); irmak = None
        if k == "kugu":
            yaz = [g for g in G if min(np.hypot(g["m"][1] - y, g["m"][0] - x) for y, x in J["yazlik"]) < .4]; kisl = en("ada"); l = yaz + [kisl]; A = sum(g["alan"] for g in yaz); kis, sic = kisl["T"].min(), sum(g["T"].max() * g["alan"] for g in yaz) / A
            t["yurt"] = "yazın kuzeyin %d gölü, kışın adadaki göl" % len(yaz)
        else:
            l = [en(k)]; kis, sic = l[0]["T"].min(), l[0]["T"].max()
        M = np.unpackbits(y)[:DON * h * w].reshape(DON, h, w).astype(bool)
        if k == "dogu":                          # gölden çıkan en uzun ırmak, denize kadar; geçmişte de aynı yatakta (varsayım)
            r = max((n for n in N if np.hypot(*(n["p"][0] - l[0]["m"])) < 1.2), key=lambda n: n["L"]); irmak = r["p"]
            km = np.hypot(np.diff(irmak[:, 0]) * np.cos(np.radians(irmak[1:, 1])), np.diff(irmak[:, 1])).sum() * 111.2
            t["irmakKm"] = int(round(km, -1)); t["irmak"] = [[round(float(x), 2), round(float(y), 2)] for x, y in irmak[::3]]; M[:] = ciz([], irmak); t["yurt"] = "Doğu gölü ve denize inen ırmağı"
        elif k != "kugu":
            t["yurt"] = {"tuz": "yalnız tropik tuz gölü", "tatli": "tropik tatlı göl"}[k]
        m = list(M) + [ciz(l, irmak)]; open(os.path.join(data, "tur", t["id"] + ".bin"), "wb").write(b"".join(kodla(q) for q in m))
        t["alanlar"] = t["alanlar"] + [round(sum(g["alan"] for g in l), 1)]; t["kis_yaz"] = [int(round(kis)), int(round(sic))]; t["goller"] = [[round(float(v), 2) for v in g["m"]] for g in l]
        a = np.argwhere(np.any(m, 0)); (y0, x0), (y1, x1) = a.min(0), a.max(0) + 1; f = lambda x, y: (kesit[0] + x * (kesit[2] - kesit[0]) / w, kesit[3] - y * (kesit[3] - kesit[1]) / h)
        t["kutu"] = [round(float(v), 1) for v in (*f(x0, y1), *f(x1, y0))]
    # av listeleri düşmanlardan: kara avcılarının listesine de eklenir (tur.py)
    av = {}
    for t in J["turler"]:
        for c, y in t["dusman"]:
            av.setdefault(c, []).append([t["id"], y])
    for t in J["turler"]:
        t["av"] = av.pop(t["id"], [])
    return J["turler"], av, J["iz"]
