"""Stage 4 revision: edits the delivered Stage 4 .blend and saves the editable master."""
import bpy, bmesh, math, os, ast, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE=os.path.dirname(ROOT)
def pull(path,funcs=None,assigns=()):
    body=ast.parse(open(path).read()).body
    return ast.Module([n for n in body if (isinstance(n,ast.FunctionDef) and (funcs is None or n.name in funcs)) or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in assigns)],[])
CLAY=DARK=TIT=None
exec(compile(pull(os.path.join(BASE,"03-blockout","scripts","build_blockout.py"),None,("ST","PROF","CW")),"s3","exec"))
exec(compile(pull(os.path.join(ROOT,"scripts","build_stage4.py"),{"adopt","make","tree","hit","patch","add_disc","fasteners","hatch","rev","parts"},("AX",)),"s4","exec"))
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04_Detailed.blend"))
sc=bpy.context.scene; D=bpy.data; bpy.context.view_layer.update()
C={c.name[:2]:c for c in D.collections["SHADOW_PROTOCOL"].children}
M=lambda n:D.materials[n]
TIT,ALY,GRA,CYN=M("SP_Titanium"),M("SP_Dark_Alloy"),M("SP_Graphite"),M("SP_Cyan_Emit"); CLAY,DARK=GRA,ALY
missed=[]; log={"boolean":[],"skipped_panels":[]}
def remove(prefix):
    for o in [o for o in parts() if o.name.startswith(prefix)]: D.objects.remove(o)
    bpy.context.view_layer.update()
def remap(name,f):
    o=D.objects[name]; mw=o.matrix_world; inv=mw.inverted()
    for v in o.data.vertices: v.co=inv@f(mw@v.co)
    o.data.update()
# ---- 1. tail fan 1.60 m ----
CY,CZ,NY=11.9,1.95,11.83
def rad(o): return max(math.hypot((o.matrix_world@v.co).y-CY,(o.matrix_world@v.co).z-CZ) for v in o.data.vertices)
S=0.80/max(rad(o) for o in parts() if o.name.startswith("Fan_Blade"))
def chain(o):
    while o.get("host"): o=D.objects[o["host"]]
    return o.name
fan=[o for o in parts() if o.name.startswith("Fan_Blade") or chain(o).startswith(("Fan_","Fan_Duct"))]
world={o:[o.matrix_world@v.co for v in o.data.vertices] for o in fan}; org={o:o.matrix_world.translation.copy() for o in fan}
f=lambda p:Vector((p.x,NY+(p.y-CY)*S,CZ+(p.z-CZ)*S))
D.objects["PIVOT_Tail_Fan"].location+=Vector((0,NY-CY,0)); bpy.context.view_layer.update()
for o in fan:
    mw=o.matrix_world.copy(); mw.translation=f(org[o]); o.matrix_world=mw; bpy.context.view_layer.update(); inv=o.matrix_world.inverted()
    for v,p in zip(o.data.vertices,world[o]): v.co=inv@f(p)
    o.data.update()
# keep the boom, fin and skeg out of the larger aperture
boom=lambda p:Vector((p.x,10.3+(p.y-10.3)*(.65/.82),p.z)) if p.y>10.3 else p
remap("Tail_Boom",boom)
for o in parts():
    if o.name.startswith("Fasteners_Boom"): remap(o.name,boom)
remap("Tail_Boom_Fairing",lambda p:Vector((p.x,10.4+(p.y-10.4)*.775,p.z)) if p.y>10.4 else p)
remap("Tail_Fin",lambda p:Vector((p.x,p.y,2.95)) if abs(p.y-11.9)<.02 and abs(p.z-2.8)<.02 else p)
for o in parts():
    if o.name=="Tail_Ventral_Skeg" or o.name.startswith("Light_Amber_Skeg"): remap(o.name,lambda p:p-Vector((0,0,.12)))
bpy.context.view_layer.update()
# ---- 2. low-profile hub cover (stays at 3.40 m) ----
remap("Rotor_Hub",lambda p:Vector((p.x,p.y,3.34+(p.z-3.34)*.2)) if p.z>3.34 else p)
remove("Hub_Bolts")
rev("Hub_Cover",[(3.348,0),(3.348,.24),(3.362,.24),(3.362,.31),(3.384,.31),(3.40,.27),(3.40,0)],'Z',(0,4,0),TIT,"Rotor_Hub",48,bev=.003)
bm=bmesh.new()
for i in range(8):
    a=math.pi*i/4+math.pi/8; add_disc(bm,Vector((.21*math.cos(a),4+.21*math.sin(a),3.394)),Vector((0,0,1)),.02,.006)
make("Hub_Cover_Screws",bm,ALY,"Hub_Cover")
# ---- 3. real grooves and recessed hatches (booleans) ----
def carve(host,cutter):
    o=D.objects[host]
    for solver in ('EXACT','MANIFOLD','EXACT_NUDGE'):
        before=o.data.copy()
        if solver=='EXACT_NUDGE': cutter.location+=Vector((.0017,.0023,.0011))
        md=o.modifiers.new("cut",'BOOLEAN'); md.object=cutter; md.operation='DIFFERENCE'; md.solver=solver.split('_')[0]
        bpy.context.view_layer.objects.active=o
        while o.modifiers[0]!=md: bpy.ops.object.modifier_move_up(modifier=md.name)
        n0=len(o.data.vertices); bpy.ops.object.modifier_apply(modifier=md.name)
        bm=bmesh.new(); bm.from_mesh(o.data); bad=sum(not e.is_manifold for e in bm.edges); bm.free()
        if not bad and len(o.data.vertices)!=n0: log["boolean"].append((host,solver,"ok",0)); break
        o.data=before
    else: log["boolean"].append((host,cutter.name,"reverted",bad))
    o.data.set_sharp_from_angle(angle=math.radians(30))
    D.objects.remove(cutter); bpy.context.view_layer.update()
