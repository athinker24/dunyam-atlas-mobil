# -*- coding: utf-8 -*-
"""Yüzey okyanus akıntısı alanı: rüzgârdan, gezegen çapında tek kural.

Uygulamanın Dolaşım > Akıntı gösterimi için (Gerçek Dünya'daki şamandıra
akıntılarının karşılığı). Motorun sıcaklık hesabına GİRMEZ: deniz sıcaklığını
hâlâ elle çizilen akıntılar (girdi/dunyam.currents.json) belirler.

Yüzey akıntısı iki parçanın toplamı:

  1. Rüzgârın sürdüğü jir dolaşımı (Stommel 1948). Rüzgâr gerilmesinin
     rotasyoneli, Coriolis'in enlemle değişimi (beta) ve tabanda sürtünme
     dengelenir:  r ∇²Ψ + β ∂Ψ/∂x = rot(τ)/ρ  (Ψ: taşınım akım fonksiyonu,
     m³/s; her kıyıda Ψ = 0). Çözüm havzanın gerçek kıyı geometrisinde
     alınır; kuzeye ya da güneye akan dar ve hızlı batı kenarı akıntısı
     (Golfstrim gibi) ile geniş ve yavaş iç akış KENDİLİĞİNDEN çıkar, hiçbir
     akıntı yeri elle verilmez. Taşınım, etkin bir derinliğe (H) bölünerek
     yüzey hızına çevrilir. Sınırlar: adalar etrafındaki net dolaşım çözülmez
     (her kıyıda Ψ = 0), bu yüzden kıtalar arasından geçen kuşak akıntıları
     (Antarktika Çevresi gibi) yalnız rüzgâr sürüklenmesinden gelir.
  2. Ekman sürüklenmesi: yüzey suyu rüzgârın hızının küçük bir kesriyle,
     kuzey yarımkürede rüzgârın 45° sağına (güneyde soluna) akar; ekvatorda
     Coriolis kaybolduğu için açı sıfıra iner ve su rüzgârla aynı yöne gider
     (alizelerin batıya sürdüğü ekvator akıntıları).

Üstüne elle çizilen akıntılar (elle_akintilar) ve durağan girdaplar (girdaplar) eklenir;
en son kiyiya_uydur alanın kıyıdan geçen ve ıraksayan kısmını atar (akım kıyı boyunca döner).

Üç katsayı (Ekman kesri, etkin derinlik, batı kenarı genişliği) gerçek
Dünya'da ayarlandı: NCEP rüzgârıyla hesaplanan alan Küresel Sürüklenen
Şamandıra Programı'nın aylık iklimsel akıntısıyla karşılaştırıldı
(`akinti_kiyas.py`, sonuçlar `uretim/iklim/README.md`).
"""
from __future__ import annotations

import numpy as np

RHO_HAVA = 1.22      # kg/m³
RHO_SU = 1025.0      # kg/m³
CD = 1.3e-3          # yüzey sürüklenme katsayısı (Large ve Pond 1981 mertebesi)

# Gerçek Dünya'da ayarlanan katsayılar (akinti_kiyas.py)
VARSAYILAN = {
    "ekman": 0.015,      # Ekman yüzey hızı / rüzgâr hızı
    "ekman_enlem": 5.0,  # açının 45°'ye yaklaştığı enlem ölçeği (tanh)
    "ekvator": 4.0,      # ekvatorda Ekman kesrinin ek çarpanı (f → 0: sürüklenme güçlenir), Gauss ölçeği 6°
    "derinlik": 120.0,   # m: jir taşınımını yüzey hızına çeviren etkin derinlik
    "delta_km": 80.0,    # Stommel batı kenarı genişliği r/β (en az ~1 hücre)
    "kutup": 80.0,       # bu enlemin ötesi jir çözümünde kara sayılır (ızgara daralması)
}


def _rot(tx, ty, lat, dlon_r, dlat_r, R, wraps):
    """Küre üzerinde rotasyonel: (1/(R cosφ)) [∂τy/∂λ − ∂(τx cosφ)/∂φ]. Satırlar kuzeyden güneye."""
    cs = np.cos(np.radians(lat))[:, None]
    if wraps:
        dty = (np.roll(ty, -1, -1) - np.roll(ty, 1, -1)) / (2 * dlon_r)
    else:
        dty = np.gradient(ty, dlon_r, axis=-1)
    # satir indeksi arttikca enlem azalir: d/dφ = -d/dsatir
    dtx = -np.gradient(tx * cs, dlat_r, axis=-2)
    return (dty - dtx) / (R * np.maximum(cs, 0.05))


