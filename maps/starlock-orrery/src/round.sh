#!/bin/sh
# Run from the map source folder with the toolkit on PYTHONPATH.
set -eu
python3 build.py
python3 checks.py
FRAMES=8200 python3 trial.py main
FRAMES=1400 python3 trial.py skip1
FRAMES=2900 python3 trial.py skip3
FRAMES=4800 python3 trial.py skip5
python3 retry.py
python3 capture.py
python3 evidence.py
python3 panorama.py
python3 atlas.py
