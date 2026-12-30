# Cluster scripts

- `cluster_scaling.sh hosts.txt TILES`: strong and weak scaling on 1, 2, 4 and 8 ranks, 5 repeats each. Writes `bench_cluster.csv`.
- `node_failure_demo.sh hosts.txt TILES SECONDS`: starts a multi-node run, kills it on every node, restarts, and verifies the result.

`hosts.txt` example (one line per node):
    node1 slots=2
    node2 slots=2

## Running without a cluster (single machine, e.g. Kaggle or Colab)
Use a hosts file with one line: `localhost slots=4` (match the number of CPU cores, check with `nproc`).
Then run the same two scripts. Each MPI rank is treated as a "node"; the node-failure demo kills all ranks and restarts them.
Results from one machine are NOT cluster results. Label them as single-machine results in the report.
Example: `RANKS="1 2 4" ./cluster/cluster_scaling.sh hosts_local.txt 256`
