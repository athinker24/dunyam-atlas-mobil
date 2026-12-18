# -*- coding: utf-8 -*-
"""Levha modelinin kendi basina anlasilir ozeti: OZET.md (insan / baska yapay zeka) ve
ozet.json (makine). Modelden uretilir; harita ya da hikaye degisince yeniden kos:
    python uretim/tektonik/ozet.py
Hikayenin donemleri ve olaylari girdi/tektonik/tarih.json'dan (sahibin son paketi, 18 Aralik;
PAKET.md); bu ozet levhalari, sinirlari ve Bird siniflarini modelden yazar.
"""
import json, os, sys
from collections import defaultdict
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import levhalar as M  # noqa: E402

D = os.path.dirname(os.path.abspath(__file__))
YON = ["kuzeye", "kuzeydoğuya", "doğuya", "güneydoğuya", "güneye", "güneybatıya", "batıya", "kuzeybatıya"]
def yon(v):
    return YON[int(round((np.degrees(np.arctan2(v[0], v[1])) % 360) / 45)) % 8]
AMAC = {frozenset(s["levhalar"]): s for s in json.load(open(os.path.join(M.KAYNAK, "sinirlar.json"), encoding="utf-8"))}
TARIH = json.load(open(os.path.join(M.KAYNAK, "tarih.json"), encoding="utf-8"))

def tur(ad):
    """kabuk türü sahibin paketinden (levhalar.json "kabuk"); kıta levhasının denizdeki kabuğu da sayılır"""
    k = M.LEVHALAR[ad]["kabuk"]
    if k == "kıta" and M.levhalar_json_kara(ad) < 0.9: return "kıta + okyanus"
    return {"kıta ve okyanus": "kıta + okyanus"}.get(k, k)

OLAYLAR = [("%d-%s MYÖ" % (d["aralik_myo"][0], ("%g" % d["aralik_myo"][1]).replace(".", ",")), d["ad"], d["ozet"], d.get("olaylar", []))
           for d in TARIH["donemler"]]

def _sinir_maske(a, b):
    i, j = M.LEVHALAR[a]["kimlik"], M.LEVHALAR[b]["kimlik"]
    A = M.kimlik == i; B = M.kimlik == j
    return (A & ndimage.binary_dilation(B)) | (B & ndimage.binary_dilation(A))

def daglar():
    """adlandirilmis yer sekilleri: en yuksek nokta arazide olculur"""
    out = []
    km_hucre = M.RKM * np.radians(180 / M.H)
    def tepe(maske, ad, benzer, koken):
        if not maske.any(): return
        z = np.where(maske, M.e, -1); r, c = np.unravel_index(np.argmax(z), z.shape)
        out.append((ad, (round(float(M.lat[r]), 1), round(float(M.lon[c]), 1)), int(round(z[r, c])), benzer, koken))
    yakin = lambda a, b, km: ndimage.distance_transform_edt(~_sinir_maske(a, b)) * km_hucre < km
    lv = lambda ad: M.kimlik == M.LEVHALAR[ad]["kimlik"]
    tepe(M.land & yakin("Kuzey Levhası", "Doğu Dil Levhası", 400) & lv("Kuzey Levhası"), "Mor Sıradağları", "Kafkas ölçeğinde Himalaya benzeri",
         "3, 2'nin altına giriyor (50 MYÖ'den beri); arkasında ~1 km'lik Şerit Yaylası. Hikâyede en yüksek doruk 6,4 km, sırt çoğunlukla 4-5 km; arazide ölçülen yükseklik yanda (en yüksek nokta max_elev_m ile sınırlı).")
    tepe(M.land & yakin("Kuzey Levhası", "Orta Blok", 300), "Sarı Sıradağları", "Zagros / Tayvan benzeri",
         "5, 4'ün altına giriyor (8 MYÖ'den beri); genç, dik, en yüksek güney orta kesim.")
    tepe(M.land & yakin("Doğu Dil Levhası", "Doğu Okyanusu Levhası", 450) & lv("Doğu Dil Levhası"), "Doğu Yay Dağları", "And benzeri yay",
         "Doğu Okyanusu, Doğu Hendeği'nde 3'ün altına dalıyor.")
    tepe(M.land & lv("Uzun Yarımada Bloğu"), "Uzun Yarımada sırtı", "Ölü Deniz fayı kıyısı",
         "7, 5'e bastırarak kuzeybatıya kayıyor; dar, dik sırt.")
    tepe(M.land & lv("Ada Bloğu"), "İç denizdeki ada (6)", "Ege / Tiren benzeri",
         "Yay ardı gerilmesi: parmak biçimli horst ve grabenler; Ada Hendeği güneyinde.")
    out.append(("Köprü Kıstağı", (30.4, -28.1), 400, "Panama benzeri", "3 MYÖ'de 1 ile 4 arasındaki boğazı kapattı; 80-400 m."))
    return out

