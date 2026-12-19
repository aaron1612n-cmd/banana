"""Contact sheet: python sheet.py cls.jsonl imgdir field value out.png [n]"""
import json, sys, random
from PIL import Image, ImageDraw
cls, d, field, val, out = sys.argv[1:6]
n = int(sys.argv[6]) if len(sys.argv) > 6 else 48
rows = [json.loads(l) for l in open(cls)]
rows = [r for r in rows if str(r.get(field)) == val]
random.seed(1); random.shuffle(rows); rows = rows[:n]
S = 160; cols = 8
sheet = Image.new("RGB", (cols * S, ((len(rows) + cols - 1) // cols) * (S + 14)), "white")
dr = ImageDraw.Draw(sheet)
for i, r in enumerate(rows):
    im = Image.open(f"{d}/{r['key']}.jpg").convert("RGB"); im.thumbnail((S, S))
    x, y = (i % cols) * S, (i // cols) * (S + 14)
    sheet.paste(im, (x, y))
    dr.text((x + 2, y + S), f"{i} {r.get('subject','')[:7]} {r.get('ripeness','')[:6]} {r.get('subject_p','')}", fill="black")
sheet.save(out)
print(len(rows))
