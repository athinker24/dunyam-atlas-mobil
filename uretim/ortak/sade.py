"""Haritaların sadeleştirilmesi (9 Aralık; sahibi telefon görüntüleriyle: "Genel olarak bu görüntülerin tamamında bir sorun
var. Çok karmaşık ve mide bulandırıcı gözüküyorlar"; görselle sunulan seçeneklerden: "C uzakta, ayrıntı yakında").

İki parça:
1. `sakin(rgb)`: sınıf renklerinin doygunluğu düşürülür, biraz açılır. Üreticiler (kaya, bitki, toprak, tarım, hayvan,
   görünüm) renklerini buradan geçirir; Köppen paleti (Beck vd., sahibinin kararı) dokunulmaz.
2. Genel haritalar (`python uretim/ortak/sade.py`, zincirin son adımı, ~2 dk): her sınıflı harita için sınıflar az sayıda
   aileye toplanır, sınırlar yumuşatılır, küçük parçalar komşuya katılır → data/<harita>_genel.png (paletli, indeks = aile)
   ve data/sade.json (aileler: ad, renk, pay, üyeler). Uygulama kıta ölçeğinde genel haritayı ve aile lejantını gösterir,
   yakınlaşınca ayrıntılı haritaya geçer; kart her zaman ayrıntılı sınıfı yazar.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yollar as _Y  # noqa: E402

DOYMA, ACIK = 0.55, 0.12          # renk sadeleştirme: doygunluk çarpanı, beyaza doğru açma payı
GENEL_SIGMA, GENEL_EN_AZ = 3.5, 250   # genel harita: yumuşatma (ince piksel), en küçük parça (~3.400 km²)


def sakin(rgb, doyma=DOYMA, acik=ACIK):
    """Rengin doygunluğunu düşürür, biraz açar. Girdi ve çıktı (r, g, b) tamsayı."""
    c = np.array(rgb, float); g = c.mean()
    c = g + (c - g) * doyma
    return tuple(int(v) for v in np.clip(np.round(c + (255 - c) * acik), 0, 255))


def genel(t, sigma=GENEL_SIGMA, en_az=GENEL_EN_AZ):
    """Sınıf haritası (0 boş) → yumuşatılmış, küçük parçaları komşuya katılmış harita (yeni sınıf uydurmaz)."""
    en = None; u = np.zeros(t.shape, np.uint8)
    for c in np.unique(t):
        if c == 0:
            continue
        g = ndimage.gaussian_filter((t == c).astype(np.float32), sigma)
        if en is None:
            en = g; u[:] = c
        else:
            b = g > en; en[b] = g[b]; u[b] = c
    u[t == 0] = 0
    for c in np.unique(u):
        if c == 0:
            continue
        et, n = ndimage.label(u == c)
        if n:
            boy = np.bincount(et.ravel())[1:]
            kuc = np.isin(et, np.flatnonzero(boy < en_az) + 1)
            if kuc.any():
                _, (ii, jj) = ndimage.distance_transform_edt(kuc | (u == 0), return_indices=True)
                u[kuc] = u[ii[kuc], jj[kuc]]
    u[t == 0] = 0
    return u


# --- aileler: harita dosyası → [(ad, renk, üye sınıf indeksleri ya da kodları)] ---
# Görünüm (gorunum.json "kod"), kaya (kaya.json gruplar "kod"), toprak/bitki/hayvan (json anahtarı), tarım ekin (ekin "grup").
GORUNUM = [
    ("Buz ve kar", (236, 240, 244), ["buz"]),
    ("Buzul dağları", (170, 178, 190), ["buzul_dag", "fiyort", "dag_alp", "kalkan_gol"]),
    ("Yağmur ormanı", (78, 130, 92), ["ova_tropik", "tepe_tropik", "dag_tropik", "dag_bulut", "ova_mevsim", "mangrov"]),
    ("Yaprak döken ve karışık orman", (122, 156, 104), ["ova_orman", "ova_karisik", "ova_ilik", "tepe_orman", "dag_orman", "plato_orman"]),
    ("Tayga", (96, 128, 112), ["ova_tayga", "tepe_igne", "dag_igne", "orman_tundra"]),
    ("Savan ve açık ağaçlık", (184, 178, 116), ["ova_savan", "ova_agaclik", "tepe_savan", "plato_savan", "dag_savan", "orman_savan", "granit"]),
    ("Maki ve çalılık", (160, 152, 110), ["ova_maki", "tepe_maki", "dag_maki", "ova_dikenli", "serpantin"]),
    ("Bozkır ve çayır", (206, 198, 146), ["ova_bozkir", "ova_cayir", "tepe_bozkir", "plato_bozkir", "dag_bozkir", "orman_bozkir",
                                          "yayla_bozkir", "yayla_cayir", "dag_cayir", "los"]),
    ("Yarı çöl", (214, 196, 160), ["ova_yaricol", "ova_sicak_yaricol", "col_bozkir", "tepe_col", "dag_kurak", "yayla_col", "bazalt"]),
    ("Çöl", (230, 212, 176), ["ova_col", "erg", "plato_col", "mesa", "kanyon", "tuzla"]),
    ("Tundra", (176, 186, 180), ["ova_tundra", "tepe_tundra", "dag_tundra", "plato_soguk", "moren"]),
    ("Nehir, delta ve sulak alan", (112, 156, 160), ["nehir_ova", "nehir_col", "delta", "bataklik", "turbalik"]),
    ("Karst, volkan ve yalıyar", (176, 150, 140), ["karst_dag", "karst_plato", "volkan", "falez"]),
]
KAYA = [
    ("Kristalin (granit, gnays, şist)", (196, 160, 168), ["kalkan", "kok", "granit", "eskikiv"]),
    ("Kireçtaşı ve mermer", (160, 192, 204), ["karbonat", "mermer"]),
    ("Kumtaşı, şeyl, fliş", (222, 206, 160), ["ortu", "molas", "kivrim", "tuz"]),
    ("Bazalt ve bazik kayalar", (150, 132, 140), ["bazalt", "yarik", "ofiyolit", "yesiltas"]),
    ("Volkanik (andezit, tüf)", (204, 140, 112), ["yay"]),
    ("Gevşek çökel", (236, 232, 218), ["aluvyon"]),
]
TOPRAK = [
    ("Tropik yıkanmış topraklar", (176, 124, 92), [1, 2, 3]),
    ("Ilıman orman toprakları", (182, 150, 110), [4, 5]),
    ("Kuzey asitli topraklar", (176, 172, 160), [6]),
    ("Kara topraklar", (110, 96, 86), [7, 8, 16]),
    ("Kurak topraklar", (224, 208, 168), [10, 13, 17]),
    ("Donmuş topraklar ve buz", (178, 190, 194), [9, 15]),
    ("Sığ ve genç topraklar", (160, 150, 138), [11, 12, 18, 19]),
    ("Nehir ve ıslak topraklar", (122, 140, 140), [14, 20, 21]),
]
BITKI = [
    ("Tropik yağmur ormanı", (78, 130, 92), [1, 2]),
    ("Tropik kuru orman ve savan", (184, 178, 116), [3, 16]),
    ("Ilıman orman", (122, 156, 104), [4, 5, 6]),
    ("Tayga", (96, 128, 112), [7, 8]),
    ("Maki ve kurak çalılık", (170, 160, 112), [9, 10, 17]),
    ("Bozkır", (206, 198, 146), [11]),
    ("Çöl ve yarı çöl", (228, 208, 170), [13, 14]),
    ("Tundra", (176, 186, 180), [12]),
    ("Buz", (236, 240, 244), [15]),
]
HAYVAN = [
    ("Orman toplulukları", (100, 140, 104), [1, 3, 6]),
    ("Savan ve maki", (186, 176, 116), [2, 4]),
    ("Bozkır", (206, 198, 146), [5]),
    ("Çöl", (228, 208, 170), [8]),
    ("Tundra ve dağ", (170, 180, 178), [7, 9]),
    ("Sulak alan", (112, 156, 160), [10]),
    ("Buz", (236, 240, 244), [11]),
]
TARIM_EKIN = [  # ekinler.GRUP; çeltik ayrı
    ("Tahıllar", (214, 190, 120), "tahil"),
    ("Çeltik", (120, 170, 196), "celtik"),
    ("Kök ve yumru", (156, 128, 168), "kok"),
    ("Baklagiller", (180, 200, 150), "baklagil"),
    ("Lif bitkileri", (200, 204, 214), "lif"),
    ("Ağaç ve çok yıllık", (140, 130, 90), "agac"),
]


def _yaz(ad, t_genel, aileler, kesit, lat):
    """data/<ad>_genel.png ve paylar."""
    pal = [12, 24, 34] * 256
    for i, (a, r, _) in enumerate(aileler, 1):
        pal[3 * i:3 * i + 3] = list(r)
    im = Image.fromarray(t_genel, "P"); im.putpalette(pal)
    im.save(os.path.join(_Y.DATA, ad + "_genel.png"), optimize=True, transparency=0)
    aw = np.cos(np.radians(lat))[:, None] * (t_genel > 0)
    top = max(aw.sum(), 1e-9)
    return {str(i): dict(ad=a, renk=list(r), pay=round(float((aw * (t_genel == i)).sum() / top), 4)) for i, (a, r, _) in enumerate(aileler, 1)}


def _lat(kesit, H):
    return kesit[3] - (np.arange(H) + 0.5) * (kesit[3] - kesit[1]) / H


def _harita(dosya, eslem, aileler, kesit, cikti):
    """Paletli harita (indeks = sınıf) → aile haritası, genelleştirilmiş."""
    idx = np.array(Image.open(os.path.join(_Y.DATA, dosya)))
    m = np.zeros(256, np.uint8)
    for sinif, aile in eslem.items():
        m[sinif] = aile
    t = m[idx]
    return _yaz(cikti, genel(t), aileler, kesit, _lat(kesit, idx.shape[0]))


def main():
    J = lambda a: json.load(open(os.path.join(_Y.DATA, a + ".json"), encoding="utf-8"))
    sade = dict(ne="Genel (uzak ölçek) haritaların aileleri (uretim/ortak/sade.py); <harita>_genel.png indeksi = aile",
                esik="uygulama: ölçek GENEL_OLCEK altında genel harita", haritalar={})
    # görünüm
    G = J("gorunum"); kod = {v["kod"]: int(k) for k, v in G["turler"].items()}
    es = {kod[k]: i for i, (_, _, ks) in enumerate(GORUNUM, 1) for k in ks}
    eksik = set(kod) - {k for _, _, ks in GORUNUM for k in ks}
    assert not eksik, "ailesiz görünüm türü: %s" % eksik
    sade["haritalar"]["gorunum"] = dict(kaynak="gorunum.png", aileler=_harita("gorunum.png", es, GORUNUM, G["kesit"], "gorunum"),
                                        uyeler={str(kod[k]): i for k, i in ((k, i) for i, (_, _, ks) in enumerate(GORUNUM, 1) for k in ks)})
    # kaya: ana ve yüzey (yüzeyde 33-46 örtü türü ve sınır tonu → gevşek çökel; 17-32 il sınırı tonu → grubu)
    K = J("kaya"); kk = {v["kod"]: int(c) for c, v in K["gruplar"].items()}
    es = {}
    for i, (_, _, ks) in enumerate(KAYA, 1):
        for k in ks:
            es[kk[k]] = i; es[kk[k] + 16] = i
    gev = [i for i, (_, _, ks) in enumerate(KAYA, 1) if "aluvyon" in ks][0]
    es_y = dict(es); es_y.update({x: gev for x in range(33, 47)})
    sade["haritalar"]["kaya"] = dict(kaynak="kaya.png", aileler=_harita("kaya.png", es, KAYA, K["kesit"], "kaya"))
    sade["haritalar"]["kaya_yuzey"] = dict(kaynak="kaya_yuzey.png", aileler=_harita("kaya_yuzey.png", es_y, KAYA, K["kesit"], "kaya_yuzey"))
    # toprak, bitki (biyom ve örtü yapısı), hayvan (topluluk ve zenginlik)
    T = J("toprak")
    sade["haritalar"]["toprak"] = dict(kaynak="toprak.png", aileler=_harita("toprak.png", {c: i for i, (_, _, cs) in enumerate(TOPRAK, 1) for c in cs},
                                                                            TOPRAK, T["kesit"], "toprak"))
    B = J("bitki")
    sade["haritalar"]["bitki"] = dict(kaynak="bitki.png", aileler=_harita("bitki.png", {c: i for i, (_, _, cs) in enumerate(BITKI, 1) for c in cs},
                                                                          BITKI, B["kesit"], "bitki"))
    YAPI = [(v["ad"], tuple(v["renk"]), [int(c)]) for c, v in B["yapilar"].items()]
    sade["haritalar"]["bitki_yapi"] = dict(kaynak="bitki_yapi.png", aileler=_harita("bitki_yapi.png", {int(c): int(c) for c in B["yapilar"]},
                                                                                    YAPI, B["kesit"], "bitki_yapi"))
    H = J("hayvan")
    sade["haritalar"]["hayvan"] = dict(kaynak="hayvan.png", aileler=_harita("hayvan.png", {c: i for i, (_, _, cs) in enumerate(HAYVAN, 1) for c in cs},
                                                                           HAYVAN, H["kesit"], "hayvan"))
    ZEN = [(v["ad"], tuple(v["renk"]), [int(c)]) for c, v in H["zenginlik"].items()]
    sade["haritalar"]["hayvan_zengin"] = dict(kaynak="hayvan_zengin.png", aileler=_harita("hayvan_zengin.png", {int(c): int(c) for c in H["zenginlik"]},
                                                                                         ZEN, H["kesit"], "hayvan_zengin"))
    # tarım: en uygun ekin (indeks = ekin + 1; ekilmez ve buz ayrı aile)
    R = J("tarim"); ekl = R["ekinler"]
    TE = list(TARIM_EKIN) + [("Ekilmez", tuple(R["ekilmez"]["renk"]), "ekilmez"), ("Buz", (236, 240, 244), "buz")]
    gi = {g: i for i, (_, _, g) in enumerate(TE, 1)}
    es = {j + 1: gi["celtik" if e["kod"] == "celtik" else e["grup"]] for j, e in enumerate(ekl)}
    es[R["ekilmez"]["indeks"]] = gi["ekilmez"]
    es[R["buz_ekin"]] = gi["buz"]
    for ad in ("tarim_ekin", "tarim_yagmur_ekin"):
        sade["haritalar"][ad] = dict(kaynak=ad + ".png", aileler=_harita(ad + ".png", es, TE, R["kesit"], ad))
    json.dump(sade, open(os.path.join(_Y.DATA, "sade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in sade["haritalar"].items():
        print("%-18s %s" % (k, ", ".join("%s %%%.0f" % (a["ad"], 100 * a["pay"]) for a in v["aileler"].values() if a["pay"] > 0.005)))


if __name__ == "__main__":
    main()
