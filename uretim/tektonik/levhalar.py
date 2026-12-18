# -*- coding: utf-8 -*-
"""Dunyam levha modeli (18 Aralik, son paket; girdi/tektonik/PAKET.md): kapali levhalar,
Euler vektorleri, siniflanmis sinir adimlari.

Yontem (uretim/tektonik/README.md "Son paket"):
- Butun kure sahibin levha kimligi tuvalinden (girdi/tektonik/levha_kimlik_tuval.png, 4096 x 2048,
  atlas tuvaliyle ayni esit dikdortgen; 13 levha, levhasiz piksel yok). Eski levha_kimlik_8k.png,
  uzak_okyanus.png ve atlasin yer tutucu okyanus levhalari bunun icinde.
- Hizlar, donmeler ve hiz tohumlari girdi/tektonik/levhalar.json'dan (Kuzey Levhasi sabit). Tohumlar
  enlem ve boylamla verilir; okyanus levhalarinin tohumu kita disinda, hikayedeki hizin verildigi yer.
- Sinirlar kimlik rasterindan cikarilir (komsu iki levha arasi kenar ortalari, zincirlenir, ~0.5
  derecelik adimlara bolunur). Her adimin sinifi Bird (2003) olcutuyle hesaptan cikar: goreli hiz
  sinira 20 dereceden yakinsa yanal, degilse yaklasma/ayrilma; iki yani da denizse okyanusal.
  Yedi sinif: OSR OTF OCB SUB CRB CTF CCB.
- Amaclanan turler girdi/tektonik/sinirlar.json'dan; karsilastir() sinir basina uyumu verir.
"""
import json, os, sys
from collections import deque, defaultdict
import numpy as np
from scipy import ndimage
from PIL import Image

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E401,E402 (uretim/ortak/yollar.py)
KOK = _Y.KOK
KAYNAK = os.path.join(_Y.GIRDI, "tektonik")
_Y.ekle("iklim")
import uret  # noqa: E402

RES = 0.1
w = uret.dunya_yukle(); g = uret.grid_kur(w, RES)
land = g.land.astype(bool); lat = np.asarray(g.lat); lon = np.asarray(g.lon); H, W = land.shape
e = np.where(land, np.maximum(g.elev, 0), 0).astype(float); es = ndimage.gaussian_filter(e, 3)
RKM = w.radius_km
row = lambda la: int(round(np.interp(-la, -lat, np.arange(H))))
col = lambda lo: int(round(np.interp(lo, lon, np.arange(W))))
LA = lambda r: float(np.interp(r, np.arange(H), lat))
LO = lambda c: float(np.interp(c, np.arange(W), lon))

# ------------------------------------------------------------------ kayit: 16k piksel <-> enlem, boylam
KAYIT = json.load(open(os.path.join(KAYNAK, "kayit.json"), encoding="utf-8"))
def px16_ll(X, Y):
    c = KAYIT["ox"] + KAYIT["sx"] * np.asarray(X, float); r = KAYIT["oy"] + KAYIT["sy"] * np.asarray(Y, float)
    return 90 - (r + 0.5) * 180 / 2048, -180 + (c + 0.5) * 360 / 4096
def ll_px16(la, lo):
    r = (90 - np.asarray(la, float)) * 2048 / 180 - 0.5; c = (np.asarray(lo, float) + 180) * 4096 / 360 - 0.5
    return (c - KAYIT["ox"]) / KAYIT["sx"], (r - KAYIT["oy"]) / KAYIT["sy"]

