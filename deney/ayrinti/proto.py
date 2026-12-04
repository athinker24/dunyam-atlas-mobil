"""Aşınma süzgeci denemesi (Johansen 2026, bevy_erosion_filter WGSL portunun numpy karşılığı, MPL-2.0).
Yakın ölçekte üç panel: bugünkü uygulama (Köppen + editör kabartması büyütülmüş), yükseklikten gölge, + süzgeç."""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, '/home/user/dunyam-atlas-mobil'); import uret
R = '/home/user/dunyam-atlas-mobil/'
TAU = 2 * np.pi
def hash2(x, y):
    kx, ky = 0.3183099, 0.3678794
    a = x * kx + ky; b = y * ky + kx
    t = a * b * (a + b)
    return -1 + 2 * np.modf(16 * kx * np.modf(t)[0])[0], -1 + 2 * np.modf(16 * ky * np.modf(t)[0])[0]
def fract(v): return v - np.floor(v)
def hash2f(x, y):
    kx, ky = 0.3183099, 0.3678794
    a = x * kx + ky; b = y * ky + kx; t = fract(a * b * (a + b))
    return -1 + 2 * fract(16 * kx * t), -1 + 2 * fract(16 * ky * t)
def phacelle(px, py, dx, dy, freq, off, norm):
    sx, sy = -dy * freq * TAU, dx * freq * TAU
    off = off * TAU
    ix, iy = np.floor(px), np.floor(py); fx, fy = px - ix, py - iy
    cx = np.zeros_like(px); cy = np.zeros_like(px); ws = np.zeros_like(px)
    for i in range(-1, 3):
        for j in range(-1, 3):
            hx, hy = hash2f(ix + i, iy + j)
            vx = fx - i - hx * .5; vy = fy - j - hy * .5
            w = np.maximum(0, np.exp(-(vx * vx + vy * vy) * 2) - 0.01111)
            ws += w; wi = vx * sx + vy * sy + off
            cx += np.cos(wi) * w; cy += np.sin(wi) * w
    cx /= ws; cy /= ws
    mag = np.maximum(1 - norm, np.sqrt(cx * cx + cy * cy))
    return cx / mag, cy / mag, sx, sy
def ease_out(t): v = 1 - np.clip(t, 0, 1); return 1 - v * v
def smooth_start(t, s): s = np.maximum(s, 1e-6); return np.where(t >= s, t - .5 * s, .5 * t * t / s)
def pow_inv(t, p): return 1 - (1 - np.clip(t, 0, 1)) ** p
P = dict(scale=.15, strength=.22, gully=.5, detail=1.5, rounding=(.1, 0., .1, 2.), onset=(1.25, 1.25, 2.8, 1.5),
         assumed=(.7, 1.), cell=.7, norm=.5, octaves=5, lac=2., gain=.5)
def erosion(px, py, h, gx, gy, fade, p=P, yx=None, yy=None, kat=1.0):
    strength = p['strength'] * p['scale'] * kat; fade = np.clip(fade, -1, 1)
    H, GX, GY = h.copy(), gx.copy(), gy.copy()
    freq = 1 / (p['scale'] * p['cell'])
    sl = np.maximum(np.hypot(gx, gy), 1e-10)
    r = p['rounding']; o = p['onset']
    rin = (r[1] + (r[0] - r[1]) * np.clip(fade + .5, 0, 1)) * r[2]
    mask = ease_out(smooth_start(sl * o[0], rin * o[0]))
    if yx is None: yx, yy = gx, gy
    yl = np.maximum(np.hypot(yx, yy), 1e-10)
    gsx = yx + (yx / yl * p['assumed'][0] - yx) * p['assumed'][1]
    gsy = yy + (yy / yl * p['assumed'][0] - yy) * p['assumed'][1]
    rm = 1.
    for _ in range(p['octaves']):
        l = np.maximum(np.hypot(gsx, gsy), 1e-10)
        cx, cy, sx, sy = phacelle(px * freq, py * freq, gsx / l, gsy / l, p['cell'], .25, p['norm'])
        zx, zy = -sx * freq, -sy * freq
        sloping = np.abs(cy); sg = np.sign(cy)
        gsx += sg * zx * strength * p['gully']; gsy += sg * zy * strength * p['gully']
        oh, ox, oy = cx, cy * zx, cy * zy
        fh = fade + (oh * p['gully'] - fade) * mask
        fx_ = ox * p['gully'] * mask; fy_ = oy * p['gully'] * mask
        H += fh * strength; GX += fx_ * strength; GY += fy_ * strength
        fade = fh
        ro = (r[1] + (r[0] - r[1]) * np.clip(cx + .5, 0, 1)) * rm
        nm = ease_out(smooth_start(sloping * o[1], ro * o[1]))
        mask = pow_inv(mask, p['detail']) * nm
        strength *= p['gain']; freq *= p['lac']; rm *= r[3]
    return H - h, GX - gx, GY - gy

