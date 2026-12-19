import json,sys,random
from PIL import Image,ImageDraw
rows=[r for r in json.load(open(sys.argv[1])) if r['ripeness']==sys.argv[2]]
random.seed(3);random.shuffle(rows);rows=rows[:40];S=150;cols=8
sh=Image.new('RGB',(cols*S,((len(rows)+cols-1)//cols)*(S+12)),'white');dr=ImageDraw.Draw(sh)
for i,r in enumerate(rows):
    im=Image.open(f"{r['dir']}/{r['key']}.jpg").convert('RGB');im.thumbnail((S,S));x,y=(i%cols)*S,(i//cols)*(S+12);sh.paste(im,(x,y));dr.text((x+2,y+S),f"{i} {r['ripeness_p']}",fill='black')
sh.save(sys.argv[3])
