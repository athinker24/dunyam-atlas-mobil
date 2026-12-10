"""Tarım sistemleri (10 Aralık; belge/arastirma/KATMAN_TASARIMI.md §3.5, sahibinin kapsam kararı "İçerik de").

Tarım haritası 22 ekinin "en uygunu" yerine 16-17. yüzyılın tarım sistemlerini gösterir (Whittlesey 1936'nın tarım
bölgeleri geleneği; Patterson ve Kelso 2004 ekin türlerini tek "ekim alanı"nda toplar). Sınıflar ekin modelinin
çıktısından türetilir (data/tarim_veri.png: ilk üç ekin, puan, sulama), ekilmeyen yerler bitki örtüsünden (göçebe
hayvancılık, avcılık ve ren geyiği, tarım yok). Yeni hesap yok, yeni sınıflama.

Çıktı: data/tarim_sistem.png (paletli, ince ızgara; indeks = sistem) ve tarim.json "sistemler". Zincirde tarim.py'den
sonra: python uretim/tarim/sistem.py (deneme: [cikti.png] verilirse json'a yazmaz). Sistemler nehirle sulamalı ekin
sıralamasından.
"""
import json, os, sys
import numpy as np
from PIL import Image
BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BURASI, "..", "ortak")); import yollar as _Y  # noqa: E402
KOK = _Y.KOK

# (ad, tarif, Dünya'da örnek, renk). Sahibi taslağı görünce (10 Aralık): "Kabul, bahçe sınıfı çıksın" (hurma, muz ve şeker
# Dünyam'da hiçbir yerde ilk ekin değildi; bahçe ve ağaç tarımı %0). Bu ekinler ilk ekinse tahıl ve hayvan tarımına düşer. Renkler Görünüm ve bitkiyle aynı doğal aileye yakın; "tarım yok" en sakin.
SISTEM = [
    ("Çeltik tarımı", "Sulanan ya da su basan tarlalarda pirinç; yoğun emek, setler ve kanallar. Çoğu yerde yılda iki ürün.",
     "Yangtze ve Ganj ovaları, Cava", (84, 156, 170)),
    ("Tahıl ve hayvan tarımı", "Buğday, arpa, çavdar ya da yulaf; nadas ve ekim nöbeti, sabanı ve gübresi için büyükbaş hayvan.",
     "Kuzey Avrupa ovaları, Anadolu yaylası", (214, 188, 104)),
    ("Akdeniz tarımı", "Kışın yağmurla buğday ve arpa, yazın kuraklığa dayanan zeytin ve bağ; küçükbaş hayvan.",
     "İtalya, Ege kıyıları, Endülüs", (176, 160, 76)),
    ("Mısır ve darı tarımı", "Sıcak yazlı ya da muson iklimli yerlerde mısır, sorgum ve darı; baklagille birlikte.",
     "Sahel'in güneyi, Meksika yaylası, Dekkan", (226, 152, 76)),
    ("Kök ve yumru tarımı", "Patates, tatlı patates, manyok ya da yam; serin yaylalarda ve tropik ormanların kıyısında.",
     "And yaylaları, Batı Afrika orman kuşağı", (166, 120, 150)),
    ("Gezici tarım", "Ormanda açılan, birkaç yıl ekilip bırakılan tarlalar; kesme ve yakma, uzun dinlenme.",
     "Amazon, Kongo Havzası, Borneo", (60, 110, 84)),
    ("Göçebe hayvancılık", "Ekime elvermeyen otlak ve kurak yerlerde sürüyle mevsimlik göç: koyun, keçi, at, deve, sığır.",
     "Orta Asya bozkırı, Arabistan, Sahel", (200, 176, 140)),
    ("Avcılık ve ren geyiği", "Ekim yapılamayacak kadar soğuk ormanda ve tundrada av, balık ve ren geyiği sürüleri.",
     "Sibirya, İskandinavya'nın kuzeyi, Kanada", (140, 150, 150)),
    ("Tarım yok", "Buz, çıplak çöl ya da çok yüksek dağ: yerleşik tarım ve sürü yok.", "Antarktika, Sahra'nın içi", (226, 222, 212)),
]
# ekin sırası ekinler.EKINLER ile aynı (tarim.json "ekinler")
TAHIL = {"bugday", "arpa", "cavdar", "yulaf"}; SICAK = {"misir", "sorgum", "dari"}; KOK_ = {"patates", "tpatates", "manyok", "yam"}
AGAC = {"hurma", "muz", "seker"}; AKDENIZ = {"zeytin", "uzum"}


