set -eu
python3 course.py > "$OUT/plan"
python3 build.py > "$OUT/build.log" 2>&1 || { tail -14 "$OUT/build.log";exit 1; }
head -9 "$OUT/build.log"| cut -c1-190
DEBUG=1 FRAMES=${FRAMES:-14500} python3 trial.py main > "$OUT/test.log" 2>&1 || { tail -12 "$OUT/test.log";exit 1; }
head -6 "$OUT/test.log"|cut -c1-250
