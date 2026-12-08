# -*- coding: utf-8 -*-
"""Gerçek Dünya'nın kaya türleri (Kaya katmanı), z3 (~4,9 km).

    python gercek/uret/kaya_gozlem.py <GLiM .gdb klasörü> [Dünyam reposu]     # ~10 dk, ~4 GB bellek; kop döşemelerinden sonra

Sahibi (8 Aralık): "gerçek dünyanınkini görmek istiyorum" (Dünyam'ın Kaya katmanının karşılığı).
Kaynak: Hartmann ve Moosdorf 2012, GLiM (Global Lithological Map), G-Cubed 13, Q12004; 1.235.400 çokgen, ortalama
ölçek 1:3,75 milyon. LiMW_GIS 2015.gdb (README.md'de indirme adresi; 1,1 GB zip, git'te değil). Birinci düzey sınıf
(alan "xx", 16 sınıf): su, ss, sm, sc, ev, py, va, vi, vb, pa, pi, pb, mt, ig, wb (su), nd (veri yok).

Yöntem: çokgenler kendi eşit alanlı izdüşümünde ~2,5 km ızgaraya dökülür (rasterio), z3 enlem-boylam ızgarasına
çoğunlukla (mode) taşınır; kop döşemelerinin kara maskesinde GLiM'siz kalan kıyı pikselleri en yakın sınıfla (en çok
6 piksel). wb ve nd boş.

Ad standardı Dünyam'la aynı (uretim/kaya/kaya_taslak.py, 8 Aralık): ad yalnız kaya adı, oluştuğu ortam ayrı alanda.

Çıktı (veri/):
  ky/z  paletli, indeks = sınıf (KAYA sırası), z0-z3 (alt seviyelerde çoğunluk)
  kaya_gozlem.json  sınıf adları, ortam, açıklama, örnek, renk, buzsuz kara payı ve Dünyam'daki karşılığının payı
"""
import importlib.util
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

BURASI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(BURASI))
sys.path.insert(0, BURASI)
import ortak as O  # noqa: E402


def _yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


GT = _yukle("gercek_tarim", os.path.join(BURASI, "tarim.py"))
Z = 3

# kod: (GLiM, ad (kaya), ortam, açıklama, Dünya'dan örnek, renk, Dünyam'daki karşılığı (kaya taslağı grupları))
KAYA = {
    1: ("su", "Çakıl, kum ve kil", "gevşek çökel: nehir ovası, delta, buzul ve rüzgâr çökeli",
        "Pekişmemiş çakıl, kum, kil ve lös.", "Amazon ve Ganj ovaları, Batı Sibirya", (200, 214, 222), ["aluvyon"]),
    2: ("ss", "Kumtaşı, şeyl ve çakıltaşı", "kırıntılı tortul",
        "Kum, kil ve çakılın pekişmesiyle oluşan tortul kayalar.", "Büyük Ovalar, Sahra'nın kumtaşları", (215, 195, 130), ["ortu", "molas"]),
    3: ("sm", "Kumtaşı, şeyl ve kireçtaşı", "karışık tortul (kırıntılı ve karbonat ardalanması, fliş dahil)",
        "Kırıntılı tortul ile kireçtaşının ardalandığı katmanlar.", "Alplerin önü, Rus Platformu'nun kenarları", (180, 175, 120), ["kivrim"]),
    4: ("sc", "Kireçtaşı ve dolomit", "karbonat tortul: sığ deniz platformu",
        "Kalsiyum ve magnezyum karbonattan tortul kaya; mağara ve karst verir.", "Toroslar, Dinar Alpleri, Nullarbor", (90, 200, 220), ["karbonat", "mermer"]),
    5: ("ev", "Kaya tuzu ve jips", "evaporit: kurak kapalı havza",
        "Suyun buharlaşmasıyla çökelen tuz ve jips katmanları.", "Sivas jipsleri, Zechstein tuzları", (215, 120, 80), ["tuz"]),
    6: ("py", "Tüf ve volkanik breş", "piroklastik: patlamalı volkan",
        "Volkan külünün ve parçalarının pekişmesiyle oluşan kaya.", "Kapadokya, Taupo (Yeni Zelanda)", (250, 190, 100), []),
    7: ("va", "Riyolit ve dasit", "asidik volkanik",
        "Silisçe zengin, açık renkli volkanik kaya.", "Yellowstone, Sierra Madre Occidental", (240, 160, 150), []),
    8: ("vi", "Andezit", "ara volkanik: dalma-batma kuşağının volkan yayı",
        "Orta bileşimli volkanik kaya; volkan yaylarının ana kayası.", "And Dağları, Kaskadlar", (235, 140, 50), ["yay"]),
    9: ("vb", "Bazalt", "bazik volkanik: taşkın bazaltı, yarık, sıcak nokta",
        "Koyu, ince taneli volkanik kaya.", "Dekkan Yaylası, Kolombiya Platosu, İzlanda", (110, 80, 120), ["bazalt", "yarik"]),
    10: ("pa", "Granit", "asidik derinlik kayası (pluton, batolit)",
         "İri kristalli, açık renkli derinlik kayası.", "Sierra Nevada, Kaçkar Dağları", (224, 80, 80), ["granit"]),
    11: ("pi", "Diyorit", "ara derinlik kayası",
         "Orta bileşimli, iri kristalli derinlik kayası; volkan yaylarının köklerinde.", "And Dağları'nın batolitleri", (200, 120, 100), []),
    12: ("pb", "Gabro ve peridotit", "bazik ve ultrabazik derinlik kayası, ofiyolit",
         "Koyu, iri kristalli derinlik kayası; manto kayası peridotit de bu sınıfta.", "Bushveld (Güney Afrika), Troodos (Kıbrıs)", (40, 105, 80), ["ofiyolit"]),
    13: ("mt", "Gnays, şist ve mermer", "metamorfik: kalkan, eski dağ kökü, kıvrım kuşağı",
         "Isı ve basınçla dönüşmüş kayalar: gnays, şist, kuvarsit, mermer.", "Kanada Kalkanı, İskandinavya", (190, 100, 140), ["kalkan", "kok", "eskikiv", "yesiltas"]),
    14: ("ig", "Buz ve kar", "buzul",
         "Kayayı örten kalıcı buz.", "Antarktika, Grönland", (232, 236, 240), []),
}
GLIM_KOD = {v[0]: c for c, v in KAYA.items()}


