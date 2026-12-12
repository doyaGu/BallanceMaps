set -eu
python3 build.py
python3 -u orders.py > "$OUT/final_orders.log" 2>&1 &
orders=$!
python3 checks.py
python3 panorama.py
FRAMES=18000 python3 trial.py main
python3 capture.py
python3 gates.py
python3 challenges.py recover skip
wait "$orders"
python3 atlas.py
python3 webcheck.py
