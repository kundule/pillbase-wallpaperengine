# cover.sh <engine> <name> <mode>
python3 $S/hostile.py $S/cov $3 > $S/out/$2.player 2>&1 & f=$!; sleep .5
cd $1; export LD_LIBRARY_PATH=$1:$1/lib SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/dev/null; ulimit -c 0
./linux-wallpaperengine --silent --layer background --no-fullscreen-pause --fps 30 --screen-root Virtual-0 --bg $HOME/.local/share/Steam/steamapps/workshop/content/431960/3151551777 --scaling fill --screenshot $S/out/$2.png --screenshot-delay 600 > $S/out/$2.log 2>&1 & p=$!
sleep 27; if kill -0 $p; then echo "$2 alive"; else wait $p; echo "$2 DIED $?"; fi; kill -INT $p; wait $p; echo "exit $?"; kill $f; grep -c sent $S/out/$2.player
