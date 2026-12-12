"""The fourth district. Two routes exchange a single load-bearing span."""
from math import sin,cos,pi
from course import register,flat_port
from tide import Mesh,slab,ribbon,follow,bend
from ornament import rose,arrow,wheel,yoke

H=-180.7
BEAM=[-410,H,40]

def halt(x,z,frames=24):
    return [x,z,-255,frames]

def dial():
    for i in range(81):
        a=pi*i/80
        yield (-634.92-140*sin(a),H+25*(1-i/80),70+140*cos(a)),(-sin(a),cos(a))

def longway():
    # Descend between the cable drums, cross below the start, and climb
    # beside the lock. Both ends meet the same landing elevation.
    return [bend(-330,50,330,H,H-34,-39),
            [(x,y,z) for z,y,x in bend(340,-300,175,H-34,H-34,51)],
            bend(185,330,-225,H-34,H+7,48),
            [(x,y,z) for z,y,x in bend(-235,175,-260,H+7,H+7,30)],
            bend(-270,-225,-120,H+7,H,12)]

def chord():
    # The narrow line comes back under the cable at a different elevation.
    def point(t):
        return (-310+225*(3*t*t-2*t**3)+26*sin(2*pi*t)**3,
                H-34+6*t-10*sin(pi*t)**2,330-430*t)
    return [point(i/64) for i in range(65)]

def inside():
    return [halt(-330,40)]+follow(longway()[0])+[halt(-330,340),halt(-310,340)]+follow(chord())+[
        halt(-85,-110),halt(-270,-110),halt(-300,-110),halt(-300,-55,160),halt(-300,-70)]

def around():
    path=[halt(-330,40)]
    for line,(x,z) in zip(longway(),[(-330,340),(185,340),(185,-235),(-270,-235),(-270,-110)]):
        path+=follow(line)+[halt(x,z)]
    return path+[halt(-300,-110),halt(-300,-55,160),halt(-300,-70)]

def loop():
    return [halt(-490,-170),halt(-330,-170),halt(-330,-380,50),halt(-640,-380),
            halt(-640,-170),halt(-490,-170),halt(-490,-70)]

def release():
    return [halt(-490,40),halt(-542,40,125),halt(-490,40)]

@register('vault')
def vault_layout(l,sec,part,piece,t):
    assert abs(t.p[0]+634.92)<.001 and abs(t.h-H-25)<.01 and t.p[1]==210
    flat_port(l.floors,t.p,t.d,5)
    exchange=piece['vault']=='exchange'
    if exchange:
        import loan
        loan.setup(l,sec)
    else:
        for x,z,h in [(-610,-70,H),(-460,-380,H+21),(-330,290,H-29),(185,340,H-34),(-95,-235,H+7)]:
            l.elements.append(('P_Extra_Life',sec,[x,h+2,z]))
    l.points.extend(follow([p for p,d in dial()][1:])+[halt(-490,-70)])
    l.vault_hub=len(l.points)-1
    walk=loan.path() if exchange else loop()+release()+around()
    l.points.extend(walk+[[-254.92,-70]])
    t.p=(-254.92,-70)
    t.h=H
    t.d=(1,0)
    t.floor='road'
    t.free_port=None
    t.slope=0
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)

