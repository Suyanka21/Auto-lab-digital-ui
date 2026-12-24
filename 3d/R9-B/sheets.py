"""Common scale and crop within each pair. No colour, exposure or glow edits."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

D = Path(__file__).resolve().parent
GUIDE = next((D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER/PRIMARY").glob("*.jpg"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W = 1136


def read(folder,tag,crop):
    path = folder/(tag+".png")
    if tag=="primary":
        path = GUIDE
    elif tag.startswith("approved/"):
        path = D.parent/"R9-A-refined"/"renders"/(tag.split("/")[1]+".png")
    with Image.open(path) as raw:
        im = raw.convert("RGB")
    if crop:
        im = im.crop(crop)
    size = (W-4,round(im.height*(W-4)/im.width))
    return ImageOps.expand(im.resize(size,Image.Resampling.LANCZOS),border=2,fill="#e0e0e0")


def lighting(view,label):
    return ((view+"-day-off",label+"   /   Day, off"),
            (view+"-night-medium",label+"   /   Night, medium"))


def clay(view,label):
    return (("approved/"+view+"-clay","Approved geometry   /   "+label),
            (view+"-clay","R9-B   /   "+label))


def sheets(src,dest,only=None):
    dest.mkdir(exist_ok=True,parents=True)

    def sheet(stem,title,rows):
        if only and stem!=only:
            return
        placements = []
        y = 176
        for a,b,*crop in rows:
            for x,(tag,label) in zip((80,1280),(a,b)):
                im = read(src,tag,crop[0] if crop else None)
                placements.append((x,y,label,im))
            y += max(p[3].height for p in placements[-2:])+112
        page = Image.new("RGB",(2496,y-32),"white")
        pen = ImageDraw.Draw(page)
        pen.text((80,80),"AUTOLAB     /     R9-B      "+title,fill="black",
                 font=ImageFont.truetype(FONT,40),anchor="lt")
        font = ImageFont.truetype(FONT,28)
        for x,y,label,im in placements:
            assert font.getlength(label)<W,label
            pen.text((x,y),label,font=font,fill="#666666",anchor="lt")
            page.paste(im,(x,y+64))
        page.save(dest/(stem+".jpg"),quality=97,subsampling=0)

    sheet("canopy","Graphite and starlight",[
        (("primary","PRIMARY   /   Design reference"),("primary-night-medium","Night, medium   /   Bench hidden")),
        (("primary-day-off","Day, off   /   Bench hidden"),("quarter-night-medium","Night   /   Isolated roof"))])
    sheet("levels","Same night exposure   /   +2.48 EV",[
        (("field-night-off","Off   /   Physical tips in place"),("field-night-low","Low   /   0.65")),
        (("field-night-medium","Medium   /   3.0"),("field-night-high","High   /   10.0")),
        (("field-raw-medium","Medium   /   No glow, crop"),
         ("field-night-medium","Medium   /   Review glow, crop"),(370,164,990,512))])
    sheet("roof","Full underside   /   321 fixed tips",[lighting("plan","Front at bottom")])
    sheet("materials","Fibre and textile details",[
        (("end-night-off","Night   /   Off"),("end-night-medium","Night   /   Medium")),
        (("end-day-off","Day   /   Unlit optical end"),("pile-day-off","Day   /   Nap direction")),
        (("handle-day-off","Soft grip and hinge caps"),("visor-day-off","Visor and vanity inset"))])
    sheet("glass","Smoked panel and overhead controls",[
        (("opening-day-off","Opening   /   Daylight through glass"),("reveal-day-off","Gasket, reveal and pinch seal")),
        (("pod-day-off","Rocker, lens and satin cup"),("lab","Material samples   /   Two-tone backing behind glass"))])
    sheet("sightlines","Occupant perspectives",[
        lighting("driver","Driver"),lighting("passenger","Front passenger"),lighting("rear","Rear passenger")])
    sheet("assembly","Five seats   /   Shell absent",[
        lighting("aft","From the dash, all four doors"),lighting("assembly","All four doors"),
        lighting("cutdriver","Driver-side doors hidden")])
    sheet("clay","Material override   /   Tips hidden",[
        clay("plan","Roof"),clay("opening","Opening")])


if __name__=="__main__":
    if len(sys.argv)>1:
        sheets(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
    else:
        sheets(D/"renders",D/"sheets")
