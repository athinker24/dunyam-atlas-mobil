"""Dünyam'ın kendi hayvanlarını tür reposundan alır: 120 tür (118 yaşayan, 2 sönen), 12 dönemlik göç tarihi, resimler.

Kaynak: sahibin `athinker24/goc-ve-evrim-simulasyonu` reposu. Türlerin yeri orada atlasın iklim, biyom ve arazisinden
hesaplandı (`tools/atlas/faz_yayil.py`; varsayımlar `atlas-varsayimlar.md`, dönemler `atlas-faz-01..12.md`). Burada yer
hesabı YOK, yalnız paketleme var. Bir kez koşulur; tür reposu değişince yeniden:

    python uretim/hayvan/tur_al.py --kaynak ../goc-ve-evrim-simulasyonu --yer <faz çıktılarının klasörü>

Çıktı: `uretim/hayvan/tur/turler.json` (ad, künye, tarif, tarih), `uretim/hayvan/tur/yerler.npz` (yer maskeleri),
`data/tur/<id>.webp` (800 × 600) ve `data/tur/<id>-k.webp` (240 × 180). Sonra `tur.py` koşulur.
"""
import argparse, glob, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
from iz import iz  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
ZAMAN = ["4 ile 3,7 milyon yıl önce", "3,7 ile 3,3 milyon yıl önce", "3,3 ile 3 milyon yıl önce", "3 ile 2,7 milyon yıl önce",
         "2,7 ile 2,4 milyon yıl önce", "2,4 ile 2 milyon yıl önce", "2 ile 1,7 milyon yıl önce", "1,7 ile 1,4 milyon yıl önce",
         "1,4 ile 1 milyon yıl önce", "1 milyon ile 700 bin yıl önce", "700 ile 370 bin yıl önce", "Son 370 bin yıl"]
DENIZ = [-8, -13, -16, -21, -51, -53, -55, -58, -59, -95, -119, -119]     # her dönemin soğuk ucunda deniz (m), kilitli takvim
KARA = {1: "büyük kıta", 2: "güneybatı kıtası", 3: "ada", 5: "ara ada"}
KARADA = {1: "büyük kıtada", 2: "güneybatı kıtasında", 3: "adada", 5: "ara adada"}
SINIF = [("otobur", "İri otoburlar"), ("yirtici", "Büyük yırtıcılar"), ("kucuk", "Küçük memeliler"), ("primat", "Primatlar"),
         ("kus", "Kuşlar"), ("surungen", "Sürüngenler")]
KADEME = {"buyuk-otobur": "otobur", "cok-buyuk-otobur": "otobur", "dominant-etobur": "yirtici", "kucuk-otobur": "kucuk",
          "kucuk-etobur": "kucuk", "primat": "primat", "buyuk-kus": "kus", "taban-kus": "kus", "surungen": "surungen"}
