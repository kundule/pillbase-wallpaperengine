#!/bin/bash
S=${S:-/tmp/claude-1000/s/069340223251/scratchpad}
NEW=/home/trevor/Ricelin/pkgs/linux-wallpaperengine-git/build/output
OLD=/opt/linux-wallpaperengine
for id in 2212279721 2311315748 2449733098 2826643824 2890355714 2961962338; do
  timeout 100 /home/trevor/Ricelin/pkgs/linux-wallpaperengine-git/tools/shot.sh $OLD $id old_$id
  timeout 100 /home/trevor/Ricelin/pkgs/linux-wallpaperengine-git/tools/shot.sh $NEW $id new_$id
  echo "done $id"
done
