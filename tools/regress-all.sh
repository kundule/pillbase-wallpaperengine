#!/bin/bash
# usage: regress-all.sh <outdir>  — old (/opt) vs new (build) for every scene in the library
export S=$1; mkdir -p $S
T=/home/trevor/Ricelin/pkgs/linux-wallpaperengine-git/tools
W=/home/trevor/.local/share/Steam/steamapps/workshop/content/431960
for d in ${IDS:+$(for i in $IDS; do echo $W/$i/; done)}${IDS:-$W/*/}; do
  id=$(basename $d)
  grep -qi '"type"[^,]*scene' $d/project.json 2>/dev/null || continue
  timeout 100 $T/shot.sh /opt/linux-wallpaperengine $id old_$id &
  timeout 100 $T/shot.sh /home/trevor/Ricelin/pkgs/linux-wallpaperengine-git/build/output $id new_$id
  wait; echo "done $id"
done
