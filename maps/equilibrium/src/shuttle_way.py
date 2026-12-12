"""The shuttle. Momentum can clear the break without a key. Both levels lead west."""
from math import sin,pi,cos
from tide import Mesh,slab,ribbon,LOW,follow,pause
from ornament import arrow,rose,wheel
from skyway import path

LIP=-278
LAND=-289
CATCH=-79.7
BED=-73.7
FIN=-47.7
START=-208
END=-382

def curve(start,end,h,y,bend):
    return [(start+(end-start)*i/20,h+(y-h)*i/20-3.6*sin(pi*i/20)**2,
             97+bend*sin(pi*i/20)**2) for i in range(21)]

def loops():
    return curve(-221,-270,LOW,BED,-9),curve(-296,-369,BED,FIN,-21)

def approach(mode):
    if mode=='flight':return [pause(-382,150)]
    a,b=loops()
    if mode=='bank':
        start=[pause(START,150),pause(START,97)]+follow(a)
    else:
        assert mode=='short'
        start=[pause(-277,150,36),pause(-283,150,35)]
    return start+[pause(-283,97)]+follow(b)+[pause(END,97),pause(END,150)]

def cast(m,spec,put):
    frame,ink=Mesh(),Mesh()
    spec['shuttle']=True
    def passway(line,width,mat='Brass',guard=True):
        path(m,frame,line,width,mat,guard=guard,vertical=line[0][0]==line[-1][0])
    passway([(-165,LOW,150),(-195,LOW,150)],12)
    for x,h in ((START,LOW),(END,FIN)):
        for z in (97,150):
            slab(m,x,h,z,26,26)
            rose(ink,x,z,h,5,16)
        passway([(x,h,137),(x,h,110)],11,'Aged')
    for x,z,y,dx,dz,c in [(START,141,LOW,0,-1,'Aged'),(START,159,LOW,-1,0,'Gold'),
                           (-217,97,LOW,-1,0,'Aged'),(-292,97,BED,-1,0,'Aged'),
                           (END,106,FIN,0,1,'Aged'),(-391,150,FIN,-1,0,'Gold')]:
        arrow(ink,c,x,z,dx,dz,1.42,y)
    # High road: broad run-up, shallow spoon and a bare lip. The last
    # two units are level, so even a slow roll can leave the platform.
    top=[(-221,LOW,150),(-235,-56.7,150),(-243,-56.7,150),
         (-262,-59.7,150),(-268,-59.7,150),(-276,-58.7,150),(LIP,-58.7,150)]
    passway(top,10,'Gold')
    for x in (-238,-265):
        arrow(ink,'Gold',x,150,-1,0,1.32,-56.7 if x==-238 else -59.7)
    for x in (-276.55,-277.45):
        ink.box('Oxide',(x,-58.65,150),(.20,.033,4.38))
    passway([(LAND,-63.7,150),(-308,-63.7,150),(-369,FIN,150)],12,'Gold')
    for x in (-291,-295,-299):arrow(ink,'Gold',x,150,-1,0,1.3,-63.7)
    passway([(-395,FIN,150),(-420,-42.7,150)],12)
    # Bad launches land in a shallow pocket, never an invisible reset.
    slab(m,-283,CATCH,150,42,26,'Floor_Wood')
    for x in (-303.5,-262.5):
        m.box('Floor_Side',(x,CATCH+1.8,150),(.49,1.82,12.98))
    m.box('Floor_Side',(-283,CATCH+1.8,162.5),(20,1.82,.49))
    for x in (-269,-297):
        m.box('Floor_Side',(x,CATCH+1.8,137.5),(6,1.82,.49))
    for z in (144,150,156):arrow(ink,'Aged',-283,z,0,-1,1.5,CATCH)
    passway([(-283,CATCH,137),(-283,BED,110)],12,'Aged')
    slab(m,-283,BED,97,26,26)
    rose(ink,-283,97,BED,5,16)
    for i,line in enumerate(loops()):
        passway(line,12,'Aged')
        x,h,z=line[10]
        put('ShuttleWheel'+str(i),wheel(17+5*i,28,True),[x,h-6,z])
        frame.cylinder('Iron',(x,h-32,z),(x,h-2,z),2,sides=16)
    # Inset pointers at CP2. One shutter drops as each load comes in.
    for key,dx,dz,c in [('West',-1,0,'Brass'),('North',0,-1,'Aged'),('South',0,1,'Gold')]:
        x,z=-150+5.43*dx,150+5.43*dz
        arrow(ink,'Iron',x,z,dx,dz,1.22,LOW)
        tip=Mesh()
        arrow(tip,'Beacon' if key=='South' else c,0,0,dx,dz,1.19,0)
        name='JunctionNeedle'+key
        pos=[x,LOW+(.07 if key!='South' else -1),z]
        spec['origins'][name]=pos
        put(name,tip,pos)
    put('ShuttleMarks',ink,[0,0,0])
    put('ShuttleFrame',frame,[0,0,0])
