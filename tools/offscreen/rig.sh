#!/bin/bash
# rig.sh <script> [args]: runs a script beside an invisible 2560x1440 KWin screen, cut off from the real session
S=${S:?set S to an empty work folder}; mkdir -p $S/cache $S/out; cp -n "$(dirname "$(realpath "$0")")"/*.{sh,py} $S/
script=$1; shift
E=$HOME/Ricelin/pkgs/linux-wallpaperengine-git
nice -n 5 bwrap --ro-bind / / --dev /dev --dev-bind /dev/dri /dev/dri --proc /proc --tmpfs /tmp --tmpfs /run --perms 0700 --dir /run/t \
  --bind $S $S --bind $S/cache $HOME/.cache --unshare-pid --unshare-net --unshare-ipc --die-with-parent --new-session \
  --clearenv --setenv PATH /usr/bin:/bin --setenv HOME $HOME --setenv LANG C.UTF-8 --setenv XDG_RUNTIME_DIR /run/t --setenv S $S --setenv E $E \
  --setenv XDG_SESSION_TYPE wayland \
  dbus-run-session -- bash -c 'kwin_wayland --virtual --width 2560 --height 1440 --no-lockscreen --no-global-shortcuts --socket wt >$S/kwin.log 2>&1 &
   for i in $(seq 100); do [ -e /run/t/wt ] && break; sleep .1; done; export WAYLAND_DISPLAY=wt; sleep 1; exec bash "$@"' _ $S/$script "$@"
