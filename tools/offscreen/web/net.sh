# net.sh <engine folder> <name> <wallpaper folder>, inside the sandbox
python3 -I $S/net.py $S/out/$2.jsonl $S/net > $S/out/$2.srv 2>&1 & s=$!; until grep -q ready $S/out/$2.srv; do kill -0 $s || exit 1; sleep .2; done
cd $1; export LD_LIBRARY_PATH=$1:$1/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/dev/null; ulimit -c 0
./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 --screen-root Virtual-0 --bg $3 --scaling fill --screenshot $S/out/$2.png --screenshot-delay 300 > $S/out/$2.log 2>&1 & p=$!
sleep 28; kill -0 $p && echo "$2 alive"; kill -INT $p; wait $p; echo "exit $?"; kill $s
