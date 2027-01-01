"""Labelled R10-refined-2 review sheets. Images are scaled only, never recoloured. Usage: python3 sheets.py"""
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
OLD = {"old-"+k:k for k in ("master","rearforward","driver","cpillar","bpillar","gap","isofix")}      # published R10-refined renders
A,B = "R10-refined","R10-refined-2"
SHEETS = {
    "pillars":("Pillars: taupe A, graphite B and C",[
        [("ref-master","Cabin PRIMARY"),("ref-stars","Starlight PRIMARY")],[("old-master",A),("master",B)],
        [("old-rearforward",A),("rearforward",B)],[("old-driver",A),("driver",B)],
        [("apillar",B+", A-pillar"),("rearseat",B+", rear passenger")],[("old-bpillar",A+", B-pillar"),("bpillar",B+", B-pillar")],[("old-cpillar",A+", C-pillar"),("cpillar",B+", C-pillar")]]),
    "dashgap":("Dash to front door",[[("old-gap",A+": open space beside the dash"),("gap",B+": body-mounted finisher")],[("gapdriver",B+", driver side"),("doorline",B+": door line kept")]]),
    "isofix":("ISOFIX: brackets through the bench derivative",[
        [("old-isofix",A+": location guides only"),("isofix",B+": guides with anchor bars")],[("isofixclose","Anchor bar inside the guide"),("isofixbody-clay","Bench hidden: floor brackets and top-tether loop")]]),
    "cabin":("Cabin views",[
        [("passenger","Front passenger"),("aft","From the dash, looking back")],[("starlight-night","Night, medium stars"),("rearseat-night","Rear passenger, night")],
        [("shellref","Right side removed"),("cutside","Side section")],[("exterior","Exterior, front"),("exteriorrear","Exterior, rear")],
        [("doorsopen","All four doors at 58 degrees"),("rearbelt","Rear outer belt, provisional")],[("shellref-clay","Neutral geometry"),("cutside-clay","Neutral section")]]),
}


def main():
    (D/"sheets").mkdir(exist_ok=True)
    for stem,(title,rows) in SHEETS.items():
        placed,y = [],176
        for row in rows:
            tall = 0
            for i,(tag,label) in enumerate(row):
                with Image.open(PACK/REF[tag] if tag in REF else D.parent/"R10-refined/renders"/(OLD[tag]+".png") if tag in OLD else D/"renders"/(tag+".png")) as raw:
                    im = raw.convert("RGB")
                im = im.resize((W,round(im.height*W/im.width)),Image.Resampling.LANCZOS)
                placed.append((80+1200*i,y,label,im)); tall = max(tall,im.height)
            y += tall+112
        page = Image.new("RGB",(2496,y-32),"white")
        pen = ImageDraw.Draw(page)
        pen.text((80,80),"AUTOLAB     /     R10-refined-2      "+title,fill="black",font=ImageFont.truetype(FONT,40),anchor="lt")
        for x,y,label,im in placed:
            pen.text((x,y),label,fill="#555555",font=ImageFont.truetype(FONT,26),anchor="ls")
            page.paste(im,(x,y+14))
        page.save(D/"sheets"/(stem+".jpg"),quality=90)


if __name__=="__main__":
    main()
