"""Shell surfaces in world mm (+X driver side, +Y aft). Measured edges come from profiles.json; every other number is an assumption listed in README.md."""
import json, math
from bisect import bisect_right
from itertools import accumulate
from pathlib import Path

P = json.loads((Path(__file__).resolve().parent/"profiles.json").read_text())


def curve(points,smooth=False):
    xs,ys = zip(*points)
    def f(x):
        if x<=xs[0]: return ys[0]
        if x>=xs[-1]: return ys[-1]
        i = bisect_right(xs,x)-1
        t = (x-xs[i])/(xs[i+1]-xs[i])
        if not smooth: return ys[i]+(ys[i+1]-ys[i])*t
        h = xs[i+1]-xs[i]
        m = lambda k: (ys[min(k+1,len(xs)-1)]-ys[max(k-1,0)])/(xs[min(k+1,len(xs)-1)]-xs[max(k-1,0)])
        return ((1+2*t)*(1-t)**2*ys[i]+t*(1-t)**2*h*m(i)+t*t*(3-2*t)*ys[i+1]+t*t*(t-1)*h*m(i+1))
    return f


def step(a,b,x):
    t = min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)


# Measured silhouettes of the complete approved door trims, offset by an exact normal gap.
def silhouette(key,mid):
    lead,tail,low = [],[],[]
    for z,a,b in P[key+"ByZ"]: lead.append((a,z)); tail.append((b,z))
    for y,z in P[key+"ByY"]: low.append((y,z))
    pts = lead+tail+low
    def reach(t,gap,axis,sign,sel):
        best = None
        for p in sel:
            d = p[axis]-t
            if abs(d)<=gap:
                v = p[1-axis]+sign*math.sqrt(gap*gap-d*d)
                best = v if best is None else (max if sign>0 else min)(best,v)
        return best
    F = [p for p in pts if p[0]<mid]; B = [p for p in pts if p[0]>mid]
    memo = {}
    def table(axis,sign,sel,gap,lo,hi):
        k = (axis,sign,gap)
        if k not in memo:
            rows = [(t,reach(t,gap,axis,sign,sel)) for t in range(lo,hi,3)]
            rows = [r for r in rows if r[1] is not None]
            if axis==1: rows = list(zip([r[0] for r in rows],accumulate([r[1] for r in rows],min if sign<0 else max)))
            memo[k] = curve(rows)
        return memo[k]
    return (lambda z,gap=2.:table(1,-1,F,gap,150,1100)(z),lambda z,gap=2.:table(1,1,B,gap,150,1100)(z),
            lambda y,gap=2.:table(0,-1,pts,gap,-760,1640)(y))


FRONT_LEAD,FRONT_TAIL,BOTTOM_F = silhouette("frontE",0)
REAR_LEAD,REAR_TAIL,BOTTOM_R = silhouette("rearD",1000)
DOOR_X = 877.                                         # one trim origin for all four doors (R10: 848 front, 905 rear)
CARRIER = {"front":DOOR_X+6,"rear":DOOR_X+6}
TOP = {"front":curve([(-700,1036),(-570,1041),(-280,1046),(0,1057),(230,1062),(461,1068)]),
       "rear":curve([(560,1040),(850,1048),(1220,1057),(1575,1067)])}
# Measured liner side edge.
LINER_X = curve([(r[0],r[1]) for r in P["linerSide"] if -580<r[0]<1660])
LINER_Z = curve([(r[0],r[3]) for r in P["linerSide"] if -580<r[0]<1660])

BELT = 1066.
# Assumed plan bow of the side glass at the belt. Must clear the trim backs at 883.
BELT_X = curve([(-1260,818),(-1000,854),(-700,891),(-200,903),(300,909),(600,912),(1000,914),(1575,909),(1850,893),(2140,858)],True)


def side(y,z):
    """Outer plane of side glass and pillars: belt bow leaning to 34 mm outside the liner edge."""
    b = BELT_X(y)
    lean = (b-LINER_X(y)-34)/(LINER_Z(y)-BELT)
    t = (z-BELT)/370
    return b-lean*(z-BELT)+14*max(0,t*(1-t))


