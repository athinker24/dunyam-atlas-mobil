"""Seçenek D: Dünyam tabanının her 32x32 yaması için kaba biçimi en yakın gerçek Dünya yamasını (ETOPO 30″, 8 döndürme/yansıma)
bulur ve onun ayrıntısını (gerçek - kaba) yumuşak kenarlı pencereyle ekler; yama adımı 16, Hann penceresi toplamı sabit."""
import sys, numpy as np
from scipy.spatial import cKDTree
exec(open('/tmp/claude-0/s/eroz/secB.py').read().rsplit("if __name__ == '__main__':", 1)[0])
L1 = np.load('/tmp/claude-0/s/eroz/D_kutuphane.npz'); L2 = np.load('/tmp/claude-0/s/eroz/D_kutuphane2.npz')
TAN = np.concatenate([L1['tan'], L2['tan']]); AYR = np.concatenate([L1['ayr'], L2['ayr']])
P = 32
def donusumler(t8):            # (n, 8, 8) -> 8 dönüşüm
    out = []
    for k in range(4):
        r = np.rot90(t8, k, axes=(1, 2)); out += [r, r[:, :, ::-1]]
    return out
def donustur(a, j):            # tek yama, j = 2k + yansıma
    r = np.rot90(a, j // 2); return r[:, ::-1] if j % 2 else r
T8 = TAN.reshape(-1, 8, 8); TUM = np.concatenate([d.reshape(len(T8), 64) for d in donusumler(T8)])
ORT = TUM.mean(1, keepdims=True)
OZ = np.c_[TUM - ORT, ORT * 0.15]          # biçim + hafif yükseklik bilgisi (alçak tepe ile yüksek dağ ayrı dursun)
AGAC = cKDTree(OZ)
print('kütüphane', len(T8), 'x8', flush=True)
def ayrinti(h0, kara):
    ny, nx = h0.shape; out = np.zeros_like(h0); ws = np.zeros_like(h0)
    w1 = np.sin(np.pi * (np.arange(P) + .5) / P) ** 2; win = np.outer(w1, w1)
    ys = list(range(-8, ny - P + 8, 16)); xs = list(range(-8, nx - P + 8, 16))
    pad = np.pad(h0, 16, mode='edge'); kp = np.pad(kara, 16)
    sorgu, yer = [], []
    for y in ys:
        for x in xs:
            a = pad[y + 16:y + 16 + P, x + 16:x + 16 + P]
            t = a.reshape(8, 4, 8, 4).mean((1, 3)).ravel(); m = t.mean()
            sorgu.append(np.r_[t - m, m * 0.15]); yer.append((y, x))
    dd, ii = AGAC.query(np.array(sorgu), k=1)
    for (y, x), i in zip(yer, ii):
        n = len(T8); j = i // n; src = AYR[i % n].astype(np.float32)
        a = donustur(src, j)
        y0, x0 = max(y, 0), max(x, 0); y1, x1 = min(y + P, ny), min(x + P, nx)
        out[y0:y1, x0:x1] += (a * win)[y0 - y:y1 - y, x0 - x:x1 - x]; ws[y0:y1, x0:x1] += win[y0 - y:y1 - y, x0 - x:x1 - x]
    return out / np.maximum(ws, 1e-6) * kara, float(np.median(dd))
if __name__ == '__main__':
    for ad, kutu in [('mor', (12.0, 18.0, 38.5, 42.5)), ('kaynak', (-3.0, 4.0, 37.5, 42.0))]:
        ince = 0.033 / 4
        LO, LA, h0, kara, W, Hh = taban(*kutu, ince)
        nm = nehir_maske(kutu[0], kutu[3], ince, W, Hh)
        dh, md = ayrinti(h0, kara)
        print(ad, 'ortanca uzaklık %.0f m' % md, 'ayrıntı p5/p95 %.0f/%.0f m' % tuple(np.percentile(dh[kara], [5, 95])), flush=True)
        np.savez_compressed(f'/tmp/claude-0/s/eroz/D_{ad}.npz', dh=dh.astype(np.float32))
        boya(h0, h0 + dh, kara, LA, ince, nm).save(f'/tmp/claude-0/s/eroz/D_{ad}.png')