d = json.load(open(R + 'data/atlas.json'))['data']['regions']['global']; B = d['bounds']; UST = d['doku']['yukseklik_ust']
yk = np.array(Image.open(R + 'data/yukseklik.png')).astype(np.float32)
dk = np.array(Image.open(R + 'data/doku.png')); kab = np.array(Image.open(R + 'data/kabartma_bir.jpg')).astype(np.float32) / 255
TH, TW = yk.shape
M = ndimage.gaussian_filter((yk / 255) ** 2 * UST, .7)
pal = np.zeros((256, 3))
for k, (ad, rgb, _) in uret.LEG.items(): pal[k] = rgb
pal /= 255
U_KM, H_M = 100.0, 10000.0          # yatay birim 100 km, yükseklik birimi 10 km: eğim 1 = %10

def bolge(lon0, lon1, lat0, lat1, ince, p=P, abart=2.0):
    W = int((lon1 - lon0) / ince); Hh = int((lat1 - lat0) / ince)
    lon = lon0 + (np.arange(W) + .5) * ince; lat = lat1 - (np.arange(Hh) + .5) * ince
    LO, LA = np.meshgrid(lon, lat)
    tx = (LO - B[0]) / (B[2] - B[0]) * TW - .5; ty = (B[3] - LA) / (B[3] - B[1]) * TH - .5
    h = ndimage.map_coordinates(M, [ty, tx], order=3, mode='nearest')
    kara = ndimage.map_coordinates(dk[..., 0].astype(np.float32), [ty, tx], order=1) > 127
    kod = dk[np.clip(np.round(ty).astype(int), 0, TH - 1), np.clip(np.round(tx).astype(int), 0, TW - 1), 2]
    kb = ndimage.map_coordinates(kab, [ty, tx], order=1)
    kmx = 111.32 * np.cos(np.radians(LA)) * ince; kmy = 111.32 * ince
    gy_m, gx_m = np.gradient(h); gx_m = gx_m / (kmx * 1000); gy_m = -gy_m / (kmy * 1000)    # m/m, y kuzeye
    # süzgeç birimleri
    px = LO * 111.32 * np.cos(np.radians(LA)) / U_KM; py = LA * 111.32 / U_KM
    hu = h / H_M; gxu = gx_m * U_KM * 1000 / H_M; gyu = gy_m * U_KM * 1000 / H_M
    dh, dgx, dgy = erosion(px, py, hu, gxu, gyu, np.clip(hu / 0.25 - 1, -1, 1), p)
    dgx = dgx * H_M / (U_KM * 1000); dgy = dgy * H_M / (U_KM * 1000)
    def golge(gx, gy):
        nx, ny = -gx * abart, -gy * abart; nn = np.sqrt(nx * nx + ny * ny + 1)
        alt = np.radians(45); sh = 0
        for az, w in ((315, .5), (270, .2), (0, .2), (225, .1)):
            a = np.radians(az); sh = sh + w * (np.sin(alt) + np.cos(alt) * (nx * np.sin(a) + ny * np.cos(a))) / nn
        return np.clip((sh - np.sin(alt)) * 2.6, -1, 1)
    def boya(s, ka=.8):
        c = pal[kod].copy(); s = s[..., None]
        c = np.where(s < 0, c * (1 + ka * s * .85), c + (1 - c) * ka * s * .45)
        c[~kara] = (.04, .09, .12); return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    bugun = boya((kb - .5) * 2)
    duz = boya(golge(gx_m, gy_m))
    ayr = boya(golge(gx_m + dgx, gy_m + dgy))
    return bugun, duz, ayr, dh * H_M

if __name__ == '__main__':
    out = sys.argv[1]
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    for ad, kutu in [('mor', (13.0, 17.0, 39.0, 42.0)), ('kaynak', (-2.0, 3.0, 38.5, 42.0))]:
        a, b, c, dh = bolge(*kutu, ince=0.033 / 6)
        print(ad, a.size, 'eklenen yukseklik m: p5 %.0f p50 %.0f p95 %.0f' % tuple(np.percentile(dh, [5, 50, 95])))
        pan = []
        for im, t in [(a, 'bugün (editör kabartması büyütülmüş)'), (b, 'yükseklikten gölge'), (c, '+ aşınma süzgeci')]:
            G = Image.new('RGB', (im.width, im.height + 36), (11, 14, 17)); G.paste(im, (0, 36)); ImageDraw.Draw(G).text((8, 6), t, fill=(230, 200, 140), font=fb); pan.append(G)
        T = Image.new('RGB', (sum(p.width for p in pan) + 16, pan[0].height), (0, 0, 0)); x = 0
        for p_ in pan: T.paste(p_, (x, 0)); x += p_.width + 8
        T.save(f'{out}/ayrinti_{ad}.png')

