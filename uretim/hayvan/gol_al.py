"""Dünyam'ın 6 göl hayvanını tür reposundan alır: künye, 17 dönemlik tarih, geçmişteki yer maskeleri, resimler (26 Aralık).

Kaynak: sahibin `athinker24/goc-ve-evrim-simulasyonu` reposu. Göllerin geçmişi orada bu atlasın su hesabıyla çözüldü (`tools/atlas/gol_tarih.py`,
`atlas-gol-tarih.md`). Bugünkü yer burada YOK: onu gol.py atlasın kendi göl ve ırmaklarından her koşuda kurar. Yalnız tür ya da resim değişince:

    python uretim/hayvan/gol_al.py --kaynak ../goc-ve-evrim-simulasyonu --yer <f*_serin.npz klasörü> --kesim <tur_kesim.mjs çıktısı>

Çıktı: `uretim/hayvan/tur/gol.json`, `gol_yerler.npz`, `data/tur/<id>.webp`, `-k.webp`, `-s.webp`. Sonra `tur.py`.
"""
import argparse, json, os, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
from iz import iz  # noqa: E402
from tur import kutle  # noqa: E402
from donem import IKLIM, N  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
YER = {"tuz": (10.5, -20.8), "tatli": (9.6, -18.75), "ada": (32.4, -10.8)}                 # geçmişteki göllerin merkezi (enlem, boylam)
# id: sınıf adı, bugünkü yurdunun kuralı (gol.py), boy ölçüsü (deniz_al.py OLCU gibi; sonda 1: ölçü kütleden tahmin), su: 0 kıyıda, 1 suyun dibinde,
# arası: yüzüyor, su çizgisinin resimdeki yeri (üstten)
T = {"yuzen-flamingo": ("Göl kuşu", "tuz", ("b", 75, 601, 1), .74), "keseli-su-avcisi": ("Keseli", "tatli", ("b", 140, 730, 0), 0),
     "ucamayan-dalgic": ("Göl kuşu", "tatli", ("b", 75, 609, 0), .88), "boynuz-kaplumbaga": ("Göl sürüngeni", "tatli", ("k", 210, 424, 0), 0),
     "dev-semender": ("Semender", "dogu", ("b", 170, 680, 0), 1), "dev-kugu": ("Göl kuşu", "kugu", ("d", 135, 512, 1), 0)}
# besin zinciri tasarım kararı (tür reposu); yıldız: yalnız yavrusu ya da yumurtası. Kara avcılarının listesine de girer
DUSMAN = {"yuzen-flamingo": "dev-asya-civeti*", "keseli-su-avcisi": "15-G pachycrocuta", "ucamayan-dalgic": "keseli-su-avcisi*", "boynuz-kaplumbaga": "dev-asya-civeti* keseli-su-avcisi*",
          "dev-kugu": "chasmaporthetes puma-pardoides ada-timsahi dev-semender* vishnuonyx*"}
NOT = {"dev-semender": "Yetişkinin düşmanı yok. İrisi küçüğünü yer."}
TARIH = {
 "yuzen-flamingo": ({1: "Tropik tuz gölünde yaşıyordu.", 10: "Buzulda göl 15 bin km²'ye çekildi, yuva yaptığı tuz düzlüğü genişledi."}, "Göl yeniden yükseldi: 18 bin km²."),
 "keseli-su-avcisi": ({1: "Tropik tatlı gölde yaşıyordu."}, "Göl hiç kurumadı, evi değişmedi."),
 "ucamayan-dalgic": ({1: "Tropik tatlı gölde yaşıyordu."}, "Göl hiç kurumadığı için uçmadan yaşayabiliyor."),
 "boynuz-kaplumbaga": ({1: "Tropik tatlı gölde yaşıyordu.", 10: "Buzulda en sıcak ay 17 °C'ye indi. Yumurtasını çürüyen saz yığınına gömmeye başladı (tasarım kararı)."}, "Havalar ısındı, yeri değişmedi."),
 "dev-semender": ({1: "Doğudaki ırmakta yaşıyordu, göl henüz yoktu.", 12: "Buzul gölün çukurunu oydu. Irmağın aşağısı buzsuz kaldı.", 17: "Son buzulda göl yine buz altında kaldı, ırmağın buzsuz aşağısına çekildi."}, "Buz çekildi, ırmaktan göle girdi."),
 "dev-kugu": ({1: "Yazı kuzeyin beş büyük gölünde, kışı adadaki gölde geçiriyordu.", 5: "Buzulda kuzeyde üç gölü kaldı.", 7: "Buzulda kuzeyde tek gölü kaldı.", 9: "Buzulda göçü bıraktı, yıl boyu adadaki gölde yaşadı (tasarım kararı)."}, "Buzun oyduğu göller açıldı, yazın hepsine dağılıyor.")}


