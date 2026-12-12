"""The wind and cable districts. Heights refer to the top of the rolling surface."""
from math import pi,sin,cos
from ballance.kit.sculpt import SculptMesh as Mesh
from course import register,flat_port
from ornament import rose,arrow,wheel,yoke

BASE=-36.7
LOW=-60.7
STEP=13.5
FANS=[(205,BASE,-588),(120,BASE+STEP,-588),(120,BASE+2*STEP,-496)]
TOWER=BASE+3*STEP
METAL='Floor_Top_Boderless'

def bend(x,z,end,y,h,amp):
    # A smooth S with zero transverse velocity at the two abutments.
    n=max(8,round(abs(end-z)/10))
    return [(x+amp*sin(2*pi*i/n)*sin(pi*i/n)**2,
             y+(h-y)*i/n,z+(end-z)*i/n) for i in range(n+1)]

def north_road():
    return bend(400,-4.5,-500,-.7,BASE,38)
def south_road():
    return bend(340,4.5,510,-.7,BASE,-32)
def windway():
    return (bend(70,-486,-120,TOWER,-87.7,36)+
            bend(70,-120,220,-87.7,-87.7,-24)[1:]+
            bend(70,220,510,-87.7,BASE,31)[1:])
def dock_return():
    return bend(-220,510,360,BASE,LOW,16)
def drain():
    return bend(205,445.5,160,-17.7,LOW,-26)

def pause(x,z,n=20):return [x,z,-130,n]
def follow(line):return [[round(x,4),round(z,4)] for x,_,z in line]

@register('tide')
def junction(l,sec,part,piece,t):
    assert t.p==(295,455.5)
    flat_port(l.floors,t.p,t.d,5)
    for x,y,z in FANS:
        l.housings.append((sec,[x,y-.35,z]))
        # One shared housing, with a separate marker for each of the two
        # mutually exclusive native sector groups that can visit it.
        for stage in (sec,sec+1):
            l.elements.append(('P_Modul_18',stage,[x,y-.35,z]))
    for kind,x,y,z in [('Paper',205,BASE,-548),('Wood',-45,BASE,520),
                       ('Paper',-124,BASE,520),('Wood',-193,BASE,520)]:
        l.elements.append(('P_Trafo_'+kind,sec,[x,y+.8,z]))
    l.elements.extend([(k,sec+1,p[:]) for k,s,p,*extra in l.elements
                       if s==sec and k.startswith('P_Trafo_')])
    for x,y,z in [(365,BASE,-510),(340,BASE,520),(70,-87.7,0),(205,-17.7,455.5)]:
        l.elements.append(('P_Extra_Life',sec,[x,y+2,z]))
    l.points.extend([pause(205,455.5)]+follow(drain())+[pause(205,150)])
    l.k_entry=len(l.points)
    l.points.extend([[0,150],[-45.08,150]])
    t.p=(-45.08,150)
    t.h=LOW
    t.floor='road'
    t.free_port=None
    t.slope=0
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)
    l.has_phase2b_vertical=True

def slab(m,x,y,z,w,d,mat=METAL):
    m.box(mat,(x,y-1,z),(w/2,1,d/2))

def ribbon(m,stations,material=METAL,thickness=2):
    # A single closed strip. Adjacent cells share vertices, with no end caps
    # or internal walls at sample boundaries. Station order fixes the winding.
    rings=[]
    for a,b in stations:
        rings.append((a,b,(b[0],b[1]-thickness,b[2]),(a[0],a[1]-thickness,a[2])))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(4):
            k=(j+1)%4
            u,v=a[j],a[k]
            facing=(0,1 if j==0 else -1,0)
            if j in (1,3):
                q=a[0 if j==1 else 1]
                facing=(u[0]-q[0],0,u[2]-q[2])
            m.quad(material if j==0 else 'Floor_Side',u,v,b[k],b[j],facing)
    for a,b in ((rings[0],rings[1]),(rings[-1],rings[-2])):
        m.quad('Floor_Side',*a,(a[0][0]-b[0][0],0,a[0][2]-b[0][2]))

