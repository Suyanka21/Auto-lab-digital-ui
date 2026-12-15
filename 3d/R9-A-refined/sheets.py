"""Pair raw Cycles views without grading; marked crops use common frame coordinates."""
from pathlib import Path
import os
import sys
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
OLD = D.parent/"R9-A"/"renders"
GUIDE = next((D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY").glob("*.jpg"))
R,S = map(Path,sys.argv[1:]) if len(sys.argv)>1 else (D/"renders", D/"sheets")
S.mkdir(exist_ok=True,parents=True)
W = 1100
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def read(tag, crop):
    if tag == "PRIMARY":
        path = GUIDE
    elif tag.startswith("before/") and not (R/(tag+".png")).exists():
        path = OLD/(Path(tag).name+".png")
    else:
        path = R/(tag+".png")
    with Image.open(path) as raw:
        im = raw.convert("RGB")
    if crop:
        im = im.crop(tuple(round(x*im.width/1400) for x in crop))
    return im.resize((W, round(im.height*W/im.width)),Image.Resampling.LANCZOS)


def pair(tag, label, crop=None):
    return (("before/"+tag, "R9-A   /   "+label),(tag,"Refined   /   "+label),crop)


def sheet(stem,title,rows):
    if os.getenv("ONLY_SHEET",stem)!=stem:
        return
    images = []
    y = 148
    for left,right,crop in rows:
        heights = []
        for x,(tag,label) in zip((80,1228),(left,right)):
            im = read(tag,crop)
            images.append((x,y,label,im))
            heights.append(im.height)
        y += max(heights)+116
    page = Image.new("RGB",(2408,y+16),"white")
    pen = ImageDraw.Draw(page)
    pen.text((80,62),"AUTOLAB   /   R9-A refined     "+title,fill="#191919",
             font=ImageFont.truetype(FONT,44),anchor="lt")
    font = ImageFont.truetype(FONT,30)
    for x,y,label,im in images:
        assert font.getlength(label)<W, label
        pen.text((x,y),label,font=font,fill="#555555",anchor="lt")
        page.paste(im,(x,y+54))
    page.save(S/(stem+".jpg"),quality=96,subsampling=0)


band = (70,223,1330,493)
rim = (392,330,1008,549)
sheet("grips","Rear grips   /   Locked camera",[
    (("PRIMARY","PRIMARY   /   Canopy detail"),("primary-points","Refined   /   Same crop, bench hidden"),band),
    pair("primary-points","Rear grips and header · crop",band),
    pair("pivot","Driver side · feet and pivot covers")])
sheet("moonroof","One opening   /   Camera sensitivity",[
    (("PRIMARY","PRIMARY   /   Design reference"),("primary-points","Refined   /   Original view, bench hidden"),None),
    pair("primary-points","Original view · crop",rim),
    (("PRIMARY","PRIMARY   /   Opening detail"),("lower/primary-points","Camera test only   /   120 mm lower, re-aimed"),rim),
    (("primary-points","Refined   /   Original view"),("lower/primary-points","Refined   /   Camera test, same 20.8 mm lens"),None)])
sheet("plan","Four grips   /   Front at bottom",[pair("plan-clay","Orthographic underside · clay")])
sheet("clay","Liner and reveal",[
    pair("quarter-clay","Continuous edge returns"),pair("opening-clay","Roll, seal and panel")])
sheet("fibres","321 tips   /   Diagnostic markers only",[
    pair("pocket-points","Passenger rear pocket"),pair("plan-points","Full underside · front at bottom")])
sheet("sightlines","Upward views   /   All four doors present",[
    pair("driver-points","Driver"),pair("passenger-points","Front passenger"),
    pair("rear-points","Rear passenger")])
sheet("assembly","Five seats   /   Unchanged cabin positions",[
    pair("assembly","Four doors · shell absent"),pair("cutdriver","Cutaway · driver-side doors hidden")])
