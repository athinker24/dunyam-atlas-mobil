# -*- coding: utf-8 -*-
"""Ulaşım kuralları: gerçek Dünya ayarı (gercek/uret/ulasim_ayar.py) ve Dünyam (ulasim.py) ortak kullanır.

Yöntem (belge/arastirma/ULASIM.md): her hücreye araç ve aya göre bir geçiş hızı verilir, komşu hücreler arası kenarın
süresi bu hızlardan hesaplanır, süre haritası en ucuz yol (Dijkstra) ile bulunur. Izgara enlem boylam düzenli; satır
güneye doğru artar. Komşuluk 16 yönlü (8 komşu ve at hamleleri): 8 yönlü ızgarada yön hatası %8'e çıkar, 16 yönlüde ~%3.

Yelkenli: günlük yol (km/gün) aylık ortalama rüzgâr vektörünün hızına ve rüzgârın rotaya göre açısına bağlı, kutup
eğrisi CLIWOC 2.1 seyir defterlerinden (1750-1854) gerçek Dünya'nın aylık iklimsel rüzgârıyla uydurulur (ayar.json
"deniz"). Akıntının rota yönündeki bileşeni eklenir. Gemi günde 24 saat yol alır.

Kara: hız = araç taban hızı x örtü çarpanı x eğim çarpanı (Tobler 1993) x mevsim çarpanları; günde YOL_SAAT saat.
"""
import numpy as np

R_KM = 6371.0
YON = [(0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)]
YON = YON + [(-a, -b) for a, b in YON]


def kutup(W, teta, c):
    """Yelkenli günlük yolu (km/gün, akıntısız). W: aylık ortalama rüzgâr hızı m/s (c["w_ust"] ile kırpılır, uydurma
    verinin bittiği yerden öteye taşmasın), teta: rüzgârın geldiği yön ile rota arasındaki açı (radyan; 0 rüzgâr
    önden, pi arkadan)."""
    W = np.minimum(W, c["w_ust"])
    k = c["k"]
    return k[0] + k[1] * W + k[2] * W * np.cos(teta) + k[3] * W * np.cos(2 * teta) + k[4] * W ** 2


def kenarlar(gecer, lat, lon, sar=False, su=None):
    """Geçilebilir hücreler arasındaki yönlü kenarlar. gecer (H, W) bool; lat (H,) azalan, lon (W,) artan, düzenli.
    Döner: kaynak ve hedef düz indisleri, uzunluk km, yön (radyan, kuzeyden saat yönü), kenarın orta enlemi.
    At hamlesinde aradaki iki hücre de geçilebilir olmalı (köşeden atlamasın). su verilirse (H, W bool) iki su hücresi
    arasındaki çapraz kenar, iki köşesi de kara ise yoktur, at hamlesinin arası da su olmalıdır: gemi kara dilinin
    köşesinden geçmez, üstünden atlamaz (yalnız gerçek Dünya; Dünyam'da kural yok, uygulamasıyla birlikte değişmeli)."""
    H, Wd = gecer.shape
    dlat = np.radians(abs(lat[1] - lat[0])); dlon = np.radians(abs(lon[1] - lon[0]))
    I, J = np.meshgrid(np.arange(H), np.arange(Wd), indexing="ij")
    out = []
    for di, dj in YON:
        i2 = I + di; j2 = J + dj
        if sar:
            j2 = j2 % Wd
        ok = (i2 >= 0) & (i2 < H) & (j2 >= 0) & (j2 < Wd)
        ok[ok] &= gecer[I[ok], J[ok]] & gecer[i2[ok], j2[ok]]
        if abs(di) + abs(dj) == 3:     # at hamlesi: yol üstündeki iki hücre
            for a, b in ((int(np.sign(di)) if abs(di) == 2 else 0, int(np.sign(dj)) if abs(dj) == 2 else 0),
                         (di if abs(di) == 1 else int(np.sign(di)), dj if abs(dj) == 1 else int(np.sign(dj)))):
                ia = I + a; ja = J + b
                if sar:
                    ja = ja % Wd
                g = ok & (ia >= 0) & (ia < H) & (ja >= 0) & (ja < Wd)
                ok[g] &= gecer[ia[g], ja[g]]
                ok &= g
                if su is not None:
                    # at hamlesinin arası da uçlarla aynı ortam: gemi 14 km'lik kara dilinin üstünden atlamaz (Nikaragua kıstağı)
                    i_ = I[ok]; j_ = J[ok]; u0 = su[i_, j_]; ay_ = u0 == su[i2[ok], j2[ok]]
                    ok[ok] = ~ay_ | (su[ia[ok], ja[ok]] == u0)
        if su is not None and abs(di) == 1 and abs(dj) == 1:
            i_ = I[ok]; j_ = J[ok]; y2 = i2[ok]; x2 = j2[ok]
            ok[ok] = ~(su[i_, j_] & su[y2, x2]) | su[i_, x2] | su[y2, j_]
        s = (I[ok] * Wd + J[ok]); t = (i2[ok] * Wd + j2[ok])
        orta = np.radians(lat[I[ok]] - di * np.degrees(dlat) / 2)
        kuzey = -di * dlat * R_KM; dogu = dj * dlon * R_KM * np.cos(orta)
        out.append((s, t, np.hypot(kuzey, dogu), np.arctan2(dogu, kuzey) % (2 * np.pi), np.degrees(orta)))
    return [np.concatenate([o[k] for o in out]) for k in range(5)]


