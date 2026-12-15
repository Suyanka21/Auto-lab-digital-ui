"""Place original images side by side at the same scale. No crop or grading."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageOps
import sys

D = Path(__file__).resolve().parent
pack = D.parents[1] / "AUTOLAB_INTERIOR_3D_REFERENCE_PACK/07_STARLIGHT_HEADLINER"
R,S = (map(Path,sys.argv[1:]) if len(sys.argv)>1 else (D/"renders",D/"sheets"))
S.mkdir(parents=True,exist_ok=True)
font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def sheet(name,title,rows):
    w = 1100
    boxes = []
    y = 128
    for row in rows:
        assert len(row)==2
        tallest = 0
        for i,(tag,label) in enumerate(row):
            path = next((pack/tag).glob("*.jpg")) if tag.isupper() else R/(tag+".png")
            with Image.open(path) as image:
                h = round(image.height*w/image.width)
            boxes.append((80+i*(w+48),y,path,label,h))
            tallest = max(tallest,h)
        y += tallest+112
    page = Image.new("RGB",(2*w+208,y+32),"white")
    draw = ImageDraw.Draw(page)
    draw.text((80,80),"AUTOLAB   /   R9-A     "+title,fill="black",font=ImageFont.truetype(font,40),anchor="lt")
    for x,y,file,label,h in boxes:
        draw.text((x,y+12),label,font=ImageFont.truetype(font,28),fill="#666666",anchor="lt")
        with Image.open(file) as im:
            resized = im.convert("RGB").resize((w,h),Image.Resampling.LANCZOS)
        page.paste(ImageOps.expand(resized,border=1,fill="#e0e0e0"),(x-1,y+63))
    page.save(S/(name+".jpg"),quality=96,subsampling=0)


sheet("references","Roof profile and fibre placement",[
    [("PRIMARY","PRIMARY   /   Approved design"),("primary-points","Cycles   /   Bench hidden for the sightline")],
    [("SECONDARY","SECONDARY   /   Overhead details"),("secondary-points","Cycles   /   Roof isolated, positions highlighted")]])
sheet("layout","Starlight layout   /   Front at bottom",[
    [("plan-clay","Unbroken liner around the moonroof"),("plan-points","321 separate tips   /   Diagnostic markers only")]])
sheet("construction","Liner and moonroof",[
    [("quarter-clay","Neutral clay   /   Edge returns"),("quarter","Graphite finish study   /   Markers off")],
    [("opening-clay","Rolled opening   /   Clay"),("opening","Seal and inset panel   /   Finish study")]])
sheet("details","Overhead fittings",[
    [("console","Recessed console   /   Lenses unlit"),("visor","Passenger visor   /   Unlettered placard")],
    [("grip","Rear driver-side grip   /   Hinge pads"),("reveal","Moonroof   /   Stepped reveal and gasket")]])
sheet("occupants","Upward sightlines   /   Position markers only",[
    [("driver-points","Driver   /   +X"),("passenger-points","Passenger   /   −X")],
    [("rear-points","Rear passenger   /   Looking across the canopy"),("cabin","Rear centre   /   Markers off")]])
sheet("assembly","Five seats and four doors   /   Provisional placement",[
    [("cutdriver","Cutaway   /   Driver-side doors hidden"),("cutpassenger","Cutaway   /   Passenger-side doors hidden")],
    [("assembly","Driver side   /   Looking forward"),("forward","Passenger side   /   Looking aft")],
    [("side","Side elevation   /   Shell interfaces open"),("cabin","Rear centre   /   Cockpit and header")]])
sheet("markers","Independent fibre control   /   Bench hidden",[
    [("primary","Off   /   Original front-door cognac"),("primary-points","On   /   Position markers, not night illumination")]])
