#!/bin/zsh
set -eu
folder=${0:A:h}
exec /bin/zsh "$folder/../../tools/play-map.zsh" "$folder/Dragonheart.nmo" watch "$@"
