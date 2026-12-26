"""Usage: python render.py ASSETDIR SHOT[,SHOT..] [scale%] [samples] [outdir]   Front of the car is -Y, left is +X."""
import bpy,sys,os,math,numpy as np
from PIL import Image
from mathutils import Vector
D=sys.argv[1];shots=[int(x) for x in sys.argv[2].split(',')]
pct=int(sys.argv[3]) if len(sys.argv)>3 else 100
spp=int(sys.argv[4]) if len(sys.argv)>4 else 24
out=sys.argv[5] if len(sys.argv)>5 else D+'/previews'
# name, azimuth (0=front, 90=left), elevation, lens, fill margin, parts to frame (None=whole car), look
S={1:('hero_front_3q',38,13,70,.86,None,'studio'),2:('rear_3q',142,15,70,.86,None,'studio'),
3:('side_profile',90,3,135,.90,None,'studio'),4:('front',0,6,110,.72,None,'studio'),5:('rear',180,7,110,.72,None,'studio'),
6:('top',90,89.9,135,.86,None,'studio'),
7:('headlight_detail',24,17,100,.92,[('box',(.25,-2.4,.38),(1.0,-1.55,.78))],'dark'),
8:('rear_light_diffuser',166,8,90,.92,[('box',(-.85,1.9,.12),(.85,2.4,.95))],'dark'),
9:('wheel_tire',78,4,120,.80,['Wheel_FL'],'studio'),
10:('side_air_intake',112,11,90,.92,[('box',(.7,.0,.18),(1.15,1.25,.85))],'studio'),
11:('cockpit_windows',68,27,85,.90,[('box',(-.8,-.8,.75),(.95,.75,1.22))],'studio'),
12:('front_hood_surface',18,36,85,.92,[('box',(-.8,-2.25,.55),(.8,-.75,.95))],'studio'),
13:('premium_studio_hero',52,6,55,.80,None,'dark'),
14:('clean_technical',45,30,200,.82,None,'white'),
15:('neutral_product',32,10,90,.80,None,'grey')}
bpy.ops.wm.open_mainfile(filepath=D+'/source/NEXUS01_V4_Hypercar.blend')
sc=bpy.context.scene
cars=[o for o in sc.objects if o.type=='MESH']
def verts(sel):
    P=[]
    for o in cars:
        if sel and not o.name.startswith(tuple(sel)): continue
        P+=[o.matrix_world@v.co for v in o.data.vertices]
    return np.array(P)
def lin(c): return tuple((x/255/12.92) if x/255<=.04045 else ((x/255+.055)/1.055)**2.4 for x in c)
LOOK={'studio':dict(top=(16,19,27),mid=(60,70,90),floor=(30,35,46),key=1.0,rough=.22),
 'dark':dict(top=(3,4,7),mid=(20,27,42),floor=(8,10,15),key=.75,rough=.12),
 'grey':dict(top=(200,202,205),mid=(228,229,231),floor=(205,206,208),key=.9,rough=.55),
 'white':dict(top=(240,241,243),mid=(246,246,247),floor=(236,237,239),key=.9,rough=1.0)}
mat=bpy.data.materials.new('Floor');mat.use_nodes=True
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.002));floor=bpy.context.object;floor.data.materials.append(mat)
def area(name,loc,size,power,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=power;l.color=color
    o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector((0,0,.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
lights=[area('top',(0,0,3.6),(2.2,5.5),110),area('left',(4.2,-.5,1.5),(.7,6),90),area('right',(-4.2,.8,1.8),(.7,6),65,(.8,.88,1)),
 area('front',(1.5,-5,1.6),(3,.8),60),area('rear',(-1.5,5,2),(3,.6),80,(.75,.85,1))]
base=[l.data.energy for l in lights]
w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True
cam=bpy.data.cameras.new('C');co=bpy.data.objects.new('C',cam);sc.collection.objects.link(co);sc.camera=co
r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=3840,2160;r.resolution_percentage=pct
c=sc.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.08;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.use_light_tree=False;c.denoising_prefilter='FAST'
sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=90
for i in shots:
    name,az,el,lens,fill,sel,look=S[i];L=LOOK[look]
    for l,e in zip(lights,base): l.data.energy=e*L['key']
    nt=w.node_tree;nt.nodes.clear();N=nt.nodes.new
    tc=N('ShaderNodeTexCoord');sp=N('ShaderNodeSeparateXYZ');mr=N('ShaderNodeMapRange');rp=N('ShaderNodeValToRGB');bg=N('ShaderNodeBackground');o=N('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs['Z'],mr.inputs[0])
    mr.inputs[1].default_value,mr.inputs[2].default_value=-1,1
    els=rp.color_ramp.elements;els[0].position=0;els[0].color=(*lin(L['floor']),1);els[1].position=.5;els[1].color=(*lin(L['mid']),1)
    els.new(.66).color=(*lin(L['top']),1)
    nt.links.new(mr.outputs[0],rp.inputs[0]);nt.links.new(rp.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],o.inputs[0])
    b=mat.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*lin(L['floor']),1);b['Roughness'].default_value=L['rough']
    b['Specular IOR Level'].default_value={'white':0,'grey':.2}.get(look,.12)
    a,e=math.radians(az),math.radians(el)
    d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    q=d.to_track_quat('Z','Y');co.rotation_euler=q.to_euler();cam.lens=lens;cam.sensor_width=36;cam.clip_end=1000
    rt=np.array(q@Vector((1,0,0)));up=np.array(q@Vector((0,1,0)));dn=np.array(d)
    if sel and sel[0][0]=='box':
        _,lo,hi=sel[0];P=np.array([(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])
    else: P=verts(sel)
    tx=18/lens*fill;ty=tx*9/16
    T=(P.max(0)+P.min(0))/2
    for _ in range(12):
        q_=P-T;x,y,z=q_@rt,q_@up,q_@dn
        dist=max((z+np.abs(x)/tx).max(),(z+np.abs(y)/ty).max())
        sx,sy=x/(dist-z),y/(dist-z)
        T=T+rt*(sx.max()+sx.min())/2*dist+up*(sy.max()+sy.min())/2*dist
    q_=P-T;x,y,z=q_@rt,q_@up,q_@dn
    dist=max((z+np.abs(x)/tx).max(),(z+np.abs(y)/ty).max())
    co.location=Vector(T+dn*dist)
    final=f'{out}/{i:02d}_{name}.png'
    if os.path.exists(final): continue
    # resumable horizontal strips with 24 px overlap
    H=r.resolution_y*pct//100;NB=6;h=H//NB;parts=[]
    os.makedirs('/tmp/strips',exist_ok=True)
    for k in range(NB):
        y0,y1=max(0,k*h-24),min(H,(k+1)*h+24);f=f'/tmp/strips/{i}_{k}.png';parts.append((f,y0,y1,k))
        if os.path.exists(f): continue
        r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x=0,1
        r.border_min_y,r.border_max_y=y0/H,y1/H;r.filepath=f+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(f+'.tmp.png',f)
        print('STRIP',i,k,flush=True)
    full=Image.new('RGB',(r.resolution_x*pct//100,H))
    for f,y0,y1,k in parts:
        im=Image.open(f).convert('RGB');top=y1-(k+1)*h     # crop the overlap (image rows run top-down)
        full.paste(im.crop((0,top,full.width,top+h)),(0,H-(k+1)*h))
    full.save(final,compress_level=9)
    for f,*_ in parts: os.remove(f)
    print('DONE',i,flush=True)
