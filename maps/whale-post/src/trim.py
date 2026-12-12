from ballance.core.geometry import at
from math import sin,cos,pi,tau,atan2,degrees,hypot
from ballance.kit.sculpt import SculptMesh

def stroke(m,c,x,z,X,Z,y,r=.09):
    m.box(c,((x+X)/2,y,(z+Z)/2),(hypot(x-X,z-Z)/2+.026,.028,r),-degrees(atan2(Z-z,X-x)))
def stamp(m,x,z,y,r,colour,wing=True):
    m.box('Deep',(x,y,z),(r*1.05,.032,r*.72))
    m.box('Pearl',(x,y+.047,z),(r,.026,.67*r))
    for k in (-1,1):
        stroke(m,'Brass',x+k*r,z-r*.64,x,z+.09*r,y+.104,.05*r)
        stroke(m,colour,x+k*r,z+r*.65,x,z-r*.16,y+.119,.07*r)
        if wing:
            for i in range(3):
                dx=1.14+(3-i)*.25
                stroke(m,colour,x+k*1.12*r,z+(.34-.3*i)*r,x+k*dx*r,z+(.54-.33*i)*r,y+.06,.088*r)
    m.cylinder('Brass',(x,y+.15,z),(x,y+.20,z),r*.245,r*.245,12)
    m.cylinder(colour,(x,y+.2,z),(x,y+.234,z),r*.18,r*.18,12)

def arrow(m,c,x,z,dx,dz,y,r=1):
    for k in [-1,1]:
        stroke(m,c,x+k*dz*r-dx*r,z-k*dx*r-dz*r,x,z,y,.215*r)
def sign(sun):
    return 'Scarlet' if sun else 'Ocean'
def badge(m,x,z,y,sun,r=2.35):
    col=sign(sun)
    m.cylinder('Deep',(x,y,z),(x,y+.055,z),r,r,28)
    m.ring_prism('Gilt',y+.04,y+.09,r*.88,r*.96,28,center=(x,z))
    m.cylinder(col,(x,y+.055,z),(x,y+.104,z),r*.85,r*.86,24)
    if sun:
        m.cylinder('Lit',(x,y+.104,z),(x,y+.151,z),r*.36,r*.36,16)
        for i in range(8):
            a=i*tau/8
            stroke(m,'Gilt',x+.46*r*cos(a),z+.46*r*sin(a),x+.69*r*cos(a),z+.69*r*sin(a),y+.14,.085*r)
    else:
        m.cylinder('China',(x,y+.104,z),(x,y+.15,z),r*.6,r*.6,22)
        m.cylinder(col,(x+.19*r,y+.15,z+.14*r),(x+.19*r,y+.17,z+.14*r),r*.51,r*.51,22)
        m.cylinder('Lit',(x+.34*r,y+.181,z+.25*r),(x+.34*r,y+.2,z+.25*r),r*.13,r*.13,5)
def cap(m,x,y,z,h=1,lit='Lit'):
    def part(mat,a,b,r,s=None):m.cylinder(mat,(x,y+a*h,z),(x,y+b*h,z),r*h,(s or r)*h,10)
    part('Deep',0,1.5,.59,.42)
    part('Brass',1.5,1.8,.55)
    part(lit,1.8,3.25,.42)
    part('Deep',3.25,3.53,.57)
    part('Gilt',3.53,4.12,.55,.05)
