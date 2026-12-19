"""Walk the Commons category tree under banana roots, record files and the category they came from."""
import json, sys, re
sys.path.insert(0, ".")
from wm import api_all

ROOTS = ["Category:Bananas", "Category:Musa", "Category:Banana trees", "Category:Banana flowers",
         "Category:Musa acuminata", "Category:Musa balbisiana", "Category:Musa × paradisiaca"]
MAXDEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 5
BLOCK = re.compile(r"(?i)(\bart\b|in art|song|republic|boat|ship|museum|paper|fiber|fibre|speech|iconograf|religion|"
                   r"logo|stamp|poster|drawing|illustration|painting|sculpture|cartoon|emoji|clip ?art|costume|"
                   r"flag|coat of arms|banknote|coin|toy|tattoo|graffiti|mural|advert|label|sticker|"
                   r"film|movie|music|band\b|album|game|video|people with|bananas in pyjamas|"
                   r"text|book|map|chart|diagram|svg|sign|leaves|leaf|banana yields|holder|cake|bread|"
                   r"split|dessert|chips|beer|wine|liqueur|ketchup|candy|ice cream)")

out = sys.argv[1]
seen_cats = set()
files = {}
queue = [(r, 0) for r in ROOTS]
while queue:
    cat, depth = queue.pop(0)
    if cat in seen_cats:
        continue
    seen_cats.add(cat)
    n = 0
    for d in api_all(action="query", list="categorymembers", cmtitle=cat, cmtype="file|subcat", cmlimit="500"):
        for m in d.get("query", {}).get("categorymembers", []):
            t = m["title"]
            if m["ns"] == 14:
                if depth < MAXDEPTH and t not in seen_cats and not BLOCK.search(t[9:]):
                    queue.append((t, depth + 1))
            elif m["ns"] == 6:
                if re.search(r"(?i)\.(jpe?g|png|webp)$", t):
                    files.setdefault(t, cat)
                    n += 1
    print(f"{depth} {cat}: +{n} files (total {len(files)}, queue {len(queue)})", flush=True)

json.dump({"files": files, "cats": sorted(seen_cats)}, open(out, "w"))
print("DONE", len(files), "files from", len(seen_cats), "categories")
