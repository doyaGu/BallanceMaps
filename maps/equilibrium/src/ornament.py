"""Brass index marks, wheel trains and suspended architecture in world units."""
from math import cos,sin,radians,pi,atan2,degrees
from ballance.kit.sculpt import SculptMesh as Mesh


def segment(m,mat,x,z,dx,dz,half,y=.032,thickness=.023):
    m.box(mat,(x+dx/2,y,z+dz/2),((dx*dx+dz*dz)**.5/2,thickness,half),-degrees(atan2(dz,dx)))


def rose(m,x,z,y,r,count=24):
    """Concentric brass bezel. All four cardinal marks share a radius and pitch."""
    assert count%4==0
    n=max(64,4*count)
    # Leave a band of stone between materials. Even the smallest ring needs
    # enough width to survive minification in the original 640x480 view.
    for a,b,mat in ((.945,1,'Brass'),(.856,.914,'Iron'),(.34,.404,'Aged')):
        m.ring_prism(mat,y+.008,y+.055,r*a,r*b,n,center=(x,z))
    if r>=6:
        m.ring_prism('Gold',y+.008,y+.055,.612*r,.635*r,n,center=(x,z))
    for i in range(count):
        a=i*2*pi/count
        large=i%(count//4)==0
        base=.675 if large else .756
        rad=r*(base+.856)*.5
        # Orient bars along their own radii. Do not print on top of the rim.
        m.box('Brass' if large else 'Iron',(x+cos(a)*rad,y+.0315,z+sin(a)*rad),
              (r*(.856-base)*.5,.0235,r*(.037 if large else .015)),-degrees(a))


def arrow(m,mat,x,z,dx,dz,size=1,y=0):
    """One six-sided chevron, with a mitred joint instead of intersecting bars."""
    assert abs(dx)+abs(dz)==1
    pts=[(-1.5,-.91),(0,.32),(1.5,-.91),(1.5,-.27),(0,.96),(-1.5,-.27)]
    def point(i,h):
        u,v=pts[i]
        return (x+size*(v*dx+u*dz),y+h,z+size*(v*dz-u*dx))
    for h,sign in ((.008,-1),(.066,1)):
        for indices in [(0,1,4,5),(1,2,3,4)]:
            m.quad(mat,*(point(i,h) for i in indices),(0,sign,0))
    for i in range(6):
        j=(i+1)%6
        a,b=point(i,.008),point(j,.008)
        m.quad(mat,a,b,point(j,.066),point(i,.066),(a[2]-b[2],0,b[0]-a[0]))


def wheel(radius,teeth,wood=False):
    m=Mesh()
    r=radius
    rim='Floor_Wood' if wood else 'Aged'
    m.ring_prism(rim,-.56,.56,r*.804,r,teeth*2)
    m.ring_prism('Gold',.56,.68,r*.9,r*.93,teeth*2)
    m.ring_prism('Brass',-.86,.86,r*.11,r*.23,teeth)
    m.cylinder('Iron',(0,-1.22,0),(0,.97,0),r*.136,sides=16)
    m.cylinder('Gold',(0,.94,0),(0,1.26,0),r*.081,sides=8)
    for i in range(teeth):
        a=i*2*pi/teeth
        m.box('Iron',(1.037*r*cos(a),0,1.037*r*sin(a)),(.064*r,.44,.71*r/teeth),-degrees(a))
        if i%4==0:
            segment(m,rim,.18*r*cos(a),.18*r*sin(a),.65*r*cos(a),.65*r*sin(a),.044*r,0,.38)
            m.cylinder('Brass',(.85*r*cos(a),.53,.85*r*sin(a)),(.85*r*cos(a),.74,.85*r*sin(a)),.20)
    return m


def yoke(m,p,q,side=-1,width=4.8,depth=5,bays=8):
    x0,y0,z0=p
    x1,y1,z1=q
    ux=x1-x0;uz=z1-z0
    L=(ux*ux+uz*uz)**.5
    for k in (-1,1):
        def pos(t,y):
            return (x0+ux*t-k*width*uz/L,y0+(y1-y0)*t+y,z0+uz*t+k*width*ux/L)
        m.cylinder('Iron',pos(0,0),pos(1,0),.53)
        m.cylinder('Brass',pos(0,-depth),pos(1,-depth),.29)
        for i in range(bays):
            a=pos(i/bays,0);b=pos((i+.5)/bays,-depth);c=pos((i+1)/bays,0)
            m.cylinder('Aged',a,b,.23)
            m.cylinder('Aged',b,c,.23)
            if not i%2:m.cylinder('Gold',a,pos(i/bays,-depth),.14)


def etch(route,l,put):
    x,z=l.slot
    gx,h,_=l.span
    y=h-14.8
    # The south end of the chock is a mechanical scale. A row of brass studs
    # is visible from the socket even when the docked bridge is behind you.
    m=Mesh()
    rose(m,x,0,0,10.4,24)
    for zz in (14,21.5,29,36.5,44):
        arrow(m,'Aged',x,zz,0,1,1.17)
    for k in (-1,1):
        for off,c,w in [(4.86,'Iron',.17),(5.44,'Brass',.13)]:
            segment(m,c,x+k*off,18,0,36,w)
        for j in range(13):
            zz=18+j*3
            length=1.75 if j%3==0 else .84
            segment(m,'Brass',x+k*5.58,zz,k*length,0,.14)
        m.box('Iron',(x+k*3.55,3.64,31.5),(.73,.08,13.5))
        m.box('Iron',(x+k*3.55,3.64,49.5),(.73,.08,4.45))
        # A separate, slender tie spans the opening beyond the guide wall.
        for end in (45.35,53.65):
            m.cylinder('Aged',(x+k*3.55,0,end),(x+k*3.55,3.65,end),.53,sides=12)
        m.cylinder('Brass',(x+k*3.55,1.38,45.35),(x+k*3.55,1.38,53.65),.26)
        for zz in (19,27.5,36,44.5,53):
            m.box('Brass',(x+k*3.55,3.75,zz),(.83,.12,.5))
            m.box('Gold',(x+k*3.55,3.89,zz),(.37,.05,.28))
    for zz in range(18,55 if len(route['sectors'])>=8 else 64,8):
        arrow(m,'Aged',x+14,zz,0,1,1.18)
    # Crown and plinth of the sliding pin. The rod bridges the socket and
    # the sleeve in both poses, with a nose still visible when retracted.
    m.box('Iron',(x,.48,64),(3.2,.48,4.05))
    for zz in (61.4,66.6):
        m.box('Aged',(x,1.38,zz),(2.08,.76,.92))
        m.cylinder('Iron',(x,2,zz-1),(x,2,zz+1),2.12,sides=24)
        m.ring_prism('Brass',.018,.066,.35,.7,16,center=(x+4.4,zz))
        m.ring_prism('Brass',.018,.066,.35,.7,16,center=(x-4.4,zz))
    m.cylinder('Brass',(x,2,60.28),(x,2,67.72),1.87,sides=24)
    # Fixed collar in the receiver wall. The gold piston slides into it.
    m.cylinder('Iron',(x,2,54.2),(x,2,56.12),1.93,sides=24)
    m.cylinder('Brass',(x,2,56),(x,2,56.36),1.76,sides=24)
    for zz in (60.45,62.5,65.5,67.55):
        m.cylinder('Gold',(x,2,zz-.19),(x,2,zz+.19),2.18,sides=24)
    # Two flywheels are underneath the casing, and visible through its rim.
    for zz in (-17,68):
        segment(m,'Iron',gx-15,zz,74,0,.16)
        segment(m,'Brass',gx-15,zz-.48,74,0,.115)
    for xx in (gx-15,gx+59):
        segment(m,'Iron',xx,-17,0,85,.2)
        segment(m,'Brass',xx+.56,-17,0,85,.12)
    put('Graduations',m,[0,y,0])
    for i,(xx,zz,r) in enumerate([(gx-21,25,15),(gx+63,41,21),(-104,114,15),(-72,109,13)]):
        name='Underwheel'+str(i)
        put(name,wheel(r,28 if i!=1 else 36,i==1),[xx,y-(7 if i<2 else 10),zz])
        route['scripts'].append(dict(id=name+'Drift',kind='rotate',target=name,
                                     axis=[0,1,0],angle_deg=(-360 if i%2 else 360),period_ms=3000*r))
    m=Mesh()
    for xx,zz,yy,r in [(l.service[0],0,l.service[1],8.6),(l.pivot[0],0,h,8.6),
            (l.remote[0],-110,l.remote[1],6.7),(42.19,-110,13.3,8.25),(-67.81,-40,13.3,8.25)]:
        rose(m,xx,zz,yy,r,24)
    put('IndexRings',m,[0,0,0])
    m=Mesh()
    # The counterbeam under the entire street is interrupted under the catch basin.
    yoke(m,(-224,-3,0),(-32,-3,0),width=3.5,bays=19)
    yoke(m,(59,-3,0),(105,-3,0),width=3.5,bays=5)
    yoke(m,(51,10,-110),(-48,2,-110),width=3.6,bays=10)
    yoke(m,(-222,2,-110),(-126,2,-110),width=3.4,bays=9)
    yoke(m,(14,-19,72.5),(14,-19,-22.5),width=41.5,bays=10)
    # Keep the short slide bearings outside the sightline to the
    # landing. The travelling runner withdraws with the leaf.
    for ax in (gx+1.25,gx+43.75):
        m.box('Iron',(ax,h-2.44,-22),(1.13,.32,6))
        m.box('Brass',(ax,h-2.15,-22),(.58,.095,5.85))
        for zz in (-27.4,-16.6):
            m.box('Aged',(ax,h-2.55,zz),(1.54,.55,.58))
            m.cylinder('Iron',(ax,h-2.82,zz),(ax,h-8.5,zz),.75,sides=12)
            m.cylinder('Brass',(ax,h-8.2,zz),(ax,h-9.36,zz),1.07,sides=12)
            m.cylinder('Iron',(ax,h-8.68,zz),(ax,y-4,-22),.62)
        m.cylinder('Aged',(ax,h-8.65,-16.6),(ax,h-8.65,-27.4),.51)
        m.cylinder('Iron',(ax,y-4,-22),(-27.5 if ax<gx+10 else 55.5,y-4,-22),.67)
    # The lift has twin telescoping rams with the fixed barrels under the
    # player. Only the separate visual cage moves with the physical slab.
    for zbase in (-20,-90):
        a=l.service[0]
        seat=l.service[1]+(l.remote[1]-l.service[1])*(-12.5-zbase)/85
        m.cylinder('Iron',(a,seat-35,zbase),(a,seat-73,zbase),2.85,1.82,12)
        for depth in (36,40,61,70):
            m.cylinder('Brass',(a,seat-depth,zbase),(a,seat-depth-1,zbase),
                       3.21 if depth<45 else 2.39,sides=16)
        m.cylinder('Aged',(a,seat-52,zbase),(a,seat-35,0 if zbase==-20 else -110),1.27)
    for ax,az,cy,tx,tz in [(gx-21,25,y-7,-27.5,25),(gx+63,41,y-7,55.5,41),
                             (-104,114,y-10,-49,103),(-72,109,y-10,-49,103)]:
        m.cylinder('Iron',(ax,cy-.87,az),(ax,cy-5.7,az),1.6,sides=16)
        m.cylinder('Brass',(ax,cy-4.8,az),(ax,cy-6,az),2.04,sides=16)
        m.cylinder('Aged',(ax,cy-5,az),(tx,-21 if az<72 else -34,tz),1.13,sides=12)
    for xx,zz,yy,r in [(-37.71,0,-2,3),(-112.61,0,-5,4),(-200.11,-110,0,4),
                        (42.19,-110,9,4),(-67.81,-40,9,4),(-200.11,0,-5,3.4),(15,26,-21,7)]:
        m.cylinder('Iron',(xx,yy,zz),(xx,yy-60,zz),r,.52,12)
        for down,mul in [(0,1.3),(2.4,1.12),(11,.93),(12,.93),(36,.65),(54,.39)]:
            m.cylinder('Brass',(xx,yy-down,zz),(xx,yy-down-.62,zz),r*mul,sides=12)
        for k in (-1,1):
            m.cylinder('Aged',(xx,yy-19,zz),(xx+r*2.3*k,yy-.95,zz),.48)
    put('LoadPath',m,[0,0,0])
    # Inverted striking tower just under the arc. Its face is horizontal so
    # the normal gameplay camera reads the clock between the rails.
    a,b=-49,103
    m=Mesh()
    m.cylinder('Iron',(0,-4,0),(0,-.5,0),16.7,17.5,48)
    m.cylinder('Shell',(0,-.5,0),(0,0,0),17,17,48)
    rose(m,0,0,.01,15,48)
    for j in range(12):
        t=pi*j/6
        segment(m,'Coal',12*cos(t),12*sin(t),-1.6*cos(t),-1.6*sin(t),.36,.069,.035)
    for j in range(8):
        t=j*pi/4
        xx,zz=cos(t),sin(t)
        m.cylinder('Brass',(18*xx,-1,18*zz),(12*xx,-27,12*zz),.46)
        m.cylinder('Aged',(12*xx,-27,12*zz),(6*xx,-46,6*zz),.62)
    for dep,r in ((6,15),(9,14),(14,14),(18,14),(25,12),(27,13),(33,10),(43,7)):
        m.cylinder('Aged' if dep%2 else 'Brass',(0,-dep,0),(0,-dep-1,0),r,r-.55,16)
    m.cylinder('Floor_Wood',(0,-6,0),(0,-32,0),12,8,16)
    m.cylinder('Iron',(0,-32,0),(0,-65,0),11,.5,16)
    m.cylinder('Gold',(0,-65,0),(0,-70,0),.7,.1)
    put('BellTower',m,[a,-25,b])
    for i,(length,period) in enumerate([(11.8,60000),(8,720000)]):
        hand=Mesh()
        hand.cylinder('Brass',(0,-.06,0),(0,.17,0),1.15)
        hand.box('Oxide' if not i else 'Coal',(0,0,-length*.4),(.3+i*.19,.145,length*.6))
        key='Dial'+str(i)
        put(key,hand,[a,-24.55+i*.48,b])
        route['scripts'].append(dict(id=key+'Time',kind='rotate',target=key,axis=[0,1,0],
                                     angle_deg=-360,period_ms=period))
    # Crossbeams tying the high rails to the main weight train. The flared
    # anchors and suspended weights stay outside the lines of the stock view.
    for i,(x1,z1,t0,r) in enumerate([(-263,-57,12,7),(-262,43,24,7),(130,-55,4,6),
                                      (203,53,-1,5),(-130,-60,1,5)]):
        m=Mesh()
        m.cylinder('Iron',(0,-2,0),(0,-46,0),r*.29,sides=12)
        for j in (-1,1):
            m.cylinder('Iron',(0,-9,0),(j*9,-2,0),.6)
            m.cylinder('Brass',(j*9,-2,0),(j*9,-62,0),.24)
            for k in range(4):
                m.cylinder('Iron',(j*9,-62-k*3,0),(j*9,-64.9-k*3,0),r*.69,sides=12)
                m.cylinder('Brass',(j*9,-61.94-k*3,0),(j*9,-62.43-k*3,0),r*.74,sides=12)
            m.cylinder('Iron',(j*9,-61.4,0),(j*9,-61.95,0),r*.32,r*.61,12)
            m.cylinder('Aged',(j*9,-73.8,0),(j*9,-75.5,0),r*.64,r*.28,12)
        m.cylinder('Floor_Wood',(-10,-2,0),(10,-2,0),.8)
        m.cylinder('Aged',(0,-44,0),(0,-74,0),r*.56,.25,sides=12)
        for dep in (6,9,13,28,42,45):
            m.cylinder('Brass',(0,-dep,0),(0,-dep-.76,0),.48*r,sides=12)
        put('Mass'+str(i),m,[x1,t0,z1])