def izgara():
    H, W = O.seviye_boyu(Z)
    lat = 90 - (np.arange(H) + 0.5) * 180 / H
    return H, W, lat


def glim_oku(gdb, H, W):
    """GLiM çokgenlerini z3 enlem-boylam ızgarasına döker: önce kendi izdüşümünde ~2,5 km, sonra çoğunlukla taşıma."""
    import pyogrio
    import rasterio
    from rasterio import features, warp
    from rasterio.transform import from_bounds
    import shapely
    katman = max(pyogrio.list_layers(gdb), key=lambda r: pyogrio.read_info(gdb, layer=r[0])["features"])[0]
    bilgi = pyogrio.read_info(gdb, layer=katman)
    print("GLiM katmanı %s: %d çokgen, %s" % (katman, bilgi["features"], bilgi["crs"]), flush=True)
    alan = next(f for f in bilgi["fields"] if f.lower() == "xx")
    x0, y0, x1, y1 = bilgi["total_bounds"]
    ADIM = 2500.0
    w = int(np.ceil((x1 - x0) / ADIM)); h = int(np.ceil((y1 - y0) / ADIM))
    tr = from_bounds(x0, y0, x0 + w * ADIM, y0 + h * ADIM, w, h)
    ham = np.zeros((h, w), np.uint8)
    n = bilgi["features"]; PARCA = 100000
    for bas in range(0, n, PARCA):
        _, _, geom, ozel = pyogrio.raw.read(gdb, layer=katman, columns=[alan], skip_features=bas, max_features=PARCA)
        kod = np.array([GLIM_KOD.get(str(k).strip().lower(), 0) for k in ozel[0]], np.uint8)
        g = shapely.from_wkb(geom)
        ciftler = [(gg, int(k)) for gg, k in zip(g, kod) if k and gg is not None]
        if ciftler:
            features.rasterize(ciftler, out=ham, transform=tr, merge_alg=features.MergeAlg.replace)
        print("  %d/%d" % (min(bas + PARCA, n), n), flush=True)
    hedef = np.zeros((H, W), np.uint8)
    warp.reproject(ham, hedef, src_transform=tr, src_crs=bilgi["crs"], dst_transform=from_bounds(-180, -90, 180, 90, W, H),
                   dst_crs="EPSG:4326", resampling=warp.Resampling.mode, src_nodata=0, dst_nodata=0)
    return hedef


