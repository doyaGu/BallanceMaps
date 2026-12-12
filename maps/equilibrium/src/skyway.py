"""Cloud circuit. All coordinates refer to the rolling surface."""
from math import sin,cos,pi,hypot,dist
from course import register,flat_port
from tide import Mesh,slab,ribbon,follow,sphere
from ornament import arrow,rose,wheel
from vault import halt

# x, height, z, travel direction, designated receiving lane
STATIONS=[(0,300.3,-605,-1,1),(-636,363.3,60,1,-1),(815,218.3,-260,-1,1)]
DROP=24
PORT=(150.08,174.3,-150)
END=(424.92,194.3,-260)

def point(i,u,v=0,dy=0):
    x,h,z,d,_=STATIONS[i]
    return (x+d*u,h+dy,z+v)

def curve(p,*segments):
    line=[p]
    for a,b,q in segments:
        x,y,z=line[-1]
        X,Y,Z=q
        n=max(10,round((dist((x,z),a)+dist(a,b)+dist(b,(X,Z)))/12))
        for j in range(1,n+1):
            t=j/n
            r=1-t
            def at(k,start,end):
                return r**3*start+3*r*r*t*a[k]+3*r*t*t*b[k]+t**3*end
            line.append((at(0,x,X),y+(Y-y)*t,at(1,z,Z)))
    return line

HUB=(139.08,174.3,-150)
def bypass(i):
    # Start and finish square to the two side faces of the landings.
    if i==1:
        return curve((139.08,174.3,-109),
            ((139.08,50),(3,121),(-180,257.3,154)),
            ((-363,187),(-616,282),(-616,363.3,88)))
    return curve((139.08,174.3,-191),
        ((139.08,-351),(214,-410),(441,193.3,-424)),
        ((668,-438),(795,-446),(795,218.3,-288)))

def hub(m,t,ink,spec,put):
    slab(m,*HUB,22,22)
    rose(ink,139.08,-150,174.3,4.2,16)
    arrow(ink,'Gold',131,-150,-1,0,1.26,174.3)
    for i,sign in [(1,1),(2,-1)]:
        arrow(ink,'Aged',139.08,-150+8*sign,0,sign,1.2,174.3)
        name=ident(i-1,'Spur')
        origin=[139.08,154.3,-150+26*sign]
        deck=Mesh()
        slab(deck,0,0,0,10,30,'Floor_Wood')
        spec['origins'][name]=origin
        spec['decks'].append(name)
        put(name,deck,origin)
        path(m,t,bypass(i),10,'Aged',guard=True,vertical=True)
    # Tie the climbing road to the drum just below the running faces.
    frame=Mesh()
    for j,(x,y,z) in enumerate(circuit()[0][:80:4]):
        a,b=x-128.08,z+254
        p=(128.08+a*.55,y-16,-254+b*.55)
        frame.cylinder('Iron',p,(x,y-2,z),1.5,.9,10)
        frame.cylinder('Brass',p,(x-a*.105,y-3,z-b*.105),.55,sides=10)
        if j%2==0:
            frame.cylinder('Iron',(x,y-23,z),(x,y-2,z),2.4,3.5,12)
            frame.cylinder('Gold',(x,y-6,z),(x,y-5,z),3.65,sides=16)
    put('SkyDrum',frame,[0,0,0])
    put('SkyEscapement',wheel(84,64),[128.08,155,-254])