def road(m,trim,line,w=12):
    ribbon(m,[((x-w/2,y,z),(x+w/2,y,z)) for x,y,z in line])
    for side in (-1,1):
        rail=[(x+side*(w/2-.34),y+.02,z) for x,y,z in line]
        trim.sweep('Brass',rail,[(-.055,-.12),(.055,-.12),(.055,.12),(-.055,.12)],reference=(0,1,0))
        # Insets follow the grade of each individual face. They indicate
        # the next bend even when the camera looks across the road.
        for i in range(2,len(line)-2,4):
            a,b=line[i:i+2]
            def mark(t):
                x,y,z=(u+t*(v-u) for u,v in zip(a,b))
                d=side*(w/2-1.55+t)
                return ((x+d-.36,y+.045,z),(x+d+.36,y+.045,z))
            for t in (.18,.48):
                ribbon(trim,[mark(t),mark(t+.18)],'Aged' if i%8==2 else 'Brass',.06)
    for x,y,z in line[3:-1:6]:
        trim.cylinder('Iron',(x,y-2,z),(x,y-32,z),1.3,.5,10)
        trim.cylinder('Brass',(x,y-3,z),(x,y-4,z),1.68,sides=12)

def sphere(r=2.25):
    m=Mesh()
    def pt(i,j):
        if i==0:return (0,-r,0)
        if i==12:return (0,r,0)
        a,b=pi*(i/12-.5),2*pi*(j%24)/24
        return (r*cos(a)*cos(b),r*sin(a),r*cos(a)*sin(b))
    for i in range(12):
        for j in range(24):
            a,b,c,d=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
            mat='Brass' if i in (2,9) else 'Floor_Wood'
            if i<11:m.triangle(mat,a,b,c,b)
            if i>0:m.triangle(mat,a,c,d,a)
    return m

