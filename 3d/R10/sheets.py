"""Labelled R10 review sheets. Images are scaled only, never recoloured. Usage: python3 sheets.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
PACK = D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W = 1136
REF = {"ref-master":"00_MASTER_CABIN/PRIMARY/AUTOLAB_SUV_MASTER_CABIN_3Q_SIDE_VIEW_01.jpg",
       "ref-rear":"00_MASTER_CABIN/SECONDARY/AUTOLAB_SUV_MASTER_CABIN_REAR_FORWARD_VIEW_02.jpg",
       "ref-shell":"06_CABIN_SHELL/PRIMARY/AUTOLAB_SUV_CABIN_SHELL_3Q_CUTAWAY_01.jpg",
       "ref-stars":"07_STARLIGHT_HEADLINER/PRIMARY/AUTOLAB_STARLIGHT_HEADLINER_CABIN_VIEW_01.jpg"}
SHEETS = {
    "references":("Against the references",[
        [("ref-master","Cabin PRIMARY"),("master","R10")],[("ref-rear","Cabin SECONDARY"),("rearforward","R10")],
        [("ref-shell","Shell PRIMARY (structure only)"),("shellref","R10, right side removed")],[("ref-stars","Starlight PRIMARY"),("starlight-night","R10, night, medium stars")]]),
    "occupants":("Occupant views",[
        [("driver","Driver"),("passenger","Front passenger")],[("rearseat","Rear passenger"),("aft","From the dash, looking back")],
        [("driver-night","Driver, night"),("rearseat-night","Rear passenger, night")]]),
    "cutaways":("Exterior and cutaways",[
        [("exterior","Exterior, front"),("exteriorrear","Exterior, rear")],[("cutside","Right side removed"),("cutroof","Roof and headliner removed")],
        [("doorsopen","All four doors at 58 degrees"),("starlight","Roof and moonroof, day")]]),
    "joints":("Joints and mounts",[
        [("apillar","A-pillar, division post and dash"),("gap","Dash to front door, passenger side")],[("bpillar","B-pillar between the doors"),("sill","Sill and floor mounts, front seats hidden")],
        [("mounts","Front seat on its mounts"),("benchmount","Rear bench on its mounts")],[("cpillar","C-pillar and rear screen"),]]),
    "clay":("Neutral geometry",[[("master-clay","Cabin"),("rearforward-clay","Rear-forward")],[("shellref-clay","Right side removed"),("cutside-clay","Section")]]),
}


def main():
    (D/"sheets").mkdir(exist_ok=True)
    for stem,(title,rows) in SHEETS.items():
        placed,y = [],176
        for row in rows:
            tall = 0
            for i,(tag,label) in enumerate(row):
                with Image.open(PACK/REF[tag] if tag in REF else D/"renders"/(tag+".png")) as raw:
                    im = raw.convert("RGB")
                im = im.resize((W,round(im.height*W/im.width)),Image.Resampling.LANCZOS)
                placed.append((80+1200*i,y,label,im)); tall = max(tall,im.height)
            y += tall+112
        page = Image.new("RGB",(2496,y-32),"white")
        pen = ImageDraw.Draw(page)
        pen.text((80,80),"AUTOLAB     /     R10      "+title,fill="black",font=ImageFont.truetype(FONT,40),anchor="lt")
        for x,y,label,im in placed:
            pen.text((x,y),label,fill="#555555",font=ImageFont.truetype(FONT,26),anchor="ls")
            page.paste(im,(x,y+14))
        page.save(D/"sheets"/(stem+".jpg"),quality=90)


if __name__=="__main__":
    main()
