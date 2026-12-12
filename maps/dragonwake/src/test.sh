set -e
python3 build.py > "$OUT/bld.log" 2>&1 || { tail -15 "$OUT/bld.log"; exit 1; }
head -9 "$OUT/bld.log"
DEBUG=1 python3 trial.py main > "$OUT/test.log" 2>&1
cut -c1-210 "$OUT/test.log" | head -6
grep 'Gong_' "$OUT/main_signals.log" | tail -11
