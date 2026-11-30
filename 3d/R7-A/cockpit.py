"""Build the R7-A coordinated form in a new file. Cabin metres; +X driver."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from forms import *
from mathutils import Vector

ROOT="R7_A_COCKPIT_MASTER"
DASH="01 • Dashboard"
WHEEL="02 • Wheel and column"
TUNNEL="03 • Centre console"
RIG="Inspection only"
PRIMARY=D.parents[1]/"AUTOLAB_INTERIOR_3D_REFERENCE_PACK/05_DASHBOARD_AND_CONSOLE/PRIMARY/AUTOLAB_SUV_DASHBOARD_CONSOLE_PRIMARY_01.jpg"
AXLE=np.array([.425,-.377,.893])
TILT=.35
U=np.array([1.,0.,0.])
V=np.array([0.,-sin(TILT),cos(TILT)])
N=np.array([0.,cos(TILT),sin(TILT)])


def collection(name,parent):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c


def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)


def crown(x):
    return np.exp(-((x-.425)/.182)**2.0)


def brow(x):
    return .951+.101*crown(x)-.016*(abs(x)/.765)**4


def lip(x):
    return -.693+.128*crown(x)+.040*(abs(x)/.76)**2


def deck(x):
    return .908+.024*np.exp(-((x-.04)/.24)**4)-.019*(abs(x)/.76)**3


def near(x):
    return -.549+.026*(abs(x)/.76)**2+.009*np.sin(4*x)


def ledge(x):
    # Recede into the driver binnacle; the driver vent remains a solid outboard wing.
    recess=smooth(.178,.232,x)*(1-smooth(.615,.648,x))
    return near(x)-.160*recess


def dashboard():
    def scalp(x):
        y,z=lip(x),brow(x)
        far=-.978+.050*(abs(x)/.76)**2
        return [(far,z-.052),(far+.006,z-.018),(far+.026,z-.003),
                (far*.75+.25*y,z-.011),(.44*far+.56*y,z+.004),
                (y-.030,z+.004),(y-.009,z),(y,z-.008),(y-.001,z-.020),
                (y-.015,z-.026),(y-.038,z-.030),(far+.018,z-.068)]
    across("Windscreen cowl • swept instrument brow",-.762,.762,scalp,dash,skin,85)
    def brow_return(x):
        # An undercut visor joins the forward shell to the arched gauge opening;
        # its cheeks descend beyond the gauge faces instead of a floating peak.
        t=np.clip(abs(x-.425)/.212,0,1)
        v=.117*(1-t*t)**.48
        rear=-.666-.22*v+.013*t*t
        hi=brow(x)-.010
        lo=min(.914+v,hi-.011)
        return [(-.950,hi-.026),(-.830,hi-.022),(lip(x)-.012,hi-.007),
                (lip(x)-.015,hi-.014),(rear+.012,lo),(rear,lo-.005),
                (-.790,lo-.018),(-.943,.923)]
    across("Brow • recessed vault and descending cheeks",.210,.640,brow_return,dash,skin,59)
    def shelf(x):
        y,z=ledge(x),deck(x)
        return [(-.912,z-.020),(-.906,z+.011),(-.788,z+.023),
                (y-.062,z+.017),(y-.019,z+.011),(y-.004,z+.006),
                (y,z-.003),(y-.002,z-.018),(y-.008,z-.024),
                (y-.040,z-.027),(-.870,z-.045)]
    across("Floating padded shelf • rolled leading edge",-.758,.758,shelf,dash,padding,96)
    # Upper driver cavity sits under the continuous brow. The arched surround
    # uses its own non-rectangular section, descending to square lower cheeks.
    ring=shape(80,.87,.73)
    ring[:,1]=np.where(ring[:,1]<0,-abs(ring[:,1])**.36,ring[:,1])
    def cluster(u,v,d):
        return (.425+u,-.611-.22*v+d+.013*(u/.212)**2,.917+v)
    aperture("Binnacle • instrument well",cluster,.211,.119,.009,.071,dash,skin,well,profile=ring)
    for side in (-1,1):
        def dial(u,v,d,s=side):
            return cluster(s*.088+u,v+.003,d-.040)
        aperture(("Left" if side==1 else "Right")+" instrument • dish",dial,.066,.064,.004,.012,
                 dash,edge,lining,ex=1.)
    # Passenger side lower architecture is independent of the centre stack;
    # the vent and trim occupy the gap above the bolster instead of sitting on a slab.
    def glove(x):
        y=near(x); z=.752+.010*np.cos((x+.46)*5)
        return [(y-.175,z+.008),(y-.065,z+.018),(y-.013,z+.013),(y+.002,z+.005),
                (y+.007,z-.019),(y+.003,z-.038),(y-.007,z-.047),(y-.017,z-.053),
                (y-.040,.602),(y-.052,.579),(y-.095,.564),(y-.166,.582)]
    across("Passenger bolster and glovebox carrier",-.754,-.181,glove,dash,lower)
    def glove_lid(x):
        y=near(x); z=.751+.010*np.cos((x+.46)*5)
        return [(y-.012,z-.050),(y-.008,z-.049),(y-.006,z-.055),(y-.025,z-.115),
                (y-.036,z-.148),(y-.043,z-.156),(y-.050,z-.152),(y-.037,z-.104)]
    across("Glovebox lid • inclined lower return",-.733,-.199,glove_lid,dash,padding)
    def bolster(x):
        y=near(x); z=.756+.012*np.cos((x+.46)*5)
        return [(y-.097,z+.028),(y-.028,z+.032),(y-.004,z+.027),(y+.007,z+.015),
                (y+.012,z-.007),(y+.008,z-.021),(y+.001,z-.030),(y-.052,z-.034),(y-.097,z-.019)]
    across("Passenger knee pad • crown",-.756,-.177,bolster,dash,padding)
    def blade(x):
        vent=smooth(-.548,-.477,x)
        y=near(x)-.012
        z=deck(x)-.038
        h=.010+.014*vent
        return [(y-.046,z+.005),(y-.004,z+.006),(y+.001,z+.001),(y+.003,z-.008),
                (y-.002,z-h),(y-.014,z-h-.002),(y-.055,z-h)]
    across("Passenger trim blade • tapered vent transition",-.748,-.175,blade,dash,edge)
    def insert(x):
        y=near(x)-.034; z=.755+.012*np.cos((x+.46)*5)
        return [(y-.064,z+.073),(y-.009,z+.066),(y,z+.052),(y+.004,z+.031),
                (y-.002,z+.026),(y-.068,z+.021)]
    across("Passenger fascia • inlaid trim field",-.750,-.178,insert,dash,trim)
    def backing(x):
        y=near(x)-.067
        return [(y-.110,.879),(y,.867),(y,.765),(y-.014,.752),(y-.130,.754)]
    across("Passenger fascia • recessed trim bed",-.754,-.178,backing,dash,lining)
    def duct(name,x,y,z,w,h):
        m=straight(x,y,z,.22)
        aperture(name+" • register well",m,w,h,.006,.041,dash,edge,well)
        for i,t in enumerate((-.43,0,.43)):
            pad(name+f" • vane {i+1}",lambda u,v,d:m(u,v+t*h,d-.012),w-.009,.0028,.014,dash,lining,.32)
    duct("Passenger end vent",-.640,near(-.64)-.008,.840,.105,.032)
    duct("Driver end vent",.693,near(.693)-.003,.843,.058,.048)
    def knee(x):
        drop=.014*(abs(x-.425)/.34)**2; y=near(x)
        return [(y-.161,.831-drop),(y-.060,.822-drop),(y-.019,.799-drop),(y+.004,.758-drop),
                (y+.006,.710-drop),(y-.001,.688-drop),(y-.040,.630-drop),
                (y-.092,.590-drop),(y-.157,.582-drop),(y-.183,.630-drop)]
    across("Driver knee bolster • column return",.179,.752,knee,dash,lower)
    # Cover both outer cut ends down to the toe-facing return.
    for s in (-1,1):
        def end(t):
            return [(-.923,.911),(-.870,.930),(-.695,.929),(-.578,.907),(-.528,.883),
                    (-.520,.769),(-.545,.688),(-.599,.568),(-.723,.533),(-.866,.572)]
        across(("Driver" if s>0 else "Passenger")+" • dashboard end cap",min(s*.751,s*.770),max(s*.751,s*.770),
               end,dash,lower,5)
    stack()


def stack_face(u,v,d):
    # Local centre-stack vertical coordinate; carrier narrows into tunnel.
    return (u*(1+.63*v),-.527-.31*v+d,.774+v)


def stack():
    aperture("Centre stack • tapered carrier",stack_face,.184,.144,.008,.059,dash,edge,lining,.24)
    def face(z,depth=0):
        return lambda u,v,d:stack_face(u,v+z-.774,d+depth)
    # Two real openings straddle a central clock form; no branded dial or buttons.
    for s in (-1,1):
        def vent(u,v,d,sg=s):
            return stack_face(sg*.106+u,v+.091,d-.003)
        aperture(("Driver" if s>0 else "Passenger")+" centre vent • pocket",vent,.069,.029,.0035,.034,
                 dash,lining,well)
        for i in (-1,0,1):
            pad(f"Centre outlet {s:+} • vane {i+2}",lambda u,v,d:vent(u,v+i*.012,d-.010),
                .062,.002,.012,dash,lining,.32)
    pad("Clock • neutral centre boss",face(.866),.029,.030,.032,dash,edge,.96)
    pad("Clock • blank dial",face(.866,.0008),.025,.026,.001,dash,lining,1)
    for name,z,w,h in (("Audio carrier",.797,.169,.028),("Climate carrier",.735,.166,.027)):
        pad(name+" • recessed control plane",face(z,-.009),w,h,.034,dash,lower,.28)
    pad("Audio carrier • media slot reserve",face(.797,-.007),.107,.004,.010,dash,well)
    for i in range(5):
        pad(f"Climate bank • blank rocker {i+1}",
            lambda u,v,d:stack_face(u+(i-2)*.051,v-.040,d-.006),.023,.010,.006,dash,lining,.28)
    for s in (-1,1):
        pad(f"Audio carrier • rotary station {s:+}",lambda u,v,d:stack_face(s*.143+u,v+.021,d+.001),
            .014,.014,.015,dash,edge,.95)
    aperture("Stack toe • open storage bay",face(.665,-.006),.151,.028,.004,.045,dash,lower,well)
    # Screen foot sits into its padded shelf; the front glass is inset in a radiused shell.
    mount=straight(-.012,-.692,.957,.26)
    pad("Display • saddle mount",mount,.146,.032,.052,dash,lower)
    mapping=straight(-.012,-.683,1.031,.22)
    aperture("Display • freestanding cased bezel",mapping,.179,.086,.008,.018,dash,skin,lining,.21)
    pad("Display • blank inset surface",lambda u,v,d:mapping(u,v,d-.006),.169,.076,.011,dash,lining,.22)


def wheel_point(x,v,d):
    return AXLE+x*U+v*V+d*N


def wheel():
    rows=[]
    for a in np.arange(112)*2*pi/112:
        x,z=cos(a),sin(a)
        grip=np.exp(-((abs(z)-.20)/.26)**2)*abs(x)**3
        lower_arc=smooth(.45,1,-z)
        radial=.0155+.0045*grip+.0022*lower_arc
        axial=.018+.004*grip
        row=[]
        for ca,sa in shape(20,.90,.90):
            q=radial*ca
            thumb=grip*.005*max(0,-ca)
            row.append(wheel_point(x*(.173+q-thumb),z*(.173+q)-.003*lower_arc,
                                   .013+.006*lower_arc+sa*axial))
        rows.append(row)
    loft("Rim • variable section and thumb swell",rows,wh,[padding],2,loop=True)
    ring=shape(48,.74,.67)
    for name,stations,mat in (
        ("Hub • rear shroud",[(-.095,.045,.045),(-.089,.061,.061),(-.048,.096,.083),(-.020,.105,.084),(-.012,.101,.079)],lower),
        ("Airbag pad • neutral centre",[(-.021,.100,.081),(-.014,.106,.086),(.001,.105,.087),(.015,.097,.078),
                                      (.021,.087,.069),(.025,.066,.055),(.026,.040,.032)],padding)):
        swept(name,[[wheel_point(x*w*(.96+.12*z),z*h-.004,d) for x,z in ring] for d,w,h in stations],wh,mat)
    for s in (-1,1):
        stations=[(.057,.005,.037,-.029),(.080,.008,.036,-.024),(.105,.013,.032,-.020),
                  (.128,.019,.028,-.014),(.150,.024,.028,-.004),(.166,.031,.036,.004)]
        rows=[[wheel_point(s*x,v+h*a,d+.014*b) for a,b in shape(20,.47)] for x,v,h,d in stations]
        swept(("Driver" if s>0 else "Passenger")+" grip • wing spoke",rows,wh,lower)
        def control(u,v,d,sg=s):
            return wheel_point(sg*(.121+u),.015+v+.16*u,.012+.20*u+d)
        aperture(f"Thumb pod {s:+} • inset control reserve",control,.036,.023,.003,.014,wh,edge,lining,.40)
        for j in range(3):
            pad(f"Thumb pod {s:+} • blank key {j+1}",lambda u,v,d:control(u+(j-1)*.018,v,d-.003),
                .008,.014,.011,wh,lining,.44)
    rows=[]
    for v,w,d in ((-.057,.079,-.021),(-.073,.069,-.018),(-.094,.050,-.013),(-.116,.037,-.007),
                  (-.139,.034,.002),(-.158,.037,.009),(-.171,.038,.010)):
        rows.append([wheel_point(x*w,v,d+y*.011) for x,y in shape(24,.44)])
    swept("Lower spoke • flared heel",rows,wh,edge)
    rows=[]
    for d,w,h in ((-.277,.062,.053),(-.245,.067,.056),(-.196,.061,.055),(-.133,.047,.047),
                  (-.122,.046,.044),(-.117,.041,.040),(-.092,.040,.039),(-.075,.043,.043)):
        rows.append([wheel_point(w*x,h*z,d) for x,z in shape(32,.59)])
    swept("Column • telescoping shroud envelope",rows,wh,lower)


CONSOLE_Y=[-.526,-.486,-.422,-.33,-.22,-.08,.04,.16,.29,.355,.382]
WIDTH=[.166,.159,.148,.139,.134,.131,.129,.130,.130,.126,.117]
TOP=[.642,.622,.601,.585,.566,.557,.566,.597,.606,.604,.591]


def width(y):
    return np.interp(y,CONSOLE_Y,WIDTH)


def top(y):
    return np.interp(y,CONSOLE_Y,TOP)


def console():
    # Sidewalls take their upper edge from the deck. The carrier stops below
    # the cup floors, not across the mouth of either well.
    ys=section_range(CONSOLE_Y[0],CONSOLE_Y[-1],61)
    for s in (-1,1):
        rows=[]
        for y in ys:
            w,z=width(y),top(y)
            rows.append([(s*x,y,h) for x,h in ((.065,.326),(w-.024,.308),(w-.010,.319),
                        (w-.005,z-.129),(w+.000,z-.055),(w+.002,z-.034),(w,z-.026),
                        (w-.012,z-.026),(w-.020,z-.046),(.073,.384))])
        swept(f"Tunnel {s:+} • sculpted sidewall",rows,tun,lower)
        rows=[]
        for y in ys:
            w,z=width(y),top(y)
            rise=.042*(1-smooth(-.519,-.341,y))+.016*smooth(-.06,.10,y)
            rows.append([(s*x,y,h) for x,h in ((w-.016,z-.040),(w-.001,z-.036),(w+.003,z-.024),
                       (w+.004,z+.005+rise),(w,z+.012+rise),(w-.009,z+.016+rise),
                       (w-.017,z+.011+rise),(w-.019,z+.001),(w-.018,z-.025))])
        swept(f"Tunnel {s:+} • rising deck rail",rows,tun,padding)
    # Two columns of adjoining deck tiles. Continuous perimeter and actual
    # recessed walls in one mesh per tile; square outer ring matches neighbours.
    def tile(name,y0,y1,sg,hole):
        cx=lambda y:sg*(width(y)-.016)*.5
        mid=(y0+y1)*.5; dy=(y1-y0)*.5
        # Sample each rectangle edge uniformly; avoid a diagonally pinched rim.
        a=(np.arange(64)+8)*2*pi/64
        cs,sn=np.cos(a),np.sin(a)
        scale=np.maximum(abs(cs),abs(sn))
        oy=mid+dy*sn/scale
        ox=np.array([cx(y)+abs(cx(y))*dx for y,dx in zip(oy,cs/scale)])
        def coords(xs,ys,offset):
            return [(x,y,top(y)+offset) for x,y in zip(xs,ys)]
        outer=coords(ox,oy,0)
        rows=[coords(ox,oy,-.009),outer]; bands=[0]
        if hole:
            rx,ry,depth,power=hole
            ix=cx(mid)+rx*np.sign(cs)*abs(cs)**power
            iy=mid+ry*np.sign(sn)*abs(sn)**power
            for size,d in ((1.10,0),(1.04,.0015),(1.,.001),(.97,-.002),(.96,-.007),
                           (.91,-depth+.005),(.84,-depth)):
                rows.append(coords(cx(mid)+(ix-cx(mid))*size,mid+(iy-mid)*size,d))
            bands += [0,1,1,1,2,2,2]
        # Do not cap the outer underside across the cavity. The underside
        # follows its bowl in reverse; each opening stays open from above.
        if hole:
            rows+= [coords(cx(mid)+(ix-cx(mid))*.87,mid+(iy-mid)*.87,-depth-.004),
                    coords(cx(mid)+(ix-cx(mid))*.99,mid+(iy-mid)*.99,-.010)]
            bands += [2,2,0]
            return loft(name,rows,tun,[trim,edge,well],0,bands,True)
        return loft(name,rows,tun,[trim],0)
    # Unperforated tiles have planar-ish tops; enforce full depth at each
    # cell centre by a separate bottom bowl on the punched stations.
    for s in (-1,1):
        intervals=[-.523,-.417,-.272,-.167,-.062,.040,.137,.379]
        for j,(ya,yb) in enumerate(zip(intervals,intervals[1:])):
            cup=s<0 and j in (2,3)
            selector=s>0 and j==1
            hole=(.042,.047,.064,1.) if cup else (.044,.061,.019,.54) if selector else None
            name=f"Deck {s:+} • "+(f"cup well {j-1}" if cup else "selector socket" if selector else f"land {j}")
            tile(name,ya,yb,s,hole)
            if hole:
                y=(ya+yb)*.5; x=s*(width(y)-.016)*.5
                r1,r2,dep,p=hole
                def bottom(u,v,d):
                    return (x+u,y+v,top(y+v)-dep+d)
                pad(name+" • floor",bottom,r1*.91,r2*.91,.005,tun,well,p)
    rows=[]
    for z,w,h,cy,cx in ((.566,.035,.048,-.345,.063),(.587,.040,.052,-.346,.063),
               (.602,.036,.043,-.346,.062),(.624,.024,.033,-.349,.062),(.651,.015,.019,-.353,.062),
               (.665,.012,.015,-.356,.062)):
        rows.append([(cx+w*x,cy+h*y,z) for x,y in shape(32,.57)])
    swept("Selector • gathered boot envelope",rows,tun,lining)
    rows=[]
    for z,w,h,cy in ((.650,.011,.015,-.355),(.664,.014,.021,-.354),(.684,.021,.025,-.352),
                      (.715,.023,.028,-.349),(.725,.019,.023,-.347),(.730,.010,.013,-.346)):
        rows.append([(.062+w*x,cy+h*y,z) for x,y in shape(28,.55)])
    swept("Selector • asymmetric grip mass",rows,tun,edge)
    def surface(cx,cy,dz=0):
        return lambda u,v,d:(cx+u,cy+v,top(cy+v)+dz+d)
    pad("Remote pad • controller envelope",surface(.060,-.177,.007),.050,.058,.009,tun,lining)
    pad("Drive mode • rotary station",surface(-.057,-.014,.014),.025,.025,.016,tun,edge,1)
    # Aft body rises to a sloped rear face. Stop the housing behind the rear
    # outlet opening; its bevel sits on the annular rear wall.
    rows=[]
    for y in section_range(.038,.372,26):
        w=width(y)-.012; q=(y-.035)/.334
        z=.613+.024*smooth(0,.55,q)-.006*q-(.024-.008*abs(2*q-1)**4)+.007
        rows.append([(x*w,y,.451+(z-.451)*v) for x,v in shape(32,.27)])
    swept("Armrest • supporting bin",rows,tun,lower)
    for s in (-1,1):
        rows=[]
        for y in section_range(.035,.369,31):
            q=(y-.035)/.334; w=.121-.012*(1-smooth(0,.25,q))-.010*smooth(.84,1,q)
            h=.024-.008*abs(2*q-1)**4
            for_row=[]
            for x,v in shape(32,.43):
                xx=.0015+w*(1+x)*.5
                for_row.append((s*xx,y,.613+.024*smooth(0,.55,q)-.006*q+h*v+.004*(1-x*x)))
            rows.append(for_row)
        swept(f"Armrest lid {s:+} • padded half",rows,tun,padding)
    def rear(u,v,d):
        return (u,.385-.16*v+d,.452+v)
    pad("Rear console • closed lower return",rear,.118,.138,.050,tun,lower,.25)
    def register(u,v,d):
        return rear(u,v+.071,d+.013)
    aperture("Rear register • outlet reserve",register,.087,.031,.005,.010,tun,edge,well)
    for i in (-1,0,1):
        pad(f"Rear register • vane {i+2}",lambda u,v,d:register(u,v+i*.012,d-.003),
            .080,.002,.009,tun,lining,.30)


def build(out):
    global dash,wh,tun,skin,padding,lower,edge,trim,lining,well
    if out.exists() or out.suffix!=".blend":
        raise ValueError("Use a fresh master destination")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    root=collection(ROOT,scene.collection)
    dash,wh,tun=[collection(n,root) for n in (DASH,WHEEL,TUNNEL)]
    skin,padding,lower,edge,trim,lining,well=[colour(n,v) for n,v in (
        ("Clay • upper cowl",.165),("Clay • padded surface",.35),("Clay • carrier",.205),
        ("Clay • edge transition",.49),("Clay • decorative insert",.25),
        ("Clay • control face",.100),("Clay • recess",.065))]
    dashboard(); wheel(); console()
    from review_rig import setup
    setup(scene,PRIMARY)
    root["checkpoint"]="R7-A • form only; owner review pending"
    root["basis"]="Metres; X lateral (+driver), -Y forward, +Z up"
    scene.unit_settings.system="METRIC"
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)


if __name__=="__main__":
    build(Path(sys.argv[sys.argv.index("--")+1]).resolve())
