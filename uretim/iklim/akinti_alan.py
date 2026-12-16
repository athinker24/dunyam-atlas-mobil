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


def elle_akintilar(us, vs, kara, lat, lon, akintilar, R_km, wraps):
    """Sahibin elle çizdiği akıntılar (girdi/dunyam.currents.json) alana işlenir:
    hızı tanımlı (speed_cm_s) her akıntı kendi yolu boyunca, motorun sıcaklık
    desenindeki ağırlıkla (taper · exp(-(d/genişlik)²)) alanın yerini alır.
    Böylece deniz sıcaklığını belirleyen akıntı haritadaki akışta da görünür.
    Hızı olmayan girişler (yükselim, mevsimsel genlik) akış değildir, işlenmez."""
    from motor.temperature import _segment_distance_km
    lon2 = np.broadcast_to(lon[None, :], kara.shape); lat2 = np.broadcast_to(lat[:, None], kara.shape)
    agirlik = np.zeros(kara.shape); eu = np.zeros(kara.shape); ev = np.zeros(kara.shape)
    for c in akintilar:
        if c.get("speed_cm_s") is None:
            continue
        pts = c["path"]; w = float(c["width_km"]); hz = float(c["speed_cm_s"]) / 100
        taper = np.asarray(c.get("taper", [1.0, 1.0]), float)
        lens = [_segment_distance_km(lon2[:1, :1], lat2[:1, :1], pts[i], pts[i + 1], wraps, R_km)[2] for i in range(len(pts) - 1)]
        cum = np.concatenate([[0.0], np.cumsum(lens)]); top = max(cum[-1], 1e-9)
        for i in range(len(pts) - 1):
            d, t, _ = _segment_distance_km(lon2, lat2, pts[i], pts[i + 1], wraps, R_km)
            a = np.interp((cum[i] + t * lens[i]) / top, np.linspace(0, 1, taper.size), taper) * np.exp(-((d / w) ** 2))
            dl = (pts[i + 1][0] - pts[i][0] + 180) % 360 - 180 if wraps else pts[i + 1][0] - pts[i][0]
            tx = dl * np.cos(np.radians((pts[i][1] + pts[i + 1][1]) / 2)); ty = pts[i + 1][1] - pts[i][1]
            n = np.hypot(tx, ty) or 1.0
            m = a > agirlik
            agirlik[m] = a[m]; eu[m] = hz * tx / n; ev[m] = hz * ty / n
    agirlik = np.where(kara, 0.0, agirlik)
    return us * (1 - agirlik) + eu * agirlik, vs * (1 - agirlik) + ev * agirlik
