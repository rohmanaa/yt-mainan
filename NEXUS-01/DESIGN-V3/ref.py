# details traced from the zoomed reference (side px -> metres)
def px(p): return ((800-p[0])/336,(408-p[1])/280)
def along(P,t):
    P=np.array(P,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];l/=l[-1]
    return np.array([np.interp(t,l,P[:,0]),np.interp(t,l,P[:,1])])
def strip(n,m,A,B,fn,nu=60,nv=10):
    g=[[fn(*(along(A,u)*(1-v)+along(B,u)*v)) for v in np.linspace(0,1,nv)] for u in np.linspace(0,1,nu)]
    for i in range(nu-1):
        for j in range(nv-1):
            add(n,m,[g[i][j],g[i+1][j],g[i+1][j+1]]);add(n,m,[g[i][j],g[i+1][j+1],g[i][j+1]])
def path(n,m,P,fn,r): tube(n,m,[fn(*along(P,t)) for t in np.linspace(0,1,70)],r)
def xf(y,z):
    for x in np.arange(2.29,1.5,-.01):
        if ys(x,z)>=abs(y) and zt(x,y)>=z: return x
    return 1.5
for s in(1,-1):
    N='Door_'+('L' if s>0 else 'R');R='Rear_Fender_'+N[-1]
    side=lambda o:(lambda x,z:(lambda h:(x,s*(ys(x,h)+o),h))(min(z,float(sec(x)[-1][1])-.035)))
    A=[px(p) for p in((450,165),(560,118),(690,85),(830,72),(950,88),(1040,118),(1112,155),(1060,195),(980,265),(900,322),(860,330))]
    B=[px(p) for p in((480,167),(580,128),(700,100),(820,95),(930,110),(1005,145),(995,185),(930,243),(820,290),(690,318),(600,330))]
    strip(N,'silver',A,B,side(.022),90,8);path(N,'silver',A,side(.026),.010);path(N,'carbon',B,side(.026),.007)
    W1=[px(p) for p in((540,163),(640,115),(750,97),(880,100),(990,142))];W0=[px(p) for p in((542,170),(650,170),(760,168),(890,162),(988,148))]
    strip(N,'glass',W1,W0,side(.015),50,10);path(N,'carbon',W1+W0[::-1]+W1[:1],side(.025),.009)
    strip(R,'seam',[px((945,305)),px((1030,245)),px((1112,240))],[px((945,308)),px((1045,325)),px((1110,345))],side(.012),24,12)
    path(R,'silver',[px(p) for p in((1095,250),(1025,305),(1105,345))],side(.028),.012)
    for P in(((470,368),(560,340)),((680,338),(970,326),(1042,362))): path('Side_Skirt_'+N[-1],'cyan',[px(p) for p in P],side(.035),.012)
    # front bumper: (y,z) on the nose surface
    f=lambda o:(lambda y,z:(xf(y,z)+o,s*y,z))
    strip('Front_Bumper','seam',[(.40,.40),(.82,.45)],[(.56,.19),(.80,.20)],f(.012),24,14)
    for z in(.24,.28,.32,.36): path('Front_Bumper','mesh',[(.54-(z-.19)*.7,z),(.80,z+.01)],f(.022),.004)
    path('Front_Bumper','silver',[(.74,.45),(.84,.44),(.82,.19),(.66,.17)],f(.028),.016)
    path('Front_Bumper','white',[(.30,.47),(.55,.50),(.82,.55)],f(.030),.011)
    path('Front_Bumper','cyan',[(.90,.17),(.66,.15),(.38,.25),(0,.25)],f(.050),.011)
    path('Front_Bumper','carbon',[(.92,.14),(.66,.12),(.38,.19),(0,.19)],f(.045),.030)
    strip('Front_Bumper','seam',[(0,.23),(.34,.23)],[(0,.15),(.28,.15)],f(.014),16,6)
    for y in(.16,.34):
        c=lambda x,w:(x,s*(y+w),zt(x,y+w)+.008)
        path('Hood','silver',[(1.05,y+.08),(1.75,y)],lambda x,yy:(x,s*yy,zt(x,yy)+.012),.006) if y<.2 else None
