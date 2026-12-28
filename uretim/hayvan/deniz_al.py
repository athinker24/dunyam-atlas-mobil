"""Dünyam'ın 23 deniz hayvanını tür reposundan alır: künye, 17 dönemlik tarih, yer maskeleri, resimler (26 Aralık).

Kaynak: sahibin `athinker24/goc-ve-evrim-simulasyonu` reposu. Yerler orada bu atlasın deniz sıcaklığı, derinliği ve kıyısından hesaplandı
(`tools/atlas/deniz_faz.py`, `deniz_yeni.py`; dönemler `atlas-deniz-faz-01..12.md` ve `atlas-deniz-ek-tarih.md`). Burada yer hesabı YOK,
yalnız paketleme var. Yalnız tür ya da resim değişince koşulur:

    python uretim/hayvan/deniz_al.py --kaynak ../goc-ve-evrim-simulasyonu --yer <deniz_f*.npz klasörü> --kesim <tur_kesim.mjs çıktısı>

Çıktı: `uretim/hayvan/tur/deniz.json`, `uretim/hayvan/tur/deniz_yerler.npz`, `data/tur/<id>.webp`, `-k.webp`, `-s.webp`. Sonra `tur.py`.
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak"))
import yollar as _Y  # noqa: E402
from iz import iz  # noqa: E402
from tur import kutle  # noqa: E402
from donem import N  # noqa: E402

BURASI = os.path.dirname(os.path.abspath(__file__))
SH, H = (1038, 1325), .08                     # deniz ızgarası: 0,08 derece, sol üst hücre 74K 52B
LAT = 74 - H * np.arange(SH[0]); LON = np.tile(-52 + H * np.arange(SH[1]), (SH[0], 1))
A = np.tile(((H * 111.19) ** 2 * np.cos(np.radians(LAT)) / 1e3)[:, None], (1, SH[1]))      # bin km²
IC = {"kiyi-ayisi": "kolponomos"}             # hesabın eski adı
GOCMEN = {"bati-balinasi": 7, "dogu-balinasi": 7, "aci-su-balinasi": 5}                    # kışı başka yerde geçiren; ayrı tür olduğu dönem
DAR = {"kiyi-ayisi": 20, "desmostylus": 30, "deniz-inegi": 20, "deniz-tembeli": 35}        # dibe bağlı: bu derinlikten (m) sığ hücrede dar kıyı payı
BALIK = [("B-hamsi", "hamsi ve sardalya"), ("B-ringa", "ringa ve morina"), ("B-orkinos", "orkinos"), ("B-gocer", "ırmağa giren balıklar")]
CINS = {**dict.fromkeys('avci-mors kiyi-ayisi desmostylus uzun-boyunlu-fok deniz-tembeli deniz-inegi bati-balinasi dogu-balinasi aci-su-balinasi mors-disli-yunus uzun-burunlu-yunus disli-avci-balina'.split(), 'Deniz memelisi'),
 'dev-mersin': 'Balık', 'dev-kopekbaligi': 'Balık', 'kiyi-ahtapotu': 'Ahtapot', 'dev-ahtapot': 'Ahtapot', 'yelkenli-ahtapot': 'Ahtapot', 'duz-kabuklu': 'Kabuklu kafadan bacaklı', 'sarmal-kabuklu': 'Kabuklu kafadan bacaklı',
 'dev-kaplumbaga': 'Deniz sürüngeni', 'kutuk-zambagi': 'Denizyıldızı akrabası', 'suzgecli-zirhli': 'Eklem bacaklı', 'deniz-akrebi': 'Eklem bacaklı'}
# besin zinciri tasarım kararı (tür reposu); yıldız: yalnız yavrusu
AV = {'avci-mors': 'kiyi-ayisi desmostylus* bati-balinasi* kiyi-ahtapotu', 'dev-mersin': 'deniz-akrebi*', 'deniz-akrebi': 'dev-mersin*', 'uzun-burunlu-yunus': 'kiyi-ahtapotu',
 'disli-avci-balina': 'uzun-burunlu-yunus bati-balinasi dogu-balinasi aci-su-balinasi dev-kaplumbaga dev-ahtapot suzgecli-zirhli duz-kabuklu',
 'dev-kopekbaligi': 'uzun-burunlu-yunus mors-disli-yunus deniz-inegi dev-kaplumbaga bati-balinasi dogu-balinasi aci-su-balinasi uzun-boyunlu-fok deniz-tembeli sarmal-kabuklu',
 'dev-ahtapot': 'duz-kabuklu suzgecli-zirhli', 'dev-kaplumbaga': 'sarmal-kabuklu yelkenli-ahtapot'}
NOT = {'avci-mors': 'Yetişkinin düşmanı yok.', 'disli-avci-balina': 'Yetişkinin düşmanı yok.', 'dev-kopekbaligi': 'Yetişkinin düşmanı yok. Yavrusunu iri köpekbalıkları yer.', 'yelkenli-ahtapot': 'Listede olmayan avcısı: orkinos.',
 'kutuk-zambagi': 'Avcısı yazılmadı. Tutunduğu kütüğü odun delen kurtlar çürütür.'}
OLCU = {'avci-mors': ('b', 325, 680, 1), 'kiyi-ayisi': ('b', 160, 640, 1), 'desmostylus': ('b', 270, 630, 1), 'uzun-boyunlu-fok': ('b', 200, 700, 1), 'deniz-tembeli': ('b', 250, 648, 1), 'deniz-inegi': ('b', 325, 642, 0), 'bati-balinasi': ('b', 700, 642, 0),
 'dogu-balinasi': ('b', 800, 688, 0), 'aci-su-balinasi': ('b', 650, 656, 0), 'mors-disli-yunus': ('b', 350, 666, 0), 'uzun-burunlu-yunus': ('b', 275, 684, 0), 'dev-mersin': ('b', 500, 679, 0), 'disli-avci-balina': ('b', 1450, 669, 0), 'dev-kopekbaligi': ('b', 1300, 688, 0),
 'kiyi-ahtapotu': ('c', 120, 646, 1), 'dev-ahtapot': ('c', 700, 663, 0), 'yelkenli-ahtapot': ('k', 30, 350, 0), 'duz-kabuklu': ('k', 250, 465, 0), 'sarmal-kabuklu': ('k', 100, 375, 0), 'dev-kaplumbaga': ('b', 350, 641, 0), 'kutuk-zambagi': ('s', 600, 400, 0), 'suzgecli-zirhli': ('b', 200, 673, 0), 'deniz-akrebi': ('b', 150, 676, 1)}
# dönem belgelerindeki olaylar
TARIH = {
'avci-mors': {1: 'Soğuk kuzey kıyılarında yaşıyordu.', 6: 'Kuzey soğudu; batı ile doğu toplulukları kuzeyden buluşuyor.', 9: 'Ilık dönemlerdeki yeri 1,2 milyon km²\'ye genişledi.', 11: 'En alçak denizde kıyı şeridi daraldı, soyu bölünmedi.'},
'kiyi-ayisi': {1: 'Kuzeybatının kayalık kıyısında yaşıyordu.', 5: 'İlk derin buzulda doğudaki küçük topluluğu söndü.', 8: 'Kapana kısıldı: güneyi çok sıcak, iç denizin yolu kara.', 11: '40 metreye dalmayı öğrendi (tasarım kararı). Bu olmasa buzulda 700 hayvana inecekti.'},
'desmostylus': {1: 'Kuzeybatının sığ kıyısında yaşıyordu.', 4: 'Deniz yükselince sığlıkları inceldi, alçalınca genişledi.', 5: 'Buzulda deniz çekildi, sığ kıyısı üçte birine indi.', 11: 'En dar yeri: buzulda kabaca 6 bin hayvan kaldı.'},
'uzun-boyunlu-fok': {1: 'Güneybatının besinli kıyısında yaşıyordu.', 5: 'Buzulda sığ deniz daraldı, yeri yarıya indi.'},
'deniz-tembeli': {1: 'Güneybatının deniz çayırlarında yaşıyordu.', 2: 'Deniz ineği kıyısına yerleşti: o yaprağı otladı, tembel hayvan köke döndü.', 3: 'Kemikleri ağırlaştı, 35 metreye inmeye başladı.', 5: 'Buzulda yeri üçte birine indi.', 11: 'En dar yeri: 15 bin km², kabaca 13 bin hayvan.'},
'deniz-inegi': {1: 'Doğu ve güney kıyılarından güneybatıya ulaştı.', 4: 'Köprü Kıstağı su üstüne çıktı; iç denize yalnız güney ağzından girebiliyor.', 5: 'Buzulda sığ kıyısı dörtte birine indi. İç denizdekiler acı suya dayandı.'},
'bati-balinasi': {1: 'Üç balinanın ortak atası batı kıyısındaydı.', 2: 'Atası kışın ılık suya göçmeye başladı, kıstaktan iç denize girdi.', 6: 'Batıdakiler ile doğudakiler buluşamaz oldu.', 7: 'Ayrı tür oldu (3,45 milyon yıl önce). Kabukluyla beslenmeyi sürdürdü.'},
'dogu-balinasi': {2: 'Atası kışın ılık suya göçmeye başladı.', 6: 'Batıdakiler ile doğudakiler buluşamaz oldu.', 7: 'Ayrı tür oldu (3,45 milyon yıl önce). Ringa sürüsü avlamaya uzmanlaştı.', 9: 'En azaldığı dönem: buzulda kabaca 330 ile 960 hayvan.'},
'aci-su-balinasi': {2: 'Atası kıstaktan geçip iç denize yerleşti.', 4: 'Kıstak kapandı, iç denizdekiler içeride kaldı. Yüzde 15 küçüldüler.', 5: 'İç deniz okyanustan kopup acı suya döndü. Buna dayandı ve ayrı tür oldu (4,1 milyon yıl önce).', 10: 'İç deniz tam tatlı su oldu, ona da dayandı (tasarım kararı).'},
'mors-disli-yunus': {1: 'Ilık güney kıyılarında yaşıyordu.', 4: 'Güney ağzı serinledi, iç denize yerleşti.', 5: 'Buzulda iç deniz tatlılaşınca oradan silindi, deniz açılınca geri döndü.', 11: 'En alçak denizde kumlukları küçüldü.'},
'uzun-burunlu-yunus': {1: 'İç denizden çıktı, kıstak üzerinden bütün kıyılara yayıldı.', 5: 'İç denizdekiler acı suya dayandı.', 10: 'İç denizdekiler alt tür oldu: küçüldü, bulanık suda yankıyla avlanıyor.'},
'dev-mersin': {1: 'İç denizin kuzeyinde ve ırmaklarında yaşıyordu.', 5: 'İç deniz acı suya döndü. Tatlı suya zaten alışıktı.', 10: 'İç deniz tam tatlı su oldu, yerini korudu.'},
'disli-avci-balina': {1: 'Bütün derin okyanusta yaşıyordu.', 2: 'Orkinos ve kalamara döndü; balina ile yunus yan av oldu.', 5: 'Buzulda iç denizden silindi, deniz açılınca geri döndü.'},
'dev-kopekbaligi': {1: 'Ilık okyanusta ve kıyıda yaşıyordu.', 5: 'Buzulda yavru büyüttüğü ılık sığ kıyının yüzde 87\'si kayboldu.', 6: 'Dörtte bir hafifledi (tasarım kararı). Küçük gövdeye daha az av yetiyor.'},
'kiyi-ahtapotu': {1: 'Batı kıyısında yaşıyordu.', 5: 'Buzulda kıyı şeridi daraldı. Karada kalmayı öğrendi, havuzdan havuza yürüyor.', 9: 'En dar yeri: buzulda 48 bin km².'},
'dev-ahtapot': {1: 'Batının derin yamaçlarında yaşıyordu.', 5: 'Soğuma ona yaradı, yeri genişledi.'},
'yelkenli-ahtapot': {1: 'Ilık okyanusta ve iç denizde sürükleniyordu.', 5: 'İç deniz tatlılaşınca oradan silindi; her açılışta güney ağzından yeniden giriyor.'},
'duz-kabuklu': {1: 'Batı kıyısında yaşıyordu.', 10: 'Buzulda yeri 105 bin km²\'ye indi. Kabuğu 3 metreden 2,5 metreye kısaldı.'},
'sarmal-kabuklu': {1: 'Ilık kıyıları ve iç denizi dolduruyordu.', 4: 'Kıstak kapandı, batı koyundakiler öbürlerinden koptu.', 5: 'Kopan topluluk söndü. Deniz çekildi, yeri üçte birine indi.'},
'dev-kaplumbaga': {1: 'Bütün ılık denizlerde ve iç denizde yaşıyordu.', 5: 'İç deniz tatlılaşınca oradan silindi, deniz açılınca geri döndü.', 11: 'Derin buzulda ılık su güneye çekildi, yeri yarıya indi.'},
'kutuk-zambagi': {1: 'Kuzey dışındaki kıyıların açığında sürükleniyordu.', 5: 'İç denizdeki topluluğu tatlı suda söndü. Soğuyan güneyde yeri genişledi.', 9: 'Güney kıyısına kalıcı yerleşti, bugünkü yeri iki katına çıktı.'},
'suzgecli-zirhli': {1: 'Soğuk kuzey denizlerinde yaşıyordu.', 10: 'Buzullardan yararlandı, yeri genişledi.'},
'deniz-akrebi': {1: 'İç denizin kuzeyindeki ırmak ağızlarında yaşıyordu.', 4: 'Deniz alçalınca yeri 11 bin km²\'ye indi.', 5: 'İç deniz tatlılaştı. Bütün yaşamını tatlı suda geçirebiliyor.'}}


def main():
    p = argparse.ArgumentParser()
    for x in ("kaynak", "yer", "kesim"):
        p.add_argument("--" + x, required=True)
    a = p.parse_args(); K = lambda *x: os.path.join(a.kaynak, *x)
    Z = [np.load(os.path.join(a.yer, "deniz_f%d.npz" % f)) for f in range(1, 13)]; Z57 = np.load(os.path.join(a.yer, "deniz_f5.7.npz")); son = Z[11]

    # 13-16. dönemlerin buzulu 12. dönemle aynı yeri veriyor (atlas-deniz-gol-13.md, -14.md); 17. dönemin sığ son buzulu ayrı koşu (sig17/)
    Z17 = np.load(os.path.join(a.yer, "sig17", "deniz_f17.npz")); kaynak = lambda f: Z17 if f == 17 else Z[min(f, 12) - 1]

    def yer(i, f):
        """f 1-17: dönemin soğuk ucu; 18: bugün (12. dönemin ılık ucu)"""
        u = "ilik" if f > N else "serin"; z = kaynak(f); q = os.path.join(a.yer, "deniz_yeni_%s.npz" % i)
        if os.path.exists(q):
            return np.load(os.path.join(a.yer, "sig17", "deniz_yeni_%s_17.npz" % i))["serin17"] if f == 17 else np.load(q)["%s%d" % (u, min(f, 12))]
        if i == "aci-su-balinasi":
            return z[u + "|ic-balina"] if f >= 6 else Z57["serin|suzgecli-balina"] & Z57["ici"] if f == 5 else z["serin|suzgecli-balina"]
        if i in GOCMEN:                      # iki kıyı balinası ayrılana kadar (Faz 7) ortak atanın yeri
            m = z[u + "|suzgecli-balina"]; return m if f < 7 else m & ~z["ici"] & ((LON < 0) if i == "bati-balinasi" else (LON > 0))
        return z["%s|%s" % (u, IC.get(i, i))]

    def alan(i, f, m):
        if i not in DAR:
            return float(A[m].sum())
        d = kaynak(f)["ilik_d" if f > N else "serin_d"]; l, pay = (40, .2) if i == "kiyi-ayisi" and f >= 11 else (DAR[i], .1)
        return float((A * np.where(d > l, pay, 1))[m].sum())

    ek = {}
    for s in open(K("atlas-deniz-ek-tarih.md"), encoding="utf-8"):                          # sonradan eklenen dokuzun onaylı alanları
        c = [x.strip() for x in s.strip().strip("|").split("|")]
        if len(c) == 13 and "/" in c[1]:
            s = [int(x.split("/")[1].replace(".", "")) for x in c[1:]]; ek[c[0]] = s + s[-1:] * 4 + [None, int(c[12].split("/")[0].replace(".", ""))]      # 17. dönem aşağıda
    kunye = {s.split("|")[0]: s.rstrip("\n").split("|")[1:] for s in open(K("data", "deniz-kunye.txt"), encoding="utf-8") if s[0] != "#" and s.strip()}
    av = {k: [[x.rstrip("*"), int("*" in x)] for x in v.split()] for k, v in AV.items()}; dusman = {}
    for c, l in av.items():
        for q, y in l:
            dusman.setdefault(q, []).append([c, y])
    L, YER = [], []
    for t in [t for g in ("14-deniz", "15-deniz-ek") for t in json.load(open(K("data", "gorsel", g + ".json"), encoding="utf-8"))["turler"]]:
        i = t["id"]; M = [yer(i, f) for f in range(1, N + 2)]; YER.append(np.packbits(np.array(M)))
        k = t["kunye"].split(" · "); w = A * M[N]; kis, yaz = (float((son[x] * w).sum() / w.sum()) for x in ("ilik_k", "ilik_s"))
        if i in GOCMEN:                      # kışın suyu kışladığı yerden
            q = son["ilik|ic-kis"] if i == "aci-su-balinasi" else son["ilik|suzgecli-kis"] & ~son["ici"] & ((LON < 0) if i == "bati-balinasi" else (LON > 0))
            kis = float((son["ilik_k"] * A)[q].sum() / A[q].sum())
        if i == "kutuk-zambagi":
            kg, kisa = .5, "sapı 6 m"                                                       # kütlesi yazılmadı; sıralama için küçük
        else:
            kg, kisa = kutle(dict(beden=k[0], kutle=None)); kisa = "%d ton" % (kg / 1000 + .5) if kg >= 1e4 else kisa
        u = kunye[i]; tur, cm, px, yerde = OLCU[i]
        # boy ekranının resmi: tur_kesim.py ile aynı temizlik
        P = np.array(Image.open(os.path.join(a.kesim, i + ".png")).convert("RGBA"))[..., 3].astype(float) / 255
        l, _ = ndimage.label(ndimage.binary_dilation(P > .35, iterations=2)); g = l == np.argmax(np.bincount(l.ravel())[1:]) + 1
        d, _ = ndimage.label(~(g & (P > .35))); n = np.bincount(d.ravel()); P = np.clip((P - .25) / .45, 0, 1) * g
        if i not in ("kutuk-zambagi", "suzgecli-zirhli"):                                   # sap ve tarak araları gerçek boşluk
            P[(d > 0) & (n[d] < 260)] = 1
        R = Image.open(K("gorseller", i + ".webp")).convert("RGB"); R = R if R.size == (800, 600) else R.resize((800, 600), Image.LANCZOS)
        cikti = lambda son: os.path.join(_Y.DATA, "tur", i + son)
        R.save(cikti(".webp"), quality=74, method=4); R.resize((240, 180), Image.LANCZOS).save(cikti("-k.webp"), quality=70, method=4)
        R = R.convert("RGBA"); R.putalpha(Image.fromarray((P * 255).astype(np.uint8))); R = R.crop(Image.fromarray(P > .4).getbbox()); W, B = R.size; q = 520 / max(W, B)
        R.resize((round(W * q), round(B * q)), Image.LANCZOS).save(cikti("-s.webp"), quality=80, method=4)
        L.append(dict(id=i, ad=t["ad"], sinif="deniz", cins=CINS[i], beden=k[0], yurt=k[1], kis_yaz=[round(kis), round(yaz)], gocmen=int(i in GOCMEN), tarif=t["tr"].replace("İki milyon yıl kadar önce", "3,7 milyon yıl kadar önce"), karalar=[],
                      sondu=None, ata=None, ataAd="küçük süzgeçli balina" if i in GOCMEN else None, ayrildi=GOCMEN.get(i), tarih=[[f, s] for f, s in sorted(TARIH[i].items())],
                      kg=round(kg, 2), kisa=kisa, alanlar=[round(alan(i, f, m), 1) if e is None else e for f, (m, e) in enumerate(zip(M, ek.get(t["ad"], [None] * len(M))), 1)],
                      boy=[tur, cm, round(W * cm / px, 1), round(B * cm / px, 1), 0], yerde=yerde, kunye=u[:3] + [u[3], int(u[4]), int(u[5])] + u[6:9] + [int(u[9]), int(u[10])],
                      besin=u[11], av=av.get(i, []), dusman=dusman.get(i, []), dusNot=NOT.get(i)))
        print("%-20s kış %3d yaz %3d bugün %6d son buzul %6d" % (i, *L[-1]["kis_yaz"], L[-1]["alanlar"][N], L[-1]["alanlar"][N - 1]))
    json.dump(dict(ne="Dünyam'ın deniz hayvanları (deniz_al.py); kaynak goc-ve-evrim-simulasyonu", iz=iz(), balik=[x for _, x in BALIK], turler=L),
              open(os.path.join(BURASI, "tur", "deniz.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    np.savez_compressed(os.path.join(BURASI, "tur", "deniz_yerler.npz"), kimlik=np.array([t["id"] for t in L]), sh=np.array(SH), yer=np.array(YER),
                        kesit=np.array([-52 - H / 2, 74 - H * (SH[0] - .5), -52 + H * (SH[1] - .5), 74 + H / 2]),
                        kara=np.packbits(np.array([~kaynak(f)["serin_deniz"] for f in range(1, N + 1)] + [~son["ilik_deniz"]])), balik=np.packbits(np.array([son["ilik|" + b] for b, _ in BALIK])))


if __name__ == "__main__":
    main()
