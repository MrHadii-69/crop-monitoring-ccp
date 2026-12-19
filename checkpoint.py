"""Per-tile atomic checkpoints. A result file exists only if the tile finished completely."""
import os, numpy as np

def path(d, t): return os.path.join(d, f"tile_{t:06d}.npy")

def save(d, t, arr):
    os.makedirs(d, exist_ok=True)
    tmp = path(d, t) + f".tmp{os.getpid()}"
    with open(tmp, "wb") as f: np.save(f, arr); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path(d, t))            # atomic on POSIX

def done(d, n):
    return {t for t in range(n) if os.path.exists(path(d, t))}

def load_all(d, n):
    return {t: np.load(path(d, t)) for t in range(n)}
