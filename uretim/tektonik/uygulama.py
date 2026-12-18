"""Uygulamanın tektonik katmanı: data/tektonik.json ve data/levha.png.

    python uretim/tektonik/uygulama.py

Girdi bu klasörün çıktıları (levha_kimlik.png, sinirlar.geojson, ozet.json) ve sahibin paketi
(girdi/tektonik/: bloklar, okyanus tabanı yaşı, geçmiş, tarih); levha modeli yeniden koşulmaz.

- levha.png: harita kutusuna kırpılmış levha kimliği (gri ton = kimlik,
  0 = kutu dışı), kaynak çözünürlüğünde (~0.088°).
- tektonik.json: levhalar (ad, tür, hız, yön, komşular), sınır çizgileri
  (aynı sınır ve sınıftaki ardışık adımlar birleşik; 0.01° fark kodlu),
  volkan kuşakları, kabuk blokları (ad, yaş, renk).
- blok.png ve taban_yasi.png (18 Aralık, son paket): harita kutusunda tuval çözünürlüğünde (0,088°)
  kabuk bloğu kimliği (sahibin 8k blok haritasından kayıtla) ve okyanus tabanı yaşı (My; 254 batık
  kıta, 255 kıta).
- tektonik_gecmis.json: zaman çubuğu için 91 yaşın geri kurgusu (bloklar, okyanus adları, sırtlar,
  hendekler; sadeleştirilmiş, 0,1° fark kodlu) ve sahibin dönemleri ile olayları.

Volkan kuşakları (27 Eylül, sahibi: "volkan kuşakları ile birlikte"):
- Yay volkanları: dalan levhanın üstündeki levhada, dalma hattına paralel.
  Volkan cephesi dalan levhanın ~100-130 km derinliğe indiği yerin üstünde
  (Syracuse ve Abers 2006); hendeğe uzaklık çoğunlukla 100-300 km
  (Dickinson 1973). Burada cephe 150 km, kuşak 150-280 km. Yalnız
  yakınlaşma >= 1 cm/yıl olan dalma ve okyanusal yakınlaşma adımlarında:
  daha yavaşında dalan levha cepheye kadar inmemiş sayılır.
- Kıta çarpışmasında yay yok (Himalaya'da etkin yay volkanı yok); baskın
  sınıfı çarpışma olan sınırın dalma parçaları da sayılmaz.
- Yarık volkanları: kıta yarığı adımlarında, sınırın üstünde (Doğu Afrika
  yarığı bol, Baykal seyrek; burada "seyrek" diye gösterilir).
- Sönmüş kuşak: eski hikâyede güneybatı bloğunun batı kıyısındaydı; 23 Kasım
  hikâyesinde o dalma yok, sönmüş kuşak çizilmez (alan uygulamada duruyor).
Okyanus sırtları da volkaniktir ama su altındadır; ayrı kuşak çizilmez.
"""
import json, math, os
import numpy as np
from PIL import Image

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
R_KM = 6371.0
CEPHE_KM, KUSAK_KM = 150.0, 280.0
YAY_ESIK = 0.5            # cm/yıl (13 Aralık, sahibi: "İç denize bir volkan kuşağı istiyorum"; hikâyede 10 MYÖ Ada yayı volkanları: Ada Hendeği yalnız 0,6-0,7 cm/yıl yaklaşıyor, eski eşik 1,0 bu yayı kaçırıyordu; 0,5 ile yalnız Ada Hendeği eklenir)
KOPRU_KM = 350.0          # dalma sınırında yayı bölen kısa dönüşüm (OTF) kesiminin en uzun boyu; aşağıda "köprü"
PAY = 6.0                 # harita kutusunun dışına taşan pay (derece)


