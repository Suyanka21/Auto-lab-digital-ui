"""Console section skin, contiguous pierced deck, control and armrest details."""
from workshop import *
from instruments import vane


def sidewall(s):
    # Cross sections from the outer silhouette to a real undercut side pocket.
    # The forward and rear loops follow the tunnel's changing width and height.
    ring=shape(96,.23)
    rows=[]
    for ry,rz,cy,cz,d,power in (
            (.418,.137,-.042,.455,-.034,.23),(.423,.143,-.043,.457,-.014,.22),
            (.424,.146,-.043,.458,-.003,.21),(.423,.146,-.043,.458,0,.21),
            (.402,.140,-.044,.456,.001,.23),(.240,.093,-.139,.465,.0005,.38),
            (.166,.052,-.143,.468,0,.42),(.158,.048,-.143,.468,-.002,.43),
            (.152,.044,-.143,.467,-.007,.46),(.146,.044,-.146,.464,-.025,.50),
            (.136,.041,-.150,.463,-.032,.53)):
        row=[]
        for j,(a,b) in enumerate(shape(len(ring),power)):
            if ry>.4:
                angle=2*pi*j/len(ring)
                cv,sv=cos(angle),sin(angle);scale=max(abs(cv),abs(sv))
                a=.98*cv/scale+.02*a;b=.98*sv/scale+.02*b
            y=max(FRONT,cy+ry*a+.013*b*(1-abs(a)))
            frac=(cz+rz*b-.31)/.294
            z=.310+frac*(top(y)-.027-.310)+.020*(1-abs(a))*(1-abs(b))-.012*a*(1-abs(b))
            x=width(y)-.009+.010*frac+.003*sin(frac*pi)+d
            row.append((s*x,y,z))
        rows.append(row)
    loft(f"Tunnel {s:+} • drawn side pocket",rows,tun,[body,key],2,[0,0,0,0,0,0,0,0,1,1])


def deck_skin():
    replace(tun,"Deck ","Selector •","Remote pad","Drive mode","Rear register","Rear console")
    # A single welded sheet. Adjacent rectangular cells share the same boundary
    # vertices; each aperture is drawn down from the sheet to its own floor.
    pts=[];faces=[];slots=[];cache={}
    def vertex(x,y,d):
        p=tuple(round(float(v),8) for v in (x,y,top(y)+d))
        if p not in cache:cache[p]=len(pts);pts.append(p)
        return cache[p]
    def strip(a,b,idx):
        for j in range(n):
            k=(j+1)%n;faces.append((a[j],a[k],b[k],b[j]));slots.append(idx)
    n=96
    # Uniform square perimeter stations; joined edge order reversed on neighbours.
    a=np.arange(n)*2*pi/n
    cs,sn=np.cos(a),np.sin(a);scale=np.maximum(abs(cs),abs(sn))
    def bowl(cx,cy,rx,ry,kind):
        if kind=="twin":
            # Twin cradles share one waisted mouth, no crossbar or phantom deck.
            y=cy+ry*sn
            dx=rx*cs*(.58+.59*np.sin(np.minimum(1,abs(sn)/.64)*pi/2)**2)
            return cx+dx,y
        p=.55 if kind=="boot" else .30
        return cx+rx*np.sign(cs)*abs(cs)**p,cy+ry*np.sign(sn)*abs(sn)**p
    for s in (-1,1):
        for ya,yb,k in ((FRONT,-.418,None),(-.418,-.272,"boot" if s==1 else "tray"),
                        (-.272,-.062,"twin" if s==-1 else None),(-.062,.038,None),(.038,.373,None)):
            mid=.5*(ya+yb);dy=.5*(yb-ya)
            oy=mid+dy*sn/scale
            ox=np.array([(width(y)-.017)*(.5*s+.5*dx) for y,dx in zip(oy,cs/scale)])
            outer=[vertex(x,y,0) for x,y in zip(ox,oy)]
            cx=s*(width(mid)-.017)*.5
            if k:
                rx,ry,depth={"tray":(.045,.051,.024),"boot":(.045,.061,.018),"twin":(.048,.096,.064)}[k]
                ix,iy=bowl(cx,mid,rx,ry,k)
                for fac,d,idx in ((1.05,0,0),(1.017,.001,1),(1,.0005,1),(.98,-.002,1),
                                    (.966,-.006,2),(.90,-depth+.004,2),(.85,-depth,2)):
                    inner=[vertex(cx+(x-cx)*fac,mid+(y-mid)*fac,d) for x,y in zip(ix,iy)]
                    strip(outer,inner,idx);outer=inner
            # Triangulate to centre: nonplanar lands follow the deck instead of
            # introducing an arbitrary n-gon interpolation across station breaks.
            centre=vertex(cx,mid,-depth if k else 0)
            for j in range(n):
                faces.append((outer[j],outer[(j+1)%n],centre));slots.append(2 if k else 0)
    ob=mesh("Console deck • paired cup well floors and selector seat",pts,faces,tun,[field,edge,well],slots)
    # Open sheets get a consistent outward orientation before shelling.
    if next(p for p in ob.data.polygons if p.material_index==0).normal.z<0:
        ob.data.flip_normals()
    mod=ob.modifiers.new("Underlying moulding thickness","SOLIDIFY");mod.thickness=.0025;mod.offset=-1
    for s in (-1,1):
        sidewall(s)
    # Retaining leaves reach into each cup from the outboard and inboard wall.
    for y in (-.217,-.117):
        for s in (-1,1):
            x=-.058+s*.045
            m=lambda u,v,d:(x-s*(.0015+d+.004*(1-(v/.017)**2)),y+u,top(y)-.032+v)
            button(f"Cup retainer {y:+.3f}/{s:+} • sprung pad",m,.009,.017,.004,tun,body,.65)


