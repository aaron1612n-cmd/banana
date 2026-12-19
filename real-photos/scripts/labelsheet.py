"""labelsheet.py keys.txt out.png : grid of images with index, numbered, from list of keys"""
import sys
from PIL import Image,ImageDraw
keys=[l.strip() for l in open(sys.argv[1]) if l.strip()]
S=125;cols=8
sh=Image.new('RGB',(cols*S,((len(keys)+cols-1)//cols)*(S+12)),'white');dr=ImageDraw.Draw(sh)
for i,k in enumerate(keys):
    d='inat' if k.startswith('inat_') else 'commons'
    im=Image.open(f'/home/user/work/raw/{d}/{k}.jpg').convert('RGB');im.thumbnail((S,S));x,y=(i%cols)*S,(i//cols)*(S+12);sh.paste(im,(x,y));dr.text((x+2,y+S),str(i),fill='black')
sh.save(sys.argv[2])
