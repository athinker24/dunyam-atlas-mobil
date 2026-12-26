"""Deniz hayvanlarının atlasın okuduğu dosyaları; `tur.py` çağırır, tek başına koşulmaz (veri: deniz_al.py).

- `data/deniz_bugun.bin`: 23 deniz türünün, sonra dört balık grubunun bugünkü yeri; `data/deniz_kara.bin`: 12 dönemin soğuk ucunda ve bugün kara;
  `data/tur/<id>.bin`: bir türün 13 anı. Hepsi 1325 x 1038 deniz ızgarasında; kod tur.py'deki maske kodu.
"""
import json, os
import numpy as np
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))


def deniz(kodla, data):
    """dosyaları yazar; (türler, tur.json'daki `denizler`, yerlerin hesaplandığı atlasın izi)"""
    J = json.load(open(os.path.join(BURASI, "tur", "deniz.json"), encoding="utf-8")); Z = np.load(os.path.join(BURASI, "tur", "deniz_yerler.npz"))
    h, w = (int(x) for x in Z["sh"]); ac = lambda b, n: np.unpackbits(b)[:n * h * w].reshape(n, h, w).astype(bool); kara = ac(Z["kara"], 13)
    # bugünkü karanın içine iki hücre taşar: çizilen ince kıyı ile ızgaranın kıyısı arasında boşluk kalmasın (alanlar ham maskeden)
    tas = lambda m: m | (ndimage.binary_dilation(m, np.ones((3, 3)), iterations=2) & kara[12])
    yaz = lambda ad, l: open(os.path.join(data, ad), "wb").write(b"".join(l)); bugun = []
    assert [t["id"] for t in J["turler"]] == Z["kimlik"].tolist()
    for t, b in zip(J["turler"], Z["yer"]):
        l = [kodla(tas(m)) for m in ac(b, 13)]; yaz(os.path.join("tur", t["id"] + ".bin"), l); bugun.append(l[12])
    yaz("deniz_bugun.bin", bugun + [kodla(tas(m)) for m in ac(Z["balik"], len(J["balik"]))]); yaz("deniz_kara.bin", [kodla(m) for m in kara])
    return J["turler"], dict(w=w, h=h, kesit=[round(float(x), 4) for x in Z["kesit"]], balik=J["balik"]), J["iz"]
