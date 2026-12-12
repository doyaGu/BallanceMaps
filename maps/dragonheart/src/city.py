"""Tiled roofs, beacons and festival props."""
from math import cos,sin,pi,tau
from long import oval,pole,chain
from ballance.kit.sculpt import SculptMesh

def lantern(m,x,y,z,r,cloth='Red'):
    oval(m,cloth,(x,y,z),(r,r*1.18,r),8,4)
    for h in (-1,1):
        pole(m,'Gold',(x,y+(h-.10)*r,z),(x,y+(h+.1)*r,z),.59*r,None,8)
    pole(m,'Light',(x,y-.13*r,z),(x,y+.13*r,z),1.03*r,None,8)
    pole(m,'Gold',(x,y-r,z),(x,y-1.96*r,z),.11*r,.22*r,5)

def roof(m,y,w):
    # Swept ridges, kicked eaves, warm undersides.
    def corner(k,r,h):
        a=pi/4+pi/2*k
        return (r*cos(a),y+h,r*sin(a))
    def edge(k,i,t):
        a,b=corner(k,w,0),corner(k+1,w,0)
        x,z=a[0]+(b[0]-a[0])*i,a[2]+(b[2]-a[2])*i
        return (x*t,y+w*(.47*(1-t)**2+.18*(2*i-1)**4*t**4),z*t)
    for k in range(4):
        for j in range(8):
            a,b=j/8,(j+1)/8
            for t,r in ((.12,.43),(.43,.73),(.73,.96),(.96,1)):
                col='Gold' if r==1 else 'Lapis' if j%2 else 'Pine'
                m.quad(col,edge(k,a,t),edge(k,b,t),edge(k,b,r),edge(k,a,r),(0,1,0))
            pole(m,'Bronze',edge(k,a,1),edge(k,b,1),w*.023,None,5)
        chain(m,'Gold',[edge(k,0,v) for v in (.14,.4,.72,1)]+[corner(k,1.04*w,.28*w)],
              [w*.031,w*.03,w*.026,w*.029,0],5)
        x,h,z=edge(k,0,.85)
        lantern(m,x,h-.17*w,z,w*.081)
    m.box('Vermilion',(0,y-.08*w,0),(.46*w,.08*w,.46*w))

def pagoda(levels=3,w=15):
    m=SculptMesh()
    pole(m,'Gold',(0,-5*w,0),(0,-1.3*w,0),0,w*.38)
    pole(m,'Lapis',(0,-1.3*w,0),(0,-.1*w,0),w*.38,w*.59)
    m.box('Bronze',(0,-w*.13,0),(.56*w,.16*w,.56*w))
    m.box('Gold',(0,.05*w,0),(.58*w,.05*w,.58*w))
    base=0
    for j in range(levels):
        y=base+w*.78
        m.box('Vermilion',(0,base+.35*w,0),(.38*w,.38*w,.38*w))
        for h in (-1,1):
            for k in (-1,1):
                pole(m,'Red',(w*.41*h,base,w*.41*k),(w*.41*h,y,w*.41*k),w*.055)
                m.box('Light',(w*.18*h,base+.4*w,w*.39*k),(.105*w,.165*w,.02*w))
                m.box('Gold',(w*.39*k,base+.4*w,w*.18*h),(.02*w,.165*w,.105*w))
        roof(m,y,w)
        base=y+.15*w
        w*=.79
    pole(m,'Gold',(0,y,0),(0,y+1.24*w,0),.2*w,0)
    m.bipyramid('Light',(0,y+.92*w,0),w*.11,w*.24)
    return m

def barrage():
    m=SculptMesh()
    m.box('Vermilion',(0,0,0),(5,.5,5))
    for i in range(-4,5):
        m.box('Red',(i,.53,0),(.43,.055,4.89))
    for r in (-4.75,4.75):
        m.box('Gold',(r,.58,0),(.18,.08,5))
    for j in (-1,1):
        pole(m,'Light',(-3.6,.63,j*3.6),(3.6,.63,-j*3.6),.28,None,5)
    return m

def lamps():
    m=SculptMesh()
    for k in (-1,1):
        z=k*13
        pole(m,'Gold',(0,-26,z),(0,3,z),.15,.23,6)
        lantern(m,0,4,z,2,'Jade')
    return m

def arch():
    m=SculptMesh()
    for k in (-1,1):
        z=k*13
        pole(m,'Gold',(0,-38,z),(0,-6,z),0,2.1)
        pole(m,'Vermilion',(0,-6,z),(0,7,z),1.82,1.34)
        for y,r in [(-6,2.42),(-4,2.1),(5,1.65),(7,1.9)]:
            pole(m,'Gold',(0,y-.3,z),(0,y+.3,z),r)
        m.box('Lapis',(0,8,z),(2.6,.42,3.2))
        m.box('Gold',(0,8.45,z),(2.65,.08,3.3))
    return m

def sails():
    m=SculptMesh()
    for i in range(12):
        x=18*cos(i*2.43)*(1+i*.1)
        z=22*sin(i*2.43)*(1+i*.11)
        lantern(m,x,7*sin(i*1.31)+i*2,z,1.6+(i%4)*.4,'Orange' if i%2 else 'Red')
    return m

def koi():
    m=SculptMesh()
    oval(m,'Pearl',(0,0,0),(9,4,4),16,7)
    oval(m,'Orange',(3,1.5,0),(4,3.3,4),12,6)
    for k in (-1,1):
        pole(m,'Red',(-5,0,0),(-14,k*5.4,0),2.3,0,5)
        pole(m,'Orange',(0,0,k*2),(-6,-3,k*7),2.4,0,5)
        oval(m,'Onyx',(6,.85,k*2.5),(.93,.93,.93),8,4)
    pole(m,'Red',(1,3,0),(-5,6,0),1.5,0)
    return m
