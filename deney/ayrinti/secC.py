"""Seçenek C (torch yok; klasik öğrenme): kaba biçimden ayrıntıyı öğrenen küme başına sırt regresyonu (anchored neighborhood
regression tipi, Timofte vd. 2014). Eğitim: ETOPO 30″ yama kütüphanesi (gerçek Dünya), 8 döndürme/yansıma. Girdi: 4x4 kaba
doku pikseli (ortası çıkarılmış) + ortalama; çıktı: ortadaki 2x2 kaba pikselin 8x8 ayrıntısı. 128 küme, her birine ayrı regresyon."""
import sys, numpy as np, time
from scipy.cluster.vq import kmeans2
exec(open('/tmp/claude-0/s/eroz/secB.py').read().rsplit("if __name__ == '__main__':", 1)[0])
L1 = np.load('/tmp/claude-0/s/eroz/D_kutuphane.npz'); L2 = np.load('/tmp/claude-0/s/eroz/D_kutuphane2.npz')
TAN = np.concatenate([L1['tan'], L2['tan']]).reshape(-1, 8, 8); AYR = np.concatenate([L1['ayr'], L2['ayr']])
def ornekler(tan, ayr, rng, en_cok=400000):
    X, Y = [], []
    for k in range(4):
        for f in (0, 1):
            t = np.rot90(tan, k, axes=(1, 2)); a = np.rot90(ayr, k, axes=(1, 2))
            if f: t = t[:, :, ::-1]; a = a[:, :, ::-1]
            for bi in range(0, 5, 2):
                for bj in range(0, 5, 2):
                    w = t[:, bi:bi + 4, bj:bj + 4].reshape(len(t), 16); m = w.mean(1, keepdims=True)
                    X.append(np.c_[w - m, m * 0.15]); Y.append(a[:, bi * 4 + 4:bi * 4 + 12, bj * 4 + 4:bj * 4 + 12].reshape(len(t), 64).astype(np.float32))
    X = np.concatenate(X).astype(np.float32); Y = np.concatenate(Y)
    s = rng.choice(len(X), min(en_cok, len(X)), replace=False); return X[s], Y[s]
rng = np.random.default_rng(5); t0 = time.time()
X, Y = ornekler(TAN, AYR, rng)
nrm = np.linalg.norm(X[:, :16], axis=1, keepdims=True) + 1.0
Xn = X[:, :16] / nrm
mer, et = kmeans2(Xn[:60000], 128, seed=5, minit='++')
from scipy.spatial import cKDTree
agac = cKDTree(mer); _, et = agac.query(Xn)
REG = {}
for c in range(128):
    s = et == c
    if s.sum() < 50: continue
    A = np.c_[X[s], np.ones(s.sum())]; lam = 1e2 * np.eye(A.shape[1])
    REG[c] = np.linalg.solve(A.T @ A + lam, A.T @ Y[s])
print('eğitim', len(X), 'örnek, %.0f s' % (time.time() - t0), flush=True)
# eğitimde açıklanan varyans (gerçek ayrıntının ne kadarı kaba biçimden tahmin edilebiliyor)
pred = np.zeros_like(Y)
for c, Wc in REG.items():
    s = et == c; pred[s] = np.c_[X[s], np.ones(s.sum())] @ Wc
print('açıklanan varyans %.2f' % (1 - ((Y - pred) ** 2).mean() / (Y ** 2).mean()), flush=True)
def ayrinti(h0, kara):
    ny, nx = h0.shape; out = np.zeros_like(h0); ws = np.zeros_like(h0)
    pad = np.pad(h0, 8, mode='edge'); w1 = np.sin(np.pi * (np.arange(8) + .5) / 8) ** 2; win = np.outer(w1, w1)
    for y in range(-4, ny - 4, 4):
        for x in range(-4, nx - 4, 4):
            a = pad[y + 8 - 4:y + 8 + 12, x + 8 - 4:x + 8 + 12]
            if a.shape != (16, 16): continue
            t = a.reshape(4, 4, 4, 4).mean((1, 3)).ravel(); m = t.mean(); f = np.r_[t - m, m * 0.15]
            c = int(agac.query(f[:16] / (np.linalg.norm(f[:16]) + 1.0))[1])
            if c not in REG: continue
            p = (np.r_[f, 1.0] @ REG[c]).reshape(8, 8)
            y0, x0 = max(y, 0), max(x, 0); y1, x1 = min(y + 8, ny), min(x + 8, nx)
            out[y0:y1, x0:x1] += (p * win)[y0 - y:y1 - y, x0 - x:x1 - x]; ws[y0:y1, x0:x1] += win[y0 - y:y1 - y, x0 - x:x1 - x]
    return out / np.maximum(ws, 1e-6) * kara
if __name__ == '__main__':
    for ad, kutu in [('mor', (12.0, 18.0, 38.5, 42.5)), ('kaynak', (-3.0, 4.0, 37.5, 42.0))]:
        ince = 0.033 / 4
        LO, LA, h0, kara, W, Hh = taban(*kutu, ince)
        nm = nehir_maske(kutu[0], kutu[3], ince, W, Hh)
        dh = ayrinti(h0, kara)
        print(ad, 'ayrıntı p5/p95 %.0f/%.0f m' % tuple(np.percentile(dh[kara], [5, 95])), flush=True)
        np.savez_compressed(f'/tmp/claude-0/s/eroz/C_{ad}.npz', dh=dh.astype(np.float32))
        boya(h0, h0 + dh, kara, LA, ince, nm).save(f'/tmp/claude-0/s/eroz/C_{ad}.png')