def _stommel_matris(deniz, lat, dlon_r, dlat_r, R, beta, delta_m, wraps):
    """r∇²Ψ + βΨx operatörü (deniz hücreleri, kıyıda Ψ = 0). Merkezi fark."""
    from scipy import sparse
    ny, nx = deniz.shape
    no = -np.ones(deniz.shape, int)
    idx = np.flatnonzero(deniz.ravel())
    no.ravel()[idx] = np.arange(idx.size)
    cs = np.cos(np.radians(lat))
    satir, sutun, deger = [], [], []
    iy, ix = np.divmod(idx, nx)
    dx = R * cs[iy] * dlon_r
    dy = R * dlat_r
    b = beta[iy]
    # batı kenarı genişliği en az 1.2 hücre: merkezi fark kararlı kalsın
    d = np.maximum(delta_m, 1.2 * np.maximum(dx, dy))
    r = np.abs(b) * d
    k = np.arange(idx.size)
    satir.append(k); sutun.append(k); deger.append(-2 * r / dx**2 - 2 * r / dy**2)

    def kom(jy, jx, w):
        if wraps:
            jx = jx % nx
            ok = (jy >= 0) & (jy < ny)
        else:
            ok = (jy >= 0) & (jy < ny) & (jx >= 0) & (jx < nx)
        j = np.full(k.shape, -1)
        j[ok] = no[jy[ok], jx[ok]]
        m = j >= 0                                  # kara komşu: Ψ = 0, katkı yok
        satir.append(k[m]); sutun.append(j[m]); deger.append(w[m])

    kom(iy, ix + 1, r / dx**2 + b / (2 * dx))       # doğu
    kom(iy, ix - 1, r / dx**2 - b / (2 * dx))       # batı
    kom(iy - 1, ix, r / dy**2)                      # kuzey
    kom(iy + 1, ix, r / dy**2)                      # güney
    A = sparse.csr_matrix((np.concatenate(deger), (np.concatenate(satir), np.concatenate(sutun))),
                          shape=(idx.size, idx.size))
    return A, idx


def yuzey_akinti(u, v, kara, lat, lon, omega, R, wraps, isaret=1, prm=None):
    """u, v: (ay, ny, nx) yüzey rüzgârı m/s; kara: (ny, nx) bool; lat, lon:
    hücre merkezleri (lat kuzeyden güneye azalan). Dönüş: (us, vs) m/s, karada 0.
    isaret: gezegenin dönüş yönü (+1 Dünya gibi)."""
    from scipy.sparse.linalg import splu
    p = dict(VARSAYILAN, **(prm or {}))
    u = np.asarray(u, float); v = np.asarray(v, float)
    ny, nx = kara.shape
    dlon_r = np.radians(abs(lon[1] - lon[0])); dlat_r = np.radians(abs(lat[1] - lat[0]))
    # ters dönen gezegende f ve β işaret değiştirir: batı kenarı akıntısı doğu kıyıya geçer
    beta = isaret * 2 * omega * np.cos(np.radians(lat)) / R
    deniz = ~kara & (np.abs(lat)[:, None] < p["kutup"])
    A, idx = _stommel_matris(deniz, lat, dlon_r, dlat_r, R, beta, p["delta_km"] * 1e3, wraps)
    lu = splu(A.tocsc())

    W = np.hypot(u, v)
    tx, ty = RHO_HAVA * CD * W * u, RHO_HAVA * CD * W * v
    rot = _rot(tx, ty, lat, dlon_r, dlat_r, R, wraps) / RHO_SU
    cs = np.cos(np.radians(lat))[:, None]
    us = np.zeros_like(u); vs = np.zeros_like(v)
    # Ekman: kuzeyde sağa (saat yönü, negatif açı), ekvatorda 0
    aci = -np.radians(45.0) * np.tanh(lat / p["ekman_enlem"])[:, None] * isaret
    ca, sa = np.cos(aci), np.sin(aci)
    ek = p["ekman"] * (1 + p["ekvator"] * np.exp(-(lat / 6.0) ** 2))[:, None]
    for m in range(u.shape[0]):
        psi = np.zeros((ny, nx))
        psi.ravel()[idx] = lu.solve(rot[m].ravel()[idx])
        # taşınım: U = -∂Ψ/∂y, V = ∂Ψ/∂x  (y kuzey+, satır güneye arttığı için işaret döner)
        if wraps:
            dpx = (np.roll(psi, -1, -1) - np.roll(psi, 1, -1)) / (2 * dlon_r)
        else:
            dpx = np.gradient(psi, dlon_r, axis=-1)
        dpy = -np.gradient(psi, dlat_r, axis=-2)
        Ut = -dpy / R
        Vt = dpx / (R * np.maximum(cs, 0.05))
        ug, vg = Ut / p["derinlik"], Vt / p["derinlik"]
        ue = ek * (ca * u[m] - sa * v[m])
        ve = ek * (sa * u[m] + ca * v[m])
        us[m] = np.where(kara, 0.0, ug + ue)
        vs[m] = np.where(kara, 0.0, vg + ve)
    return us, vs


