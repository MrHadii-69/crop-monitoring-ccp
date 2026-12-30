"""Check the GPU stage against the CPU reference on several tiles (tolerance 1e-5).
Prints CUDA only when the GPU is actually used."""
import sys, numpy as np
import kernels, gpu_kernels

tiles = range(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
err = 0.0
for t in tiles:
    ref = kernels.process_tile(t)
    got = gpu_kernels.process_tile_gpu(t)
    fa, fb = np.isfinite(ref), np.isfinite(got)
    assert (fa == fb).all(), f"tile {t}: mask mismatch"
    err = max(err, float(np.max(np.abs(ref[fa] - got[fb]))))
mode = "CUDA" if gpu_kernels.USING_GPU else "NumPy fallback (no GPU)"
ok = err <= 1e-5
print(f"mode = {mode}; tiles = {len(tiles)}; max abs error = {err:.2e}; RESULT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