def dunyam_paylari(kok=REPO):
    """Dünyam kaya taslağı gruplarının payları (data/kaya.json), GLiM sınıflarına toplanmış. kok: Dünyam verisinin
    bulunduğu repo (Gerçek Dünya dalında data/kaya.json yoksa main'in çalışma kopyası verilir)."""
    yol = os.path.join(kok, "data", "kaya.json")
    if not os.path.exists(yol):
        return {}
    KT = _yukle("kaya_taslak", os.path.join(kok, "uretim", "kaya", "kaya_taslak.py"))
    J = json.load(open(yol, encoding="utf-8"))
    anah = list(KT.GRUP)
    p = {anah[int(c) - 1]: g["pay"] for c, g in J["gruplar"].items()}
    ad = {anah[int(c) - 1]: g["ad"] for c, g in J["gruplar"].items()}
    return {c: (sum(p.get(g, 0.0) for g in v[6]), ", ".join(ad[g] for g in v[6])) for c, v in KAYA.items() if v[6]}


def main():
    Image.MAX_IMAGE_PIXELS = None
    gdb = sys.argv[1]
    H, W, lat = izgara()
    kop = GT.birlestir_doseme("kop", Z, kanal=1)
    kara = kop > 0
    k = glim_oku(gdb, H, W)
    eksik = kara & (k == 0)
    d, (ii, jj) = ndimage.distance_transform_edt(k == 0, return_indices=True)
    dol = eksik & (d <= 6)
    k[dol] = k[ii[dol], jj[dol]]
    k[~kara] = 0
    k[kop == 30] = 14                                      # Köppen EF: buz (GLiM'in buz çokgenleri kıyıda eksik kalabiliyor)
    wgt = np.cos(np.radians(lat))[:, None] * np.ones((1, W))
    buzsuz = (k > 0) & (k != 14)
    pay = {c: float(wgt[k == c].sum() / wgt[buzsuz].sum()) for c in KAYA if c != 14}
    pay[14] = float(wgt[k == 14].sum() / wgt[k > 0].sum())
    print("GLiM'siz kara payı %.4f" % (wgt[kara & (k == 0)].sum() / wgt[kara].sum()))
    print(" ".join("%s %%%.1f" % (KAYA[c][1], 100 * p) for c, p in sorted(pay.items(), key=lambda t: -t[1])), flush=True)
    dp = dunyam_paylari(sys.argv[2] if len(sys.argv) > 2 else REPO)
    pal = [12, 24, 34] * 256
    for c, v in KAYA.items():
        pal[3 * c:3 * c + 3] = list(v[5])
    yg = _yukle("yasam_gozlem", os.path.join(BURASI, "yasam_gozlem.py"))
    yg.Z = Z
    print("ky", yg.piramit("ky", k.astype(np.uint8), kara, KAYA, pal), flush=True)
    veri = dict(
        ne="Gerçek Dünya'nın kaya türleri (gercek/uret/kaya_gozlem.py)",
        kaynak="Hartmann ve Moosdorf 2012, G-Cubed 13, Q12004; GLiM, 1:3,75 milyon",
        dunyam_not="Gnays, şist ve mermer: Gnays ve granit, Şist ve gnays, Kuvarsit ve şist, Yeşil şist; Kumtaşı, şeyl ve "
                   "çakıltaşı: Kumtaşı ve şeyl, Çakıltaşı ve kumtaşı; Kireçtaşı: Kireçtaşı, Mermer (GLiM başkalaşmış kireçtaşını bu sınıfta işaretler); ayrıntı kartta",
        siniflar={str(c): dict(glim=v[0], ad=v[1], ortam=v[2], ne=v[3], ornek=v[4], renk=list(v[5]), pay=round(pay[c], 4),
                               **({"dpay": round(dp[c][0], 4), "dunyam": dp[c][1]} if c in dp else {}))
                  for c, v in KAYA.items()})
    with open(os.path.join(O.VERI, "kaya_gozlem.json"), "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    np.savez_compressed(os.path.join(BURASI, "_kaya_gozlem.npz"), k=k)


if __name__ == "__main__":
    main()
