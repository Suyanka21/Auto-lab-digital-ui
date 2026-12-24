"""Labelled comparison sheets. Images are scaled and cropped only, never recoloured."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

D = Path(__file__).resolve().parent
OLD = D.parent/"R9-B/renders"
GUIDE = next((D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY").glob("*.jpg"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W = 1136


def sheet(src,dest,stem,title,rows,crop=None):
    placed,y = [],176
    for row in rows:
        tall = 0
        for i,(tag,label) in enumerate(row):
            path = GUIDE if tag=="PRIMARY" else OLD/(tag[4:]+".png") if tag.startswith("old/") else src/(tag+".png")
            with Image.open(path) as raw:
                im = raw.convert("RGB")
            if crop:
                im = im.resize((1720,960),Image.Resampling.LANCZOS).crop(crop)
            im = ImageOps.expand(im.resize((W-4,round(im.height*(W-4)/im.width)),Image.Resampling.LANCZOS),border=2,fill="#e0e0e0")
            placed.append((80+1200*i,y,label,im))
            tall = max(tall,im.height)
        y += tall+112
    page = Image.new("RGB",(2496,y-32),"white")
    pen = ImageDraw.Draw(page)
    pen.text((80,80),"AUTOLAB     /     R9-B-refined      "+title,fill="black",font=ImageFont.truetype(FONT,40),anchor="lt")
    for x,y,label,im in placed:
        pen.text((x,y),label,font=ImageFont.truetype(FONT,28),fill="#666666",anchor="lt")
        page.paste(im,(x,y+64))
    page.save(dest/(stem+".jpg"),quality=95,subsampling=0)


def pairs(tags):
    return [(("old/"+t,"R9-B   /   "+n),(t,"R9-B-refined   /   "+n)) for t,n in tags]


def main(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    sheet(src,dest,"primary","Against the PRIMARY",[
        (("PRIMARY","PRIMARY reference"),("primary-night-medium","R9-B-refined   /   Night, medium   /   Bench hidden")),
        (("old/primary-night-medium","R9-B   /   Night, medium"),("primary-day-off","R9-B-refined   /   Day, off"))])
    sheet(src,dest,"levels","Star brightness, same crop",[
        (("PRIMARY","PRIMARY reference"),("primary-night-low","Low   /   0.65")),
        (("primary-night-medium","Medium   /   3.0"),("primary-night-high","High   /   10.0"))],(600,60,1120,510))
    sheet(src,dest,"glass","Smoked glass by day, inside and outside",[
        *pairs([("opening-day-off","Opening"),("reveal-day-off","Seal and glass edge")]),
        (("before/exterior-day-off","R9-B   /   From outside"),("exterior-day-off","R9-B-refined   /   From outside"))])
    sheet(src,dest,"sightlines","Occupant views",pairs([
        ("driver-day-off","Driver, day"),("driver-night-medium","Driver, night"),
        ("passenger-day-off","Front passenger, day"),("passenger-night-medium","Front passenger, night"),
        ("rear-day-off","Rear passenger, day"),("rear-night-medium","Rear passenger, night")]))
    sheet(src,dest,"details","Fittings by day",[
        (("pod-day-off","Overhead controls"),("visor-day-off","Visor and vanity insert")),
        (("handle-day-off","Grab handle"),("reveal-day-off","Seals and reveal"))])
    sheet(src,dest,"cabin","Five seats, four doors   /   No shell yet",[
        (("aft-day-off","From the dash, day"),("aft-night-medium","From the dash, night")),
        (("assembly-day-off","Outside, day"),("assembly-night-medium","Outside, night"))])
    sheet(src,dest,"clay","Neutral geometry check",pairs([("plan-clay","Roof"),("opening-clay","Opening")]))


if __name__=="__main__":
    main(*(map(Path,sys.argv[1:]) if len(sys.argv)>1 else (D/"renders",D/"sheets")))
