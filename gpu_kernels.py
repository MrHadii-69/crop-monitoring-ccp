"""GPU stage: cloud mask and NDVI on CUDA via CuPy, with NumPy fallback when no GPU is usable.
Zonal statistics stay on the CPU. Output must match kernels.process_tile."""
import numpy as np
import kernels

xp = np
USING_GPU = False
try:
    import cupy as _cp
    _cp.zeros(1)          # forces a real CUDA call; fails if the GPU is not usable
    xp = _cp
    USING_GPU = True
except Exception as e:
    print(f"GPU not usable, using NumPy fallback: {type(e).__name__}")

def ndvi_gpu(red, nir):
    r, n = xp.asarray(red), xp.asarray(nir)
    out = (n - r) / (n + r + 1e-9)
    return xp.asnumpy(out) if USING_GPU else out

def clear_mask_gpu(cloud):
    c = xp.asarray(cloud)
    m = c < kernels.CLOUD_THRESH
    return xp.asnumpy(m) if USING_GPU else m

def process_tile_gpu(tile_id, seed=42):
    red, nir, cloud, fid = kernels.make_tile(tile_id, seed)
    clear = clear_mask_gpu(cloud)
    nd = ndvi_gpu(red, nir)
    return kernels.zonal_stats(nd, clear, fid)