# ------------------------------------------------------------------ levhalar
PAKET = json.load(open(os.path.join(KAYNAK, "levhalar.json"), encoding="utf-8"))["levhalar"]
METIN = {x["ad"]: x for x in json.load(open(os.path.join(KAYNAK, "tarih.json"), encoding="utf-8"))["bugunku_levhalar_metin"]}
# Levha sirasi: dalma ve carpismada iki yan da kara ya da iki yan da deniz ise ustte kalan levha (buyuk sira ustte).
# Paket sira vermiyor; hikayenin "altina daliyor" cumlelerinden (tarih.json bugunku_levhalar_metin): Doğu Okyanusu
# 3'un ve Kacis'in altina, Doğu Havza 6'nin altina, Esik'in kuzey kenari 2'nin altina, Buyuk Okyanus Bati Okyanusu ile
# Kutup'un altina dalar. Eski levhalarin sirasi 23 Kasim tablosundaki gibi.
SIRA = {"Kuzey Levhası": 10, "Kaçış Bloğu": 8, "Ada Bloğu": 7, "Doğu Dil Levhası": 6, "Orta Blok": 5, "Uzun Yarımada Bloğu": 4,
        "Eşik Bloğu": 4, "Doğu Havza Levhası": 3, "Doğu Okyanusu Levhası": 2, "Batı Okyanusu Levhası": 2, "Kutup Levhası": 2,
        "Güney Okyanusu Levhası": 2, "Büyük Okyanus Levhası": 1}
LEVHALAR = {}
for ad, v in sorted(PAKET.items(), key=lambda x: x[1]["kimlik"]):
    LEVHALAR[ad] = dict(kimlik=v["kimlik"], tohum=tuple(round(float(x), 2) for x in v["tohum_enlem_boylam"]),
                        hiz=tuple(float(x) for x in v["hiz_dogu_kuzey_cm_yil"]), sira=SIRA[ad], renk=tuple(v["renk"]),
                        kabuk=v["kabuk"], kapsam=METIN.get(ad, {}).get("kapsam", ""), euler_paket=v["euler_rad_my"])
DONME = {ad: v["donme_derece_my_saat_tersi"] for ad, v in PAKET.items() if v["donme_derece_my_saat_tersi"]}   # derece/My, saat yonunun tersi (+)
ADLAR = sorted(LEVHALAR, key=lambda a: LEVHALAR[a]["kimlik"])
assert [LEVHALAR[a]["kimlik"] for a in ADLAR] == list(range(1, len(ADLAR) + 1))

def birim(la, lo):
    a, b = np.radians(la), np.radians(lo)
    return np.array([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)])
def en(la, lo):
    b = np.radians(lo); a = np.radians(la)
    return np.array([-np.sin(b), np.cos(b), 0.0]), np.array([-np.sin(a) * np.cos(b), -np.sin(a) * np.sin(b), np.cos(a)])

# ------------------------------------------------------------------ kimlik rasteri
# tuval (4096 x 2048, satir 0 = 90K) -> model izgarasi (RES), en yakin piksel
tv = np.array(Image.open(os.path.join(KAYNAK, "levha_kimlik_tuval.png")))
assert tv.shape == (2048, 4096) and tv.min() >= 1 and tv.max() == len(ADLAR)
_ti = np.clip(np.floor((90 - lat) / 180 * 2048).astype(int), 0, 2047)
_tj = np.floor(((lon + 180) % 360) / 360 * 4096).astype(int) % 4096
kimlik = tv[_ti][:, _tj].astype(np.uint8)
goruntu = kimlik.copy()                 # sahibin cizimi; on yay kurali yalniz kimlik'i degistirir
assert (kimlik > 0).all()

