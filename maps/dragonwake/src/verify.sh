set -e
python3 gates.py
FRAMES=15200 python3 trial.py main
python3 challenges.py wrong recover shortcut
python3 capture.py
