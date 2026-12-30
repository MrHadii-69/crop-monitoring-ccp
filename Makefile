# Build and run targets. Requires Python 3.13 and OpenMPI 4.1 (see README).
N ?= 64

.PHONY: all check serial parallel verify bench model service clean

all: check

check:            ## full end-to-end run: serial -> parallel -> verify -> crash/resume -> MPI -> bench -> model -> failover
	chmod +x run_all.sh failover_test.sh
	./run_all.sh $(N)

serial:
	python3 serial.py $(N)

parallel:
	python3 parallel.py $(N) --procs 2 --fresh && python3 verify.py

verify:
	python3 verify.py

gpu:
	python3 verify_gpu.py 8

bench:
	python3 bench.py $(N) 1,2,4 

model:
	python3 perfmodel.py

service:
	python3 service.py 8001 &

clean:
	rm -rf __pycache__ checkpoints out *.log run_output.txt
