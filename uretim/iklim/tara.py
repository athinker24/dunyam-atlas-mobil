"""Bölgeyi bozkır yapacak düğme taraması. python tara.py ad '{"param": deger}' [res]"""
import sys, os, json, time
import numpy as np
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
K = _Y.KOK; _Y.ekle("iklim"); os.chdir(K)
CIKTI = _Y.U("iklim", "_tara"); os.makedirs(CIKTI, exist_ok=True)   # tarama çıktıları (izlenmez)
import uret
from motor import model, koppen
ad, ek = sys.argv[1], json.loads(sys.argv[2]); res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
ozel = {k: ek.pop(k) for k in list(ek) if k in ("bolge_recycle", "sirt_m", "trop_taban_m", "akinti", "bolge", "dag_kes", "dag_ekle")}
w = uret.dunya_yukle()
import dataclasses as _dc
gz = {k: ek.pop(k) for k in list(ek) if k in [f.name for f in _dc.fields(w)]}
if gz: w = _dc.replace(w, **gz)
ozel.update(gz)
w.params.update(ek)
if "akinti" in ozel:
    # {"ad oneki": {"anomaly_c": x, "width_km": y, "olcek": k}}: akinti dosyasinin gecici kopyasi
    _c = json.load(open(os.path.join(_Y.GIRDI, "dunyam.currents.json"), encoding="utf-8"))
    for _a in _c["currents"]:
        for _on, _d in ozel["akinti"].items():
            if _a["name"].startswith(_on):
                for _k, _v in _d.items():
                    if _k == "olcek": _a["anomaly_c"] = [x * _v for x in _a["anomaly_c"]] if isinstance(_a["anomaly_c"], list) else _a["anomaly_c"] * _v
                    else: _a[_k] = _v
    _yol = os.path.join(CIKTI, "akinti_%s.json" % ad)
    json.dump(_c, open(_yol, "w"), ensure_ascii=False)
    w = _dc.replace(w, currents_file=_yol)
