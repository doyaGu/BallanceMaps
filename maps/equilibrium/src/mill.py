"""Optional first balance. One physical model remembers six independent repairs."""
from math import cos,sin,pi,hypot,dist
from course import register,flat_port
from vault import H

def halt(x,z,frames=24):return [x,z,-320,frames]
from skyway import curve,path
from tide import Mesh,slab,ribbon,follow
from ornament import arrow,rose,wheel

T=-155.7
L=-249.7
X=-619.92
WOOD='Floor_Wood'
# Each early repair has an equivalent socket below the clock. One pair
# drives one part, even when the player revisits both ends of the linkage.
OLD=[(41,-15.5,36),(-436,-.7,-91),(452,-.7,178),
     (212,-36.7,-503),(-51,-32.7,600),(-75,-65.7,282)]
SOCKETS='BCEIKM'
ROOMS={chr(65+3*j+i):(-600+70*i,286+j*70) for j in range(5) for i in range(3)}
LINKS='AB AD DG GH HE EF FC FI IL LK KH GJ JM MN NO OL'.split()
BOW={'AD':(-6,3),'EF':(5,4),'IL':(-7,-4),'JM':(7,-3),'NO':(6,4)}
HEIGHT={'B':-6,'D':-7,'E':6,'K':-8,'L':-11,'M':-5,'N':-9,'O':-14}

def room(k):
    x,z=ROOMS[k]
    return x,L+HEIGHT.get(k,0),z

def aisle(pair):
    a,h,b=room(pair[0])
    u,y,v=room(pair[1])
    dx,dz=(u-a)/70,(v-b)/70
    bend,lift=BOW.get(pair,(0,0))
    line=[]
    for i in range(11):
        s=sin(i*pi/10)**2
        n=12+4.6*i
        line.append((a+dx*n-dz*bend*s,h+(y-h)*i/10+lift*s,b+dz*n+dx*bend*s))
    return line

def window():
    return curve((-526,H,-64),((-526,12),(-458,12),(-449,-207.7,84)),
                 ((-440,156),(-460,181),(-460,L,274)))

def express():
    return curve((X,T,270),((X,378),(-844,222),(-834,-205.7,329)),
                 ((-824,436),(-670,316),(-670,L,414)))

def gallery():
    return curve((-810,L,578),((-810,674),(-944,616),(-925,-235.7,418)),
                 ((-906,220),(-805,173),(-849,-213.7,0)),
                 ((-893,-173),(-614,-239),(-614,H,-76)))

def plunge():
    return [halt(-587,-70),[-587,-49],halt(-587,-22),halt(-600,-22),
            [-600,7],halt(-600,39),]+follow(chute())+[halt(-600,286)]

def chute():
    return curve((-600,L,64),((-600,138),(-656,189),(-600,L,274)))

def walk(order):
    result=[]
    for i,k in enumerate(order):
        if i:
            pair=order[i-1:i+1]
            line=aisle(pair) if pair in LINKS else aisle(pair[::-1])[::-1]
            assert pair in LINKS or pair[::-1] in LINKS
            result+=follow(line)
        result.append(halt(*ROOMS[k],34 if k in SOCKETS else 12))
    return result

def tour(entry='window',leave=False):
    if entry=='direct':
        return [halt(X,210)]+follow(express())+[halt(-670,426)]
    down=plunge() if entry=='drop' else [halt(-526,-70)]+follow(window())
    if leave:
        return down+walk('ADGHEFC' if entry=='drop' else 'CFEFC')+follow(window()[::-1])+[halt(-526,-70)]
    order='ABADGHEFCFILKHGJMJG' if entry=='drop' else 'CFEHKLILONMJGDABADG'
    return down+walk(order)+[halt(-670,426)]

def lever():
    return [halt(-708,426,46),halt(-670,426,70),halt(-670,496),halt(-810,496),
            halt(-810,458,46),halt(-810,496,90),halt(-810,566)]

def overlook():
    return follow(gallery())+[halt(-614,-70)]

