"""Die cuts and approach marks. Inlays follow individual triangles on banked paths."""
from math import pi,cos,sin,hypot
from tide import Mesh,ribbon
import court,skyway,calibre

def cuts(m,line,width,mode,period=6):
    # Stay inside the first triangle abB of a cross section abBA.
    # Place mirrored ticks in abB and aBA using barycentric coordinates.
    pairs=[]
    for j,(x,y,z) in enumerate(line):
        a,b=line[max(0,j-1)],line[min(len(line)-1,j+1)]
        dx,dz=b[0]-a[0],b[2]-a[2]
        d=hypot(dx,dz)
        pairs.append([(x-k*dz/d,y,z+k*dx/d) for k in (-width/2,width/2)])
    for i in range(4,len(pairs)-4):
        if mode=='split' and any(a<=i<b for a,b,_ in skyway.SPLITS):continue
        warning=mode=='split' and any(a-4<=i<a for a,b,_ in skyway.SPLITS)
        if not warning and i%period:continue
        a,b=pairs[i]
        A,B=pairs[i+1]
        for k in (-1,1):
            p,q,r=(a,A,B) if k<0 else (b,B,a)
            def at(t,s):
                u,v=(t-s,s) if k<0 else (t,s)
                return tuple(x+u*(y-x)+v*(z-x)+(.057 if j==1 else 0)
                             for j,(x,y,z) in enumerate(zip(p,q,r)))
            metal=('Gold' if k>0 else 'Aged') if warning else ('Brass' if i%(2*period) else 'Gold')
            for t in ([.37,.49] if warning else [.41]):
                ribbon(m,[(at(t,.08),at(t+.047,.08)),(at(t+.07,.31 if warning else .202),at(t+.117,.31 if warning else .202))],metal,.044)

def cast(put,old):
    faces=Mesh()
    # A short comb at the approach, repeated on the prototype clock.
    for i,(x,y,z) in enumerate(old):
        for k in (-1,1):
            for j in range(i+1):
                faces.box('Brass',(x+.81*(j-i/2),y+.043,z+(4.53 if i==3 else 4.82)*k),(.18,.025,.34))
    for i,(x,z) in enumerate(calibre.ISLES[:3]):
        h=calibre.H
        for j in range(32):
            a=j*pi/16
            r=7.46
            faces.box('Gold' if j%8==0 else 'Aged',(x+r*cos(a),h+.04,z+r*sin(a)),
                      (.30 if j%8==0 else .19,.027,.11),-j*11.25)
        # A double notch points to the gold detent, independently of
        # the current position of the moving index.
        for d in (-.64,.64):
            faces.box('Gold',(x+(d if i==1 else 9),h+.04,z+(-9 if i==1 else d)),
                      (.46 if i!=1 else .16,.025,.16 if i!=1 else .46))
    for name,count in [('Paper',1),('Wood',2),('Stone',3)]:
        x=court.TRAFO[name]
        for j in range(count):
            faces.box('Brass',(x+1.55*(j-(count-1)/2),court.CROWN+.04,-10),(.45,.028,1.53))
    put('IndexCuts',faces,[0,0,0])
    cloud=Mesh()
    spiral,_,south,_=skyway.circuit()
    cuts(cloud,spiral,12,'spiral',5)
    cuts(cloud,south,14,'split',9)
    put('CloudCuts',cloud,[0,0,0])
    end=Mesh()
    lead,_,inner,outer,bend=court.home()
    for line,width,period in [(lead,11,5),(inner,6,7),(outer,13,7),(bend,12,6),(court.court_way(),12,5)]:
        cuts(end,line,width,'court',period)
    put('CrownCuts',end,[0,0,0])
