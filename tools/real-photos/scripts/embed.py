"""Save CLIP image embeddings for files listed (one path per line)."""
import sys, torch, open_clip, numpy as np
from PIL import Image
torch.set_num_threads(4)
m,_,pre=open_clip.create_model_and_transforms('ViT-B-16',pretrained='datacomp_xl_s13b_b90k'); m.eval()
paths=[l.strip() for l in open(sys.argv[1]) if l.strip()]
E=[]
for i in range(0,len(paths),32):
    with torch.no_grad():
        x=torch.stack([pre(Image.open(p).convert('RGB')) for p in paths[i:i+32]])
        e=m.encode_image(x); e=e/e.norm(dim=-1,keepdim=True); E.append(e.numpy())
np.save(sys.argv[2],np.concatenate(E)); print(len(paths))
