# Team: CS-601 CCP, Scalable Crop Monitoring Pipeline

| # | Name | Roll no. | Primary ownership |
|---|------|----------|-------------------|
| 1 | Abdul Hadi | 2023-uam-4648 | Easy work: report writing and integration, ethics and sustainability section, README and docs upkeep, presentation slides, Git housekeeping, collating CONTRIBUTIONS.md |
| 2 | Owais Jamal | 2023-uam-4646 | GPU stage (CUDA / CuPy for NDVI and cloud masking) and its tests in verify.py |
| 3 | Saif ur Rehman | 2023-uam-4613 | Performance: cluster benchmarks (bench.py), perfmodel.py calibration (T_SETUP, T_COMM), performance section of the report |
| 4 | Muhammad Shahbaz | 2023-uam-4640 | Cluster runs of the MPI pipeline (parallel.py with mpirun), retry and checkpoint evidence on real nodes, failover test |
| 5 | Muneeb Siddique | 2023-uam-4659 | Real Sentinel-2 reader (rasterio), replicated service and load balancer, load-test evidence |

Roles are a proposed split. Change them in agreement with the team, and update this table and CONTRIBUTIONS.md if they change.

## Git conventions
- Each member commits from their own Git identity (`git config user.name "<Name>"`, `user.email` set to their university address).
- Commit messages start with the owner's tag, for example `[parallel] add retry backoff` or `[gpu] CuPy NDVI kernel`.
- Work on a branch named `<tag>/<short-topic>` and merge into `main` through a pull request reviewed by at least one other member.
- Individual marks are based on Git history, so every member should have commits in their own area. Abdul Hadi's work is mostly documentation and report text, so his commits will be in docs and report files.

## Deliverable checklist (5 members)
| Deliverable | Owner | Reviewer |
|---|---|---|
| Parallel run on cluster, 1 to 4 nodes, strong and weak | Shahbaz | Saif |
| CUDA / CuPy GPU stage with CPU fallback | Owais Jamal | Shahbaz |
| bench.csv at 4+ configurations, strong and weak | Saif ur Rehman | Owais |
| perfmodel.py updated with measured T_SETUP and T_COMM, gap explained | Saif ur Rehman | Abdul Hadi |
| Replicated service, load balancer, failover evidence | Muneeb Siddique | Shahbaz |
| Load-test results (throughput, p50, p95, error count) | Muneeb Siddique | Shahbaz |
| Real Sentinel-2 reader (rasterio) and tests on real tiles | Muneeb Siddique | Owais |
| verify.py extended to cover GPU and real-data paths | Owais Jamal | Muneeb |
| IEEE report: introduction, design, results, limitations | Abdul Hadi (lead), all members write their sections | Abdul Hadi reviews, Muneeb edits |
| Ethics and sustainability section | Abdul Hadi | Saif |
| README and docs upkeep | Abdul Hadi | Saif |
| Presentation slides and demo | Abdul Hadi (slides), Shahbaz (demo) | Muneeb |
| Individual contribution statement | Every member | Abdul Hadi (collates) |