def deniz_sure(s, t, km, yon, u, v, cu, cv, c):
    """Deniz kenarının süresi (gün). u, v: rüzgâr (m/s, doğu ve kuzey; hücre başına düz dizi); cu, cv: akıntı (m/s).
    Kenarın iki ucunun ortalaması kullanılır."""
    uu = (u[s] + u[t]) / 2; vv = (v[s] + v[t]) / 2
    W = np.hypot(uu, vv)
    gelis = np.arctan2(uu, vv) + np.pi            # rüzgârın geldiği yön
    teta = np.abs((gelis - yon + np.pi) % (2 * np.pi) - np.pi)
    hiz = kutup(W, teta, c)
    hiz = hiz + ((cu[s] + cu[t]) / 2 * np.sin(yon) + (cv[s] + cv[t]) / 2 * np.cos(yon)) * 86.4
    return km / (np.maximum(hiz, c["hiz_alt"]) * c.get("verim", 1.0))


def graf(s, t, sure, n):
    from scipy.sparse import csr_matrix
    return csr_matrix((sure, (s, t)), shape=(n, n))


def en_kisa(G, kaynak, hedef=None):
    """Kaynak düz indis(ler)inden süre (G'nin biriminde) ve önceki düğüm dizisi."""
    from scipy.sparse.csgraph import dijkstra
    d, onceki = dijkstra(G, directed=True, indices=kaynak, return_predecessors=True, min_only=np.ndim(kaynak) > 0)
    return d, onceki


# ---------------------------------------------------------------------------------------------------------------
# Kara ve Dünyam hücreleri
# ---------------------------------------------------------------------------------------------------------------
ADIM = 0.125              # derece; uygulama konan noktalar arasında bu ızgarada en ucuz yolu hesaplar
ARACLAR = ["yaya", "atli", "kervan", "su"]
ARAC_AD = {"yaya": "Yaya", "atli": "Atlı", "kervan": "Yük kervanı", "su": "Nehir ve yelkenli (karada yaya)"}
SINIF = ["deniz", "gol", "acik", "kapali", "ciplak", "kum", "sulak", "buz"]
SINIF_KOD = {k: i for i, k in enumerate(SINIF)}
SINIF_AD = ["Deniz", "Göl", "Açık arazi (otlak, tundra, seyrek bitki, tuzla)", "Orman, ağaçlık, çalılık",
            "Çıplak kaya ve taşlı çöl", "Kum denizi", "Bataklık, turbalık, mangrov, delta", "Buz örtüsü"]
