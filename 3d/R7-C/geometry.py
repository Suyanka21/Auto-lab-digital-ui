"""Two local cage corrections on the frozen R7-B assembly, in metres."""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
D = Path(__file__).resolve().parent
B = D.parent / "R7-B"
sys.path.insert(0, str(B))
from workshop import AXLE, U, V, N, wp, shape, mesh, np, bpy, FRONT, top, width, GROUPS
from math import cos, sin, pi, tan

SOURCE = "0c5a3dd13e27ddc497551f32ebff35365aeb6c009fec25eac0f6d7d090e4e6a7"


def exchange(ob, points, faces, slots, materials):
    # Keep the original object, its transform, modifiers and collection.
    group = ob.users_collection[0]
    tmp = mesh("Replacement surface", points, faces, group, materials, slots)
    ob.data = tmp.data
    bpy.data.objects.remove(tmp, do_unlink=True)
    ob.data.name = ob.name + " / faired cage"


def crown():
    ob = bpy.data.objects["Airbag pad • tapered unbranded shield"]
    old = ob.data
    n = 64
    pts = [v.co[:] for v in list(old.vertices)[:5*n]]
    faces = [tuple(p.vertices) for p in old.polygons if max(p.vertices) < 5*n]
    # Quad disk: no tiny terminal n-gon and no angle-dependent depth at its pole.
    rim = shape(n, .98)
    ring = []
    for x, v in rim:
        ring.append(len(pts))
        pts.append(wp(x*.071*(1+.22*v-.06*v*v), .066*v-.005, .022))
    for k in range(n):
        j = (k+1) % n
        faces.append((4*n+k, 4*n+j, ring[j], ring[k]))
    grid = {}
    for i in range(-8, 9):
        for j in range(-8, 9):
            r = max(abs(i), abs(j))/8
            a = (pi/4*j/i + (pi if i < 0 else 0) if abs(i) >= abs(j) and i else
                 pi/2-pi/4*i/j + (pi if j < 0 else 0) if j else 0)
            if r == 1:
                grid[i,j] = ring[round(a*n/(2*pi)) % n]
                continue
            x, v = r*cos(a), r*sin(a)
            grid[i,j] = len(pts)
            pts.append(wp(x*.071*(1+.22*v-.06*v*v), .066*v-.005, .0306-.0086*r*r))
    for i in range(-8,8):
        for j in range(-8,8):
            faces.append(tuple(grid[p] for p in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
    exchange(ob, pts, faces, [0]*len(faces), list(old.materials))


def deck_height(y):
    # Replace the kink at -.422 by a tangent-continuous 48 mm transition.
    a,b = -.446,-.398
    if not a < y < b:
        return top(y)
    t = (y-a)/(b-a)
    ma = (top(a)-top(a-.001))/.001
    mb = (top(b+.001)-top(b))/.001
    return (1-t)**2*((1+2*t)*top(a)+t*(b-a)*ma) + t*t*((3-2*t)*top(b)+(t-1)*(b-a)*mb)


def landing():
    ob = bpy.data.objects["Console deck • paired cup well floors and selector seat"]
    old = ob.data
    pts, faces, slots, cache = [], [], [], {}
    def point(x,y,z):
        key = tuple(round(float(v),7) for v in (x,y,z))
        if key not in cache:
            cache[key] = len(pts)
            pts.append((x,y,z))
        return cache[key]
    for p in old.polygons:
        if p.center.y < -.4180001:
            continue
        f = []
        for k in p.vertices:
            x,y,z = old.vertices[k].co
            f.append(point(x,y,z+deck_height(y)-top(y)))
        faces.append(f); slots.append(p.material_index)
    # Match the 24 perimeter intervals per side at the tray and selector land.
    ticks = [(1+tan((i/24-.5)*pi/2))/2 for i in range(25)]
    for s in (-1,1):
        rows = []
        for t in ticks:
            y = FRONT+(-.418-FRONT)*t
            rows.append([point(s*(width(y)-.017)*u,y,deck_height(y)) for u in ticks])
        for i in range(24):
            for j in range(24):
                faces.append((rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]))
                slots.append(0)
    exchange(ob, pts, faces, slots, list(old.materials))
    m = ob.data
    if next(p for p in m.polygons if p.material_index==0).normal.z < 0:
        m.flip_normals()
    # Use the crown's tangent at the forward top corners, not normals averaged
    # against the deep tray lips or the underside created by Solidify.
    normals = [(0,0,0)] * len(m.loops)
    for p in m.polygons:
        if p.material_index == 0:
            for i in p.loop_indices:
                y = m.vertices[m.loops[i].vertex_index].co.y
                step = .0001 if y < -.32 else .018
                dy = (deck_height(y+step)-deck_height(y-step))/(2*step)
                normals[i] = tuple(np.array((0,-dy,1))/np.hypot(1,dy))
    m.normals_split_custom_set(normals)
