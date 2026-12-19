import numpy as np
from PIL import Image, ImageFilter
def features(path):
    im=Image.open(path).convert('RGB'); im.thumbnail((256,256))
    hsv=np.asarray(im.convert('HSV')).astype(float)/255.0
    h,s,v=hsv[...,0]*360,hsv[...,1],hsv[...,2]
    yellow=(h>=35)&(h<=65)&(s>0.35)&(v>0.45)
    green=(h>65)&(h<=110)&(s>0.3)&(v>0.25)
    brown=(h<35)&(s>0.3)&(v<0.55)&(v>0.08)
    dark=(v<0.35)
    # region around yellow fruit: close yellow mask
    m=Image.fromarray((yellow*255).astype('uint8'))
    region=np.asarray(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(5)))>0
    inside=region&~yellow
    fruit=yellow.sum()+1
    return dict(yellow=yellow.mean(), green=green.mean(), brown=brown.mean(),
                spot=((inside&(dark|brown)).sum())/fruit, yfrac=yellow.sum()/(yellow.sum()+green.sum()+brown.sum()+1))