# Okunur metin (3 Aralık, sahibi: "yazım kurallarına uygun olmayan şeyleri düzelt"):
# ozet.json'un notları model çıktısı ve hikâye karşılaştırmasını birlikte taşıyor
# ("Hikâyede: dalma (Subduction), ... 3, 2'nin altına"). Uygulamaya yalnız modelin
# cümlesi gider; özel adın eki kesme işaretiyle ve ünlü uyumuyla yazılır.
AD_DUZELT = {"2'nin doğu açığı": "Kuzey Levhası'nın doğu açığı"}
SINIF_AD = {"OSR": "okyanus sırtı", "OTF": "okyanus dönüşüm fayı", "OCB": "okyanusal yakınsama",
            "SUB": "dalma-batma", "CRB": "kıta yarığı", "CTF": "kıta dönüşüm fayı",
            "CCB": "kıta çarpışması", "PAS": "hareketsiz"}
TUR_AD = {"kıta + okyanus": "kıtasal ve okyanusal kabuk", "kıta": "kıtasal kabuk", "okyanus": "okyanusal kabuk",
          "okyanus (Yeni Mor kalıntısı)": "okyanusal kabuk, Yeni Mor Okyanusu'nun kalıntısı",
          "okyanus (batık Batı Platosu)": "okyanusal kabuk; batık Batı Platosu'nu taşır",
          "okyanus (batık Güney Kıtası)": "okyanusal kabuk; batık Güney Kıtası'nı taşır",
          "ince kıta (çoğu sığ deniz)": "ince kıtasal kabuk, çoğu sığ deniz altında"}
# Kabuk bloklarının renkleri: sahibin paketindeki önizlemeye (bloklar/onizleme.png) yakın; aynı üst parçanın blokları
# aynı renk ailesinde (1 yeşil, 2 turuncu, 3 kırmızı, Köz mavi), ofiyolitler koyu.
BLOK_RENK = {11: (39, 160, 88), 12: (150, 214, 128), 13: (92, 122, 64), 14: (40, 40, 40), 21: (230, 130, 60), 22: (248, 200, 102),
             23: (92, 130, 220), 24: (220, 52, 160), 3: (200, 160, 200), 41: (178, 30, 34), 42: (234, 150, 150), 43: (60, 24, 24),
             51: (100, 100, 190), 52: (98, 190, 190), 53: (28, 28, 64), 6: (205, 205, 110), 7: (120, 205, 205), 8: (205, 128, 56),
             9: (84, 84, 84), 61: (168, 148, 118), 62: (168, 148, 118), 64: (150, 200, 200)}


def _son_unlu(s):
    for c in reversed(s.lower()):
        if c in "aıoueiöü":
            return c
    return "e"


def _ek(ad, tur):
    """Özel ada kesmeyle ek: tamlayan (Levhası'nın, Blok'un) ya da yönelme (Levhası'na, Blok'a)."""
    u = _son_unlu(ad); unlu_son = ad[-1].lower() in "aıoueiöü"
    if tur == "in":
        k = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}[u]
        return "%s'%s%sn" % (ad, "n" if unlu_son else "", k)
    # ünlüyle biten adlar burada hep iyelikli tamlama (Levhası, Bloğu): kaynaştırma n
    k = "a" if u in "aıou" else "e"
    return "%s'%s%s" % (ad, "n" if unlu_son else "", k)


def ad_duzelt(ad):
    ad = AD_DUZELT.get(ad, ad).replace(" (uzak)", "")
    return ("İ" + ad[1:] if ad[:1] == "i" else ad[:1].upper() + ad[1:]) if ad else ad


def not_duzelt(n):
    import re
    if not n:
        return n
    tasarim = n.startswith("[tasarım] ")
    n = n.replace("[tasarım] ", "").split(" Hikâyede:")[0]
    sayi = lambda r: r.replace(".", ",")
    m = re.match(r"^(.+?), (.+?) altına dalıyor \(([\d.]+) cm/yıl\)\.$", n)
    if m:
        n = "%s, %s altına dalıyor; yılda %s cm." % (m[1], _ek(m[2], "in"), sayi(m[3]))
    m = re.match(r"^(.+?), (.+?) levhasına çarpıyor, altına giriyor \(([\d.]+) cm/yıl\)\.$", n)
    if m:
        n = "%s, %s çarpıp altına giriyor; yılda %s cm." % (m[1], _ek(m[2], "e"), sayi(m[3]))
    m = re.match(r"^(.+?) ile (.+?) birbirinden ayrılıyor \(([\d.]+) cm/yıl\)\.$", n)
    if m:
        n = "%s ile %s birbirinden ayrılıyor; yılda %s cm." % (m[1], m[2], sayi(m[3]))
    return n + (" Bu sınır hikâyede yok; atlas için eklendi." if tasarim else "")