ARAZI = [(0, "#3c6446"), (200, "#557a4a"), (500, "#7d8a52"), (900, "#9c9160"), (1500, "#a3815c"),
         (2500, "#8a6a55"), (3500, "#827a74"), (4500, "#aeb0b0"), (6000, "#e6e8e8")]
AD = np.array([a for a, _ in ARAZI], float); AR = np.array([[int(c[i:i+2], 16) for i in (1, 3, 5)] for _, c in ARAZI], float) / 255
def tara(lon0, lon1, lat0, lat1, ince, secenek, abart=3.0):
    W = int((lon1 - lon0) / ince); Hh = int((lat1 - lat0) / ince)
    lon = lon0 + (np.arange(W) + .5) * ince; lat = lat1 - (np.arange(Hh) + .5) * ince
    LO, LA = np.meshgrid(lon, lat)
    tx = (LO - B[0]) / (B[2] - B[0]) * TW - .5; ty = (B[3] - LA) / (B[3] - B[1]) * TH - .5
    h = ndimage.map_coordinates(M, [ty, tx], order=3, mode='nearest')
    kara = ndimage.map_coordinates(dk[..., 0].astype(np.float32), [ty, tx], order=1) > 127
    kmx = 111.32 * np.cos(np.radians(LA)) * ince; kmy = 111.32 * ince
    gy_m, gx_m = np.gradient(h); gx_m = gx_m / (kmx * 1000); gy_m = -gy_m / (kmy * 1000)
    px = LO * 111.32 * np.cos(np.radians(LA)) / U_KM; py = LA * 111.32 / U_KM
    hu = h / H_M; gxu = gx_m * U_KM * 1000 / H_M; gyu = gy_m * U_KM * 1000 / H_M
    def golge(gx, gy):
        nx, ny = -gx * abart, -gy * abart; nn = np.sqrt(nx * nx + ny * ny + 1)
        alt = np.radians(45); sh = 0
        for az, w in ((315, .5), (270, .2), (0, .2), (225, .1)):
            a = np.radians(az); sh = sh + w * (np.sin(alt) + np.cos(alt) * (nx * np.sin(a) + ny * np.cos(a))) / nn
        return np.clip((sh - np.sin(alt)) * 2.6, -1, 1)
    def boya(hh, s):
        c = np.stack([np.interp(np.clip(hh, 0, 6000), AD, AR[:, k]) for k in range(3)], -1); s = s[..., None]
        c = np.where(s < 0, c * (1 + s * .85), c + (1 - c) * s * .45); c[~kara] = (.04, .09, .12)
        return Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
    out = [('ayrıntısız', boya(h, golge(gx_m, gy_m)))]
    tex = (B[2] - B[0]) / TW / ince          # bir doku pikseli kaç örnek
    for ad, p in secenek:
        q = dict(P); q.update(p); yum = q.pop('yon', 0); rel = q.pop('rel', 0)
        yx, yy = (ndimage.gaussian_filter(gxu, yum * tex), ndimage.gaussian_filter(gyu, yum * tex)) if yum else (None, None)
        kat = 1.0
        if rel:
            sd = np.sqrt(np.maximum(ndimage.gaussian_filter(h * h, 3 * tex) - ndimage.gaussian_filter(h, 3 * tex) ** 2, 0))
            kat = np.clip(sd / rel, 0, 1)
        dh, dgx, dgy = erosion(px, py, hu, gxu, gyu, np.clip(hu / 0.25 - 1, -1, 1), q, yx, yy, kat)
        hh = h + dh * H_M                      # gölge süzülmüş yüksekliğin sayısal eğiminden (analitik türev yaklaşık)
        g1, g2 = np.gradient(hh); out.append((ad, boya(h, golge(g2 / (kmx * 1000), -g1 / (kmy * 1000)))))
    return out
def izgara(paneller, yol, sutun=2):
    fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    w, h = paneller[0][1].size; satir = (len(paneller) + sutun - 1) // sutun
    G = Image.new('RGB', (sutun * (w + 8), satir * (h + 40)), (0, 0, 0))
    for k, (t, im) in enumerate(paneller):
        x, y = (k % sutun) * (w + 8), (k // sutun) * (h + 40)
        G.paste(im, (x, y + 32)); ImageDraw.Draw(G).text((x + 6, y + 6), t, fill=(230, 200, 140), font=fb)
    G.save(yol)
