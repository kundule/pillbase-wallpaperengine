# web.sh <old|new> <starts> <player|none>
P=$HOME/.local/share/Steam/steamapps/workshop/content/431960/2955378002
case $1 in old) D=/opt/linux-wallpaperengine;; new) D=$E/build/output;; esac
[ $3 = player ] && { python3 $S/player.py & sleep 1; }
mkdir -p /tmp/.X11-unix; export WAYLAND_DISPLAY=wt; cd $D; export LD_LIBRARY_PATH=$D:$D/lib; ok=0 bad=0; ulimit -c 0
for i in $(seq $2); do
  l=$S/out/web_$1_$3_$i; rm -f $l.png
  ./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 --screen-root Virtual-0 --bg $P --scaling fill --screenshot $l.png --screenshot-delay 120 > $l.log 2>&1 &
  p=$!; sleep 9
  if kill -0 $p 2>/dev/null && [ -s $l.png ]; then ok=$((ok+1)); else bad=$((bad+1)); fi
  kill -INT $p 2>/dev/null; wait $p 2>/dev/null
done
echo "$1, $3: started $ok, died or no picture $bad"