def okunur(veri):
    veri["siniflar"] = {k: SINIF_AD.get(k, v) for k, v in veri["siniflar"].items()}
    for s in veri["sinirlar"]:
        s["ad"] = ad_duzelt(s["ad"]); s["n"] = not_duzelt(s["n"])
    for k in veri["kusaklar"] + veri["yariklar"]:
        k["ad"] = ad_duzelt(k["ad"])
    for L in veri["levhalar"].values():
        L["tur"] = TUR_AD.get(L["tur"], L["tur"])
        L["yon"] = {"sabit (çerçeve)": "sabit"}.get(L["yon"], L["yon"])
        if L["yon"].endswith(" (dönerek)"):
            L["yon"] = "dönerek " + L["yon"][:-len(" (dönerek)")]
    return veri


def kutu():
    J = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))
    return J["data"]["regions"]["global"]["bounds"]      # [lon0, lat0, lon1, lat1]


def kimlik():
    a = np.array(Image.open(os.path.join(BURASI, "levha_kimlik.png")))
    ny, nx = a.shape
    return a, ny, nx


def levha_at(a, la, lo):
    ny, nx = a.shape
    i = int(np.clip((90 - la) / 180 * ny, 0, ny - 1)); j = int(((lo + 180) / 360 * nx) % nx)
    return int(a[i, j])


def kaydir(la, lo, yon_km):
    """(dogu, kuzey) km kadar kaydır (küçük uzaklık yaklaşığı)."""
    de, dn = yon_km
    return la + math.degrees(dn / R_KM), lo + math.degrees(de / (R_KM * max(math.cos(math.radians(la)), 0.05)))


def kodla(p):
    X = [int(round(lo * 100)) for lo, la in p]; Y = [int(round(la * 100)) for lo, la in p]
    kod = [X[0], Y[0]]
    for i in range(1, len(X)):
        kod += [X[i] - X[i - 1], Y[i] - Y[i - 1]]
    return kod


def blok_ve_taban(B):
    """data/blok.png ve data/taban_yasi.png: harita kutusu (PAY payıyla), tuval çözünürlüğü. Blok kimliği sahibin 8k Merak
    çerçevesindeki haritasından (girdi/tektonik/bloklar/alt_bloklar_8k.png; 8k piksel = 16k / 2) kayıtla okunur."""
    G = os.path.join(_Y.GIRDI, "tektonik")
    taban = np.array(Image.open(os.path.join(G, "okyanus_tabani_yasi_tuval.png")))
    ny, nx = taban.shape
    i0 = int(np.floor((90 - (B[3] + PAY)) / 180 * ny)); i1 = int(np.ceil((90 - (B[1] - PAY)) / 180 * ny))
    j0 = int(np.floor((B[0] - PAY + 180) / 360 * nx)); j1 = int(np.ceil((B[2] + PAY + 180) / 360 * nx))
    i0, i1 = max(i0, 0), min(i1, ny)
    Image.fromarray(taban[i0:i1, j0:j1].astype(np.uint8), "L").save(os.path.join(KOK, "data", "taban_yasi.png"), optimize=True)
    kesit = [(-180 + j0 * 360 / nx), (90 - i1 * 180 / ny), (-180 + j1 * 360 / nx), (90 - i0 * 180 / ny)]
    K = json.load(open(os.path.join(G, "kayit.json"), encoding="utf-8"))
    b8 = np.array(Image.open(os.path.join(G, "bloklar", "alt_bloklar_8k.png")))
    rr, cc = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
    X16 = (cc - K["ox"]) / K["sx"]; Y16 = (rr - K["oy"]) / K["sy"]          # tuval piksel indisi -> 16k (levhalar.py ll_px16)
    i8 = np.floor(Y16 / 2).astype(int); j8 = np.floor(X16 / 2).astype(int)
    ic = (i8 >= 0) & (i8 < b8.shape[0]) & (j8 >= 0) & (j8 < b8.shape[1])
    blok = np.zeros(i8.shape, np.uint8); blok[ic] = b8[i8[ic], j8[ic]]
    Image.fromarray(blok, "L").save(os.path.join(KOK, "data", "blok.png"), optimize=True)
    BJ = json.load(open(os.path.join(G, "bloklar", "bloklar.json"), encoding="utf-8"))["bloklar"]
    alan = np.cos(np.radians(90 - (np.arange(i0, i1) + 0.5) * 180 / ny))[:, None] * np.ones((1, j1 - j0))
    kara = (blok > 0); top = (alan * kara).sum()
    bloklar = {}
    for b in BJ:
        k = b["kimlik"]
        bloklar[str(k)] = dict(ad=b["ad"], dogum=b["dogum_myo"], birlesme=b.get("birlesme_myo"), levha=b["bugunku_levha"],
                               dayanak=b["dayanak"], renk=list(BLOK_RENK[k]), pay=round(float((alan * (blok == k)).sum() / top), 4))
    print("blok.png %dx%d, %d blok rasterde; taban_yasi.png" % (blok.shape[1], blok.shape[0], len(set(np.unique(blok)) - {0})))
    return bloklar, [round(v, 4) for v in kesit]