def cumle(sinif, cift, ust, yak):
    a, b = cift; r = abs(yak)
    if sinif in ("SUB", "OCB"):
        alt = b if ust == a else a; return "%s, %s altına dalıyor (%.1f cm/yıl)." % (alt, ust, r)
    if sinif == "CCB":
        alt = b if ust == a else a; return "%s, %s levhasına çarpıyor, altına giriyor (%.1f cm/yıl)." % (alt, ust, r)
    if sinif in ("OSR", "CRB"): return "%s ile %s birbirinden ayrılıyor (%.1f cm/yıl)." % (a, b, r)
    if sinif in ("OTF", "CTF"): return "%s ile %s yan yana kayıyor." % (a, b)
    return "hareket yok denecek kadar az."

def uret():
    o = M.yaz()
    M.levhalar_json_kara = lambda ad: o["levhalar"][ad]["kara_payi"]
    kom = defaultdict(float)
    for a in M.ADIMLAR: kom[tuple(sorted((a["sol"], a["sag"])))] += a["km"]
    lev = []
    for ad in M.ADLAR:
        L = M.LEVHALAR[ad]; v = np.array(L["hiz"]); j = o["levhalar"][ad]
        komsu = sorted({b for (a, b) in kom if a == ad} | {a for (a, b) in kom if b == ad})
        lev.append({"kimlik": L["kimlik"], "ad": ad, "tur": tur(ad), "kapsam": L["kapsam"], "alan_milyon_km2": j["alan_milyon_km2"],
                    "kara_payi": j["kara_payi"], "tohum_enlem_boylam": L["tohum"], "hiz_cm_yil": round(float(np.hypot(*v)), 2),
                    "yon": (yon(v) if np.hypot(*v) > 0.05 else "sabit (çerçeve)") + (" (dönerek)" if ad in M.DONME else ""),
                    "euler_kutbu": j["euler_kutbu"], "euler_hizi_derece_My": j["euler_hizi_derece_My"], "komsular": komsu})
    grup = defaultdict(list)
    for a in M.ADIMLAR: grup[(a["sinir"], tuple(sorted((a["sol"], a["sag"]))))].append(a)
    sin = []
    for (ad, cift), ad_ in sorted(grup.items(), key=lambda x: -sum(a["km"] for a in x[1])):
        km = sum(a["km"] for a in ad_); sc = defaultdict(float)
        for a in ad_: sc[a["sinif"]] += a["km"]
        bas = max(sc, key=sc.get); yak = sum(a["yaklasma"] * a["km"] for a in ad_) / km
        ust = defaultdict(float)
        for a in ad_:
            if a["ust"]: ust[a["ust"]] += a["km"]
        pts = [ad_[0]["p"]] + [a["q"] for a in ad_]; nk = pts[::max(1, len(pts) // 12)] + [pts[-1]]
        u_ = max(ust, key=ust.get) if (ust and bas in ("SUB", "OCB", "CCB")) else None
        goruntu_km = sum(a["km"] for a in ad_ if a["goruntude"])
        am = AMAC.get(frozenset(cift))
        tasarim = am is None          # paketin 29 sınırının dışında kalan çift (kimlik rasterındaki küçük değme)
        ad_uzun = (am["aciklama"].split(":")[1].split(";")[0].strip() if (am and ":" in am["aciklama"]) else " / ".join(cift))
        not_ = ("[tasarım] " if tasarim else "") + cumle(bas, cift, u_, yak) + (" Hikâyede: %s." % am["aciklama"] if am else "")
        sin.append({"sinir": ad, "ad": ad_uzun, "levhalar": list(cift), "uzunluk_km": round(km), "hikayede_cizili_km": round(goruntu_km),
                    "baskin_sinif": bas, "sinif_paylari": {k: round(v / km, 2) for k, v in sorted(sc.items(), key=lambda x: -x[1])},
                    "ort_yaklasma_cm_yil": round(yak, 2), "ust_levha": u_, "amaclanan_tur": am["tur"] if am else None,
                    "anlam": not_, "kaba_iz_enlem_boylam": [[round(p[0], 1), round(p[1], 1)] for p in nk]})
    DG = daglar()
    YER = []
    _h = open(os.path.join(M._Y.GIRDI, "tektonik", "HIKAYE.md"), encoding="utf-8").read()
    if "## Yer adları" in _h:
        for _s in _h.split("## Yer adları", 1)[1].split("\n## ", 1)[0].splitlines():
            _p = [x.strip() for x in _s.strip().strip("|").split("|")]
            if len(_p) == 4 and _p[1].endswith("°") and _p[0] != "ad":
                YER.append({"ad": _p[0], "enlem": float(_p[1].rstrip("°")), "boylam": float(_p[2].rstrip("°")), "hikaye": _p[3]})
    J = {"ne": "Dünyam (kurgusal gezegen) levha tektoniği özeti, sahibin son paketi (18 Aralık, girdi/tektonik/PAKET.md). "
               "Bütün küre sahibin levha kimliği tuvalinden; hızlar ve tohumlar paketten; sınıflar hesaptan.",
         "gezegen": {"yaricap_km": M.RKM, "gun_saat": M.w.rotation_period_h, "eksen_egikligi_derece": M.w.axial_tilt_deg,
                     "kara": "tek kıta, yaklaşık 60°K..7°G ve 47°B..43°D; karanın ~%7'si, gerisi okyanus"},
         "kurallar": {"koordinat": "enlem kuzey +, boylam doğu + (−180..180), derece",
                      "hiz": "cm/yıl, Kuzey Levhası sabit kabul edilir (göreli çerçeve)",
                      "sinif_olcutu": "Bird (2003) PB2002: göreli hız sınıra 20°'den yakınsa yanal, değilse yaklaşma/ayrılma; iki yanı denizse okyanusal",
                      "ust_levha": "dalma/çarpışmada: kıta tarafı; ikisi de aynıysa levha sırası"},
         "siniflar": M.SINIF_AD, "levhalar": lev, "sinirlar": sin, "amaclanan_tur_karsilastirma": o["amaclanan_tur_karsilastirma"],
         "uyum_uzunluk_agirlikli": o["uyum_uzunluk_agirlikli"],
         "dag_ve_yer_sekilleri": [{"no": str(i + 1), "ad": a, "enlem_boylam": p, "yukseklik_m": h, "gercek_benzeri": g, "koken": k}
                                  for i, (a, p, h, g, k) in enumerate(DG)],   # "no": uretim/buzul/ ve uretim/su/ etiket olarak okur
         "yer_adlari": YER,
         "tarih_eskiden_yeniye": [{"donem": d, "ad": a, "ozet": t, "olaylar": ol} for d, a, t, ol in OLAYLAR],
         "dosyalar": {"../../girdi/tektonik/PAKET.md": "sahibin son tektonik paketi: dosyalar, bloklar, düzeltilen çelişkiler, seçimler",
                      "../../girdi/tektonik/tarih.json": "dönemler, olaylar, sınır çizelgesi, eski okyanuslar, yer şekilleri (tek kaynak olaylar.py)",
                      "../../girdi/tektonik/gecmis/gecmis.geojson": "91 yaş için geri kurgu: bloklar, okyanus adları, sırtlar, hendekler",
                      "../../girdi/tektonik/HIKAYE.md": "önceki paketin hikâye metni ve yer adları tablosu (yer adları buradan okunur)",
                      "gorsel/levha_dunya.png": "tüm gezegen, Equal Earth", "gorsel/levha_kure.png": "iki küre görünümü",
                      "gorsel/levha_haritasi.png": "kıta ayrıntısı, zaman çizelgesi",
                      "sinirlar.geojson": "her sınır adımı bir LineString; özellikler: sinir, sol, sag, sinif, ust, yaklasma, yanal, km, goruntude",
                      "levha_kimlik.png": "model ızgarası (0,1°; 3600×1800, satır 0 = 90°K), değer = levha kimliği; ön yay kuralı uygulanmış",
                      "levhalar.json": "levha alanları, Euler kutupları, amaçlanan türle karşılaştırma",
                      "../../girdi/tektonik/": "sahibin girdileri (levha_kimlik_tuval.png, levhalar.json, sinirlar.json, okyanus_tabani_yasi_tuval.png, bloklar/), 16k kaydı",
                      "README.md": "kararların tarihçesi (geçersiz eski hikâye belge/gecmis/GUNLUK.md'de)"}}
    json.dump(J, open(os.path.join(D, "ozet.json"), "w"), ensure_ascii=False, indent=1)
    # ---------------- OZET.md
    L = []
    L += ["# Dünyam levha tektoniği — özet", "",
          "Bu belge kendi başına okunacak biçimde yazıldı (başka bir kişi ya da yapay zekâ sohbeti için). "
          "Aynı bilgi makine için `ozet.json`'da. Hikâyenin dönemleri ve olayları `girdi/tektonik/tarih.json`'da (sahibin paketi, `PAKET.md`), kararların tarihçesi `README.md`'de. "
          "Belge `uretim/tektonik/ozet.py` ile modelden üretilir; elle düzenleme, betiği koş.", "",
          "## 1. Kısaca", "",
          "Dünyam kurgusal bir gezegen: yarıçap %.0f km, gün %g saat, eksen eğikliği %g°. Tek bir kıtası var "
          "(yaklaşık 65°K ile 2°G arası); gerisi okyanus. Bugün 13 levha var: 6 kıta levhası, 1 ince kıta (Eşik Bloğu) ve 6 okyanus levhası; "
          "bütün küre kaplı. Kıta 22 kabuk bloğundan kurulmuştur (en yaşlısı 3400 MYÖ). Bugün iki çarpışma etkindir: "
          "3, 2'nin altına giriyor (Mor Sıradağları); 5, 4'ün altına giriyor (Sarı Sıradağları). Kaçış Bloğu 26 MYÖ'den beri Büyük Kaçış Fayı "
          "boyunca doğuya kaçıyor. 3 milyon yıl önce 1 ile 4 arasındaki boğaz Köprü Kıstağı ile kapandı. Batı Kıtası ve Güney Kıtası "
          "bugün çoğu batık kıtadır (Batı Platosu, Güney Kıtası)." % (M.RKM, M.w.rotation_period_h, M.w.axial_tilt_deg), "",
          "![tüm gezegen](gorsel/levha_dunya.png)", "",
          "## 2. Okuma kuralları", "",
          "- Koordinat: enlem kuzey +, boylam doğu + (−180..180), derece.",
          "- Hız: cm/yıl, **Kuzey Levhası sabit** kabul edilir; diğer hızlar ona göredir (sahibin `girdi/tektonik/levhalar.json`'u). "
          "Her levhanın Euler vektörü paketteki tohum noktasındaki hızdan (ve Doğu Dil ile Eşik'in dönmesinden) kurulur.",
          "- Levhaların yeri sahibin levha kimliği tuvalinden (bütün küre). Tek değişiklik atlasın ön yay kuralı: yay volkanı veren "
          "dalmalarda hendek kıyıdan en çok ~100 km açığa çekilir (README.md \"Ön yay kuralı\").",
          "- Sınır türü elle yazılmadı: her ~55 km'lik sınır adımında iki levhanın göreli hızından hesaplandı "
          "(Bird 2003, PB2002 ölçütü): göreli hız sınıra 20°'den yakınsa **yanal**, değilse **yaklaşma** ya da **ayrılma**; "
          "iki yanı denizse okyanusal, değilse kıtasal. Hikâyedeki amaçlanan türle karşılaştırma bölüm 5'te.",
          "- [tasarım] işaretli sınırlar paketin sınır tablosunda yok (kimlik rasterındaki küçük değmeler).", "",
          "| kısaltma | anlamı |", "|---|---|"]
    L += ["| %s | %s |" % (k, v) for k, v in M.SINIF_AD.items()]
    L += ["", "## 3. Levhalar", "", "| no | levha | tür | kapsam | alan (milyon km²) | kara payı | hareket (Kuzey'e göre) | komşular |", "|---|---|---|---|---|---|---|---|"]
    for x in lev:
        L.append("| %d | %s%s | %s | %s | %.1f | %%%d | %s | %s |" % (x["kimlik"], x["ad"], "", x["tur"], x["kapsam"],
                 x["alan_milyon_km2"], round(100 * x["kara_payi"]), ("%s %.1f cm/yıl" % (x["yon"], x["hiz_cm_yil"])) if x["hiz_cm_yil"] > 0.05 else x["yon"],
                 ", ".join(x["komsular"])))
    L += ["", "## 4. Sınırlar", "", "Uzunluğa göre sıralı; 150 km'den kısa parçalar tabloda yok (hepsi `ozet.json`'da). 'yaklaşma' artıysa levhalar "
          "birbirine yaklaşıyor, eksiyse ayrılıyor. Aynı levha çifti birden çok parçaya bölünmüşse her parça ayrı satır.", "",
          "| sınır | arasındaki levhalar | baskın tür (Bird) | uzunluk (km) | yaklaşma (cm/yıl) | üst levha | anlamı |", "|---|---|---|---|---|---|---|"]
    for x in sin:
        if x["uzunluk_km"] < 150: continue
        L.append("| %s | %s | %s (%%%d) | %d | %+.1f | %s | %s |" % (x["ad"], " / ".join(x["levhalar"]), M.SINIF_AD[x["baskin_sinif"]],
                 round(100 * x["sinif_paylari"][x["baskin_sinif"]]), x["uzunluk_km"], x["ort_yaklasma_cm_yil"], x["ust_levha"] or "—", x["anlam"]))
    L += ["", "## 5. Amaçlanan tür ile Bird sınıfı", "",
          "Sahibin `sinirlar.json`'undaki amaçlanan türler ile bu modelin Bird sınıfı, sınır başına. Uyum = paketin seçtiği kesimde "
          "(kara: en az bir yanı kara olan adımlar; deniz: iki yanı deniz; hepsi) amaçlanan türlerden birine düşen adımların uzunluk payı "
          "(ayrılma = OSR, CRB; yanal = OTF, CTF; yaklaşma = SUB, OCB, CCB). 'paket' sütunu sahibin kendi ölçümü. Uzunluk ağırlıklı uyum "
          "bu modelde **%.2f** (paket 0,91). Hikâyenin kuralı: ayrılırsa **tablo esas alınır**, fark not edilir." % o["uyum_uzunluk_agirlikli"], "",
          "| levhalar | hikâyedeki tür | kesim | km | uyum | paket | sınıf payları |", "|---|---|---|---|---|---|---|"]
    for x in o["amaclanan_tur_karsilastirma"]:
        L.append("| %s | %s | %s | %d | %s | %s | %s |" % (" / ".join(x["levhalar"]), x["tur"], x["kesim"], x["km"],
                 ("%%%d" % round(100 * x["uyum"])) if x["uyum"] is not None else "—", "%%%d" % round(100 * x["paket_uyum"]),
                 ", ".join("%s %%%d" % (k, round(100 * v)) for k, v in x["paylar"].items()) or "—"))
    L += ["", "## 6. Dağlar ve yer şekilleri (kıta)", "", "![kıta](gorsel/levha_haritasi.png)", "",
          "En yüksek noktalar araziden ölçüldü (sınırın 300-450 km'si içinde ya da levhanın karasında).", "",
          "| ad | yer (enlem, boylam) | yükseklik (m) | gerçek benzeri | kökeni |", "|---|---|---|---|---|"]
    for a, p, h, g, k in DG:
        L.append("| %s | %.1f, %.1f | %d | %s | %s |" % (a, p[0], p[1], h, g, k))
    L += ["", "Sahibin yer adları (HIKAYE.md, atlas enlem ve boylamı; ad yerleri, sıradağlarda yaklaşık orta nokta):", "",
          "| ad | enlem | boylam | hikâyedeki karşılığı |", "|---|---|---|---|"]
    L += ["| %s | %.1f | %.1f | %s |" % (y["ad"], y["enlem"], y["boylam"], y["hikaye"]) for y in YER]
    L += ["", "## 7. Tarih (eskiden yeniye)", "", "Sahibin `tarih.json`'undan; %d dönem, %d olay. Olaylar `ozet.json`'da." % (
        len(OLAYLAR), sum(len(x[3]) for x in OLAYLAR)), ""]
    L += ["%d. **%s, %s**: %s" % (i + 1, d, a, t) for i, (d, a, t, _) in enumerate(OLAYLAR)]
    L += ["", "## 8. Açık kararlar", "",
          "- Doğu Okyanusu Levhası'nın hız tohumu (25°K 62°D) sahibin tuvalinde Büyük Okyanus'a düşüyor; hız yine o noktada verilmiş sayıldı "
          "(paketin Euler vektörüyle aynı), etiket levhanın içine kondu.",
          "- 400 MYÖ'den eski bütün konumlar şematik; batık kıtaların (Batı Platosu, Güney Kıtası) derinliği belirlenmedi (PAKET.md).",
          "- Doğu Dil Levhası dönerek ilerliyor (doğu ucu ~2,4, batı ucu ~1,2 cm/yıl); Euler vektörüne 0,3°/My dönme eklendi. Eşik Bloğu da 0,3°/My döner.", "",
          "## 9. Dosyalar", ""]
    L += ["- `%s`: %s" % (k, v) for k, v in J["dosyalar"].items()]
    open(os.path.join(D, "OZET.md"), "w").write("\n".join(L) + "\n")
    print("yazildi: OZET.md, ozet.json;", len(sin), "sinir grubu")

if __name__ == "__main__":
    uret()
