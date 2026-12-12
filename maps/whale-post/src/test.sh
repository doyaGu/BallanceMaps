set -eu
FRAMES=11800 sh try.sh
for v in dawn direct flight miss rush late wrong;do
  python3 variants.py "$v" > "$OUT/$v.log" 2>&1 || { tail -6 "$OUT/$v.log";exit 1; }
  grep 'checkpoints' "$OUT/$v.log" |cut -c1-210
done
