"""Repo'nun tek yol tablosu. Bütün üreticiler yollarını buradan alır; klasör adı betiğin içine yazılmaz.

Kullanım (uretim/<katman>/<betik>.py başında):

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
    from yollar import KOK, DATA, GIRDI, U, ekle
    ekle("iklim", "su")            # uretim/iklim ve uretim/su modülleri içe aktarılabilir

Bir klasör taşınırsa yalnız bu dosya değişir (CLAUDE.md, "Dosya hiyerarşisi").
"""
import os
import sys

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # repo kökü
DATA = os.path.join(KOK, "data")          # uygulamanın okuduğu veri (adresler data/... olduğu için yeri sabit)
GIRDI = os.path.join(KOK, "girdi")        # sahibin girdileri: dünya tanımı, arazi, tektonik hikâye
URETIM = os.path.join(KOK, "uretim")      # üreticiler, katman başına bir klasör
GERCEK = os.path.join(KOK, "gercek")      # Gerçek Dünya atlası
UYGULAMA = os.path.join(KOK, "uygulama")  # PWA

KATMANLAR = ("ortak", "iklim", "tektonik", "buzul", "su", "kaya", "bitki", "toprak", "tarim", "hayvan", "gorunum", "maden", "tehlike", "ulasim", "gok", "arazi")


def U(katman, *parca):
    """uretim/<katman>/<parca...> yolu."""
    if katman not in KATMANLAR:
        raise KeyError("bilinmeyen katman: %s" % katman)
    return os.path.join(URETIM, katman, *parca)


def ekle(*katmanlar):
    """Katman klasörlerini modül arama yoluna ekler (verilen sırayla, ilki önce aranır)."""
    for k in reversed(katmanlar):
        p = U(k)
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)
