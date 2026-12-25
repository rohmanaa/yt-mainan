import bpy,bmesh,sys,json,itertools
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); d=sys.argv[2]
dg=bpy.context.evaluated_depsgraph_get()
objs=[o for o in bpy.data.collections['CF2_Character'].all_objects if o.type=='MESH']
T={};tris=0;open_={};pts=[];per={}
for o in objs:
    ev=o.evaluated_get(dg); me=ev.to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    n=sum(1 for e in bm.edges if not e.is_manifold); t=len(bm.calc_loop_triangles()); tris+=t; per[o.name]=t
    if n: open_[o.name]=n
    T[o.name]=BVHTree.FromBMesh(bm); pts+=[v.co.copy() for v in bm.verts]; bm.free(); ev.to_mesh_clear()
pairs=[(a,b) for a,b in itertools.combinations(sorted(T),2) if T[a].overlap(T[b])]
def part(n): return n.replace('CF2_GEO_','')
watch={'Horn vs Ear':('Horn','Ear'),'Crystal ekor vs Head':('Tail_Crystal','Head'),'Crystal ekor vs Leg':('Tail_Crystal','Leg'),
 'Kalung vs Head':('Acc_Collar','Head'),'Kaki kiri vs kanan':('.L','.R'),'Ear vs Head':('Ear','Head'),'Permata vs Kalung':('Acc_Gem','Acc_Collar')}
res={}
for k,(x,y) in watch.items():
    if k=='Kaki kiri vs kanan': hit=[p for p in pairs if all(('Leg' in n or 'Paw' in n or 'Toe' in n) for n in p) and {p[0][-1],p[1][-1]}=={'L','R'}]
    else: hit=[p for p in pairs if (part(p[0]).startswith(x) and part(p[1]).startswith(y)) or (part(p[1]).startswith(x) and part(p[0]).startswith(y))]
    res[k]=[f'{part(a)} x {part(b)}' for a,b in hit]
ext=[round((max(p[i] for p in pts)-min(p[i] for p in pts))*100,1) for i in range(3)]
names={o.name for o in objs}
rep=dict(blender=bpy.app.version_string,objek_mesh=len(objs),segitiga=tris,lebar_cm=ext[0],panjang_cm=ext[1],tinggi_cm=ext[2],
 titik_terendah_cm=round(min(p.z for p in pts)*100,2),mesh_terbuka=open_,
 pasangan_LR_lengkap=all(n[:-1]+('R' if n[-1]=='L' else 'L') in names for n in names if n[-2:] in('.L','.R')),
 jumlah_pasangan_bersilangan=len(pairs),cek_khusus=res,semua_pasangan=[f'{part(a)} x {part(b)}' for a,b in pairs],
 segitiga_terbesar=dict(sorted(per.items(),key=lambda k:-k[1])[:8]))
json.dump(rep,open(d+'/docs/validation.json','w'),indent=1)
print(json.dumps({k:v for k,v in rep.items() if k not in('semua_pasangan',)},indent=1))