assert not uret.bilinmeyen_params({k: v for k, v in w.params.items()})
g = uret.grid_kur(w, res)
LA2, LO2 = np.asarray(g.lat)[:, None], np.asarray(g.lon)[None, :]
if "bolge" in ozel:
    # {"param": deger}: deger yalniz sahibin poligonunda (girdi/bozkir_hedef.json), kenarda ~2 derece yumusak gecis;
    # disarida param dunyanin kendi degerinde (ya da motor varsayilaninda)
    from PIL import Image as _I0, ImageDraw as _D0
    from scipy import ndimage as _nd
    from motor import circulation as _ci, moisture as _mo, maritime as _ma
    _p0 = json.load(open(os.path.join(_Y.GIRDI, "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
    _la, _lo = np.asarray(g.lat), np.asarray(g.lon); _dl0 = _la[0] - _la[1]; _dg0 = _lo[1] - _lo[0]
    _im0 = _I0.new("L", (len(_lo), len(_la)), 0)
    _D0.Draw(_im0).polygon([((x - _lo[0]) / _dg0 + 0.5, (_la[0] - y) / _dl0 + 0.5) for x, y in _p0], fill=1)
    _mk = _nd.gaussian_filter(np.array(_im0).astype(float), 1.0 / _dl0)
    _var = {**_ci.DEFAULTS, **_ma.DEFAULTS, **_mo.DEFAULTS}
    for _k, _v in ozel["bolge"].items():
        _b = w.params.get(_k, _var[_k])
        w.params[_k] = (_b + (_v - _b) * _mk).astype(np.float64)
if "bolge_recycle" in ozel:
    # bölge elipsi (merkez 43K 11.5D, yarı eksen 6° x 17°), kenar 0.3 içinde yumuşak
    e = np.sqrt(((LA2 - 43) / 6.0) ** 2 + ((LO2 - 11.5) / 17.0) ** 2)
    mask = np.clip((1.3 - e) / 0.3, 0, 1)
    lr0 = w.params.get("land_recycle", 0.65)
    w.params["land_recycle"] = (lr0 - (lr0 - ozel["bolge_recycle"]) * mask).astype(np.float32)
if "sirt_m" in ozel:
    # batı kenarında K-G sırt: boylam -6..-2, enlem 36..51, kosinüs profilli
    prof = np.clip(1 - np.abs(LO2 + 4) / 2.0, 0, 1) * ((LA2 >= 36) & (LA2 <= 51))
    import dataclasses
    g = dataclasses.replace(g, elev=np.where(g.land, np.maximum(g.elev, ozel["sirt_m"] * np.sin(np.pi / 2 * prof)), g.elev))
if "trop_taban_m" in ozel:
    import dataclasses
    bant = np.clip(1 - np.abs(LA2 - 5) / 15.0, 0, 1)
    g = dataclasses.replace(g, elev=np.where(g.land, np.maximum(g.elev, ozel["trop_taban_m"] * np.minimum(1, 2 * bant)), g.elev))
if "dag_kes" in ozel:
    # TESHIS: kutudaki karayi ust_m'de kirp (daglarin katkisini olcmek icin; arazi degisikligi degil)
    import dataclasses
    dk = ozel["dag_kes"]; a_, b_, c_, d_ = dk["kutu"]
    kutu = (LA2 >= a_) & (LA2 <= b_) & (LO2 >= c_) & (LO2 <= d_) & g.land
    g = dataclasses.replace(g, elev=np.where(kutu, np.minimum(g.elev, dk["ust_m"]), g.elev),
                            relief=np.where(kutu, np.minimum(g.relief, 150.0), g.relief))
if "dag_ekle" in ozel:
    # DENEME: kutulardaki sirtlari yukselt; 1000 m'de 0, 2000 m ve ustunde tam ek (cukur ve taban degismez)
    import dataclasses
    yuz = np.maximum(g.elev, 0.0); ek_z = np.zeros(g.elev.shape)
    for kt in ozel["dag_ekle"]:
        a_, b_, c_, d_ = kt["kutu"]
        kutu = (LA2 >= a_) & (LA2 <= b_) & (LO2 >= c_) & (LO2 <= d_) & g.land
        ek_z = np.maximum(ek_z, np.where(kutu, kt["m"] * np.clip((yuz - 1000.0) / 1000.0, 0, 1), 0.0))
    g = dataclasses.replace(g, elev=g.elev + ek_z, relief=g.relief + 0.5 * ek_z)
t0 = time.time(); r = model.run(g)
T, P, Kp = r["temp"], r["precip"], r["koppen"]; land = g.land.astype(bool); lat = np.asarray(g.lat); lon = np.asarray(g.lon)
wt = np.cos(np.radians(lat))[:, None] * np.ones(land.shape)
# olcut bolgesi: sahibin 28 Kasim'da isaretledigi poligon (girdi/bozkir_hedef.json)
from PIL import Image as _I, ImageDraw as _D
_p = json.load(open(os.path.join(_Y.GIRDI, "bozkir_hedef.json"), encoding="utf-8"))["poligon"]
_ny, _nx = land.shape; _dl = lat[0] - lat[1]; _dg = lon[1] - lon[0]
_im = _I.new("L", (_nx, _ny), 0)
_D.Draw(_im).polygon([((x - lon[0]) / _dg + 0.5, (lat[0] - y) / _dl + 0.5) for x, y in _p], fill=1)
m = land & np.array(_im).astype(bool)
Py = P.sum(0); Ty = T.mean(0); yaz = P[3:9].sum(0)
esik = 20 * Ty + np.where(yaz >= 0.7 * Py, 280, np.where(Py - yaz >= 0.7 * Py, 0, 140))
ort = lambda a, mm: float((a * wt)[mm].sum() / wt[mm].sum())
br = np.vectorize(lambda c: koppen.BROAD.get(int(c), "?"))(Kp)
pay = lambda mm, ust: 100 * float(wt[mm].sum() / wt[ust].sum())
out = dict(ad=ad, params={**ek, **ozel}, res=res, sure_s=round(time.time() - t0),
           bolge_yagis=round(ort(Py, m)), bolge_BSk=round(pay(m & (Kp == 7), m), 1), bolge_oran=round(ort(Py / np.maximum(esik, 1), m), 2),
           bolge_B=round(pay(m & (br == "B"), m), 1), bolge_BS=round(pay(m & np.isin(Kp, [6, 7]), m), 1),
           grup={x: round(pay(land & (br == x), land), 1) for x in "ABCDE"},
           Aw=round(pay(land & (Kp == 3), land), 1), BS=round(pay(land & np.isin(Kp, [6, 7]), land), 1),
           Cs=round(pay(land & np.isin(Kp, [8, 9, 10]), land), 1), kara_yagis=round(ort(Py, land)),
           bolge_P_ay=[round(ort(P[i], m)) for i in range(12)], bolge_T=round(ort(Ty, m), 1), bolge_esik=round(ort(esik, m)),
           bolge_Tmin=round(ort(T.min(0), m), 1), bolge_Tmax=round(ort(T.max(0), m), 1),
           kara_Tmin=round(ort(T.min(0), land), 1), kara_genlik=round(ort(T.max(0) - T.min(0), land), 1),
           kara_minmax=round(ort(P.min(0) / np.maximum(P.max(0), 1e-6), land), 3),
           Am=round(pay(land & (Kp == 2), land), 1), Af=round(pay(land & (Kp == 1), land), 1),
           muson_doyma=round(100 * float((np.abs(r['pressure_anomaly']) >= w.params.get('monsoon_max_hpa', 25.0) - 1e-9).mean()), 2))
np.savez_compressed(os.path.join(os.path.dirname(__file__), "k_%s_%s.npz" % (ad, res)), K=Kp, Py=Py.astype(np.float32), esik=esik.astype(np.float32), Tmin=T.min(0).astype(np.float32), Tmax=T.max(0).astype(np.float32), Ty=Ty.astype(np.float32), m=m, land=land, lat=lat, lon=lon)
taban = os.path.join(os.path.dirname(__file__), "k_taban_%s.npz" % res)
if ad != "taban" and os.path.exists(taban):
    out["sinif_degisen"] = round(pay(land & (np.load(taban)["K"] != Kp), land), 1)
    out["bolge_disi_degisen"] = round(pay(land & ~m & (np.load(taban)["K"] != Kp), land & ~m), 1)
print(json.dumps(out, ensure_ascii=False))
with open(os.path.join(CIKTI, "sonuc.jsonl"), "a") as fh:
    fh.write(json.dumps(out, ensure_ascii=False) + "\n")
