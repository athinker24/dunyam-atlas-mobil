# -*- coding: utf-8 -*-
"""İdari sınırlar: il / eyalet (1. kademe) ve ilçe (2. kademe), döşemeli çizgi verisi.

    python gercek/uret/idari.py         # pyarrow ve shapely ister (yalnız üretim)

Kaynaklar:
  1. kademe  Natural Earth 10m admin-1 (kamu malı), Türkçe adla (NAME_TR varsa)
  2. kademe  geoBoundaries CGAZ ADM2 (Runfola vd. 2020, CC BY 4.0), ~49 bin birim;
             ADM2'si olmayan ülkelerde CGAZ'ın ADM1 dolgusu. Ham: source.coop
             tge-labs/admin-boundaries/geoBoundaries/geoBoundariesCGAZ_ADM2.parquet

  idari/1/x_y.json  z2 döşemesi (45°)
  idari/2/x_y.json  z3 döşemesi (22.5°)
     {"o": çizgi ölçeği, "c": [çizgi, ...],            iç sınır çizgileri, döşemeye kırpılmış
      "q": birim ölçeği, "f": [[ad, ülke, [lx, ly], [halka, ...]], ...]}   kart ve etiket için birimler
Çizgiler yalnız aynı ülkedeki iki birimin ortak sınırıdır: kıyı ve ülke sınırı çizilmez (ülke sınırı
ayrı katman). 1. kademe Natural Earth admin-1 lines dosyasından, 2. kademe ülke ülke birimlerin
sınırlarının birleşiminden ülkenin dış sınırı çıkarılarak. Çizgi 0.001° (×1000), Douglas-Peucker
1: 0.003°, 2: 0.002°; birim halkaları kaba (×200, 1: 0.01°, 2: 0.006°), yalnız "hangi ilçe" araması için.
Koordinat [x0, y0, dx1, dy1, ...] tamsayı. Birim, kutusunun değdiği her döşemeye yazılır.
"""
import io
import json
import os
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

AYAR = {1: {"z": 2, "olcek": 200, "eps": 0.01, "c_eps": 0.003}, 2: {"z": 3, "olcek": 200, "eps": 0.006, "c_eps": 0.002}}
C_OLCEK = 1000


def halkalar(geom):
    from shapely.geometry import MultiPolygon, Polygon
    ps = geom.geoms if isinstance(geom, MultiPolygon) else [geom] if isinstance(geom, Polygon) else []
    for p in ps:
        yield np.asarray(p.exterior.coords)
        for i in p.interiors:
            yield np.asarray(i.coords)


def kodla(h, olcek):
    q = np.round(h * olcek).astype(np.int64)
    d = np.vstack([q[:1], np.diff(q, axis=0)])
    d = d[(d != 0).any(1) | (np.arange(len(d)) == 0)]
    return d.ravel().tolist() if len(d) >= 3 else None


def cizgiler(geom):
    from shapely.geometry import LineString, MultiLineString, GeometryCollection
    if isinstance(geom, LineString):
        yield np.asarray(geom.coords)
    elif isinstance(geom, (MultiLineString, GeometryCollection)):
        for g in geom.geoms:
            yield from cizgiler(g)


def ic_sinir(geoms):
    """Bir ülkenin birimleri: ortak sınırlar (birimlerin sınırlarının birleşimi eksi dış sınır)."""
    import shapely
    import shapely.geometry
    geoms = [p for g in geoms for p in shapely.get_parts(shapely.make_valid(g)) if p.geom_type in ("Polygon", "MultiPolygon")]
    if len(geoms) < 2:
        return shapely.geometry.GeometryCollection()
    try:
        m = shapely.union_all([g.boundary for g in geoms], grid_size=1e-6)
        o = shapely.union_all(geoms, grid_size=1e-6).boundary
    except shapely.errors.GEOSException:
        geoms = [g.buffer(0) for g in geoms]
        m = shapely.union_all([g.boundary for g in geoms], grid_size=1e-5)
        o = shapely.union_all(geoms, grid_size=1e-5).boundary
    if o is None or m is None:
        return shapely.geometry.GeometryCollection()
    return shapely.line_merge(m.difference(o.buffer(2e-4)))


