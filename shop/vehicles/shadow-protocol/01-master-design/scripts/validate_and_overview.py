"""python validate_and_overview.py check|wire|exploded"""
import bpy, os, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Master.blend"))
sc=bpy.context.scene
parts=[o for c in bpy.data.collections["SHADOW_PROTOCOL"].children for o in c.objects]
mode=sys.argv[1]
if mode=="check":
    dg=bpy.context.evaluated_depsgraph_get(); G={}
    for o in parts:
        e=o.evaluated_get(dg); me=e.to_mesh()
        V=[e.matrix_world@v.co for v in me.vertices]; F=[list(p.vertices) for p in me.polygons]
        G[o.name]=(V,BVHTree.FromPolygons(V,F),[min(v[i] for v in V) for i in range(3)],[max(v[i] for v in V) for i in range(3)],o.users_collection[0].name,len(me.loop_triangles))
        e.to_mesh_clear()
    def touch(a,b,tol=.06):
        A,B=G[a],G[b]
        if any(A[2][i]>B[3][i]+tol or B[2][i]>A[3][i]+tol for i in range(3)): return False
        if A[1].overlap(B[1]): return True
        return any(B[1].find_nearest(v,tol)[0] for v in A[0]) or any(A[1].find_nearest(v,tol)[0] for v in B[0])
    seen={"Fuselage_Body"}; st=["Fuselage_Body"]
    while st:
        a=st.pop()
        for b in G:
            if b not in seen and touch(a,b): seen.add(b); st.append(b)
    def box(names):
        lo=[min(G[n][2][i] for n in names) for i in range(3)]; hi=[max(G[n][3][i] for n in names) for i in range(3)]; return lo,hi
    lo,hi=box(G)
    body=[n for n,g in G.items() if g[4][:2] in ("01","02","03","07") and not n.startswith(("Wheel","Main_","Nose_Axle","Nose_Strut","Light"))]
    bl,bh=box(body); wl,wh=box([n for n in G if n.startswith("Wheel")])
    air=box([n for n,g in G.items() if g[4][:2]!="04"])
    R=max(math.hypot(v.x,v.y-4) for n,g in G.items() if "Rotor_Blade" in n for v in g[0])
    out={"floating_parts":sorted(set(G)-seen),"objects":len(G),"triangles_evaluated":sum(g[5] for g in G.values()),
      "height_m":round(hi[2],2),"fuselage_length_m":round(air[1][1]-air[0][1],2),"total_length_blade_forward_m":round(air[1][1]-(4-R),2),
      "body_width_m":round(bh[0]-bl[0],2),"gear_span_m":round(wh[0]-wl[0],2),"rotor_diameter_m":round(2*R,2)}
    json.dump(out,open(os.path.join(ROOT,"docs","validation.json"),"w"),indent=2); print(json.dumps(out))
else:
    sc.render.film_transparent=True; bpy.data.objects["Studio_Floor"].hide_render=True
    sc.render.resolution_x,sc.render.resolution_y=1600,900
    cam=bpy.data.objects["CAM_Hero_34"]; sc.camera=cam
    if mode=="wire":
        m=bpy.data.materials.new("TMP_wire"); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value=(0,0,0,1); b.inputs["Emission Color"].default_value=(.45,.75,1,1); b.inputs["Emission Strength"].default_value=1
        dark=bpy.data.materials.new("TMP_dark"); dark.use_nodes=True; dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.01,.015,.025,1)
        for o in parts:
            o.data.materials.clear(); o.data.materials.append(dark)
            if o.type=='MESH':
                d=o.copy(); d.data=o.data.copy(); sc.collection.objects.link(d); d.parent=None; d.matrix_world=o.matrix_world
                d.data.materials.clear(); d.data.materials.append(m)
                w=d.modifiers.new("W",'WIREFRAME'); w.thickness=.012; w.use_even_offset=False
        sc.cycles.samples=12; name="SP_01_Wireframe"
    else:
        off={"02":(0,-1.2,2.2),"03":(0,0,0),"04":(0,0,3.0),"05":(0,2.6,0),"06":(0,5.0,0),"07":(0,0,-1.6),"08":(0,.3,1.4),"09":(0,0,0)}
        bpy.context.view_layer.update()
        base={o:o.matrix_world.copy() for o in parts}
        for o in parts:
            k=o.users_collection[0].name[:2]; d=Vector(off.get(k,(0,0,0))); n=o.name
            side=1 if ("_L" in n) else -1 if ("_R" in n) else 0
            if k in ("03","09"): d=Vector((2.0*side,0,0))
            if k=="02": d.x=1.0*side
            if n=="Nose_Assembly": d=Vector((0,-1.8,0))
            M=base[o].copy(); M.translation+=d
            if o.parent is None: o.matrix_world=M
        cam.location=(34,-20,14); cam.rotation_euler=(Vector((0,6,2))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=62
        sc.cycles.samples=16; name="SP_01_Exploded"
    p=os.path.join(ROOT,"renders",name+".png"); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    from PIL import Image
    im=Image.open(p).convert("RGBA"); Image.alpha_composite(Image.new("RGBA",im.size,(17,25,40,255)),im).convert("RGB").save(p)
