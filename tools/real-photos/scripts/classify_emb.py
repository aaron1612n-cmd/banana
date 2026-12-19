"""Classify from saved embeddings. Writes data/cls_all.jsonl (key, phash, w, h, subject, subject_p, subject2, ripeness, ripeness_p)."""
import json, numpy as np, torch, open_clip, os

D = "/home/user/work/data"
SUBJECTS = {
    "bunch": ["a photo of a bunch of bananas", "a photo of a hand of bananas on a table", "several loose bananas lying together"],
    "single": ["a photo of a single banana", "one banana on its own", "a close-up of one banana fruit"],
    "peeled": ["a photo of a peeled banana showing the pale flesh", "sliced banana rounds on a plate",
               "a wild banana fruit cut open showing black seeds", "discarded banana peels"],
    "on-plant": ["a bunch of bananas hanging on a banana plant", "a green banana bunch growing on a tree",
                 "banana fruits developing on the stem of a banana plant"],
    "flower": ["a banana flower", "a purple banana blossom hanging from a plant", "a banana heart bud with red bracts",
               "a close-up of small banana flowers under a bract"],
    "plant": ["a banana plant with large leaves", "a banana tree in a garden", "the trunk and leaves of a banana tree",
              "a young banana plant sucker growing from the ground"],
    "plant-parts": ["a cross-section of a banana stem showing concentric rings", "a cut banana pseudostem",
                    "a close-up of a banana leaf surface", "a rolled-up young banana leaf", "banana roots and corm",
                    "a diseased banana leaf with brown spots"],
    "plantation": ["a banana plantation", "rows of banana trees in a field", "an aerial view of banana farms"],
    "market": ["bananas for sale at a market stall", "boxes of bananas in a shop", "a vendor selling bananas",
               "bananas being transported on a truck or bicycle", "stacks of banana bunches at a market"],
    "food": ["a dish made with bananas", "fried plantain on a plate", "banana bread or banana dessert",
             "banana chips or a banana snack"],
    "animals": ["a bird eating a banana", "a monkey or animal with bananas", "an insect on a banana plant",
                "a caterpillar or bug on a banana leaf"],
    "other": ["a coconut palm tree", "a tropical plant that is not a banana", "a photo of a person", "a document or text",
              "a building", "a drawing or painting", "a map", "a museum exhibit", "a small round berry in a hand",
              "a heliconia flower", "a bird of paradise flower", "a canna plant"],
}
RIPE = {
    "green": ["a photo of unripe green bananas", "bananas with a green peel"],
    "yellow": ["a photo of ripe yellow bananas with smooth unblemished peel", "clean bright yellow bananas with no spots"],
    "spotted": ["a photo of ripe bananas covered in many small brown freckles",
                "yellow bananas with lots of dark brown sugar spots, leopard pattern"],
    "brown": ["a photo of overripe bananas with a mostly brown and black peel", "rotten blackened bananas"],
    "red": ["a photo of red bananas with a dark red-purple peel"],
}

m, _, _ = open_clip.create_model_and_transforms("ViT-B-16", pretrained="datacomp_xl_s13b_b90k")
tok = open_clip.get_tokenizer("ViT-B-16"); m.eval()


def emb(d):
    with torch.no_grad():
        out = []
        for ps in d.values():
            e = m.encode_text(tok(ps)); e = e / e.norm(dim=-1, keepdim=True); e = e.mean(0); out.append((e / e.norm()).numpy())
    return list(d), np.stack(out)


sn, se = emb(SUBJECTS); rn, re_ = emb(RIPE)
# peeled-vs-whole probe trained on hand labels
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emblookup
from sklearn.linear_model import LogisticRegression
_HL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_labels.json")))
_E = emblookup.load()
_pk = [k for k in _HL["peeled"] if k in _E]
peel_probe = LogisticRegression(C=10, max_iter=3000, class_weight="balanced").fit(
    np.stack([_E[k] for k in _pk]), np.array([_HL["peeled"][k] for k in _pk]))
del _E
_, peel = emb({"peeled": ["a banana with the peel removed showing pale cream flesh", "a banana cut open showing the inside and seeds",
                          "slices of banana", "empty banana peels"],
               "intact": ["a whole unpeeled banana with its skin on", "whole bananas with intact peel", "a bunch of whole bananas"]})
_, cnt = emb({"single": ["exactly one banana", "a single banana fruit on its own"],
              "bunch": ["two or more bananas", "a hand of several bananas", "a pile of many bananas"]})
with open(f"{D}/cls_all.jsonl", "w") as out:
    for src in ("emb_inat", "emb_wm"):
        if not os.path.exists(f"{D}/{src}.keys"):
            continue
        keys = open(f"{D}/{src}.keys").read().split()
        E = np.fromfile(f"{D}/{src}.f16", dtype=np.float16).astype(np.float32)
        n = min(len(keys), E.size // 512); keys = keys[:n]; E = E[: n * 512].reshape(n, 512)
        meta = {}
        for l in open(f"{D}/{src}.meta.jsonl"):
            j = json.loads(l); meta[j["key"]] = j
        def sm(x):
            x = np.exp(x - x.max(1, keepdims=True)); return x / x.sum(1, keepdims=True)
        PS = sm(100 * E @ se.T); PR = sm(100 * E @ re_.T)
        PP = peel_probe.predict_proba(E)[:, 1:2]; PC = sm(100 * E @ cnt.T)
        FR = [sn.index(x) for x in ("bunch", "single", "peeled")]
        for k, ps, pr, pp, pc in zip(keys, PS, PR, PP, PC):
            mt = meta.get(k, {})
            o = np.argsort(ps)
            subj, sp = sn[o[-1]], float(ps[o[-1]])
            if subj in ("bunch", "single", "peeled"):
                fruit_p = float(ps[FR].sum())  # confidence it's loose fruit at all
                if pp[0] > 0.7:
                    subj = "peeled"
                else:
                    subj = "single" if pc[0] > 0.5 else "bunch"
                sp = fruit_p
            merged = {"green": pr[rn.index("green")], "yellow": pr[rn.index("yellow")],
                      "spotted-brown": pr[rn.index("spotted")] + pr[rn.index("brown")], "red": pr[rn.index("red")]}
            rmax = max(merged, key=merged.get); rp = float(merged[rmax])
            out.write(json.dumps({"key": k, "phash": mt.get("phash"), "w": mt.get("w"), "h": mt.get("h"),
                                  "subject": subj, "subject_p": round(sp, 3), "subject2": sn[o[-2]],
                                  "peeled_p": round(float(pp[0]), 3), "single_p": round(float(pc[0]), 3),
                                  "ripeness": rmax, "ripeness_p": round(rp, 3)}) + "\n")
print("ok")
