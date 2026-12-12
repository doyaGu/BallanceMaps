"""Finish the secondary lane of the original twin flap. Keep its entire swept volume clear."""
from ballance.kit.sculpt import SculptMesh as Mesh


def cradle(layout,put):
    _,_,(x,y,z),_=next(m for m in layout.modules if m[0]=='P_Modul_19')
    # Local X follows the axle's second leaf from its hinge to the V exit.
    # The kit supplies the flat end, flap, and 5.02 unit transition at -8.34.
    centre=[x,y,z-10]
    lane=Mesh()
    a,b=-8.34,-16.12
    def v(i,j,below=0):
        return (a if i==0 else b,(-.7 if j==0 else 0)-below,j*2.5)
    for k in (-1,1):
        for depth,out in [(0,1),(5,-1)]:
            corners=(v(0,0,depth),v(0,k,depth),v(1,k,depth),v(1,0,depth))
            uv=tuple((.5+zlocal/5,(xlocal-a)/5) for xlocal,_,zlocal in corners)
            lane.quad('Floor_Top_Profile' if not depth else 'Floor_Side',
                      *corners,(0,out,0),uvs=uv)
        lane.quad('Floor_Side',v(0,k),v(1,k),v(1,k,5),v(0,k,5),(0,0,k))
        for end,sign in [(0,1),(1,-1)]:
            lane.quad('Floor_Side',v(end,0),v(end,k),v(end,k,5),v(end,0,5),(sign,0,0))
        # Two continuous lips. Above the axle but outside both wooden leaves.
        lane.box('Iron',(-4.31,1.66,2.82*k),(11.81,.49,.24))
    lane.box('Floor_Wood',(b+.24,1.3,0),(.45,2.02,2.63))
    lane.box('Floor_Wood',(7.15,1.5,0),(.37,1.55,2.55))
    put('FlapCradle',lane,centre,'floor')
    detail=Mesh()
    for k in (-1,1):
        for u in (-15.76,-9.45,-4.5,4.35,7.1):
            detail.box('Aged',(u,-.94,k*2.8),(.26,3.12,.32))
            detail.box('Brass',(u,1.68,k*2.8),(.35,.58,.36))
        detail.cylinder('Brass',(b,2.15,k*2.84),(7.53,2.15,k*2.84),.12,sides=10)
        detail.box('Iron',(-4.31,-4.72,k*2.51),(11.81,.3,.27))
        for u in (-15.85,-10.05,-4.25,1.55):
            detail.cylinder('Aged',(u,-4.7,k*2.51),(u+2.9,-7,k*2.51),.18)
            detail.cylinder('Aged',(u+2.9,-7,k*2.51),(u+5.8,-4.7,k*2.51),.18)
        detail.cylinder('Brass',(-15.85,-7,k*2.51),(7.35,-7,k*2.51),.23)
    # Bronze bearing caps on the frame flank the original rotating axle.
    for zz in (2.9,12.1):
        detail.cylinder('Brass',(-2.92,-.25,zz-.32),(-2.92,-.25,zz+.32),.55,sides=16)
        detail.cylinder('Iron',(-2.92,-.26,zz),(-2.92,-4.8,zz),.28,sides=10)
        detail.cylinder('Aged',(-2.92,-4.8,zz),(-12,-5,zz),.31)
    # The stock floor connects the upstream ends but leaves two suspended stubs downstream.
    detail.box('Iron',(-12,-5,7.5),(1.16,.58,10.24))
    detail.box('Brass',(-12,-5.6,7.5),(.82,.16,10.35))
    for zz in (0,15):
        detail.cylinder('Aged',(-12,-6,zz),(-12,-25,zz),1.37,.37,12)
        detail.cylinder('Brass',(-12,-6,zz),(-12,-8,zz),1.66,sides=12)
    put('FlapTruss',detail,centre)
