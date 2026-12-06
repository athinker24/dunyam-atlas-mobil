"""Motoru gerçek Dünya'da koş ve WorldClim 2.1 (1970-2000) ile karşılaştır (6 Aralık).

    python dogrulama/kiyas.py [--res 1.0] [--p '{"storm_c": 60}'] [--ad deneme]

Ölçütler (kara, 60°G-75°K, Antarktika ve Grönland hariç, alan ağırlıklı):
  yıllık yağış: model ve gözlem ortalaması, uzamsal korelasyon (r, log r)
  kış (kuzeyde Ara-Oca-Şub) ve yaz (Haz-Tem-Ağu) yağışı 35-70°K'de kıyıdan uzaklık dilimlerine göre model/gözlem oranı
  mevsimsellik: en kurak / en yağışlı ay oranı (kara ortalaması)
Sonuç DOGRULAMA_IS/kiyas_<ad>.json ve ekrana.
"""
import os, sys, json, argparse, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from motor import grid as G, model

HAM = os.environ.get("GERCEK_HAM", "")
IS = os.environ.get("DOGRULAMA_IS", "/tmp/dogrulama")
DILIM = [(0, 300), (300, 700), (700, 1200), (1200, 2000), (2000, 5000)]


def worldclim_prec(lat, lon):
    """Aylık yağış (12, ny, nx), model ızgarasının hücrelerine alan ortalaması (2,5′ → hücre)."""
    out = np.full((12, len(lat), len(lon)), np.nan, np.float32)
    dl = abs(lat[1] - lat[0])
    for m in range(12):
        a = np.array(Image.open(os.path.join(HAM, "wc", "wc2.1_2.5m_prec_%02d.tif" % (m + 1)))).astype(np.float32)
        a[a < 0] = np.nan                                         # boş değer (-32768 ya da -3.4e38)
        k = int(round(dl * 24))                                  # 2,5′ piksel / hücre
        H, W = a.shape
        b = a[: H // k * k, : W // k * k].reshape(H // k, k, W // k, k)
        with np.errstate(all="ignore"):
            ort = np.nanmean(b, axis=(1, 3)); pay = np.isfinite(b).mean(axis=(1, 3))
        ort[pay < 0.5] = np.nan
        blat = 90 - (np.arange(H // k) + 0.5) * dl; blon = -180 + (np.arange(W // k) + 0.5) * dl
        ii = np.clip(np.round((90 - lat) / dl - 0.5).astype(int), 0, len(blat) - 1)
        jj = np.clip(np.round((lon + 180) / dl - 0.5).astype(int), 0, len(blon) - 1)
        out[m] = ort[ii][:, jj]
    return out


def kos(res, ek):
    w = json.load(open(os.path.join(IS, "dunya.json"), encoding="utf-8"))
    w["params"] = {**w["params"], **ek}
    fd, yol = tempfile.mkstemp(suffix=".json"); os.close(fd)
    json.dump(w, open(yol, "w")); W = G.World.load(yol); os.remove(yol)
    hm = W.heightmap
    g = G.from_heightmap(hm["file"], W, sea_level_value=hm["sea_level_value"], max_elev_m=hm["max_elev_m"],
                         max_depth_m=hm["max_depth_m"], bounds=tuple(hm["bounds"]), res_deg=res,
                         elev_gamma=hm.get("elev_gamma", 1.0), elev_curve=hm.get("elev_curve"))
    r = model.run(g)
    return g, r


def olc(g, P, O):
    lat, lon = g.lat, g.lon
    LA = np.repeat(lat[:, None], len(lon), 1); LO = np.repeat(lon[None], len(lat), 0)
    m = g.land & (LA > -60) & (LA < 75) & ~((LO > -75) & (LO < -10) & (LA > 59)) & np.isfinite(O).all(0)
    aw = np.cos(np.radians(LA))
    Pa, Oa = P.sum(0), O.sum(0)
    w = aw[m]
    sonuc = {"yillik_model": float(np.average(Pa[m], weights=w)), "yillik_gozlem": float(np.average(Oa[m], weights=w)),
             "r": float(np.corrcoef(Pa[m], Oa[m])[0, 1]), "r_log": float(np.corrcoef(np.log(Pa[m] + 50), np.log(Oa[m] + 50))[0, 1])}
    with np.errstate(all="ignore"):
        sonuc["mevsim_model"] = float(np.average((P.min(0) / np.maximum(P.max(0), 1e-3))[m], weights=w))
        sonuc["mevsim_gozlem"] = float(np.average((O.min(0) / np.maximum(O.max(0), 1e-3))[m], weights=w))
    uz = ndimage.distance_transform_edt(g.land) * g.cell_km
    kuz = m & (LA >= 35) & (LA <= 70)
    for ad, ay in (("kis", [11, 0, 1]), ("yaz", [5, 6, 7])):
        Pm, Om = P[ay].sum(0), O[ay].sum(0)
        sat = []
        for a, b in DILIM:
            d = kuz & (uz > a) & (uz <= b)
            if d.sum() < 5:
                sat.append(None); continue
            pm = float(np.average(Pm[d], weights=aw[d])); om = float(np.average(Om[d], weights=aw[d]))
            sat.append([a, b, round(pm, 1), round(om, 1), round(pm / om, 2)])
        sonuc[ad + "_kiyidan"] = sat
    # Avrasya içi kış: 45-65°K, 30-120°D, kıyıdan > 1000 km
    d = m & (LA > 45) & (LA < 65) & (LO > 30) & (LO < 120) & (uz > 1000)
    sonuc["avrasya_ici_kis"] = [round(float(np.average(P[[11, 0, 1]].sum(0)[d], weights=aw[d])), 1),
                                round(float(np.average(O[[11, 0, 1]].sum(0)[d], weights=aw[d])), 1)]
    return sonuc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=float, default=1.0)
    ap.add_argument("--p", default="{}")
    ap.add_argument("--ad", default="taban")
    a = ap.parse_args()
    g, r = kos(a.res, json.loads(a.p))
    on = os.path.join(IS, "wc_prec_%.2f.npy" % a.res)
    if os.path.exists(on):
        O = np.load(on)
    else:
        O = worldclim_prec(g.lat, g.lon); np.save(on, O)
    s = olc(g, r["precip"], O)
    s["params"] = json.loads(a.p)
    json.dump(s, open(os.path.join(IS, "kiyas_%s.json" % a.ad), "w"), ensure_ascii=False, indent=1)
    np.save(os.path.join(IS, "P_%s.npy" % a.ad), r["precip"].astype(np.float32))
    print(a.ad, json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
