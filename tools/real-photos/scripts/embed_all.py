"""Embed every jpg in a folder with CLIP; append to <out>.f16 (N x 512) + <out>.keys; also phash/size to <out>.meta.jsonl. Resumable."""
import sys, os, glob, json, torch, open_clip, imagehash, numpy as np
from PIL import Image
torch.set_num_threads(4)
src, out = sys.argv[1], sys.argv[2]
m,_,pre=open_clip.create_model_and_transforms('ViT-B-16',pretrained='datacomp_xl_s13b_b90k'); m.eval()
done=set(open(out+'.keys').read().split()) if os.path.exists(out+'.keys') else set()
files=[f for f in sorted(glob.glob(src+'/*.jpg')) if os.path.basename(f)[:-4] not in done]
fe=open(out+'.f16','ab'); fk=open(out+'.keys','a'); fm=open(out+'.meta.jsonl','a')
for i in range(0,len(files),32):
    ims,keys,meta=[],[],[]
    for f in files[i:i+32]:
        k=os.path.basename(f)[:-4]
        try: im=Image.open(f).convert('RGB')
        except Exception: 
            fm.write(json.dumps({'key':k,'bad':True})+'\n'); continue
        ims.append(pre(im)); keys.append(k); meta.append({'key':k,'phash':str(imagehash.phash(im)),'w':im.size[0],'h':im.size[1]})
    if not ims: continue
    with torch.no_grad():
        e=m.encode_image(torch.stack(ims)); e=e/e.norm(dim=-1,keepdim=True)
    fe.write(e.numpy().astype(np.float16).tobytes()); fk.write('\n'.join(keys)+'\n')
    for x in meta: fm.write(json.dumps(x)+'\n')
    fe.flush(); fk.flush(); fm.flush()
    if (i//32)%50==0: print(i+len(ims),'/',len(files),flush=True)
print('DONE')