def groove(host,c,axis,sgn,w,h):
    k=patch(f"CUT_{host}",host,c,axis,sgn,w,h,ALY,.06,.012,nu=10 if w>h else 1,nv=1 if w>h else 10,bev=0)
    if k: carve(host,k)
for n in [o.name for o in parts() if o.name.startswith("Seam_")]: D.objects.remove(D.objects[n])
for s,t in ((1,"L"),(-1,"R")):
    groove("Fuselage_Main",(s*3,6.6,1.55),'x',s,.018,.55); groove("Nose_Assembly",(s*2,.58,1.08),'x',s,.016,.30)
    groove("Tail_Boom",(s*2,8.85,1.98),'x',s,.016,.36); groove("Tail_Boom",(s*2,10.15,2.02),'x',s,.016,.28)
    groove(f"Gear_Sponson_{t}",(s*3,4.95,1.17),'x',s,.016,.30)
    groove(f"Armor_Nose_Cheek_{t}",(s*3,1.95,1.18),'x',s,.016,.36); groove(f"Armor_Belly_Skirt_{t}",(s*3,4.0,.73),'x',s,.016,.14)
groove("Nose_Assembly",(0,.6,3),'z',1,.014,.42); groove("Engine_Housing",(0,6.75,4),'z',1,.70,.016)
def recessed_hatch(name,host,c,axis,sgn,w,h,m=TIT,hinge=True):
    n,u,v=(Vector(a) for a in AX[axis]); c=Vector(c)
    cut=patch("CUT",host,c,axis,sgn,w+.024,h+.024,ALY,.06,.022,bev=0)
    o=patch(name,host,c,axis,sgn,w,h,m,-.004,.023)
    if not (cut and o): return
    carve(host,cut); col=o.users_collection[0].name[:2]
    fasteners(name+"_Screws",name,[c+u*a*(w/2-.04)+v*b*(h/2-.04) for a in(-1,1) for b in(-1,1)],axis,sgn,.014,ALY)
    if hinge:
        for i,a in enumerate((-.25,.25)): patch(f"{name}_Hinge_{i+1}",name,c+u*a*w+v*(h/2-.035),axis,sgn,w*.16,.028,ALY,.004,nu=2,nv=1,col=col)
    patch(name+"_Latch",name,c-v*(h/2-.07),axis,sgn,.11,.035,ALY,.003,nu=2,nv=1)
for p in ("Hatch_","Cover_"): remove(p)
# hatch() calls of the original build, replayed with the recessed version
hatch=recessed_hatch
calls=ast.parse(open(os.path.join(ROOT,"scripts","build_stage4.py")).read()).body
for node in calls:
    src=ast.unparse(node)
    if isinstance(node,ast.For) and "Hatch_Door" in src:
        sub=[b for b in node.body if "hatch(" in ast.unparse(b) or ast.unparse(b).startswith("A = ")]
        exec(compile(ast.fix_missing_locations(ast.Module([ast.For(node.target,node.iter,sub,[])],[])),"h","exec"))
    elif isinstance(node,ast.Expr) and src.startswith("hatch("): exec(compile(ast.Module([node],[]),"h","exec"))
bpy.context.view_layer.update()
# ---- separate skin panels on bare hull areas, 14 mm gaps ----
def panel(name,side,ys,k0,k1):
    bm=shell_bm(ys,lambda y:(k0,k1),side,-.006,.018,ncol=5); o=make(name,bm,TIT if "Upper" in name else GRA,"Fuselage_Main","03",bev=.004)
    T=tree(name); clash=[p.name for p in parts() if p!=o and p.name not in("Fuselage_Main","Lower_Fuselage") and T.overlap(tree(p.name))]
    if clash: log["skipped_panels"].append((name,clash)); D.objects.remove(o); bpy.context.view_layer.update(); return
    fasteners(f"Fasteners_{name}",name,[(side*3,y,P(y,k,side).z) for y in (ys[0]+.09,ys[-1]-.09) for k in (k0+.14,k1-.14)],'x',side,.013,TIT)
for s,t in ((1,"L"),(-1,"R")):
    panel(f"Panel_Upper_Fwd_{t}",s,[5.0,5.35,5.66],4.02,4.72); panel(f"Panel_Upper_Aft_{t}",s,[5.674,6.0,6.34],4.02,4.72)
    panel(f"Panel_Chin_Fwd_{t}",s,[1.0,1.3,1.6],1.1,1.75); panel(f"Panel_Chin_Aft_{t}",s,[1.614,1.95,2.25],1.1,1.75)
    panel(f"Panel_Tailcone_{t}",s,[7.64,7.74,7.84],2.2,3.9)
    panel(f"Panel_Lower_Mid_{t}",s,[5.52,6.0,6.5],1.0,1.5)
bpy.context.view_layer.update()
fixed=[]
for o in parts():
    ms=o.data.materials
    for i in range(len(ms)-1,-1,-1):
        if ms[i] is None:
            for p in o.data.polygons:
                if p.material_index==i: p.material_index=0
                elif p.material_index>i: p.material_index-=1
            ms.pop(index=i); fixed.append(o.name)
log["empty_material_slots_fixed"]=fixed
log["fan_scale"]=S; log["missed"]=missed
json.dump(log,open(os.path.join(ROOT,"docs","revision_log.json"),"w"),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"SHADOW_PROTOCOL_Stage04R_Editable.blend"),compress=True)
import collections
print("objects",len(parts()),"scale",S,"missed",missed,collections.Counter(x[2] for x in log["boolean"]),[x for x in log["boolean"] if x[2]!="ok"],log["skipped_panels"])