def harp(m,trim,line,put):
    # Match a 2-unit ball's centre on the level deck at both collars.
    from ballance.kit.rails import Rails,Ring,TUBE,GAUGE
    dy=2-((2+TUBE)**2-(GAUGE/2)**2)**.5
    rails=Rails()
    runs=[]
    for j,(x,y,z) in enumerate(line):
        a,b=line[max(j-1,0)],line[min(j+1,len(line)-1)]
        dx,dz=b[0]-a[0],b[2]-a[2]
        length=hypot(dx,dz)
        runs.append(Ring(x,y+dy,z,dx/length,dz/length,bank=3*sin(2*pi*j/(len(line)-1))))
        if j%3==1:
            nx,nz=-dz/length,dx/length
            trim.cylinder('Brass',(x+2.7*nx,y-.57,z+2.7*nz),(x-2.7*nx,y-.57,z-2.7*nz),.22,sides=8)
            for k in (-1,1):
                u,v=x+1.9*k*nx,z+1.9*k*nz
                trim.cylinder('Iron',(u,y-.6,v),(u,y+.52,v),.21,sides=8)
    rails.runs.append(runs)
    put('CloudHarp',rails,[0,0,0],'rail')
    for a,b in [(point(0,224,0,-DROP),line[0]),(line[-1],point(1,0))]:
        slab(m,(a[0]+b[0])/2,a[1],a[2],abs(b[0]-a[0]),11)
        for k in (-1,1):
            x=(a[0]+b[0])/2
            arrow(trim,'Gold',x,a[2]+3.8*k,0,-k,.96,a[1])
            trim.box('Brass',(x,a[1]+.045,a[2]+1.9*k),(abs(a[0]-b[0])/2,.04,.13))

SPLITS=((28,64,1),(154,190,-1))
def split(line,start,end,side):
    # Both banks leave the same 14-wide cross section, then separate
    # in height as well as in plan. Only the high bank carries a prize.
    profile=[]
    for j in range(start,end+1):
        t=(j-start)/(end-start)
        s=sin(pi*t)**2
        x,y,z=line[j]
        a,b=line[j-1],line[j+1]
        dx,dz=b[0]-a[0],b[2]-a[2]
        n=hypot(dx,dz)
        def pos(off):
            return x-side*dz*(off+23*s)/n,y+(13 if side==1 else -10)*s,z+side*dx*(off+23*s)/n
        profile.append((pos(0),pos(7+4*s)))
    return profile

def south_road(line,alt=False):
    result=list(line)
    for a,b,k in SPLITS:
        for j,(p,q) in enumerate(split(line,a,b,-k if alt else k),a):
            result[j]=tuple((x+y)/2 for x,y in zip(p,q))
    return result

def circuit():
    # The helix crosses itself only in plan. The second lap peels off
    # outside the drum, 84 units above the original entrance.
    spiral=[(128.08-104*sin(i*pi/40),PORT[1]+84*i/80,-254+104*cos(i*pi/40))
            for i in range(81)]
    spiral[-1]=(128.08,258.3,-150)
    north=curve(spiral[-1],((-134,-150),(226,-605),point(0,0)))
    west=curve((-264,276.3,-605),
        ((-450,-605),(-633,-502),(-702,321.3,-316)),
        ((-771,-130),(-879,60),(-693,363.3,60)))
    west=[(-253,276.3,-605)]+west+[(-680,363.3,60)]
    south=curve(point(1,224,0,-DROP),
        ((-185,60),(-388,365),(-161,389.3,437)),
        ((66,509),(186,310),(402,306.3,402)),
        ((618,494),(854,448),(882,261.3,226)),
        ((910,4),(1002,-260),point(2,0)))
    return [spiral+north[1:],west,south,[point(2,299,0,-DROP),END]]

def branch(i,k):
    pts=[]
    for j in range(25):
        t=j/24
        s=sin(pi*t)**2
        # On the last fork both paths cross the cargo. The lower
        # crossing stays above the troughs, the upper clears both.
        if i==2:
            v=k*20*cos(pi*t)
            h=-DROP*t+(27 if k==1 else 11)*s
        else:
            v=k*(20+(36 if k==-1 and i==0 else 23 if i==1 else 0)*s)
            h=-DROP*t+(-12 if i==1 else 6 if k<0 else 0)*s
        pts.append(point(i,40+142*t,v,h))
    return pts

def stop(i,u,v=0,n=18):
    x,_,z=point(i,u,v)
    return halt(x,z,n)