def _rdp(p, eps):
    """Ramer-Douglas-Peucker (derece uzayında); p (n, 2)"""
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]; d = b - a; L = np.hypot(*d)
    if L == 0:
        dist = np.hypot(*(p - a).T)
    else:
        dist = np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / L
    i = int(np.argmax(dist))
    if dist[i] <= eps:
        return np.array([a, b])
    return np.vstack([_rdp(p[:i + 1], eps)[:-1], _rdp(p[i:], eps)])


def gecmis_yaz(eps=0.12):
    """data/tektonik_gecmis.json: zaman çubuğu. Yaş başına bloklar (kimlik, halkalar), okyanus adları, sırtlar ve hendekler;
    koordinatlar 0,1° tamsayı, fark kodlu ([x0, y0, dx1, dy1, ...]). Dönemler ve olaylar tarih.json'dan."""
    G = os.path.join(_Y.GIRDI, "tektonik")
    gj = json.load(open(os.path.join(G, "gecmis", "gecmis.geojson"), encoding="utf-8"))["features"]
    T = json.load(open(os.path.join(G, "tarih.json"), encoding="utf-8"))
    kod = lambda a: kodla_n([(x, y) for x, y in a], 10)
    yas = {}
    n0 = n1 = 0
    for f in gj:
        p = f["properties"]; g = f["geometry"]; y = yas.setdefault(p["yas_myo"], dict(b=[], o=[], s=[], h=[]))
        if p["tur"] == "blok":
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                halkalar = []
                for ring in poly:
                    a = np.array(ring, float); n0 += len(a); a = _rdp(a, eps)
                    if len(a) >= 4:
                        n1 += len(a); halkalar.append(kod(a))
                if halkalar:
                    y["b"].append([p["kimlik"]] + [halkalar])
        elif p["tur"] == "okyanus":
            y["o"].append([p["ad"], round(g["coordinates"][0], 1), round(g["coordinates"][1], 1)])
        else:
            a = _rdp(np.array(g["coordinates"], float), eps); n0 += len(g["coordinates"]); n1 += len(a)
            y["s" if p["tur"] == "sirt" else "h"].append(kod(a))
    yaslar = sorted(yas)
    donem = [dict(ad=d["ad"], a=d["aralik_myo"], ozet=d["ozet"], olay=[[o["yas_myo"], o["baslik"], o["aciklama"]] for o in d.get("olaylar", [])])
             for d in T["donemler"]]
    veri = dict(ne="Dünyam tektonik geçmişi (sahibin paketi, girdi/tektonik/gecmis/gecmis.geojson ve tarih.json; tektonik/uygulama.py)",
                yaslar=yaslar, kare=[yas[k] for k in yaslar], donemler=donem,
                not_="400 MYÖ'den eski konumlar şematik; bloklar küre üstünde katı dönmeyle geri kurgulandı.")
    yol = os.path.join(KOK, "data", "tektonik_gecmis.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, separators=(",", ":"))
    print("tektonik_gecmis.json: %d yaş, nokta %d -> %d, %.0f KB" % (len(yaslar), n0, n1, os.path.getsize(yol) / 1024))


def kodla_n(p, olcek):
    X = [int(round(lo * olcek)) for lo, la in p]; Y = [int(round(la * olcek)) for lo, la in p]
    kod = [X[0], Y[0]]
    for i in range(1, len(X)):
        kod += [X[i] - X[i - 1], Y[i] - Y[i - 1]]
    return kod


def main():
    B = kutu()
    icinde = lambda lo, la: B[0] - PAY <= lo <= B[2] + PAY and B[1] - PAY <= la <= B[3] + PAY
    a, ny, nx = kimlik()
    oz = json.load(open(os.path.join(BURASI, "ozet.json"), encoding="utf-8"))
    kim = {k: v["kimlik"] for k, v in json.load(open(os.path.join(BURASI, "levhalar.json"), encoding="utf-8"))["levhalar"].items()}
    ad_sinir = {}; anlam = {}
    # baskın sınıfı kıta çarpışması olan sınırda yay yok (Duvar dikişinin
    # denize değen kısa ucu dalma sayılıyor ama cephe Himalaya gibi)
    baskin = {s["sinir"]: s["baskin_sinif"] for s in sorted(oz["sinirlar"], key=lambda s: s["uzunluk_km"])}
    # sahibin sınır tablosu esas (girdi/tektonik/sinirlar.json): yay yalnız ana türü "dalma" olan sınırda ya da
    # sınırın "yaklasma" türlü kesiminin (enlem, boylam kutusu) içinde (18 Aralık ikinci tur, sahibi: "Yay kuşağını tur
    # dalma olan sınırlarla, ayrıca türü yaklasma olan kesimlerle çiz"). Bird hesabı başka yerde dalma bulsa da yay yok.
    _sj = json.load(open(os.path.join(_Y.GIRDI, "tektonik", "sinirlar.json"), encoding="utf-8"))
    amac = {frozenset(s["levhalar"]): s["tur"] for s in _sj}
    # 18 Aralık üçüncü tur (sahibi: "Yay kuşağını yalnız dalma_kesimleri listesine çiz; kesimlerdeki yaklasma kesimleri Bird
    # ölçümüdür"): yay yalnız sınırın dalma_kesimleri kutularının içinde. Sınırlar adla değil kalıcı "anahtar"la tanınır.
    dalma_k = {frozenset(s["levhalar"]): s.get("dalma_kesimleri", []) for s in _sj}
    ANAHTAR = {frozenset(s["levhalar"]): s["anahtar"] for s in _sj}
    kesim_ad = {frozenset(s["levhalar"]): [k for k in s.get("kesimler", []) if k.get("ad") and k["ad"] != s["ad"]] for s in _sj}
    def kutuda(k, la, lo, pay=0.3):
        return k["enlem"][0] - pay <= la <= k["enlem"][1] + pay and k["boylam"][0] - pay <= lo <= k["boylam"][1] + pay
    def yay_izni(cift, la, lo):
        return any(kutuda(k, la, lo) for k in dalma_k.get(cift, []))
    def cizgi_adi(cift, varsayilan, pts):
        # kesimin kendi adı (ör. Doğu Dil / Orta Blok güney deniz kesimi "Orta Doğu Dil güney açığı"): çizginin orta noktası
        lo, la = pts[len(pts) // 2]
        for k in kesim_ad.get(cift, []):
            if kutuda(k, la, lo, 0.1):
                return k["ad"]
        return varsayilan
    sinir_cift = {s["sinir"]: frozenset(s["levhalar"]) for s in oz["sinirlar"]}
    for s in oz["sinirlar"]:
        ad_sinir[s["sinir"]] = s["ad"]
        anlam[(s["sinir"], frozenset(s["levhalar"]))] = s["anlam"]

    # --- levha.png: kutuya kırpılmış kimlik
    i0 = int(np.floor((90 - B[3]) / 180 * ny)); i1 = int(np.ceil((90 - B[1]) / 180 * ny))
    j0 = int(np.floor((B[0] + 180) / 360 * nx)); j1 = int(np.ceil((B[2] + 180) / 360 * nx))
    kes = a[i0:i1, j0:j1]
    Image.fromarray(kes.astype(np.uint8), "L").save(os.path.join(KOK, "data", "levha.png"), optimize=True)
    kesit = [(-180 + j0 * 360 / nx), (90 - i1 * 180 / ny), (-180 + j1 * 360 / nx), (90 - i0 * 180 / ny)]

    # --- sınırlar: ardışık, aynı sınır/sınıf/üst taraf adımları tek çizgi
    F = json.load(open(os.path.join(BURASI, "sinirlar.geojson"), encoding="utf-8"))["features"]
    cizgiler = []; cur = None
    for f in F:
        p = f["properties"]; c = f["geometry"]["coordinates"]
        if not any(icinde(lo, la) for lo, la in c):
            cur = None; continue
        # dişler (dalma/çarpışma) üst levhanın tarafında: sol mu sağ mı
        u = 0
        if p["ust"]:
            u = 1 if p["ust"] == p["sol"] else -1
        anahtar = (p["sinir"], p["sinif"], u, p["sol"], p["sag"])
        if cur is not None and cur["anahtar"] == anahtar and cur["p"][-1] == tuple(c[0]):
            cur["p"].append(tuple(c[-1])); cur["km"] += p["km"]; cur["y"].append((p["yaklasma"], p["km"]))
        else:
            cur = dict(anahtar=anahtar, p=[tuple(c[0]), tuple(c[-1])], km=p["km"], y=[(p["yaklasma"], p["km"])])
            cizgiler.append(cur)
    sinirlar = []
    for s in cizgiler:
        sinir, sinif, u, sol, sag = s["anahtar"]
        yak = sum(y * k for y, k in s["y"]) / max(sum(k for _, k in s["y"]), 1e-9)
        # dişlerin yönü geometriden: çizginin (p0 -> p1 yönüne göre) sol
        # yanındaki levha üst levha mı. u = +1 sol, -1 sağ, 0 diş yok.
        if u:
            ust_id = kim[sol if u == 1 else sag]; oy = {1: 0, -1: 0}
            for (lo1, la1), (lo2, la2) in zip(s["p"][:-1], s["p"][1:]):
                la, lo = (la1 + la2) / 2, (lo1 + lo2) / 2
                te = (lo2 - lo1) * 111.2 * math.cos(math.radians(la)); tn = (la2 - la1) * 111.2
                Lk = math.hypot(te, tn) or 1
                for sgn in (1, -1):
                    q = kaydir(la, lo, (-tn / Lk * 40 * sgn, te / Lk * 40 * sgn))
                    if levha_at(a, *q) == ust_id:
                        oy[sgn] += 1
            u = 1 if oy[1] >= oy[-1] else -1
        _c = frozenset((sol, sag))
        _ad0 = ad_sinir.get(sinir, sinir); _ad = cizgi_adi(_c, _ad0, s["p"])
        sinirlar.append(dict(ad=_ad, anahtar=ANAHTAR.get(_c) if _ad == _ad0 else None, kesim_anahtari=ANAHTAR.get(_c), s=sinif, u=u, l=[sol, sag], y=round(yak, 1),
                             km=round(s["km"]), n=anlam.get((sinir, frozenset((sol, sag))), ""), p=kodla(s["p"])))

    # --- volkan kuşakları
    # Köprü (8 Aralık, kaya tutarlılığı): yay, hendek kesiminin değil altındaki dalan levhanın ürünüdür. Hendek kıvrılıp
    # levha hareketine paralel döndüğü kısa kesimler sınıflamada dönüşüm (OTF) çıkıyor ve Doğu Hendeği'nin yayını 200-300
    # km'lik boşluklarla bölüyordu; levha ise o kesimin altında da kesintisiz dalıyor. Gezegen çapında kural: baskın sınıfı
    # dalma (SUB) olan bir sınırda, iki yanı aynı üst levhalı yay veren kesimlerle çevrili, toplam boyu KOPRU_KM'den kısa
    # OTF dizisi de yay verir (Sumatra, Aleut gibi eğik dalmalarda yay kesintisizdir).
    def yay_verir(p):
        return p["sinif"] in ("SUB", "OCB") and p["yaklasma"] >= YAY_ESIK and p["ust"] and baskin.get(p["sinir"]) != "CCB"
    kopru = {}                # OTF kesim sırası -> köprünün üst levhası
    i = 0
    while i < len(F):
        p = F[i]["properties"]
        if p["sinif"] == "OTF" and baskin.get(p["sinir"]) == "SUB" and i > 0 and yay_verir(F[i - 1]["properties"]) \
                and F[i - 1]["properties"]["sinir"] == p["sinir"]:
            j = i; boy = 0.0
            while j < len(F) and F[j]["properties"]["sinif"] == "OTF" and F[j]["properties"]["sinir"] == p["sinir"]:
                (a1, b1), (a2, b2) = F[j]["geometry"]["coordinates"][0], F[j]["geometry"]["coordinates"][-1]
                boy += math.hypot((a2 - a1) * 111.2 * math.cos(math.radians((b1 + b2) / 2)), (b2 - b1) * 111.2)
                j += 1
            if j < len(F) and boy <= KOPRU_KM and yay_verir(F[j]["properties"]) and F[j]["properties"]["sinir"] == p["sinir"] \
                    and F[j]["properties"]["ust"] == F[i - 1]["properties"]["ust"]:
                for t in range(i, j):
                    kopru[t] = F[i - 1]["properties"]["ust"]
            i = max(j, i + 1)
        else:
            i += 1
    yaylar = []; yariklar = []
    for fi, f in enumerate(F):
        p = f["properties"]; c = f["geometry"]["coordinates"]
        (lo1, la1), (lo2, la2) = c[0], c[-1]
        lo, la = (lo1 + lo2) / 2, (la1 + la2) / 2
        if not icinde(lo, la):
            continue
        if p["sinif"] == "CRB":
            yariklar.append((p["sinir"], lo, la)); continue
        if fi in kopru:
            p = dict(p, ust=kopru[fi], yaklasma=max(p["yaklasma"], YAY_ESIK))
        elif not yay_verir(p):
            continue
        if not yay_izni(frozenset((p["sol"], p["sag"])), la, lo):
            continue
        # sınır doğrultusu (km) ve iki normal; üst levha hangi taraftaysa
        te = (lo2 - lo1) * 111.2 * math.cos(math.radians(la)); tn = (la2 - la1) * 111.2
        L = math.hypot(te, tn) or 1; te, tn = te / L, tn / L
        ust = kim[p["ust"]]; secilen = None
        for sgn in (1, -1):
            nrm = (-tn * sgn, te * sgn)
            q = kaydir(la, lo, (nrm[0] * CEPHE_KM, nrm[1] * CEPHE_KM))
            if levha_at(a, *q) == ust:
                secilen = nrm; break
        if secilen is None:
            continue
        on = kaydir(la, lo, (secilen[0] * CEPHE_KM, secilen[1] * CEPHE_KM))
        arka = kaydir(la, lo, (secilen[0] * KUSAK_KM, secilen[1] * KUSAK_KM))
        sonuk = False      # eski hikâyenin sönmüş batı kuşağı (23 Kasım'da geçersiz); yeni hikâyede sönmüş yay yok
        yaylar.append(dict(sinir=p["sinir"], on=on, arka=arka, sonuk=sonuk, y=p["yaklasma"], fi=fi))
    # ardışık yay noktalarını kuşak çizgilerine bağla (aynı sınır, aynı durum, 60 km'den yakın)
    kusaklar = []; cur = None
    for v in yaylar:
        if cur and cur["sinir"] == v["sinir"] and cur["sonuk"] == v["sonuk"] and (v["fi"] == cur["fi"] + 1 or
                math.hypot((v["on"][0] - cur["on"][-1][0]) * 111.2,
                           (v["on"][1] - cur["on"][-1][1]) * 111.2 * math.cos(math.radians(v["on"][0]))) < 90):
            # ardışık kesimler (fi + 1) cephe noktaları dışbükey kıvrımda 90 km'den açılsa da birleşir (8 Aralık)
            cur["on"].append(v["on"]); cur["arka"].append(v["arka"]); cur["y"].append(v["y"]); cur["fi"] = v["fi"]
        else:
            cur = dict(sinir=v["sinir"], sonuk=v["sonuk"], on=[v["on"]], arka=[v["arka"]], y=[v["y"]], fi=v["fi"]); kusaklar.append(cur)
    kusak_cikis = []
    for k in kusaklar:
        if len(k["on"]) < 3:
            continue
        on = [(lo, la) for la, lo in k["on"]]; arka = [(lo, la) for la, lo in k["arka"]]
        kusak_cikis.append(dict(ad=ad_sinir.get(k["sinir"], k["sinir"]), anahtar=ANAHTAR.get(sinir_cift.get(k["sinir"])), sonuk=k["sonuk"], y=round(float(np.mean(k["y"])), 1),
                                on=kodla(on), arka=kodla(arka)))
    yarik_cikis = {}
    for s, lo, la in yariklar:
        yarik_cikis.setdefault(s, []).append((lo, la))
    yarik_cikis = [dict(ad=ad_sinir.get(s, s), anahtar=ANAHTAR.get(sinir_cift.get(s)), p=kodla(v)) for s, v in yarik_cikis.items() if len(v) >= 3]

    levhalar = {}
    LJ = json.load(open(os.path.join(BURASI, "levhalar.json"), encoding="utf-8"))["levhalar"]
    for L_ in oz["levhalar"]:
        lj = LJ[L_["ad"]]
        # etiket yeri: tohum (levhanın içinde seçilmiş nokta); hız oku tohumdaki (doğu, kuzey) cm/yıl
        levhalar[str(kim[L_["ad"]])] = dict(ad=L_["ad"], tur=L_["tur"], hiz=L_["hiz_cm_yil"], yon=L_["yon"],
                                            alan=L_["alan_milyon_km2"], kara=L_["kara_payi"], komsu=L_["komsular"],
                                            tohum=lj["etiket"], v=lj["hiz_etikette_dogu_kuzey"])
    bloklar, blok_kesit = blok_ve_taban(B)
    gecmis_yaz()
    veri = dict(ne="Dünyam levha tektoniği (tektonik/uygulama.py); ayrıntı tektonik/OZET.md",
                siniflar=oz["siniflar"], kesit=[round(v, 4) for v in kesit], levhalar=levhalar,
                bloklar=bloklar, blok_kesit=blok_kesit,
                sinirlar=sinirlar, kusaklar=kusak_cikis, yariklar=yarik_cikis,
                olcut=dict(cephe_km=CEPHE_KM, kusak_km=KUSAK_KM, yay_esik_cm_yil=YAY_ESIK))
    veri = okunur(veri)
    yol = os.path.join(KOK, "data", "tektonik.json")
    with open(yol, "w", encoding="utf-8") as fh:
        json.dump(veri, fh, ensure_ascii=False, separators=(",", ":"))
    print("tektonik.json: %d sınır çizgisi, %d yay kuşağı (%d sönmüş), %d yarık; %.0f KB; levha.png %dx%d %.0f KB" % (
        len(sinirlar), len(kusak_cikis), sum(k["sonuk"] for k in kusak_cikis), len(yarik_cikis),
        os.path.getsize(yol) / 1024, kes.shape[1], kes.shape[0], os.path.getsize(os.path.join(KOK, "data", "levha.png")) / 1024))
    for k in kusak_cikis:
        print("  yay:", k["ad"], "sönmüş" if k["sonuk"] else "etkin", k["y"], "cm/yıl", len(k["on"]) // 2, "nokta")


if __name__ == "__main__":
    main()