# Dalma kenarinda on yay genisligi (8 Aralik; sahibi: "Daglar karada kalsin, tektonik modeli duzelt"). Kimlik
# goruntusunde Dogu Hendegi Dogu Dil Levhasi'nin kiyisindan 300-720 km acikta ciziliydi; yay kurali (uygulama.py:
# cephe hendekten 150 km iceride) volkan kusagini denize koyuyor, hikayedeki Dogu Yay Daglari ise karada. Gercekte
# hendek kiyiya yakindir: And'da ~80-150 km, Japonya'da ~200 km; on yay (hendek ile yay arasi) 100-300 km ve kiyi
# genellikle onun icinde (Dickinson 1973; Syracuse ve Abers 2006). Kural, hikayede "dalma" olan her levha ciftinde:
# karasi olan (ust) levhanin denizdeki parcasi, kendi karasindan ON_YAY_KM'den uzaksa ve dalan levhaya degiyorsa,
# dalan levhaya gecer. Hendek boylece kiyiya ~ON_YAY_KM uzakliga, yay cephesi kiyinin ~50 km icine gelir.
ON_YAY_KM = 100.0
ON_YAY_HIZ_ESIK = 0.5      # cm/yil, tohumlardaki hizlarin farki (uygulama.py YAY_ESIK)
ON_YAY_ENFAZLA_KM = 900.0   # goruntudeki en genis aralik ~720 km
ON_YAY_YUMUSAK_KM = 250.0  # hendek cizgisini duzlestirme olcegi (Gauss sigma bunun yarisi)
_dalma = [s["levhalar"] for s in json.load(open(os.path.join(KAYNAK, "sinirlar.json"), encoding="utf-8"))
          if "dalma" in s["tur"]]
_dy = abs(lat[1] - lat[0]) * np.pi / 180 * RKM
for _a, _b in (_dalma if os.environ.get("ONYAY", "1") == "1" else []):
    ia, ib = LEVHALAR[_a]["kimlik"], LEVHALAR[_b]["kimlik"]
    # kita levhasi: karasi kendi alaninin %5'inden fazla (okyanus levhalarinda uzak adalar olabilir)
    ka, kb = [((kimlik == i_) & land).sum() > 0.05 * (kimlik == i_).sum() for i_ in (ia, ib)]
    if ka == kb:                       # iki okyanus levhasi ya da iki kita: on yay kurali yok
        continue
    ust, alt = (ia, ib) if ka else (ib, ia)
    # 18 Aralik: kural yay volkani icin (kusak karada kalsin); goreli hizi yay esiginin (uygulama.py YAY_ESIK, 0,5 cm/yil)
    # altinda kalan ciftte yay olusmaz, sahibin cizimi aynen kalir (Kuzey / Esik: 0,3 cm/yil)
    _v = np.subtract(LEVHALAR[_a]["hiz"], LEVHALAR[_b]["hiz"])
    if np.hypot(*_v) < ON_YAY_HIZ_ESIK:
        continue
    uc_k = np.concatenate([kimlik, kimlik, kimlik], 1); uc_l = np.concatenate([land, land, land], 1)
    sam = (_dy, _dy * np.cos(np.radians(15.0)))
    ku = (uc_k == ust) & uc_l
    d, (kr, kc) = ndimage.distance_transform_edt(~ku, sampling=sam, return_indices=True)
    d, kr, kc = d[:, W:2 * W], kr[:, W:2 * W], kc[:, W:2 * W] - W
    da = ndimage.distance_transform_edt(~(uc_k == alt), sampling=sam)
    # koridor: hucre, en yakin kiyi noktasindan dalan levhaya daha yakin (kiyi ile hendek arasinda) ve hendege
    # ON_YAY_ENFAZLA_KM'den yakin; boylece ayni levhanin baska kiyilarindaki acik deniz el degistirmez
    aday = (kimlik == ust) & ~land & (d > ON_YAY_KM) & (da[:, W:2 * W] < ON_YAY_ENFAZLA_KM) \
        & (da[:, W:2 * W] < da[kr, kc + W] - 0.5 * ON_YAY_KM)
    # ucuncu bir levhaya ON_YAY_KM'den yakin hucre el degistirmez: kural ust levhanin baska bir levhayla sinirini silmesin
    # (18 Aralik; Ada Bloğu'nun denizi Doğu Havza'ya gecince Ada / Esik siniri kayboluyordu)
    _uc = ~np.isin(kimlik, (ust, alt))
    aday &= ndimage.distance_transform_edt(~_uc, sampling=sam) > ON_YAY_KM
    et, n = ndimage.label(aday)
    if n == 0:
        continue
    deg = ndimage.binary_dilation(kimlik == alt, iterations=2) & aday
    sec_ = np.isin(et, np.unique(et[deg])[np.unique(et[deg]) > 0])
    kimlik[sec_] = alt
    # hendek cizgisini duzelt: degisebilen hucrelerde (ust levhanin eski denizi) ust levha gostergesi Gauss ile
    # yumusatilip 0,5'ten kesilir; kiyiya ON_YAY_KM/2'den yakin deniz ust levhada kalir
    alan_ = ndimage.binary_dilation(sec_, iterations=int(2 * ON_YAY_YUMUSAK_KM / _dy)) & ((kimlik == ust) | sec_) & ~land \
        & (d > 0.5 * ON_YAY_KM) & (da[:, W:2 * W] < ON_YAY_ENFAZLA_KM)
    f_ = ndimage.gaussian_filter((kimlik == ust).astype(np.float32), ON_YAY_YUMUSAK_KM / _dy / 2, mode=["nearest", "wrap"])
    kimlik[alan_] = np.where(f_[alan_] > 0.5, ust, alt)
    sec_ = alan_ & (kimlik == alt)
    goruntu[sec_ & (goruntu == ust)] = alt     # karsilastirma sahibin cizimini kuralla birlikte okur
    print("on yay: %s -> %s, %d hucre (%s'nin karasindan %.0f km oteye)" % (ADLAR[ust - 1], ADLAR[alt - 1], int(sec_.sum()), ADLAR[ust - 1], ON_YAY_KM))

