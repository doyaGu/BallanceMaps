set -eu
python3 course.py > "$OUT/plan"
python3 build.py > "$OUT/build.log" 2>&1 || { tail -12 "$OUT/build.log"; exit 1; }
head -14 "$OUT/build.log"
DEBUG=1 python3 trial.py main > "$OUT/test.log" 2>&1 || { tail -15 "$OUT/test.log"; exit 1; }
head -5 "$OUT/test.log" | cut -c1-270
