#!/bin/bash
# usage: covertest.sh <bindir> <out-name>  — Persona with the user's DP-1 props; fake track switch A(red)->B(blue)
D=$1; OUT=$2
P=~/Ricelin/pkgs/linux-wallpaperengine-git
T=$P/scratch
rm -rf $T/cache/linux-wallpaperengine
python3 -I -m http.server 8765 --bind 127.0.0.1 --directory $T/www >/dev/null 2>&1 & HTTP=$!
python3 -I $P/tools/fakeswitch.py http://127.0.0.1:8765/a.png http://127.0.0.1:8765/b.png ${T1:-4} ${T2:-12} 60 > $T/$OUT.fake.log 2>&1 & FAKE=$!
PROPS=$(cut -f2 ~/.local/state/ricelin-wallpaper-scenes | head -1 | grep -o -- '--set-property [^ ]*' | tr '\n' ' ')
cd $D && XDG_CACHE_HOME=$T/cache XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib timeout 55 ./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 $PROPS --screen-root DP-1 --bg ~/.local/share/Steam/steamapps/workshop/content/431960/3151551777 --scaling fill --screenshot $T/$OUT.png --screenshot-delay ${DELAY:-750} > $T/$OUT.log 2>&1
kill $HTTP $FAKE 2>/dev/null