def stage(i,wrong=False,skip=False):
    good=STATIONS[i][-1]
    k=-good if wrong else good
    lane=-k if i==2 else k
    seq=[stop(i,18)]
    if i==1 and not skip:
        seq.extend([stop(i,27,6*k),stop(i,65,6*k,26),stop(i,25,6*k)])
    seq.extend([stop(i,28,20*lane)]+follow(branch(i,lane))+[stop(i,195,20*k)])
    if wrong:seq.extend([stop(i,205,20*k,100)])
    seq.append(stop(i,203,0,42))
    return seq

def drive(wrong=(),skip=(),alt=False,resume=0):
    p=[]
    for i,line in enumerate(circuit()):
        if i<resume:continue
        if resume and i==resume:
            p+=[halt(139.08,-150)]+follow(bypass(i))
        else:
            if i==1:p.append(stop(0,236,0,14))
            p+=follow(south_road(line,alt) if i==2 else line)
        if i<3:p+=stage(i,i in wrong,i in skip)
    return p

@register('skyway')
def build_sky(l,sec,part,piece,t):
    assert dist((t.p[0],t.h,t.p[1]),PORT)<.001 and t.d==(-1,0)
    flat_port(l.floors,t.p,t.d,5)
    l.sky_entry=len(l.points)
    l.points.extend(drive())
    l.sky_end=len(l.points)
    for i,line in enumerate(circuit()[:3]):
        if i==2:
            for a,b,_ in SPLITS:
                x,y,z=south_road(line,False if a==28 else True)[(a+b)//2]
                l.elements.append(('P_Extra_Point',sec,[x,y+2,z]))
        for x,y,z in [line[len(line)//2]]:
            l.elements.append(('P_Extra_Life',sec,[x,y+2,z]))
    t.p=(END[0],END[2])
    t.h=END[1]
    t.free_port=None
    t.d=(-1,0)
    t.slope=0
    t.floor='road'
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)
    l.has_phase2b_vertical=True

def path(m,trim,line,width,metal,wood=False,ends=None,guard=False,vertical=False):
    # One cross section per sample. Both faces at a join use identical
    # positions. Make the very first and last cuts normal to the X axis.
    profiles=[]
    for j,(x,y,z) in enumerate(line):
        a=line[max(0,j-1)]
        b=line[min(len(line)-1,j+1)]
        dx,dz=b[0]-a[0],b[2]-a[2]
        if j in (0,len(line)-1):
            if vertical:dx=0
            else:dz=0
        n=hypot(dx,dz)
        w=width
        if ends:
            w=min(w,ends[0]+j*2,ends[1]+(len(line)-1-j)*2)
        profiles.append((x,y,z,-dz/n,dx/n,w/2))
    def side(k,off=0,h=0):
        return [(x+k*u*(w+off),y+h,z+k*v*(w+off)) for x,y,z,u,v,w in profiles]
    spans=list(zip(side(-1),side(1)))
    if width==14 and len(line)>190:
        last=0
        for a,b,_ in SPLITS:
            ribbon(m,spans[last:a+1])
            for k in (-1,1):
                lane=split(line,a,b,k)
                ribbon(m,lane,'Floor_Wood' if k>0 else 'Floor_Top_Boderless')
                for edge in zip(*lane):
                    trim.sweep('Gold' if k>0 else 'Aged',[(x,y+.03,z) for x,y,z in edge],
                        [(-.055,-.17),(.055,-.17),(.055,.17),(-.055,.17)],reference=(0,1,0))
            x,y,z=line[(a+b)//2]
            trim.cylinder('Iron',(x,y-50,z),(x,y-2,z),4,9,20)
            for h,r in [(-13,12),(-8,11),(-3,10)]:
                trim.ring_prism('Brass',y+h,y+h+1,8,r,36,center=(x,z))
            last=b
        ribbon(m,spans[last:])
        for k in (-1,1):
            for a,b in [(0,28),(64,154),(190,len(line)-1)]:
                trim.sweep('Brass',side(k,-.22,.03)[a:b+1],
                    [(-.05,-.16),(.05,-.16),(.05,.16),(-.05,.16)],reference=(0,1,0))
        return
    ribbon(m,spans,'Floor_Wood' if wood else 'Floor_Top_Boderless')
    for k in (-1,1):
        if guard:
            ribbon(m,list(zip(side(k,-.42,.56),side(k,0,.56))),'Floor_Side',.63)
        trim.sweep(metal,side(k,-.22,.59 if guard else .024),
            [(-.05,-.16),(.05,-.16),(.05,.16),(-.05,.16)],reference=(0,1,0))
        for x,y,z in side(k,-.5)[4:-1:7]:
            trim.cylinder('Iron',(x,y-17,z),(x,y-1,z),.41,.76,10)
            trim.cylinder(metal,(x,y-4,z),(x,y-3,z),.96,sides=10)

def ident(i,s):return 'Cloud'+str(i+1)+s

def cast(route,put):
    spec=next(s for s in route['scripts'] if s['id']=='West')
    spec['skyway']=True
    m,trim,ink=Mesh(),Mesh(),Mesh()
    for i,line in enumerate(circuit()):
        rail=Mesh()
        if i==1:
            harp(m,rail,line,put)
            put('SkyHarpFrame',rail,[0,0,0])
            continue
        path(m,rail,line,[12,11,14,5][i],['Brass','Aged','Brass','Gold'][i],
             ends=(5,12) if not i else None,guard=i<3)
        put('SkyRail'+str(i),rail,[0,0,0])
    hub(m,trim,ink,spec,put)
    for i,(x,h,z,d,good) in enumerate(STATIONS):
        def add(s,mesh,p,solid=False):
            name=ident(i,s)
            spec['origins'][name]=list(p)
            if solid:spec['decks'].append(name)
            put(name,mesh,p)
        def ring(s,u,v,y,color):
            r=Mesh()
            r.ring_prism(color,-1.98,-1.91,3.75,4.48,40)
            add(s,r,point(i,u,v,y+2))
        def mark(u,v,y,dx,dz,color='Gold'):
            a,b,c=point(i,u,v,y)
            arrow(ink,color,a,c,d*dx,dz,1.42,b)
        for u,w,dy in [(20,40,0),(203,42,-DROP)]:
            a,b,c=point(i,u,0,dy)
            slab(m,a,b,c,w,56)
            trim.cylinder('Iron',(a,b-41,c),(a,b-2,c),4,9,24)
            trim.cylinder('Brass',(a,b-8,c),(a,b-6,c),10,sides=24)
            rose(ink,a,c,b,6,16)
        mark(10,0,0,1,0)
        mark(212,0,-DROP,1,0)
        # The requested tally appears on the approach and on one fork.
        # The final station swaps banks. Read the colour across the flyover.
        def tally(u,v,n,color):
            for j in range(n):
                a,b,c=point(i,u,v+(j-(n-1)/2)*1.48)
                ink.box(color,(a,b+.05,c),(1.62,.042,.44))
        tally(4,0,i+1,'Gold')
        for k,tag in [(-1,'N'),(1,'S')]:
            lane=-k if i==2 else k
            color='Gold' if k==good else 'Aged'
            v=20*lane
            tally(17,v,i+1 if k==good else (i+1)%3+1,color)
            mark(36,v,0,1,0,color)
            path(m,trim,branch(i,lane),8 if k==good else 12,color,k==good)
            if i!=1:ring('Key'+tag,28,v,0,color)
            mark(192,20*k,-DROP,0,-k,color)
            if k!=good:
                ring('Return',205,20*k,-DROP,'Oxide')
                mark(205,20*k,-DROP,0,-k,'Gold')
            # Enclosed inclined rails. B has a flat push-in pocket with a lip.
            heights=[(40,0),(52,0),(56,.45),(60,.45),(64,0)] if i==1 else [(40,0)]
            heights.extend([(162,-DROP),(182,-DROP)])
            def edge(off,rise=0):
                return [point(i,u,6*k+off,dy+rise) for u,dy in heights]
            ribbon(m,list(zip(edge(-5),edge(5))),'Floor_Wood')
            for side in [-4.3,4.3]:
                ribbon(m,list(zip(edge(side-.55,3.55),edge(side+.55,3.55))),'Floor_Side',3.62)
                trim.sweep(color,edge(side,3.58),[(-.06,-.4),(.06,-.4),(.06,.4),(-.06,.4)],reference=(0,1,0))
            m.box('Iron',point(i,181,6*k,3-DROP),(.85,3,5))
            ring('Cup'+tag,177,6*k,-DROP,color)
            if i==1:
                add('Orb'+tag,sphere(),point(i,49,6*k,2.28),True)
                mark(34,6*k,0,1,0,color)
        if i!=1:add('Orb',sphere(),point(i,46,0,3.3),True)
        gate=Mesh()
        gate.box('Iron',(0,0,0),(.8,2.65,8))
        for dy in (-2,2):gate.box('Brass',(0,dy,0),(.9,.22,8.15))
        for k in range(-1,2):gate.box('Oxide',(0,0,4*k),(.92,1.78,.45))
        add('Gate',gate,point(i,223,0,2.65-DROP),True)
        put(ident(i,'Turret'),wheel(26,36,i==1),point(i,203,0,-DROP-12))
    for j in range(3):
        leaf=Mesh()
        slab(leaf,0,0,0,25,10,'Floor_Wood')
        add('Leaf'+str(j),leaf,point(2,236.5+25*j,0,-DROP-24),True)
    put('SkyFloor',m,[0,0,0],'floor')
    put('SkyTrims',trim,[0,0,0])
    put('SkyDials',ink,[0,0,0])

def script(plan,graph,start,origins,node,ref,link,event,physics,pose,elevate,move,poll):
    from ballance.core.behavior_graph import type_guid,op_guid
    cell=node('Get Cell','Watch for CP5',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    here=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Sky circuit',
        (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Sector six',6))
    enter=node('Binary Switch','Unlock the sky circuit')
    plan.wire(here,(enter,'input_param:Condition'))
    link(start,cell,delay=75)
    link((cell,'output:Found'),enter)
    link((enter,'output:False'),cell,delay=15)
    live=enter,'output:True'
    for i in range(3):
        live=physics(live,ident(i,'Gate'))
    for i,(*_,good) in enumerate(STATIONS):
        def key(s):return ident(i,s)
        def emit(src,s):return event(src,'Sky_'+str(i+1)+s)
        if i==1:
            # The first marble in a cup wins. Rolling the second one
            # later cannot issue another delivery.
            for side in 'NS':live=physics(live,key('Orb'+side),'rolling',.85)
            choices=poll(live,key('OrbN'),key('CupN'),5,key('CupS'),key('OrbS'))
        else:choices=poll(live,'Ball_Wood',key('KeyN'),5,key('KeyS'))
        joined=node('Identity','Freight seated '+str(i),**{'pIn 0':'1.0'})
        for src,k,tag in zip(choices,(-1,1),'NS'):
            orb=key('Orb'+(tag if i==1 else ''))
            if i!=1:
                src=emit(src,'Release'+tag)
                src=move(src,[orb],origins[orb],point(i,46,k*6,1.45),520,False)
                src=poll(physics(src,orb,'rolling',.85),orb,key('Cup'+tag),5)
            src=physics(src,orb,'remove')
            cup=point(i,177,6*k,2.25-DROP)
            src=pose(src,orb,cup)
            if k!=good:
                src=emit(src,'Miss')
                src=poll(src,'Ball_Wood',key('Return'),5)
                src=emit(src,'Hoist')
                high=point(i,177,6*k,9-DROP)
                over=point(i,177,6*good,9-DROP)
                src=move(src,[orb],cup,high,360,False)
                src=move(src,[orb],high,over,670,False)
                src=move(src,[orb],over,point(i,177,6*good,2.25-DROP),360,False)
            link(src,joined)
        live=emit((joined,'output:Out'),'Dock')
        if i<2:
            spur=key('Spur')
            physics(elevate(live,spur,20,1050),spur)
        if i==2:
            for j in range(3):
                leaf=key('Leaf'+str(j))
                live=physics(elevate(live,leaf,24,540),leaf)
            live=event(live,'Sky_Return')
        gate=key('Gate')
        live=elevate(physics(live,gate,'remove'),gate,-9,510)
