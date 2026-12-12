"""A hand-modelled river dragon. Curved body follows a three-dimensional centreline."""
import numpy as np
from math import sin,cos,pi,tau
from ballance.kit.sculpt import SculptMesh
from ballance.core.types import v_turn_y

def pole(m,col,a,b,r,s=None,n=8):
    m.cylinder(col,tuple(a),tuple(b),r,s,n)

def chain(m,col,line,radii,sides=7):
    for a,b,r,s in zip(line,line[1:],radii,radii[1:]):
        pole(m,col,a,b,r,s,sides)

def oval(m,col,p,size,n=12,lat=7,tilt=0):
    x,y,z=p
    def pt(j,i):
        v=tau*i/n
        a=pi*(j/lat-.5)
        dx,dy,dz=size[0]*cos(v)*cos(a),size[1]*sin(a),size[2]*sin(v)*cos(a)
        return (x+dx*cos(tilt)-dy*sin(tilt),y+dx*sin(tilt)+dy*cos(tilt),z+dz)
    for j in range(lat):
        for i in range(n):
            a,b,c,d=pt(j,i),pt(j,i+1),pt(j+1,i+1),pt(j+1,i)
            m.quad(col,a,b,c,d,tuple(.5*(u+v)-w for u,v,w in zip(a,c,p)))

# A river dragon winds round the carp tower and looks in at the causeway.
KNOTS=[(-145,19,85,1),(-194,0,43,6),(-174,16,-57,10),
       (-228,42,-167,12),(-210,17,-294,15),(-123,0,-371,16),
       (13,37,-402,17),(135,10,-365,18),(229,33,-309,19),
       (341,20,-287,20),(378,-24,-216,17),(310,-42,-175,16),
       (217,-25,-197,16),(210,-8,-146,18),(210,21,-110,19)]

def spine():
    a=np.array([KNOTS[0]]+KNOTS+[KNOTS[-1]],float)
    pts=[]
    for j in range(len(a)-3):
        p,q,r,s=a[j:j+4]
        for t in np.arange(0,1,.1):
            pts.append(.5*(2*q+t*(r-p)+t*t*(2*p-5*q+4*r-s)+t**3*(3*q-3*r+s-p)))
    pts.append(a[-1])
    pts=np.array(pts)
    diff=np.gradient(pts[:,:3],axis=0)
    tang=diff/np.linalg.norm(diff,axis=1)[:,None]
    normal=[]
    up=np.array([0.,1.,0.])
    for d in tang:
        up=up-d*np.dot(up,d)
        up=up/np.linalg.norm(up)
        normal.append(up)
    return pts[:,:3],pts[:,3],tang,np.array(normal),np.cross(tang,normal)

def river():
    c,r,t,u,v=spine()
    def at(i,j,mul=1):
        ang=j*tau/16
        return c[i]+mul*r[i]*(cos(ang)*u[i]+sin(ang)*v[i])
    # Gold vertebral bands, jade scale rows, warm belly plates.
    for chunk in range(7):
        m=SculptMesh()
        for i in range(20*chunk,20*chunk+20):
            for j in range(16):
                a,b,d,e=at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)
                j0=min(j,15-j)
                shade=['Pine','Malachite','Jade','Lagoon','Pine','Gold','Cream','Light'][j0]
                if i%8==0 and j0<6:shade='Gold'
                if j0<5 and i%8 and i%2==j%2:
                    q=(a+b+d+e)/4
                    face=q-(c[i]+c[i+1])/2
                    q+=face*.12
                    for side,(aa,bb) in enumerate([(a,b),(b,d),(d,e),(e,a)]):
                        m.triangle('Mint' if side==0 else shade,aa,bb,q,face)
                else:
                    m.quad(shade,a,b,d,e,a-c[i])
            if i%2==0 and i>1:
                pole(m,'Vermilion',at(i,0,.81),at(i,0,1.7)-t[i]*r[i]*.63,r[i]*.5,0,6)
                pole(m,'Orange',at(i,0,.93),at(i,0,1.8)-t[i]*r[i]*.43,r[i]*.34,0,6)
            if i%4==0:
                for k in (-1,1):
                    pole(m,'Gold',at(i,k*4,.93),at(i,k*4,1.37)-t[i]*r[i]*.61,r[i]*.23,0,5)
        yield 'River'+str(chunk),m