def levha_at(la, lo):
    return ADLAR[kimlik[min(max(row(la), 0), H - 1), col(((lo + 180) % 360) - 180) % W] - 1]
def kara_at(la, lo):
    return bool(land[min(max(row(la), 0), H - 1), col(((lo + 180) % 360) - 180) % W])

# Hiz tohumu paketteki yerinde kalir (Euler vektoru paketteki gibi o noktadaki hizdan). Dogu Okyanusu'nun tohumu
# (25K 62D) sahibin kendi tuvalinde Buyuk Okyanus'a dusuyor; hiz yine orada verilmis sayilir (paketin Euler'i da
# oradan). Etiket ve hiz oku levhanin icindeki bir noktaya konur: tohum levhadaysa tohuma, degilse levhanin
# kenarlarindan en uzak hucresine.
TASINAN = {}
for ad, L in LEVHALAR.items():
    i = L["kimlik"]; la, lo = L["tohum"]; L["etiket"] = L["tohum"]
    if kimlik[row(la), col(lo)] != i:
        dt = ndimage.distance_transform_edt(kimlik == i, sampling=(1.0, 0.7))
        r_, c_ = np.unravel_index(np.argmax(dt), dt.shape)
        L["etiket"] = (round(float(lat[r_]), 2), round(float(lon[c_]), 2)); TASINAN[ad] = L["etiket"]

# ------------------------------------------------------------------ Euler vektorleri
for ad, L in LEVHALAR.items():
    la, lo = L["tohum"]; ve, vn = L["hiz"]; E_, N_ = en(la, lo)
    v = (ve * E_ + vn * N_) * 10.0                         # km/My
    L["omega"] = np.cross(birim(la, lo), v) / RKM + np.radians(DONME.get(ad, 0.0)) * birim(la, lo)   # rad/My
def hiz(ad, la, lo):
    """levhanin (enlem, boylam) noktasindaki hizi, (dogu, kuzey) cm/yil"""
    v = np.cross(LEVHALAR[ad]["omega"], birim(la, lo) * RKM) / 10.0; E_, N_ = en(la, lo)
    return np.array([v @ E_, v @ N_])

