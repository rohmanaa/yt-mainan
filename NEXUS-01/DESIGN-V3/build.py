import re,numpy as np,bpy,mathutils,math
src=open('car.py').read().split('sc=trimesh.Scene()')[0]
src=src.replace("RW,RA,ZW=.36,.43,.36","RW,RA,ZW=.40,.455,.40")
det=(open('detail.py').read()+open('lamps.py').read()).replace("(2.19,.33)],top(.026),.015","(2.19,.33)],top(.026),.009").replace("'Wheel_'+nm,'red'","'Wheel_'+nm,'gold'").replace('.268,','.305,').replace('(.33,','(.37,').replace('.250,.275','.285,.312').replace('.09,.19','.10,.22').replace('.255,.01','.295,.01').replace('.258,.135','.295,.135').replace('.15,.125','.17,.128').replace('5)*2*np.pi/5','7)*2*np.pi/7')
src=src.replace("exec(open('detail.py').read())","exec(det)")
# closed wheel wells and floor
src=src.replace("def build():","""for nm,(xw,yw) in WHEELS.items():
    s=np.sign(yw);a=np.linspace(-.25,np.pi+.25,40)
    for p,q in zip(a[:-1],a[1:]):
        o=lambda t,y:(xw+np.cos(t)*RA,s*y,max(.14,min(ZW+np.sin(t)*RA,zt(xw+np.cos(t)*RA,y)-.09)))
        add('Wheel_Well_'+nm,'seam',[o(p,.62),o(q,.62),o(q,.90)]);add('Wheel_Well_'+nm,'seam',[o(p,.62),o(q,.90),o(p,.90)])
        add('Wheel_Well_'+nm,'seam',[(xw,s*.62,ZW),o(p,.62),o(q,.62)])
add('Floor','carbon',[(-2.2,-.5,.15),(2.15,-.5,.15),(2.15,.5,.15)]);add('Floor','carbon',[(-2.2,-.5,.15),(2.15,.5,.15),(-2.2,.5,.15)])
def build():""")
exec(src)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n):
    col,me,ro=COL[n];m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    lin=[(v/255)**2.2 for v in col]+[1];I=b.inputs
    I['Base Color'].default_value=lin;I['Metallic'].default_value=me;I['Roughness'].default_value=ro
    if n in('blue','silver'): I['Coat Weight'].default_value=1;I['Coat Roughness'].default_value=.03
    if n in('cyan','red','white'): I['Emission Color'].default_value=lin;I['Emission Strength'].default_value=5
    return m
M={n:mat(n) for n in COL}
for (n,m),g in G.items():
    me=bpy.data.meshes.new(n+'__'+m);me.from_pydata(g.vertices.tolist(),[],g.faces.tolist());me.materials.append(M[m])
    me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
    S.collection.objects.link(bpy.data.objects.new(me.name,me))
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.001))
f=bpy.data.materials.new('floor');f.use_nodes=True;b=f.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(.018,.024,.034,1);b.inputs['Roughness'].default_value=.22;bpy.context.object.data.materials.append(f)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.05,.07,.1,1)
def area(loc,e,sx,sy):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e
    o=bpy.data.objects.new('a',l);S.collection.objects.link(o);o.location=loc
    o.rotation_euler=(-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((0,0,4),220,6,1.2);area((1,-4,1.6),140,6,.35);area((-1,4,1.6),140,6,.35);area((5,1,2),90,2,2);area((-5,-1,2),140,3,.5)
cam=bpy.data.cameras.new('c');c=bpy.data.objects.new('c',cam);S.collection.objects.link(c);S.camera=c
import sys
S.render.engine='CYCLES';S.cycles.samples=(6 if 'q' in sys.argv else 20);S.cycles.use_denoising=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def shot(name,az,el,w_,h,lens=85,dist=13):
    a,e=math.radians(az),math.radians(el);t=mathutils.Vector((0,0,.55))
    c.location=t+dist*mathutils.Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
    c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
    S.render.resolution_x,S.render.resolution_y=w_,h;S.render.filepath='/home/claude/r_%s.png'%name
    bpy.ops.render.render(write_still=True)
import sys
shot("hero",38,13,1200,675) if len(sys.argv)<2 else None
if 'q' in sys.argv: shot('q',20,32,900,560)
if 'views' in sys.argv:
    V={'rear':(142,13,75),'side':(90,3,80),'front':(0,6,90),'back':(180,8,90)}
    for n in sys.argv[2:]: az,el,l=V[n];shot(n,az,el,800,500,l)
if 'glb' in sys.argv: bpy.ops.export_scene.gltf(filepath='NEXUS01_V3_Hypercar.glb')
