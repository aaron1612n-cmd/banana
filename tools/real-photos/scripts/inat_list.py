"""List every openly licensed photo of genus Musa (bananas) on iNaturalist."""
import json, sys, time, urllib.request, urllib.parse

UA = "BananaPhotoCatalog/1.0 (personal openly-licensed photo collection)"
LIC = "cc0,cc-by,cc-by-sa,cc-by-nc,cc-by-nc-sa,cc-by-nd,cc-by-nc-nd"
out = open(sys.argv[1], "w")
id_above = 0
n_obs = n_ph = 0
while True:
    q = urllib.parse.urlencode(dict(taxon_id=62911, photo_license=LIC, per_page=200, order="asc",
                                    order_by="id", id_above=id_above))
    for attempt in range(8):
        try:
            req = urllib.request.Request("https://api.inaturalist.org/v1/observations?" + q, headers={"User-Agent": UA})
            d = json.load(urllib.request.urlopen(req, timeout=60))
            break
        except Exception as e:
            time.sleep(5 * (attempt + 1))
    else:
        raise SystemExit("api failed")
    res = d["results"]
    if not res:
        break
    for o in res:
        id_above = o["id"]
        n_obs += 1
        ann = []
        for a in o.get("annotations") or []:
            ann.append(f'{(a.get("controlled_attribute") or {}).get("label","")}={(a.get("controlled_value") or {}).get("label","")}')
        for p in o.get("photos") or []:
            if not p.get("license_code"):
                continue
            n_ph += 1
            out.write(json.dumps({
                "photo_id": p["id"], "url": p["url"], "license": p["license_code"],
                "attribution": p.get("attribution"), "obs_id": o["id"],
                "obs_url": f'https://www.inaturalist.org/observations/{o["id"]}',
                "taxon": (o.get("taxon") or {}).get("name"),
                "common": (o.get("taxon") or {}).get("preferred_common_name"),
                "quality": o.get("quality_grade"), "place": o.get("place_guess"),
                "date": o.get("observed_on"), "annotations": ann,
                "dims": p.get("original_dimensions"),
            }) + "\n")
    out.flush()
    print(f"obs {n_obs} photos {n_ph} id_above {id_above}", flush=True)
    time.sleep(1.1)
print("DONE", n_obs, n_ph)
