#!/bin/sh
# usage: dl_curl.sh jobs.jsonl outdir parallel
jobs=$1; out=$2; par=$3
mkdir -p "$out"
python3 -I -c "
import json,sys,os
for l in open(sys.argv[1]):
    j=json.loads(l); p=os.path.join(sys.argv[2],j['key']+'.jpg')
    if not os.path.exists(p): print(j['url']+'\t'+p)
" "$jobs" "$out" | xargs -d '\n' -P "$par" -n 1 sh -c '
u=$(printf %s "$1" | cut -f1); p=$(printf %s "$1" | cut -f2)
if curl -sf --retry 3 --retry-delay 3 --max-time 60 --retry-all-errors -A "BananaPhotoCatalog/1.0 (personal openly-licensed photo collection) curl/8" -o "$p.part" "$u"; then mv "$p.part" "$p"; else rm -f "$p.part"; echo "$u" >> "'"$out"'/_failed.txt"; fi
sleep 0.2' _
echo DONE