def face():
    m=SculptMesh()
    oval(m,'Pine',(0,1,3),(23,21,23),20,12)
    oval(m,'Malachite',(0,4,-6),(21,17,19),20,10)
    # Two separate jaws and teeth.
    oval(m,'Pine',(0,-10,-14),(17,8,22),18,8)
    oval(m,'Cream',(0,-11,-20),(15,5,20),16,8)
    oval(m,'Vermilion',(0,-7.5,-24),(15,3,16),16,6)
    oval(m,'Red',(0,-6.8,-26),(11,2.8,11),14,6)
    oval(m,'Jade',(0,1,-21),(15,8,18),18,9)
    oval(m,'Gold',(0,-2,-25),(16,4,16),18,8)
    oval(m,'Malachite',(0,3,-28),(15,6.8,14),18,8)
    oval(m,'Light',(0,15,-14),(4.1,4.3,4.1),10,6)
    for sign in (-1,1):
        def q(x,y,z):return (x*sign,y,z)
        for j in range(8):
            a=j*pi/7
            root=q(17*sin(a),16*cos(a)+2,5)
            tip=q(34*sin(a)+5,33*cos(a)+1,30+(j%3)*6)
            pole(m,'Vermilion',root,tip,9.5,0,7)
            pole(m,'Orange',q(18*sin(a),16*cos(a)+2,1),q(32*sin(a)+4,32*cos(a)+1,22+(j%3)*6),6.9,0,7)
        pole(m,'Gold',q(17,8,0),q(36,19,11),5.2,0)
        pole(m,'Pine',q(17,7,0),q(35,17,10),4.4,0)
        # Swept antlers with multiple tines.
        chain(m,'Gold',[q(10,14,4),q(14,29,11),q(22,35,22),q(27,52,29)],[4.2,3.4,2.6,0],9)
        chain(m,'Light',[q(19,33,18),q(32,36,22),q(39,42,20)],[2.8,1.9,0])
        chain(m,'Light',[q(14,27,10),q(10,37,12),q(12,45,16)],[2.9,1.8,0])
        oval(m,'Onyx',q(11.8,7,-17.5),(8.2,7.2,5.3),14,9,sign*.28)
        oval(m,'Gold',q(11.9,7,-18.4),(7.8,6.6,5.6),14,8,sign*.28)
        oval(m,'Onyx',q(11.7,6.7,-19.7),(6.4,5.6,5.5),14,8)
        chain(m,'Gold',[q(3,9,-19),q(13,14,-18),q(23,15,-10),q(30,22,1)],[1.4,3.4,3.1,0])
        chain(m,'Jade',[q(3,12,-17),q(14,17,-14),q(25,22,1)],[1.8,4,0])
        oval(m,'Pine',q(6.5,7,-35),(5.2,3.6,5.2))
        oval(m,'Onyx',q(6.5,8.2,-37.8),(3.1,2.7,3))
        pole(m,'Cream',q(11.6,-1,-33),q(12.4,-10,-34),2.1,0)
        pole(m,'Pearl',q(13,-8,-27),q(14,-2,-28),1.5,0)
        chain(m,'Light',[q(10,2,-34),q(18,3,-41),q(28,2,-40),q(39,9,-37),
                 q(43,16,-28),q(42,19,-15),q(48,18,-6)],[1.25,1.15,1,.86,.76,.55,0],8)
        for i in range(3):
            pole(m,'Gold',q(14-i*4,-10,-22),q(22-i*6,-23-i*2,-9),3.5,0,6)
    pole(m,'Cream',(0,-11,-29),(0,-26,-20),5.3,0)
    return m

def crown():
    m=SculptMesh()
    for k in (-1,1):
        oval(m,'Light',(k*11.7,6.6,-20.8),(6.2,5.3,5.6),16,9)
        oval(m,'Red',(k*11.3,6.4,-24.5),(3.8,4.2,2.6))
        oval(m,'Onyx',(k*11.1,6.6,-25.7),(1.45,3.8,2.1))
        oval(m,'Pearl',(k*12.1,8.8,-27.1),(1,1,1))
    return m

def pearl():
    m=SculptMesh()
    oval(m,'Light',(0,0,0),(6,6,6),18,10)
    m.ring_prism('Gold',-.55,.55,7.6,8.5,24)
    for k in range(8):
        a=tau*k/8
        m.bipyramid('Orange',(8*cos(a),0,8*sin(a)),1.35,2.1)
    return m

def limb(side):
    m=SculptMesh()
    def q(x,y,z):return (side*x,y,z)
    chain(m,'Malachite',[q(0,0,0),q(19,-18,11),q(34,-19,-5),q(42,-26,-15)],[10,7,5,5])
    oval(m,'Gold',q(20,-18,11),(8,8,8))
    pole(m,'Orange',q(21,-18,10),q(28,-18,33),5,0)
    oval(m,'Pine',q(41,-27,-14),(8,6,8))
    for t in (-1,0,1):
        chain(m,'Cream',[q(42+3*t,-27,-13),q(43+8*t,-28,-21),q(44+10*t,-35,-24)],[3,2.3,0])
    return m