def main():
    p = argparse.ArgumentParser()
    for x in ("kaynak", "yer", "kesim"):
        p.add_argument("--" + x, required=True)
    a = p.parse_args(); K = lambda *x: os.path.join(a.kaynak, *x)
    Z = np.load(os.path.join(BURASI, "tur", "yerler.npz")); sh = tuple(int(x) for x in Z["sh"]); k = Z["kesit"]
    lat = k[3] - (np.arange(sh[0]) + .5) * (k[3] - k[1]) / sh[0]; lon = k[0] + (np.arange(sh[1]) + .5) * (k[2] - k[0]) / sh[1]
    G = [np.load(os.path.join(a.yer, "f%d_serin.npz" % min(IKLIM[f], 11))) for f in range(1, N + 1)]
    z = np.load(os.path.join(a.yer, "f12_ilik.npz")); yazlik = [[g["y"], g["x"]] for g in json.loads(str(z["L"])) if 0 < g["donuk"] <= 7]   # bugün kuğunun yavru büyütebildiği göller
    md = open(K("atlas-gorsel-16-gol.md"), encoding="utf-8").read(); L, YR = [], []
    kunye = {s.split("|")[0]: s.rstrip("\n").split("|")[1:] for s in open(K("data", "gol-kunye.txt"), encoding="utf-8") if s[0] != "#" and s.strip()}
    for i, (cins, kural, (tur, cm, px, tah), su) in T.items():
        ad, kun, tarif = re.search(r"## (.+)\n\n`%s` · (.+)\n\n(.+)\n" % re.escape(i), md).groups(); beden, yurt = kun.split(" · ")
        m, al = np.zeros((N,) + sh, bool), []
        for f, z in enumerate(G):
            ii = np.abs(z["lat"][:, None] - lat).argmin(0); jj = np.abs(z["lon"][:, None] - lon).argmin(0); t = 0
            for n, g in enumerate(json.loads(str(z["L"])), 1):
                y, x = YER.get("ada" if kural == "kugu" else kural, (99, 0)); yaz = kural == "kugu" and 0 < g["donuk"] <= 7 and g["yaz"] >= 8
                if yaz or (abs(g["y"] - y) < 1 and abs(g["x"] - x) < 1):
                    m[f] |= (z["no"] == n)[ii][:, jj]; t += g["alan"] / 1e3
            al.append(round(t, 1))
        YR.append(np.packbits(m)); u = kunye[i]; kg, kisa = kutle(dict(beden=beden, kutle=None)); kisa = "%d kg" % (kg + .5) if kg > 10 else kisa
        P = np.array(Image.open(os.path.join(a.kesim, i + ".png")).convert("RGBA"))[..., 3].astype(float) / 255   # deniz_al.py ile aynı temizlik
        l, _ = ndimage.label(ndimage.binary_dilation(P > .35, iterations=2)); g = l == np.argmax(np.bincount(l.ravel())[1:]) + 1
        d, _ = ndimage.label(~(g & (P > .35))); n = np.bincount(d.ravel()); P = np.clip((P - .25) / .45, 0, 1) * g; P[(d > 0) & (n[d] < 260)] = 1
        R = Image.open(K("gorseller", i + ".webp")).convert("RGB").resize((800, 600), Image.LANCZOS); cikti = lambda son: os.path.join(_Y.DATA, "tur", i + son)
        R.save(cikti(".webp"), quality=74, method=4); R.resize((240, 180), Image.LANCZOS).save(cikti("-k.webp"), quality=70, method=4)
        R = R.convert("RGBA"); R.putalpha(Image.fromarray((P * 255).astype(np.uint8))); R = R.crop(Image.fromarray(P > .4).getbbox()); W, B = R.size; q = 520 / max(W, B)
        R.resize((round(W * q), round(B * q)), Image.LANCZOS).save(cikti("-s.webp"), quality=80, method=4)
        L.append(dict(id=i, ad=ad, sinif="gol", cins=cins, kural=kural, beden=beden, yurt=yurt, gocmen=int(kural == "kugu"), tarif=tarif, karalar=[], sondu=None, ata=None, ataAd=None, ayrildi=None,
                      tarih=[[f, s] for f, s in sorted(TARIH[i][0].items())], bugun=TARIH[i][1], kg=round(kg, 2), kisa=kisa, alanlar=al, boy=[tur, cm, round(W * cm / px, 1), round(B * cm / px, 1), tah],
                      su=su, kunye=u[:3] + [u[3], int(u[4]), int(u[5])] + u[6:9] + [int(u[9]), int(u[10])], besin=u[11], dusman=[[x.rstrip("*"), int("*" in x)] for x in DUSMAN.get(i, "").split()], dusNot=NOT.get(i)))
        print("%-20s %s" % (i, al))
    json.dump(dict(ne="Dünyam'ın göl hayvanları (gol_al.py); kaynak goc-ve-evrim-simulasyonu", iz=iz(), yazlik=yazlik, turler=L), open(os.path.join(BURASI, "tur", "gol.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    np.savez_compressed(os.path.join(BURASI, "tur", "gol_yerler.npz"), kimlik=np.array(list(T)), yer=np.array(YR))


if __name__ == "__main__":
    main()
