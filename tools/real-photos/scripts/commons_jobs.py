import json,hashlib,re,urllib.parse
n=0
with open('/home/user/work/data/commons_jobs.jsonl','w') as f:
  for l in open('/home/user/work/data/commons_meta.jsonl'):
    j=json.loads(l); u=j.get('thumb')
    if not u: continue
    if 'upload.wikimedia.org' in u:
        m=re.match(r'https://upload\.wikimedia\.org/wikipedia/commons/(\w)/(\w\w)/([^?]+)',u)
        w=j.get('w') or 0
        size=330 if w>330 else 250 if w>250 else 120 if w>120 else 0
        if not m or not size: continue
        u=f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{m[3]}/{size}px-{m[3]}'
    k='wm_'+hashlib.md5(j['title'].encode()).hexdigest()[:12]
    f.write(json.dumps({'key':k,'url':u})+'\n'); n+=1
print(n)
