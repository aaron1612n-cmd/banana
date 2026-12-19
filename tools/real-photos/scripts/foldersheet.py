import sys,os,random
from PIL import Image, ImageDraw
d,out=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 40
fs=sorted(f for f in os.listdir(d) if f.endswith('.jpg')); random.seed(2); random.shuffle(fs); fs=fs[:n]
S=150;cols=8
sh=Image.new('RGB',(cols*S,((len(fs)+cols-1)//cols)*(S+12)),'white'); dr=ImageDraw.Draw(sh)
for i,f in enumerate(fs):
    im=Image.open(os.path.join(d,f)).convert('RGB'); im.thumbnail((S,S)); x,y=(i%cols)*S,(i//cols)*(S+12); sh.paste(im,(x,y)); dr.text((x+2,y+S),str(i),fill='black')
sh.save(out)
