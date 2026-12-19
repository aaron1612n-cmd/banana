#!/bin/sh
# Zip 2-growing subfolders in parts of <=8000 files (~1 GB each; the project folder refuses files near 2 GB)
set -e
SRC=/home/user/work/banana-photos; DST=/mnt/project-files/banana-photos
cd "$SRC"
for d in flowers fruit-on-the-plant plantations stems-leaves-and-roots whole-plants; do
  find "2-growing/$d" -type f | sort > /tmp/pk.txt
  n=$(wc -l < /tmp/pk.txt)
  if [ "$n" -le 8000 ]; then
    zip -q -0 "$DST/banana-photos-2-growing-$d.zip" -@ < /tmp/pk.txt
  else
    rm -f /tmp/pk_part_*; split -l 8000 -d /tmp/pk.txt /tmp/pk_part_
    i=1; for p in /tmp/pk_part_*; do zip -q -0 "$DST/banana-photos-2-growing-$d-part$i.zip" -@ < "$p"; i=$((i+1)); done
  fi
  echo "done $d"
done
echo DONE