def _egri(pts, S=8):
    """Yolun uygulamada çizildiği Catmull-Rom eğrisi (uygulama/app.js akinYol ile aynı), S ara nokta/parça."""
    p = np.asarray(pts, float); n = len(p); out = []
    for i in range(n - 1):
        a0, a1, a2, a3 = p[max(0, i - 1)], p[i], p[i + 1], p[min(n - 1, i + 2)]
        c1, c2 = a1 + (a2 - a0) / 6, a2 - (a3 - a1) / 6
        for k in range(S):
            t = k / S; u = 1 - t
            out.append(u**3 * a1 + 3 * u * u * t * c1 + 3 * u * t * t * c2 + t**3 * a2)
    out.append(p[-1])
    return np.array(out)


def yumusat(us, vs, kara, sigma=1.0):
    """Alanı denizde Gauss ile yumuşatır (kara hücreleri ağırlığa girmez): tek hücrelik kıyı
    sıçramaları ve parça köşeleri parçacık izinde kırık çizgi yapmasın."""
    from scipy import ndimage
    d = (~kara).astype(float)
    n = ndimage.gaussian_filter(d, sigma, mode=("nearest", "wrap"))
    f = lambda a: np.where(kara, 0.0, ndimage.gaussian_filter(a * d, sigma, mode=("nearest", "wrap")) / np.maximum(n, 1e-6))
    return np.stack([f(a) for a in us]), np.stack([f(a) for a in vs])


def elle_akintilar(us, vs, kara, lat, lon, akintilar, R_km, wraps):
    """Sahibin elle çizdiği akıntılar (girdi/dunyam.currents.json) alana işlenir:
    hızı tanımlı (speed_cm_s) her akıntı kendi yolu boyunca, motorun sıcaklık
    desenindeki ağırlıkla (taper · exp(-(d/genişlik)²)) alanın yerini alır.
    Yön, yolun uygulamada çizildiği yumuşak eğriden; parçaların katkısı ağırlıklı
    ortalamayla birleşir (köşede yön sıçramaz). Hızı olmayan girişler (yükselim,
    mevsimsel genlik) akış değildir, işlenmez."""
    from motor.temperature import _segment_distance_km
    lon2 = np.broadcast_to(lon[None, :], kara.shape); lat2 = np.broadcast_to(lat[:, None], kara.shape)
    top_w = np.zeros(kara.shape); eu = np.zeros(kara.shape); ev = np.zeros(kara.shape); en = np.zeros(kara.shape)
    for c in akintilar:
        if c.get("speed_cm_s") is None:
            continue
        pts = _egri(c["path"]); w = float(c["width_km"]); hz = float(c["speed_cm_s"]) / 100
        taper = np.asarray(c.get("taper", [1.0, 1.0]), float)
        lens = [_segment_distance_km(lon2[:1, :1], lat2[:1, :1], pts[i], pts[i + 1], wraps, R_km)[2] for i in range(len(pts) - 1)]
        cum = np.concatenate([[0.0], np.cumsum(lens)]); top = max(cum[-1], 1e-9)
        for i in range(len(pts) - 1):
            if lens[i] < 1e-6:
                continue
            d, t, _ = _segment_distance_km(lon2, lat2, pts[i], pts[i + 1], wraps, R_km)
            a = np.interp((cum[i] + t * lens[i]) / top, np.linspace(0, 1, taper.size), taper) * np.exp(-((d / w) ** 2))
            dl = (pts[i + 1][0] - pts[i][0] + 180) % 360 - 180 if wraps else pts[i + 1][0] - pts[i][0]
            tx = dl * np.cos(np.radians((pts[i][1] + pts[i + 1][1]) / 2)); ty = pts[i + 1][1] - pts[i][1]
            n = np.hypot(tx, ty) or 1.0
            # yakin parcalar baskin: ortalama agirligi a^4 (en yakin parcanin yonu, komsulariyla yumusak gecis)
            q = a ** 4
            top_w += q; eu += q * hz * tx / n; ev += q * hz * ty / n
            en = np.maximum(en, a)
    m = top_w > 1e-12
    eu = np.where(m, eu / np.maximum(top_w, 1e-12), 0.0); ev = np.where(m, ev / np.maximum(top_w, 1e-12), 0.0)
    agirlik = np.where(kara, 0.0, en)
    return us * (1 - agirlik) + eu * agirlik, vs * (1 - agirlik) + ev * agirlik


