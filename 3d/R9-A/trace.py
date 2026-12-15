"""Extract visible highlights in the PRIMARY's two canopy zones. No image texture."""
from pathlib import Path
import json
from PIL import Image

D = Path(__file__).resolve().parent
src = next(D.parents[1].glob("AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07*/PRIMARY/*.jpg"))
im = Image.open(src).convert("L")
assert im.size == (2752,1536)
pixels = im.load()
hot = set()
for j in range(950):
    y = j * 1400 / im.width
    width = 585 if 45 < y < 265 else 355 if 310 < y < 410 else 299 if 410 <= y < 484 else 0
    for i in range(1376-int(width*im.width/1400),1376+int(width*im.width/1400)):
        if pixels[i,j] > 139:
            hot.add((i,j))
tips = []
while hot:
    blob = [hot.pop()]
    for i,j in blob:
        for x in range(i-1,i+2):
            for y in range(j-1,j+2):
                if (x,y) in hot:
                    blob.append((x,y))
                    hot.remove((x,y))
    if len(blob) <= 60:
        tips.append([round(sum(d)/len(blob)+.5,2) for d in zip(*blob)])
(D/"landmarks.json").write_text(json.dumps(sorted(tips), separators=(",",":")) + "\n")
print(len(tips), "image candidates")
