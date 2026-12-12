from course import register,flat_port
from vault import halt,H
from tide import Mesh,slab
from ornament import wheel,arrow,rose,yoke
from gear_states import START,GOAL,ISLES,DIALS,solve,next_state
from math import pi,cos,sin

CENTERS=[(-86,-70),(-32,-124),(22,-178)]
# The index pin is also the physical memory read by the native graph.
def pin(i,j):
    x,z=ISLES[i]
    dx,dz=[(5,0),(0,-5),(-5,0),(0,5)][(j+(i==1))%4]
    return [x+dx,H+.24,z+dz]

def control(k):
    i,dx,dz=DIALS[k]
    x,z=ISLES[i]
    return x+dx,z+dz

def name(k):
    return 'Clutch' if k=='C' else 'Dial'+k[0]+('Right' if k[1]=='+' else 'Left')

def drive(steps):
    out=[]
    for step in steps:
        if type(step)==int:out.append(halt(*ISLES[step],26))
        else:
            i=DIALS[step][0]
            out.extend([halt(*control(step),104),halt(*ISLES[i],20)])
    return out

STEPS=[0,'A+',1,'B+',2,'C',1,'B-','B-',2,3]

@register('calibre')
def mechanism(l,sec,part,piece,t):
    assert abs(t.p[0]+165.08)<.001 and t.p[1]==-70 and abs(t.h-H)<.01
    flat_port(l.floors,t.p,t.d,5)
    l.gear_entry=len(l.points)
    l.points.extend(drive(STEPS))
    l.gear_out=len(l.points)
    l.points.append([155,-178])
    t.p=(155,-178)
    t.free_port=None
    t.d=(1,0)
    t.slope=0
    t.floor='road'
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)
    l.has_phase2b_vertical=True

def cast(route,put):
    import ratchet
    ratchet.cast(put)
    ratchet.skyline(put,any('origin' in p for p in route['sectors'][3]))
    spec=next(s for s in route['scripts'] if s['id']=='West')
    spec['calibre']=True
    def add(key,m,p,solid=False):
        spec['origins'][key]=list(p)
        if solid:spec['decks'].append(key)
        put(key,m,p)
    floor,marks,base=Mesh(),Mesh(),Mesh()
    slab(floor,-162.04,H,-70,6.08,5)
    for i,(x,z) in enumerate(ISLES):
        slab(floor,x,H,z,38,38)
        base.cylinder('Iron',(x,H-44,z),(x,H-2.02,z),7,10,24)
        for h in (6,10,32):
            base.cylinder('Brass',(x,H-h-1,z),(x,H-h,z),11,sides=28)
        if i==3:
            rose(marks,x,z,H,9)
            arrow(marks,'Gold',x+14,z,1,0,2,H)
            continue
        for j in range(4):
            a,y,b=pin(i,j)
            ring=Mesh()
            ring.ring_prism('Gold' if not j else 'Iron',-.23,-.17,1.55,2.07,32)
            add('Tick'+str(i)+str(j),ring,[a,y,b])
        marks.ring_prism('Brass',H+.01,H+.06,7.9,8.23,56,center=(x,z))
        needle=Mesh()
        height=-.12 if any('origin' in p for p in route['sectors'][3]) else .12
        needle.cylinder('Beacon',(0,-.22,0),(0,height,0),1.26,sides=16)
        add('Hand'+str(i),needle,pin(i,START[i]))
        forward=(0,-1) if i==1 else (1,0)
        arrow(marks,'Gold',x+16.5*forward[0],z+16.5*forward[1],*forward,1.36,H)
    for k,(i,dx,dz) in DIALS.items():
        x,z=control(k)
        ring=Mesh()
        color='Aged' if k.endswith('-') else 'Gold' if k!='C' else 'Oxide'
        ring.ring_prism(color,-1.985,-1.94,3.42,4.18,48)
        if k=='C':
            for s in (-1,1):ring.box('Brass',(s*1.23,-1.964,0),(.45,.023,2.18))
        else:
            sign=1 if k.endswith('+') else -1
            arrow(ring,color,0,0,sign,0,1.4,-2)
        add(name(k),ring,[x,H+2,z])
    # A short latch in two distinct seats, one to each side of the clutch.
    for j in range(2):
        x,z=ISLES[2]
        ring=Mesh()
        ring.ring_prism('Iron' if j==0 else 'Gold',-1.99,-1.94,1.88,2.35,32)
        add('PawlSeat'+str(j),ring,[x+(-7 if not j else 7),H+2,z-13])
    latch=Mesh()
    latch.cylinder('Aged',(0,-1.99,0),(0,-1.4,0),1.55,sides=16)
    latch.cylinder('Beacon',(0,-1.4,0),(0,-1.31,0),1.12,sides=16)
    add('PawlPin',latch,spec['origins']['PawlSeat0'])
    for i,(x,z) in enumerate(CENTERS):
        deck=Mesh()
        vertical=i==1
        slab(deck,0,0,0,12 if vertical else 70,70 if vertical else 12,'Floor_Wood')
        add('CogDeck'+str(i),deck,[x,H,z],True)
        # Marks, tooth train and beam all travel with the same axis.
        rim=wheel(32,40,i==1)
        put('CogBody'+str(i),rim,[x,H-4.6,z])
        trim=Mesh()
        for k in (-1,1):
            u,v=(k*5.76,0) if vertical else (0,k*5.76)
            trim.box('Brass',(u,.03,v),(.16,.04,34.92) if vertical else (34.92,.04,.16))
        for d in (18,24,30):
            if vertical:arrow(trim,'Gold',0,-d,0,-1,2.1)
            else:arrow(trim,'Gold',d,0,1,0,2.1)
        rose(trim,0,0,0,4.8,16)
        add('CogRim'+str(i),trim,[x,H,z])
        base.cylinder('Iron',(x,H-49,z),(x,H-5,z),3.6,sides=22)
        base.ring_prism('Aged',H-10,H-9,33.3,37.1,96,center=(x,z))
        for j in range(32):
            a=pi*j/16
            base.box('Gold' if j%8==0 else 'Iron',(x+35.4*cos(a),H-8.84,z+35.4*sin(a)),
                     (1.58,.19,.78 if j%8==0 else .33),-j*11.25)
    for j,(x,z) in enumerate(((-86,-124),(22,-124))):
        put('Idler'+str(j),wheel(18,24),[x,H-6,z])
    bridge=Mesh()
    slab(bridge,0,0,0,60,10,'Floor_Wood')
    add('AscentKey',bridge,[125,H-26,-178],True)
    frame=Mesh()
    yoke(frame,(-30,-.5,0),(30,-.5,0),width=4.91,depth=5,bays=8)
    for d in (-20,0,20):arrow(frame,'Gold',d,0,1,0,1.96)
    add('AscentTrim',frame,[125,H-26,-178])
    for x in (99,151):
        for k in (-1,1):
            base.cylinder('Iron',(x,H-40,-178+7*k),(x,H+.8,-178+7*k),.77,sides=12)
            base.cylinder('Brass',(x,H-.2,-178+7*k),(x,H+1,-178+7*k),1.04,sides=12)
    put('EngineFloor',floor,[0,0,0],'floor')
    put('EngineMarks',marks,[0,0,0])
    put('EngineFrame',base,[0,0,0])
