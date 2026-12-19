"""Fetch license, author, thumbnail url for each Commons file."""
import json, sys, re, html
sys.path.insert(0, ".")
from wm import api

src = json.load(open(sys.argv[1]))["files"]
out_path = sys.argv[2]
done = set()
try:
    for l in open(out_path):
        done.add(json.loads(l)["title"])
except FileNotFoundError:
    pass
out = open(out_path, "a")
titles = [t for t in src if t not in done]


def clean(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return html.unescape(s).strip()


for i in range(0, len(titles), 20):
    batch = titles[i:i + 20]
    d = api(action="query", prop="imageinfo|categories", titles="|".join(batch), iiprop="url|extmetadata|size|mime",
            iiurlwidth="500", iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|Credit|ImageDescription|DateTimeOriginal|UsageTerms",
            cllimit="max", clshow="!hidden")
    for p in d["query"]["pages"]:
        ii = (p.get("imageinfo") or [None])[0]
        if not ii:
            continue
        em = ii.get("extmetadata", {})
        g = lambda k: (em.get(k) or {}).get("value")
        out.write(json.dumps({
            "title": p["title"], "src_cat": src.get(p["title"]),
            "cats": [c["title"][9:] for c in p.get("categories", [])],
            "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
            "w": ii.get("width"), "h": ii.get("height"), "mime": ii.get("mime"),
            "license": g("LicenseShortName"), "license_url": g("LicenseUrl"),
            "author": clean(g("Artist"))[:300], "desc": clean(g("ImageDescription"))[:300],
            "date": clean(g("DateTimeOriginal"))[:40],
        }) + "\n")
    out.flush()
    print(i + len(batch), "/", len(titles), flush=True)
print("DONE")
