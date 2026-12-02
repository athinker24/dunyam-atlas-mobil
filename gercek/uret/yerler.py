# -*- coding: utf-8 -*-
"""Yer adı dizini (çevrimdışı arama ve haritadaki şehir adları).

    python gercek/uret/yerler.py

Kaynaklar:
  Natural Earth 10m (kamu malı): yerleşimler (Türkçe adlarıyla, NAME_TR), coğrafi
    bölgeler, dağ doruğu ve çukurlar, denizler, göller, nehirler
  GeoNames cities15000 (CC BY 4.0): nüfusu 15 binden büyük ~34 bin yerleşim; Natural
    Earth'te olmayanlar eklenir, Latin yazılı diğer adları arama anahtarı olur

  yerler.json  {"tip": [...], "ulke": [...], "y": [[ad, boylam*100, enlem*100, tip,
               önem, ülke, anahtarlar, kutu], ...]}
               önem: büyük = önemli (nüfusun log'u ya da ölçek sırası); anahtarlar
               "|" ile ayrılmış başka adlar; kutu [batı, güney, doğu, kuzey]*100
               (çokgen ve çizgi için, yoksa 0)
  etiket.json  haritada gösterilecek şehirler: [[ad, boylam*100, enlem*100, sıra, başkent]]
               sıra küçük = uzaktan görünür (Natural Earth MIN_ZOOM)
"""
import io
import json
import math
import os
import sys
import unicodedata
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ortak as O  # noqa: E402

TIPLER = ["şehir", "başkent", "bölge", "doruk", "çukur", "deniz", "göl", "nehir", "ova", "çöl", "ada",
          "yarımada", "dağlar", "plato", "vadi", "körfez", "boğaz", "burun", "yer", "şelale", "sulak alan", "geçit", "resif"]


def oku(zipad):
    import shapefile
    z = zipfile.ZipFile(os.path.join(O.HAM, zipad))
    ad = [n for n in z.namelist() if n.endswith(".shp")][0][:-4]
    r = shapefile.Reader(shp=io.BytesIO(z.read(ad + ".shp")), dbf=io.BytesIO(z.read(ad + ".dbf")),
                         shx=io.BytesIO(z.read(ad + ".shx")), encoding="utf-8", encodingErrors="replace")
    alan = [f[0].lower() for f in r.fields[1:]]
    for s in r.iterShapeRecords():
        yield dict(zip(alan, s.record)), s.shape


def katla(s):
    s = s.replace("ı", "i").replace("İ", "i")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s.lower().strip()


def latin(s):
    return all(ord(c) < 0x250 or c in "ʻʼ’'" for c in s)


def tip_bul(fc):
    fc = (fc or "").lower()
    for anahtar, t in (("mountain", "doruk"), ("peak", "doruk"), ("waterfall", "şelale"), ("wetland", "sulak alan"),
                       ("gorge", "vadi"), ("reef", "resif"), ("pen/cape", "yarımada"), ("spot elevation", "doruk"), ("depression", "çukur"), ("pass", "geçit"),
                       ("sea", "deniz"), ("ocean", "deniz"), ("bay", "körfez"), ("gulf", "körfez"), ("sound", "boğaz"),
                       ("strait", "boğaz"), ("channel", "boğaz"), ("fjord", "körfez"), ("lagoon", "körfez"),
                       ("lake", "göl"), ("reservoir", "göl"), ("river", "nehir"), ("desert", "çöl"),
                       ("island", "ada"), ("peninsula", "yarımada"), ("range", "dağlar"), ("mts", "dağlar"),
                       ("plateau", "plato"), ("valley", "vadi"), ("plain", "ova"), ("lowland", "ova"),
                       ("basin", "ova"), ("delta", "ova"), ("cape", "burun"), ("isthmus", "yer"), ("coast", "yer"), ("pole", "yer"), ("inlet", "körfez"),
                       ("tundra", "bölge"), ("foothill", "dağlar"), ("geoarea", "bölge"), ("continent", "bölge")):
        if anahtar in fc:
            return t
    return "bölge"


def kutu(shape):
    b = shape.bbox
    return [int(round(b[0] * 100)), int(round(b[1] * 100)), int(round(b[2] * 100)), int(round(b[3] * 100))]


