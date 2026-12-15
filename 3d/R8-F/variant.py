"""Reversible front-door cognac variant (owner review only; no approved master is changed).
R4's cognac hide gets its colour from one tone ColorRamp (0.90x and 1.04x of linear #75431E) feeding Base Color.
The variant is a separate copy of that material whose two ramp stops are scaled per channel by K; grain, bump, sheen and
roughness are untouched. Applying it to a door swaps the material slot; removing it restores R4's own material."""
K=(1.100,1.074,1.112)  # calibrated on the R8-C coupon pad: 173.5/124.3/84.0 vs approved 173.6/124.3/83.8 (coupons.json)
NAME="R8F_VARIANT_Front_Door_Cognac_Matched"
def make(src,k=K,name=NAME):
    m=src.copy();m.name=name;m["R8F_variant_of"]=src.name;m["R8F_variant_linear_scale"]=list(k)
    ramps=[n for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeValToRGB"]
    assert len(ramps)==1,"expected R4's single tone ramp"
    for e in ramps[0].color_ramp.elements:e.color=tuple(c*s for c,s in zip(e.color[:3],k))+(1,)
    return m
def apply(collection,var):
    n=0
    for o in collection.all_objects:
        for s in getattr(o,"material_slots",[]):
            if s.material and s.material.name.startswith("R4_MASTER_Cognac_Padded_Leather"):s.material=var;n+=1
    return n
