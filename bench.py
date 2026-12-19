"""Strong & weak scaling benchmark (single node; run the same with mpirun on the cluster).
Writes bench.csv with: kind, procs, tiles, seconds."""
import subprocess, json, sys, csv
base = int(sys.argv[1]) if len(sys.argv) > 1 else 64
procs = [int(x) for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else "1,2,4")]
rows = []
def run(p, n):
    out = subprocess.check_output(["python3", "parallel.py", str(n), "--procs", str(p), "--fresh"], text=True)
    return json.loads(out.strip().splitlines()[-1])["seconds"]
for p in procs: rows.append(("strong", p, base, run(p, base)))
for p in procs: rows.append(("weak", p, base * p // procs[0], run(p, base * p // procs[0])))
csv.writer(open("bench.csv", "w")).writerows([("kind", "procs", "tiles", "seconds")] + rows)
for r in rows: print(r)
