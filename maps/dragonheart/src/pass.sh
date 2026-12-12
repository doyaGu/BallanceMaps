set -eu
python3 build.py
python3 checks.py
python3 panorama.py
FRAMES=18000 python3 trial.py main
python3 capture.py
python3 orders.py
python3 atlas.py
