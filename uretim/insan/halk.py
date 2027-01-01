"""İnsanın on iki halkı: genel görünüşü, merkezi, yurdu ve resimleri. `insan.py` buradan okur (`data/insan.json` → `halklar`).

    python uretim/insan/halk.py ../goc-ve-evrim-simulasyonu      # resimleri yeniler: data/halk/<no>.webp ve <no>-k.webp

Kararlar sahibin, tür reposunda: `insan-51-halklar.md`; çizimler `gorseller/halk-cizim-NN.webp`. Sınır yok, numara bir merkezdir.
Tenin sırası morötesinden, bedenin yönü sıcaklıktan; tonlar, sayılar, saç, yüz, göz oranları, kıl ve 60 bin yıllık ayrılık VARSAYIM.
Kış, yaz (°C, kişi ağırlıklı), nüfus ve tarım tarihleri kaynak_tarim.json'dan (`sayilar`); buradaki kış ve yaz onunla ezilir. Yurt satırları bu atlastan.
Yurt: herkes dağı (3.000 m üstü kapalı) ve denizi dolaşarak en yakın merkeze sayılır (tür reposu, `engel.py`).
Komşuluk merkezlerin yakınlığından, tasarım. Adlar geçici.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402

GOZ = [["koyu kahve", "#2c1a11"], ["kahve", "#5f3a20"], ["açık kahve", "#9a6a34"], ["ela", "#7f7440"], ["mavi gri", "#7b919c"]]
ALAN = "n ad m ten renk sac yuz beden kil sakal goz erkek kadin kis yaz yurt komsu ayri".split()
# m: merkez [boylam, enlem]; goz: GOZ sırasıyla %; erkek, kadin: [cm, kg]; ayri: komşusu yoksa nedeni
HALK = [dict(zip(ALAN, h)) for h in [
    (1, "Güneydoğu", [17, 9], "Çok koyu kahve", "#4a2e20", "Sık kıvırcık, siyah", "Oval", "İnce, uzun kollu ve bacaklı", "Az", "Orta", [70, 30, 0, 0, 0], [173, 62], [160, 52], 18, 23, "Kuru orman ve savan, tepelik", [2], ""),
    (2, "Güney ortası", [-13, 8], "Çok koyu kahve", "#4a2e20", "Sık kıvırcık, siyah", "Oval, biraz uzun", "İnce, uzun kollu ve bacaklı", "Az", "Orta", [70, 30, 0, 0, 0], [173, 62], [160, 52], 17, 23, "Kuru ağaçlık ve savan, yüksek yayla", [1, 3], ""),
    (3, "Güneybatı", [-31, 7], "Çok koyu kahve", "#4a2e20", "Sık kıvırcık, siyah", "Kısa, dolgun", "İnce, uzun kollu ve bacaklı", "Az", "Orta", [75, 25, 0, 0, 0], [173, 62], [160, 52], 18, 23, "Savan, ağaçlık ve yağmur ormanı", [2], ""),
    (4, "Büyük ada", [-10, 31], "Koyu kahve", "#84573c", "Kıvırcık, bakır kızılı", "Geniş alın, daralan", "İnceye yakın", "Az", "Orta", [35, 60, 5, 0, 0], [171, 65], [158, 55], 13, 22, "Maki ve çalılık, dik yamaç", [], "Denizle ayrılmış"),
    (5, "Batı cebi", [-40.5, 30], "Koyu kahve", "#7a4e36", "İri bukleli, siyah", "Uzun, dar", "Orta", "Orta", "Gür", [15, 40, 45, 0, 0], [170, 67], [157, 57], 8, 17, "Çalılık ve yarı çöl, dağlık", [], "Çölle ayrılmış"),
    (6, "Kuzeybatı kıyısı", [-37, 39], "Koyu buğday", "#c49a7a", "Dalgalı, koyu kahve", "Dengeli, geniş çene", "Orta", "Çok", "Gür", [15, 45, 0, 25, 15], [170, 67], [157, 57], 4, 18, "Bozkır ve açık orman, düz ova", [10], ""),
    (7, "Dağların güneyi", [20, 35], "Açık kahve", "#a67452", "Düz, kalın telli, siyah", "Oval", "Orta", "Az", "Seyrek", [65, 35, 0, 0, 0], [170, 67], [157, 57], 5, 22, "Yaprak döken orman, dağ eteği", [8], ""),
    (8, "İç kuşak", [3, 46], "Koyu buğday", "#c89d7e", "Düz, koyu kahve", "Genişçe, belli elmacık", "Geniş, kol ve bacak kısaca", "Az", "Seyrek", [25, 60, 0, 10, 5], [167, 69], [154, 59], -8, 18, "Yüksek bozkır", [7, 9, 10, 11, 12], ""),
    (9, "Uzak kuzey", [12, 57], "Çok açık", "#eccdb8", "Düz, ince telli, açık kahve", "En geniş, geniş elmacık", "Tıknaz, kol ve bacak kısa", "Çok az", "Seyrek", [10, 50, 0, 15, 25], [164, 71], [151, 61], -17, 10, "Tundra ve tayga, dağlık", [8, 10, 11, 12], ""),
    (10, "Batı ormanı", [-26, 47], "Açık", "#e2b99c", "Dalgalı, kestane", "Uzunca, belirgin çene", "Geniş, kol ve bacak kısaca", "Çok", "Gür", [0, 25, 0, 25, 50], [167, 69], [154, 59], -6, 19, "Serin karışık orman, düz", [6, 8, 9, 11], ""),
    (11, "Nehir ağzı", [-9.5, 45.5], "Açık buğday", "#d6ae8e", "Dalgalı, gür, siyah", "Orta uzunlukta, belli elmacık, geniş çene", "Geniş, kol ve bacak kısaca", "Orta", "Orta", [10, 35, 0, 40, 15], [167, 70], [154, 60], -5, 16, "Çok yağışlı serin orman, büyük nehrin ağzı", [8, 9, 10], ""),
    (12, "Doğu bozkırı", [30, 45], "Koyu buğday", "#c89d7e", "Düz, kalın telli, koyu kızıl kahve", "Uzunca, yüksek elmacık, daralan çene", "Geniş, kol ve bacak kısaca", "Az", "Orta", [15, 45, 35, 5, 0], [166, 70], [153, 60], -12, 18, "Yüksek bozkır ve serin orman, sıradağın kuzeyi", [8, 9], ""),
]]
# küçük resmin kestiği yer: baş ve omuz (864 × 1152'de sol üst köşe; 540 × 405)
KESIM = {1: (170, 110), 2: (170, 125), 3: (170, 125), 4: (170, 155), 5: (170, 105), 6: (170, 130), 7: (170, 180), 8: (170, 115), 9: (170, 90), 10: (170, 120), 11: (170, 170), 12: (170, 120)}


def sayilar():
    """Halkın hesaptan gelen sayıları: bin (tarımdan önce, bin kişi, 5'e yuvarlı), sonra (2.000 yıl önce), kış, yaz, varış, merkez, büyük ölçek, açılan orman."""
    J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kaynak_tarim.json"), encoding="utf-8")); y = lambda v: int(5 * round(v / 5))
    return [dict(bin=y(h["once"]), sonra=y(h["sonra"]), kis=h["kis"], yaz=h["yaz"], varis=h["varis"], merkez=h["paket"], buyuk=h["buyuk"], orman=h["orman"]) for h in J["halklar"]]


def resim(kaynak):
    from PIL import Image
    d = os.path.join(_Y.DATA, "halk"); os.makedirs(d, exist_ok=True)
    for n, (x, y) in KESIM.items():
        r = Image.open(os.path.join(kaynak, "gorseller", "halk-cizim-%02d.webp" % n)).convert("RGB"); assert r.size == (864, 1152)
        r.save(os.path.join(d, "%d.webp" % n), quality=80, method=6)
        r.crop((x, y, x + 540, y + 405)).resize((240, 180), Image.LANCZOS).save(os.path.join(d, "%d-k.webp" % n), quality=78, method=6)
    print("%d halk, %.0f KB" % (len(KESIM), sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) / 1024))


for _h in HALK:
    assert sum(_h["goz"]) == 100 and all(_h["n"] in HALK[k - 1]["komsu"] for k in _h["komsu"]) and bool(_h["komsu"]) != bool(_h["ayri"]), _h["n"]

if __name__ == "__main__":
    resim(sys.argv[1])
