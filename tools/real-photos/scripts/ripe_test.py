import torch,open_clip,numpy as np,json,sys
torch.set_num_threads(2)
m,_,_=open_clip.create_model_and_transforms('ViT-B-16',pretrained='datacomp_xl_s13b_b90k'); tok=open_clip.get_tokenizer('ViT-B-16'); m.eval()
def te(ps):
    with torch.no_grad():
        e=m.encode_text(tok(ps)); e=e/e.norm(dim=-1,keepdim=True); e=e.mean(0); return (e/e.norm()).numpy()
C={
 'green':['a photo of unripe green bananas','bananas with a green peel'],
 'yellow':['a photo of ripe yellow bananas with smooth unblemished peel','clean bright yellow bananas with no spots'],
 'spotted':['a photo of ripe bananas covered in many small brown freckles','yellow bananas with lots of dark brown sugar spots, leopard pattern'],
 'brown':['a photo of overripe bananas with a mostly brown and black peel','rotten blackened bananas'],
 'red':['a photo of red bananas with a dark red-purple peel'],
}
names=list(C); T=np.stack([te(C[k]) for k in names])
E=np.load(sys.argv[1]); paths=[l.strip() for l in open(sys.argv[2])]
P=np.exp(100*E@T.T); P/=P.sum(1,keepdims=True)
out=[]
for p,pr in zip(paths,P):
    out.append({'key':p.split('/')[-1][:-4],'dir':p.rsplit('/',1)[0],'ripeness':names[pr.argmax()],'ripeness_p':round(float(pr.max()),3),'subject':''})
json.dump(out,open(sys.argv[3],'w'))
import collections; print(collections.Counter(o['ripeness'] for o in out))