# Yolsuz arazide hızın düz yoldaki hıza oranı. Açık, kapalı, çıplak, kum: Pozzi ve Robinson'un kuru mevsim yürüyüş
# hızları (açık 3, çalılık ve ağaçlık 1,5, çöl ve çıplak kaya 1,5 km/sa; yol 5 km/sa sayılarak; Blanford vd. 2012,
# Int J Health Geogr 11:24, Tablo 2). Açık arazinin 0,6'sı Tobler'in (1993) yolsuz arazi çarpanıyla aynı. Sulak: Weiss
# vd. (2020) yürüyüş sürtünme yüzeyinde sulak alan ve su 1 km/sa. Buz: VARSAYIM.
ORTU = {"acik": 0.6, "kapali": 0.3, "ciplak": 0.3, "kum": 0.3, "sulak": 0.2, "buz": 0.3}
# Araçlar: düz yolda km/sa, günde yol saati, kar ve buz çarpanı.
#   yaya   5 km/sa (Tobler düzde), günde 10 saat: Boyer'in 14. yüzyıl Fransa kayıtlarında yaya ~48 km/gün (yolda).
#   atlı   Tobler'in atlı çarpanı 1,25; Boyer atlı 48-64 km/gün.
#   kervan ORBIS v2'de araba ve yük hayvanı yolda 30 km/gün; 10 saatle 3 km/sa.
#   kar    VARSAYIM: yaya 0,5, hayvanlı 0,4 (kaynak bulunamadı). buz VARSAYIM: hayvanlı 0,15.
KARA = {"yaya": {"kmh": 5.0, "saat": 10.0, "kar": 0.5, "buz": 0.3},
        "atli": {"kmh": 6.25, "saat": 10.0, "kar": 0.4, "buz": 0.15},
        "kervan": {"kmh": 3.0, "saat": 10.0, "kar": 0.4, "buz": 0.15}}
