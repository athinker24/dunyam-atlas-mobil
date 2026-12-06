"""Motor değişikliğinin Dünyam'a etkisi (6 Aralık; veri YAZMAZ).

    python dogrulama/dunyam_etki.py --ad k8 --p '{"eddy_baro_k": 8}' [--res 0.5] [--buzul]

Bugünkü iklim: Köppen ana grup payları, BS/BW, bozkır poligonunda (deney/bozkir_hedef.json) BS, kuzeyde (>= 50°K kara)
Kasım-Mart yağışı ve kar (karHesapla'nın kar payı: -2..+4 °C doğrusal), sınıfı değişen kara (tabana göre).
--buzul: aynı params ile buzul doruğu iklimi (-6 °C, eğiklik 22°, deniz -120 m; buzul/iklim_kos.py ile aynı kural),
buzul/_iklim_6e22_<ad>.npz olarak (buzul/kita_buzu.py okur).
"""
import os, sys, json, argparse, dataclasses
import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
import uret
from motor import model, koppen

IS = os.environ.get("DOGRULAMA_IS", "/tmp/dogrulama")


def dunya(p):
    w = uret.dunya_yukle()
    return dataclasses.replace(w, params={**w.params, **p})


def kar_payi(T):
    return np.clip((4.0 - T) / 6.0, 0, 1)


def ozet(g, r):
    LA = np.repeat(g.lat[:, None], len(g.lon), 1); LO = np.repeat(g.lon[None], len(g.lat), 0)
    aw = np.cos(np.radians(LA)); m = g.land
    K = r["koppen"]
    s = {c: float(np.average(np.array([koppen.BROAD.get(int(x), "?") for x in K[m]]) == c, weights=aw[m])) for c in "ABCDE"}
    kod = {v: k for k, v in koppen.CODES.items()}
    s["BS"] = float(np.average(np.isin(K[m], [kod["BSh"], kod["BSk"]]), weights=aw[m]))
    s["BW"] = float(np.average(np.isin(K[m], [kod["BWh"], kod["BWk"]]), weights=aw[m]))
    s["Cs"] = float(np.average(np.isin(K[m], [kod["Csa"], kod["Csb"], kod["Csc"]]), weights=aw[m]))
    s["kara_yagis"] = float(np.average(r["precip"].sum(0)[m], weights=aw[m]))
    # bozkır poligonu
    # bozkır poligonu: PIL ile ızgaraya çizilir
    from PIL import Image, ImageDraw
    pts = json.load(open(os.path.join(KOK, "deney", "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
    dlo, dla = g.lon[1] - g.lon[0], g.lat[0] - g.lat[1]
    xy = [((x - g.lon[0]) / dlo + 0.5, (g.lat[0] - y) / dla + 0.5) for x, y in pts]
    im = Image.new("1", (len(g.lon), len(g.lat)), 0); ImageDraw.Draw(im).polygon(xy, fill=1)
    ic = np.array(im) & m
    s["bozkir_BS"] = float(np.average(np.isin(K[ic], [kod["BSh"], kod["BSk"]]), weights=aw[ic])) if ic.any() else None
    kuz = m & (LA >= 50)
    ay = [10, 11, 0, 1, 2]
    P, T = r["precip"], r["temp"]
    s["kuzey_kis_yagis"] = float(np.average(P[ay].sum(0)[kuz], weights=aw[kuz]))
    s["kuzey_kis_kar"] = float(np.average((P[ay] * kar_payi(T[ay])).sum(0)[kuz], weights=aw[kuz]))
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ad", required=True); ap.add_argument("--p", default="{}")
    ap.add_argument("--res", type=float, default=0.5); ap.add_argument("--buzul", action="store_true")
    ap.add_argument("--kaydet", action="store_true", help="bugünkü iklimi buzul/_iklim_bugun_<ad>.npz olarak sakla (buzul çağı koşmadan)")
    a = ap.parse_args()
    p = json.loads(a.p)
    w = dunya(p)
    g = uret.grid_kur(w, a.res)
    r = model.run(g)
    s = ozet(g, r)
    taban = os.path.join(IS, "dunyam_K_taban_%.2f.npy" % a.res)
    if a.ad == "taban":
        np.save(taban, r["koppen"])
    elif os.path.exists(taban):
        Kt = np.load(taban); aw = np.cos(np.radians(g.lat))[:, None] * np.ones((1, len(g.lon)))
        s["sinifi_degisen"] = float(np.average((Kt != r["koppen"])[g.land], weights=aw[g.land]))
    s["params"] = p
    json.dump(s, open(os.path.join(IS, "dunyam_%s.json" % a.ad), "w"), ensure_ascii=False, indent=1)
    print(a.ad, json.dumps(s, ensure_ascii=False), flush=True)
    if a.kaydet and not a.buzul:
        np.savez_compressed(os.path.join(KOK, "buzul", "_iklim_bugun_%s.npz" % a.ad), T=r["temp"].astype(np.float32),
                            P=r["precip"].astype(np.float32), elev=g.elev.astype(np.float32), land=g.land,
                            lat=g.lat, lon=g.lon, K=r["koppen"])
    if a.buzul:
        # bugünkü iklim de buzul/ biçiminde (kita_buzu.py'nin erime evresi okur)
        np.savez_compressed(os.path.join(KOK, "buzul", "_iklim_bugun_%s.npz" % a.ad), T=r["temp"].astype(np.float32),
                            P=r["precip"].astype(np.float32), elev=g.elev.astype(np.float32), land=g.land,
                            lat=g.lat, lon=g.lon, K=r["koppen"])
        from motor import grid as G
        wb = dataclasses.replace(w, global_mean_sealevel_temp_c=w.global_mean_sealevel_temp_c - 6.0, axial_tilt_deg=22.0)
        _ds = G.downsample
        G.downsample = lambda elev, block, sl, wraps: _ds(elev + 120.0, block, sl, wraps)
        gb = uret.grid_kur(wb, 0.5)
        G.downsample = _ds
        rb = model.run(gb)
        np.savez_compressed(os.path.join(KOK, "buzul", "_iklim_6e22_%s.npz" % a.ad), T=rb["temp"].astype(np.float32),
                            P=rb["precip"].astype(np.float32), elev=gb.elev.astype(np.float32), land=gb.land,
                            lat=gb.lat, lon=gb.lon, K=rb["koppen"])
        sb = ozet(gb, rb)
        print(a.ad, "buzul çağı:", json.dumps({k: sb[k] for k in ("kuzey_kis_yagis", "kuzey_kis_kar", "kara_yagis")}), flush=True)


if __name__ == "__main__":
    main()
