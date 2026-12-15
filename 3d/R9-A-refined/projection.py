"""Blender 5.2.2. Measure the evaluated opening by sightline, without moving the scene."""
import json
import sys
from math import atan, degrees, tan
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

W = 1400
MID = W * 768 / 2752
F = W * 20.8 / 36


def study():
    dg = bpy.context.evaluated_depsgraph_get()
    roof = bpy.data.collections["R9A • Lining"].objects[0]
    trees = {obj.name: BVHTree.FromObject(obj, dg)
             for obj in [roof, *bpy.data.collections["R9A • Moonroof"].objects]}
    panel = "Moonroof • inset smoke panel"
    results = []
    pitch = atan(.24)
    for drop in (0, 60, 120, 180):
        eye = Vector((0, 1.94, 1.21-drop/1000))
        # Hold the near shoulder in frame. Lens, roof and eye Y stay fixed.
        tilt = pitch + atan((.376+drop/1000)/1.655) - atan(.376/1.655)
        rows = []
        for i in range(3600, 5001):
            ray = (0, -1, tan(tilt+atan((MID-i/10)/F)))
            hits = [(d, name) for name, tree in trees.items()
                    if (d := tree.ray_cast(eye, ray)[3]) is not None]
            if not hits:  # Below the front header
                continue
            name = min(hits)[1]
            if name != roof.name:
                rows.append((i/10, name))
        def span(values):
            return [min(values), max(values), round(max(values)-min(values)+.1, 1)]
        assert all(round(b[0]-a[0],1) == .1 for a,b in zip(rows,rows[1:]))
        results.append(dict(dropMm=drop, pitchDeg=round(degrees(tilt), 3),
                            visibleStackPx=span([y for y, _ in rows]),
                            visiblePanelPx=span([y for y, name in rows if name == panel])))

    def project(y, z):
        d = 1940-y
        return round(MID - F*((z-1210)-d*.24)/(d+.24*(z-1210)), 2)

    def crown(y):
        b = (y-445)/1100
        return 1587 - 34*b*b - 28*b**4

    def nominal(back, front, curved):
        rows = [project(y, crown(y) if curved else crown(back)) for y in (back, front)]
        return rows + [round(rows[1]-rows[0], 2)]

    return dict(widthPx=W, centreRayTests=results,
                nominalCurvedPx=nominal(285,-305,True),
                nominalFlatPx=nominal(285,-305,False),
                nominalLongerFront60Px=nominal(285,-365,True),
                nominalLongerBack60Px=nominal(345,-305,True))


if __name__ == "__main__":
    data = json.dumps(study(),indent=2,ensure_ascii=False)
    print(data)
    Path(sys.argv[-1]).write_text(data+"\n")
