"""Deniz hayvanlarının atlasın okuduğu dosyaları; `tur.py` çağırır, tek başına koşulmaz (veri: deniz_al.py).

- `data/deniz_bugun.bin`: 23 deniz türünün, sonra dört balık grubunun bugünkü yeri; `data/deniz_kara.bin`: 17 dönemin soğuk ucunda ve bugün kara;
  `data/tur/<id>.bin`: bir türün 18 anı (donem.py). Hepsi 1325 x 1038 deniz ızgarasında; kod tur.py'deki maske kodu.

Dişli avcı balinanın yerine burada avlanma payı eklenir (`avlanma`); öbür yerler tür reposundan geldiği gibi durur.
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage
from donem import IKLIM, N

BURASI = os.path.dirname(os.path.abspath(__file__))
# id: (km, en soğuk kış suyu °C). Yaşadığı derin sudan avlanırken bu kadar sokulur. 100 km tür reposunun av denetimindeki pay
# (tools/atlas/deniz_ortusme.py), 8 °C oradaki sıcaklık sınırı (deniz_faz.py); ikisi de VARSAYIM
AVLANMA = {"disli-avci-balina": (100, 8)}
UC = [3, 2.5, 2, 1, 0, -.5, -1, -1.5, -3, -5, -6, -6]        # ilk 12 dönemin soğuk ucu: karanın ısı farkı (deniz_faz.py UC)
DT = [UC[IKLIM[f] - 1] for f in range(1, N + 1)] + [0]       # 17 dönem ve bugün
DENIZ_PAY = .7                                               # denizin soğuması karanınkinin bu kadarı (deniz_faz.py OKY; VARSAYIM)


def kis_suyu(data, h, w, kesit):
    """bugünün en soğuk aydaki deniz yüzeyi sıcaklığı, deniz ızgarasında"""
    g = json.load(open(os.path.join(data, "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]; B, K = g["bounds"], g["dolasim"]
    t = np.asarray(Image.open(os.path.join(data, "dolasim.png")).convert("RGB")).astype(np.float32).reshape(12, K["h"], K["w"], 3)[..., 2].min(0)
    la = kesit[3] - (np.arange(h) + .5) * (kesit[3] - kesit[1]) / h; lo = kesit[0] + (np.arange(w) + .5) * (kesit[2] - kesit[0]) / w
    yx = np.meshgrid((B[3] - la) / (B[3] - B[1]) * K["h"] - .5, (lo - B[0]) / (B[2] - B[0]) * K["w"] - .5, indexing="ij")
    return K["sst_lo"] + (ndimage.map_coordinates(t, yx, order=1, mode="nearest") - 1) / 254 * (K["sst_hi"] - K["sst_lo"])


def avlanma(m, deniz, kis, km, soguk):
    """m'den deniz içinde km kadar yayılır (sekizgen), karanın üstünden atlamaz; soğuk suya girmez"""
    n = km / (.08 * 111.19); o = m
    for yapi, k in ((np.ones((3, 3)), round(.41 * n)), (None, round(.59 * n))):
        o = ndimage.binary_dilation(o, yapi, iterations=k, mask=deniz)
    return m | o & (kis >= soguk)


def deniz(kodla, data):
    """dosyaları yazar; (türler, tur.json'daki `denizler`, yerlerin hesaplandığı atlasın izi)"""
    J = json.load(open(os.path.join(BURASI, "tur", "deniz.json"), encoding="utf-8")); Z = np.load(os.path.join(BURASI, "tur", "deniz_yerler.npz"))
    h, w = (int(x) for x in Z["sh"]); ac = lambda b, n: np.unpackbits(b)[:n * h * w].reshape(n, h, w).astype(bool); kara = ac(Z["kara"], N + 1)
    A = ((.08 * 111.19) ** 2 * np.cos(np.radians(Z["kesit"][3] - .08 * (np.arange(h) + .5))) / 1e3)[:, None]      # bin km²
    # bugünkü karanın içine iki hücre taşar: çizilen ince kıyı ile ızgaranın kıyısı arasında boşluk kalmasın (alanlar ham maskeden)
    tas = lambda m: m | (ndimage.binary_dilation(m, np.ones((3, 3)), iterations=2) & kara[N])
    yaz = lambda ad, l: open(os.path.join(data, ad), "wb").write(b"".join(l)); bugun = []
    assert [t["id"] for t in J["turler"]] == Z["kimlik"].tolist()
    for t, b in zip(J["turler"], Z["yer"]):
        M = ac(b, N + 1)
        if t["id"] in AVLANMA:
            km, soguk = AVLANMA[t["id"]]; kis = kis_suyu(data, h, w, Z["kesit"]); t["avPay"] = km
            M = np.array([avlanma(m, ~k, kis + DENIZ_PAY * dt, km, soguk) for m, k, dt in zip(M, kara, DT)]); t["alanlar"] = [round(float((A * m).sum()), 1) for m in M]
        t["kenar"] = int(M[N][[0, -1]].any() or M[N][:, [0, -1]].any())      # yeri hesap penceresinin dışında da sürüyor
        l = [kodla(tas(m)) for m in M]; yaz(os.path.join("tur", t["id"] + ".bin"), l); bugun.append(l[N])
    yaz("deniz_bugun.bin", bugun + [kodla(tas(m)) for m in ac(Z["balik"], len(J["balik"]))]); yaz("deniz_kara.bin", [kodla(m) for m in kara])
    return J["turler"], dict(w=w, h=h, kesit=[round(float(x), 4) for x in Z["kesit"]], balik=J["balik"]), J["iz"]