ISLAK_MM = 100.0          # VARSAYIM: bu aylık yağışın üstünde yağışlı mevsim (çamur)
ISLAK = 2.0 / 3.0         # Pozzi ve Robinson: yağışlı mevsimde açık arazi 3 -> 2 km/sa
KAR_ESIK_BAYT = 47        # kar_XX.png: sqrt(SWE/300 mm) x 255; 47 = 10 mm (doku.py ORTU_ESIK, karlı ay)
# Nehir (21 Aralık; sahibi: "Her nehre akış yönüne göre ve akış hızına göre dönemin şartlarına uygun şekilde bir hız
# yapalım. Aynı zamanda bunlar gerçekten nehir kolunu takip etsin"). Tekne yalnız su.json çizgisi boyunca, kolun hücre
# sırasıyla gider (nehir düğümleri, kara hücrelerinden ayrı). Akış hızı Manning bağıntısı ve süreklilikle: genişlik
# debiden hidrolik geometriyle (w = 7,2 Q^0,5; Andreadis vd. 2013'ün küresel yatak genişliği veri setinin bağıntısı,
# katsayılar tam metinden doğrulanmadı), derinlik Q = w·d·v ile v = d^(2/3) S^(1/2) / n birlikte çözülür:
# d = (Q n / (w S^(1/2)))^(3/5), v = Q / (w d). S yatak eğimi (ince yükseklik, kolun akış yönünde azalan profili).
# 22 Aralık (sahibi: "Ani yükseklik farkından dolayı olan bazı yerler çok bozuyor. Bunun elle yapılmış olduğunu unutma"):
# önce derinlik yalnız debiden (d = 0,27 Q^0,39) alınıyordu, hız eğimin karekökünü izliyordu (v ~ S^0,5) ve elle çizilmiş
# arazinin dik basamakları ovadaki büyük nehri çağlayan yapıyordu (Ağustos'ta 31.700 km çağlayan, 8.300 km'si 300 m
# altında). Süreklilikle dik yatak sığlaşır, hız eğimin 0,3. kuvvetini izler (v ~ S^0,3): 5.300 km, 1.200 km'si 300 m altında.
# Tekne yer hızı sabit güçle: insan ya da hayvan çekişi ve kürek suya göre karesel dirençle çalışır,
# v (v ± u)^2 = K (u akış hızı; + akıntıya karşı, - akıntı yönünde). K, Ren'de çekme yolunda (treideln) akıntıya
# karşı günde ~17 km'den (Kunow 1980: orta çağ ve erken modern çekme teknesi 15-17 km/gün; Ren'in akış hızı 0,7-2,9 m/s,
# ortası 1,5 alındı) uyduruldu; durgun suda 4,4 km/sa (İngiliz kanal atı yüklü teknede ~3 km/sa), Ren'de akıntı yönünde
# ~85 km/gün (Kunow: yalnız sürüklenerek 50-60, kürekle daha çok; ORBIS v2 65), durgun nehirde (0,3 m/s) 50/33 km/gün.
NEHIR_N = 0.035           # Manning pürüzlülüğü, doğal ana yatak (Chow 1959 tablosunda temiz, kıvrımlı yatak 0,033-0,045)
GENIS_K, GENIS_U = 7.2, 0.5
NEHIR_EGIM_ALT = 2e-5     # ince ızgarada düz görünen kesimlerde eğimin alt sınırı (büyük ovalık nehirler ~1e-5-1e-4)
NEHIR_SAAT = 10.0         # teknede günlük yol saati (kara araçlarıyla aynı)
NEHIR_TREIDEL = (1.5, 17.0)   # (akış m/s, akıntıya karşı km/gün): K'nin ayarı
NEHIR_V_UST = 3.0         # VARSAYIM: akış hızı bunun üstünde (çağlayan, dar boğaz) tekneye kapalı
NEHIR_Q = 100.0           # VARSAYIM: aylık debisi bundan az olan nehirde tekne yok (genişlik ~72 m, derinlik eğime göre ~0,6-1,6 m)


def akis_hizi(Q, S):
    """Nehrin ortalama akış hızı, m/s (Manning ve süreklilik; genişlik hidrolik geometriden). JS: app.js ulNehirSure."""
    Q = np.maximum(Q, 1e-6); w = GENIS_K * Q ** GENIS_U
    d = (Q * NEHIR_N / (w * np.sqrt(np.maximum(S, NEHIR_EGIM_ALT)))) ** 0.6
    return Q / (w * d)


def _yer_hizi(u, isaret, K):
    """v (v + isaret*u)^2 = K'nin kökü (m/s); ikiye bölme, JS (app.js ulTekne) ile aynı adımlar."""
    u = np.asarray(u, float)
    lo = np.where(isaret < 0, u, 0.0); hi = lo + 10.0
    for _ in range(60):
        m = (lo + hi) / 2
        t = m + isaret * u
        f = m * t * t - K
        lo = np.where(f < 0, m, lo); hi = np.where(f < 0, hi, m)
    return (lo + hi) / 2


def nehir_guc():
    u, km = NEHIR_TREIDEL
    v = km / NEHIR_SAAT / 3.6
    return v * (v + u) ** 2


def tekne_kmgun(u, asagi):
    """Tekne yer hızı km/gün; u akış hızı m/s, asagi True akıntı yönünde."""
    return _yer_hizi(u, -1.0 if asagi else 1.0, nehir_guc()) * 3.6 * NEHIR_SAAT
