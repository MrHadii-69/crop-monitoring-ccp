#!/bin/bash
# End-to-end demo: serial ref -> parallel (with failures) -> verify -> crash/resume -> hybrid MPI -> bench -> model
set -e; N=${1:-64}
python3 serial.py $N
python3 parallel.py $N --procs 2 --fresh --fail-rate 0.3 && python3 verify.py
python3 parallel.py $N --procs 2 --fresh --crash-after 20 || true
python3 parallel.py $N --procs 2 && python3 verify.py
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
mpirun --oversubscribe -n 3 python3 parallel.py $N --procs 2 --fresh && python3 verify.py
python3 verify_gpu.py 8
python3 bench.py $N 1,2,4 && python3 perfmodel.py
./failover_test.sh
