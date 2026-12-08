"""Deneme katmani — gezegen capinda gecerli yerel surecler.

Hepsi varsayilanda KAPALI (0): kapaliyken motor bit bit eski sonucu verir.
Hicbiri bolgeye ozel degil; her biri yalniz arazi, ruzgar, isinim ve
sicaklik/yagis alanindan turer. Deney: belge/arastirma/IKLIM_DENEYLERI.md 13.

  upwell_k            kiyida soguk su cikmasi (Ekman), SST'ye
  plateau_hpa_per_km  yuksek arazinin yaz isitmasi -> termal alcak basinc
  foehn_frac          ruzgar altina inen havanin kuru adyabatik isinmasi
  snow_albedo_k       kar ortusunun isinimi yansitmasi (tek gecis, dongu yok)
  dry_amp_k           kurak topragin kucuk isi sigasi -> buyuk mevsim genligi
  soil_conv_k         kuru toprak konvektif yagisi bastirir (iki gecis)
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage

from .grid import Grid

DEFAULTS = dict(
    upwell_k=0.0,  # K / (m/s)^2 — kiyiya paralel ruzgar stresi basina sogutma
    upwell_km=150.0,  # kiyidan aciga e-katlama
    plateau_hpa_per_km=0.0,  # hPa / km yukseklik, isinim anomalisi 1 iken
    plateau_smooth_km=500.0,
    foehn_frac=0.0,  # kuru-nemli lapse farkinin etkin kesri
    foehn_km=200.0,  # ruzgar ustunde aranacak sirt mesafesi
    snow_albedo_k=0.0,  # K, tam kar ve 400 W/m2 isinimda
    snow_t0_c=2.0,  # bu sicakligin altinda kar ortusu baslar (5 K'de tam)
    dry_amp_k=0.0,  # tam kurak (P/PET=0) hucrede genlik carpani artisi
    soil_conv_k=0.0,  # tam kuru toprakta konvektif yagisin kesilen kesri
    pet_mm_per_k=5.0,  # kaba potansiyel buharlasma, mm/ay/K (0 C ustu)
)


def params(world) -> dict:
    return {**DEFAULTS, **world.params}


def insolation_anomaly(grid: Grid, months: int) -> np.ndarray:
    """(months, ny) — (ayin isinimi - yillik ortalama) / yillik ortalama."""
    from .temperature import daily_insolation
    w = grid.world
    gun = (np.arange(months) + 0.5) * w.year_length_days / months
    S = daily_insolation(grid.lat, gun, w)
    Sy = daily_insolation(grid.lat, np.arange(0.0, w.year_length_days, 1.0), w).mean(axis=0)
    return (S - Sy[None, :]) / np.maximum(Sy, 1e-6)[None, :], S


def upwelling(sst, grid: Grid, u, v, p: dict):
    """Ekman tasinimi kiyidan aciga dogruysa kiyi suyu sogur."""
    k = p.get("upwell_k", 0.0)
    if not k:
        return sst
    land = grid.land.astype(float)
    sig = 100.0 / grid.cell_km
    lf = grid.smooth(land, sig)
    nx_, ny_ = -grid.ddx(lf), -grid.ddy(lf)  # karadan denize
    mag = np.hypot(nx_, ny_)
    ok = mag > 1e-3 * mag.max()
    nx_, ny_ = np.where(ok, nx_ / np.maximum(mag, 1e-30), 0.0), np.where(ok, ny_ / np.maximum(mag, 1e-30), 0.0)
    dist = ndimage.distance_transform_edt(~grid.land, sampling=(grid.dy_m / 1000.0, float(grid.dx_m.mean()) / 1000.0))
    agir = np.where(grid.land, 0.0, np.exp(-dist / p["upwell_km"]))
    s = np.sign(np.asarray(grid.lat))[:, None] * grid.world.rotation_sign
    trop = np.clip(np.abs(np.asarray(grid.lat)) / 5.0, 0.0, 1.0)[:, None]
    out = np.array(sst, dtype=float, copy=True)
    from .temperature import params as tp
    buz = tp(grid.world)["sea_ice_temp"]
    for m in range(len(sst)):
        V = np.hypot(u[m], v[m])
        ex, ey = s * v[m], -s * u[m]  # yari kurede ruzgarin sagi (K), solu (G)
        idx = np.maximum(0.0, ex * nx_ + ey * ny_) * V * trop
        d = grid.smooth(k * idx * agir, sig)
        out[m] = np.where(grid.land, out[m], np.maximum(out[m] - d, buz))
    return out


def plateau_pressure(grid: Grid, months: int, p: dict):
    """(months, ny, nx) hPa — yazin yuksek arazide alcak, kisin yuksek basinc."""
    k = p.get("plateau_hpa_per_km", 0.0)
    if not k:
        return None
    z = np.where(grid.land, np.maximum(grid.elev - grid.world.sea_level_m, 0.0), 0.0) / 1000.0
    z = grid.smooth(z, p["plateau_smooth_km"] / grid.cell_km)
    an, _ = insolation_anomaly(grid, months)
    return -k * z[None] * an[:, :, None]


def foehn(temp, grid: Grid, u, v, p: dict):
    """Ruzgar ustundeki en yuksek yuzey (foehn_km icinde) eksi hucre yuzeyi kadar
    inen hava kuru adyabatik isinir; etkin yuzey lapse'i ile fark eklenir."""
    k = p.get("foehn_frac", 0.0)
    if not k:
        return temp
    from .temperature import params as tp
    lapse = tp(grid.world)["lapse_k_per_km"]
    yuzey = np.maximum(grid.elev, grid.world.sea_level_m)
    ny, nx = grid.shape
    ds = 25.0
    n = max(1, int(round(p["foehn_km"] / ds)))
    out = np.array(temp, dtype=float, copy=True)
    for m in range(len(temp)):
        sp = np.maximum(np.hypot(u[m], v[m]), 1e-6)
        uh, vh = u[m] / sp, v[m] / sp
        ii, jj = np.meshgrid(np.arange(ny, dtype=float), np.arange(nx, dtype=float), indexing="ij")
        tepe = yuzey.copy()
        for _ in range(n):
            ii = np.clip(ii + vh * ds / (grid.dy_m / 1000.0), 0, ny - 1)
            jj = grid.wrap_j(jj - uh * ds / (grid.dx_m[:, None] / 1000.0))
            tepe = np.maximum(tepe, grid.sample(yuzey, np.stack([ii, jj])))
        dus = (tepe - yuzey) / 1000.0
        out[m] = np.where(grid.land, out[m] + k * (9.8 - lapse) * dus, out[m])
    return out


