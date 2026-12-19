#!/bin/sh
# Zip the sorted tree into parts under the project folder.
set -e
SRC=/home/user/work/banana-photos
DST=/mnt/project-files/banana-photos
mkdir -p "$DST/"
cd "$SRC"
cp catalog.csv README.md "$DST/"
[ -f overview.jpg ] && cp overview.jpg "$DST/"
zip -q -r -0 "$DST/banana-photos-1-fruit.zip" 1-fruit README.md catalog.csv
zip -q -r -0 "$DST/banana-photos-3-4-food-animals-and-unsure.zip" 3-food-and-dishes 4-with-animals 8-hard-to-tell 9-probably-not-banana README.md
for d in flowers fruit-on-the-plant plantations stems-leaves-and-roots; do
  zip -q -r -0 "$DST/banana-photos-2-growing-$d.zip" "2-growing/$d" README.md
done
# whole-plants is big: split into parts of ~12,000 files
ls 2-growing/whole-plants | sort > /tmp/wp.txt
split -l 12000 -d /tmp/wp.txt /tmp/wp_part_
i=1
for p in /tmp/wp_part_*; do
  sed 's#^#2-growing/whole-plants/#' "$p" | zip -q -0 "$DST/banana-photos-2-growing-whole-plants-part$i.zip" -@
  i=$((i+1))
done
rm -f /tmp/wp_part_*
ls -la "$DST/"
echo DONE