def saddle(gap,name):
    m=SculptMesh(.17)
    q=gap*.5
    sun=name in ('Dusk','Saffron')
    col=sign(sun) if name in ('Dawn','Dusk','Azure','Saffron') else 'Jacket'
    if name=='Crate':
        stamp(m,0,0,.02,1.65,'Scarlet',False)
        for k in [-1,1]:m.box('Brass',(k*3.3,.044,0),(.15,.04,2.6))
        return m,None
    rail=SculptMesh(.17)
    for k in (-1,1):
        m.box('Deep',(0,-.58,k*4.63),(q-.06,.64,.48))
        m.box('Brass',(0,.092,k*4.33),(q-.1,.075,.12))
        m.box(col,(0,.04,k*3.68),(q-.15,.042,.41))
        for x in [-q+1.25,q-1.25]:
            cap(rail,x,0,k*4.58,.72)
        for x in range(-int(q)+3,int(q)-1,4):
            m.cylinder('Gilt',(x,.07,k*3.65),(x,.13,k*3.65),.18,.15,7)
        for a in (.58,.73):
            arrow(m,'Gilt',k*q*a,0,1,0,.071,1.14)
        for x in (-q*.7,0,q*.7):
            rail.box('Brass',(x,-1.46,k*4.65),(.4,1.44,.31))
            rail.cylinder('Deep',(x,-.72,k*4.75),(x*.77,-4,k*3.9),.3,.17)
    for j in range(-int(q)+2,int(q)-1,3):
        m.box('Chestnut',(j,.016,0),(.033,.014,3.25))
    if name in ('Dawn','Dusk','Azure','Saffron'):
        badge(m,0,0,.075,sun,2.76)
    else:
        m.cylinder('Deep',(0,.019,0),(0,.067,0),3.05,3.05,32)
        m.ring_prism('Brass',.063,.13,2.76,2.89,32)
        stamp(m,0,0,.105,1.25,'Scarlet')
    return m,rail
def fittings(put,l,xyz):
    _,p,d,top=l.ports['Wind']
    m=SculptMesh()
    for k in (-1,1):
        C=sign(k<0)
        for s in (-1,1):
            m.box('Brass',(s*3.2,2.52,k*7),(.814,.045,6.97))
            m.box(C,(s*3.2,2.599,k*7),(.51,.035,6.91))
        m.box('Deep',(0,2.84,k*25),(5,.06,1))
        m.box('Gilt',(0,2.93,k*25),(4.55,.04,.17))
        for a in (-4,4):cap(m,a,2.9,k*25,.86)
    put('Dividers',m,xyz(p,d,top,20),contact=True)
    m=SculptMesh()
    for k in (-1,1):
        C=sign(k<0)
        for z in (5,8,11):arrow(m,C,0,k*z,0,k,.06,1.04)
        badge(m,0,20*k,.04,k<0,3.21)
        for i in (7,11,15):
            arrow(m,C,i,k*20,1,0,.055,1.1)
        badge(m,13,k*13,.037,k<0)
    put('Diverter',m,xyz(p,d,top,20),contact=True)
    _,p,d,top=l.ports['Stamp']
    m=SculptMesh()
    lamps=SculptMesh()
    for k in (-1,1):
        m.box('Chestnut',(30,4.515,k*8.83),(28,.035,6.145))
        m.box('Jacket',(30,4.58,k*8.83),(27.55,.039,5.74))
        m.box('Brass',(30,4.65,k*3.66),(27,.049,.2))
        for x in (4,56):
            cap(lamps,x,4.66,k*4.5,.8)
        for x in (15,45):
            stamp(m,x,k*9.5,4.64,2.36,'Scarlet')
        for x in (22,25,28):arrow(m,'Gilt',x,k*6.2,1,0,4.7,1.2)
        for i in range(12):
            m.cylinder('Gilt',(8+i*4,4.59,k*13.7),(8+i*4,4.72,k*13.7),.16,.13,7)
        m.box('Wine',(35,4.66,k*6.07),(3.73,.07,2.17))
        for a in (-1,0,1):arrow(m,'Lit',35+a*2.4,k*5.8,0,-k,4.77,.77)
    put('DeskLamps',lamps,xyz(p,d,top+.5,0),180,contact=True)
    put('SortingDesk',m,xyz(p,d,top+.5,0),180,contact=True)
    m=SculptMesh()
    for x in (11,15,19):arrow(m,'Brass',x,0,1,0,.049)
    # Match the open throat. Leave the crate's drop path clear.
    for x in (30.7,39.3):
        m.box('Gilt',(x,.055,0),(.13,.045,2.55))
    put('SortArrows',m,xyz(p,d,top,0),180,contact=True)
    _,p,d,top=l.ports['Reply']
    m=SculptMesh()
    for k in (-1,1):
        badge(m,8,k*15,.05,k<0,3.34)
        for i in (6,9.7):arrow(m,sign(k<0),8,k*i,0,k,.071,1.25)
        m.ring_prism('Brass',.025,.086,3.64,3.86,30,center=(17.5,k*15))
    put('ReplyMark',m,xyz(p,d,top,0),contact=True)
    _,p,d,top=l.ports['Launch']
    m=SculptMesh()
    for i in (7.5,10,12.5,15):arrow(m,'Brass',i,0,1,0,.061)
    for i in (5,8):arrow(m,'Jacket',12.5,i,0,1,.062)
    stamp(m,19,6,.039,1.69,'Scarlet')
    put('AirDrop',m,xyz(p,d,top,0),contact=True)
