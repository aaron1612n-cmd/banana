"""Zero-shot CLIP sorting of banana photos: subject + ripeness. Writes jsonl with scores and a dedupe hash."""
import json, os, sys, glob
import torch, open_clip, imagehash
from PIL import Image

torch.set_num_threads(4)
SUBJECTS = {
    "bunch": ["a photo of a bunch of bananas", "a photo of a hand of bananas on a table", "a cluster of loose bananas"],
    "single": ["a photo of a single banana", "one banana on its own", "a close-up of one banana fruit"],
    "peeled": ["a photo of a peeled banana", "sliced banana pieces", "a half-peeled banana with the peel open"],
    "on-plant": ["a bunch of bananas hanging on a banana plant", "a green banana bunch growing on a tree",
                 "banana fruits developing on the stem of a banana plant"],
    "flower": ["a banana flower", "a purple banana blossom hanging from a plant", "a banana heart bud with red bracts"],
    "plant": ["a banana plant with large leaves", "a banana tree in a garden", "the trunk and leaves of a banana tree"],
    "plantation": ["a banana plantation", "rows of banana trees in a field", "an aerial view of banana farms"],
    "market": ["bananas for sale at a market stall", "boxes of bananas in a shop", "a vendor selling bananas",
               "bananas being transported on a truck or bicycle"],
    "food": ["a dish made with bananas", "fried plantain on a plate", "banana bread or banana dessert"],
    "animals": ["a bird eating a banana", "a monkey or animal with bananas", "an insect on a banana plant"],
    "other": ["a coconut palm tree", "a tropical plant that is not a banana", "a photo of a person", "a document or text", "a building", "an animal", "a drawing or painting",
              "a photo of a dry leaf", "a map", "a museum exhibit"],
}
RIPE = {
    "green": ["unripe green bananas", "bright green banana peel"],
    "yellow": ["ripe yellow bananas", "a perfectly yellow banana peel"],
    "spotted": ["ripe bananas with brown sugar spots", "a yellow banana covered in small brown speckles"],
    "brown": ["overripe brown bananas", "a black, rotten banana peel"],
    "red": ["red bananas with a reddish purple peel"],
}
FRUIT = {"bunch", "single", "peeled", "market"}

model, _, pre = open_clip.create_model_and_transforms("ViT-B-16", pretrained="datacomp_xl_s13b_b90k")
tok = open_clip.get_tokenizer("ViT-B-16")
model.eval()


def emb_classes(d):
    names, embs = [], []
    with torch.no_grad():
        for k, prompts in d.items():
            e = model.encode_text(tok(prompts)); e = e / e.norm(dim=-1, keepdim=True)
            e = e.mean(0); e = e / e.norm()
            names.append(k); embs.append(e)
    return names, torch.stack(embs)


sn, se = emb_classes(SUBJECTS)
rn, re_ = emb_classes(RIPE)
files = sorted(glob.glob(os.path.join(sys.argv[1], "*.jpg")))
out_path = sys.argv[2]
done = set()
if os.path.exists(out_path):
    done = {json.loads(l)["key"] for l in open(out_path)}
files = [f for f in files if os.path.basename(f)[:-4] not in done]
out = open(out_path, "a")
B = 32
for i in range(0, len(files), B):
    batch, keys, hashes, sizes = [], [], [], []
    for f in files[i:i + B]:
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        batch.append(pre(im)); keys.append(os.path.basename(f)[:-4])
        hashes.append(str(imagehash.phash(im))); sizes.append(im.size)
    if not batch:
        continue
    with torch.no_grad():
        ie = model.encode_image(torch.stack(batch)); ie = ie / ie.norm(dim=-1, keepdim=True)
        ps = (100 * ie @ se.T).softmax(-1)
        pr = (100 * ie @ re_.T).softmax(-1)
    for k, h, s, a, b in zip(keys, hashes, sizes, ps, pr):
        si = int(a.argmax()); ri = int(b.argmax())
        out.write(json.dumps({"key": k, "phash": h, "w": s[0], "h": s[1],
                              "subject": sn[si], "subject_p": round(float(a[si]), 3),
                              "subject2": sn[int(a.argsort()[-2])],
                              "ripeness": rn[ri], "ripeness_p": round(float(b[ri]), 3)}) + "\n")
    out.flush()
    if (i // B) % 20 == 0:
        print(i + len(batch), "/", len(files), flush=True)
print("DONE")
