"""Kayalık ve toprak kalınlığı modeli: gerçek Dünya'da kurulur, Dünyam'a uygulanır (taslak).

Hedefler (HWSD 2.0, FAO ve IIASA 2023; harita birimi bileşenlerinin payı):
  K = kayalık payı: kayaya 10 cm'den az (kök derinliği "çok sığ": Lithic ve Nudilithic Leptosol)
  S = sığ toprak payı: kayaya 50 cm'den az (kök derinliği "sığ" ya da "çok sığ": bütün Leptosoller)
HWSD 2.0'da ara sınıf (50-100 cm) neredeyse yok (29.538 bileşenden 228'i), sürekli kalınlık verisi
(Shangguan vd. 2017, 250 m) 8,5 GB ve diske sığmıyor; o yüzden kalınlık iki pay olarak.

Girdiler (iki dünyada aynı tanımla, ~0,0333° ızgarada):
  eğim (m/m), yerel yükseklik farkı (5 piksel pencere), yer şekli (yersekli.py, ayarlı), yükseklik,
  yıllık yağış ve ortalama sıcaklık, en soğuk ay, son buzul çağında buzla örtülü mü.
Model: payların logit'i girdilerin doğrusal birleşimi (kesirli lojistik, en çok olabilirlik); 20°'lik dama
tahtası bloklarla çapraz doğrulama.
"""
import numpy as np

GIRDI = ["egim", "fark", "masa", "tepe", "dag", "z", "logP", "T", "Tc", "kurak", "buz", "egim_kurak", "egim_soguk"]


def ozellik(egim, fark, sinif4, z, P, T, Tc, buz):
    """Girdi matrisi (N x len(GIRDI)); diziler aynı boyda, düz."""
    kurak = np.clip(1.0 - P / (600.0 + 40.0 * np.clip(T, 0, None)), 0, 1)   # kaba kuraklık: yağış, sıcaklığa göre eşikten az
    e = np.log1p(100 * egim)                                                # eğim yüzdesinin logu
    soguk = np.clip(-Tc / 20.0, 0, 1.5)
    X = np.stack([
        e,
        np.log10(np.maximum(fark, 1.0)),
        (sinif4 == 2).astype(np.float32), (sinif4 == 3).astype(np.float32), (sinif4 == 4).astype(np.float32),
        z / 1000.0,
        np.log10(np.maximum(P, 10.0)),
        T / 10.0,
        Tc / 10.0,
        kurak,
        buz.astype(np.float32),
        e * kurak,
        e * soguk,
    ], 1).astype(np.float64)
    return X


def lojistik_kur(X, y, w, ceza=1e-3):
    """Kesirli lojistik: y in [0,1]. Döndürür: katsayılar (sabit + GIRDI), ölçek (ortalama, sapma)."""
    from scipy.optimize import minimize
    mu = X.mean(0); sd = X.std(0) + 1e-9
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = w / w.sum()

    def f(b):
        t = Z @ b
        p = 1 / (1 + np.exp(-t))
        ll = (w * (y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))).sum()
        g = Z.T @ (w * (y - p))
        return -(ll - ceza * (b[1:] ** 2).sum()), -(g - 2 * ceza * np.concatenate([[0], b[1:]]))
    r = minimize(f, np.zeros(Z.shape[1]), jac=True, method="L-BFGS-B")
    return r.x, mu, sd


def tahmin(b, mu, sd, X):
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    return 1 / (1 + np.exp(-(Z @ b)))
