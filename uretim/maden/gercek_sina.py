"""Maden katmanının laterit kuralını gerçek Dünya'da sınar (17 Aralık; sonuç uretim/maden/README.md).

    python3 -I uretim/maden/gercek_sina.py <worldclim_klasoru> <mrds.csv>

Girdiler repoda değil (büyük, dış veri), ayrı bir klasöre indirilip yolu verilir:
  WorldClim 2.1, 10 dakika: wc2.1_10m_tavg_01..12.tif, wc2.1_10m_prec_01..12.tif, wc2.1_10m_elev.tif (Fick ve Hijmans 2017)
  USGS MRDS: https://mrdata.usgs.gov/mrds/mrds-csv.zip içindeki mrds.csv
Ölçü: kuralın ≥ 0,35 olduğu kara payı (alan ağırlıklı, |enlem| < 60) ile o alana düşen yatak payı; kaldıraç = isabet / alan.
Nokta çevresinde ±1 hücre (~55 km) koordinat payı bırakılır.
"""
import csv, sys, numpy as np
from PIL import Image
from scipy import ndimage
WC, MR = sys.argv[1], sys.argv[2]
P = sum(np.array(Image.open(f"{WC}/wc2.1_10m_prec_{m:02d}.tif")).astype(float) for m in range(1, 13))
T = np.stack([np.array(Image.open(f"{WC}/wc2.1_10m_tavg_{m:02d}.tif")).astype(float) for m in range(1, 13)])
Z = np.array(Image.open(f"{WC}/wc2.1_10m_elev.tif")).astype(float)
kara = (Z > -1000) & (T[0] > -1000)
Tmin = np.where(kara, T.min(0), -99); P = np.where(kara, P, 0); Z = np.where(kara, Z, 0)
rel = ndimage.maximum_filter(Z, 3) - ndimage.minimum_filter(Z, 3)
def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
iklim = ss(Tmin, 15, 18) * ss(P, 1000, 1600)
kural = iklim * ss(rel, 450, 200) * ss(Z, 60, 200)
lat = 90 - (np.arange(1080) + 0.5) / 6; w = np.cos(np.radians(lat))[:, None] * kara * (np.abs(lat)[:, None] < 60)
def pay(m): return float((w * m).sum() / w.sum())
gruplar = {"boksit (laterit)": [], "boksit (karst)": [], "nikel lateriti": []}
csv.field_size_limit(10**8)
for r in csv.DictReader(open(MR, encoding="utf-8", errors="replace")):
    c = " ".join([r["commod1"], r["commod2"], r["commod3"]]).lower()
    t = " ".join([r["dep_type"], r["model"], r["ore"], r["orebody_fm"]]).lower()
    try: la, lo = float(r["latitude"]), float(r["longitude"])
    except ValueError: continue
    if "alumin" in c and ("bauxit" in t or "gibbsit" in t or "laterit" in t):
        gruplar["boksit (karst)" if "karst" in t else "boksit (laterit)"].append((la, lo))
    elif "nickel" in c and "laterit" in t:
        gruplar["nikel lateriti"].append((la, lo))
print("kara alanı payı (|enlem|<60, alan ağırlıklı): iklim kuralı %.1f %%, tam kural %.1f %%" % (100 * pay(iklim >= 0.35), 100 * pay(kural >= 0.35)))
for ad, pts in gruplar.items():
    if not pts: continue
    a = np.array(pts); i = np.clip(((90 - a[:, 0]) * 6).astype(int), 0, 1079); j = np.clip(((a[:, 1] + 180) * 6).astype(int), 0, 2159)
    # nokta çevresi (±1 hücre, ~55 km) içinde kuralın en yükseği: koordinat hatasına pay
    ik = ndimage.maximum_filter(iklim, 3)[i, j] >= 0.35; ku = ndimage.maximum_filter(kural, 3)[i, j] >= 0.35
    print("%-18s n=%5d  iklim kuralında %%%5.1f (kaldıraç %.1f)  tam kuralda %%%5.1f (kaldıraç %.1f)" % (
        ad, len(pts), 100 * ik.mean(), ik.mean() / pay(ndimage.maximum_filter(iklim, 3) >= 0.35), 100 * ku.mean(), ku.mean() / pay(ndimage.maximum_filter(kural, 3) >= 0.35)))
print("--- terim ayrımı (laterit boksit + nikel lateriti)")
pts = np.array(gruplar["boksit (laterit)"] + gruplar["nikel lateriti"])
i = np.clip(((90 - pts[:, 0]) * 6).astype(int), 0, 1079); j = np.clip(((pts[:, 1] + 180) * 6).astype(int), 0, 2159)
for ad, k in [("iklim", iklim), ("iklim × rölyef<450-200", iklim * ss(rel, 450, 200)), ("iklim × rölyef<900-400", iklim * ss(rel, 900, 400)),
              ("iklim × yükseklik>60-200", iklim * ss(Z, 60, 200)), ("iklim × yükseklik>0-30", iklim * ss(Z, 0, 30)),
              ("iklim × rölyef<900-400 × yükseklik>0-30", iklim * ss(rel, 900, 400) * ss(Z, 0, 30))]:
    km = ndimage.maximum_filter(k, 3); h = (km[i, j] >= 0.35).mean(); a = pay(km >= 0.35)
    print("%-42s isabet %%%5.1f  alan %%%5.1f  kaldıraç %.2f" % (ad, 100 * h, 100 * a, h / a))
print("noktalarda rölyef (10', 3x3) medyan %.0f m, yükseklik medyan %.0f m" % (np.median(rel[i, j]), np.median(Z[i, j])))