def snow_albedo(temp, grid: Grid, p: dict):
    k = p.get("snow_albedo_k", 0.0)
    if not k:
        return temp
    _, S = insolation_anomaly(grid, len(temp))
    kar = np.clip((p["snow_t0_c"] - np.asarray(temp)) / 5.0, 0.0, 1.0)
    d = k * kar * (S / 400.0)[:, :, None]
    return np.where(grid.land[None], temp - d, temp)


def pet(temp, p: dict):
    return p["pet_mm_per_k"] * np.maximum(np.asarray(temp), 0.0)


def dry_amplify(temp, precip, grid: Grid, p: dict):
    k = p.get("dry_amp_k", 0.0)
    if not k:
        return temp
    A = np.clip(1.0 - precip.sum(0) / np.maximum(pet(temp, p).sum(0), 1.0), 0.0, 1.0)
    Ty = temp.mean(0)
    return np.where(grid.land[None], Ty + (temp - Ty) * (1.0 + k * A)[None], temp)


def soil_gate(temp, precip, grid: Grid, p: dict):
    k = p.get("soil_conv_k", 0.0)
    if not k:
        return None
    onceki = (np.roll(precip, 1, axis=0) + precip) / 2.0
    w = np.clip(onceki / np.maximum(pet(temp, p), 10.0), 0.0, 1.0)
    return 1.0 - k * (1.0 - w)


def iki_gecis(p: dict) -> bool:
    return bool(p.get("dry_amp_k", 0.0) or p.get("soil_conv_k", 0.0))
