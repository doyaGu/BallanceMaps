set -eu
python3 build.py > "$OUT/build.log" 2>&1 || { tail -10 "$OUT/build.log"; exit 1; }
python3 checks.py > "$OUT/check.log" 2>&1 &
check=$!
FRAMES=18300 python3 trial.py main > "$OUT/test.log" 2>&1
for v in untipped idle staywood cargo speed; do
   python3 variants.py "$v" > "$OUT/$v.log" 2>&1
done
wait "$check" || tail -5 "$OUT/check.log"
