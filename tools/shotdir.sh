#!/bin/bash
# usage: shotdir.sh <binary-dir> <wallpaper dir> <out-name> [extra args...]
D=$1; BG=$2; OUT=$3; shift 3
S=${S:-/tmp/claude-1000/s/069340223251/scratchpad}
cd $D && XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib timeout ${TMO:-40} ./linux-wallpaperengine --silent --layer background --no-fullscreen-pause "$@" --screen-root ${SCREEN:-HDMI-A-2} --bg $BG --scaling fill --screenshot $S/$OUT.png --screenshot-delay ${DELAY:-150} > $S/$OUT.log 2>&1
