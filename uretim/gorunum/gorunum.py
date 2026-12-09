"""Görünüm türleri (9 Aralık; görünüm profilinin 4. adımı, sahibi: "Devam"). Çerçeve belge/arastirma/GORUNUM.md.

Sahibi (6 Aralık): "Yer şekillerine, kayalık oranına, iklime, bitki örtüsüne vesaire göre bir profil çıkartalım. Çünkü
mesela iki aynı iklimde yer tamamen farklı gözükebilir." Tür sayısı ~60 (sahibinin kararı), insan izi yok.

Yöntem: World Terrestrial Ecosystems 2020 (iklim × yer şekli × örtü) ve İngiltere'nin peyzaj karakter türleri gibi bir
bileşim. Her piksel için önce ÖZEL görünümler öncelik sırasıyla denenir (buz, volkan, buzul oyması, fiyort, delta, sulak
alan, kum denizi, tuzla, karst, bazalt yaylası, granit kaya tepeleri, mesa, kanyon, lös, moren, nehir ovası, yüksek
yayla...), tutmazsa GENEL tür: yer şekli (ova, tepe, masa, dağ; uretim/gorunum/yersekli.py) × örtü yapısı ve biyom
(uretim/bitki/yapi.py) × iklim. Eşikler bileşen katmanlarınkidir; bu dosyanın kendi eşikleri az ve aşağıda yazılı.
Bileşenlerin her biri gerçek Dünya'da ayarlı (yer şekli, kayalık, bitki yapısı, yüzey çökeli, toprak); bileşimin kendisi
gözle sınanır (araştırma belgesindeki plan).

Girdiler (hepsi bitki ince ızgarasına en yakın pikselle): uretim/bitki/_bitki_ince.npz (biyom, iklim, ince yükseklik,
göl), data/bitki_veri.png (örtü yapısı), data/kaya_veri.png ve kaya.json (ana kaya, yüzey çökel türü), uretim/gorunum/
yersekli_veri.png (yer şekli), toprak_kalinlik_veri.png (kayalık), data/hayvan_veri.png (sulak alan), data/su.json
(nehir, delta), uretim/buzul/_izler.npz (son buzul çağı buzu, sirk, buzul dili), data/tektonik.json (volkan kuşağı).

    python uretim/gorunum/gorunum.py       # ~1 dk; bitki, kaya, toprak kalınlığı, hayvan ve yer şeklinden sonra

Çıktı: data/gorunum.png (paletli, indeks = tür), data/gorunum_veri.png (R = tür), data/gorunum.json (türler: ad, tarif,
Dünya'da örnek, renk, pay).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ortak")); import yollar as _Y  # noqa: E402
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = _Y.KOK
_Y.ekle("ortak", "toprak", "su", "iklim")

# (anahtar, ad, tarif, Dünya'da örnek, renk). Sıra kod sırasıdır (1'den). Renk aileleri: orman yeşil, açık ağaçlık zeytin,
# otlak sarı, çöl kum, soğuk gri-mavi, özel görünümler kendi tonlarında.
TURLER = [
    # --- özel görünümler ---
    ("buz", "Buz örtüsü", "Kalıcı buz ve kar; yalnız en yüksek doruklar buzun üstüne çıkar.", "Grönland'ın içi, Antarktika", (236, 242, 248)),
    ("volkan", "Volkan dağları", "Koni biçimli volkanlar, lav akıntıları ve kül örtüsü; yamaçlarda verimli kara toprak.", "Kamçatka, Orta And volkanları, Java", (150, 70, 60)),
    ("buzul_dag", "Buzul oyması yüksek dağlar", "Sivri doruklar, sirkler, U biçimli vadiler ve dağ gölleri; buzullar hâlâ yüksekte.", "Alpler, Patagonya Andları", (120, 136, 160)),
    ("fiyort", "Fiyortlu kıyı dağları", "Buzulun oyduğu vadilere deniz dolmuş; dik kaya duvarları denizden yükselir.", "Norveç kıyısı, Güney Şili", (84, 110, 140)),
    ("kalkan_gol", "Göllü kazınmış kalkan", "Kıta buzunun kazıdığı alçak kaya tümsekleri arasında sayısız göl, ince toprak, iğne yapraklı orman.", "Kanada Kalkanı, Finlandiya", (96, 140, 130)),
    ("moren", "Moren ve buzul ovası", "Buzun bıraktığı tepecikler, dolambaçlı sırtlar (esker), çakıllı düzlükler ve göller.", "Kuzey Almanya ve Polonya ovası, Wisconsin", (150, 168, 150)),
    ("delta", "Delta", "Nehrin denize döküldüğü yerde kollara ayrılan, bataklıklı, çok düz alüvyon ovası.", "Nil, Mekong, Ganj deltaları", (90, 150, 170)),
    ("turbalik", "Turbalık ve bataklık ovası", "Soğuk ve ıslak düzlükte göller, turba yatakları ve seyrek ağaçlı bataklık.", "Batı Sibirya ovası, Hudson Körfezi ovası", (104, 120, 100)),
    ("bataklik", "Taşkın bataklığı", "Mevsimlik taşkınla su altında kalan sazlık ve ağaçlık düzlük.", "Pantanal, Sudd, Okavango", (70, 140, 120)),
    ("nehir_col", "Çölde nehir vadisi", "Çölün ortasından geçen nehrin iki yakasında dar, yemyeşil alüvyon şeridi.", "Nil vadisi, Dicle-Fırat", (120, 170, 90)),
    ("nehir_ova", "Geniş nehir ovası", "Menderesli büyük nehrin taşkın ovası; eski kollar, kum setleri, verimli alüvyon.", "Po ovası, Ganj ovası, Mississippi", (150, 190, 110)),
    ("erg", "Kum denizi", "Dalga dalga kumullar; bitki yok denecek kadar az.", "Rub al Hali, Büyük Doğu Ergi", (240, 210, 140)),
    ("tuzla", "Tuzla", "Kapalı havzanın dibinde bembeyaz tuz kabuğu; yağmurda sığ göl olur.", "Tuz Gölü, Bonneville, Uyuni", (248, 248, 240)),
    ("los", "Lös tepeleri", "Rüzgârın taşıdığı sarı toz örtüsü; derin yarıntılar ve basamak basamak yamaçlar.", "Çin Lös Platosu, Nebraska Kum ve Lös Tepeleri", (214, 186, 130)),
    ("karst_dag", "Karstik dağlar", "Kireçtaşı dağları: çıplak gri kaya, obruklar, mağaralar, yer altına kaçan sular.", "Dinar Alpleri, Toroslar", (176, 176, 160)),
    ("karst_plato", "Karst platosu", "Taşlı kireçtaşı düzlüğü; obruklar, kuru vadiler, kaynaklar ve mağaralar.", "Kras, Yucatán, Nullarbor", (196, 196, 172)),
    ("bazalt", "Basamaklı bazalt yaylası", "Üst üste lav akıntılarının yaptığı geniş, düz yayla; kenarlarında basamaklı yarlar.", "Dekkan, Columbia Platosu, Etiyopya yaylası", (110, 96, 110)),
    ("granit", "Kaya tepeli granit düzlüğü", "Geniş düzlükten tek tek yükselen yuvarlak granit tepeler ve kaya kümeleri.", "Zimbabve, Namibya, Mojave", (200, 160, 130)),
    ("mesa", "Mesa ve büte", "Kurak, yatay katmanlı kumtaşı ve şeyl; düz tepeli masa dağları ve dik yarlar.", "Colorado Platosu, Monument Valley", (200, 120, 80)),
    ("kanyon", "Kanyonlu plato", "Platoyu derin ve dar vadilerle yaran nehirler; katmanlı kaya duvarları.", "Büyük Kanyon, Fish River Kanyonu", (180, 90, 60)),
    ("serpantin", "Serpantin tepeleri", "Ofiyolit kayasının cılız, seyrek bitkili, yeşilimsi kahve yamaçları.", "Klamath Dağları, Troodos", (130, 140, 100)),
    ("yayla_col", "Soğuk yüksek çöl", "1.800 m üstünde kurak, rüzgârlı yayla; seyrek ot, tuz gölleri, çıplak taş.", "Batı Tibet, Altiplano", (190, 175, 150)),
    ("yayla_bozkir", "Yüksek bozkır yaylası", "Yüksekte geniş, ağaçsız otlak düzlüğü; serin yaz, sert kış.", "Moğolistan yaylası, Orta Anadolu", (200, 190, 130)),
    ("yayla_cayir", "Yüksek çayır yaylası", "Yağışlı yüksek yayla; yeşil çayırlar, derin vadiler, dağınık orman.", "Etiyopya yaylası, Lesotho", (150, 180, 110)),
    # --- geçiş türleri (çevreye göre; 9 Aralık, sahibi: "Mesela yanında çöl olan bozkır başka, orman olan başka profillenebilir") ---
    ("orman_bozkir", "Orman bozkırı", "Otlak içinde ağaç adaları ve koruluklar; ormanın bozkıra geçtiği kuşak.", "Ukrayna ve Güney Rusya orman bozkırı, Kanada çayır parkı", (160, 175, 95)),
    ("col_bozkir", "Çöl kenarı bozkırı", "Seyrek tutam otlar ve bodur çalı; bozkırın çöle geçtiği kuru kuşak.", "Kazakistan'ın güneyi, Gobi'nin kuzey kenarı", (222, 196, 140)),
    ("orman_tundra", "Orman tundrası", "Tundra içinde seyrek, bodur ağaç kümeleri; ağaç sınırının geçiş kuşağı.", "Kuzey Kanada ağaç sınırı, Kola Yarımadası", (125, 150, 130)),
    ("orman_savan", "Orman ve savan mozaiği", "Savan içinde nehir boyu galeri ormanları ve orman adaları.", "Gine savanı, Kongo Havzası'nın kenarı", (110, 160, 75)),
    # --- dağlar ---
    ("dag_alp", "Kayalık yüksek dağlar", "Ağaç sınırının üstünde çıplak kaya, moloz ve yaz sonuna kalan kar.", "Himalaya, Pamir", (140, 130, 128)),
    ("dag_cayir", "Alpin çayırlı dağlar", "Ağaç sınırının üstünde çayır ve alçak çalı, aşağıda orman kuşağı.", "Kafkaslar, Kayalık Dağlar", (150, 160, 130)),
    ("dag_tropik", "Bulut ormanlı tropik dağlar", "Sisli, yosunlu, sık ormanla kaplı dik yamaçlar.", "And doğu yamaçları, Borneo dağları", (30, 100, 70)),
    ("dag_orman", "Ormanlı dağlar", "Yaprak döken ve karışık ormanla kaplı dağlar; vadilerde çayırlar.", "Karpatlar, Appalaşlar", (60, 110, 60)),
    ("dag_igne", "İğne yapraklı dağlar", "Çam, ladin, köknar ormanlı yamaçlar; dorukta kaya.", "Kanada Kayalıkları, Ural", (50, 90, 70)),
    ("dag_maki", "Makili dağlar", "Kuru yazlı dağlar: maki, seyrek meşe ve çam, taşlı yamaçlar.", "Toroslar'ın güneyi, Sierra Nevada (Kaliforniya)", (130, 130, 80)),
    ("dag_kurak", "Çıplak kurak dağlar", "Bitkisiz ya da seyrek çalılı kaya dağları; renkli katmanlar, moloz yelpazeleri.", "Atlas'ın güneyi, Zagros, Sina", (190, 150, 110)),
    ("dag_savan", "Ağaçlıklı kuru dağlar", "Mevsimlik kuru, seyrek ağaçlı ve çalılı dağ yamaçları.", "Doğu Afrika dağları, Batı Ghatlar'ın kuru yüzü", (150, 140, 80)),
    ("dag_tundra", "Tundra dağları", "Kuzeyde ağaçsız, yuvarlak dağlar; liken, yosun, kaya.", "Kuzey Ural, Brooks Sıradağları", (150, 160, 160)),
    # --- tepeler ---
    ("tepe_tropik", "Ormanlı tropik tepeler", "Sık yağmur ormanıyla örtülü dalgalı tepeler.", "Kongo Havzası'nın kenarı, Kalimantan", (40, 120, 70)),
    ("tepe_orman", "Ormanlı tepeler", "Yaprak döken ve karışık ormanlı yuvarlak tepeler, vadilerde çayır.", "Kara Orman, Ardenler", (80, 130, 70)),
    ("tepe_igne", "İğne yapraklı tepeler", "Tayga ile örtülü alçak tepeler ve aralarında göller.", "Orta Sibirya, Laponya", (60, 105, 80)),
    ("tepe_maki", "Makili tepeler", "Kuru yazlı yuvarlak tepeler: maki, zeytinlik benzeri seyrek ağaç, taşlık.", "Toskana, Ege kıyısı", (150, 150, 90)),
    ("tepe_savan", "Savan tepeleri", "Otlu, seyrek ağaçlı dalgalı tepeler.", "Doğu Afrika yaylası, Brezilya Cerrado'su", (170, 170, 90)),
    ("tepe_bozkir", "Bozkır tepeleri", "Ağaçsız, otlu, yuvarlak tepeler; yazın sarı.", "Orta Anadolu, Kazak tepeleri", (210, 200, 130)),
    ("tepe_col", "Kayalık çöl tepeleri", "Çıplak, rüzgârla aşınmış taşlı tepeler.", "Sina, Sahra'nın Hoggar eteği", (210, 175, 130)),
    ("tepe_tundra", "Tundra tepeleri", "Ağaçsız yuvarlak tepeler, liken ve göllerle.", "Kuzey Kanada, Kola", (160, 170, 165)),
    # --- masa ve plato ---
    ("plato_orman", "Ormanlı plato", "Ormanla örtülü yüksek düzlük, kenarları derin vadilerle yarılmış.", "Ozark Platosu, Guyana masa dağları", (70, 125, 80)),
    ("plato_savan", "Savan platosu", "Otlu, seyrek ağaçlı yüksek düzlük.", "Brezilya Planaltosu, Adamawa", (180, 170, 95)),
    ("plato_bozkir", "Bozkır platosu", "Ağaçsız, otlu yüksek düzlük ve kenarında basamaklar.", "Büyük Ovalar'ın batısı, Ustyurt", (215, 205, 140)),
    ("plato_col", "Taşlı çöl platosu", "Çakıl ve taşla kaplı çöl yaylası (hamada); dik kenarlı.", "Tademait, Arabistan platosu", (220, 190, 140)),
    ("plato_soguk", "Soğuk plato", "Tundra ya da tayga ile örtülü yüksek düzlük, buzul izli.", "Putorana, Labrador", (130, 150, 140)),
    # --- ovalar ---
    ("ova_tropik", "Yağmur ormanı ovası", "Sık, çok katlı yağmur ormanı; kıvrımlı kahverengi nehirler.", "Amazon, Kongo Havzası", (20, 110, 60)),
    ("ova_mevsim", "Mevsimsel orman ovası", "Kuru mevsimde yaprağını döken tropik orman düzlüğü.", "Hindiçin, Gran Chaco'nun nemli kesimi", (70, 140, 60)),
    ("ova_savan", "Savan ovası", "Uzun otlar arasında tek tük ağaç; kurak mevsimde sararır.", "Serengeti, Llanos", (190, 180, 90)),
    ("ova_agaclik", "Kuru ağaçlık ovası", "Seyrek ağaçlı açık orman; yerde ot.", "Miombo ormanları, Cerrado", (150, 160, 80)),
    ("ova_dikenli", "Dikenli çalılık ovası", "Akasya ve dikenli çalı; kurak, sıcak düzlük.", "Sahel, Kalahari'nin kenarı", (200, 175, 110)),
    ("ova_maki", "Makili kıyı ovası", "Kuru yazlı ova: maki, seyrek ağaç, sarı otlar.", "Andalusya ovaları, Kaliforniya Merkez Vadisi'nin kenarı", (165, 160, 100)),
    ("ova_ilik", "Ilık orman ovası", "Her dem yeşil geniş yapraklı orman; nemli, ılık düzlük.", "Güney Çin, Güneydoğu ABD kıyı ovası", (50, 130, 80)),
    ("ova_orman", "Ilıman orman ovası", "Yaprak döken orman, açıklıklar ve çayırlar; dört mevsim belirgin.", "Orta Avrupa ovası, Ohio Vadisi", (90, 145, 75)),
    ("ova_karisik", "Karışık orman ovası", "Meşe, huş ve çamın karıştığı serin orman düzlüğü.", "Baltık ülkeleri, Büyük Göller çevresi", (80, 125, 85)),
    ("ova_tayga", "Tayga ovası", "Ufka kadar iğne yapraklı orman; bataklıklar ve göller.", "Batı Sibirya'nın güneyi, Kanada'nın içi", (60, 100, 75)),
    ("ova_cayir", "Uzun otlu çayır", "Kara topraklı, nemli bozkır; yazın diz boyu ot.", "Ukrayna bozkırı, Amerikan prerisi", (185, 190, 100)),
    ("ova_bozkir", "Kısa otlu bozkır", "Kuru, ağaçsız, ufka kadar düz otlak.", "Kazak bozkırı, Moğolistan", (220, 205, 140)),
    ("ova_yaricol", "Soğuk yarı çöl", "Çalı ve tutam otların seyrek örttüğü çakıllı düzlük; kışı sert.", "Gobi, Büyük Havza", (215, 195, 155)),
    ("ova_col", "Çakıllı çöl ovası", "Bitkisiz, düz, çakıl ve taşla kaplı sıcak çöl (reg).", "Sahra'nın reg ovaları, Atacama'nın içi", (230, 205, 160)),
    ("ova_tundra", "Tundra ovası", "Ağaçsız, düz; yazın çözülen bataklıklar ve sayısız göl.", "Yamal, Kuzey Alaska kıyı ovası", (165, 180, 175)),
]
KOD = {t[0]: i + 1 for i, t in enumerate(TURLER)}
CEVRE = dict(orman_bozkir=0.25, col_bozkir=0.30, orman_tundra=0.25, orman_savan=0.30)   # çevredeki örtü payı eşikleri (seçim)
EN_KUCUK_PX = 40
KUCUK_SERBEST = {"buz", "delta", "tuzla", "nehir_col", "nehir_ova", "volkan", "fiyort", "kanyon"}
YAYLA_M = 1800.0     # yüksek yayla: bu yüksekliğin üstünde ova ya da masa (Dünyam'da ova ve masanın %2,4'ü; 2.500 m'de %1,2)


def yeniden(src, kesit_src, lat, lon):
    """Başka kutudaki ızgarayı bu ızgaraya en yakın pikselle taşır."""
    H, W = src.shape[:2]
    ii = np.clip(np.floor((kesit_src[3] - lat) / (kesit_src[3] - kesit_src[1]) * H).astype(int), 0, H - 1)
    jj = np.clip(np.floor((lon - kesit_src[0]) / (kesit_src[2] - kesit_src[0]) * W).astype(int), 0, W - 1)
    return src[ii][:, jj]


def main():
    import ince, toprak as TP
    I = ince.ince_oku()
    kb, Tc, Tw, alfa, P, z, lat, lon = (I[k] for k in ("k", "Tc", "Tw", "alfa", "P", "z", "lat", "lon"))
    kara = I["kara"] & (kb > 0)
    H, W = kb.shape
    kes = [float(v) for v in I["kesit"]]
    km_y = abs(float(lat[0] - lat[1])) * 111.2
    km_x = km_y * np.cos(np.radians(lat))
    # bileşenler
    bv = np.array(Image.open(os.path.join(KOK, "data", "bitki_veri.png")))
    yap = (bv[..., 0] >> 5).astype(np.uint8)
    ana, ortu, ot = TP.kaya_oku(kes, (H, W), tur=True)
    B = json.load(open(os.path.join(KOK, "data", "atlas.json"), encoding="utf-8"))["data"]["regions"]["global"]["bounds"]
    ys = yeniden(np.array(Image.open(os.path.join(BURASI, "yersekli_veri.png"))), B, lat, lon)
    sys.path.insert(0, BURASI)
    import yersekli as YS
    d4 = YS.dortlu(ys)                                             # 1 ova, 2 masa, 3 tepe, 4 dağ
    kv = np.array(Image.open(os.path.join(BURASI, "toprak_kalinlik_veri.png")))
    kayalik = kv[..., 0] / 255.0
    sulak = np.array(Image.open(os.path.join(KOK, "data", "hayvan_veri.png")))[..., 0] == 10
    BZ = np.load(os.path.join(_Y.U("buzul"), "_izler.npz"))
    bi = np.clip(np.searchsorted(-BZ["lat"], -lat), 0, len(BZ["lat"]) - 1); bj = np.clip(np.searchsorted(BZ["lon"], lon), 0, len(BZ["lon"]) - 1)
    # buz izleri kaba ızgarada (~10 km): çift doğrusal ara değerle büyütülür (en yakın piksel köşeli bloklar bırakıyordu)
    fi = (BZ["lat"][0] - lat) / (BZ["lat"][0] - BZ["lat"][1]); fj = (lon - BZ["lon"][0]) / (BZ["lon"][1] - BZ["lon"][0])
    FI, FJ = np.meshgrid(fi, fj, indexing="ij")
    ara = lambda a: ndimage.map_coordinates(a.astype(np.float32), [FI, FJ], order=1, mode="nearest")
    lgm = ara(BZ["ortu"]) > 0.5
    sirk = ara(ndimage.binary_dilation(BZ["sirk"] | BZ["tarn"] | BZ["dil"], iterations=1)) > 0.5
    volkan = TP._volkan_maske(lat, lon, (H, W))
    # su: büyük nehir çizgileri ve deltalar
    su = json.load(open(os.path.join(KOK, "data", "su.json"), encoding="utf-8"))
    nh = Image.new("1", (W, H), 0); dr = ImageDraw.Draw(nh); dl = Image.new("1", (W, H), 0); dd = ImageDraw.Draw(dl)
    pix = lambda x, y: ((x - kes[0]) / (kes[2] - kes[0]) * W, (kes[3] - y) / (kes[3] - kes[1]) * H)
    for kol in su["nehirler"]:
        p = kol["p"]; X = np.cumsum(p[0::2]) / 100.0; Yy = np.cumsum(p[1::2]) / 100.0
        Q = 10 ** (np.asarray(kol["q"], float) / 10.0)
        for a in range(len(X) - 1):
            if max(Q[a], Q[min(a + 1, len(Q) - 1)]) >= 300:
                dr.line([pix(X[a], Yy[a]), pix(X[a + 1], Yy[a + 1])], fill=1, width=1)
    for d_ in su.get("deltalar", []):
        for c in d_["c"]:
            X = np.cumsum(c[0::2]) / 100.0; Yy = np.cumsum(c[1::2]) / 100.0
            dd.polygon([pix(a, b) for a, b in zip(X, Yy)], fill=1)
    nehir = np.array(nh); delta = np.array(dl)
    d_nehir = ndimage.distance_transform_edt(~nehir, sampling=(km_y, float(np.mean(km_x))))
    # yerel rölyef (~45 km) ve kıyıya uzaklık
    zz = np.where(kara, z, 0.0)
    fark = ndimage.maximum_filter(zz, 13) - ndimage.minimum_filter(np.where(kara, zz, 1e5), 13)
    fark = np.where(kara, np.clip(fark, 0, 1e4), 0)
    # kıyı = okyanus kıyısı: ızgaranın kenarına değen su (göl kıyısı fiyort sayılıyordu; 9 Aralık telefon görüntüsü)
    et_, _ = ndimage.label(~I["kara"])
    kenar = np.unique(np.concatenate([et_[0], et_[-1], et_[:, 0], et_[:, -1]])); kenar = kenar[kenar > 0]
    okyanus = np.isin(et_, kenar)
    d_kiyi = ndimage.distance_transform_edt(~okyanus, sampling=(km_y, float(np.mean(km_x))))
    gol = np.zeros((H, W), bool)

    if os.environ.get("GORUNUM_TANI"):                             # tanı: ara değerleri kaydet
        np.savez_compressed(os.environ["GORUNUM_TANI"], lat=lat, kara=kara, lgm=lgm, ana=ana.astype(str), ortu=ortu, d4=d4, kb=kb,
                            alfa=alfa, kayalik=kayalik, z=z, fark=fark, d_nehir=d_nehir, gol=gol, d_kiyi=d_kiyi)
    kurak = np.isin(kb, (10, 13, 14)) | (alfa < 0.25)
    col = np.isin(kb, (13, 14)) & (alfa < 0.15)
    soguk = np.isin(kb, (12, 15)) | (Tw < 10)
    tropik = np.isin(kb, (1, 2))
    acik_ana = ~ortu
    t = np.zeros((H, W), np.uint8); bos = kara.copy()
    def ata(m, ad):
        m_ = bos & m; t[m_] = KOD[ad]; bos[m_] = False
    dag, tepe, masa, ova = d4 == 4, d4 == 3, d4 == 2, d4 == 1
    # özel görünümler, öncelik sırasıyla
    ata(I["buzul"] | (kb == 15), "buz")
    ata(volkan & (dag | tepe | (fark > 400)), "volkan")
    ata(dag & (d_kiyi < 40) & lgm & (fark > 800), "fiyort")
    ata(dag & (sirk | lgm) & (z > 1500), "buzul_dag")
    ata(delta, "delta")
    ata(lgm & (ova | tepe) & np.isin(ana, ["kalkan", "kok", "granit", "eskikiv"]) & acik_ana, "kalkan_gol")
    # zemin türleri (moren, lös, karst platosu, bazalt, granit, mesa) kapalı ormanda görünmez: orman örter, görünümü orman
    # belirler (9 Aralık; ormanın ortasında yuvarlak hatlı moren ve bazalt lekeleri kalıyordu). Ölçü ~10 km çevredeki
    # kapalı orman payı; biçim türleri (dağ, kanyon, karstik dağ) ormanda da kalır
    acik = ndimage.gaussian_filter(((yap == 1) & kara).astype(np.float32), 10.0 / km_y) / np.maximum(
        ndimage.gaussian_filter(kara.astype(np.float32), 10.0 / km_y), 1e-3) < 0.5
    ata((ot == 4) & (ova | tepe | masa) & acik, "moren")
    ata(sulak & ova & (Tc < -5), "turbalik")
    ata(sulak & ova & (Tc >= 5), "bataklik")
    ata((ot == 2), "erg")
    ata((ot == 6) | ((ana == "tuz") & acik_ana & col), "tuzla")
    ata((ot == 1) & (d_nehir < 15) & col, "nehir_col")
    ata((ot == 1) & (d_nehir < 25) & ova & ~soguk, "nehir_ova")
    ata((ot == 3) & (tepe | masa | ova) & acik, "los")
    ata(np.isin(ana, ["ofiyolit"]) & acik_ana, "serpantin")
    karb = np.isin(ana, ["karbonat", "mermer"]) & acik_ana & (alfa >= 0.3)
    ata(karb & dag, "karst_dag")
    ata(karb & (masa | tepe | ova) & acik, "karst_plato")
    ata(np.isin(ana, ["bazalt", "yarik"]) & acik_ana & (masa | ova) & acik, "bazalt")
    ata(np.isin(ana, ["granit", "kalkan"]) & acik_ana & (ova | tepe) & (kurak | np.isin(kb, (3, 16))) & acik, "granit")
    yatay = np.isin(ana, ["ortu", "molas", "tuz"]) & acik_ana
    ata(yatay & (masa | tepe | dag) & (fark > 500) & (d_nehir < 10), "kanyon")
    ata(yatay & (masa | tepe) & kurak & (fark > 250) & acik, "mesa")
    yuksek = (z > YAYLA_M) & (ova | masa)
    ata(yuksek & (col | np.isin(kb, (13, 14))), "yayla_col")
    ata(yuksek & (kb == 11), "yayla_bozkir")
    ata(yuksek & (alfa >= 0.5), "yayla_cayir")
    # genel türler: yer şekli × örtü yapısı (yapi.py: 1 kapalı orman, 2 açık ağaçlık, 3 çalılık, 4 otlak, 5 tundra,
    # 6 seyrek, 7 çıplak) × biyom ve iklim
    orman = yap == 1; agac = yap == 2; cali = yap == 3; otlak = yap == 4; tun = yap == 5; seyrek = yap == 6; ciplak = yap == 7
    igne = np.isin(kb, (7, 8)); maki = np.isin(kb, (9, 17))
    # dağ
    ata(dag & (ciplak | ((z > 3500) & ~orman)), "dag_alp")
    ata(dag & (tun | otlak) & ~kurak & (z > 1800), "dag_cayir")
    ata(dag & tun, "dag_tundra")
    ata(dag & orman & tropik, "dag_tropik")
    ata(dag & orman & igne, "dag_igne")
    ata(dag & maki, "dag_maki")
    ata(dag & orman, "dag_orman")
    ata(dag & (agac | cali), "dag_savan")
    ata(dag, "dag_kurak")
    # tepe
    ata(tepe & orman & tropik, "tepe_tropik")
    ata(tepe & orman & igne, "tepe_igne")
    ata(tepe & orman, "tepe_orman")
    ata(tepe & maki, "tepe_maki")
    ata(tepe & (agac | cali), "tepe_savan")
    ata(tepe & tun, "tepe_tundra")
    ata(tepe & otlak, "tepe_bozkir")
    ata(tepe, "tepe_col")
    # masa
    ata(masa & (tun | (orman & igne)), "plato_soguk")
    ata(masa & orman, "plato_orman")
    ata(masa & (agac | cali | maki), "plato_savan")
    ata(masa & otlak, "plato_bozkir")
    ata(masa, "plato_col")
    # ova
    ata(ova & orman & (kb == 1), "ova_tropik")
    ata(ova & orman & (kb == 2), "ova_mevsim")
    ata(ova & orman & (kb == 4), "ova_ilik")
    ata(ova & orman & (kb == 5), "ova_orman")
    ata(ova & orman & (kb == 6), "ova_karisik")
    ata(ova & orman, "ova_tayga")
    ata(ova & maki, "ova_maki")
    ata(ova & agac & (kb == 3), "ova_savan")
    ata(ova & agac, "ova_agaclik")
    ata(ova & cali, "ova_dikenli")
    ata(ova & otlak & (alfa >= 0.45), "ova_cayir")
    ata(ova & otlak, "ova_bozkir")
    ata(ova & tun, "ova_tundra")
    ata(ova & seyrek & (Tc < 0), "ova_yaricol")
    ata(ova & seyrek, "ova_dikenli")
    ata(ova, "ova_col")
    ata(kara, "ova_col")                                        # yer şekli tanımsız kalan kıyı pikselleri
    t[~kara] = 0
    # çevre: ~60 km'deki örtü payları (Gauss σ 25 km); bozkır, savan, tayga ve tundra iki örtünün birlikte geniş yer
    # tuttuğu kuşakta geçiş türüne döner
    sg = 25.0 / km_y
    cev = lambda m: ndimage.gaussian_filter((m & kara).astype(np.float32), sg) / np.maximum(ndimage.gaussian_filter(kara.astype(np.float32), sg), 1e-3)
    F_orm, F_otl, F_col, F_tun = cev(orman | agac), cev(otlak), cev(seyrek | ciplak), cev(tun)
    F_trop = cev(orman & tropik)
    tur_ = lambda *a: np.isin(t, [KOD[x] for x in a])
    bozk = tur_("ova_bozkir", "ova_cayir", "tepe_bozkir", "plato_bozkir")
    t[bozk & (F_orm >= CEVRE["orman_bozkir"])] = KOD["orman_bozkir"]
    t[bozk & (F_col >= CEVRE["col_bozkir"])] = KOD["col_bozkir"]
    t[tur_("ova_tayga", "tepe_igne", "ova_tundra", "tepe_tundra") & (F_tun >= CEVRE["orman_tundra"]) & (F_orm >= CEVRE["orman_tundra"])] = KOD["orman_tundra"]
    t[tur_("ova_savan", "ova_agaclik", "tepe_savan", "plato_savan") & (F_trop >= CEVRE["orman_savan"])] = KOD["orman_savan"]
    t = ince.yumusak_argmax(t); t[~kara] = 0
    # küçük lekeler (~550 km²'den, 40 ince pikselden küçük parça) çevredeki en yakın türe katılır: tek başına kalmış bir
    # mesa ya da bazalt parçası bölgede görünüm değildir. Doğası gereği küçük olanlar dokunulmaz.
    kucuk = np.zeros((H, W), bool)
    for c in np.unique(t):
        if c == 0 or TURLER[c - 1][0] in KUCUK_SERBEST:
            continue
        et_, n_ = ndimage.label(t == c, structure=np.ones((3, 3)))
        if n_:
            boy = ndimage.sum(np.ones_like(et_), et_, np.arange(1, n_ + 1))
            kucuk |= np.isin(et_, np.flatnonzero(boy < EN_KUCUK_PX) + 1)
    if kucuk.any():
        _, (ii, jj) = ndimage.distance_transform_edt(kucuk | (t == 0), return_indices=True)
        t[kucuk] = t[ii[kucuk], jj[kucuk]]
    t[~kara] = 0
    # paylar (alan ağırlıklı) ve çıktılar
    aw = np.cos(np.radians(lat))[:, None] * kara
    top = aw.sum()
    pay = {i + 1: float((aw * (t == i + 1)).sum() / top) for i in range(len(TURLER))}
    pal = [12, 24, 34] * 256
    for i, tr in enumerate(TURLER):
        pal[3 * (i + 1):3 * (i + 2)] = list(tr[4])
    im = Image.fromarray(t, "P"); im.putpalette(pal)
    im.save(os.path.join(KOK, "data", "gorunum.png"), optimize=True, transparency=0)
    Image.fromarray(np.stack([t, np.zeros_like(t), np.zeros_like(t)], -1), "RGB").save(os.path.join(KOK, "data", "gorunum_veri.png"), optimize=True)
    J = dict(ne="Dünyam görünüm türleri (uretim/gorunum/gorunum.py): yer şekli, kaya ve yüzey çökeli, kayalık, bitki yapısı, "
                "iklim ve suyun bileşimi; yöntem belge/arastirma/GORUNUM.md ve uretim/gorunum/README.md",
             kesit=kes, kodlar="gorunum.png paletli, indeks = tür; gorunum_veri.png R = tür",
             turler={str(i + 1): dict(kod=tr[0], ad=tr[1], ne=tr[2], ornek=tr[3], renk=list(tr[4]), pay=round(pay[i + 1], 4))
                     for i, tr in enumerate(TURLER)})
    json.dump(J, open(os.path.join(KOK, "data", "gorunum.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sirali = sorted(pay.items(), key=lambda kv: -kv[1])
    print("%d tür, %d tanesi karada var (pay > %%0,05)" % (len(TURLER), sum(v > 0.0005 for v in pay.values())))
    for k, v in sirali:
        print("  %-28s %%%5.2f" % (TURLER[k - 1][1], 100 * v))


if __name__ == "__main__":
    main()
