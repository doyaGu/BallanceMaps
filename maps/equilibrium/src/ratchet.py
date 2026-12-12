"""A narrow high line over the axle and a wider winding rim."""
from math import sin,cos,pi
from tide import Mesh,ribbon,slab,follow
from ornament import rose,arrow,wheel
from course import flat_port,register
from vault import halt

def bend():
    return [(678-91.08*i/32,11.3+25*i/32,-482-52*sin(pi*i/32)**2) for i in range(33)]

def route(outside=False):
    select=[halt(690,-482)]+follow(bend())+[halt(574.92,-482)] if outside else []
    return [halt(690,-450)]+select+[halt(574.92,-450),[564.92,-450]]

@register('ratchet')
def landing(l,sec,part,piece,t):
    assert abs(t.p[0]-700)<.01 and abs(t.p[1]+450)<.01 and abs(t.h-11.3)<.01
    flat_port(l.floors,t.p,t.d,5)
    l.rim_entry=len(l.points)
    l.points.extend(route())
    l.elements.append(('P_Extra_Life',sec,[632.46,25.8,-534]))
    t.h=36.3
    t.p=(564.92,-450)
    t.free_port=None
    t.floor='road'
    t.slope=0
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)

def cast(put):
    m,f,marks=Mesh(),Mesh(),Mesh()
    for x,y,d in ((690,11.3,-1),(574.92,36.3,1)):
        slab(m,x,y,-450,20,20)
        slab(m,x,y,-465,12,10)
        slab(m,x,y,-482,24,24)
        for z in (-450,-482):rose(marks,x,z,y,4.7,16)
        if d<0:
            arrow(marks,'Gold',x-7,-450,-1,0,1.3,y)
            arrow(marks,'Aged',x,-457,0,-1,1.3,y)
            arrow(marks,'Aged',x-8,-482,-1,0,1.3,y)
        else:
            arrow(marks,'Aged',x,-474,0,1,1.3,y)
        for z in (-450,-482):
            f.cylinder('Iron',(x,y-48,z),(x,y-2,z),2.5,4,16)
            f.cylinder('Brass',(x,y-6,z),(x,y-4,z),5,sides=16)
    line=[(680-95.08*i/10,11.3+25*i/10,-450) for i in range(11)]
    for pts,w,color in [(line,5.2,'Gold'),(bend(),14,'Aged')]:
        ribbon(m,[((x,y,z-w/2),(x,y,z+w/2)) for x,y,z in pts],'Floor_Wood' if w<6 else 'Floor_Top_Boderless')
        for k in (-1,1):
            path=[(x,y,z+k*(w/2-.19)) for x,y,z in pts]
            f.sweep(color,path,[(-.063,-.13),(.063,-.13),(.063,.13),(-.063,.13)],reference=(0,1,0))
            for x,y,z in path[2::5]:
                f.cylinder('Iron',(x,y-13,z),(x,y-1,z),.55,sides=10)
                f.cylinder('Brass',(x,y-4,z),(x,y-2,z),.68,sides=10)
    put('RimFloor',m,[0,0,0],'floor')
    put('RimMarks',marks,[0,0,0])
    put('RimWheel',wheel(49,52),[632.46,5,-489])
    put('RimCage',f,[0,0,0])

def skyline(put,lower=False):
    # Horizontal clock faces sit below the rails, never across the view.
    m=Mesh()
    for i,(x,y,z,r) in enumerate([(306,-202 if lower else -172,-182,72),(540,-118,-193,58),
            (726,-88,-314,109),(460,31,-330,63),(356,89,-209,45)]):
        put('CloudWheel'+str(i),wheel(r,48,i%2==0),[x,y,z])
        m.cylinder('Iron',(x,y-39,z),(x,y-1,z),4,6,16)
        m.ring_prism('Brass',y-4,y-3,r*1.21,r*1.23,96,center=(x,z))
    for x in (432.5,447.5):
        m.cylinder('Aged',(x,-136,-190),(x,-136,-166),.91,sides=12)
        for k in (-1,1):
            z=-178+12*k
            m.cylinder('Iron',(x,-163,z),(x,-132,z),1.3,sides=12)
            m.cylinder('Gold',(x,-133,z),(x,-130.8,z),1.62,sides=12)
            m.cylinder('Iron',(x,-130.98,z),(x,-130.51,z),.84,sides=10)
            m.cylinder('Brass',(x,-149,z),(x,-136,-178+2*k),.46,sides=10)
    put('CloudAxes',m,[0,0,0])
