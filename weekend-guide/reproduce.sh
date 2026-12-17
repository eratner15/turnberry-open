#!/bin/sh
set -eu
cd "$(dirname "$0")"
g++ -O3 -shared -fPIC -fopenmp payout.cpp -o payout.so
python3 model.py
python3 pools.py
python3 grid.py
python3 refine.py
python3 testcards.py
python3 smooth.py
python3 holes.py
python3 guide.py
