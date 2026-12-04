import sys, numpy as np
exec(open('/tmp/claude-0/s/eroz/secB.py').read().rsplit("if __name__ == '__main__':", 1)[0])
from PIL import ImageFont
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
def A_yap(LO, LA, h0, kara, ince):
    kmx = 111.32 * np.cos(np.radians(LA)) * ince; kmy = 111.32 * ince
    gy_m, gx_m = np.gradient(h0); gx_m = gx_m / (kmx * 1000); gy_m = -gy_m / (kmy * 1000)
    px = LO * 111.32 * np.cos(np.radians(LA)) / U_KM; py = LA * 111.32 / U_KM
    hu = h0 / H_M; gxu = gx_m * U_KM * 1000 / H_M; gyu = gy_m * U_KM * 1000 / H_M
    tex = (B[2] - B[0]) / TW / ince
    sd = np.sqrt(np.maximum(ndimage.gaussian_filter(h0 * h0, 3 * tex) - ndimage.gaussian_filter(h0, 3 * tex) ** 2, 0))
    q = dict(P); q.update(scale=.3, octaves=6)
    dh, _, _ = erosion(px, py, hu, gxu, gyu, np.clip(hu / 0.25 - 1, -1, 1), q, None, None, np.clip(sd / 250, 0, 1))
    return h0 + dh * H_M
ADLAR = [('0', 'Bugün (ayrıntısız)', 'kübik büyütülmüş 3,7 km doku'),
         ('A', 'A: aşınma süzgeci', 'çizim anında, nehir bilmez'),
         ('B', 'B: akış gücü aşınması', 'önceden, nehirlere bağlı drenaj'),
         ('C', 'C: öğrenmeli regresyon', 'ETOPO 30″ ile eğitilmiş, numpy'),
         ('D', 'D: gerçek Dünya yamaları', 'ETOPO 30″ en yakın yama ayrıntısı')]
for ad, kutu in [('mor', (12.0, 18.0, 38.5, 42.5)), ('kaynak', (-3.0, 4.0, 37.5, 42.0))]:
    ince = 0.033 / 4
    LO, LA, h0, kara, W, Hh = taban(*kutu, ince)
    nm = nehir_maske(kutu[0], kutu[3], ince, W, Hh)
    H = {'0': h0, 'A': A_yap(LO, LA, h0, kara, ince),
         'B': np.load(f'/tmp/claude-0/s/eroz/B_{ad}_b3.npz')['h'] if ad == 'kaynak' else np.load(f'/tmp/claude-0/s/eroz/B_{ad}_b3.npz')['h'],
         'C': h0 + np.load(f'/tmp/claude-0/s/eroz/C_{ad}.npz')['dh'], 'D': h0 + np.load(f'/tmp/claude-0/s/eroz/D_{ad}.npz')['dh']}
    pan = []
    for k, t, alt in ADLAR:
        im = boya(h0, H[k], kara, LA, ince, nm)
        G = Image.new('RGB', (im.width, im.height + 58), (11, 14, 17)); G.paste(im, (0, 58)); d = ImageDraw.Draw(G)
        d.text((8, 4), t, fill=(230, 200, 140), font=fb); d.text((8, 32), alt, fill=(185, 190, 195), font=fs); pan.append(G)
    w, h = pan[0].size; T = Image.new('RGB', (2 * w + 8, 3 * h + 16), (0, 0, 0))
    for i, p in enumerate(pan): T.paste(p, ((i % 2) * (w + 8), (i // 2) * (h + 8)))
    T.save(f'/tmp/claude-0/-home-user-dunyam-atlas-mobil/62e48fa9-a02d-5a66-b4a0-1ea736c4d861/scratchpad/secenek_{ad}.png'); print(ad, T.size)