def yaz(kad, birimler, cizgi):
    a = AYAR[kad]
    n = 2 ** a["z"]; dd = 180 / n
    dos = {}
    for ad, ulke, lp, geom in birimler:
        g = geom.simplify(a["eps"], preserve_topology=False)
        if g.is_empty:
            continue
        hs = [c for c in (kodla(h, a["olcek"]) for h in halkalar(g)) if c]
        if not hs:
            continue
        x0, y0, x1, y1 = geom.bounds
        oge = [ad, ulke, [round(lp[0], 3), round(lp[1], 3)], hs]
        for tx in range(max(0, int((x0 + 180) // dd)), min(2 * n - 1, int((x1 + 180) // dd)) + 1):
            for ty in range(max(0, int((90 - y1) // dd)), min(n - 1, int((90 - y0) // dd)) + 1):
                dos.setdefault((tx, ty), []).append(oge)
    import shapely
    from shapely.geometry import box
    cdos = {}
    for ln in cizgi:
        x0, y0, x1, y1 = ln.bounds
        for tx in range(max(0, int((x0 + 180) // dd)), min(2 * n - 1, int((x1 + 180) // dd)) + 1):
            for ty in range(max(0, int((90 - y1) // dd)), min(n - 1, int((90 - y0) // dd)) + 1):
                k = shapely.clip_by_rect(ln, tx * dd - 180, 90 - (ty + 1) * dd, (tx + 1) * dd - 180, 90 - ty * dd)
                for c in cizgiler(k.simplify(a["c_eps"], preserve_topology=False)):
                    q = kodla(c, C_OLCEK) if len(c) >= 2 else None
                    if q is None and len(c) == 2:
                        qq = np.round(c * C_OLCEK).astype(np.int64)
                        q = [int(qq[0, 0]), int(qq[0, 1]), int(qq[1, 0] - qq[0, 0]), int(qq[1, 1] - qq[0, 1])]
                    if q:
                        cdos.setdefault((tx, ty), []).append(q)
    kok = os.path.join(O.VERI, "idari", str(kad))
    os.makedirs(kok, exist_ok=True)
    for f in os.listdir(kok):
        os.remove(os.path.join(kok, f))
    top = 0
    for k in set(dos) | set(cdos):
        yol = os.path.join(kok, "%d_%d.json" % k)
        with open(yol, "w", encoding="utf-8") as fh:
            json.dump({"o": C_OLCEK, "c": cdos.get(k, []), "q": a["olcek"], "f": dos.get(k, [])}, fh,
                      ensure_ascii=False, separators=(",", ":"))
        top += os.path.getsize(yol)
    print("kademe", kad, "birim", len(birimler), "döşeme", len(set(dos) | set(cdos)), "boyut %.1f MB" % (top / 1e6), flush=True)
    return sorted("%d_%d" % k for k in set(dos) | set(cdos))


def main():
    import shapefile
    from shapely.geometry import shape
    # ülke adları (ISO3 -> Türkçe)
    ulke3 = {}
    z = zipfile.ZipFile(os.path.join(O.HAM, "ne_10m_admin_0_countries.zip"))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="utf-8", encodingErrors="replace")
    alan = [f[0].lower() for f in r.fields[1:]]
    for rec in r.records():
        d = dict(zip(alan, rec))
        for k in ("adm0_a3", "iso_a3", "iso_a3_eh", "gu_a3"):
            if d.get(k) and d[k] != "-99":
                ulke3.setdefault(d[k], d.get("name_tr") or d.get("name"))
    # 1. kademe: Natural Earth admin-1
    z = zipfile.ZipFile(os.path.join(O.HAM, "ne_10m_admin_1_states_provinces.zip"))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="utf-8", encodingErrors="replace")
    alan = [f[0].lower() for f in r.fields[1:]]
    b1 = []
    for s in r.iterShapeRecords():
        d = dict(zip(alan, s.record))
        g = shape(s.shape.__geo_interface__)
        if g.is_empty:
            continue
        isim = (d.get("name_tr") or d.get("name") or "").strip()
        lp = (d.get("longitude"), d.get("latitude"))
        if lp[0] is None or lp[1] is None or not g.buffer(0).contains(__import__("shapely").geometry.Point(lp)):
            p = g.representative_point(); lp = (p.x, p.y)
        b1.append((isim, ulke3.get(d.get("adm0_a3"), d.get("admin") or ""), lp, g))
    from shapely.geometry import LineString
    c1 = []
    z = zipfile.ZipFile(os.path.join(O.HAM, "ne_10m_admin_1_states_provinces_lines.zip"))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="utf-8", encodingErrors="replace")
    for sh in r.shapes():
        pts = sh.points; parts = list(sh.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            if parts[i + 1] - parts[i] >= 2:
                c1.append(LineString(pts[parts[i]:parts[i + 1]]))
    v1 = yaz(1, b1, c1)
    # 2. kademe: geoBoundaries CGAZ ADM2
    import pyarrow.parquet as pq
    from shapely import wkb
    t = pq.read_table(os.path.join(O.HAM, "gb_ADM2.parquet"), columns=["shapeName", "shapeGroup", "shapeType", "geometry"])
    b2, grup_g = [], {}
    for isim, grup, tip, geo in zip(*(t.column(c).to_pylist() for c in ("shapeName", "shapeGroup", "shapeType", "geometry"))):
        if tip not in ("ADM2", "ADM1"):
            continue
        g = wkb.loads(geo)
        if g.is_empty:
            continue
        p = g.representative_point()
        b2.append(((isim or "").strip(), ulke3.get(grup, grup), (p.x, p.y), g))
        grup_g.setdefault(grup, []).append(g)
    c2 = []
    for grup, gs in grup_g.items():
        if len(gs) > 1:
            ic = ic_sinir(gs)
            c2.extend(getattr(ic, "geoms", [ic]))
    print("ilçe iç sınır çizgisi", len(c2), flush=True)
    v2 = yaz(2, b2, c2)
    with open(os.path.join(O.VERI, "idari.json"), "w", encoding="utf-8") as f:
        json.dump({"1": {"z": AYAR[1]["z"], "var": v1}, "2": {"z": AYAR[2]["z"], "var": v2},
                   "kaynak": "1: Natural Earth 10m admin-1 (kamu malı); 2: geoBoundaries CGAZ ADM2 (CC BY 4.0)"},
                  f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
