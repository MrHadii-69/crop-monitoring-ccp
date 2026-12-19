"""Core pipeline kernels (shared by serial and parallel versions).
Stages: load tile -> cloud mask -> NDVI -> per-field zonal statistics."""
import numpy as np

TILE = 512          # pixels per tile side
FIELDS_PER_TILE = 64
N_DISTRICTS = 11    # South Punjab style district count (synthetic)
CLOUD_THRESH = 0.5  # cloud probability above this => masked
STRESS_NDVI = 0.35  # field mean NDVI below this => alert

def tile_district(tile_id):
    return tile_id % N_DISTRICTS

def make_tile(tile_id, seed=42):
    """Deterministic synthetic Sentinel-2 style tile: red, nir, cloud prob, field-id raster."""
    rng = np.random.default_rng([seed, tile_id])
    n = TILE
    # field polygons: irregular blocks via random Voronoi-like labelling on a coarse grid
    g = 8
    seeds = rng.integers(0, n, size=(FIELDS_PER_TILE, 2))
    yy, xx = np.mgrid[0:n:g, 0:n:g]
    d = (yy[..., None] - seeds[:, 0]) ** 2 + (xx[..., None] - seeds[:, 1]) ** 2
    coarse = d.argmin(-1).astype(np.int32) + 1            # 1..FIELDS
    fid = np.kron(coarse, np.ones((g, g), np.int32))
    health = rng.uniform(0.1, 0.9, FIELDS_PER_TILE + 1)[fid]   # per-field vigour
    noise = rng.normal(0, 0.02, (n, n))
    red = np.clip(0.3 * (1 - health) + 0.05 + noise, 0.01, 1).astype(np.float32)
    nir = np.clip(0.3 + 0.5 * health + noise, 0.01, 1).astype(np.float32)
    # clouds: smooth blobs, cover varies per tile (=> load imbalance)
    cover = rng.uniform(0.0, 0.6)
    cl = rng.random((n // 32, n // 32))
    cloud = np.kron(cl, np.ones((32, 32)))
    cloud = np.clip(cloud + (cover - 0.3), 0, 1).astype(np.float32)
    return red, nir, cloud, fid

def cloud_mask(cloud):
    return cloud < CLOUD_THRESH            # True = clear pixel

def ndvi(red, nir):
    return (nir - red) / (nir + red + 1e-9)

def zonal_stats(nd, clear, fid):
    """Per-field count, sum, sumsq, min, max of NDVI over clear pixels. Returns (F+1,5) float64."""
    F = FIELDS_PER_TILE + 1
    ids = fid[clear]
    v = nd[clear].astype(np.float64)
    out = np.zeros((F, 5))
    out[:, 0] = np.bincount(ids, minlength=F)
    out[:, 1] = np.bincount(ids, v, minlength=F)
    out[:, 2] = np.bincount(ids, v * v, minlength=F)
    out[:, 3] = np.inf
    out[:, 4] = -np.inf
    order = np.argsort(ids, kind="stable")
    ids_s, v_s = ids[order], v[order]
    if ids_s.size:
        starts = np.flatnonzero(np.r_[True, ids_s[1:] != ids_s[:-1]])
        u = ids_s[starts]
        out[u, 3] = np.minimum.reduceat(v_s, starts)
        out[u, 4] = np.maximum.reduceat(v_s, starts)
    return out[1:]                          # drop background id 0

def process_tile(tile_id, seed=42):
    red, nir, cloud, fid = make_tile(tile_id, seed)
    clear = cloud_mask(cloud)
    nd = ndvi(red, nir)
    return zonal_stats(nd, clear, fid)

def field_summary(stats):
    """-> mean NDVI per field (nan if no clear pixels), alert flags."""
    cnt = stats[:, 0]
    mean = np.where(cnt > 0, stats[:, 1] / np.maximum(cnt, 1), np.nan)
    alert = (cnt > 0) & (mean < STRESS_NDVI)
    return mean, alert

def aggregate(all_stats):
    """all_stats: dict tile_id -> (F,5). Returns dict with district means and alert list."""
    dsum = np.zeros(N_DISTRICTS); dcnt = np.zeros(N_DISTRICTS)
    alerts = []
    for t in sorted(all_stats):
        s = all_stats[t]
        d = tile_district(t)
        dsum[d] += s[:, 1].sum(); dcnt[d] += s[:, 0].sum()
        mean, alert = field_summary(s)
        for f in np.flatnonzero(alert):
            alerts.append({"tile": int(t), "field": int(f) + 1, "district": d, "mean_ndvi": round(float(mean[f]), 4)})
    dmean = np.where(dcnt > 0, dsum / np.maximum(dcnt, 1), np.nan)
    return {"district_mean_ndvi": [None if np.isnan(x) else round(float(x), 6) for x in dmean],
            "district_pixels": [int(x) for x in dcnt], "alerts": alerts}
