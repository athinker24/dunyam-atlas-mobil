"""Bitki örtüsünün yapısı: ağaç, çalı ve otun payına göre yedi görünüm sınıfı (görünüm profili, 4. adım; 9 Aralık).

Biyom adı neyin yetiştiğini söyler (tayga, maki, savan); görünümü belirleyen ise örtünün yapısıdır: kapalı orman mı, seyrek
ağaçlı açıklık mı, çalılık mı, ağaçsız otlak mı, çıplak mı. Sınıflar Ramankutty ve Foley 1999'un potansiyel doğal bitki
örtüsünün yapısal ayrımından (orman, savan, otlak ve bozkır, sık çalılık, açık çalılık, tundra, çöl, kutup çölü):

  1 Kapalı orman        ağaç tacı yeri büyük ölçüde örter                   RF 1-8 (ormanlar)
  2 Açık ağaçlık        dağınık ağaçlar arasında ot ya da çalı (savan, seyrek orman, orman-tundra)   RF 9 (savan)
  3 Çalılık             sık çalı (maki, dikenli çalı)                         RF 11 (sık çalılık)
  4 Otlak               ağaçsız ot örtüsü (bozkır, çayır)                      RF 10 (otlak ve bozkır)
  5 Tundra örtüsü       alçak çalı, ot, yosun, liken                         RF 13 (tundra)
  6 Seyrek bitki        aralıklı çalı ve ot, toprak görünür                   RF 12 (açık çalılık)
  7 Çıplak              çöl, kaya, buz                                       RF 14, 15

Kural biyomdan başlar, biyomun içini iklimle böler. Eşikler gerçek Dünya'da (WorldClim 10', aynı Dünyam kodu) RF'nin
yapısına en çok uyacak biçimde seçildi: `yapi_ayar.py` → `yapi_ayar.json`. Biyom kodları `bitki.py` BIYOM.
"""
import json, os
import numpy as np
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "ortak")); from sade import ton as _ton  # noqa: E401,E402

YAPI = {
    1: ("Kapalı orman", "Ağaç tacı yeri büyük ölçüde örter; orman tabanı gölgede.", "Amazon, Karadeniz ormanları, tayga", (34, 94, 52)),
    2: ("Açık ağaçlık", "Dağınık ağaçlar arasında ot ya da çalı; savan, seyrek orman, orman ile tundra arası geçiş.",
        "Serengeti, Akdeniz meşeliği, Kanada'nın kuzey orman sınırı", (122, 150, 62)),
    3: ("Çalılık", "Sık çalı; ağaç yok ya da çok az, ot çalı altında kalır.", "Akdeniz makisi, Kaliforniya şaparalı", (150, 128, 70)),
    4: ("Otlak", "Ağaçsız ot örtüsü: bozkır, çayır, prerinin açık ufku.", "Kazak bozkırı, Büyük Ovalar, Pampa", (200, 190, 110)),
    5: ("Tundra örtüsü", "Alçak çalı, ot, yosun ve liken; ağaç yok, yaz kısa.", "Yamal, Kuzey Kanada", (140, 160, 150)),
    6: ("Seyrek bitki", "Aralıklı çalı ve ot öbekleri; aralarda toprak görünür.", "Avustralya içi, Büyük Havza, Gobi kenarı", (205, 175, 125)),
    7: ("Çıplak", "Bitki yok denecek kadar az: kum, taş, kaya ya da buz.", "Sahra içi, Antarktika", (232, 222, 200)),
}
YAPI = {k: v[:-1] + (_ton(v[-1]),) for k, v in YAPI.items()}  # 9 Aralık: renk tonu (uretim/ortak/sade.py)
# 9 Aralık, KATMAN_TASARIMI 3. aşama (sahibi görselle: "Yeni paleti al"): Görünüm'ün doğal renk aileleri; aynı ailedeki
# sınıflar yakın tonlarda (ılıman orman taze yeşiller, kuzey ormanı koyu deniz yeşili, çöl kum, bozkır saman)
YAPI_RENK = {1: (34, 92, 56), 2: (104, 132, 56), 3: (150, 136, 78), 4: (180, 192, 92), 5: (150, 154, 142), 6: (206, 186, 136), 7: (236, 220, 182)}
YAPI = {k: v[:-1] + (_ton(YAPI_RENK[k], 0.8, 0.0),) for k, v in YAPI.items()}   # 10 Aralık, sahibi: "Doygunluğu biraz azaltabiliriz"
YAPI_AD = {c: v[0] for c, v in YAPI.items()}

# varsayılan eşikler (yapi_ayar.json yoksa); anlamları yapi_sinifla'da
VARSAYILAN = dict(orman_acik_alfa=0.45, orman_acik_gdd5=600.0, savan_otlak_alfa=0.30, kurak_cali_alfa=0.25,
                  col_seyrek_alfa=0.10, soguk_otlak_alfa=0.35, soguk_seyrek_alfa=0.12)
AYAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yapi_ayar.json")


def esikler():
    if os.path.exists(AYAR):
        return {**VARSAYILAN, **json.load(open(AYAR, encoding="utf-8"))["esik"]}
    return dict(VARSAYILAN)


def yapi_sinifla(kb, alfa, gdd5, E=None):
    """kb: biyom kodu (bitki.py), alfa: nem oranı AET/PE, gdd5: 5 °C üstü derece-gün. Dönüş: yapı kodu (0 deniz)."""
    E = E or esikler()
    y = np.zeros(kb.shape, np.uint8)
    orman = np.isin(kb, (1, 2, 4, 5, 6, 7, 8))
    y[orman] = 1
    # ormanın kuru kenarı ve kuzey sınırı açılır (orman ile savan, orman ile tundra arası)
    y[orman & ((alfa < E["orman_acik_alfa"]) | (gdd5 < E["orman_acik_gdd5"]))] = 2
    y[np.isin(kb, (3, 16))] = 2                                   # tropik kuru orman ve savan, kuru ağaçlık
    y[(kb == 3) & (alfa < E["savan_otlak_alfa"])] = 4             # kuru savan ağaçsız otlağa döner
    y[np.isin(kb, (9, 17))] = 3                                   # maki, serpantin çalılığı
    y[kb == 10] = np.where(alfa[kb == 10] >= E["kurak_cali_alfa"], 3, 6)
    y[kb == 11] = 4                                               # bozkır
    y[kb == 12] = 5                                               # tundra
    sc = kb == 13
    y[sc] = np.where(alfa[sc] >= E["col_seyrek_alfa"], 6, 7)      # sıcak çöl: kenarı seyrek çalı, içi çıplak
    so = kb == 14
    y[so] = np.where(alfa[so] >= E["soguk_otlak_alfa"], 4, np.where(alfa[so] >= E["soguk_seyrek_alfa"], 6, 7))
    y[kb == 15] = 7
    y[kb == 0] = 0
    return y