def siniflandir():
    import ince
    I = ince.ince_oku()
    kara = I["kara"] & (I["k"] > 0); H, W = kara.shape
    R = json.load(open(os.path.join(KOK, "data", "tarim.json"), encoding="utf-8"))
    kod = np.array([e["kod"] for e in R["ekinler"]] + ["", ""], object)
    V = np.array(Image.open(os.path.join(KOK, "data", "tarim_veri.png")))
    h2 = R["yukseklik"]
    b0, b3 = V[:h2], V[3 * h2:4 * h2]
    # yarım çözünürlükten ince ızgaraya en yakın pikselle
    ii = np.minimum(np.arange(H) * h2 // H, h2 - 1); jj = np.minimum(np.arange(W) * V.shape[1] // W, V.shape[1] - 1)
    b0 = b0[ii][:, jj]; b3 = b3[ii][:, jj]
    puan = b0[..., 1] / 2.5; sulanan = ((b0[..., 0] >> 3) & 1).astype(bool)
    e1 = kod[np.clip(b0[..., 2].astype(int) - 1, -1, len(kod) - 3)]; e2 = kod[np.clip(b3[..., 0].astype(int) - 1, -1, len(kod) - 3)]
    e3 = kod[np.clip(b3[..., 1].astype(int) - 1, -1, len(kod) - 3)]
    bv = np.array(Image.open(os.path.join(KOK, "data", "bitki_veri.png")))
    biy = (bv[..., 0] & 31).astype(int)
    alfa = I["alfa"]
    ilk3 = lambda S: np.isin(e1, list(S)) | np.isin(e2, list(S)) | np.isin(e3, list(S))
    s = np.zeros((H, W), np.uint8)
    ekili = kara & (puan >= 10) & (e1 != "")
    def ata(m, ad):
        i = [x[0] for x in SISTEM].index(ad) + 1; m = m & (s == 0) & kara; s[m] = i
    ata(ekili & ((e1 == "celtik") | ((e2 == "celtik") & sulanan)), "Çeltik tarımı")
    ata(ekili & np.isin(biy, (1, 2)), "Gezici tarım")
    ata(ekili & (ilk3(AKDENIZ) | (biy == 9)), "Akdeniz tarımı")
    ata(ekili & np.isin(e1, list(KOK_)), "Kök ve yumru tarımı")
    ata(ekili & np.isin(e1, list(SICAK)), "Mısır ve darı tarımı")
    ata(ekili, "Tahıl ve hayvan tarımı")
    ata(np.isin(biy, (7, 8, 12)), "Avcılık ve ren geyiği")
    ata(np.isin(biy, (3, 9, 10, 11, 14, 16, 17)) | (np.isin(biy, (13,)) & (alfa > 0.04)), "Göçebe hayvancılık")
    ata(kara, "Tarım yok")
    lat = I["lat"]; aw = np.cos(np.radians(lat))[:, None] * kara; top = aw.sum()
    pay = [round(float((aw * (s == i + 1)).sum() / top), 4) for i in range(len(SISTEM))]
    return s, kara, pay, I["kesit"]


def yaz(s, yol):
    import ince
    pal = [12, 24, 34] * 256
    for i, x in enumerate(SISTEM, 1):
        pal[3 * i:3 * i + 3] = list(x[3])
    im = Image.fromarray(ince.gol_kenari(s), "P"); im.putpalette(pal); im.save(yol, optimize=True, transparency=0)


if __name__ == "__main__":
    s, kara, pay, kes = siniflandir()
    yol = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "data", "tarim_sistem.png")
    yaz(s, yol)
    if len(sys.argv) < 2:                                  # zincirde: tarim.json'a "sistemler"
        yj = os.path.join(KOK, "data", "tarim.json"); R = json.load(open(yj, encoding="utf-8"))
        R["sistemler"] = {str(i): dict(ad=a, ne=n, ornek=o, renk=list(r), pay=p) for i, ((a, n, o, r), p) in enumerate(zip(SISTEM, pay), 1)}
        json.dump(R, open(yj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for (ad, *_), p in zip(SISTEM, pay):
        print("  %-26s %%%5.1f" % (ad, 100 * p))