DON_C = 0.0               # VARSAYIM: aylık ortalama hava sıcaklığı bunun altında nehir ve göl donuk
# Tekne ve gemi kipinde karada hız: yayanın üçte biri (21 Aralık; sahibi görselle sorulan üç seçenekten "C: Nehirde kal":
# rota karaya yalnız nehre ulaşmak ya da kapalı kesimi aşmak için çıkar; tekne ve yük karadan taşınır). VARSAYIM; önce
# yaya hızıydı ve akıntıya karşı rotalar çoğunlukla yürüyordu (büyük 12 kolda nehir payı %43, bununla %72).
SU_KARA = 1.0 / 3.0
BINIS = 1.0               # VARSAYIM: karadan denize ya da göle geçişte gün (tekne bulma, yükleme; liman yok)
KORIDOR_KAYNAK = 400      # koridor hesabında rastgele kara noktası
KORIDOR_PAY = 0.05        # VARSAYIM: en hızlı yoldan bu kadar uzun süren yollar da koridordadır
KORIDOR_KM = 1200.0       # bu uzaklıktaki nokta çiftleri arasında yollar


def tobler(s):
    """Tobler (1993) yürüyüş hızı, eğim s (dikey/yatay, işaretli), km/sa."""
    return 6.0 * np.exp(-3.5 * np.abs(s + 0.05))


def tobler_cift(s):
    """Eğim büyüklüğü s'de çıkış ve inişin ortalama hızı, düzdeki hıza oranı (uygulama yönsüz kullanır)."""
    return (tobler(s) + tobler(-s)) / 2 / tobler(0.0)


def kurallar_json(AY):
    return {"araclar": ARACLAR, "arac_ad": ARAC_AD, "sinif": SINIF, "sinif_ad": SINIF_AD, "ortu": ORTU, "kara": KARA,
            "islak": ISLAK, "islak_mm": ISLAK_MM, "nehir_q": NEHIR_Q, "nehir_n": NEHIR_N, "genis": [GENIS_K, GENIS_U],
            "nehir_egim_alt": NEHIR_EGIM_ALT, "nehir_saat": NEHIR_SAAT, "nehir_guc": nehir_guc(), "nehir_v_ust": NEHIR_V_UST,
            "don_c": DON_C, "binis": BINIS, "su_kara": SU_KARA, "deniz": AY["deniz"]}


