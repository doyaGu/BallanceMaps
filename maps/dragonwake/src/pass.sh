set -e
python3 build.py
python3 panorama.py
python3 checks.py || echo 'Review the gates'
FRAMES=15200 python3 trial.py main
python3 capture.py
