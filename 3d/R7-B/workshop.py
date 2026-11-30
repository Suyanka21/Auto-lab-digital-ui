"""Shared R7-B cage tools. All stations are in the approved cabin's metres."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
A=D.parent/"R7-A"
sys.path.insert(0,str(A))
from cockpit import (AXLE,U,V,N,deck,near,brow,lip,crown,stack_face,top,width,
                     smooth,wheel_point as wp)
from forms import (bpy,np,shape,mesh,loft,pad,aperture,swept,across,section_range,
                   straight,cos,sin,pi)
from review_rig import GROUPS


def bind():
    global dash,wh,tun,skin,cush,body,edge,field,key,well
    dash,wh,tun=[bpy.data.collections[n] for n in GROUPS]
    skin,cush,body,edge,field,key,well=[bpy.data.materials["Clay • "+n] for n in
        ("upper cowl","padded surface","carrier","edge transition","decorative insert","control face","recess")]


def replace(group,*prefixes):
    for o in list(group.objects):
        if o.name.startswith(prefixes):
            bpy.data.objects.remove(o,do_unlink=True)


def shifted(mapping,x=0,y=0,d=0):
    return lambda u,v,z:mapping(x+u,y+v,d+z)


def button(name,mapping,w,h,depth,group,mat,ex=.39,rise=.001):
    r=shape(48,ex)
    return loft(name,[[mapping(x*w*s,y*h*s,z+rise*(1-s*s)) for x,y in r]
        for s,z in ((.85,-depth),(.97,-depth),(1,-depth*.70),(1,-.0014),
                    (.985,-.0003),(.93,0),(.75,.0002),(.40,.0002),(.06,.0002))],group,[mat],1)


def surface(x,y,h=0):
    return lambda u,v,d:(x+u,y+v,top(y+v)+h+d)


# The two closed, independently editable parts stop on opposite sides of this
# machined-style parting plane. The wall, padded rail and deck share its station.
SEAM=-.468
GAP=.0018
FRONT=SEAM+GAP/2
END=SEAM-GAP/2


def rail_section(s,y):
    w,z=width(y),top(y)
    rise=.045*(1-smooth(-.526,-.31,y))+.012*smooth(-.07,.09,y)
    return [(s*x,y,h) for x,h in ((w-.015,z-.032),(w-.001,z-.032),
            (w+.003,z-.024),(w+.004,z+.005+rise),(w+.001,z+.013+rise),
            (w-.008,z+.016+rise),(w-.016,z+.010+rise),(w-.018,z+.001),(w-.018,z-.020))]


def ends(a,b,n):
    return np.unique(np.r_[a,a+.00022,np.linspace(a+.001,b-.001,n),b-.00022,b])


def joints():
    replace(tun,"Tunnel ","Deck +1 • land 0","Deck -1 • land 0")
    for s in (-1,1):
        loft(f"Tunnel {s:+} • rising deck rail",[rail_section(s,y) for y in ends(FRONT,.382,58)],tun,[cush],2)
        loft(f"Stack heel {s:+} • rail return",[rail_section(s,y) for y in ends(-.536,END,13)],dash,[cush],2)
    # A load-bearing plinth below the open stack toe; solid end face, not a bezel.
    def plinth(y):
        w,z=width(y),top(y)
        return [(x,y,h) for x,h in ((-w+.017,z),(0,z+.0002),(w-.017,z),
                (w-.011,z-.006),(w-.001,z-.029),(w-.001,.350),(w-.012,.322),
                (-w+.012,.322),(-w+.001,.350),(-w+.001,z-.029),(-w+.011,z-.006))]
    loft("Stack heel • structural landing",[plinth(y) for y in ends(-.535,END,12)],dash,[body],1)


def hood():
    replace(dash,"Windscreen cowl","Brow •")
    def profile(x):
        # Broader lateral falloff, but keep the original peak above the two gauges.
        t=abs(x-.425)
        arch=np.exp(-(t/.230)**2.45)
        z=.951+.101*arch-.016*(abs(x)/.765)**4
        y=-.693+.127*arch+.040*(abs(x)/.76)**2
        far=-.978+.050*(abs(x)/.76)**2
        # Visor and recessed soffit are a single skin, avoiding a floating second brow.
        shoulder=smooth(.07,.225,t)
        drop=.024+.040*shoulder*arch
        return [(far,z-.052),(far+.004,z-.023),(far+.020,z-.009),
                (.73*far+.27*y,z-.006),(.35*far+.65*y,z+.005),
                (y-.035,z+.006),(y-.015,z+.004),(y-.005,z),(y+.001,z-.009),
                (y+.001,z-.017),(y-.005,z-.023),(y-.014,z-drop),(y-.038,z-drop-.004),
                (y-.090,z-drop-.010),(far+.026,z-.067)]
    across("Windscreen cowl • extended padded brow",-.762,.762,profile,dash,skin,111)


def wheel_core():
    replace(wh,"Hub •","Airbag pad","Driver grip","Passenger grip","Lower spoke","Thumb pod","Rim •","Column •")
    rows=[]
    for a in np.arange(144)*2*pi/144:
        x,z=cos(a),sin(a)
        thumb=np.exp(-((z-.18)/.23)**2)*abs(x)**4
        palm=np.exp(-((z+.12)/.29)**2)*abs(x)**4
        low=smooth(.42,1,-z)
        row=[]
        for i,j in shape(24,.92):
            rr=.172+(.0166+.002*low+.003*palm)*i-(.009*thumb+.004*palm)*max(0,-i)**1.7
            row.append(wp(x*rr,z*rr-.003*low,.013+.006*low+.002*palm+(.019+.004*thumb)*j))
        rows.append(row)
    loft("Rim • variable section and thumb swell",rows,wh,[cush],2,loop=True)
    ring=shape(64,.98)
    def hub(name,stations,mat):
        return swept(name,[[wp(x*w*(1+.22*z-.06*z*z),h*z-.005,d+.0025*(1-x*x)*(1-z*z))
                            for x,z in ring] for d,w,h in stations],wh,mat)
    hub("Hub • dished rear shell",[(-.100,.012,.014),(-.098,.043,.043),(-.091,.053,.054),
        (-.060,.071,.074),(-.037,.087,.088),(-.021,.093,.091),(-.016,.089,.087)],body)
    hub("Airbag pad • tapered unbranded shield",[(-.019,.085,.084),(-.016,.092,.091),
        (-.012,.093,.090),(.002,.090,.087),(.015,.082,.079),(.022,.071,.066),
        (.027,.052,.046),(.0295,.028,.025),(.0302,.009,.009),(.0303,.002,.002)],cush)
    for s in (-1,1):
        stations=[(.053,.007,.039,-.024,.013),(.072,.008,.040,-.021,.018),
            (.093,.010,.036,-.018,.019),(.118,.014,.032,-.013,.020),
            (.139,.017,.033,-.009,.022),(.152,.020,.037,-.003,.020),
            (.159,.022,.044,.001,.020),(.165,.022,.048,.006,.015)]
        swept(f"Grip {s:+} • swept thumb bridge",[[wp(s*x,v+a*h,d+b*th+.06*a*h)
              for a,b in shape(28,.53)] for x,v,h,d,th in stations],wh,body)
    stations=[(-.050,.073,-.028,.015),(-.071,.071,-.024,.014),(-.089,.057,-.019,.013),
        (-.106,.044,-.012,.012),(-.129,.033,-.004,.013),(-.147,.033,.002,.013),
        (-.158,.039,.007,.013),(-.168,.046,.010,.012),(-.174,.047,.011,.010)]
    swept("Lower spoke • saddle and flared heel",[[wp(w*x,v+.004*x*x,d+h*z) for x,z in shape(36,.45)]
        for v,w,d,h in stations],wh,body)
    for name,stations,mat in (
        ("Column • telescoping shroud envelope",[(-.278,.012,.011),(-.277,.061,.052),(-.260,.068,.057),
         (-.219,.068,.058),(-.172,.059,.052),(-.150,.052,.049),(-.149,.051,.048)],body),
        ("Column sleeve • upper bell",[(-.153,.049,.046),(-.150,.050,.047),(-.143,.051,.048),
         (-.125,.049,.046),(-.116,.048,.045),(-.111,.047,.044),(-.110,.045,.043)],skin),
        ("Hub coupling • stepped ring",[(-.118,.043,.041),(-.111,.045,.043),(-.104,.047,.044),
         (-.095,.045,.043),(-.090,.043,.042)],key)):
        swept(name,[[wp(w*x,h*z,d) for x,z in shape(40,.76)] for d,w,h in stations],wh,mat)
