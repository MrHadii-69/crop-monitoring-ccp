"""Load test: python3 loadtest.py URL CLIENTS REQUESTS_PER_CLIENT"""
import sys, time, threading, urllib.request, statistics, collections
url, C, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lat, err, rep = [], [0], collections.Counter(); lock = threading.Lock()
def client():
    for _ in range(R):
        t = time.perf_counter()
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                r.read(); h = r.headers.get("X-Replica")
            dt = time.perf_counter() - t
            with lock: lat.append(dt); rep[h] += 1
        except Exception:
            with lock: err[0] += 1
t0 = time.perf_counter(); th = [threading.Thread(target=client) for _ in range(C)]
[x.start() for x in th]; [x.join() for x in th]; wall = time.perf_counter() - t0
lat.sort()
print(f"requests={len(lat)+err[0]} errors={err[0]} throughput={len(lat)/wall:.0f} req/s "
      f"p50={statistics.median(lat)*1e3:.1f}ms p95={lat[int(.95*len(lat))-1]*1e3:.1f}ms replicas={dict(rep)}")