def console_controls():
    r=shape(72,.65)
    rows=[]
    for z,w,h,cy,amp in ((.571,.038,.050,-.346,.001),(.583,.041,.054,-.346,.0012),
            (.591,.039,.050,-.347,.0024),(.605,.032,.044,-.349,.0038),
            (.624,.024,.035,-.350,.0041),(.642,.016,.024,-.353,.0027),
            (.652,.013,.019,-.355,.0014),(.659,.011,.016,-.356,.0004)):
        row=[]
        for i,(x,y) in enumerate(r):
            a=i*2*pi/len(r);f=amp*(.65*cos(5*a+(z-.57)*14)+.35*cos(3*a-.4))
            row.append((.062+(w+f)*x,cy+(h+f)*y,z+.45*f))
        rows.append(row)
    swept("Selector • shaped bellows with biased gathers",rows,tun,key)
    for name,mat,stations in (
        ("Selector • collar",body,[(.651,.011,.016,-.356),(.654,.014,.019,-.356),
                                  (.663,.014,.020,-.356),(.666,.013,.019,-.355)]),
        ("Selector • ergonomic palm grip",cush,[(.658,.011,.017,-.356),(.672,.016,.023,-.355),
        (.687,.019,.028,-.351),(.710,.024,.029,-.346),(.721,.022,.026,-.345),
        (.727,.014,.020,-.345),(.728,.003,.006,-.345)])):
        swept(name,[[(.062+w*x,cy+h*y,z+.002*y) for x,y in shape(36,.67)] for z,w,h,cy in stations],tun,mat)
    button("Selector • release trigger",straight(.062,-.322,.701,.12),.012,.013,.006,tun,body,.60)
    m=surface(.060,-.179,.012)
    aperture("Controller • recessed bridge and palm border",m,.050,.067,.004,.009,tun,body,well,.31)
    button("Controller • touch surface",shifted(m,y=.006,d=-.003),.044,.042,.007,tun,field,.30)
    for j in range(3):
        button(f"Controller • separate shortcut {j+1}",shifted(m,x=(j-1)*.028,y=-.050,d=-.002),
               .013,.006,.008,tun,key,.33)
    m=surface(-.056,-.014,.009)
    aperture("Mode selector • socket",m,.030,.030,.003,.007,tun,body,well,1)
    rows=[]
    for w,d,g in ((.022,-.006,0),(.024,-.004,0),(.024,.001,0),(.025,.003,.0005),
                  (.025,.011,.0005),(.024,.013,0),(.021,.014,0),(.009,.0144,0)):
        rows.append([m((w+g*cos(28*a))*cos(a),(w+g*cos(28*a))*sin(a),d) for a in np.arange(112)*2*pi/112])
    loft("Mode selector • fluted rotary crown",rows,tun,[body],1)
    # The rear opening is drawn into the rear fascia itself: no solid plate
    # blocking the louvers. Retract the bin wall behind its new duct depth.
    for v in bpy.data.objects["Armrest • supporting bin"].data.vertices:
        y=v.co.y;v.co.y-=.038*smooth(.28,.372,y)
    def rear(u,v,d):
        return u,.386-.16*v+d,.452+v
    ring=shape(64,.31)
    rows=[]
    for w,h,vc,d in ((.113,.132,0,-.049),(.118,.137,0,-.039),(.120,.137,0,-.004),
            (.117,.135,0,0),(.110,.127,0,.002),(.093,.038,.070,.003),
            (.089,.035,.070,.004),(.085,.030,.070,.002),(.083,.029,.070,-.002),
            (.081,.028,.070,-.023),(.078,.026,.070,-.028)):
        rows.append([rear(x*w,v*h+vc,d) for x,v in ring])
    loft("Rear fascia • drawn register throat",rows,tun,[body,edge,well],1,[0,0,0,0,0,0,1,1,2,2])
    reg=shifted(rear,y=.070)
    for s in (-1,1):
        for i in (-1,0,1):
            vane(f"Rear register {s:+} • angled blade {i+2}",shifted(reg,x=s*.042,y=i*.012,d=-.006),.038,tun,body)
        button(f"Rear register {s:+} • adjustment tab",shifted(reg,x=s*.041,d=-.003),.009,.003,.006,tun,edge)
    button("Rear register • central divider",reg,.003,.028,.027,tun,key,.4)
    for s in (-1,1):
        button(f"Armrest {s:+} • underside release",straight(s*.059,.361,.607),
               .022,.004,.009,tun,body,.5)