OZEL_SINIF = {"synthetoceras": "otobur", "ada-kaplumbagasi": "surungen", "ada-yilani": "surungen"}
ATA_EK = {"15-primat-gece@ara": 2}          # kendi adıyla kayıtlı ama atası olan tür: ayrıldığı dönem
SONEN = {"16-B": 5, "plesiogulo": 6}
# Faz 2 kararı: Stegodon gelince yüzde 20 küçüldü (künye başlangıç kütlesini yazıyordu)
BEDEN = {"14-B": "1,2 ile 2 ton"}
GUNEY, KISTAK = "Deniz alçalınca güney boğazından ", "Köprü Kıstağı'ndan "
SIGINAK = "Soğuk dönemi küçük bir sığınakta atlattı (varsayım)."
SOGUK = "Soğuğa uyum sağladı: postu kalınlaştı, yüzde 10 irileşti."
BOZKIR = "Soğuk dönemlerde bozkır parçalandı, yeri yaklaşık yarıya indi."
# dönem belgelerindeki olaylar (atlas-faz-01..12.md); ayrılmalar ve bugünkü yer aşağıda veriden yazılır
OLAY = {
    "stegodon": {1: "Boğazı yüzerek ara adaya ve güneybatı kıtasına geçti.", 10: "Ara adadan silindi."},
    "14-B": {2: "Stegodon gelince yüzde 20 küçüldü; 2 metrenin altındaki yaprağa indi."},
    "uc-parmakli-at": {1: "Açık bozkırı bozkır atına bırakıp yumuşak zeminli nehir kenarına çekildi.",
                       2: "Yüzde 10 küçüldü, yan parmakları genişledi.", 9: SOGUK},
    "proailurus": {9: SOGUK}, "vishnuonyx": {9: SOGUK},
    "15-primat-gece@ara": {1: "Güneybatı kıtasından salla ara adaya ulaştı.",
                           3: "Boğucu yılandan korunmak için dar ağaç kovuklarında uyumaya başladı."},
    "ada-kaplumbagasi": {3: "Yuvasını taşlı yamaca kazmaya başladı.", 6: "Yırtıcılar gelince kabuğunun kenarı yüzde 10 kalınlaştı."},
    "elasmotherium": {3: "51. enlemin güneyinde kalıcı topluluk kurdu.", 7: "Güney bozkırı ona kaldı, mamut kuzeyde durdu."},
    "mamut": {7: "Güney bozkırına inmedi, kuzeyde kaldı.", 11: "Buzulda 2,5 milyon km²'ye yayıldı."},
    "12-A": {4: KISTAK + "büyük kıtaya yürüdü.", 10: "Adaya yerleşti."},
    "12-B": {4: KISTAK + "büyük kıtaya yürüdü.", 6: "Adaya yerleşti."},
    "dev-varanid": {4: KISTAK + "büyük kıtaya yürüdü.", 5: "Adaya yerleşti."},
    "pachycrocuta": {4: "Avının ardından Köprü Kıstağı'nı aşıp güneybatı kıtasına yerleşti."},
    "15-C": {4: "Dev sırtlan gelince daha sıkı sürü kurdu.",
             5: GUNEY + "ara adaya ve büyük kıtaya geçti. Ayak tarağı yüzde 10 uzadı."},
    "15-F": {4: "Dev sırtlan gelince yuvasını nöbetleşe beklemeye başladı."},
    "15-G": {5: "Açık savanı dev sırtlana bırakıp ağaçlığa çekildi. Ön kolu yüzde 10 kalınlaştı."},
    "procapra": {4: "Kuraklık genişleyince güneydeki kurak yerlere yayıldı."},
    "dev-asya-civeti": {5: GUNEY + "ara adaya ve güneybatı kıtasına geçti."},
    "paradolichopithecus": {5: GUNEY + "ara adaya ve güneybatı kıtasına geçti."},
    "protocyon": {5: GUNEY + "güneybatı kıtasına geçti, ara adaya ve adaya yerleşti."},
    "toxodon": {5: KISTAK + "güneybatı kıtasına geçti."},
    "pachyrukhos": {5: KISTAK + "güneybatı kıtasına geçti.", 11: "Deniz alçalınca adaya yerleşti."},
    "spirocerus": {5: KISTAK + "güneybatı kıtasına geçti.", 11: "Deniz alçalınca adaya yerleşti.",
                   12: "Adadakiler yüzde 15 küçüldü, aynı tür kaldı."},
    "15-primat": {5: GUNEY + "ara adaya ve büyük kıtaya geçti."},
    "ada-timsahi": {5: "Deniz alçalınca adadan güneybatı kıtasına, ara adaya ve büyük kıtaya yayıldı."},
    "13-D": {5: KISTAK + "büyük kıtaya geçti."}, "13-E": {5: KISTAK + "büyük kıtaya geçti."},
    "13-primat": {5: KISTAK + "büyük kıtaya geçti."},
    "13-F": {5: KISTAK + "büyük kıtaya geçti.", 11: "Büyük kıtadaki yerini yitirdi."},
    "16-A": {6: "Arka bacağı yüzde 10 uzadı, sıçraması güçlendi."},
    "16-C": {6: "Protocyon'un yaşadığı yerlerden silindi."},
    "halic-timsahi": {7: "Kıyı boyunca ilerleyip büyük kıtanın ırmak ağızlarına yerleşti."},
    "mangrov-chevrotain": {8: "Haliç timsahına uydu: küçüldü, toynakları genişledi, sığ suya çekildi."},
    "step-ati-b5": {9: BOZKIR}, "dev-deve": {9: BOZKIR}, "homotherium": {9: BOZKIR}, "palaeocastor": {9: BOZKIR},
    "toplu-otlayici": {9: "Soğuk dönemlerde bozkır parçalandı, yeri yarıdan aza indi."},
    "hexaprotodon-b7": {9: SIGINAK}, "dev-nehir-timsahi": {9: SIGINAK}, "euceratherium": {10: SIGINAK}, "13-C": {10: SIGINAK},
    "hyaenodon": {10: SIGINAK}, "dorcatherium": {11: SIGINAK}, "sivatherium@dogu": {11: SIGINAK}, "kolobin-primat@dogu": {11: SIGINAK},
    "14-E": {11: "Buzulda yağmur ormanı küçüldü, yeri 136 bin km²'ye indi."},
    "arctotherium": {11: "Buzulda ara adaya kadar iniyor, ılık dönemde geri çekiliyor."},
    "16-B": {5: "Söndü: son ormanı yok oldu, öbür uygun yer ulaşamayacağı kadar uzaktı."},
    "plesiogulo": {6: "Söndü: soğuk dönemlerde birkaç yüz hayvana inmişti."},
}
# tarif metinleri resim için yazılmıştı; resme ve faz numarasına değinen cümleler kartta olmaz
METIN = [(r"(ugünkü .{3,40}?) ayrılsın diye ", r"\1 farklı olarak "), (r" O tüneyen hâliyle çizildi, bu süzülürken\.", ""),
         (r" Kovuğun ağzından bakarken çizildi\.", ""), (r"Faz 1'de adaya ulaşan kardeşi\.", "Güneybatıdaki gece primatının adaya ulaşan kardeşi."),
         (r"Batıdaki kardeşinden Faz 1 ile 4 arasında koptu, Faz 10.da ayrı tür sayıldı\.", "Batıdaki kardeşinden 4 ile 2,7 milyon yıl önce koptu."),
         (r"^Adadaki kardeşinin anakaradaki atası\.", "Ada Pachyrukhos'unun anakaradaki atası.")]