def main():
    # ülke adları (ISO A2 -> Türkçe)
    ulke_ad = {}
    for rec, _ in oku("ne_10m_admin_0_countries.zip"):
        for k in ("iso_a2", "iso_a2_eh", "wb_a2"):
            iso = rec.get(k)
            if iso and iso != "-99" and iso not in ulke_ad:
                ulke_ad[iso] = rec.get("name_tr") or rec.get("name")
    ulkeler, ulke_i = [], {}

    def ui(ad):
        ad = ad or ""
        if ad not in ulke_i:
            ulke_i[ad] = len(ulkeler); ulkeler.append(ad)
        return ulke_i[ad]

    y, etiket, nokta = [], [], []
    for rec, sh in oku("ne_10m_populated_places.zip"):
        ad = (rec.get("name_tr") or rec.get("name") or "").strip()
        if not ad:
            continue
        lon, lat = sh.points[0]
        bas = "capital" in (rec.get("featurecla") or "").lower() and "admin-1" not in (rec.get("featurecla") or "").lower()
        pop = max(int(rec.get("pop_max") or 0), 1)
        ulke = ulke_ad.get(rec.get("iso_a2")) or rec.get("adm0name")
        anahtar = {rec.get("name"), rec.get("nameascii"), rec.get("name_en")} - {None, "", ad}
        y.append([ad, round(lon * 100), round(lat * 100), TIPLER.index("başkent" if bas else "şehir"),
                  round(math.log10(pop) * 10), ui(ulke), "|".join(sorted(anahtar)), 0])
        nokta.append((lon, lat, katla(rec.get("name") or ad)))
        etiket.append([ad, round(lon * 100), round(lat * 100), float(rec.get("min_zoom") or 9), 1 if bas else 0])
    ne_say = len(y)
    # GeoNames: Natural Earth'te olmayan yerleşimler
    from scipy.spatial import cKDTree
    agac = cKDTree(np.array([(a, b) for a, b, _ in nokta]))
    z = zipfile.ZipFile(os.path.join(O.HAM, "cities15000.zip"))
    eklenen = 0
    for satir in z.read("cities15000.txt").decode("utf-8").splitlines():
        f = satir.split("\t")
        ad, ascii_, diger, lat, lon, ulke, pop = f[1], f[2], f[3], float(f[4]), float(f[5]), f[8], int(f[14] or 0)
        yakin = agac.query_ball_point((lon, lat), 0.08)
        kad = katla(ad)
        if any(nokta[i][2] == kad or nokta[i][2] == katla(ascii_) for i in yakin):
            continue
        anahtar = []
        for a in diger.split(","):
            a = a.strip()
            if len(a) < 3 or not latin(a) or any(ch.isdigit() for ch in a) or a in (ad, ascii_):
                continue
            k = katla(a)
            if k not in (katla(x) for x in anahtar) and k != kad:
                anahtar.append(a)
            if len(anahtar) >= 6:
                break
        if ascii_ and ascii_ != ad:
            anahtar.insert(0, ascii_)
        y.append([ad, round(lon * 100), round(lat * 100), TIPLER.index("şehir"), round(math.log10(max(pop, 1)) * 10),
                  ui(ulke_ad.get(ulke, ulke)), "|".join(anahtar), 0])
        eklenen += 1
    # doğal yerler
    for zipad in ("ne_10m_geography_regions_points.zip", "ne_10m_geography_regions_elevation_points.zip",
                  "ne_10m_geography_regions_polys.zip", "ne_10m_geography_marine_polys.zip",
                  "ne_10m_lakes.zip", "ne_10m_rivers_lake_centerlines.zip"):
        gorulen = {}
        for rec, sh in oku(zipad):
            ad = (rec.get("name_tr") or rec.get("name") or "").strip()
            if not ad or not sh.points:
                continue
            fc = rec.get("featurecla") or ""
            t = "göl" if "lakes" in zipad else "nehir" if "rivers" in zipad else tip_bul(fc)
            if "lake centerline" in fc.lower():
                continue
            onem = 40 - 3 * int(rec.get("scalerank") or 10)
            ek = rec.get("name") if rec.get("name") and rec.get("name") != ad else ""
            if "elevation" in zipad and rec.get("elevation"):
                ek = (ek + "|" if ek else "") + "%d m" % int(rec["elevation"])
            if sh.shapeType in (1, 11, 21):
                lon, lat = sh.points[0]; kt = 0
            else:
                kt = kutu(sh)
                lon, lat = (kt[0] + kt[2]) / 200, (kt[1] + kt[3]) / 200
            anah = (ad, t)
            if anah in gorulen:       # aynı adlı parçalar (nehir kolları): kutuyu genişlet
                e = y[gorulen[anah]]
                if e[7] and kt:
                    e[7] = [min(e[7][0], kt[0]), min(e[7][1], kt[1]), max(e[7][2], kt[2]), max(e[7][3], kt[3])]
                    e[1], e[2] = (e[7][0] + e[7][2]) // 2, (e[7][1] + e[7][3]) // 2
                continue
            gorulen[anah] = len(y)
            y.append([ad, round(lon * 100), round(lat * 100), TIPLER.index(t), onem, ui(""), ek, kt])
    for e in y:
        e[1], e[2] = int(e[1]), int(e[2])
    etiket.sort(key=lambda e: e[3])
    with open(os.path.join(O.VERI, "yerler.json"), "w", encoding="utf-8") as f:
        json.dump({"tip": TIPLER, "ulke": ulkeler, "y": y,
                   "kaynak": "Natural Earth 10m (kamu malı); GeoNames cities15000 (CC BY 4.0)"},
                  f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(O.VERI, "etiket.json"), "w", encoding="utf-8") as f:
        json.dump(etiket, f, ensure_ascii=False, separators=(",", ":"))
    print("yer", len(y), "NE yerleşim", ne_say, "GeoNames ek", eklenen,
          "boyut", os.path.getsize(os.path.join(O.VERI, "yerler.json")) // 1024, "KB",
          "etiket", len(etiket), os.path.getsize(os.path.join(O.VERI, "etiket.json")) // 1024, "KB")


if __name__ == "__main__":
    main()