def cast(route,put):
    spec=next(s for s in route['scripts'] if s['id']=='West')
    exchange=any(p.get('vault')=='exchange' for p in route['sectors'][3])
    if exchange:
        import loan
        spec['exchange']=True
    ground,trim,marks=Mesh(),Mesh(),Mesh()
    def part(name,m,p,solid=True):
        spec['origins'][name]=list(p)
        if solid:spec['decks'].append(name)
        put(name,m,p)
    def pad(x,z,h=H,r=6):
        slab(ground,x,h,z,20,20)
        if r:rose(marks,x,z,h,r,16)
    def ink(x,z,dx,dz,mat='Brass',h=H):
        arrow(marks,mat,x,z,dx,dz,1.28,h)
    def way(pts,width=12,mat='Brass'):
        line=list(pts)
        def edge(p,n,s):
            x,y,z=p
            return (x+s*n[0],y,z+s*n[1])
        ribbon(ground,[(edge(p,n,-width/2),edge(p,n,width/2)) for p,n in line])
        # Each pair of insets lies in a single ruled panel. This also
        # keeps the tips of the marks from floating above the camber.
        if len(line)>2 and line[0][1]==line[1][1]:
            for i in range(2,len(line)-1,5):
                (a,n),(b,_)=line[i:i+2]
                for k in (-1,1):
                    for fraction in (.32,.57):
                        def mark(t,offset):
                            p=tuple(u+t*(v-u) for u,v in zip(a,b))
                            return edge((p[0],p[1]+.05,p[2]),n,k*(width/2-offset))
                        ribbon(trim,[(mark(t,.52),mark(t,1.52)) for t in (fraction,fraction+.075)],mat,.07)
        for k in (-1,1):
            rail=[edge(p,n,k*(width/2-.23)) for p,n in line]
            trim.sweep(mat,rail,[(-.06,-.14),(.06,-.14),(.06,.14),(-.06,.14)],reference=(0,1,0))
            for x,y,z in rail[2::6]:
                trim.cylinder('Iron',(x,y-1,z),(x,y-14,z),.59,.28,10)
                trim.cylinder('Gold',(x,y-2,z),(x,y-2.7,z),.72,sides=10)
    def span(x,z,u,v,a=H,b=H,width=12,mat='Brass'):
        assert x==u or z==v
        n=(1,0) if x==u else (0,1)
        way([((x,a,z),n),((u,b,v),n)],width,mat)
    def eye(name,x,z,h=H):
        m=Mesh()
        m.ring_prism('Gold',-1.99,-1.94,1.8,2.6,48)
        part(name,m,[x,h+2,z],False)
    def deck(name,x,z,w,d,h=H):
        m=Mesh()
        slab(m,0,0,0,w,d,'Floor_Wood')
        part(name,m,[x,h,z])
    def latch(name,x,z,w,d,h=H):
        m=Mesh()
        m.box('Oxide',(0,0,0),(w/2,2.7,d/2))
        for s in (-1,1):
            m.box('Brass',(0,s*2,0),(w/2+.05,.18,d/2+.05))
        part(name,m,[x,h+2.7,z])
    if exchange:loan.clock_road(ground,trim)
    else:way(dial(),14)
    span(-634.92,-70,-500,-70)
    pad(-490,-70)
    ink(-490,-78,0,-1)
    ink(-490,-62,0,1,'Aged')
    ink(-482,-70,1,0,'Gold')
    if exchange:
        loan.north(ground,marks,part,pad,span,eye,deck,ink,latch)
    else:
        # Clockwise and anticlockwise approaches to the weigh-house chain.
        span(-490,-80,-490,-160)
        pad(-490,-170)
        pad(-330,-170)
        span(-480,-170,-450,-170)
        span(-370,-170,-340,-170)
        deck('LoanSpan',-410,-170,80,11)
        bands=Mesh()
        for i in (-23,0,23):
            for j in (-1,0,1):
                bands.box('Gold',(i+1.6*j,.035,0),(.36,.03,5.2))
        for k in (-1,1):
            bands.box('Aged',(0,-1,k*5.5),(39.9,1.09,.21))
            bands.cylinder('Brass',(-39,-2.4,k*5),(39,-2.4,k*5),.5,sides=10)
        part('LoanBands',bands,[-410,H,-170],False)
        pad(-330,-380,H+21,7)
        span(-330,-180,-330,-370,H,H+21)
        eye('LoanCrank',-330,-380,H+21)
        pad(-640,-380,H+21)
        span(-340,-380,-630,-380,H+21,H+21,10)
        pad(-640,-170)
        span(-640,-370,-640,-180,H+21,H)
        span(-630,-170,-500,-170)
        for x,z,u,v,h in [(-490,-170,1,0,H),(-330,-170,0,-1,H),(-330,-380,-1,0,H+21),
                           (-640,-380,0,1,H+21),(-640,-170,1,0,H)]:
            ink(x+8*u,z+8*v,u,v,'Brass',h)

    # The incoming footbridge is carried by the sliding prop. The same
    # stroke lifts the eastern gangway for a respawn after the withdrawal.
    deck('PropWalk',-490,-15,12,90)
    deck('ReturnWalk',-350,-15,10,90,H-28)
    pad(-490,40)
    span(-480,40,-450,40,mat='Aged')
    span(-370,40,-360,40,mat='Aged')
    pad(-350,40,r=0)
    pad(-330,40)
    latch('RopeLatch',-330,56,13,1.6)
    ink(-498,40,-1,0,'Aged')
    ink(-482,40,1,0,'Gold')
    ink(-330,48,0,1,'Aged')
    # A shallow valley catches a released drum. Before the borrowed span
    # docks, the red pawl stops the stroke well short of the release eye.
    rail=[(-500,0),(-512,-.55),(-518,-.55),(-550,1.45),(-558,1.45)]
    ribbon(ground,[((x,H+h,35),(x,H+h,45)) for x,h in rail],'Floor_Wood')
    for side in (-1,1):
        z=40+side*3.67
        ribbon(ground,[((x,H+h+3.5,z-.6),(x,H+h+3.5,z+.6)) for x,h in rail],'Floor_Side',3.75)
        for x in (-531,-545):
            trim.cylinder('Gold',(x,H+3.6,z),(x,H+5.3,z),.45,sides=12)
    ground.box('Iron',(-557,H+3.8,40),(.88,2.6,5))
    drum=Mesh()
    drum.cylinder('Aged',(0,0,-2.56),(0,0,2.56),2.2,sides=36)
    for k in (-1,1):
        # Recess the inside edge like the sliding weight in the west depot.
        inner=2.225 if route['sectors'][2][1].get('backstage')=='shuttle' else 2.25
        drum.cylinder('Brass',(0,0,k*2.14),(0,0,k*2.56),inner,2.25,sides=36)
        drum.cylinder('Gold',(0,0,k*2.56),(0,0,k*2.75),1.15,sides=12)
    part('PropDrum',drum,[-515,H+1.75,40])
    latch('Notch',-532,40,1.4,6,H+.34)
    eye('PropCatch',-546,40,H+1.55)
    if exchange:
        loan.lower(ground,trim,marks,part,pad,span,way,eye,ink,latch,put)
    else:
        # Two roads exchange elevations at the core without meeting.
        for i,(x,z,h) in enumerate([(-330,340,H-34),(185,340,H-34),(185,-235,H+7),
                                    (-270,-235,H+7),(-270,-110,H)]):
            pad(x,z,h)
            dx,dz=[(1,0),(0,-1),(-1,0),(0,1),(-1,0)][i]
            ink(x+8*dx,z+8*dz,dx,dz,'Aged',h)
        pad(-310,340,H-34,4)
        ink(-310,332,0,-1,'Gold',H-34)
        ink(-302,340,1,0,'Aged',H-34)
        way([(p,(1,0)) for p in chord()],7,'Gold')
        pad(-85,-110,H-28)
        ink(-93,-110,-1,0,'Gold',H-28)
        span(-95,-110,-260,-110,H-28,H,8,'Gold')
        for i,line in enumerate(longway()):
            n=(0,1) if i%2 else (1,0)
            way([(p,n) for p in line],(14,10,13,11,12)[i],'Aged')
    span(-280,-110,-290,-110)
    pad(-300,-110)
    ink(-300,-102,0,1,'Aged')
    span(-480,-70,-360,-70)
    pad(-350,-70,r=0)
    span(-340,-70,-310,-70)
    pad(-300,-70,r=0)
    span(-290,-70,-254.92,-70)
    span(-300,-100,-300,-80)
    latch('BoreWest',-316,-70,1.6,13)
    latch('BoreEast',-284,-70,1.6,13)
    # The lock is a transverse iron roller. Its own weight finishes the
    # descent into a closed collector once the ball gets it past the lip.
    ribbon(ground,[((-306,H+h,z),(-294,H+h,z)) for z,h in
                   [(-60,0),(-56,0),(-45,-6),(-28,-6)]],'Floor_Wood')
    for k in (-1,1):
        x=-300+k*4.24
        latch('GuideWest' if k<0 else 'GuideEast',x,-70,1.12,20)
        for z,d in [(-90,10),(-45,15)]:
            ground.box('Iron',(x,H+1.5 if z==-90 else H-1.6,z),(.56,2 if z==-90 else 5.3,d))
        trim.cylinder('Brass',(x,H+3.8,-60),(x,H+3.8,-29),.35,sides=12)
    ground.box('Iron',(-300,H-2,-29),(6,4,.7))
    # Round the ends of the key. Even at full yaw its convex hull has
    # room to rotate within the guides, so a glancing push cannot jam it.
    key=Mesh()
    profile=[(-3.13,0),(-3.13,1.0),(-2.89,1.55),(-2.43,2.06),(-1.85,2.25),
             (1.85,2.25),(2.43,2.06),(2.89,1.55),(3.13,1.0),(3.13,0)]
    def rim(i,j):
        x,r=profile[i]
        angle=(j%32)*pi/16
        return x,r*cos(angle),r*sin(angle)
    for i,metal in enumerate(('Iron','Gold','Brass','Iron','Oxide','Iron','Brass','Gold','Iron')):
        for j in range(32):
            a,b,c,d=rim(i,j),rim(i+1,j),rim(i+1,j+1),rim(i,j+1)
            if i<8:key.triangle(metal,a,b,c,a)
            if i>0:key.triangle(metal,a,c,d,d)
    part('AxleKey',key,[-300,H+2.3,-85])
    eye('KeyBin',-300,-44,H-6)
    put('VaultFloor',ground,[0,0,0],'floor')
    put('VaultInlay',marks,[0,0,0])
    put('VaultFittings',trim,[0,0,0])
    clockwork(put,part,exchange,any('origin' in p for p in route['sectors'][3]))