def district(put,l,xyz,route):
    # Vertical end caps under each berth mouth follow the sloping bevel of the area edge.
    caps=SculptMesh()
    for region,dist,r,n in [('Wind',40,20,1),('Gale',0,20,-1),('Delivered',0,15,-1)]:
        _,p,d,y=l.ports[region]
        x=p[0]+dist
        for signum in (-1,1):
            z=p[1]+signum*r
            ends=[(-5,.7),(-2.5,0),(0,0),(2.5,0),(5,.7)]
            for (a,t),(b,v)in zip(ends,ends[1:]):
                caps.quad('Floor_Side',(x,y+t,z+a),(x,y+v,z+b),(x,y-5+v,z+b),(x,y-5+t,z+a),(n,0,0))
    put('QuayWalls',caps,[0,0,0],collision='floor')

    # Air mail stripe, cream stone ribs, lintels, amber windows, and a mail chute
    # along the bottom of each inhabited station. Nothing protrudes onto its road.
    for key,w,d in [('Wind',40,60),('Gale',25,60),('Stamp',60,30),('Launch',25,25),
                    ('Quay',25,25),('Reply',25,55),('Delivered',25,55)]:
        _,p,dir,y=l.ports[key]
        x,z=at(p,dir,w/2)
        if not dir[0]:w,d=d,w
        m=SculptMesh()
        for h,t,c,inset in [(-5.16,.42,'Brass',.11),(-5.84,.93,'Deep',.24),
             (-6.89,1.17,'Pearl',.2),(-7.74,.53,'Chestnut',.73),(-10.72,5.5,'Jacket',1.37),
             (-13.76,.66,'Brass',1.1),(-14.65,1.11,'Deep',1.65)]:
            m.box(c,(0,h,0),(w/2-inset,t*.5,d/2-inset))
        for s in (-1,1):
            for fi in (False,True):
                u,v=(w,d)if fi else(d,w)
                def loc(a,h,b):return (a,h,b*s) if fi else (b*s,h,a)
                count=int(u/4.6)
                for j in range(1,count):
                    a=u*(j/count-.5)
                    def sq(c,center,xx,yy,zz):
                        m.box(c,center,(xx,yy,zz) if fi else (zz,yy,xx))
                    sq('Deep',loc(a,-10.7,v/2-1.33),1.18,1.74,.15)
                    sq('Lit' if j%4 else 'Ocean',loc(a,-10.7,v/2-1.14),.88,1.37,.08)
                    sq('Brass',loc(a,-10.7,v/2-1.03),.078,1.44,.08)
                    sq('Brass',loc(a,-10.28,v/2-1.03),.92,.06,.08)
                for j in range(int(u/3)):
                    a=(j+.5)*3-u*.5
                    sq('Wine' if j%2==0 else 'Jacket',loc(a,-6.92,v/2-.126),.76,.51,.09)
        for a in (-1,1):
            for b in (-1,1):
                post=(a*(w/2-1.26),-5.05,b*(d/2-1.26))
                m.cylinder('Deep',post,(post[0],-14.84,post[2]),1.46,1.25,8)
                m.cylinder('Brass',(post[0],-14,post[2]),(post[0],-15.36,post[2]),1.58,1.28,8)
        put(key+'Depot',m,[x,y,z],contact=True)

    # Two clock turrets flank the central harbor; the animated arms show the wind.
    def tower():
        m=SculptMesh()
        def wall(color,a,b,r,q=None,N=20):
            m.cylinder(color,(0,a,0),(0,b,0),r,q or r,N)
        wall('Colums_beige',-175,-18,5.1,8)
        wall('Deep',-19,-16,9.5,10.4)
        wall('Brass',-16,-14,10.6,10.7)
        wall('Jacket',-14,3,9.8,8.7)
        wall('Gilt',2,3.6,9.45)
        wall('Floor_Side',3.6,14,8.65,8)
        wall('Navy',14,15.5,9.7,10.5)
        wall('Brass',15.5,16.4,10.6)
        for k in range(12):
            a=k*pi/6
            for y,r in [(-12,9.4),(6,8.1)]:
                m.cylinder('Pearl',(r*cos(a),y,r*sin(a)),((r-.34)*cos(a),y+9,(r-.34)*sin(a)),.49,.44)
        wall('Jacket',16.4,18,8.7,7.4)
        wall('Brass',18,18.65,7.8)
        wall('Lit',18.65,26,6.05)
        for k in range(12):
            a=k*pi/6
            m.cylinder('Deep',(6*cos(a),18.63,6*sin(a)),(6*cos(a),26.15,6*sin(a)),.35,.3)
        wall('Deep',26,27.6,8.47,8.82)
        wall('Gilt',27.6,28.2,8.92)
        wall('Ocean',28.2,31,9.38,6)
        wall('Jacket',31,35,6.02,3.2)
        wall('Navy',35,40,3.2,.62)
        wall('Brass',40,46,.76,.26)
        for s in (-1,1):
            m.cylinder('Deep',(0,.2,s*7),(0,.2,s*10.3),7.7,7.7,36)
            m.cylinder('Brass',(0,.2,s*10.3),(0,.2,s*10.92),7.5,7.4,36)
            m.cylinder('Pearl',(0,.2,s*10.92),(0,.2,s*11.05),6.95,6.95,36)
            for k in range(12):
                a=k*tau/12
                m.cylinder('Deep',(5.44*cos(a),.2+5.44*sin(a),s*11.13),
                    (6.42*cos(a),.2+6.42*sin(a),s*11.13),.19,.19,6)
            m.cylinder('Wine',(0,.2,s*11.22),(3.86,1.91,s*11.22),.46,.15,7)
        return m
    for i,(x,y,z)in enumerate([(22,-18,87),(359,-67,305)]):
        put('AirClock'+str(i),tower() if not i else 'AirClock0',[x,y,z])
        m=SculptMesh()
        m.cylinder('Brass',(0,0,-11.6),(0,0,11.6),.68,.68,10)
        for s in (-1,1):m.cylinder('Deep',(0,-.4,s*11.48),(0,5.48,s*11.48),.32,.12,8)
        key='MailMinute'+str(i)
        put(key,m,[x,y+.2,z])
        route['scripts'].append(dict(id=key+'Spin',kind='rotate',target=key,axis=[0,0,1],
                                     period_ms=60000,angle_deg=-360))
        v=SculptMesh()
        for b in (-1,1):
            v.triangle('Scarlet',(0,0,0),(0,5,0),(13,2.5,0),(0,0,b))
        put('Pennant'+str(i),v,[x,y+41,z],17)
    # Finish the windswept hairpin with a suspension truss, no route changes.
    m=SculptMesh()
    for j in range(24):
        def point(i,dep):
            a=i*pi/24
            return (354.595-67.5*cos(a),-57.40-24*i/24-dep,350.085+67.5*sin(a))
        for b,c,mat,rad in [(point(j,7.4),point(j+1,7.4),'Chestnut',.52),
            (point(j,7.4),point(j+1,1.85),'Brass',.29),
            (point(j,1.85),point(j+1,7.4),'Deep',.26),
            (point(j,1.85),point(j,7.4),'Deep',.4)]:
            m.cylinder(mat,b,c,rad,rad,7)
    put('ParcelGirder',m,[0,0,0],contact=True)
