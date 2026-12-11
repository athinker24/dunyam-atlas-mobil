# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın levhaları, sınır türleri ve Holosen volkanları (Levhalar katmanı).

    python gercek/uret/levha.py      # birkaç saniye; HAM/pb2002/ ve HAM/gvp/ ister (indirme adresleri README.md)

Dünyam'daki Levhalar katmanının (uretim/tektonik/uygulama.py) gerçek Dünya karşılığı (11 Aralık; sahibi: "gerçek dünya
kısmına eklemediğimiz şeyleri ekle").

Kaynaklar:
  levha ve sınır  Bird 2003, G-Cubed 4(3), 1027: PB2002 modeli, 52 levha, 5.824 sınır adımı. Her adımın Bird türü
                  (STEPCLASS: OSR okyanus sırtı, OTF okyanus dönüşüm fayı, CRB kıta yarığı, CTF kıta dönüşüm fayı, CCB kıta
                  çarpışması, OCB okyanusal yakınsama, SUB dalma-batma) ve göreli hızı (mm/yıl) var; Dünyam'ın tektonik
                  modeli de aynı sınıflamayı kullanır. GeoJSON: github.com/fraxen/tectonicplates.
  volkan          Smithsonian Global Volcanism Program, Volcanoes of the World 5: Holosen volkanları (son ~11.700 yıl).
Dalma yönü PLATEBOUND'daki eğik çizgiden: "NA/PA" (Aleut) üstteki levha soldaki, "NZ\\SA" (And) sağdaki. Dişler üst levha
tarafına çizilir; taraf sınırın iki yanında levha kimliğine bakılarak bulunur.

Çıktı (veri/):
  levha.png   0,25° (1440 x 720), R = levha sırası + 1 (levha.json'daki dizinin), kenarda boyanmamış piksel en yakın levha
  levha.json  levhalar (kod, Türkçe ad, alan, ad yeri), sınırlar (tür, levhalar, ortalama hız, üst levha yanı, çizgi
              0,01° farklarla), volkanlar (ad, tür, son patlama, ülke), sınıf adları
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

AD = {"AF": "Afrika", "AN": "Antarktika", "SO": "Somali", "IN": "Hindistan", "AU": "Avustralya", "EU": "Avrasya",
      "NA": "Kuzey Amerika", "SA": "Güney Amerika", "NZ": "Nazka", "PA": "Pasifik", "AR": "Arabistan", "SU": "Sunda",
      "TI": "Timor", "KE": "Kermadek", "TO": "Tonga", "NI": "Niuafo'ou", "WL": "Woodlark", "MO": "Maoke",
      "SB": "Güney Bismarck", "SS": "Solomon Denizi", "NB": "Kuzey Bismarck", "NH": "Yeni Hebridler", "CA": "Karayip",
      "CO": "Kokos", "OK": "Ohotsk", "JF": "Juan de Fuca", "AP": "Altiplano", "ND": "Kuzey And", "ON": "Okinava",
      "PS": "Filipin Denizi", "AM": "Amur", "CL": "Karolin", "MA": "Mariana", "FT": "Futuna", "SC": "Scotia",
      "SL": "Shetland", "AS": "Ege", "AT": "Anadolu", "YA": "Yangtze", "BU": "Burma", "RI": "Rivera",
      "BH": "Kuş Başı", "MS": "Molucca Denizi", "BS": "Banda Denizi", "MN": "Manus", "CR": "Conway Resifi",
      "BR": "Balmoral Resifi", "EA": "Paskalya", "JZ": "Juan Fernández", "GP": "Galapagos", "SW": "Sandwich", "PM": "Panama"}
SINIF = {"OSR": "okyanus sırtı", "OTF": "okyanus dönüşüm fayı", "OCB": "okyanusal yakınsama", "SUB": "dalma-batma",
         "CRB": "kıta yarığı", "CTF": "kıta dönüşüm fayı", "CCB": "kıta çarpışması"}
N_Y, N_X = 720, 1440


def halkalar(g):
    return [g["coordinates"][0]] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]


