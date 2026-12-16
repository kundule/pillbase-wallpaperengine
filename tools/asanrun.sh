#!/bin/bash
# usage: asanrun.sh <workshop id> <seconds> [engine args...]  — runs the ASan build hidden, stops it with SIGTERM
ID=$1; SECS=$2; shift 2
P=~/Ricelin/pkgs/linux-wallpaperengine-git; T=$P/scratch
cd $P/build-asan/output
ASAN_OPTIONS=detect_leaks=0 XDG_CACHE_HOME=$T/cache XDG_SESSION_TYPE=wayland LD_LIBRARY_PATH=$PWD:$PWD/lib SDL_AUDIODRIVER=dummy \
  ./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 "$@" --screen-root HDMI-A-2 \
  --bg ~/.local/share/Steam/steamapps/workshop/content/431960/$ID --scaling fill > $T/asan_$ID.log 2>&1 &
PID=$!
sleep $SECS; kill -TERM $PID; wait $PID; echo "exit status $?" >> $T/asan_$ID.log
echo "$ID: $(grep -c 'ERROR: AddressSanitizer' $T/asan_$ID.log) asan errors, $(tail -1 $T/asan_$ID.log)"
