"""Homeward route and final court. All heights are top-of-deck."""
from math import sin,cos,pi,dist,hypot
from course import register,flat_port
from tide import Mesh,slab,ribbon,follow
from skyway import curve,path
from ornament import rose,arrow,wheel
from vault import halt
from ballance.kit.rails import Rails,Ring,GAUGE,TUBE

CROWN=43.3
BED=-14.8
X=14.69
KEY=(16.19,60)
PADS=[(89.19,14),(69.19,14),(49.19,14)]
TRAFO={'Wood':62.19,'Paper':88.19,'Stone':114.19}
ENTRY=(335.08,194.3,-260)
EXIT=(309.92,-.7,-85)

def home():
    lead=curve(ENTRY,((246,-260),(273,-331),(225,212.3,-386)),
               ((177,-441),(40,-455),(40,163.3,-570)))
    crown=[(160-120*cos(a*pi/60),163.3-43*a/90,-570-120*sin(a*pi/60)) for a in range(1,91)]
    lead+=crown
    lead[-1]=(160,120.3,-450)
    rail=curve((120,120.3,-450),((-193,-450),(-500,-485),(-500,109.3,-50)))
    rail=[(133,120.3,-450)]+rail+[(-500,109.3,-35)]
    outer=curve((-484,109.3,66),((-370,66),(-410,198),(-317,83.3,174)),
        ((-265,160),(-305,66),(-256,94.3,66)))
    inner=[(-484+228*j/36,109.3-15*j/36+7*sin(j*pi/36)**2,36-17*sin(pi*j/36)**2)
           for j in range(37)]
    bend=curve((-224,94.3,36),((-83,36),(-160,-173),(12,68.3,-173)),
        ((177,-173),(213,-336),(349,62.3,-324)),
        ((485,-312),(504,-85),EXIT))
    return lead,rail,inner,outer,bend

def back(wide=False):
    lead,rail,inner,outer,bend=home()
    b=[halt(-500,66)]+follow(outer)+[halt(-240,66)] if wide else follow(inner)
    return follow(lead)+[halt(145,-450)]+follow(rail)+[halt(-500,36)]+b+[halt(-240,36)]+follow(bend)

def court_way():
    return curve((110,BED,76),((110,203),(184,256),(268,19.3,191)),
                 ((356,123),(336,0),(137.19,CROWN,0)))

def approach():
    return [halt(210,-85),halt(210,60),halt(110,60),halt(*KEY,112),halt(110,60)]

def weighing(attempts):
    seq=[]
    for material,i in attempts:
        if material:
            x=TRAFO[material]
            seq+=[halt(x,0),halt(x,-20,85),halt(x,0)]
        x,z=PADS[i]
        seq+=[halt(x,0),halt(x,z,165),halt(x,0,42)]
    return seq

def finish(attempts=((None,1),),opened=False):
    a=approach()
    if opened:a=a[:3]
    return a+follow(court_way())+[halt(124,0)]+weighing(attempts)+[[42,0],[X,0],[-20,0]]

def port(l,part,t,end):
    x,h,z=end
    t.p=(x,z)
    t.d=(-1,0)
    t.h=h
    t.free_port=None
    t.slope=0
    t.floor='road'
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)
    l.has_phase2b_vertical=True

