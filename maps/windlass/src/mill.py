"""The windlass machinery, in the stock planks, enamel, iron and lamp glass."""
from pathlib import Path
from math import pi, tau, cos, sin
from ballance.kit.sculpt import SculptMesh
WOOD='Floor_Wood'
DARK='Floor_Stopper_Wood'
IRON='Rail'
RIM='Misc_Schelle'
SLATE='Colums_blue'
LAMP='Laterne_Glas'
BRASS='Laterne_Metal'
STRIPE='Stick_Stripes'

def wheel(r,n=12,through=False):
    m=SculptMesh(.16)
    def p(deg,rad,z):
        return (rad*cos(deg),rad*sin(deg),z)
    def bar(mat,a,b,w,h,depth,z):
        q=lambda t,u,v:p(t,u,v+z)
        pts=[q(t,u,v) for t in [a,b] for u in [w,h] for v in [-depth/2,depth/2]]
        for ids in [(0,2,3,1),(4,5,7,6),(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3)]:
            corners=[pts[k] for k in ids]
            face=tuple(sum(c[j] for c in corners)*.25-sum(c[j] for c in pts)*.125 for j in range(3))
            m.quad(mat,*corners,face,[(0,0),(1,0),(1,1),(0,1)])
    def shaft(mat,rad,dz,z=0,sides=16):
        m.cylinder(mat,(0,0,z-dz),(0,0,z+dz),rad,rad,sides)
    if not through:
        shaft(IRON,r*.19,4)
        shaft(WOOD,r*.15,4.5)
        shaft(SLATE,r*.095,5)
        shaft(RIM,r*.055,6)
        for j in range(n):
            a=tau*j/n
            bar(WOOD,a-.054,a+.054,r*.15,r*.91,3.5,0)
            for k in [-1,1]:
                m.cylinder(IRON,p(a,r*.12,3*k),p(a+.25*k,r*.85,2*k),.34,.43,6)
                m.cylinder(RIM,p(a,r*.16,3.1*k),p(a,r*.16,4.4*k),.7,.6,7)
            for j in range(2):
                bar(IRON,a+j*.5*tau/n,a+(j+1)*.5*tau/n,r*.52,r*.55,2.1,0)
    for i in range(3*n):
        a=tau*i/(3*n)
        b=a+tau/(3*n)
        bar(DARK,a,b,r*.865,r*.983,5,0)
        for k in [-1,1]:
            bar(WOOD,a+.002,b-.002,r*.877,r*.97,.48,k*2.6)
            for t in (.855,.972):
                bar(IRON,a,b,t*r,t*r+.62,1.2,k*2.45)
            m.cylinder(BRASS,p(a,r*.915,k*2.6),p(a,r*.915,k*3.24),.55,.42,6)
        if i%3==0:
            bar(IRON,a-.036,a+.036,r*.98,r*1.065,6.8,0)
            bar(STRIPE if i%2==0 else WOOD,a-.023,a+.023,r*1.005,r*1.055,7.25,0)
            for k in [-1,1]:
                m.cylinder(BRASS,p(a,r*1.03,3.5*k),p(a,r*1.03,4*k),1,1,8)
                m.cylinder(LAMP,p(a,r*1.03,4*k),p(a,r*1.03,4.35*k),.74,.55,8)
    return m

def axle(r):
    m=SculptMesh(.14)
    m.cylinder(IRON,(0,0,-10),(0,0,10),2.1,2.1,14)
    for s in [-1,1]:
        z=s*8
        m.box(SLATE,(0,-1,z),(3.6,4.7,1.3))
        m.box(WOOD,(0,4,z),(5,.65,2.1))
        m.cylinder('TowerRoof',(0,4.5,z),(0,8.2,z),6,.6,8)
        m.cylinder(BRASS,(0,7,z),(0,11,z),.6,.3,7)
        for d in [-1,1]:
            x=d*.42*r
            m.cylinder(DARK,(0,-3,z),(x,-1.58*r,z),1.5,2.1,7)
            m.cylinder(WOOD,(0,-3,z+s),(x,-1.58*r,z+s),1.05,1.5,7)
            m.cylinder(IRON,(0,-.7*r,z),(x,-1.58*r,z),.66,.8,6)
            m.cylinder(SLATE,(x,-1.58*r,z),(x,-240,z),1.7,1.7,8)
            m.box(STRIPE,(x,-1.58*r,z),(2.2,3.3,2.2))
        for t in [.6,1.12,1.52]:
            m.box(WOOD,(0,-t*r,z),(.29*t*r,1.2,1.4))
        m.cylinder(IRON,(0,-.67*r,z),(0,-1.62*r,z),1,1,8)
    return m

def decorate(route):
    root=Path(__file__).parent
    route.update(prop_defs={},props=[],scripts=[],script_dispatcher='Windlass')
    def place(k,m,pos,turn=0,speed=0,floor=False,trim=False):
        m.write(root/(k+'.obj'))
        route['prop_defs'][k]={'obj':k+'.obj'}
        route['props'].append(dict(name=k,position=pos,turn=turn,collision='none',shadow=floor,clearance='allow' if floor or trim else 'check',**{'def':k}))
        if speed:
            route['scripts'].append(dict(kind='rotate',target=k,id=k+'Cycle',
                axis=[1,0,0] if turn else [0,0,1],period_ms=abs(speed),angle_deg=360 if speed>0 else -360))
    from course import Layout
    from mechanics import barrier_tiles, tile
    _,(x,z),d,h=Layout(route).store
    assert d==(1,0)
    blocks=set(barrier_tiles())
    edge=SculptMesh()
    for s,r in sorted(blocks):
        # Cast strips connect only between neighbours, with a bolted
        # coupling wherever the run ends, branches or turns.
        ways=[(a,b) for a,b in ((5,0),(-5,0),(0,5),(0,-5)) if (s+a,r+b) in blocks]
        for a,b in ways:
            if a+b>0:
                edge.box(DARK,(s+a/2,3.695,-r-b/2),(2.5 if a else .46,.054,2.5 if b else .46))
        if len(ways)!=2 or any(sum(v) for v in zip(*ways)):
            edge.cylinder(IRON,(s,3.75,-r),(s,3.96,-r),1.1,.95,8)
            edge.cylinder(BRASS,(s,3.96,-r),(s,4.08,-r),.58,.55,6)
    place('Couplings',edge,[x,h,z],trim=True)
    trail=SculptMesh()
    for cell in ((1,3),(1,5),(2,6),(0,6)):
        s,r=tile(*cell)
        trail.ring_prism(BRASS,0,.052,1.86,2.2,12,center=(s,-r))
        trail.ring_prism(DARK,0,.048,1.42,1.83,12,center=(s,-r))
        trail.box(LAMP,(s,.03,-r),(.73,.03,.73),45)
    for s,r in ((55,22),(55,26),(55,30)):
        for sign in (-1,1):
            trail.box(STRIPE,(s+sign*.92,.034,-r),(1.29,.034,.34),-sign*40)
    place('VaultTrail',trail,[x,h,z],floor=True)
    for i,(x,y,z,r,period) in enumerate([(161,37,108,38,34100),(378,7,72,59,-48000),(-55,9,174,37,28100)]):
        pos=[x,y,z]
        place('Winch'+str(i),wheel(r),pos,speed=period)
        place('Axle'+str(i),axle(r),pos)
    for i,x in enumerate([182,137]):
        place('Rim'+str(i),wheel(56,10,True),[x,-74,-33.44],turn=90,speed=(-1)**i*36700)