# Girdap (orta ölçekli) bileşeni: gerçek Dünya'da şamandıra iklim akıntısının 2°'den küçük ölçekli
# kalıntısının karekök ortalama hızı, büyük ölçekli (2° Gauss) akımın hızıyla neredeyse doğrusal
# artar: L 2.5 cm/s'de 5.7, 7.5'te 7.8, 15'te 11.1, 30'da 19.1, 60'ta 33.2 cm/s  ->  ≈ 4 + 0.5·L
# (akinti_kiyas.py girdap). Kural bütün denizlerde aynı; girdapların YERİ belirlenimci bir
# gürültüden gelir (fiziksel bir konum iddiası yok, VARSAYIM), şiddeti ve boyu bu ölçümden.
GIRDAP = {"taban": 0.04, "egim": 0.5, "olcek_km": 180.0, "tohum": 7}


def _deniz_gauss(a, d, sigma):
    from scipy import ndimage
    n = ndimage.gaussian_filter(d, sigma, mode=("nearest", "wrap"))
    return ndimage.gaussian_filter(a * d, sigma, mode=("nearest", "wrap")) / np.maximum(n, 1e-6)


def girdaplar(us, vs, kara, lat, R, dlat_r, wraps, prm=None):
    """Durağan orta ölçekli girdaplar: akım fonksiyonu süzülmüş beyaz gürültü (ölçek olcek_km),
    hızı yerel büyük ölçekli akımın hızına göre (taban + egim·L). Aylar aynı girdabı taşır
    (iklimsel ortalamada kalan girdaplar gibi). Kıyıya uyum sonra kiyiya_uydur ile."""
    from scipy import ndimage
    p = dict(GIRDAP, **(prm or {}))
    ny, nx = kara.shape
    d = (~kara).astype(float)
    hucre_km = R * dlat_r / 1e3
    s = p["olcek_km"] / hucre_km
    rng = np.random.default_rng(p["tohum"])
    # km cinsinden eş yönlü: doğu-batı süzgeci her satırda 1/cos(enlem) kat geniş
    cs = np.maximum(np.cos(np.radians(lat)), 0.05)
    psi = rng.standard_normal((ny, nx))
    for i in range(ny):
        psi[i] = ndimage.gaussian_filter1d(psi[i], min(s / cs[i], nx / 6), mode="wrap" if wraps else "nearest")
    psi = ndimage.gaussian_filter1d(psi, s, axis=0, mode="nearest")
    # birim hızlı girdap alanı (km cinsinden rotasyonel; boyut önemsiz, sonra ölçeklenir)
    gu = np.gradient(psi, axis=0)           # satır güneye artar: u = -∂ψ/∂y = +∂ψ/∂satır
    gv = ((np.roll(psi, -1, 1) - np.roll(psi, 1, 1)) / 2 if wraps else np.gradient(psi, axis=1)) / cs[:, None]
    rms = np.sqrt(((gu ** 2 + gv ** 2) * d).sum() / d.sum())
    gu, gv = gu / rms, gv / rms
    # yerel büyük ölçekli hız: yıllık ortalama alanın 2° Gauss'u (ölçüm de böyle yapıldı)
    s2 = np.radians(2.0) / dlat_r
    L = np.hypot(_deniz_gauss(us.mean(0), d, s2), _deniz_gauss(vs.mean(0), d, s2))
    A = np.where(kara, 0.0, p["taban"] + p["egim"] * L)
    return us + A * gu, vs + A * gv


