"""Seçenek B denemesi: önceden üretilen, nehirle tutarlı ayrıntı. Kübik taban + pürüz + su.json nehirlerini hafif oyma,
sonra akış gücü aşınması (örtük, Braun ve Willett 2013; m 0,5, n 1) ve yamaç yayılımı; her adımda büyük ölçek tabana sabitlenir."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/dunyam-atlas-mobil'); sys.path.insert(0, '/home/user/dunyam-atlas-mobil/su')
exec(open('/tmp/claude-0/s/eroz/proto.py').read().replace("if __name__ == '__main__':", "if False:"))
import nehir
from PIL import ImageDraw
SU = json.load(open(R + 'data/su.json'))
def nehir_cizgileri():
    for n in SU['nehirler']:
        p = n['p']; x, y = p[0], p[1]; pts = [(x / 100, y / 100)]
        for i in range(2, len(p), 2): x += p[i]; y += p[i + 1]; pts.append((x / 100, y / 100))
        yield n['k'], pts
def fbm(shape, seed, olcekler):
    rng = np.random.default_rng(seed); out = np.zeros(shape)
    for s, a in olcekler:
        g = ndimage.gaussian_filter(rng.standard_normal(shape), s); out += a * g / (g.std() + 1e-9)
    return out
def taban(lon0, lon1, lat0, lat1, ince):
    W = int((lon1 - lon0) / ince); Hh = int((lat1 - lat0) / ince)
    lon = lon0 + (np.arange(W) + .5) * ince; lat = lat1 - (np.arange(Hh) + .5) * ince
    LO, LA = np.meshgrid(lon, lat)
    tx = (LO - B[0]) / (B[2] - B[0]) * TW - .5; ty = (B[3] - LA) / (B[3] - B[1]) * TH - .5
    h = ndimage.map_coordinates(M, [ty, tx], order=3, mode='nearest')
    kara = ndimage.map_coordinates(dk[..., 0].astype(np.float32), [ty, tx], order=1) > 127
    return LO, LA, h, kara, W, Hh
def nehir_maske(lon0, lat1, ince, W, Hh, kademe_ust=4):
    im = Image.new('L', (W, Hh), 0); d = ImageDraw.Draw(im)
    for k, pts in nehir_cizgileri():
        if k > kademe_ust: continue
        d.line([((x - lon0) / ince, (lat1 - y) / ince) for x, y in pts], fill=5 - k, width=1)
    return np.array(im)
def asindir(h0, kara, LA, ince, nm, adim=60, K=2.5e-6, dt=1e4, D=0.15, sigma_lp=6.0, tohum=7):
    ny, nx = h0.shape
    dx = ince * 111320 * np.cos(np.radians(LA.mean())); dy = ince * 111320
    sd = np.sqrt(np.maximum(ndimage.gaussian_filter(h0 * h0, 12) - ndimage.gaussian_filter(h0, 12) ** 2, 0))
    kat = np.clip(sd / 250, 0, 1)
    h = h0 + kat * fbm(h0.shape, tohum, [(1.5, 25), (4, 40), (10, 60)])
    h = h - (nm > 0) * 25.0                         # nehirler hafif oyulur: akış onlara toplanır
    lp0 = ndimage.gaussian_filter(h0, sigma_lp)
    deniz = ~kara; kapali = np.zeros_like(kara); seviye = np.full(h.shape, np.nan)
    hucre = dx * dy
    for it in range(adim):
        if it % 4 == 0:
            alici, sira = nehir.yonlendir(np.where(kara, h, -1.0), deniz, seviye, kapali)
            al = alici.tolist(); sr = sira.tolist()
            # uzaklık
            ii = np.arange(ny * nx); r = alici.copy(); r[r < 0] = ii[r < 0]
            ddi = (r // nx - ii // nx) * dy; ddj = (r % nx - ii % nx) * dx
            dist = np.maximum(np.hypot(ddi, ddj), 1.0)
            A = np.full(ny * nx, hucre)
            for k in reversed(sr):
                a = al[k]
                if a >= 0: A[a] += A[k]
            F = (K * dt * np.sqrt(A) / dist * kara.ravel()).tolist()
        hf = h.ravel().tolist()
        for k in sr:
            a = al[k]
            if a >= 0: hf[k] = (hf[k] + F[k] * hf[a]) / (1 + F[k])
        h = np.array(hf).reshape(ny, nx)
        # yamaç yayılımı (açık şema)
        h = h + D * ndimage.laplace(h) * kara          # açık şema, kararlı (D <= 0,25): km ölçeğinde etkin yamaç yayılımı
        # büyük ölçek sahibin arazisine sabit
        h = h - ndimage.gaussian_filter(h, sigma_lp) + lp0
        h = np.where(kara, h, h0)
    return h, A.reshape(ny, nx)
def golge(gx, gy, abart=3.0):
    nx_, ny_ = -gx * abart, -gy * abart; nn = np.sqrt(nx_ * nx_ + ny_ * ny_ + 1)
    alt = np.radians(45); sh = 0
    for az, w in ((315, .5), (270, .2), (0, .2), (225, .1)):
        a = np.radians(az); sh = sh + w * (np.sin(alt) + np.cos(alt) * (nx_ * np.sin(a) + ny_ * np.cos(a))) / nn
    return np.clip((sh - np.sin(alt)) * 2.6, -1, 1)
def boya(h_renk, h_golge, kara, LA, ince, nm=None):
    kmx = 111.32 * np.cos(np.radians(LA)) * ince * 1000; kmy = 111.32 * ince * 1000
    g1, g2 = np.gradient(h_golge); s = golge(g2 / kmx, -g1 / kmy)[..., None]
    c = np.stack([np.interp(np.clip(h_renk, 0, 6000), AD, AR[:, k]) for k in range(3)], -1)
    c = np.where(s < 0, c * (1 + s * .85), c + (1 - c) * s * .45); c[~kara] = (.04, .09, .12)
    if nm is not None: c[nm > 0] = c[nm > 0] * .35 + np.array([.49, .70, .77]) * .65
    return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    import time
    for ad, kutu in [('mor', (12.0, 18.0, 38.5, 42.5)), ('kaynak', (-3.0, 4.0, 37.5, 42.0))]:
      for et, K, Dd in ([] if ad == 'mor' else [('b3', 3e-6, 0.03)]):
        ince = 0.033 / 4; t = time.time()
        LO, LA, h0, kara, W, Hh = taban(*kutu, ince)
        nm = nehir_maske(kutu[0], kutu[3], ince, W, Hh)
        hB, A = asindir(h0, kara, LA, ince, nm, K=K, D=Dd)
        np.savez_compressed(f'/tmp/claude-0/s/eroz/B_{ad}_{et}.npz', h=hB.astype(np.float32))
        print(ad, et, '%.0f s' % (time.time() - t), 'fark p5/p95 %.0f/%.0f m' % tuple(np.percentile((hB - h0)[kara], [5, 95])), flush=True)
        boya(h0, hB, kara, LA, ince, nm).save(f'/tmp/claude-0/s/eroz/B_{ad}_{et}.png')
        boya(h0, h0, kara, LA, ince, nm).save(f'/tmp/claude-0/s/eroz/0_{ad}.png')
