"""Seçenek D: ETOPO 2022 30″ (gerçek Dünya) yama kütüphanesi. Her yama 32x32 (~0,93 km piksel); kaba biçimi Dünyam tabanıyla
aynı yoldan (4x4 alan ortalaması = 3,7 km doku pikseli, Gauss 0,7, kübik büyütme), ayrıntı = gerçek - kaba."""
import numpy as np, netCDF4, time
from scipy import ndimage
YOL = '/tmp/claude-0/-home-user-dunyam-atlas-mobil/62e48fa9-a02d-5a66-b4a0-1ea736c4d861/scratchpad/gercek_ham/etopo30s.nc'
P, PAD = 32, 16; Wn = P + 2 * PAD
d = netCDF4.Dataset(YOL); Z = d['z']; NY, NX = Z.shape
rng = np.random.default_rng(3)
def kaba(win):                      # (n, 64, 64) -> kaba (n, 64, 64)
    n = win.shape[0]; m = win.reshape(n, Wn // 4, 4, Wn // 4, 4).mean((2, 4))
    m = ndimage.gaussian_filter(m, (0, .7, .7))
    return ndimage.zoom(m, (1, 4, 4), order=3)
tan, ayr, bil = [], [], []
t = time.time(); BANT = 600
for r0 in range(0, NY - BANT, BANT):
    lat_ust = -90 + (r0 + BANT) / NY * 180; lat_alt = -90 + r0 / NY * 180
    if lat_alt < -56 or lat_ust > 72: continue
    z = np.asarray(Z[r0:r0 + BANT, :], np.float32)
    # aday konumlar: rastgele, karada (>= %97 kara), Grönland dışı
    ys = rng.integers(PAD, BANT - P - PAD, 4000); xs = rng.integers(PAD, NX - P - PAD, 4000)
    lon = -180 + (xs + P / 2) / NX * 360; lat = -90 + (r0 + ys + P / 2) / NY * 180
    ok = ~((lon > -75) & (lon < -10) & (lat > 59))
    win = np.stack([z[y - PAD:y + P + PAD, x - PAD:x + P + PAD] for y, x in zip(ys[ok], xs[ok])])
    kara = (win[:, PAD:-PAD, PAD:-PAD] > 0).mean((1, 2)) >= .97
    win = win[kara]
    if not len(win): continue
    k = kaba(win)[:, PAD:-PAD, PAD:-PAD]; g = win[:, PAD:-PAD, PAD:-PAD]
    sd = k.std((1, 2))
    # dağlıkları çoğalt: yükseklik farkı > 100 m olanların hepsi, düzlerin 1/4'ü
    sec = (sd > 100) | (rng.random(len(sd)) < .25)
    tan.append(k[sec].reshape(-1, P // 4, 4, P // 4, 4).mean((2, 4)).reshape(-1, 64).astype(np.float32))
    ayr.append((g - k)[sec].astype(np.float16)); bil.append(np.c_[lat[ok][kara][sec], lon[ok][kara][sec]])
    print(f'{lat_alt:.0f}..{lat_ust:.0f}: {sec.sum()} yama, toplam {sum(len(a) for a in tan)}, {time.time()-t:.0f} s', flush=True)
np.savez('/tmp/claude-0/s/eroz/D_kutuphane.npz', tan=np.concatenate(tan), ayr=np.concatenate(ayr), bil=np.concatenate(bil))
print('bitti', sum(len(a) for a in tan))