def main():
    ham = os.path.join(O.HAM, "pb2002")
    P = json.load(open(os.path.join(ham, "PB2002_plates.json")))["features"]
    S = json.load(open(os.path.join(ham, "PB2002_steps.json")))["features"]
    kodlar = []
    for f in P:
        if f["properties"]["Code"] not in kodlar:
            kodlar.append(f["properties"]["Code"])
    # levha kimliği: küçük levhalar sonra boyanır (büyük çokgen küçüğü örtmesin); boylam ±180 dışına taşan halka kaydırılarak
    im = Image.new("L", (N_X, N_Y), 0); d = ImageDraw.Draw(im)
    alan_sirasi = []
    for f in P:
        for h in halkalar(f["geometry"]):
            a = np.array(h, float)
            alan = abs(np.sum(a[:-1, 0] * a[1:, 1] - a[1:, 0] * a[:-1, 1])) / 2
            alan_sirasi.append((alan, kodlar.index(f["properties"]["Code"]) + 1, a))
    for _, k, a in sorted(alan_sirasi, key=lambda t: -t[0]):
        for kay in (-360, 0, 360):
            x = (a[:, 0] + kay + 180) / 360 * N_X; y = (90 - a[:, 1]) / 180 * N_Y
            if x.max() < 0 or x.min() > N_X:
                continue
            d.polygon(list(zip(x, y)), fill=k)
    kim = np.array(im)
    bos = kim == 0
    if bos.any():
        _, (ii, jj) = ndimage.distance_transform_edt(bos, return_indices=True)
        kim = kim[ii, jj]
    print("boş piksel %.4f (en yakın levhayla dolduruldu)" % bos.mean())
    Image.fromarray(kim.astype(np.uint8)).save(os.path.join(O.VERI, "levha.png"), optimize=True)
    lat = 90 - (np.arange(N_Y) + 0.5) * 180 / N_Y
    w = np.cos(np.radians(lat))[:, None] * np.ones((1, N_X))
    km2 = 4 * np.pi * 6371.0 ** 2 / w.sum()
    levhalar = []
    for i, k in enumerate(kodlar):
        m = kim == i + 1
        yy, xx = np.nonzero(m)
        # ad yeri: levhanın en iç noktası (kenara en uzak piksel)
        ic = ndimage.distance_transform_edt(m)
        y0, x0 = np.unravel_index(np.argmax(ic * np.cos(np.radians(lat))[:, None]), m.shape)
        levhalar.append(dict(k=k, ad=AD.get(k, k), alan=round(float(w[m].sum() * km2 / 1e6), 2),
                             yer=[round(float(lat[y0]), 1), round(float(-180 + (x0 + 0.5) * 360 / N_X), 1)]))

    def levha_at(lo, la):
        x = int((lo + 180) / 360 * N_X) % N_X; y = min(N_Y - 1, max(0, int((90 - la) / 180 * N_Y)))
        return kodlar[kim[y, x] - 1]
    # sınırlar: aynı levha çifti ve türde ardışık adımlar tek çizgi
    sinirlar = []; cur = None
    for f in S:
        p = f["properties"]; c = f["geometry"]["coordinates"]
        anah = (p["PLATEBOUND"], p["STEPCLASS"])
        if cur and cur["anah"] == anah and abs(cur["p"][-1][0] - c[0][0]) < 1e-6 and abs(cur["p"][-1][1] - c[0][1]) < 1e-6:
            cur["p"].append(c[-1]); cur["v"].append(p["VELOCITYLE"]); cur["L"].append(p["STEPLENGTH"])
        else:
            cur = dict(anah=anah, p=[c[0], c[-1]], v=[p["VELOCITYLE"]], L=[p["STEPLENGTH"]]); sinirlar.append(cur)
    out = []
    for s in sinirlar:
        pb, cls = s["anah"]
        sol, sag = pb.replace("\\", "/").replace("-", "/").split("/")[:2]
        ust = sol if "/" in pb else sag if "\\" in pb else None
        u = 0
        if ust and cls in ("SUB", "OCB", "CCB"):
            # çizginin ortasında sol normal yönünde ~60 km öteye bak: üst levha o yandaysa +1
            a = np.array(s["p"], float); i = len(a) // 2; i0, i1 = max(0, i - 1), min(len(a) - 1, i + 1)
            dx = (a[i1, 0] - a[i0, 0]) * np.cos(np.radians(a[i, 1])); dy = a[i1, 1] - a[i0, 1]; n = np.hypot(dx, dy) or 1
            nx, ny = -dy / n, dx / n
            ofs = 0.55
            lp = levha_at(a[i, 0] + nx * ofs / max(np.cos(np.radians(a[i, 1])), 0.2), a[i, 1] + ny * ofs)
            rp = levha_at(a[i, 0] - nx * ofs / max(np.cos(np.radians(a[i, 1])), 0.2), a[i, 1] - ny * ofs)
            u = 1 if lp == ust else -1 if rp == ust else 0
        L = np.array(s["L"]); v = float(np.sum(np.array(s["v"]) * L) / L.sum())
        a = np.round(np.array(s["p"]) * 100).astype(int)
        kod = np.concatenate([a[:1], np.diff(a, axis=0)]).ravel().tolist()
        out.append(dict(s=cls, l=[AD.get(sol, sol), AD.get(sag, sag)], ust=AD.get(ust) if ust else None, u=u,
                        v=round(v, 1), km=round(float(L.sum())), p=kod))
    print("sınır çizgisi %d (adım %d); dişli %d, yönü bulunamayan %d" % (len(out), len(S), sum(1 for o in out if o["u"]),
          sum(1 for o in out if o["ust"] and o["s"] in ("SUB", "OCB", "CCB") and not o["u"])))
    tur_km = {}
    for o in out:
        tur_km[o["s"]] = tur_km.get(o["s"], 0) + o["km"]
    print({k: round(v) for k, v in sorted(tur_km.items(), key=lambda t: -t[1])})
    # volkanlar
    V = json.load(open(os.path.join(O.HAM, "gvp", "holosen.json")))["features"]
    volkan = []
    for f in V:
        p = f["properties"]; lo, la = f["geometry"]["coordinates"][:2]
        son = p.get("Last_Eruption_Year")
        volkan.append([round(lo, 2), round(la, 2), p.get("Volcano_Name"), p.get("Primary_Volcano_Type"),
                       son if isinstance(son, (int, float)) else None, p.get("Country")])
    print("volkan %d, son patlaması 1900 sonrası %d" % (len(volkan), sum(1 for v in volkan if v[4] is not None and v[4] >= 1900)))
    veri = dict(ne="Gerçek Dünya'nın levhaları (gercek/uret/levha.py)",
                kaynak="Bird 2003, G-Cubed 4, 1027 (PB2002); Smithsonian GVP, Volcanoes of the World 5 (Holosen)",
                siniflar=SINIF, levhalar=levhalar, sinirlar=out, volkanlar=volkan,
                tur_km={k: round(v) for k, v in tur_km.items()})
    with open(os.path.join(O.VERI, "levha.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    print("levha.json %.0f KB, levha.png %.0f KB" % (os.path.getsize(os.path.join(O.VERI, "levha.json")) / 1024,
                                                    os.path.getsize(os.path.join(O.VERI, "levha.png")) / 1024))


if __name__ == "__main__":
    main()