def clockwork(put,part,exchange=False,workshop=False):
    # The clock face lies inside the sweeping entry turn. All the hands,
    # teeth and spokes sit below the ball's line of sight.
    hub=Mesh()
    x,z=-634.92,70
    hub.ring_prism('Aged',H-9,H-7,104,122,144,center=(x,z))
    hub.ring_prism('Brass',H-7,H-6.5,118,121,144,center=(x,z))
    for i in range(60):
        a=pi*i/30
        hub.box('Gold' if i%5==0 else 'Iron',(x+111*cos(a),H-6.4,z+111*sin(a)),
                (6 if i%5==0 else 3,.62,1.6 if i%5==0 else .8),-6*i)
        if i%5==0:
            hub.cylinder('Brass',(x+10*cos(a),H-9,z+10*sin(a)),(x+114*cos(a),H-9,z+114*sin(a)),1.34,sides=10)
    for a,r in ((.68,101),(3.4,74)):
        hub.cylinder('Oxide',(x+3*cos(a),H-5,z+3*sin(a)),(x+r*cos(a),H-5,z+r*sin(a)),3,.62,12)
    # Both landings must stay in view through the entire second fall.
    # Keep the full clock assembly underneath the deepest landing.
    drop=84 if workshop else 0
    put('SunkenDial',hub,[0,-drop,0])
    put('ClockHeart',wheel(72,60,True),[x,H-13-drop,z])
    put('RackWheel',wheel(40,36),[-410,H-19,-70])
    put('LowerGear',wheel(42,40,True),[-330,H-26,-15])
    part('FreeWheel',wheel(32,32),[-300,H-14,-70],False)
    rig=Mesh()
    # Vertical tie rods beside the former scale and beneath the cable car.
    for x,z,y in [(-542,-125,-3),(-558,-125,-3),(-230,329,0),(-210,329,0)]:
        rig.cylinder('Iron',(x,H-51,z),(x,y,z),.82,sides=10)
        for t in range(4):
            h=H-43+48*t
            rig.cylinder('Brass',(x,h,z),(x,h+3,z),1.13,sides=12)
    for k in (-1,1):
        x=-410+36*k
        if not exchange:rig.cylinder('Brass',(x,H-5,-185),(x,H-5,55),.92,sides=12)
        for z in ((-70,40) if exchange else (-170,-70,40)):
            rig.cylinder('Iron',(x,H-45,z),(x,H-5,z),1.16,sides=12)
            rig.cylinder('Gold',(x,H-8,z),(x,H-4,z),1.6,sides=12)
        for z in (-80,-60):
            x=-300+k*11
            rig.cylinder('Iron',(x,H-50,z),(x,H+8,z),1.1,sides=12)
            for y in (H-16,H-2,H+6):
                rig.cylinder('Brass',(x,y,z),(x,y+1.4,z),1.57,sides=16)
        for z in (() if exchange else (-49,19)):
            x=-490+8*k
            rig.cylinder('Iron',(x,H-44,z),(x,H+3,z),.88,sides=12)
            rig.cylinder('Brass',(x,H+2,z),(x,H+4,z),1.08,sides=10)
    for x,z,y in [(-330,-380,H+21),(-640,-380,H+21),(-490,-70,H),(-490,40,H),
                  (-330,340,H-34),(185,340,H-34),(185,-235,H+7)]:
        if exchange and z in (-380,340,-235,40,-70):continue
        rig.cylinder('Iron',(x,y-42,z),(x,y-2,z),3.1,4.2,16)
        for d in (5,8,27):
            rig.cylinder('Brass',(x,y-d-1,z),(x,y-d,z),4.45,sides=16)
    # Paired cable wheels flank the lower return. The suspended spars
    # under the upper road also frame the turn into the narrow return.
    for j,(x,z,y,r) in enumerate([(-525,-395,H+11,26),(-493,-366,H+9,14),
            (-648,-275,H,31),(-302,92,H-25,33),(-237,197,H-44,36),
            (-149,344,H-45,32),(102,338,H-44,30),(210,-31,H-36,46),
            (129,-241,H-5,34),(-93,-198,H-9,47),(-271,-133,H-15,20)]):
        if exchange:continue
        put('CablePinion'+str(j),wheel(r,32,j%2==0),[x,y,z])
        rig.cylinder('Iron',(x,y-28,z),(x,y-1,z),2.13,sides=12)
    for z,y,x,u in ((-380,H+18,-630,-340),(-170,H-3,-630,-500),(-70,H-3,-480,-360)):
        if exchange:continue
        yoke(rig,(x,y,z),(u,y,z),width=5.4,depth=6,bays=10)
    if exchange:
        for z in (-170,-226):
            for x in (-450,-370):
                rig.cylinder('Brass',(x,H-3.5,z-7),(x,H-3.5,z+7),.6,sides=12)
    put('VaultRig',rig,[0,0,0])
