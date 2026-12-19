"""Merge metadata + classifier output, dedupe, lay out the sorted folder tree, write catalog + credits."""
import csv, json, os, sys, hashlib, collections, shutil

W = "/home/user/work"
OUT = sys.argv[1] if len(sys.argv) > 1 else f"{W}/banana-photos"
UNSURE = 0.40

LIC_URL = {"cc0": "https://creativecommons.org/publicdomain/zero/1.0/",
           "cc-by": "https://creativecommons.org/licenses/by/4.0/",
           "cc-by-sa": "https://creativecommons.org/licenses/by-sa/4.0/",
           "cc-by-nc": "https://creativecommons.org/licenses/by-nc/4.0/",
           "cc-by-nc-sa": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
           "cc-by-nd": "https://creativecommons.org/licenses/by-nd/4.0/",
           "cc-by-nc-nd": "https://creativecommons.org/licenses/by-nc-nd/4.0/"}


def any_use(lic):
    l = (lic or "").lower()
    return not ("nc" in l.replace("-", " ").split() or "-nc" in l or " nc" in l or "nd" in l.replace("-", " ").split() or "-nd" in l or " nd" in l)


recs = {}
# iNaturalist
for l in open(f"{W}/data/inat.jsonl"):
    j = json.loads(l)
    k = f"inat_{j['photo_id']}"
    if k in recs:
        continue
    lic = j["license"]
    recs[k] = dict(key=k, source="iNaturalist", source_url=j["obs_url"],
                   author=(j.get("attribution") or "").replace("(c) ", "").split(", some rights")[0].split(", no rights")[0],
                   attribution=j.get("attribution") or "", license=lic.upper().replace("CC-", "CC ").replace("-", "-"),
                   license_url=LIC_URL.get(lic, ""), any_use=lic in ("cc0", "cc-by", "cc-by-sa"),
                   place=j.get("place") or "", date=j.get("date") or "",
                   title=f"{j.get('taxon') or ''} ({j.get('common') or ''}), iNaturalist observation {j['obs_id']}",
                   note=";".join(j.get("annotations") or []), tags="")
# Commons
if os.path.exists(f"{W}/data/commons_meta.jsonl"):
    for l in open(f"{W}/data/commons_meta.jsonl"):
        j = json.loads(l)
        k = "wm_" + hashlib.md5(j["title"].encode()).hexdigest()[:12]
        lic = j.get("license") or ""
        recs[k] = dict(key=k, source="Wikimedia Commons", source_url=j.get("page") or "",
                       author=j.get("author") or "", attribution=f"{j.get('author') or 'Unknown'}, {lic}, via Wikimedia Commons",
                       license=lic, license_url=j.get("license_url") or "", any_use=any_use(lic),
                       place="", date=j.get("date") or "", title=j["title"][5:], note=j.get("desc") or "",
                       tags="; ".join(j.get("cats") or []))

cls = {}
for f in ("cls_all.jsonl",):
    p = f"{W}/data/{f}"
    if os.path.exists(p):
        for l in open(p):
            j = json.loads(l); cls[j["key"]] = j

# tiny images out
rows = []
for k, c in cls.items():
    if k not in recs or min(c["w"], c["h"]) < 120:
        continue
    r = dict(recs[k]); r.update(subject=c["subject"], subject_p=c["subject_p"], ripeness=c["ripeness"],
                                ripeness_p=c["ripeness_p"], phash=c["phash"], w=c["w"], h=c["h"])
    rows.append(r)

# near-duplicate removal (phash hamming <= 4), prefer larger image then Commons
rows.sort(key=lambda r: (-(r["w"] * r["h"]), r["source"] != "Wikimedia Commons", r["key"]))
buckets = [collections.defaultdict(list) for _ in range(5)]
kept, dups = [], 0
for r in rows:
    h = int(r["phash"], 16)
    parts = [(h >> (13 * i)) & 0x1FFF if i < 4 else h >> 52 for i in range(5)]
    cand = set()
    for i, p in enumerate(parts):
        cand.update(buckets[i].get(p, []))
    if any(bin(h ^ c).count("1") <= 4 for c in cand):
        dups += 1
        continue
    for i, p in enumerate(parts):
        buckets[i][p].append(h)
    kept.append(r)

RIPE_FRUIT = {"green": "green", "yellow": "yellow", "spotted-brown": "spotted-or-overripe", "red": "red-variety"}
RIPE_MIN = 0.7


def folder(r):
    s, rp = r["subject"], r["ripeness"]
    if s == "other":
        return "9-probably-not-banana"
    if r["subject_p"] < UNSURE:
        return "8-hard-to-tell"
    if s in ("bunch", "single"):
        return f"1-fruit/{'bunches' if s == 'bunch' else 'single-bananas'}/{RIPE_FRUIT[rp] if r['ripeness_p'] >= RIPE_MIN else 'mixed-or-in-between'}"
    if s == "peeled":
        return "1-fruit/peeled-sliced-and-cut-open"
    if s == "market":
        return "1-fruit/markets-and-transport"
    if s == "on-plant":
        return "2-growing/fruit-on-the-plant/" + ("green" if rp in ("green", "red") else "ripening-or-ripe")
    return {"flower": "2-growing/flowers", "plant": "2-growing/whole-plants", "plant-parts": "2-growing/stems-leaves-and-roots", "plantation": "2-growing/plantations",
            "food": "3-food-and-dishes", "animals": "4-with-animals"}[s]