# ------------------------------------------------------------------ sinirlar: rasterdan zincir
def yumusat(p, k=5):
    if not p:
        return []
    a = np.array(p, float); o = a.copy()
    for i in range(len(a)): o[i] = a[max(0, i - k // 2): i + k // 2 + 1].mean(0)
    o[0], o[-1] = a[0], a[-1]; return [tuple(x) for x in o]
def sik(p, adim=0.05):
    o = []
    for (a1, b1), (a2, b2) in zip(p[:-1], p[1:]):
        n = max(2, int(np.hypot(a2 - a1, b2 - b1) / adim)); t = np.linspace(0, 1, n, endpoint=False)
        o += list(zip(a1 + (a2 - a1) * t, b1 + (b2 - b1) * t))
    return o + [p[-1]]

def yeniden_ornekle(p, adim):
    """cizgiyi yay uzunlugunca ~adim derecelik (enlem cos'u ile) esit parcalara bol"""
    a = np.array(p, float); c = np.cos(np.radians(a[:, 0]))
    d = np.r_[0, np.cumsum(np.hypot(np.diff(a[:, 0]), np.diff(a[:, 1]) * (c[1:] + c[:-1]) / 2))]
    if d[-1] < adim / 2: return [tuple(a[0]), tuple(a[-1])]
    n = max(1, int(round(d[-1] / adim))); s = np.linspace(0, d[-1], n + 1)
    return list(zip(np.interp(s, d, a[:, 0]), np.interp(s, d, a[:, 1])))

def _kenarlar():
    """komsu iki farkli levha arasindaki kenar ortalari, 2x izgarada (satir2, sutun2) -> cift"""
    k = kimlik.astype(np.int32); out = defaultdict(list)
    a, b = k[:, :-1], k[:, 1:]; r, c = np.nonzero(a != b)          # yatay komsu
    for rr, cc in zip(r, c): out[tuple(sorted((k[rr, cc], k[rr, cc + 1])))].append((2 * rr + 1, 2 * cc + 2))
    a, b = k[:, -1], k[:, 0]; r = np.nonzero(a != b)[0]            # dikis (sarmal)
    for rr in r: out[tuple(sorted((k[rr, -1], k[rr, 0])))].append((2 * rr + 1, 0))
    a, b = k[:-1, :], k[1:, :]; r, c = np.nonzero(a != b)          # dikey komsu
    for rr, cc in zip(r, c): out[tuple(sorted((k[rr, cc], k[rr + 1, cc])))].append((2 * rr + 2, 2 * cc + 1))
    return out

def _zincirler(noktalar, en_az=12):
    """2x izgaradaki noktalari 8-komsu bilesenlere ayir; her bilesende en uzun yol
    (iki kez BFS), kalan buyuk parcalar icin tekrar. Sirali yol listesi doner."""
    S_ = set(noktalar); yollar = []
    def kom(p):
        r, c = p
        for dr in (-2, -1, 0, 1, 2):          # kenar ortalari 2x izgarada 2 aralikli
            for dc in (-2, -1, 0, 1, 2):
                if dr or dc:
                    q = (r + dr, (c + dc) % (2 * W))
                    if q in S_: yield q
    def bfs(bas, izin):
        ata = {bas: None}; d = deque([bas]); son = bas
        while d:
            p = d.popleft(); son = p
            for q in kom(p):
                if q in izin and q not in ata: ata[q] = p; d.append(q)
        return son, ata
    kalan = set(S_)
    while kalan:
        p0 = next(iter(kalan)); _, ata = bfs(p0, kalan); bilesen = set(ata)
        while len(bilesen) >= en_az:
            p1, _ = bfs(next(iter(bilesen)), bilesen); p2, ata2 = bfs(p1, bilesen)
            yol = [p2]
            while ata2[yol[-1]] is not None: yol.append(ata2[yol[-1]])
            if len(yol) < en_az: break
            yollar.append(yol)
            yakin = set()
            for p in yol:                                  # yolun 3 hucre cevresini dus
                for dr in range(-3, 4):
                    for dc in range(-3, 4): yakin.add((p[0] + dr, (p[1] + dc) % (2 * W)))
            bilesen -= yakin
        kalan -= set(ata)
    return yollar

def _ll(p):
    r2, c2 = p; return LA(r2 / 2 - 0.5), LO(c2 / 2 - 0.5)

SLUG = dict(zip(ADLAR, ["kuzey", "dogudil", "orta", "uzunyar", "ada", "doguhavza", "doguok", "batiok", "kutup", "guneyok", "buyukok",
                        "kacis", "esik"]))
S = {}; AD = {}; CIFT = {}
for (i, j), pts in sorted(_kenarlar().items()):
    A_, B_ = ADLAR[i - 1], ADLAR[j - 1]; n = 0
    for yol in sorted(_zincirler(pts), key=len, reverse=True):
        ll = [_ll(p) for p in yol]
        # dikisi gecen yolu boylamda bol
        parcalar = [[ll[0]]]
        for a, b in zip(ll[:-1], ll[1:]):
            if abs(b[1] - a[1]) > 180: parcalar.append([b])
            else: parcalar[-1].append(b)
        for pc in parcalar:
            if len(pc) < 6: continue
            n += 1
            ad = "%s_%s" % (SLUG[A_], SLUG[B_]) + ("" if n == 1 else "_%d" % n)
            S[ad] = yeniden_ornekle(yumusat(pc, 9), 0.5)
            AD[ad] = "%s / %s" % (A_, B_); CIFT[ad] = (A_, B_)

# ------------------------------------------------------------------ adimlar ve siniflar
ADIMLAR = []
for sad, p in S.items():
    for (a1, b1), (a2, b2) in zip(p[:-1], p[1:]):
        m = ((a1 + a2) / 2, (b1 + b2) / 2); c = np.cos(np.radians(m[0]))
        t = np.array([(b2 - b1) * c, a2 - a1]); L = np.hypot(*t)
        if L == 0: continue
        t = t / L; nrm = np.array([-t[1], t[0]])          # sol normal (dogu, kuzey)
        d = 0.35
        sol = (m[0] + nrm[1] * d, m[1] + nrm[0] * d / max(c, 0.2)); sag = (m[0] - nrm[1] * d, m[1] - nrm[0] * d / max(c, 0.2))
        A, B = levha_at(*sol), levha_at(*sag)
        if {A, B} != set(CIFT[sad]):
            # cok dar yerde orneklem uc levhaya dustu: ciftin yonu sol yandan
            A, B = CIFT[sad] if A != CIFT[sad][1] else CIFT[sad][::-1]
        v = hiz(A, *m) - hiz(B, *m)                       # solun saga gore hizi
        yak = -(v @ nrm); boy = v @ t; hz = np.hypot(yak, boy)
        okyanus = not (kara_at(*sol) or kara_at(*sag))
        if hz < 0.2: sinif = "PAS"
        elif np.degrees(np.arctan2(abs(yak), abs(boy))) < 20: sinif = "OTF" if okyanus else "CTF"
        elif yak > 0:
            if okyanus: sinif = "SUB" if LEVHALAR[A]["sira"] != LEVHALAR[B]["sira"] else "OCB"
            else: sinif = "CCB" if (kara_at(*sol) and kara_at(*sag)) else "SUB"
        else: sinif = "OSR" if okyanus else "CRB"
        ust = None
        if sinif in ("SUB", "CCB", "OCB"):
            ka, kb = kara_at(*sol), kara_at(*sag)
            ust = A if (ka and not kb) else B if (kb and not ka) else (A if LEVHALAR[A]["sira"] >= LEVHALAR[B]["sira"] else B)
        km = np.hypot((b2 - b1) * c, a2 - a1) * np.radians(1) * RKM
        # sahibin goruntusunde de bu iki levha mi karsi karsiya (cerceve disi uzantilar ve yer tutucular haric)
        gi = lambda la_, lo_: int(goruntu[min(max(row(la_), 0), H - 1), col(((lo_ + 180) % 360) - 180) % W])
        goruntude = {gi(*sol), gi(*sag)} == {LEVHALAR[A]["kimlik"], LEVHALAR[B]["kimlik"]}
        ADIMLAR.append(dict(sinir=sad, p=(a1, b1), q=(a2, b2), sol=A, sag=B, sinif=sinif, ust=ust,
                            yaklasma=round(float(yak), 2), yanal=round(float(boy), 2), km=round(float(km), 1), goruntude=goruntude,
                            okyanus=bool(okyanus)))

SINIF_AD = {"OSR": "okyanus sırtı", "OTF": "okyanus dönüşüm fayı", "OCB": "okyanusal yakınlaşma", "SUB": "dalma",
            "CRB": "kıta yarığı", "CTF": "kıta dönüşüm fayı", "CCB": "kıta çarpışması", "PAS": "hareketsiz"}

# ------------------------------------------------------------------ amaclanan turle karsilastirma
# girdi/tektonik/sinirlar.json: sinir basina "amaclanan" tur listesi ve olculecek kesim (kara, deniz, hepsi).
# Uyum = o kesimde Bird sinifi amaclanan turlerden birine dusen adimlarin uzunluk payi (paketin yontemi).
AMAC_SINIF = {"ayrılma": {"OSR", "CRB"}, "yanal": {"OTF", "CTF"}, "yaklaşma (dalma ya da çarpışma)": {"SUB", "OCB", "CCB"}}
def karsilastir():
    amac = json.load(open(os.path.join(KAYNAK, "sinirlar.json"), encoding="utf-8"))
    km = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for a in ADIMLAR:
        kes = "deniz" if a["okyanus"] else "kara"
        for k in (kes, "hepsi"): km[frozenset((a["sol"], a["sag"]))][k][a["sinif"]] += a["km"]
    out = []
    for s in amac:
        cift = frozenset(s["levhalar"]); sc = km.get(cift, {}).get(s["olculen_kesim"], {})
        kabul = set().union(*(AMAC_SINIF[t] for t in s["amaclanan"]))
        top = sum(sc.values())
        uy = sum(v for k, v in sc.items() if k in kabul) / top if top else None
        out.append(dict(levhalar=s["levhalar"], tur=s["tur"], amaclanan=s["amaclanan"], kesim=s["olculen_kesim"],
                        km=round(top), bird=max(sc, key=sc.get) if sc else None, uyum=round(uy, 2) if uy is not None else None,
                        paket_uyum=s["uyum"], paket_km=s["uzunluk_km"], hepsi_km=round(sum(km.get(cift, {}).get("hepsi", {}).values())),
                        paylar={k: round(v / top, 2) for k, v in sorted(sc.items(), key=lambda x: -x[1])} if top else {},
                        aciklama=s["aciklama"]))
    # pakette olmayan ciftler (kimlik rasterindaki kucuk degmeler)
    bilinen = {frozenset(s["levhalar"]) for s in amac}
    fazla = {tuple(sorted(c)): round(sum(km[c]["hepsi"].values())) for c in km if c not in bilinen}
    return out, fazla

def yaz(dizin=os.path.join(_Y.U("tektonik"))):
    dla, dlo = 180 / H, 360 / W
    alan = (RKM * np.radians(dla)) * (RKM * np.radians(dlo)) * np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    out = {"yontem": "README.md 'Son paket (18 Aralık)'; bütün küre sahibin levha kimliği tuvalinden, sınıflar Bird (2003) ölçütü, 20 derece eşiği",
           "cerceve": "Kuzey Levhası sabit; hız cm/yıl", "cozunurluk_derece": round(dla, 4), "levhalar": {}, "sinif_uzunluk_km": {}}
    for i, ad in enumerate(ADLAR, 1):
        L = LEVHALAR[ad]; m = kimlik == i; om = L["omega"]; rt = np.linalg.norm(om)
        kut = (float(np.degrees(np.arcsin(om[2] / rt))), float(np.degrees(np.arctan2(om[1], om[0])))) if rt else None
        out["levhalar"][ad] = {"kimlik": i, "tohum": L["tohum"], "hiz_tohumda_dogu_kuzey": L["hiz"], "etiket": L["etiket"],
                               "hiz_etikette_dogu_kuzey": [round(float(x), 2) for x in hiz(ad, *L["etiket"])], "sira": L["sira"], "kabuk": L["kabuk"],
                               "donme_derece_My": DONME.get(ad, 0.0),
                               "euler_kutbu": [round(kut[0], 2), round(kut[1], 2)] if kut else None,
                               "euler_hizi_derece_My": round(float(np.degrees(rt)), 4),
                               "alan_milyon_km2": round(float(alan[m].sum() / 1e6), 2),
                               "kara_payi": round(float((alan * (m & land)).sum() / max(alan[m].sum(), 1)), 3)}
    for a in ADIMLAR: out["sinif_uzunluk_km"][a["sinif"]] = round(out["sinif_uzunluk_km"].get(a["sinif"], 0) + a["km"], 0)
    out["adim_sayisi"] = len(ADIMLAR)
    out["amaclanan_tur_karsilastirma"], out["paketsiz_ciftler_km"] = karsilastir()
    k_ = [x for x in out["amaclanan_tur_karsilastirma"] if x["uyum"] is not None]
    out["uyum_uzunluk_agirlikli"] = round(sum(x["uyum"] * x["km"] for x in k_) / max(sum(x["km"] for x in k_), 1), 3)
    json.dump(out, open(os.path.join(dizin, "levhalar.json"), "w"), ensure_ascii=False, indent=1)
    gj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "geometry": {"type": "LineString", "coordinates": [[a["p"][1], a["p"][0]], [a["q"][1], a["q"][0]]]},
         "properties": {k: a[k] for k in ("sinir", "sol", "sag", "sinif", "ust", "yaklasma", "yanal", "km", "goruntude", "okyanus")}} for a in ADIMLAR]}
    json.dump(gj, open(os.path.join(dizin, "sinirlar.geojson"), "w"), ensure_ascii=False)
    Image.fromarray(kimlik).save(os.path.join(dizin, "levha_kimlik.png"), optimize=True)
    return out

