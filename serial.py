"""Serial reference implementation (ground truth for verification)."""
import sys, time, json, numpy as np
from kernels import process_tile, aggregate

def run(n_tiles, seed=42):
    return {t: process_tile(t, seed) for t in range(n_tiles)}

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    t0 = time.perf_counter(); res = run(n); dt = time.perf_counter() - t0
    np.save("serial_stats.npy", np.stack([res[t] for t in range(n)]))
    json.dump(aggregate(res), open("serial_summary.json", "w"))
    print(f"serial: {n} tiles in {dt:.2f}s ({dt/n:.3f}s/tile)")
