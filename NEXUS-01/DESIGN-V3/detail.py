def mesh(n,m,g):
    for f in g.triangles: add(n,m,list(f))
def tube(n,m,pts,r):
    pts=np.array(pts,float)
    for a,b in zip(pts[:-1],pts[1:]):
        if np.linalg.norm(b-a)>1e-4: mesh(n,m,trimesh.creation.cylinder(radius=r,segment=[a,b],sections=8))
def box(n,m,ext,at): mesh(n,m,trimesh.creation.box(ext,trimesh.transformations.translation_matrix(at)))
_C={}
def sec(x):
    x=round(float(np.clip(x,-2.29,2.29)),3)
    if x not in _C:_C[x]=resample(section(x))
    return _C[x]
def ys(x,z):   # outer side surface
    c=sec(x)[3*NS:8*NS+1];zz=np.maximum.accumulate(c[:,1]);return float(np.interp(z,zz,c[:,0]))
def zt(x,y):   # upper surface
    c=sec(x)[5*NS:][::-1];yy=np.maximum.accumulate(c[:,0]);return float(np.interp(abs(y),yy,c[:,1]))
def dense(P,n=14):
    P=list(P)+[P[0]];return [tuple(np.array(a)+(np.array(b)-a)*t) for a,b in zip(P[:-1],P[1:]) for t in np.arange(n)/n]
