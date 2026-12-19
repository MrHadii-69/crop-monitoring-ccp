"""Analytical performance & cost model:   T(P) = T_setup + N*(t_io + t_cpu)/P + N*t_comm + T_straggler
Fit t_tile from bench.csv (strong scaling, P=1), then predict full-province run-time and cost.
ASSUMPTIONS (edit for your report): province area, tile ground size, dates per season, cost per node-hour."""
import csv, sys
PROVINCE_KM2 = 100_000          # ASSUMPTION: approximate South Punjab area
TILE_KM2 = (512 * 10 / 1000) ** 2   # 512 px at 10 m resolution = 26.2 km^2
DATES = 12                      # ASSUMPTION: 12 weekly acquisitions processed per season
COST_PER_CORE_HOUR = 0.05       # ASSUMPTION: arbitrary currency units
T_SETUP = 0.3                   # s, process start/aggregate (measure it!)
T_COMM = 0.002                  # s per tile, master-worker messaging (measure it!)

def load(f="bench.csv"):
    return [(r["kind"], int(r["procs"]), int(r["tiles"]), float(r["seconds"])) for r in csv.DictReader(open(f))]

def predict(N, P, t_tile, imbalance=1.15):
    return T_SETUP + imbalance * N * t_tile / P + N * T_COMM

if __name__ == "__main__":
    rows = load()
    p1 = [r for r in rows if r[0] == "strong" and r[1] == 1][0]
    t_tile = (p1[3] - T_SETUP - p1[2] * T_COMM) / p1[2]
    print(f"fitted t_tile = {t_tile*1e3:.2f} ms\n\nmodel vs measured (strong scaling):")
    for k, P, N, T in rows:
        print(f"  {k:6s} P={P:<3d} N={N:<5d} measured={T:7.2f}s predicted={predict(N,P,t_tile):7.2f}s err={abs(predict(N,P,t_tile)-T)/T*100:5.1f}%")
    N = int(PROVINCE_KM2 / TILE_KM2) * DATES
    print(f"\nFull season: {N} tile-jobs")
    for P in (16, 64, 256, 1024):
        T = predict(N, P, t_tile)
        print(f"  P={P:5d} cores: {T/3600:8.2f} h   cost={T/3600*P*COST_PER_CORE_HOUR:9.2f}")
