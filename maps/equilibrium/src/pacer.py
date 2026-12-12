"""A gravity race, with a permanently available outside bend."""
from math import sin,pi
from tide import Mesh,slab,ribbon,sphere,pause,follow
from ornament import arrow,rose,wheel

H=-102.7
B=-94.7
OUT=-85.7

def outer():
    # A broad bypass with a short descent to a reward and a climbing exit.
    return [(x,B+9*i/36-11*sin(pi*i/36)**2,-330-54*sin(pi*i/36)**2)
            for i,x in enumerate(90+130*i/36 for i in range(37))]

def approach(slow=False,empty=False):
    def stop(x,z,hold=18):return [x,z,-190,hold]
    launch=[] if empty else [stop(-65,-280,35),stop(-110,-280,380 if slow else 20)]
    line=[stop(80,-330)]+follow(outer())+[stop(230,-330),stop(230,-300)] if slow else []
    return [stop(-110,-280)]+launch+[stop(-110,-300),[36,-300],stop(80,-300)]+line+[
            stop(230,-300),stop(230,-280),pause(280,-280)]

def cast(m,f,ink,spec,put):
    spec['race']=True
    def install(name,obj,at,physical=False):
        spec['origins'][name]=at
        if physical:spec['decks'].append(name)
        put(name,obj,at)
    def mark(name,x,y,z):
        obj=Mesh()
        obj.ring_prism('Gold',-2+.012,-2+.07,2.5,3.1,48)
        install(name,obj,[x,y+2,z])
    def stop(name,x,y,z,w):
        obj=Mesh()
        obj.box('Oxide',(0,0,0),(.72,2.65,w/2))
        for h in (-1.85,1.85):
            obj.box('Brass',(0,h,0),(.8,.17,w/2+.08))
        install(name,obj,[x,y+2.62,z],True)
    def lane(line,w,mat):
        def section(a):
            return [(x,y,z+a) for x,y,z in line]
        ribbon(m,list(zip(section(-w/2),section(w/2))))
        for k in (-1,1):
            rail=section(k*(w/2-.23))
            f.sweep(mat,rail,[(-.06,-.16),(.06,-.16),(.06,.16),(-.06,.16)],reference=(0,1,0))
            for x,y,z in rail[3::6]:
                f.cylinder('Iron',(x,y-1,z),(x,y-19,z),.56,.29,10)
                f.cylinder(mat,(x,y-2,z),(x,y-2.65,z),.72,sides=10)
    slab(m,-130,H,-280,20,12)
    for z in (-280,-300):
        slab(m,-110,H,z,20,20)
    arrow(ink,'Gold',-110,-288,0,-1,1.2,H)
    arrow(ink,'Brass',-103,-280,1,0,1.15,H)
    arrow(ink,'Aged',-103,-300,1,0,1.18,H)
    # Reverse to the launch pad once the ball crests the lip.
    chute=[(-100,H),(-80,H),(-76,H+.52),(-72,H+.52),(-68,H), (146,H-24),(166,H-24)]
    ribbon(m,[((x,y,-285),(x,y,-275)) for x,y in chute],'Floor_Wood')
    for k in (-1,1):
        z=-280+k*4.12
        ribbon(m,[((x,y+3.1,z-.55),(x,y+3.1,z+.55)) for x,y in chute],'Floor_Side',3.4)
        f.sweep('Brass',[(x,y+3.16,z) for x,y in chute],
                [(-.09,-.46),(.09,-.46),(.09,.46),(-.09,.46)],reference=(0,1,0))
    m.box('Iron',(165,H-21,-280),(.7,3.5,5))
    install('Pacer',sphere(),[-87,H+2.28,-280],True)
    arrow(ink,'Oxide',-85,-280,-1,0,1.22,H)
    mark('RaceStart',-66,H,-280)
    mark('RaceCup',162,H-24,-280)
    mark('RaceLine',36,H+8*136/170,-300)
    ledge=H+8*136/170
    line=[(-100+10*i,H+8*i/17,-300) for i in range(13)]
    lane(line+[(31,ledge,-300),(41,ledge,-300),(70,B,-300)],10,'Aged')
    for x in (31,41):
        for k in (-1,1):
            f.cylinder('Brass',(x,ledge-9,-300+k*5.3),(x,ledge+2,-300+k*5.3),.44,sides=12)
            f.cylinder('Beacon',(x,ledge+2,-300+k*5.3),(x,ledge+3,-300+k*5.3),.51,sides=12)
    stop('StartBolt',-88,H+.55,-300,11)
    slab(m,80,B,-300,20,20)
    slab(m,230,OUT,-300,20,20)
    for x,y in ((80,B),(230,OUT)):
        slab(m,x,y,-315,12,10)
        slab(m,x,y,-330,20,20)
    slab(m,230,OUT,-280,20,20)
    for x,z,y in ((80,-300,B),(230,-300,OUT),(230,-280,OUT)):
        rose(ink,x,z,y,5)
    lane([(90+10*i,B+9*i/13,-300) for i in range(14)],6,'Gold')
    lane(outer(),12,'Aged')
    stop('RaceBolt',94,B+.27,-300,7)
    slab(m,255,OUT,-280,30,12)
    stop('CatchBolt',252,OUT,-280,13)
    for x,z,y,dx,dz in [(80,-307,B,0,-1),(237,-280,OUT,1,0),(230,-293,OUT,0,1)]:
        arrow(ink,'Aged',x,z,dx,dz,1.16,y)
    for x,z,y,r in [(-110,-290,H-8,21),(155,-350,B-20,31),(230,-290,OUT-12,19)]:
        put('RaceGear'+str(abs(x)),wheel(r,32),[x,y,z])
