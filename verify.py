"""Verification harness: parallel output must match serial within 1e-5."""
import sys, json, numpy as np
a = np.load("serial_stats.npy"); b = np.load(sys.argv[1] if len(sys.argv) > 1 else "parallel_stats.npy")
fa, fb = np.isfinite(a), np.isfinite(b)
assert a.shape == b.shape and (fa == fb).all(), "shape/mask mismatch"
err = np.max(np.abs(a[fa] - b[fb]))
sa, sb = json.load(open("serial_summary.json")), json.load(open("parallel_summary.json"))
ok = err <= 1e-5 and sa == sb
print(f"max abs error = {err:.2e}; summaries equal = {sa == sb}; RESULT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
