# CS-601 CCP: Scalable Crop Monitoring Pipeline (hybrid MPI + multiprocessing)

## Files
| File | Role |
|---|---|
| kernels.py | synthetic Sentinel-2 style tiles, cloud mask, NDVI, per-field zonal stats, district aggregation + stress alerts |
| serial.py | serial reference (ground truth) |
| parallel.py | MPI master-worker (dynamic scheduling) + multiprocessing per rank; retries + checkpoint resume |
| checkpoint.py | atomic per-tile checkpoints (tmp file + fsync + rename) |
| verify.py | verification harness, tolerance 1e-5 |
| service.py / lb.py / loadtest.py / failover_test.sh | replicated results web service, load balancer with failover, load test |
| bench.py / perfmodel.py | strong + weak scaling benchmark; analytical model T(P) and province cost prediction |
| run_all.sh | runs everything end to end |

## Quick start
    pip install numpy mpi4py       # plus an MPI install (openmpi) on the cluster
    ./run_all.sh 64

## Design (put this in your report)
- Decomposition: one tile (512x512 px) = one task. Tiles are independent, so no halo exchange is needed.
- Dynamic master-worker scheduling because cloud cover changes per tile and field shapes are irregular, so work per tile varies (load imbalance; cites CP-4).
- Fault tolerance: (1) task re-execution, a failed task is retried up to 3 times; (2) checkpoints, a restart skips finished tiles. Tested with injected failures and a simulated crash. Output stays identical to the serial reference.
- Verification: max abs error vs serial = 0 on all tests.
- Model: T(P) = T_setup + imbalance * N * t_tile / P + N * t_comm.

## On your lab cluster (what you must still do)
1. Run on real nodes: `mpirun -n <ranks> --hostfile hosts python3 parallel.py 4096 --procs <cores_per_node>`
2. Run bench.py at 4+ configurations (e.g. 1, 2, 4, 8 cores / nodes), strong AND weak. Save bench.csv.
3. Re-run perfmodel.py; MEASURE T_SETUP and T_COMM and update the ASSUMPTIONS at the top. Explain any gap between predicted and measured.
4. Add a GPU stage (CUDA / CuPy for NDVI + masking) if you want the CUDA half of the hybrid requirement.
5. Run service replicas on separate hosts/ports and capture load-test evidence.
6. Write the IEEE report, ethics and sustainability section, and keep meaningful Git commits (individual marks use Git history).

## Honest limitations
- Data is synthetic, not real Sentinel-2. Swap `make_tile` for a rasterio reader for real imagery.
- Province area, dates per season and cost per core-hour in perfmodel.py are assumptions.
- Measured on a 1-core sandbox, so no real speed-up was observable here.
