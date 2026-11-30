"""Fascia, instrument and handwheel construction, independent of look development."""
from workshop import *


def vane(name,mapping,w,group,material):
    # Airfoil section, not a flat strip. The rear edge rises away from the occupant.
    yz=[(.0016,.002),(.0020,-.001),(.0014,-.006),(.0062,-.019),
        (.0047,-.021),(-.0008,-.008),(-.0019,-.001),(-.001,.002)]
    return swept(name,[[mapping(t*w,v,d) for v,d in yz] for t in (-1,-.985,-.62,0,.62,.985,1)],group,material,1)


def barrel(name,m,w,h,g,face,back):
    aperture(name+" • annular socket",m,w,h,.003,.009,g,back,well,.99)
    button(name+" • thumb crown",shifted(m,d=.003),w-.004,h-.004,.011,g,face,.98)


def outlet(name,m,w,h,g,lipmat,levels,profile=None):
    aperture(name+" • recessed duct",m,w,h,.0038,.037,g,lipmat,well,.35,profile=profile)
    for j in range(7):
        x=(j-3)*(w-.009)/3.5
        blade=lambda u,v,d:m(x+u+.16*d,v,d-.021)
        pad(name+f" • rear fin {j+1}",blade,.0012,h*.70,.012,g,key,.46)
    for i,v in enumerate(levels):
        vane(name+f" • airfoil {i+1}",shifted(m,y=v,d=-.009),w-.006,g,body)
    button(name+" • slider saddle",shifted(m,x=-.14*w,y=levels[len(levels)//2],d=-.005),
           min(.016,.22*w),.0037,.008,g,edge,.42)


def marks(name,m,radius,start,end,count,g):
    # Unnumbered indices: bespoke scale-free dial hardware.
    pts=[];faces=[]
    for i,a in enumerate(np.linspace(start,end,count)):
        tip=.006 if i%3==0 else .0031
        ex=np.array([cos(a),sin(a)]);ey=np.array([-sin(a),cos(a)])
        base=len(pts)
        for d in (0,.00065):
            for r,w in ((radius-tip,-.00075),(radius,-.00075),(radius,.00075),(radius-tip,.00075)):
                u,v=ex*r+ey*w;pts.append(m(u,v,d))
        faces.extend(tuple(base+n for n in f) for f in ((3,2,1,0),(4,5,6,7),
            (0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    mesh(name,pts,faces,g,[edge])


def hand(name,m,length,angle,g,mat):
    a=np.array([cos(angle),sin(angle)]); b=np.array([-a[1],a[0]])
    swept(name,[[m(*(a*r+b*w*i),.0013*z) for i,z in shape(12,.55)]
          for r,w in ((-.004,.0018),(0,.0026),(.005,.0024),(length-.001,.00065),(length,.0003))],g,mat,1)


def switchpack():
    # Draw all openings into the SAME press-formed face instead of fastening
    # horizontal slabs to a backing. Common cell-edge vertices are welded.
    pts=[];faces=[];slots=[];seen={}
    def m(x,z,d):
        return stack_face(x,z-.774,-.013+.003*(1-(x/.18)**2)+d)
    def vertex(x,z,d):
        p=tuple(round(float(v),8) for v in m(x,z,d))
        if p not in seen:seen[p]=len(pts);pts.append(p)
        return seen[p]
    # Equal-width cells in every tier ensure no T junctions at tier boundaries.
    # One broad media aperture occupies its own full-width tier.
    n=64
    a=np.arange(n)*2*pi/n
    cs,sn=np.cos(a),np.sin(a);norm=np.maximum(abs(cs),abs(sn))
    def cell(z0,z1,w,h,depth,power):
        mid=(z0+z1)*.5;ext=.175
        prev=[vertex(ext*x,mid+.5*(z1-z0)*v,0) for x,v in zip(cs/norm,sn/norm)]
        r=shape(n,power)
        for scale,d,slot in ((1.03,0,0),(1.005,-.0004,0),(1,-.0017,1),(.985,-depth+.0007,1),(.975,-depth,1)):
            ring=[vertex(w*x*scale,mid+h*v*scale,d) for x,v in r]
            for j in range(n):
                k=(j+1)%n;faces.append((prev[j],prev[k],ring[k],ring[j]));slots.append(slot)
            prev=ring
        faces.append(tuple(prev));slots.append(1)
        return mid
    mids=[cell(*vals) for vals in ((.695,.744,.142,.0105,.015,.23),
                (.744,.774,.151,.009,.013,.23),(.774,.804,.102,.004,.012,.25),
                (.804,.832,.037,.006,.009,.32))]
    ob=mesh("Switchpack • one pierced and stepped fascia",pts,faces,dash,[body,well],slots)
    if ob.data.polygons[0].normal.y<0:ob.data.flip_normals()
    shell=ob.modifiers.new("Housing wall","SOLIDIFY");shell.thickness=.004
    for row,(mid,num,w,h) in enumerate(((mids[0],5,.0268,.0086),(mids[1],7,.0201,.0075),(mids[3],1,.034,.0046))):
        for j in range(num):
            x=(j-(num-1)/2)*(.282/num if row==0 else .299/num)
            button(f"Switch bank {row+1} • supported rocker {j+1}",
                   lambda u,v,d:m(x+u,mid+v,d+.0004),w,h,.014,dash,key,.30,.00045)
    for s in (-1,1):
        barrel(f"Audio {s:+} • rotary",lambda u,v,d:m(s*.147+u,mids[2]+v,d+.005),.015,.015,dash,body,edge)


def instruments():
    replace(dash,"Passenger end vent","Driver end vent","Passenger centre vent","Driver centre vent",
        "Centre outlet","Clock •","Audio carrier","Climate carrier","Climate bank","Glovebox lid","Display • saddle")
    # Return the knee shell under the binnacle sill, not through its floor.
    for vert in bpy.data.objects["Driver knee bolster • column return"].data.vertices:
        x,y,z=vert.co
        vert.co.z-=.029*smooth(.188,.245,x)*(1-smooth(.600,.660,x))*smooth(.750,.823,z)
    for vert in bpy.data.objects["Floating padded shelf • rolled leading edge"].data.vertices:
        x,y,z=vert.co
        if y>-.77:
            vert.co.y-=.037*(smooth(.183,.214,x)*(1-smooth(.245,.28,x))+
                              smooth(.575,.611,x)*(1-smooth(.642,.67,x)))*smooth(-.77,-.66,y)
    def cluster(u,v,d):
        return .425+u,-.611-.22*v+d+.013*(u/.212)**2,.917+v
    rows=[]
    for w,h,d in ((.181,.073,-.077),(.189,.078,-.073),(.191,.080,-.062),
                  (.188,.079,-.056),(.184,.077,-.055),(.15,.066,-.055),(.028,.015,-.055)):
        rows.append([cluster(w*x,h*z+.069*(1-smooth(.042,.086,abs(w*x)))*smooth(.010,.074,-h*z),d)
                     for x,z in shape(64,.55)])
    loft("Instrument carrier • common moulded backplate",rows,dash,[body],1)
    m=shifted(cluster,y=.006,d=-.052)
    aperture("Cluster • neutral information window",m,.023,.033,.003,.003,dash,body,key,.34)
    for s in (-1,1):
        def dial(u,v,d):
            x=s*.088+u
            return (.425+x,-.611-.22*(v+.003)+d+.013*(x/.212)**2-.0515,.920+v+.0000)
        marks(f"Instrument {s:+} • stepped indices",shifted(dial,d=.002),.054,-.22*pi,1.22*pi,40,dash)
        hand(f"Instrument {s:+} • pointer",shifted(dial,d=.004),.048,(.83 if s==1 else .17)*pi,dash,edge)
        button(f"Instrument {s:+} • pivot",shifted(dial,d=.005),.004,.004,.006,dash,key,1,.00025)
    for s in (-1,1):
        m=lambda u,v,d:stack_face(s*.106+u,v+.091,d-.0028)
        outlet(("Driver" if s>0 else "Passenger")+" centre register",m,.069,.029,dash,body,[-.013,0,.013])
    blade=bpy.data.objects["Passenger trim blade • tapered vent transition"]
    for vert in blade.data.vertices:
        x=vert.co.x
        if x<-.47:
            t=1-smooth(-.545,-.47,x)
            old=deck(x)-.038
            vert.co.z+=t*((.882-.018*(x+.64))-old-.72*(vert.co.z-old))
    for name,x,w,h in (("Passenger",-.640,.105,.028),("Driver",.693,.058,.047)):
        def vent(u,v,d):
            taper=(1+.16*u/w) if x<0 else 1
            v=v*taper+(u/w)**2*.003+(.032*u if x<0 else 0)
            return x+u,near(x+u)-.005-.24*v+d,(.837 if x<0 else .843)+v
        outlet(name+" outer register",vent,w,h,dash,edge,np.linspace(-.52*h,.52*h,3))
    m=shifted(stack_face,y=.092,d=.0002)
    aperture("Timepiece • recessed neutral case",m,.029,.029,.0032,.011,dash,edge,key,1)
    marks("Timepiece • bare chapter ring",shifted(m,d=-.010),.023,0,2*pi*11/12,12,dash)
    for a,l in ((.22*pi,.019),(.73*pi,.012)):
        hand("Timepiece • "+("long" if l>.015 else "short")+" hand",shifted(m,d=-.007),l,a,dash,edge)
    switchpack()
    for s in (-1,1):
        # Two feet and a curved bridge support the screen at its rear case lip.
        foot=straight(-.012+s*.103,-.700,.944,.22)
        pad(f"Display foot {s:+} • socket",foot,.032,.021,.034,dash,body,.55)
    across("Display • tapered mounting saddle",-.149,.125,
        lambda x:[(-.755,.931),(-.751,.939),(-.722,.963-.007*(x/.15)**2),
        (-.704,.968-.007*(x/.15)**2),(-.681,.953),(-.682,.935),(-.699,.931)],dash,skin)
    # Rolled under-shelf corners run from the horizontal pad down the stack's cheeks.
    for s in (-1,1):
        swept(f"Stack shoulder {s:+} • padded downturn",[[stack_face(s*(x+a*w),v+b*h,d+.005*b)
              for a,b in shape(24,.71)] for x,v,d,w,h in (
            (.142,.148,-.022,.022,.009),(.168,.147,-.019,.017,.011),
            (.183,.138,-.018,.012,.011),(.188,.119,-.019,.010,.017),
            (.190,.084,-.021,.008,.021),(.190,.018,-.024,.007,.022),
            (.186,-.043,-.023,.005,.015),(.181,-.081,-.025,.003,.007))],dash,cush)
    # A compound-curved glovebox door with an actual drawn finger bowl in its skin.
    def lid(u,v,d):
        x=-.465+u
        return (x,near(x)-.012+.31*v+.008*(1-(u/.277)**2)+d,.641+v+.008*(1-(u/.277)**2))
    ring=shape(64,.24)
    replace(dash,"Passenger bolster and glovebox carrier")
    loft("Glovebox carrier • returned door aperture",[[lid(x*w,z*h,d) for x,z in ring]
        for w,h,d in ((.274,.081,-.112),(.283,.082,-.078),(.285,.081,-.007),
        (.281,.079,-.002),(.272,.073,-.002),(.271,.072,-.005),(.270,.071,-.035),
        (.267,.067,-.049))],dash,[body],1)
    rows=[]
    for w,h,vc,d in ((.259,.063,0,-.031),(.267,.067,0,-.012),(.268,.069,0,-.003),
           (.266,.068,0,0),(.251,.062,0,.0006),(.064,.018,.036,.001),
           (.051,.012,.036,.0007),(.048,.009,.036,-.001),(.046,.008,.036,-.010),
           (.042,.006,.035,-.016)):
        rows.append([lid(x*w,z*h+vc,d) for x,z in ring])
    loft("Glovebox lid • pressed finger well",rows,dash,[cush,well],1,[0,0,0,0,0,0,0,1,1])


def handwheel():
    for s in (-1,1):
        def pod(u,v,d):
            return wp(s*(.119+u),.015+v+.13*u+.14*v*u/.036,
                      .016+.16*u+.105*v-.003*(u/.038)**2+d)
        aperture(f"Thumb pod {s:+} • fitted switch basket",pod,.037,.024,.003,.012,wh,field,well,.51)
        for j,(x,y,w,h) in enumerate(((-.021,.006,.009,.011),(.000,.006,.009,.011),
                                     (.021,.006,.009,.011),(-.013,-.012,.014,.005),(.017,-.012,.013,.005))):
            button(f"Thumb pod {s:+} • key {j+1}",shifted(pod,x=x,y=y,d=-.0016),
                   w,h,.0105,wh,key if j<3 else body,.52,.0011)
    stations=[(-.067,.048,-.004),(-.082,.055,-.004),(-.100,.043,-.003),
        (-.122,.031,.004),(-.140,.029,.011),(-.153,.030,.018),(-.158,.033,.019)]
    swept("Lower spoke • wrapped front insert",[[wp(x*w,v+.009*x*x,d+.003*(1-x*x)+b*.003)
           for x,b in shape(36,.45)] for v,w,d in stations],wh,edge)