def cast(route,put):
    spec=next(s for s in route['scripts'] if s['id']=='West')
    def item(name,m,x,y,z,moving=False):
        spec['origins'][name]=[x,y,z]
        if moving:spec['decks'].append(name)
        put(name,m,[x,y,z])
    def gate(name,x,y,z,w,d):
        m=Mesh()
        m.box('Floor_Wood',(0,0,0),(w/2,2.75,d/2))
        for k in (-1,1):
            m.box('Brass',(0,2*k,0),(w/2+.055,.18,d/2+.055))
        item(name,m,x,y+2.65,z,True)
    def dial(name,x,y,z,r=4):
        m=Mesh()
        rose(m,0,0,-2,r,16)
        item(name,m,x,y+2,z)
    def basket(name,z,y):
        m=Mesh()
        slab(m,0,0,0,36,13,'Floor_Wood')
        for k in (-1,1):
            m.box('Iron',(0,-.48,k*6.14),(18,.61,.35))
            for j in (-1,1):
                m.cylinder('Gold',(j*15,-1,k*6),(j*15,.42,k*6),.54)
        item(name,m,-160,y,z,True)
    trim=Mesh()
    m=Mesh()
    road(m,trim,drain())
    # Stone approaches to the second checkpoint. Either transport can reach it.
    ribbon(m,[((295,-.7,453),(295,-.7,458)),((215,-17.7,453),(215,-17.7,458))])
    slab(m,205,-17.7,455.5,20,20)
    slab(m,205,LOW,150,20,20)
    slab(m,102.5,LOW,150,185,10)
    slab(m,0,LOW,150,20,20)
    slab(m,-27.54,LOW,150,35.08,10)
    slab(m,0,LOW,250,10,180)
    slab(m,0,LOW,350,20,20)
    slab(m,-110,LOW,350,200,11)
    slab(m,-220,LOW,350,20,20)
    for x,z,dx,dz in ((32,150,-1,0),(0,183,0,-1),(-20,150,-1,0)):
        arrow(trim,'Aged',x,z,dx,dz,1.45,LOW)
    rose(trim,0,150,LOW,7)
    put('LowerCross',m,[0,0,0],'floor')
    m=Mesh()
    road(m,trim,windway(),13)
    slab(m,70,TOWER,-496,20,20)
    for x,y,z in windway()[4:-3:8]:
        if -120<z<220:arrow(trim,'Aged',x,z,0,1,1.2,y)
    put('Underwind',m,[0,0,0],'floor')
    m=Mesh()
    road(m,trim,north_road())
    slab(m,400,BASE,-510,20,20)
    slab(m,305,BASE,-510,170,12)
    slab(m,205,BASE,-510,30,24)
    slab(m,205,BASE,-548,12,52)
    # Keep the crown below deck. Above-deck hoops crossed the line of
    # sight to the paper ball at the apex of the second fan.
    # The original fan housings fit precisely into the 5 by 5 openings.
    for i,(x,y,z) in enumerate(FANS):
        for k in (-1,1):
            slab(m,x+8.25*k,y,z,11.5,28)
            slab(m,x,y,z+8.25*k,5,11.5)
            for j in (-1,1):
                u,v=x+12*k,z+12*j
                trim.cylinder('Iron',(u,y-46,v),(u,y+3.6,v),.76,sides=12)
                for h in (-45,-28,-14,-3,2.7):
                    trim.cylinder('Brass',(u,y+h,v),(u,y+h+1,v),1.12,sides=12)
        ring=Mesh()
        for h in (-45,-28,-14,-3):
            ring.ring_prism('Aged',h,h+.66,16.2,17.15,48)
        for radius,mat in ((4.05,'Brass'),(4.67,'Iron')):
            ring.ring_prism(mat,.01,.055,radius,radius+.3,64)
        for k in (-1,1):
            for j in (-1,1):
                ring.box('Aged',(k*4.7,.033,j*4.7),(.92,.025,.34),-k*j*45)
        put('WindCrown'+str(i),ring,[x,y,z])
    slab(m,167,BASE+STEP,-588,66,13)
    slab(m,120,BASE+2*STEP,-545,13,70)
    slab(m,96,TOWER,-496,32,12)
    gate('SlatA',147,BASE+STEP,-588,1.5,13)
    gate('SlatB',120,BASE+2*STEP,-523,13,1.5)
    gate('SlatC',96,TOWER,-496,1.5,12)
    dial('PilotA',170,BASE+STEP,-588)
    dial('PilotB',120,BASE+2*STEP,-546)
    dial('PilotC',108,TOWER,-496,3.6)
    socket=Mesh()
    socket.box('Iron',(0,.6,0),(1.12,1.44,6))
    socket.box('Brass',(0,-.9,0),(1.34,.16,6.15))
    item('WindEye',socket,96,TOWER-4,-496)
    item('Courier',sphere(),178,BASE+2.27,-510,True)
    dial('Inbox',147,BASE-28,-510,3.3)
    # A descending spiral with concentric, continuously joined side walls.
    steps=80
    def turn(i,r,h):
        # The two straight leads share their end rings with the helix.
        if i<0:return (190,BASE+h,-540+r)
        if i>steps:return (142,BASE-28+h,-540+r)
        if i==steps:return (160,BASE-28+h,-540+r)
        a=2*pi*i/steps
        return (160-r*sin(a),BASE-28*i/steps+h,-540+r*cos(a))
    ribbon(m,[(turn(i,25.5,0),turn(i,34.5,0)) for i in range(-1,steps+2)],'Floor_Wood')
    for r in (26,34):
        ribbon(m,[(turn(i,r-.42,3.6),turn(i,r+.42,3.6)) for i in range(-1,steps+2)],'Floor_Side',3.74)
        trim.sweep('Brass',[turn(i,r,3.62) for i in range(-1,steps+2)],[(-.08,-.38),(.08,-.38),(.08,.38),(-.08,.38)],reference=(0,1,0))
    m.box('Iron',(142,BASE-26,-510),(.55,2.3,4.5))
    put('PostRoad',m,[0,0,0],'floor')
    m=Mesh()
    road(m,trim,south_road())
    road(m,trim,dock_return())
    slab(m,340,BASE,520,20,20)
    slab(m,205,BASE,520,250,12)
    slab(m,70,BASE,520,20,20)
    slab(m,-10,BASE,520,140,12)
    slab(m,-90,BASE,520,20,20)
    slab(m,-121,BASE,520,42,12)
    slab(m,-194,BASE,520,32,12)
    slab(m,-220,BASE,520,20,20)
    slab(m,-90,BASE,560,12,60)
    slab(m,-90,BASE,600,20,20)
    slab(m,-121,BASE,600,42,12)
    for k in (-1,1):
        m.box('Floor_Side',(-121,BASE+1.48,600+3.7*k),(21,1.52,.48))
        m.box('Brass',(-121,BASE+3,600+3.7*k),(21,.12,.54))
        m.box('Floor_Side',(-159.5,BASE+1.48,600+3.7*k),(17.5,1.52,.48))
        m.box('Brass',(-159.5,BASE+3,600+3.7*k),(17.5,.12,.54))
    m.box('Floor_Wood',(-177,BASE+2,600),(.6,2.2,6))
    put('WharfWalk',m,[0,0,0],'floor')
    basket('EmptyLift',555,BASE-20)
    basket('LoadLift',600,BASE)
    for name,z,y in [('LoadEye',600,BASE),('Board',555,BASE-20)]:
        frame=Mesh()
        rose(frame,0,0,0,4,16)
        for j in (-13,13):
            for k in (-1,1):
                frame.cylinder('Brass',(j,0,k*6),(j,39,k*6),.18)
                frame.cylinder('Iron',(j,0,k*6),(j,1.4,k*6),.54)
        item(name,frame,-160,y,z)
    trolley=Mesh()
    for x in (-13,13):
        for z in (-6,6):
            trolley.cylinder('Iron',(x,40,z),(x,18,z),.26)
            trolley.cylinder('Gold',(x-1.6,40,z),(x+1.6,40,z),1.8)
    item('Trolley',trolley,-160,BASE,555)
    gate('LoadStop',-137,BASE-6,600,1.5,6.4)
    dial('CapstanBrake',-90,BASE,600,5)
    dial('Cleat',-110,BASE,520,4)
    gate('QuayBolt',-136,BASE,520,1.5,12)
    gate('LockEast',-185,BASE,520,1.5,12)
    mass=Mesh()
    mass.cylinder('Oxide',(0,0,-2.4),(0,0,2.4),2.15,sides=28)
    for k in (-1,1):
        mass.cylinder('Brass',(0,0,k*1.9),(0,0,k*2.58),2.22,sides=20)
    item('AnchorRoll',mass,-114,BASE+2.25,600,True)
    for x in (-173,-147):
        for z in (508,573,612):
            trim.cylinder('Iron',(x,BASE-70,z),(x,BASE+41,z),1.3,sides=14)
            trim.cylinder('Brass',(x-2,BASE+40,z),(x+2,BASE+40,z),2.6,sides=24)
        trim.box('Aged',(x,BASE+40,560),(1,1.25,52))
        for z in (594,606):
            trim.cylinder('Brass',(x,BASE+40,z),(x,BASE+18,z),.26)
    for x,z in ((400,-510),(340,520),(205,-510),(-90,520)):
        rose(trim,x,z,BASE,6)
    for x,z,dx,dz in ((400,0,0,-1),(340,0,0,1)):
        arrow(trim,'Aged',x,z,dx,dz,1.5,-.7)
    for x,z,dx,dz in ((-90,528,0,1),(-90,592,0,-1),(205,-519,0,-1),
                      (195,-510,-1,0),(-75,520,-1,0),(340,512,0,-1)):
        arrow(trim,'Aged',x,z,dx,dz,1.18,BASE)
    put('CableTrim',trim,[0,0,0])


def district(l):
    start=l.sector_starts[1]['point']
    cp=l.points[start:l.compass_index+1]
    north=[pause(400,0)]+follow(north_road())+[pause(400,-510),pause(205,-510),pause(164,-510,32),
              pause(205,-510),[205,-548],[205,-588,BASE+STEP+1.6],pause(170,-588,500),
              [120,-588,BASE+2*STEP+1.6],pause(120,-546,75),[120,-496,TOWER+1.6],
              pause(108,-496,85),pause(70,-496)]+follow(windway())+[pause(70,520)]
    south=[pause(340,0)]+follow(south_road())+[pause(340,520),pause(70,520)]
    weight=[[-45,520],pause(-90,520),pause(-90,600),pause(-151,600,190),pause(-90,600),
            pause(-90,520),pause(-110,520,240)]
    exit_route=[[-124,520],pause(-160,520,100),[-193,520],pause(-220,520)]+follow(dock_return())+[
            pause(-220,350),pause(0,350)]
    return cp,north,south,weight,exit_route
