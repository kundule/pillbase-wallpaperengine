# run1.sh <old|new> <bg path> <name> <sound|silent> [secs] : one instance, prints its memory
case $1 in old) D=/opt/linux-wallpaperengine;; new) D=$E/build/output;; *) D=$1;; esac
bg=$2 name=$3 mode=$4 secs=${5:-20}; shift 5
cd $D; export LD_LIBRARY_PATH=$D:$D/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=${WAV:-/dev/null}
[ $mode = silent ] && a=--silent || a="--volume 60"
./linux-wallpaperengine $a --layer background --no-fullscreen-pause --fps 30 --screen-root Virtual-0 --bg $bg --scaling fill --screenshot $S/out/$name.png --screenshot-delay ${DELAY:-300} "$@" > $S/out/$name.log 2>&1 &
p=$!; sleep $secs
if ! kill -0 $p 2>/dev/null; then echo "$name DIED"; exit; fi
j=$(awk '{print $14+$15}' /proc/$p/stat); w=$(cat /proc/$p/task/*/status | awk '/^voluntary/{s+=$2}END{print s}'); sleep 3
j2=$(awk '{print $14+$15}' /proc/$p/stat); w2=$(cat /proc/$p/task/*/status | awk '/^voluntary/{s+=$2}END{print s}')
anon=$(awk '/RssAnon/{print int($2/1024)}' /proc/$p/status); rss=$(awk '/VmRSS/{print int($2/1024)}' /proc/$p/status); t=$(awk '/Threads/{print $2}' /proc/$p/status)
v=$(for f in /proc/$p/fdinfo/*; do awk '/drm-client-id/{c=$2}/drm-memory-vram/{print c,$2}' $f 2>/dev/null; done | sort -u | awk '{s+=$2}END{print int(s/1024)}')
echo "$name rss=$rss anon=$anon vram=$v threads=$t fds=$(ls /proc/$p/fd | wc -l) cpu=$(( (j2-j)*100/300 ))% wakeups/s=$(( (w2-w)/3 )) errors=$(grep -ciE 'error|cannot|fail' $S/out/$name.log)"
s=$(date +%s%N); kill -INT $p; wait $p; echo "  exit $? after $(( ($(date +%s%N)-s)/1000000 )) ms"
