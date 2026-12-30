#!/bin/bash
# Node-failure demo on the cluster.
# 1. Start a multi-node run, 2. kill it on every node partway through (simulated node loss),
# 3. restart WITHOUT --fresh so finished tiles are reused, 4. verify against the serial reference.
# Usage: ./cluster/node_failure_demo.sh hosts.txt TILES SECONDS_BEFORE_FAILURE
# Checkpoints must be on a filesystem shared by all nodes (e.g. your home directory on NFS).
set -e
cd "$(dirname "$0")/.."
HOSTS=${1:-hosts.txt}; N=${2:-256}; WAIT=${3:-30}
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1

python3 serial.py "$N"
rm -rf checkpoints
mpirun --oversubscribe --hostfile "$HOSTS" -n 4 python3 parallel.py "$N" --procs 1 --fresh > run_before_failure.txt 2>&1 &
sleep "$WAIT"
echo "finished tiles before failure: $(ls checkpoints/tile_*.npy 2>/dev/null | wc -l) of $N"

# simulate node loss: kill the job and its worker processes on every node
pkill -9 -f "parallel.py $N" || true
while read -r h _; do ssh "$h" "pkill -9 -f 'parallel.py $N'" || true; done < "$HOSTS"
wait 2>/dev/null || true

echo "restarting without --fresh (finished tiles are reused)"
mpirun --oversubscribe --hostfile "$HOSTS" -n 4 python3 parallel.py "$N" --procs 1 | tee run_after_restart.txt
python3 verify.py | tee verify_after_failure.txt