@register('origin')
def layout(l,sec,part,piece,t):
    assert sec==4 and dist((t.p[0],t.h,t.p[1]),(X+15,T,210))<.001
    flat_port(l.floors,t.p,t.d,5)
    l.scale_entry=len(l.points)
    t.p=(X-15,210)
    t.free_port=None
    t.floor='road'
    t.slope=0
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)
    l.points.append([X-15,210])
    for x,h,z in [room('A'),room('C'),(-810,L,566)]:
        l.elements.append(('P_Extra_Life',sec,[x,h+2,z]))
    for x,h,z in [room('N'),room('B'),gallery()[len(gallery())//2]]:
        l.elements.append(('P_Extra_Point',sec,[x,h+2,z]))

def model(i):
    piece=Mesh()
    # Local origins are all on the same axis. In the assembled position
    # the post carries two short arms and a pair of suspended pans.
    if i==0:
        piece.box(WOOD,(0,-2.7,0),(3,.38,1.9))
        piece.cylinder('Brass',(0,-2.35,0),(0,-.1,0),.8,.56,12)
    elif i==1:
        piece.cylinder('Iron',(0,0,-1.9),(0,0,1.9),1.13,sides=16)
        piece.cylinder('Gold',(0,0,-2),(0,0,2),.64,sides=12)
    elif i<4:
        s=1 if i==2 else -1
        piece.box(WOOD,(s*5,0,0),(4.1,.57,.68))
        for j in range(1,5):
            piece.box('Gold',(s*2*j,.61,0),(.12,.07,.71))
    else:
        x=8 if i==4 else -8
        for k in (-1,1):
            piece.cylinder('Brass',(x,0,k*.67),(x,-2.7,k*1.67),.092,sides=8)
        piece.cylinder('Aged',(x,-3.1,0),(x,-2.7,0),1.7,2.15,18)
        piece.cylinder('Gold',(x,-2.67,0),(x,-2.16,0),1.13,sides=16)
    return piece

def cast(route,put):
    spec=next(q for q in route['scripts'] if q['id']=='West')
    spec['origin']=True
    def add(name,mesh,p,solid=False):
        spec['origins'][name]=list(p)
        if solid:spec['decks'].append(name)
        put(name,mesh,p)
    def deck(name,p,w,d):
        m=Mesh()
        slab(m,0,0,0,w,d,WOOD)
        add(name,m,p,True)
    def plate(name,x,y,z,i):
        face=Mesh()
        face.ring_prism('Aged',-1.986,-1.92,3.49,4.06,32)
        face.ring_prism('Brass',-1.987,-1.93,2.95,3.17,32)
        for j in range(i+1):
            a=(j-i/2)*.81
            face.box('Gold',(a,-1.94,0),(.21,.047,1.25))
        add(name,face,[x,y+2,z])
    def mark(name,x,y,z):
        m=Mesh()
        m.ring_prism('Gold',-1.981,-1.93,2,2.62,32)
        add(name,m,[x,y+2,z])
    m,ink,frame=Mesh(),Mesh(),Mesh()
    def arrow_at(x,y,z,dx,dz,mat='Gold'):
        arrow(ink,mat,x,z,dx,dz,1.21,y)
    # The original entry remains straight, with the model on its north rim.
    slab(m,X,T,210,30,40)
    rose(ink,X,210,T,5,16)
    arrow_at(X-10,T,210,-1,0)
    arrow_at(X,T,222,0,1,'Aged')
    base=(X,T+3.1,196)
    frame.box(WOOD,(X,T-.72,196),(12,.7,4))
    datum=Mesh()
    datum.ring_prism('Brass',-3.09,-3.03,3.22,3.71,36)
    add('MillDatum',datum,base)
    for i,key in enumerate(SOCKETS):
        j=str(i)
        plate('MillOld'+j,*OLD[i],i)
        plate('MillCopy'+j,*room(key),i)
        add('MillPiece'+j,model(i),[X,T-9,196])
        # A witness moves up into both of the socket grooves on repair.
        for prefix,p in [('Old',OLD[i]),('Copy',room(key))]:
            x,y,z=p
            r=Mesh()
            r.ring_prism('Beacon',0,.08,3.55,4.01,32)
            add('Lit'+prefix+j,r,[x,y-1,z])
    # Two auxiliary balancing tests above the eastern and southern galleries.
    for a,b,w in [((-80,-36.7,600),(-60,-32.7,600),6),
                  ((-75,-60.7,245),(-75,-65.7,273),7)]:
        path(m,frame,[a,b],w,'Brass',wood=True,vertical=a[0]==b[0])
    for x,y,z in OLD[-2:]:slab(m,x,y,z,18,18,WOOD)
    for x,y,z,dx,dz in [(34,-15.5,36,1,0),(-436,-.7,-100,0,1),
                         (461,-.7,178,-1,0),(201,-36.7,-503,1,0),
                         (-83,-36.7,600,1,0),(-75,-60.7,242,0,1)]:
        arrow_at(x,y,z,dx,dz,'Brass')
    # The side window is bidirectional and never gated. It returns to
    # the original clock level upstream of both main-path interlocks.
    path(m,frame,window(),11,'Aged',wood=True,guard=True,vertical=True)
    path(m,frame,express(),10,'Gold',wood=True,guard=True,vertical=True)
    deck('MillRamp',[X,T-24,250],10,40)
    # Two deliberate falls; the first shelf points sideways to the next lip.
    slab(m,-587,H,-55.5,10,17,WOOD)
    slab(m,-593.5,-211.7,-24,38,46,WOOD)
    slab(m,-600,-211.7,4.5,10,11,WOOD)
    slab(m,-600,L,37,26,54,WOOD)
    path(m,frame,chute(),
         10,'Aged',wood=True,vertical=True)
    for x,y,z,dx,dz in [(-526,H,-66,0,1),(-587,H,-53,0,1),
            (-587,-211.7,-13,-1,0),(-600,-211.7,4,0,1),(-600,L,48,0,1)]:
        arrow_at(x,y,z,dx,dz)
    for i,(x,y,z) in enumerate([(-587,-211.7,-22),(-600,L,39)]):
        rose(ink,x,z,y,6,16)
    for k in ROOMS:
        x,h,z=room(k)
        slab(m,x,h,z,24,24,WOOD)
        if k=='G':
            # A physical miniature of the aisles. The player can read
            # unfinished copper sockets at the one bridge that needs them.
            from ornament import segment
            def chart(k):
                a,b=ROOMS[k]
                return x+(a+530)/17.5,z+(b-426)/17.5
            for a,b in LINKS:
                u,v=chart(a)
                r,s=chart(b)
                segment(ink,'Iron',u,v,r-u,s-v,.27,h+.032,.022)
            for key in ROOMS:
                u,v=chart(key)
                if key in SOCKETS:
                    ink.ring_prism('Brass',h+.06,h+.095,.73,1.33,24,center=(u,v))
                    lit=Mesh()
                    lit.cylinder('Beacon',(0,0,0),(0,.079,0),.68,sides=18)
                    add('LitMap'+str(SOCKETS.index(key)),lit,(u,h-1,v))
                else:
                    ink.cylinder('Oxide' if key=='G' else 'Aged',(u,h+.06,v),(u,h+.12,v),.86,sides=12)
        elif k not in SOCKETS:
            if k in 'ADJ':rose(ink,x,z,h,5.4,16)
            elif k in 'FH':
                for d in (-1,1):
                    ink.box('Aged',(x+d*3.6,h+.036,z),(.38,.027,4.5),0)
                    ink.box('Brass',(x,h+.036,z+d*4.12),(3.17,.027,.38),0)
            else:
                for j in range(3):
                    ink.ring_prism('Brass' if j==1 else 'Iron',h+.01,h+.063,2.4+j,2.8+j,32,center=(x,z))
        # Paired stanchions outside the walking line frame each cul-de-sac.
        if k in SOCKETS:
            for d in (-1,1):
                a,b=x+9*d,z+9*d
                frame.cylinder(WOOD,(a,h-1.2,b),(a,h+2.82,b),1.12,.96,12)
                frame.cylinder('Gold',(a,h+2.82,b),(a,h+3.27,b),1.14,sides=12)
                frame.cylinder('Iron',(a,h+3.27,b),(a,h+3.75,b),.99,.33,12)
        if k in 'BGM':
            put('BenchWheel'+k,wheel(17,24,True),[x,h-6,z])
        for d in (-1,1):
            frame.cylinder(WOOD,(x+9*d,h-17,z+9*d),(x+9*d,h-1,z+9*d),1.26,sides=10)
            frame.cylinder('Brass',(x+9*d,h-4,z+9*d),(x+9*d,h-3.2,z+9*d),1.46,sides=12)
    for pair in LINKS:
        narrow=pair in ('KH','IL','AB','HE')
        vertical=ROOMS[pair[0]][0]==ROOMS[pair[1]][0]
        path(m,frame,aisle(pair),6.5 if narrow else 10,'Gold' if narrow else 'Aged',
             wood=True,vertical=vertical)
        if pair in ('MN','NO','OL','JM','DG','GH'):
            line=aisle(pair)
            def truss(p,h):return p[0],p[1]+h,p[2]
            frame.sweep('Iron',[truss(p,-7.5) for p in line],
                        [(.61*cos(i*pi/4),.61*sin(i*pi/4)) for i in range(8)],reference=(0,1,0))
            for a,b in zip(line,line[1:]):
                frame.cylinder(WOOD,truss(a,-7.5),truss(b,-1.75),.57,sides=8)
        for k,t in zip(pair,(1,-1)):
            x,y,z=room(k)
            dx=(ROOMS[pair[1]][0]-ROOMS[pair[0]][0])*t/70
            dz=(ROOMS[pair[1]][1]-ROOMS[pair[0]][1])*t/70
            if pair=='FC' or pair=='HE' or pair=='GH':
                arrow_at(x+dx*8,y,z+dz*8,dx,dz,'Aged')
    # Two different entry faces meet the main bench. The low-side gap
    # only closes when the entire model has actually reached its datum.
    for x,z in [(-670,426),(-670,496),(-810,496),(-810,566)]:
        slab(m,x,L,z,24,24,WOOD)
        rose(ink,x,z,L,4.6,16)
    arrow_at(-608,L,426,-1,0)
    deck('MillLink',[-635,L-24,426],46,10)
    slab(m,-670,L,461,10,46,WOOD)
    deck('MillYard',[-740,L,496],116,10)
    deck('MillDoor',[-810,L-24,531],10,46)
    # A mortised yoke and a through pin move with the wooden yard.
    beam=Mesh()
    for k in (-1,1):
        beam.box('Iron',(0,-1,5*k),(57.9,.91,.17))
        for a in range(-50,51,10):
            beam.box('Brass',(a,.04,4.53*k),(.28,.048,.38))
    add('MillBands',beam,[-740,L,496])
    frame.cylinder('Brass',(-740,L-1,488),(-740,L-1,504),2.2,sides=18)
    for k in (-1,1):
        frame.cylinder(WOOD,(-740,L-33,496+k*7),(-740,L-1,496+k*7),2.9,1.6,12)
    for n,x,z,vertical in [('Log',-670,426,False),('Peg',-810,496,True)]:
        # Local u points away from the player, across the lip and down
        # a captive trough. Only the physical roller can seat a catch.
        def xyz(u,v,h):
            return (x+v,L+h,z-u) if vertical else (x-u,L+h,z+v)
        lip=[(12,0),(28,0),(32,.38),(35,.38),(39,0),(58,-5),(70,-5)]
        def section(v,dy):return [xyz(u,v,h+dy) for u,h in lip]
        ribbon(m,list(zip(section(-5,0),section(5,0))),WOOD)
        for k in (-1,1):
            ribbon(m,list(zip(section(3.2*k,3.5),section(4.3*k,3.5))),'Floor_Side',3.6)
            frame.sweep('Brass',section(3.75*k,3.55),[(-.05,-.4),(.05,-.4),(.05,.4),(-.05,.4)],reference=(0,1,0))
        m.box('Iron',xyz(69,0,-2),(5,3,.8) if vertical else (.8,3,5))
        drum=Mesh()
        def axis(v):return (v,0,0) if vertical else (0,0,v)
        drum.cylinder(WOOD,axis(-2.56),axis(2.56),2.14,sides=28)
        for k in (-1,1):
            drum.cylinder('Brass',axis(2.05*k),axis(2.63*k),2.21,sides=24)
        add('Mill'+n,drum,xyz(22,0,2.24),True)
        mark(n+'Cup',*xyz(65,0,-5))
        arrow_at(*xyz(8,0,0),0 if vertical else -1,-1 if vertical else 0)
    # A positive stop at the low end stays solid during the stroke.
    shoe=Mesh()
    shoe.box('Oxide',(0,0,0),(.67,2.4,5.4))
    for dz in (-4,0,4):shoe.box('Brass',(0,0,dz),(.73,2.48,.31))
    add('MillShoe',shoe,[-680.9,L+2.4,496],True)
    # The hoist is offset to the far side of the return walk. The rim
    # turns about the axle as the descending counterweight takes up slack.
    drum=Mesh()
    for i in range(8):
        a=i*pi/4
        drum.cylinder('Brass',(.64*cos(a),.64*sin(a),0),(3.65*cos(a),3.65*sin(a),0),.22,sides=8)
    for k in (-1,1):
        arc=[(3.66*cos(a*pi/16),3.66*sin(a*pi/16),.43*k) for a in range(33)]
        drum.sweep(WOOD,arc,[(-.22,-.22),(.22,-.22),(.22,.22),(-.22,.22)],reference=(0,0,1))
    drum.cylinder('Gold',(0,0,-1.3),(0,0,1.3),.93,sides=18)
    add('MillWinch',drum,[-821,L+9,531])
    frame.cylinder(WOOD,(-821,L-39,529),(-821,L+10,529),1.18,sides=14)
    frame.cylinder('Iron',(-821,L+9,528),(-821,L+9,532.8),.51,sides=10)
    for dx in (-3.66,3.66):
        frame.cylinder('Aged',(-821+dx,L-28,531),(-821+dx,L+9,531),.19,sides=8)
    weight=Mesh()
    weight.cylinder('Iron',(0,-3,0),(0,3,0),1.96,1.26,12)
    for h in (-2,1):weight.cylinder('Brass',(0,h,0),(0,h+.5,0),2,sides=12)
    add('MillWeight',weight,[-824.66,L+2,531])
    bridle=Mesh()
    bridle.box('Brass',(-5.95,-.86,0),(1.62,.55,.48))
    bridle.box('Iron',(-7.34,-.86,0),(.53,.95,.92))
    add('MillBridle',bridle,[-810,L-24,531])
    # The scenic route returns to the north face of the dial. Both
    # thresholds are guarded until the second roller pulls the pin.
    path(m,frame,gallery(),13,'Gold',wood=True,guard=True,vertical=True)
    bolt=Mesh()
    bolt.box(WOOD,(0,0,0),(7,2.8,.76))
    for h in (-2,2):bolt.box('Brass',(0,h,0),(7.12,.23,.84))
    add('MillStop',bolt,[-614,H+2.8,-78],True)
    import patina
    patina.cast(put,OLD)
    put('MillDeck',m,[0,0,0],'floor')
    put('MillMarks',ink,[0,0,0])
    put('MillTimber',frame,[0,0,0])

def script(plan,graph,start,node,link,event,physics,pose,elevate,move,poll,origins):
    from ballance.core.behavior_graph import type_guid,op_guid
    def identity(label):return node('Identity',label,**{'pIn 0':'1.0'})
    arm=identity('Awake')
    link(start,arm,delay=90)
    for i in range(6):
        j=str(i)
        hits=poll((arm,'output:Out'),'Ball_Wood','MillOld'+j,4.25,'MillCopy'+j)
        once=identity('Join both routes '+j)
        for hit in hits:link(hit,once)
        src=event((once,'output:Out'),'Mill_Repair'+str(i+1))
        for prefix in ('Old','Copy','Map'):elevate(src,'Lit'+prefix+j,1.11,430)
        elevate(src,'MillPiece'+j,12.1,890)
    cell=node('Get Cell','Watch the old works',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    active=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'In the vault',
        (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Old works',4))
    switch=node('Binary Switch','CP3 live')
    plan.wire(active,(switch,'input_param:Condition'))
    link(start,cell,delay=85)
    link((cell,'output:Found'),switch)
    link((switch,'output:False'),cell,delay=14)
    src=physics((switch,'output:True'),'MillStop')
    src=physics(src,'MillShoe')
    src=move(src,['MillYard','MillBands'],[0,1,0],[.145,1,0],750)
    # No integer counters. A completed model proves that all six
    # individual repairs have latched, in any order, including on respawn.
    for i in range(6):src=poll(src,'MillPiece'+str(i),'MillDatum',.17)
    src=event(src,'Mill_Assembled')
    physics(elevate(src,'MillRamp',24,1120),'MillRamp')
    src=physics(elevate(src,'MillLink',24,1120),'MillLink')
    src=physics(src,'MillLog','rolling',.9)
    src=event(poll(src,'MillLog','LogCup',3.5),'Mill_Log')
    src=physics(src,'MillLog','remove')
    src=physics(pose(src,'MillLog',origins['LogCup']),'MillLog')
    src=move(src,['MillYard','MillBands'],[.145,1,0],[0,1,0],1620)
    src=event(physics(src,'MillYard'),'Mill_Balanced')
    elevate(physics(src,'MillShoe','remove'),'MillShoe',-7,460)
    src=physics(src,'MillPeg','rolling',.9)
    src=event(poll(src,'MillPeg','PegCup',3.5),'Mill_Peg')
    src=physics(src,'MillPeg','remove')
    src=physics(pose(src,'MillPeg',origins['PegCup']),'MillPeg')
    move(src,['MillWinch'],[0,1,0],[1,.05,0],1300)
    elevate(src,'MillWeight',-24,1300)
    elevate(src,'MillBridle',24,1300)
    elevate(physics(src,'MillStop','remove'),'MillStop',-9,850)
    event(physics(elevate(src,'MillDoor',24,1300),'MillDoor'),'Mill_Return')
