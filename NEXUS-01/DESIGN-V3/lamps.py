# layered headlamp: chrome surround + 3 projector lenses per side
for s in(1,-1):
    up=lambda x,y,o:(x,s*y,zt(x,y)+o)
    rim=dense([(2.21,.30),(2.06,.66),(1.52,.86),(1.86,.55)],24)
    tube('Front_Bumper','silver',[up(x,y,.018) for x,y in rim+rim[:1]],.008)
    for x,y in((2.08,.49),(1.95,.62),(1.80,.71)):
        for m,r,h,o in(('silver',.042,.022,.018),('seam',.033,.028,.022),('white',.017,.034,.026)):
            mesh('Front_Bumper',m,trimesh.creation.cylinder(r,h,sections=24,transform=trimesh.transformations.translation_matrix(up(x,y,o))))
