#!/bin/bash
# Strong and weak scaling on the lab cluster (4 configurations, 5 repeats each).
# Usage: ./cluster/cluster_scaling.sh hosts.txt TILES
#   hosts.txt lines look like:  node1 slots=2   (one line per node)
set -e
cd "$(dirname "$0")/.."
HOSTS=${1:-hosts.txt}; N=${2:-256}; PROCS=${PROCS:-1}
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1

run() {  # $1 = ranks, $2 = tiles  -> prints seconds
  mpirun --oversubscribe --hostfile "$HOSTS" -n "$1" python3 parallel.py "$2" --procs "$PROCS" --fresh \
    | tail -1 | python3 -c "import sys,json; print(json.load(sys.stdin)['seconds'])"
}

echo "kind,ranks,tiles,rep,seconds" > bench_cluster.csv
for rep in 1 2 3 4 5; do
  for R in ${RANKS:-1 2 4}; do       # strong: fixed problem size
    echo "strong,$R,$N,$rep,$(run $R $N)" | tee -a bench_cluster.csv
  done
  for R in ${RANKS:-1 2 4}; do       # weak: N tiles per rank
    echo "weak,$R,$((N*R)),$rep,$(run $R $((N*R)))" | tee -a bench_cluster.csv
  done
done
echo "saved bench_cluster.csv"