class Hucreler:
    """data/ulasim_*.png ve rüzgâr, akıntı dokularından hücre özellikleri; graf(arac, ay) uygulamanın kenar süresiyle
    aynı formülü kurar (app.js ulasimKenar). Gerçek Dünya (gercek/uret/ulasim.py) aynı sınıfı kendi verisiyle doldurur:
    sar = True (180° boylamında ızgara kapanır), bogaz (kara sayılan ama tekneye açık dar boğaz hücreleri),
    kose = True (gemi kara dilinin köşesinden geçmez)."""
    sar = False
    bogaz = None
    kose = False

    @classmethod
    def oku(cls, data, R):
        import json
        import os
        from PIL import Image
        self = cls()
        a = np.asarray(Image.open(os.path.join(data, "ulasim_a.png"))).astype(np.int64)
        b = np.asarray(Image.open(os.path.join(data, "ulasim_b.png"))).astype(np.int64)
        c = np.asarray(Image.open(os.path.join(data, "ulasim_c.png"))).astype(np.int64)
        self.H, self.W = a.shape[:2]
        B = R["bounds"]
        self.B = B
        self.lat = B[3] - (np.arange(self.H) + 0.5) * (B[3] - B[1]) / self.H
        self.lon = B[0] + (np.arange(self.W) + 0.5) * (B[2] - B[0]) / self.W
        self.sinif = a[..., 0].ravel(); self.egim = a[..., 1].ravel() / 255.0; self.nyon = a[..., 2].ravel()
        self.bit = ((b[..., 0] << 16) | (b[..., 1] << 8) | b[..., 2]).ravel()
        self.bit2 = ((c[..., 0] << 8) | c[..., 1]).ravel()
        # rüzgâr (dolasim.png, blok ızgarası) ve akıntı (akinti.png): en yakın blok, uygulamadaki gibi
        Dl = R["dolasim"]
        d = np.asarray(Image.open(os.path.join(data, "dolasim.png"))).astype(float).reshape(12, Dl["h"], Dl["w"], 3)
        bi = np.clip(((B[3] - self.lat) / ((B[3] - B[1]) / R["h"] * Dl["blok"])).astype(int), 0, Dl["h"] - 1)
        bj = np.clip(((self.lon - B[0]) / ((B[2] - B[0]) / R["w"] * Dl["blok"])).astype(int), 0, Dl["w"] - 1)
        self.u = ((d[..., 0] - 128) / 127 * Dl["ruzgar_ust"])[:, bi][:, :, bj].reshape(12, -1)
        self.v = ((d[..., 1] - 128) / 127 * Dl["ruzgar_ust"])[:, bi][:, :, bj].reshape(12, -1)
        k = np.asarray(Image.open(os.path.join(data, "akinti.png"))).astype(float).reshape(12, Dl["akinti_h"], Dl["akinti_w"], 3)
        ai = np.clip(((B[3] - self.lat) / ((B[3] - B[1]) / R["h"] * Dl["akinti_blok"])).astype(int), 0, Dl["akinti_h"] - 1)
        aj = np.clip(((self.lon - B[0]) / ((B[2] - B[0]) / R["w"] * Dl["akinti_blok"])).astype(int), 0, Dl["akinti_w"] - 1)
        deniz = k[..., 2] > 0
        self.cu = np.where(deniz, (k[..., 0] - 128) / 127 * Dl["akinti_ust"], 0)[:, ai][:, :, aj].reshape(12, -1)
        self.cv = np.where(deniz, (k[..., 1] - 128) / 127 * Dl["akinti_ust"], 0)[:, ai][:, :, aj].reshape(12, -1)
        yol = os.path.join(data, "ulasim_nehir.json")
        self.nehir = json.load(open(yol, encoding="utf-8")) if os.path.exists(yol) else None
        return self

    def deniz_ayar(self):
        import json
        import os
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ayar.json"), encoding="utf-8"))["deniz"]

    def kara_hiz(self, arac, ay):
        """Kara hücresinin hızı, km/gün (su aracında karada yayanın SU_KARA katı)."""
        K = KARA["yaya" if arac == "su" else arac]
        sk = SU_KARA if arac == "su" else 1.0
        f = np.zeros(len(self.sinif))
        for k, v in ORTU.items():
            f[self.sinif == SINIF_KOD[k]] = v
        f[self.sinif == SINIF_KOD["buz"]] = K["buz"]
        islak = (self.bit >> ay) & 1; kar = (self.bit >> (12 + ay)) & 1
        f = f * np.where(islak == 1, ISLAK, 1.0) * np.where(kar == 1, K["kar"], 1.0)
        return K["kmh"] * sk * K["saat"] * f * self.egim

    def nehir_kenar(self, ay):
        """Ayın nehir kenarları (yalnız su aracı). Döner: kaynak, hedef (düğüm; nehir düğümü N + k), süre gün.
        Her kol kenarı iki yönlü (akıntı yönü ve karşısı), kıyıdaki hücreden nehir düğümüne biniş, göl ve denizle bağ."""
        NE = self.nehir; N = self.H * self.W
        hc = np.asarray(NE["hucre"]); a = np.asarray(NE["a"]); b = np.asarray(NE["b"])
        km = np.asarray(NE["km"]) / 100.0; Q = np.asarray(NE["q"], float); S = np.asarray(NE["s"]) / 1e6
        r = np.array([(NE["rejim"][k] or [100] * 12)[ay] for k in NE.get("rej", NE["kol"])], float) / 100.0
        Qm = Q * r
        u = akis_hizi(Qm, S)
        ac = ((self.bit2[hc[a]] >> ay) & 1) & ((self.bit2[hc[b]] >> ay) & 1)
        ok = (Qm >= NEHIR_Q) & (u <= NEHIR_V_UST) & (ac == 1)
        s_ = [N + a[ok], N + b[ok]]; t_ = [N + b[ok], N + a[ok]]
        su_ = [km[ok] / tekne_kmgun(u[ok], True), km[ok] / tekne_kmgun(u[ok], False)]
        # kara hücresi <-> aynı hücrenin nehir düğümü: binişte BINIS, inişte 0
        kh = np.arange(len(hc)); kara = self.sinif[hc] >= 2
        if self.bogaz is not None:
            kara &= ~self.bogaz[hc]
        s_ += [hc[kara], N + kh[kara]]; t_ += [N + kh[kara], hc[kara]]
        su_ += [np.full(kara.sum(), BINIS), np.zeros(kara.sum())]
        # göl ve deniz bağı: nehir ucu (ağız; göl çıkışında baş) ile çevresindeki açık su hücresi
        c = self.deniz_ayar(); uu, vv, cu, cv = self.u[ay], self.v[ay], self.cu[ay], self.cv[ay]
        for k, w_, km_, yon_ in NE["bag"]:
            if not ((self.bit2[w_] >> ay) & 1):
                continue
            t = deniz_sure(np.array([w_]), np.array([w_]), np.array([km_ / 100.0]), np.array([yon_ / 1000.0]), uu, vv, cu, cv, c)[0] if km_ else 0.0
            ek = 0.0 if self.sinif[w_] == SINIF_KOD["gol"] else BINIS
            s_ += [np.array([N + k]), np.array([w_])]; t_ += [np.array([w_]), np.array([N + k])]
            su_ += [np.array([t + ek]), np.array([t + ek])]
        return np.concatenate(s_), np.concatenate(t_), np.concatenate(su_)

    def graf(self, arac, ay):
        kara = self.sinif >= 2
        if arac == "su" and self.bogaz is not None:
            kara = kara & ~self.bogaz            # boğaz: karada yürüyene kara (kayıkla geçer), tekneye su
        acik = ((self.bit2 >> ay) & 1) == 1
        su = (~kara) & acik
        gecer = kara | su if arac == "su" else kara
        s, t, km, yon, _ = kenarlar(gecer.reshape(self.H, self.W), self.lat, self.lon, self.sar,
                                    (~kara).reshape(self.H, self.W) if self.kose and arac == "su" else None)
        vk = self.kara_hiz(arac, ay)
        sure = np.full(len(s), np.inf)
        kk = kara[s] & kara[t]
        sure[kk] = km[kk] / 2 * (1 / vk[s[kk]] + 1 / vk[t[kk]])
        n = self.H * self.W
        if arac == "su":
            c = self.deniz_ayar()
            u, v, cu, cv = self.u[ay], self.v[ay], self.cu[ay], self.cv[ay]
            ss = su[s] & su[t]
            sure[ss] = deniz_sure(s[ss], t[ss], km[ss], yon[ss], u, v, cu, cv, c)
            # kıyı: karadan suya biniş; yarı yol karada, yarı yol suda (su ucunun hızıyla)
            ks = kara[s] & su[t]
            sk = su[s] & kara[t]
            for m_, uc, kara_uc in ((ks, t, s), (sk, s, t)):
                sd = deniz_sure(uc[m_], uc[m_], km[m_], yon[m_], u, v, cu, cv, c)
                sure[m_] = sd / 2 + km[m_] / 2 / vk[kara_uc[m_]] + (BINIS if m_ is ks else 0.0)
            ok = np.isfinite(sure)
            ns, nt, nsu = self.nehir_kenar(ay)
            n += len(self.nehir["hucre"])
            s, t, sure = np.r_[s[ok], ns], np.r_[t[ok], nt], np.r_[sure[ok], nsu]
            # aynı düğüm çiftinde en kısa kenar (csr_matrix yinelenenleri toplar)
            o = np.lexsort((sure, t, s)); s, t, sure = s[o], t[o], sure[o]
            ilk = np.r_[True, (s[1:] != s[:-1]) | (t[1:] != t[:-1])]
            s, t, sure = s[ilk], t[ilk], sure[ilk]
        ok = np.isfinite(sure)
        return graf(s[ok], t[ok], sure[ok], n)
