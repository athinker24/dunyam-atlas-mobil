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


def kenarlar(gecer, lat, lon, sar=False):
    """Geçilebilir hücreler arasındaki yönlü kenarlar. gecer (H, W) bool; lat (H,) azalan, lon (W,) artan, düzenli.
    Döner: kaynak ve hedef düz indisleri, uzunluk km, yön (radyan, kuzeyden saat yönü), kenarın orta enlemi.
    At hamlesinde aradaki iki hücre de geçilebilir olmalı (köşeden atlamasın)."""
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
# Nehir: ORBIS v2 sivil nehir teknesi, akıntı yönünde 65, karşı yönde 15 km/gün (kenar tablosu ortancaları).
NEHIR_ASAGI, NEHIR_YUKARI = 65.0, 15.0
NEHIR_Q = 100.0           # VARSAYIM: aylık debisi bundan az olan nehirde tekne yok
DON_C = 0.0               # VARSAYIM: aylık ortalama hava sıcaklığı bunun altında nehir ve göl donuk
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
            "islak": ISLAK, "islak_mm": ISLAK_MM, "nehir": [NEHIR_ASAGI, NEHIR_YUKARI], "nehir_q": NEHIR_Q,
            "don_c": DON_C, "binis": BINIS, "deniz": AY["deniz"]}


class Hucreler:
    """data/ulasim_*.png ve rüzgâr, akıntı dokularından hücre özellikleri; graf(arac, ay) uygulamanın kenar süresiyle
    aynı formülü kurar (app.js ulasimKenar)."""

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
        return self

    def deniz_ayar(self):
        import json
        import os
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ayar.json"), encoding="utf-8"))["deniz"]

    def kara_hiz(self, arac, ay):
        """Kara hücresinin hızı, km/gün (su aracında karada yaya)."""
        K = KARA["yaya" if arac == "su" else arac]
        f = np.zeros(len(self.sinif))
        for k, v in ORTU.items():
            f[self.sinif == SINIF_KOD[k]] = v
        f[self.sinif == SINIF_KOD["buz"]] = K["buz"]
        islak = (self.bit >> ay) & 1; kar = (self.bit >> (12 + ay)) & 1
        f = f * np.where(islak == 1, ISLAK, 1.0) * np.where(kar == 1, K["kar"], 1.0)
        return K["kmh"] * K["saat"] * f * self.egim

    def graf(self, arac, ay):
        kara = self.sinif >= 2
        acik = ((self.bit2 >> ay) & 1) == 1
        su = (~kara) & acik
        gecer = kara | su if arac == "su" else kara
        s, t, km, yon, _ = kenarlar(gecer.reshape(self.H, self.W), self.lat, self.lon)
        vk = self.kara_hiz(arac, ay)
        sure = np.full(len(s), np.inf)
        kk = kara[s] & kara[t]
        sure[kk] = km[kk] / 2 * (1 / vk[s[kk]] + 1 / vk[t[kk]])
        if arac == "su":
            c = self.deniz_ayar()
            u, v, cu, cv = self.u[ay], self.v[ay], self.cu[ay], self.cv[ay]
            ss = su[s] & su[t]
            sure[ss] = deniz_sure(s[ss], t[ss], km[ss], yon[ss], u, v, cu, cv, c)
            # nehir teknesi: iki uç da gezilebilir nehir; yön kaynağın akışına göre
            nb = kk & (self.nyon[s] > 0) & (self.nyon[t] > 0) & acik[s] & acik[t]
            akis = np.radians((self.nyon[s[nb]] - 1) * 45.0)
            asagi = np.cos(yon[nb] - akis) >= 0
            tekne = km[nb] / np.where(asagi, NEHIR_ASAGI, NEHIR_YUKARI)
            sure[nb] = np.minimum(sure[nb], tekne)
            # kıyı: karadan suya biniş; yarı yol karada, yarı yol suda (su ucunun hızıyla)
            ks = kara[s] & su[t]
            sk = su[s] & kara[t]
            for m_, uc, kara_uc in ((ks, t, s), (sk, s, t)):
                sd = deniz_sure(uc[m_], uc[m_], km[m_], yon[m_], u, v, cu, cv, c)
                sure[m_] = sd / 2 + km[m_] / 2 / vk[kara_uc[m_]] + (BINIS if m_ is ks else 0.0)
        ok = np.isfinite(sure)
        return graf(s[ok], t[ok], sure[ok], self.H * self.W)