def dosya(k):
    return k.replace("@", "-")


def km2(a):
    """bin km² → okunur sayı"""
    return ("%.1f milyon km²" % (a / 1000)).replace(".", ",").replace(",0 ", " ") if a >= 950 else "%d bin km²" % max(1, round(a))


# iz: yerler o anki atlasla hesaplanmış sayılır; önce tür reposundaki hesap BU atlasla koşulmuş olmalı (iz.py)
def main():
    p = argparse.ArgumentParser(); p.add_argument("--kaynak", required=True); p.add_argument("--yer", required=True)
    p.add_argument("--resimsiz", action="store_true"); a = p.parse_args()
    G = [t for f in sorted(glob.glob(os.path.join(a.kaynak, "data/gorsel/*.json"))) for t in json.load(open(f, encoding="utf-8"))["turler"]]
    SP = json.load(open(os.path.join(a.kaynak, "data/species.json"), encoding="utf-8"))
    ad = {t["id"]: re.sub(r" \(söndü\)", "", t["ad"]) for t in G}
    B = np.load(os.path.join(a.yer, "f12_bugun/maske3.npz")); alan = B["A"] * 1000; sh = alan.shape; n = alan.size
    O = np.load(os.path.join(a.yer, "f12_bugun/ortam.npz"))
    Z = [np.load(os.path.join(a.yer, "f%d_yayilim.npz" % f)) for f in range(1, 13)]
    gn = Z[11]["gn"]
    ac = lambda z, k: np.unpackbits(z[k])[:n].reshape(sh).astype(bool) if k in z.files else None
    # kardeş türler: ayrıldığı dönem ve atası
    kardes = {}
    for f in range(1, 13):
        for k in Z[f - 1].files:
            if k.startswith("kc_"): kardes.setdefault(k[3:], f)
    kardes.update(ATA_EK)
    ata = {k: k.split("@")[0] for k in kardes}

    def ham(k, f):              # dönemin soğuk ucu; f = 13 bugün
        z = Z[min(f, 12) - 1]; u = "n" if f == 13 else "c"
        m = ac(z, "%s_%s" % (u, k)); m = ac(z, "k%s_%s" % (u, k)) if m is None else m
        for ek in {"stegodon": ("stegodon@ara", "stegodon@gb"), "step-ati-b5": ("soguk-step-ati",), "11-A": ("prodolichotis",)}.get(k, ()):
            e = ac(z, "%s_%s" % (u, ek)) if u + "_" + ek in z.files else None
            if e is not None: m = e if m is None else m | e
        return m

    def yer(k, f):
        if k in kardes and f < kardes[k]: return yer(ata[k], f)          # ayrılmadan önce atasının yeri
        if k in SONEN and f >= SONEN[k]: return np.zeros(sh, bool)
        m = ham(k, f)
        if k == "stegodon" and f == 1: m = m | (ham(k, 2) & np.isin(Z[1]["gc"], (2, 5)) & (Z[0]["gc"] > 0))   # Faz 1'de geçti; yeri ilk kez Faz 2 koşusunda
        if m is None and k in ("ada-kaplumbagasi", "ada-yilani"): m = ham(k, 2)     # başından beri ara adada (Faz 2 kararı)
        if m is None: raise SystemExit("yer yok: %s, dönem %d" % (k, f))
        m = m.copy()
        for x, fx in kardes.items():
            if ata[x] == k and f >= fx and x not in ATA_EK: m &= ~ham(x, f)
        return m
    M = {t["id"]: np.stack([yer(t["id"], f) for f in range(1, 14)]) for t in G}
    kara = np.stack([np.load(os.path.join(a.yer, "f%d_serin/maske3.npz" % f))["kara"] for f in range(1, 13)] + [B["kara"]])
    Tay = O["T"][:, 1:3 * sh[0]:3, 1:3 * sh[1]:3]          # aylık sıcaklık (°C); yer ızgarası iklim ızgarasının üçte biri
    L = []
    for t in G:
        k = t["id"]; b = k.split("@")[0]; m = M[k][12]; w = alan * m; top = float(w.sum())
        kun = t["kunye"].split(" · "); ks = re.search(r"kışı (-?\d+), yazı (-?\d+)", t["kunye"]); ks = [int(ks[1]), int(ks[2])] if ks else None
        if ks is None and top:          # künyede sıcaklığı yazmayan türler: aynı hesap, yurdunun ortalaması
            s = [float((x * w).sum() / top) for x in Tay]; ks = [round(min(s)), round(max(s))]
        yurt = [x for x in kun[1:] if not re.search(r"kışı|bugünkü yeri|Faz \d", x)]
        yurt = re.sub(r", (yılda \d+ mm yağış|eğim \d+|iki kıtada.*|ara ada|gececi|karada avlanır|yuva kazar|kalabalık sürü|koloni|sürüyle avlanır|denize açılır|ağaçta yaşardı)", "", yurt[0]) if yurt else ""
        kb = {q: float(w[gn == q].sum()) for q in KARA}; kb = {q: v for q, v in kb.items() if v >= 0.05 * top or v > 20}      # kırıntı toplulukları sayma
        tarih = {f: [s] for f, s in OLAY.get(k, {}).items()}
        yeni = {}
        if k in kardes:
            f = kardes[k]; tarih.setdefault(f, []).insert(0, "Ayrı tür oldu. Atası: %s." % ad[ata[k]])
        for x, f in kardes.items():
            if ata[x] == k: tarih.setdefault(f, []); yeni.setdefault(f, []).append(ad[x])
        for f, x in yeni.items(): tarih[f].append("%s topluluğu ayrı tür oldu: %s." % (("Bir", "İki")[len(x) - 1], " ve ".join(x)))
        if k == "elasmotherium": tarih[12].append("Güneydeki küçük topluluğu söndü.")
        ilk = {q for q in KARA if alan[M[k][0] & (Z[0]["gc"] == q)].sum() >= 1}
        if k not in kardes and 1 not in tarih:
            tarih[1] = ["%s yaşıyordu." % " ve ".join(KARADA[q] for q in sorted(ilk)).capitalize()]
        s = t["tr"]
        for x, y in METIN: s = re.sub(x, y, s)
        if re.search(r"çizil|Faz \d|ayrılsın", s): raise SystemExit("tarifte resim ya da faz sözü: %s: %s" % (k, s))
        L.append(dict(id=dosya(k), ad=ad[k], sinif=OZEL_SINIF.get(b) or KADEME[SP[b]["kademe"]], beden=BEDEN.get(k, kun[0]), kutle=SP.get(b, {}).get("kutle_kg"), yurt=yurt,
                      kis_yaz=ks, tarif=s, alan=round(top, 1), alan_yazi=km2(top) if top else None, karalar=[KARA[q] for q in kb],
                      sondu=SONEN.get(k), ata=dosya(ata[k]) if k in kardes else None, ayrildi=kardes.get(k),
                      tarih=[[f, " ".join(tarih[f])] for f in sorted(tarih)]))
        # yeni karaya varış olay listesinde anlatılmış mı
        for q in KARA:
            v = [f for f in range(1, 13) if alan[M[k][f - 1] & (Z[f - 1]["gc"] == q)].sum() >= 5]
            if k not in kardes and q not in ilk and v and q in kb and v[0] not in tarih: print("UYARI anlatılmayan varış:", k, KARA[q], v[0])
    json.dump(dict(ne="Dünyam'ın hayvanları (tur_al.py); kaynak goc-ve-evrim-simulasyonu", iz=iz(), siniflar=SINIF, zaman=ZAMAN, deniz=DENIZ, turler=L),
              open(os.path.join(BURASI, "tur", "turler.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dx, dy = B["lon"][1] - B["lon"][0], B["lat"][0] - B["lat"][1]
    np.savez_compressed(os.path.join(BURASI, "tur", "yerler.npz"), kimlik=np.array([x["id"] for x in L]), kara=np.packbits(kara), sh=np.array(sh),
                        yer=np.stack([np.packbits(M[t["id"]]) for t in G]), alan=alan[:, 0].astype(np.float32) if np.allclose(alan, alan[:, :1]) else alan.astype(np.float32),
                        kesit=np.array([B["lon"][0] - dx / 2, B["lat"][-1] - dy / 2, B["lon"][-1] + dx / 2, B["lat"][0] + dy / 2]))
    if not a.resimsiz:
        os.makedirs(os.path.join(_Y.DATA, "tur"), exist_ok=True)

        def isle(t):
            im = Image.open(os.path.join(a.kaynak, t["resim"])).convert("RGB").resize((1200, 900), Image.LANCZOS); yol = os.path.join(_Y.DATA, "tur", dosya(t["id"]))
            im.resize((800, 600), Image.LANCZOS).save(yol + ".webp", quality=74, method=4)
            im.crop((96, 72, 1104, 828)).resize((240, 180), Image.LANCZOS).save(yol + "-k.webp", quality=70, method=4)
        list(ThreadPoolExecutor(4).map(isle, G))
    print(len(L), "tür;", sum(1 for x in L if not x["sondu"]), "yaşayan; yerler.npz %.1f MB" % (os.path.getsize(os.path.join(BURASI, "tur", "yerler.npz")) / 1e6))


if __name__ == "__main__":
    main()
