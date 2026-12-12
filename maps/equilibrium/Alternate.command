#!/bin/zsh
set -eu
cd "${0:A:h}"
export PYTHONDONTWRITEBYTECODE=1
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
exec python3 src/play.py --replay --trace alternate "$@"