def skin(y,z):
    return BELT_X(y)+9+curve([(100,-24),(200,-9),(330,6),(480,22),(700,31),(900,28),(1000,15),(1066,0)],True)(z)


A_SLOPE = 360/580
def a_line(y): return 1390+A_SLOPE*(y+600)           # windscreen edge, assumed rake
def a_low(y): return a_line(y)-88
def rear_line(y): return 1352-(y-1705)*277/355       # tailgate glass edge, assumed rake
def c_line(z): return 1572-(z-1070)*172/322          # rear door glass trailing edge
def rail(y): return LINER_Z(y)-9


FLOOR_F,FLOOR_R,CARGO = 236.,247.,580.
MOUNT_F,MOUNT_R = 243.95,254.95                      # 0.05 mm modelling gap under measured feet
FLOOR_PATH = [(-1022,1015),(-1018,860),(-1004,640),(-960,470),(-880,360),(-790,268),(-735,238),(-690,FLOOR_F),(560,FLOOR_F),
              (735,FLOOR_R),(1338,FLOOR_R),(1354,262),(1366,420),(1377,545),(1392,574),(1425,CARGO),(2098,CARGO)]
HALF = curve([(-1022,792),(-720,790),(-640,692),(250,692),(600,772),(1340,784),(1440,784),(2098,770)])
def tunnel(y,x):
    top = curve([(-1022,0),(-900,0),(-700,40),(400,40),(520,24),(735,18),(752,0)])(y)
    return top*(1-step(118,206,abs(x)))


SHUT = 13.                                           # assumed trim-to-body shut gap


def sill_top(y):
    """Offset underside of both trims, bridged below the B-pillar foot."""
    if y<325: return min(395,BOTTOM_F(max(y,-600),SHUT))
    if y<650: return curve([(325,min(395,BOTTOM_F(325,SHUT))),(352,395),(600,395),(650,BOTTOM_R(650,SHUT))])(y)
    return BOTTOM_R(min(y,1240),SHUT)


# Hardware interfaces. Positions are assumed; no drawing or PRIMARY dimensions them.
HINGE = {"front":(909,-742),"rear":(930,483)}       # vertical axes, 30 mm ahead of each shut line so door edges only swing outward
HINGE_Z = (545,875)
DOOR_LAP = 36.                                        # rear door skin runs past its trim to cover the latch
LATCH_Z = {"front":640,"rear":800}
SEATBELT = [(1562,1236),(1500,1010),(1420,790),(1345,560),(1318,300)]   # rear outer belt path (y,z)
SEATBELT_X = curve([(300,742),(560,731),(790,731),(900,745),(1010,775)],True)

# ISOFIX: each anchor is bolted to the floor and rises through a sleeved slot in the bench derivative. X is the bar centre;
# `riser` is the strip's X range, moved inboard at the outer anchors to miss the approved feet (|X| 589 to 643).
def isofix(fit):
    rows = []
    for g in fit:
        s = 1 if g["x"]>0 else -1; a = abs(g["x"]); outer = a>450
        riser = (566.,586.) if outer else (a-10,a+10)
        rows.append(dict(x=g["x"],s=s,bar=(a-13,a+13),riser=riser,y=g["backY"]-7,strip=g["backY"]+21,z=g["cushionZ"]+12.1,
            mouth=((a-16,a+16),(g["backY"]-14,g["backY"]+15),(486.,g["cushionZ"]+23)),      # always narrower than the guide that covers it
            throat=((a-16,a+16),(g["backY"]+15,g["backY"]+27),(486.,g["cushionZ"]+23)),
            link=((min(a-16,riser[0]-3),a+16),(g["backY"]+13,g["backY"]+27),(486.,501.)),          # sideways offset, hidden below the cushion
            shaft=((riser[0]-3,riser[1]+(1.5 if outer else 3)),(g["backY"]+13,g["backY"]+27),(300.,486.))))
    return rows
TETHER = ((-450.6,1560),(450.6,1560))                # top-tether loops on the cargo floor: position assumed
