"""Labelled R10-refined review sheets. Images are scaled only, never recoloured. Usage: python3 sheets.py"""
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
OLD = {"r10-"+k:k for k in ("master","rearforward","driver","apillar","cpillar")}      # published R10 renders
SHEETS = {
    "pillars":("Pillars against the Cabin PRIMARY",[
        [("ref-master","Cabin PRIMARY"),("ref-rear","Cabin SECONDARY")],[("r10-master","R10"),("master","R10-refined")],
        [("r10-rearforward","R10"),("rearforward","R10-refined")],[("r10-driver","R10"),("driver","R10-refined")],
        [("r10-apillar","R10, A-pillar"),("apillar","R10-refined, A-pillar")],[("r10-cpillar","R10, C-pillar"),("cpillar","R10-refined, C-pillar")]]),
    "doorline":("Front and rear door line",[[("doorline-r10","R10: 57 mm step"),("doorline","R10-refined: one line")],[("gap","Dash to front door, now about 60 mm"),("bpillar","B-pillar between the doors")]]),
    "hardware":("Provisional hardware, assumed positions",[
        [("hinge","Door hinges, body side removed"),("latch","Latch strikers on the B-pillar, doors open")],
        [("rearbelt","Rear outer belt and floor anchor, door removed"),("isofix","ISOFIX guides, location only")]]),
    "cabin":("Cabin views",[
        [("passenger","Front passenger"),("rearseat","Rear passenger")],[("aft","From the dash, looking back"),("shellref","Right side removed")],
        [("ref-stars","Starlight PRIMARY"),("starlight-night","R10-refined, night, medium stars")],[("rearseat-night","Rear passenger, night"),("cutside","Side section")],
        [("exterior","Exterior, front"),("exteriorrear","Exterior, rear")],[("doorsopen","All four doors at 58 degrees"),("shellref-clay","Neutral geometry")],[("cutside-clay","Neutral section"),]]),
}


def main():
    (D/"sheets").mkdir(exist_ok=True)
    for stem,(title,rows) in SHEETS.items():
        placed,y = [],176
        for row in rows:
            tall = 0
            for i,(tag,label) in enumerate(row):
                with Image.open(PACK/REF[tag] if tag in REF else D.parent/"R10/renders"/(OLD[tag]+".png") if tag in OLD else D/"renders"/(tag+".png")) as raw:
                    im = raw.convert("RGB")
                im = im.resize((W,round(im.height*W/im.width)),Image.Resampling.LANCZOS)
                placed.append((80+1200*i,y,label,im)); tall = max(tall,im.height)
            y += tall+112
        page = Image.new("RGB",(2496,y-32),"white")
        pen = ImageDraw.Draw(page)
        pen.text((80,80),"AUTOLAB     /     R10-refined      "+title,fill="black",font=ImageFont.truetype(FONT,40),anchor="lt")
        for x,y,label,im in placed:
            pen.text((x,y),label,fill="#555555",font=ImageFont.truetype(FONT,26),anchor="ls")
            page.paste(im,(x,y+14))
        page.save(D/"sheets"/(stem+".jpg"),quality=90)


if __name__=="__main__":
    main()
