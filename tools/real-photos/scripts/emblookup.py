import numpy as np
D='/home/user/work/data'
def load():
    out={}
    for src in ('emb_inat','emb_wm'):
        try: keys=open(f'{D}/{src}.keys').read().split()
        except FileNotFoundError: continue
        E=np.fromfile(f'{D}/{src}.f16',dtype=np.float16).astype(np.float32); n=min(len(keys),E.size//512)
        E=E[:n*512].reshape(n,512)
        for k,e in zip(keys[:n],E): out[k]=e
    return out
