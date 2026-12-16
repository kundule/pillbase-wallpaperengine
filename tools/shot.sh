#!/bin/bash
# usage: shot.sh <binary-dir> <workshop id> <out-name> [extra args...]
D=$1; ID=$2; OUT=$3; shift 3
S=${S:-/tmp/claude-1000/s/069340223251/scratchpad}
cd $D && XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib timeout ${TMO:-40} ./linux-wallpaperengine --silent --layer background --no-fullscreen-pause "$@" --screen-root ${SCREEN:-HDMI-A-2} --bg /home/trevor/.local/share/Steam/steamapps/workshop/content/431960/$ID --scaling fill --screenshot $S/$OUT.png --screenshot-delay ${DELAY:-150} > $S/$OUT.log 2>&1