def kiyiya_uydur(us, vs, kara, lat, dlon_r, dlat_r, wraps, kutup=89.0):
    """Alanın kıyıdan geçen ve ıraksayan kısmını atar (Helmholtz izdüşümü, kıyıda akış sıfır):
    akım kıyıya çarpıp kaybolmaz, kıyı boyunca döner. Yüz hızları hücre ortalarından; ∇²φ = ∇·u
    (kıyıda ∂φ/∂n = 0) çözülür, u − ∇φ hücre ortasına geri ortalanır."""
    from scipy import sparse
    from scipy.sparse.linalg import splu
    ny, nx = kara.shape
    deniz = ~kara & (np.abs(lat)[:, None] < kutup)
    cs = np.cos(np.radians(lat))
    lat_k = lat + np.degrees(dlat_r) / 2          # her satırın kuzey yüzü
    cs_k = np.cos(np.radians(lat_k))
    dy = dlat_r                                     # R çarpanı her yerde sadeleşir (R = 1)
    dx = cs * dlon_r
    alan = cs * dlon_r * dlat_r
    # yüz maskeleri: doğu yüzü (i, j)|(i, j+1); kuzey yüzü (i-1, j)|(i, j)
    dog = deniz & (np.roll(deniz, -1, 1) if wraps else np.pad(deniz[:, 1:], ((0, 0), (0, 1))))
    kuz = deniz & np.pad(deniz[:-1], ((1, 0), (0, 0)))
    no = -np.ones((ny, nx), int); idx = np.flatnonzero(deniz.ravel()); no.ravel()[idx] = np.arange(idx.size)
    iy, ix = np.divmod(idx, nx)
    sat, sut, deg = [], [], []
    # doğu yüzü katsayısı: uzunluk dy / mesafe dx ; kuzey yüzü: uzunluk cs_k dlon / mesafe dy
    ke = dy / dx; kn = cs_k * dlon_r / dy
    def bag(maske, ia, ja, ib, jb, k):
        a = no[ia, ja]; b = no[ib, jb]
        sat.extend([a, b, a, b]); sut.extend([b, a, a, b]); deg.extend([k, k, -k, -k])
    yy, xx = np.nonzero(dog)
    bag(dog, yy, xx, yy, (xx + 1) % nx, ke[yy])
    yy, xx = np.nonzero(kuz)
    bag(kuz, yy, xx, yy - 1, xx, kn[yy])
    L = sparse.csr_matrix((np.concatenate(deg), (np.concatenate(sat), np.concatenate(sut))), shape=(idx.size, idx.size))
    eps = 1e-9 * np.abs(L.diagonal()).max()
    lu = splu((L - eps * sparse.identity(idx.size)).tocsc())
    cikU = np.zeros_like(us); cikV = np.zeros_like(vs)
    for m in range(us.shape[0]):
        u, v = np.where(deniz, us[m], 0.0), np.where(deniz, vs[m], 0.0)
        ue = np.where(dog, (u + np.roll(u, -1, 1)) / 2, 0.0)              # doğu yüzü
        vn = np.where(kuz, (v + np.pad(v[:-1], ((1, 0), (0, 0)))) / 2, 0.0)  # kuzey yüzü
        # akı (alan çarpılmış ıraksama): doğu − batı + kuzey − güney
        aki = ue * dy - np.roll(ue, 1, 1) * dy + vn * cs_k[:, None] * dlon_r \
            - np.pad(vn[1:], ((0, 1), (0, 0))) * np.cos(np.radians(lat - np.degrees(dlat_r) / 2))[:, None] * dlon_r
        phi = np.zeros((ny, nx)); phi.ravel()[idx] = lu.solve(aki.ravel()[idx])
        ue = np.where(dog, ue - (np.roll(phi, -1, 1) - phi) / dx[:, None], 0.0)
        vn = np.where(kuz, vn - (np.pad(phi[:-1], ((1, 0), (0, 0))) - phi) / dy, 0.0)
        cikU[m] = np.where(deniz, (ue + np.roll(ue, 1, 1)) / 2, 0.0)
        cikV[m] = np.where(deniz, (vn + np.pad(vn[1:], ((0, 1), (0, 0)))) / 2, 0.0)
    return cikU, cikV