if os.path.exists(OUT):
    shutil.rmtree(OUT)
counts = collections.Counter()
for r in kept:
    r["folder"] = folder(r)
    src = f"{W}/raw/{'inat' if r['key'].startswith('inat_') else 'commons'}/{r['key']}.jpg"
    d = f"{OUT}/{r['folder']}"
    os.makedirs(d, exist_ok=True)
    r["file"] = f"{r['folder']}/{r['key']}.jpg"
    os.link(src, f"{OUT}/{r['file']}")
    counts[r["folder"]] += 1

kept.sort(key=lambda r: (r["folder"], -r["subject_p"], r["key"]))
cols = ["file", "folder", "subject", "subject_confidence", "ripeness", "ripeness_confidence", "source", "source_url",
        "author", "license", "license_url", "free_for_any_use", "attribution", "place", "date", "width", "height", "title",
        "description_or_annotations", "commons_categories"]
with open(f"{OUT}/catalog.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols)
    for r in kept:
        w.writerow([r["file"], r["folder"], r["subject"], r["subject_p"], r["ripeness"] if r["folder"].startswith(("1-fruit/b", "1-fruit/s", "2-growing/fruit")) else "",
                    r["ripeness_p"] if r["folder"].startswith(("1-fruit/b", "1-fruit/s", "2-growing/fruit")) else "",
                    r["source"], r["source_url"], r["author"], r["license"], r["license_url"], "yes" if r["any_use"] else "no",
                    r["attribution"], r["place"], r["date"], r["w"], r["h"], r["title"], r["note"], r["tags"]])
json.dump({"total": len(kept), "duplicates_removed": dups, "folders": dict(sorted(counts.items())),
           "free_for_any_use": sum(r["any_use"] for r in kept),
           "by_source": dict(collections.Counter(r["source"] for r in kept))}, open(f"{W}/data/summary.json", "w"), indent=1)
print(open(f"{W}/data/summary.json").read())

# ---------- README + overview ----------
S = json.load(open(f"{W}/data/summary.json"))
lines = ["# Real banana photos", "",
         f"{S['total']:,} real, openly licensed photos of bananas, sorted by what they show.",
         f"Sources: " + ", ".join(f"{v:,} from {k}" for k, v in S["by_source"].items()) + ".",
         f"{S['duplicates_removed']:,} near-duplicate photos were removed.", "",
         "## Folders", ""]
for k, v in S["folders"].items():
    lines.append(f"- `{k}/`: {v:,}")
lines += ["", "## How it was sorted", "",
          "Every photo was sorted by an image model (CLIP), tuned and checked against about 260 photos labeled by eye.",
          "- Subject folders (flowers, plants, fruit on the plant, plantations, bunches, single bananas) were right for roughly 9 in 10 photos in spot checks.",
          "- Ripeness is only filed into green / yellow / spotted-or-overripe / red when the model was confident; everything else is in `mixed-or-in-between`.",
          "- `8-hard-to-tell/` holds photos the model could not place, and `9-probably-not-banana/` holds photos that look like something else (people, notes, other plants). They are kept rather than thrown away.",
          "- `catalog.csv` has the model's confidence for each photo, so you can re-sort by it.", "",
          "## Licenses and credit", "",
          "Every photo has its author, license and source link in `catalog.csv` (the `attribution` column is ready to paste).",
          f"- {S['free_for_any_use']:,} photos are free for any use, including commercial (CC0, public domain, CC BY, CC BY-SA). Filter `free_for_any_use = yes`.",
          "- The rest are non-commercial (CC BY-NC and similar) or no-derivatives licenses. They are fine for personal use with credit, not for selling.",
          "- If you share or publish a photo, credit the author as shown in `attribution` and link the license.", "",
          "Images are 500px on the long side (iNaturalist 'medium' size, Wikimedia Commons 500px thumbnails).", ""]
open(f"{OUT}/README.md", "w").write("\n".join(lines))

from PIL import Image, ImageDraw
import random
folders = list(S["folders"])
T = 110; per = 9
ov = Image.new("RGB", (per * T + 260, len(folders) * T), "white"); dr = ImageDraw.Draw(ov)
for i, fo in enumerate(folders):
    fs = sorted(os.listdir(f"{OUT}/{fo}")); random.seed(i); random.shuffle(fs)
    dr.text((8, i * T + T // 2 - 14), fo.replace("/", " /\n"), fill="black")
    for j, f in enumerate(fs[:per]):
        im = Image.open(f"{OUT}/{fo}/{f}").convert("RGB"); im = im.resize((T - 4, T - 4)) if False else im
        im.thumbnail((T - 4, T - 4)); ov.paste(im, (260 + j * T, i * T + 2))
ov.save(f"{OUT}/overview.jpg", quality=85)
print("README + overview written")
