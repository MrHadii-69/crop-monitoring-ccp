"""Hybrid parallel pipeline.
  Across nodes : MPI master-worker (dynamic scheduling -> copes with cloud-induced load imbalance)
  Within a node: multiprocessing pool per MPI rank (--procs)
Fault tolerance: per-tile atomic checkpoints + task re-execution (retry) + restart skips finished tiles.
Run:  python3 parallel.py N                      (single node, multiprocessing only)
      mpirun -n 4 python3 parallel.py N --procs 2   (hybrid)
Fault injection: --fail-rate 0.2 (random task failures), --crash-after K (master dies after K tiles)."""
import argparse, os, sys, time, json, random
import numpy as np
from multiprocessing import Pool
import kernels, checkpoint

def work(args):
    t, seed, ckdir, fail_rate, attempt = args
    if attempt == 0 and fail_rate and random.Random(t * 7919 + seed).random() < fail_rate:
        raise RuntimeError(f"injected failure on tile {t}")
    s = kernels.process_tile(t, seed)
    checkpoint.save(ckdir, t, s)
    return t

def run_pool(tiles, a, procs):
    """Process tiles with a local pool; failed tasks are re-executed up to 3 times."""
    retries = 0
    pending = [(t, 0) for t in tiles]
    with Pool(procs) as pool:
        while pending:
            futs = [(t, att, pool.apply_async(work, ((t, a.seed, a.ckdir, a.fail_rate, att),))) for t, att in pending]
            pending = []
            for t, att, f in futs:
                try: f.get()
                except Exception:
                    if att >= 3: raise
                    pending.append((t, att + 1)); retries += 1
    return retries

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int); ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--ckdir", default="checkpoints")
    ap.add_argument("--fail-rate", type=float, default=0.0); ap.add_argument("--crash-after", type=int, default=0)
    ap.add_argument("--out", default="parallel_stats.npy"); ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    try:
        from mpi4py import MPI
        comm = MPI.COMM_WORLD; rank, size = comm.Get_rank(), comm.Get_size()
    except Exception:
        comm, rank, size = None, 0, 1
    if a.fresh and rank == 0:
        import shutil; shutil.rmtree(a.ckdir, ignore_errors=True)
    if comm: comm.Barrier()
    todo = sorted(set(range(a.n)) - checkpoint.done(a.ckdir, a.n)) if rank == 0 else None
    t0 = time.perf_counter(); retries = 0
    if size == 1:
        if a.crash_after: todo = todo[:a.crash_after]
        retries = run_pool(todo, a, a.procs)
        if a.crash_after: print(f"[simulated crash after {a.crash_after} tiles]"); sys.exit(1)
    elif rank == 0:                        # master: hand out chunks dynamically, re-queue on failure
        chunk = max(1, a.procs); queue = list(todo); active = size - 1; total_retry = 0
        st = MPI.Status()
        while active:
            msg = comm.recv(source=MPI.ANY_SOURCE, status=st); w = st.Get_source()
            if msg[0] == "fail": queue.extend(msg[1]); total_retry += len(msg[1])
            if queue: comm.send(queue[:chunk], dest=w); queue = queue[chunk:]
            else: comm.send(None, dest=w); active -= 1
        retries = total_retry
    else:                                  # worker
        comm.send(("ready", []), dest=0)
        while True:
            job = comm.recv(source=0)
            if job is None: break
            try: run_pool(job, a, a.procs); comm.send(("ok", []), dest=0)
            except Exception: comm.send(("fail", job), dest=0)
    if comm: comm.Barrier()
    dt = time.perf_counter() - t0
    if rank == 0:
        res = checkpoint.load_all(a.ckdir, a.n)
        np.save(a.out, np.stack([res[t] for t in range(a.n)]))
        json.dump(kernels.aggregate(res), open("parallel_summary.json", "w"))
        print(json.dumps({"tiles": a.n, "ranks": size, "procs_per_rank": a.procs, "seconds": round(dt, 3), "retries": retries}))

if __name__ == "__main__":
    main()
