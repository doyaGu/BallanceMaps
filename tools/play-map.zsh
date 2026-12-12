#!/bin/zsh
set -eu
folder=${1:A:h}
level=${1:t}
mode=$2
shift 2
root=${folder:h:h}
export PATH="$PATH:/Library/Frameworks/Python.framework/Versions/Current/bin:/usr/local/bin:/opt/homebrew/bin"
export PYTHONDONTWRITEBYTECODE=1
for py in "${PYTHON:-python3}" /Library/Frameworks/Python.framework/Versions/Current/bin/python3 /usr/local/bin/python3 /opt/homebrew/bin/python3; do
    if "$py" -c "import sys, numpy, PIL; assert sys.version_info >= (3, 11)" 2>/dev/null; then
        interpreter=$py
        break
    fi
done
if [[ -z "${interpreter:-}" ]]; then
    echo "BallanceToolkit requires Python 3.11+, NumPy and Pillow. Set PYTHON to that interpreter." >&2
    exit 1
fi
export BALLANCE_TOOLCHAIN="${BALLANCE_TOOLCHAIN:-$root/../BallanceToolkit}"
export PYTHONPATH="$BALLANCE_TOOLCHAIN${PYTHONPATH:+:$PYTHONPATH}"
export BALLANCE="${BALLANCE:-${BALLANCE_GAME:-$root/../Ballance}}"
export LIBNMO_ROOT="${LIBNMO_ROOT:-$root/../libnmo}"
if [[ -n "${NMO_VIEW:-}" ]]; then
    export NMO="$NMO_VIEW"
elif [[ -z "${NMO:-}" ]]; then
    # Finder may start the launcher without the user's interactive PATH.
    manager=$(command -v rambuild || echo "$HOME/.local/bin/rambuild")
    if [[ -x "$manager" ]]; then
        volume=$("$manager" status 2>/dev/null | sed -n '1s/^RamBuild: MOUNTED at \(.*\) (backing:.*$/\1/p' || true)
        if [[ -n "$volume" && -x "$volume/libnmo-view/cli/nmo" ]]; then
            export NMO="$volume/libnmo-view/cli/nmo"
        fi
    fi
fi
cd "$folder"
if [[ "${1:-}" == "--check" ]]; then
    exec "$interpreter" -m ballance check "./$level" --strict
fi
if [[ "$mode" == "watch" ]]; then
    [[ -s route_points.json ]] || { echo "Missing route_points.json" >&2; exit 1; }
    exec "$interpreter" -m ballance play "./$level"
fi
exec "$interpreter" -m ballance play "./$level" --self
