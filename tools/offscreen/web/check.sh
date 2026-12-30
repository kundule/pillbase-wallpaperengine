#!/bin/bash
# check.sh <engine folder>: a hostile web wallpaper, one that leaves for a local address, and a hostile media player.
# Needs S, an empty work folder. Look at out/web.png: "ok" lines work ("ok fetch cors site" can't: the test server is
# local), "BAD" lines say NO. pub/ is the same for the real internet, run by hand without --unshare-net.
set -e; S=$(realpath "${S:?set S to an empty work folder}"); export S; D=$(realpath "$1"); here=$(dirname "$(realpath "$0")")
cp -r "$here"/{wall,nav,srv.py,attack.sh,hostile.py,cover.sh} "$S/"; mkdir -p "$S/cov"
printf '127.0.0.1 localhost rebind.example.com\n' > "$S/hosts"
sed 's#--clearenv#--ro-bind $S/hosts /etc/hosts --ro-bind '"$D $D"' --clearenv#; s#cp -n .*#:#' "$here/../rigx.sh" > "$S/rig.sh"
magick -size 300x300 xc:'#ff0000' "$S/cov/red cover.png"; magick -size 300x300 xc:'#00ff00' "$S/cov/green.png"; magick -size 9000x100 xc:'#0000ff' "$S/cov/wide.png"
[ -p "$S/cov/pipe.png" ] || mkfifo "$S/cov/pipe.png"
bash "$S/rig.sh" attack.sh "$D" web "$S/wall" > "$S/r1" 2>&1 & bash "$S/rig.sh" attack.sh "$D" nav "$S/nav" > "$S/r2" 2>&1 &
bash "$S/rig.sh" cover.sh "$D" cover full > "$S/r3" 2>&1 & wait
grep -hE '^[a-z]+ (alive|DIED)|^exit ' "$S"/r[123]
bad=0; for n in web nav; do [ -s "$S/out/$n.png" ] && [ ! -s "$S/out/$n.hits" ] || { echo "FAIL $n: a local server was reached, or no picture"; cat "$S/out/$n.hits"; bad=1; }; done
[ "$(grep -hc 'exit 0' "$S/r1" "$S/r2" "$S/r3" | tr -d '\n')" = 111 ] || { echo 'FAIL: an engine did not end well'; bad=1; }
red=$(magick "$S/out/cover.png" -fill black +opaque '#ff0000' -format '%[fx:int(mean.r*w*h)]' info:); [ "$red" -gt 10000 ] || { echo "FAIL cover: the good cover after the bad ones is not shown ($red)"; bad=1; }
mkdir -p "$S/n"; S=$S/n bash "$here/netcheck.sh" "$D" || bad=1   # every other road to the home network
[ $bad = 0 ] && echo ok; exit $bad
