# attack.sh <engine folder> <name> <wallpaper folder>
D=$1; python3 -I $S/srv.py $S/out/$2.hits $S/wall/red.png & s=$!; sleep .5
cd $D; export LD_LIBRARY_PATH=$D:$D/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/dev/null; ulimit -c 0
./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 --screen-root Virtual-0 --bg $3 --scaling fill --screenshot $S/out/$2.png --screenshot-delay 300 > $S/out/$2.log 2>&1 & p=$!
sleep 16; kill -0 $p && echo "$2 alive"; kill -INT $p; wait $p; echo "exit $?"; kill $s; sort $S/out/$2.hits | uniq -c