def patch(n,m,quad,fn,nu=24,nv=10):
    q=np.array(quad,float)
    g=[[fn(*((q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v)) for v in np.linspace(0,1,nv)] for u in np.linspace(0,1,nu)]
    for i in range(nu-1):
        for j in range(nv-1):
            add(n,m,[g[i][j],g[i+1][j],g[i+1][j+1]]);add(n,m,[g[i][j],g[i+1][j+1],g[i][j+1]])
for s in(1,-1):
    S_='L' if s>0 else 'R'
    top=lambda o:(lambda x,y:(x,s*y,zt(x,y)+o))
    side=lambda o:(lambda x,z:(x,s*(ys(x,z)+o),z))
    line=lambda n,m,P,fn,r,k=20:tube(n,m,[fn(*(np.array(a)+(np.array(b)-a)*t)) for a,b in zip(P[:-1],P[1:]) for t in np.linspace(0,1,k)],r)
    # headlight housing and L signature
    H=[(2.21,.30),(2.06,.66),(1.52,.86),(1.86,.55)]
    patch('Front_Bumper','glass',H,top(.012))
    line('Front_Bumper','white',[(1.55,.84),(2.02,.66),(2.19,.33)],top(.026),.015)
    line('Front_Bumper','cyan',[(2.17,.28),(1.93,.47)],top(.026),.010)
    # nose intake, hood vent and creases
    patch('Front_Bumper','carbon',[(2.27,.22),(2.25,.50),(2.10,.62),(2.17,.30)],top(.010),10,6)
    line('Hood','carbon',[(2.02,.13),(1.55,.30),(1.02,.46)],top(.004),.007)
    patch('Hood','carbon',[(1.72,.20),(1.30,.33),(1.14,.36),(1.45,.20)],top(.008),12,5)
    # side intake, C-line, skirt
    patch('Rear_Fender_'+S_,'carbon',[(-.50,.27),(-.97,.27),(-.95,.64),(-.73,.62)],side(.008))
    for k in range(4): line('Rear_Fender_'+S_,'silver',[(-.60-.04*k,.33+.07*k),(-.93,.31+.07*k)],side(.018),.005,8)
    zz=np.linspace(.23,.86,50);cx=lambda z:-.50+.62*((z-.60)/.42)**2
    for a,b in zip(zz[:-1],zz[1:]):
        wa,wb=(.05+.07*np.clip((z-.3)/.5,0,1) for z in(a,b))
        n=('Door_' if cx(a)>-.5 else 'Rear_Fender_')+S_
        patch(n,'silver',[(cx(a)-wa,a),(cx(a)+wa,a),(cx(b)+wb,b),(cx(b)-wb,b)],side(.022),5,2)
    line('Side_Skirt_'+S_,'cyan',[(.88,.25),(-.30,.25),(-.55,.33),(-.90,.34)],side(.030),.012)
    line('Side_Skirt_'+S_,'carbon',[(.94,.17),(-.94,.17)],side(.04),.035)
    # door shut lines and handle
    line('Door_'+S_,'seam',[(.82,.30),(.86,.55),(.74,.72),(-.30,.74),(-.44,.50),(-.34,.30),(.82,.30)],side(.006),.006)
    line('Door_'+S_,'silver',[(-.08,.66),(-.24,.665)],side(.014),.011,6)
    # fender vents
    for k in range(3): line('Front_Corner_'+S_,'carbon',[(.98-.0*k,.50+.07*k),(.86,.53+.07*k)],side(.012),.012,6)
    # mirrors
    tube('Door_'+S_,'carbon',[(.66,s*.80,.77),(.60,s*1.02,.86)],.016)
    for m,sc_,off in(('blue',(.11,.13,.048),0),('carbon',(.09,.12,.035),-.022)):
        g=trimesh.creation.icosphere(3);g.apply_scale(sc_);g.apply_translation((.60+off*2,s*1.08,.875+off));mesh('Door_'+S_,m,g)
    # front splitter with light edge
    edge=[(2.33-.0,s*y,.155) for y in np.linspace(0,.55,12)]+[(2.22,s*.72,.155),(2.02,s*.90,.155)]
    tube('Front_Bumper','carbon',edge,.028);tube('Front_Bumper','cyan',[(x+.022,y,z+.020) for x,y,z in edge[4:]],.009)
# front mouth
for y in np.linspace(-.42,.42,13): tube('Front_Bumper','seam',[(2.296,y,.22),(2.296,y+.05,.33)],.004)
# hood badge (N)
tube('Hood','white',[(x,y,zt(x,y)+.014) for x,y in((2.05,.07),(2.13,.045),(2.06,-.045),(2.14,-.07))],.008)
# rear fascia
rx=-2.305
for s in(1,-1):
    tube('Rear_Fascia','red',[(rx,s*y,z) for y,z in((0,.725),(.62,.725),(.76,.75),(.86,.80))],.020)
    tube('Rear_Fascia','red',[(rx,s*.86,.80),(rx,s*.80,.58),(rx,s*.60,.45)],.009)
    box('Rear_Fascia','silver',(.04,.13,.085),(-2.31,s*.085,.40));box('Rear_Fascia','seam',(.045,.095,.055),(-2.315,s*.085,.40))
    tube('Rear_Diffuser','cyan',[(-2.31,s*.28,.34),(-2.31,s*.55,.34),(-2.31,s*.55,.22)],.011)
    tube('Rear_Diffuser','silver',[(-2.29,s*.90,.46),(-2.31,s*.74,.25),(-2.31,s*.55,.17)],.016)
for row,z in enumerate(np.arange(.46,.64,.045)):
    for y in np.arange(-.72,.73,.078)+(row%2)*.039:
        a=np.arange(7)*np.pi/3
        if abs(y)>.34 or z<.53: tube('Rear_Fascia','mesh',[(-2.296,y+.026*np.sin(t),z+.026*np.cos(t)) for t in a],.0035)
F={'N':[[(0,0),(0,1),(1,0),(1,1)]],'E':[[(1,1),(0,1),(0,0),(1,0)],[(0,.5),(.8,.5)]],'X':[[(0,0),(1,1)],[(0,1),(1,0)]],
 'U':[[(0,1),(0,0),(1,0),(1,1)]],'S':[[(1,1),(0,1),(0,.5),(1,.5),(1,0),(0,0)]],'-':[[(.1,.5),(.9,.5)]],'0':[[(0,0),(0,1),(1,1),(1,0),(0,0)]],'1':[[(.2,.75),(.55,1),(.55,0)]]}
box('Rear_Fascia','carbon',(.02,.66,.10),(-2.296,0,.625))
for i,ch in enumerate('NEXUS-01'):
    for st in F[ch]: tube('Rear_Fascia','white',[(-2.312,.29-i*.08-u*.05,.595+v*.06) for u,v in st],.006)
for y in(-.58,-.34,.34,.58): box('Rear_Diffuser','carbon',(.34,.024,.15),(-2.17,y,.22))
box('Rear_Diffuser','carbon',(.22,1.5,.03),(-2.20,0,.30))
# engine deck louvres and roof rails
for x in np.arange(-1.95,-1.35,.11): tube('Engine_Deck','carbon',[(x,y,zt(x,y)+.008) for y in np.linspace(-.30,.30,16)],.014)
for s in(1,-1):
    tube('Roof_Panel','silver',[(x,s*y,zt(x,y)+.012) for x in np.linspace(-1.75,.25,60) for y in[np.interp(x,[-1.75,-1.2,-.3,.25],[.34,.43,.47,.44])]],.022)
tube('Roof_Panel','seam',[(.93,y,zt(.93,y)+.006) for y in np.linspace(-.52,.52,30)],.008)
for nm,(xw,yw) in WHEELS.items():
    s=np.sign(yw)
    def put(g,mat,off=0):
        g.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]));g.apply_translation((xw,yw+s*off,ZW));mesh('Wheel_'+nm,mat,g)
    put(trimesh.creation.revolve(np.array([(.268,-.14),(.33,-.145),(RW,-.10),(RW,.10),(.33,.145),(.268,.14),(.268,-.14)]),sections=72),'tyre')
    put(trimesh.creation.annulus(.250,.275,.05,sections=72),'silver',.12)
    put(trimesh.creation.annulus(.09,.19,.015,sections=48),'disc',.04)
    put(trimesh.creation.cylinder(.255,.01,sections=48),'seam',.0)
    put(trimesh.creation.cylinder(.062,.05,sections=32),'carbon',.12)
    put(trimesh.creation.cylinder(.028,.06,sections=16),'gold',.125)
    box('Wheel_'+nm,'red',(.07,.04,.15),(xw-.15,yw+s*.065,ZW))
    pt=lambda a,r,o:(xw+np.cos(a)*r,yw+s*o,ZW+np.sin(a)*r)
    for a in np.arange(5)*2*np.pi/5+.3:
        for d in(-1,1):
            tube('Wheel_'+nm,'silver',[pt(a+d*.08,.055,.135),pt(a+d*.14,.15,.125),pt(a+d*.27,.258,.135)],.015)