@register('homeward')
def returning(l,sec,part,piece,t):
    assert sec==7 and dist((t.p[0],t.h,t.p[1]),ENTRY)<.001
    flat_port(l.floors,t.p,t.d,5)
    l.back_entry=len(l.points)
    l.points+=back()
    l.back_exit=len(l.points)
    for kind,p in [('Life',home()[0][-50]),('Point',home()[3][len(home()[3])//2]),('Life',(-240,94.3,36))]:
        x,y,z=p
        l.elements.append(('P_Extra_'+kind,sec,[x,y+2,z]))
    port(l,part,t,EXIT)

@register('zero')
def zero(l,sec,part,piece,t):
    assert sec==8 and dist((t.p[0],t.h,t.p[1]),(240.08,-.7,-85))<.001
    flat_port(l.floors,t.p,t.d,5)
    l.zero_entry=len(l.points)
    l.points+=finish()
    l.zero_exit=len(l.points)
    for name,x in TRAFO.items():
        l.elements.append(('P_Trafo_'+name,sec,[x,CROWN+.8,-20]))
    port(l,part,t,(-32.81,CROWN,0))

def sweep_rails(put,line,metal):
    rails=Rails()
    run=[]
    dy=2-((2+TUBE)**2-(GAUGE/2)**2)**.5
    for j,(x,y,z) in enumerate(line):
        a,b=line[max(j-1,0)],line[min(j+1,len(line)-1)]
        dx,dz=b[0]-a[0],b[2]-a[2]
        n=hypot(dx,dz)
        run.append(Ring(x,y+dy,z,dx/n,dz/n,bank=-3*sin(pi*j/(len(line)-1))))
        if j%3==1:
            def at(t,h):return x-t*dz/n,y+h,z+t*dx/n
            metal.cylinder('Brass',at(-2.45,-.64),at(2.45,-.64),.21,sides=10)
            for k in (-1,1):
                metal.cylinder('Iron',at(k*1.9,-.7),at(k*1.9,.42),.22,sides=10)
    rails.runs.append(run)
    put('HomeRail',rails,[0,0,0],'rail')

def scenery(put):
    m,t,ink=Mesh(),Mesh(),Mesh()
    lead,rail,inner,outer,bend=home()
    path(m,t,lead,11,'Brass',ends=(5,11),guard=True)
    slab(m,146.5,120.3,-450,27,14)
    for k in (-1,1):
        arrow(ink,'Gold',147,-450+k*3.6,0,-k,1,120.3)
    sweep_rails(put,rail,t)
    slab(m,-500,109.3,-7.5,11,55)
    for x,y in [(-500,109.3),(-240,94.3)]:
        slab(m,x,y,51,32,62)
        for z in (36,66):rose(ink,x,z,y,6,16)
        arrow(ink,'Gold',x+11,36,1,0,1.42,y)
        arrow(ink,'Aged',x,51,0,1 if x==-500 else -1,1.38,y)
        if x==-500:arrow(ink,'Aged',x+11,66,1,0,1.38,y)
        t.cylinder('Iron',(x,y-51,51),(x,y-2,51),5,11,24)
        for h in (6,15,19,39):t.cylinder('Brass',(x,y-h-1,51),(x,y-h,51),11,sides=24)
    path(m,t,inner,6,'Gold',wood=True)
    path(m,t,outer,13,'Aged',guard=True)
    path(m,t,bend,12,'Brass',ends=(12,5),guard=True)
    put('HomeFloor',m,[0,0,0],'floor')
    put('HomeMarks',ink,[0,0,0])
    put('HomeBands',t,[0,0,0])
    # The three small fan towers share a crown beneath the spiral.
    cage=Mesh()
    for y,r in [(39,82),(44,85),(79,95),(85,99),(102,103)]:
        cage.ring_prism('Brass' if y in (44,85) else 'Aged',y,y+1.5,r-2,r,96,center=(160,-570))
    for j in range(24):
        a=j*pi/12
        def flange(y,r,k=0):return (160+r*cos(a+k),y,-570+r*sin(a+k))
        cage.cylinder('Iron',flange(14,72),flange(102,102),1.45,1.06,10)
        cage.cylinder('Brass',flange(44,84),flange(85,98,pi/12),.43,sides=8)
    put('HomeDrum',cage,[0,0,0])
    put('WindGovernor',wheel(90,60),[160,92,-570])

def cast(route,put):
    scenery(put)
    # The descent uses the old eastern mooring. Shift the whole suspended
    # stack clear of its new footway, including both outboard chains.
    next(p for p in route['props'] if p['name']=='Mass3')['position']=[240,-1,89]
    spec=next(s for s in route['scripts'] if s['id']=='West')
    street=next(s for s in route['scripts'] if s['id']=='Street')
    spec['home']=street['moves']
    def add(name,m,p,solid=False):
        spec['origins'][name]=list(p)
        if solid:spec['decks'].append(name)
        put(name,m,p)
    def eye(name,x,y,z,color,r):
        ring=Mesh()
        ring.ring_prism(color,-1.98,-1.91,r-.64,r,40)
        add(name,ring,[x,y+2,z])
    m,t,ink=Mesh(),Mesh(),Mesh()
    slab(m,231.04,-.7,-85,18.08,5)
    slab(m,210,-.7,-85,24,24)
    ribbon(m,[((204,-.7,-73),(216,-.7,-73)),((204,BED,48),(216,BED,48))])
    slab(m,210,BED,60,24,24)
    slab(m,162,BED,60,72,12)
    slab(m,110,BED,60,32,32)
    slab(m,90.595,BED,60,6.81,10)
    for x,y,z in [(210,-.7,-85),(210,BED,60),(110,BED,60)]:
        rose(ink,x,z,y,5.2,16)
    for x,y,z,dx,dz in [(210,-.7,-77,0,1),(202,BED,60,-1,0),(99,BED,60,-1,0)]:
        arrow(ink,'Gold',x,z,dx,dz,1.4,y)
    # The entry to the old pocket exists only after the last checkpoint.
    leaf=Mesh()
    slab(leaf,0,0,0,30,10,'Floor_Wood')
    add('KeyWalk',leaf,[72.19,BED-22,60],True)
    key=Mesh()
    key.ring_prism('Oxide',-1.99,-1.93,3.35,4.06,40)
    arrow(key,'Gold',0,0,0,1,1.38,-2)
    add('DrawEye',key,[KEY[0],-35.5,KEY[1]])
    for name,at,w in [('CourtStop',[110,BED+2.6,75],14),('LastPawl',[39.19,CROWN+2.6,0],13)]:
        bolt=Mesh()
        bolt.box('Iron',(0,0,0),(w/2,2.6,.7) if name=='CourtStop' else (.7,2.6,w/2))
        for h in (-2,2):
            bolt.box('Brass',(0,h,0),(w/2+.13,.2,.78) if name=='CourtStop' else (.78,.2,w/2+.13))
        add(name,bolt,at,True)
    arrow(ink,'Aged',110,70,0,1,1.36,BED)
    way=court_way()
    # Cross sections at the first and last cuts follow different axes.
    strips=[]
    for j,(x,y,z) in enumerate(way):
        a,b=way[max(j-1,0)],way[min(j+1,len(way)-1)]
        dx,dz=b[0]-a[0],b[2]-a[2]
        if j==0:dx=0
        if j==len(way)-1:dz=0
        n=hypot(dx,dz)
        strips.append([(x-k*dz/n,y,z+k*dx/n) for k in (-6,6)])
    ribbon(m,strips)
    for edge in zip(*strips):
        t.sweep('Brass',[(x,y+.025,z) for x,y,z in edge],[(-.05,-.17),(.05,-.17),(.05,.17),(-.05,.17)],reference=(0,1,0))
    slab(m,87.19,CROWN,0,100,62)
    slab(m,-20.31,CROWN,0,25,9)
    rose(ink,124.19,0,CROWN,7.5)
    for x in (46,58,80,100):
        arrow(ink,'Gold',x,0,-1,0,1.14,CROWN)
    for x in TRAFO.values():
        ink.ring_prism('Aged',CROWN+.01,CROWN+.06,6.6,7,48,center=(x,-20))
    # Read the load along a scale with one, two or three witness marks.
    for i,(x,z) in enumerate(PADS):
        eye('Seat'+str(i),x,CROWN,z,'Brass',5.45)
        ink.ring_prism('Iron',CROWN+.01,CROWN+.06,6.1,6.55,48,center=(x,z))
        for j in range(i+1):
            ink.box('Gold',(x+(j-i/2)*1.65,CROWN+.045,23),( .44,.039,1.64))
        # Each seat gets a local indicator, since the original view
        # cannot frame the whole bridge from the two innermost stations.
        ink.box('Iron',(x,CROWN+.046,5.75),(7.5,.04,.32))
        for j in range(-3,4):
            ink.box('Gold' if j==0 else 'Brass',(x+2*j,CROWN+.05,4.35),
                    (.24,.042,1 if j==0 else .64))
        needle=Mesh()
        arrow(needle,'Beacon',0,0,0,-1,.82,.085)
        add('Needle'+str(i),needle,[x-6,CROWN,6.6])
    for j in range(2):
        ink.box('Gold',(124.19+1.65*(j-.5),CROWN+.052,0),(.44,.041,1.43))
    t.box('Iron',(69.19,CROWN-3,14),(33,1,4))
    for k in (-1,1):
        t.cylinder('Brass',(X,CROWN-18,k*6),(X,CROWN-.6,k*6),1.12,sides=18)
        t.cylinder('Iron',(X,CROWN-1,k*4.55),(X,CROWN-1,k*7),1.66,sides=20)
        t.box('Gold',(X,CROWN-1,k*7.2),(.93,.14,.25))
    for i,x in enumerate((55,94)):
        add('YardWheel'+str(i),wheel(22,28),[x,CROWN-14,0])
    put('CourtFloor',m,[0,0,0],'floor')
    put('CourtInlay',ink,[0,0,0])
    put('CourtFrame',t,[0,0,0])

def script(plan,graph,start,spec,node,ref,link,event,physics,pose,elevate,move,poll):
    from ballance.core.behavior_graph import type_guid,op_guid
    from foundry import ENTITY
    def out(n,pin='Out'):return n,'output:'+pin
    def join(sources):
        merge=node('Identity','Read the balance',**{'pIn 0':'1.0'})
        for source in sources:link(source,merge)
        return out(merge)
    cell=node('Get Cell','Wait for the seventh beacon',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    live=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Court active',
        (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Court sector',8))
    test=node('Binary Switch','The final approach')
    plan.wire(live,(test,'input_param:Condition'))
    link(start,cell,delay=75)
    link(out(cell,'Found'),test)
    link(out(test,'False'),cell,delay=15)
    src=out(test,'True')
    # CP7 practice has no sector-one simulation. Use the same seated poses.
    street=spec['home']
    for name,(_,seated) in street.items():src=pose(src,name,seated)
    for name in ('CourtStop','LastPawl'):src=physics(src,name)
    elevate(src,'DrawEye',22,1030)
    src=physics(elevate(src,'KeyWalk',22,1030),'KeyWalk')
    src=event(poll(src,'Ball_Wood','DrawEye',4.52),'Court_Draw')
    src=move(src,['Pin'],street['Pin'][1],street['Pin'][0],1100,False)
    src=physics(src,'Lintel','remove')
    src=elevate(physics(src,'CourtStop','remove'),'CourtStop',-9,630)
    # The original truss and its single solid leaf climb on the same axis.
    move(src,['Truss'],street['Truss'][1],[X,CROWN,0],3800,False)
    src=move(src,['Lintel'],street['Lintel'][1],[X,CROWN-.5,0],3800,False)
    def tip(src,a,b):
        def mark(x,angle):
            return [x-6*angle/.19,CROWN,6.6]
        for i,(x,z) in enumerate(PADS):
            move(src,['Needle'+str(i)],mark(x,a),mark(x,b),800,False)
        return move(src,['Truss','Lintel'],[a,1,0],[b,1,0],800)
    rest=.19
    src=event(tip(src,0,rest),'Court_Free')
    players={kind:plan.operation(graph,'428009B4-1CAA5C78',ENTITY,'Weigh '+kind,
        plan.local(graph,type_guid('String'),'Ball type '+kind,'Ball_'+kind)) for kind in TRAFO}
    def sample(src,kind,i,r):
        n=node('Range','Weigh '+kind+str(i),**{'Distance':str(r),'Object B':ref('Seat'+str(i)),'Barycenter':False})
        plan.wire(players[kind],(n,'input_param:Object A'))
        link(src,n)
        return join([out(n,'Enter Range'),out(n,'In Range')]),join([out(n,'Exit Range'),out(n,'Out Range')])
    scan=node('Identity','Start weighing',**{'pIn 0':'1.0'})
    link(src,scan)
    miss=out(scan)
    readings={'Light':[],'Heavy':[]}
    for kind in players:
        for i in range(3):
            hit,miss=sample(miss,kind,i,5)
            if kind=='Wood' and i==1:
                # A pass across the lip must not count. Check occupancy
                # again before the pawl catches the level deck.
                steady=node('Identity','Settle at middle',**{'pIn 0':'1.0'})
                link(hit,steady,delay=35)
                latch,left=sample(out(steady),kind,i,4.4)
                link(left,scan,delay=2)
            else:
                readings['Light' if kind=='Paper' or (kind=='Wood' and i==0) else 'Heavy'].append(hit)
    link(miss,scan,delay=3)
    for label,angle in [('Light',.09),('Heavy',-.18)]:
        wrong=event(join(readings[label]),'Court_'+label)
        wrong=tip(wrong,rest,angle)
        wait=node('Identity','Unload '+label,**{'pIn 0':'1.0'})
        link(wrong,wait)
        leave=out(wait)
        for kind in players:
            for i in range(3):
                busy,leave=sample(leave,kind,i,6)
                link(busy,wait,delay=5)
        link(tip(leave,angle,rest),scan,delay=2)
    latch=event(latch,'Court_Middle')
    latch=physics(tip(latch,rest,0),'Lintel')
    for i in range(2):
        latch=move(latch,['YardWheel'+str(i)],[0,0,1],[1 if i==0 else -1,0,0],470,yaw=True)
    event(elevate(physics(latch,'LastPawl','remove'),'LastPawl',-9,590),'Court_Level')
