#!/bin/bash
# Starts 2 replicas + balancer, kills one replica, load-tests through the balancer.
cd "$(dirname "$0")"
python3 service.py 8001 </dev/null >/dev/null 2>&1 & P1=$!
python3 service.py 8002 </dev/null >/dev/null 2>&1 & P2=$!
python3 lb.py 8000 8001 8002 </dev/null >/dev/null 2>&1 & P3=$!
sleep 1.5
echo "both replicas up:";  python3 loadtest.py http://127.0.0.1:8000/alerts 8 100
kill $P1; sleep 0.5
echo "replica 8001 killed:"; python3 loadtest.py http://127.0.0.1:8000/alerts 8 100
kill $P2 $P3