if __name__ == "__main__":
    o = yaz()
    for ad, v in o["levhalar"].items(): print("%-24s %6.2f milyon km2  kara %%%2.0f  kutup %s  %.3f d/My" % (ad, v["alan_milyon_km2"], 100 * v["kara_payi"], v["euler_kutbu"], v["euler_hizi_derece_My"]))
    print("adim", o["adim_sayisi"], "ort km %.1f" % (sum(a["km"] for a in ADIMLAR) / len(ADIMLAR)))
    for s_, km in sorted(o["sinif_uzunluk_km"].items(), key=lambda x: -x[1]): print("  %s %-22s %7.0f km" % (s_, SINIF_AD[s_], km))
    print("Euler (paket ile fark, rad/My):", max(float(np.abs(LEVHALAR[a]["omega"] - np.array(LEVHALAR[a]["euler_paket"])).max()) for a in ADLAR))
    print("tasinan tohum:", TASINAN)
    print("amaclanan tur ile Bird sinifi (sinir basina):")
    for x in o["amaclanan_tur_karsilastirma"]:
        print("  %-46s %-34s %-5s km %6s  uyum %-5s paket %-5s  %s" % (" / ".join(x["levhalar"]), x["tur"], x["kesim"], x["km"], x["uyum"], x["paket_uyum"], x["paylar"]))
    print("uzunluk agirlikli uyum", o["uyum_uzunluk_agirlikli"], "; paketsiz ciftler", o["paketsiz_ciftler_km"])
