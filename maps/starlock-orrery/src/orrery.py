"""Procedural celestial machinery in local Y-up coordinates."""
from math import cos,sin,pi,tau
from pathlib import Path
from ballance.kit.sculpt import SculptMesh
HERE=Path(__file__).resolve().parent
PALETTE={'Ink':'192545','Lapis':'364578','Gold':'f6ad48','Light':'ffe7a0',
         'Dawn':'ff6851','Tide':'26d8c9','Dusk':'b788ff','Blue':'5389f6','Pearl':'fffadb'}
def paints():
    for name, code in PALETTE.items():
        rgb = [v/255 for v in bytes.fromhex(code)]
        def rgba(scale):
            return [round(scale*c, 4) for c in rgb] + [1.0]
        yield {'name': name, 'diffuse': rgba(.82), 'ambient':rgba(.35),
               'emissive':rgba(.85 if name == 'Light' else .38),
               'specular':rgba(.33 if name in ('Gold','Lapis','Ink') else .04),
               'specular_power':24.0, 'two_sided':True}


def spar(m, a, b, r=.16, color='Ink', end=None, n=6):
    m.cylinder(color, a, b, r, end, sides=n)


def deck(color):
    m=SculptMesh()
    m.box('Ink',(0,0,0),(5.05,.5,5.05))
    m.box(color,(0,-.25,0),(5.04,.10,5.04))
    m.box('Gold',(0,.28,0),(5.05,.10,5.05))
    for a in range(4):
        m.box('Gold',(0,.51,4.6) if a==0 else (0,.51,-4.6) if a==1 else
              (4.6 if a==2 else -4.6,.51,0),(4.45,.02,.09) if a<2 else (.09,.02,4.45))
    m.ring_prism(color,.503,.53,2.6,2.9,32)
    rose(m,color,.505)
    return m

def rose(m,color,y):
    # Cardinal points extend past the ring. Leave a gap between the inlays.
    for i in range(8):
        a=i*pi/4
        def dot(r):return (r*cos(a),y+.025,-r*sin(a))
        m.box('Light' if i%2==0 else color,dot(1.66 if i%2==0 else 1.48),
              (.85 if i%2==0 else .67,.025,.14),45*i)
        if not i%2:m.box('Gold',dot(3.39),(.32,.025,.32),45)
    m.cylinder(color,(0,y,0),(0,y+.06,0),.76,.49,8)

def dial(color):
    m=SculptMesh()
    rose(m,color,0)
    m.ring_prism(color,0,.05,2.6,2.9,32)
    for a in (5.1,6.6,8.1):
        for sign in (-1,1):
            m.box(color if a<8 else 'Light',(.65*sign,.03,-a),(.88,.03,.15),sign*-39)
    return m

def decorate(route,layout):
    defs,props={},[]
    def place(name,m,p,turn=0):
        m.write(HERE/(name+'.obj'))
        defs[name]={'obj':name+'.obj'}
        props.append(dict(name=name,position=list(p),turn=turn,collision='none',
                          shadow=name.endswith(('_Deck','_Dial')),
                          clearance='allow' if name.endswith('_Dial') else 'check',**{'def':name}))
    def animate(name,kind,**settings):
        route['scripts'].append(dict(id=name+'Motion',target=name,kind=kind,**settings))
    ex,_,ez=layout.main_segments[-2]['start_pos']
    hub=[ex,32,ez+70]
    place('Helios',sun(),hub)
    animate('Helios','rotate',axis=[0,1,0],period_ms=9000,angle_deg=360)
    place('SiderealTower',spire(),(ex,8,ez+70))
    for name,r,n,h,speed in [('SolsticeWheel',39,36,-10,28000),('EclipseWheel',31,30,-27,-17500)]:
        place(name,gear(r,n),(ex,h,ez+70))
        animate(name,'rotate',axis=[0,1,0],period_ms=abs(speed),angle_deg=360 if speed>0 else -360)
    orbit_points=[[ex+53*cos(tau*i/20),38+14*sin(tau*i/10),ez+70+53*sin(tau*i/20)]
                  for i in range(20)]
    place('Courier',diamond('Pearl'),orbit_points[0])
    animate('Courier','waypoints',points=orbit_points,closed=True,leg_ms=790,loop=True)
    place('Icarus',wings(),[145,32,65])
    animate('Icarus','shuttle',start=[145,32,65],station=[124,52,164],end=[145,46,258],
            accel_dist=12,cruise_speed=26,station_dwell_ms=1850,end_dwell_ms=900)
    stars=['Dawn','Tide','Dusk']
    for sector,name,(x,y,z),(dx,dz),rise in layout.spans:
        k=(sector-1)//2
        color=stars[k]
        if rise:
            route['elevators'].append(dict(id=name,position=[x,y,z],size=[10,1,10],
                rise=rise,sector=sector,bottom_dwell_ms=4700,top_dwell_ms=3200,
                guide_wall_height=3.1,guide_walls=['+z','-z'] if dx else ['+x','-x'],
                material='Floor_Top_Checkpoint',side_material='Ink',guide_wall_material='Lapis'))
            for sign in (-1,1):
                tx,tz=x+sign*dz*20,z-sign*dx*20
                pole=name+'Spire'+str(sign+1)
                place(pole,tower(color,rise-3),(tx,y,tz))
                tip=pole+'Gem'
                place(tip,diamond(color),(tx,y+rise+7,tz))
                animate(tip,'bob',axis=[0,1,0],amplitude=1.8,period_ms=3800+k*460,segments=8)
        else:
            place(name+'_Orbit',orbit(name,[20,30,41][k],[.38,-.72,.9][k],
                  [-.85,1.13,2.66][k]),hub)
            junction=next(seg for seg in layout.main_segments
                          if seg['sector']==sector and seg['what']=='area')
            jx,_,jz=junction['start_pos']
            sx=jx+10*dx+dz*[44,60,75][k]
            sz=jz+10*dz-dx*[44,60,75][k]
            place(name+'_Sign',signpost(name,dx,dz),(jx-dz*12-dx*3.5,y,jz+dx*12-dz*3.5))
            origin=[sx,y+9,sz]
            socket=[x+dz*15,y+9,z-dx*15]
            place(name+'_Cradle',tower(name),(sx,y,sz))
            place(name+'_Lock',tower(name),(socket[0],y,socket[2]))
            place(name+'_Star',diamond(name),origin)
            place(name+'_Dial',dial(name),(jx+10*dx,y,jz+10*dz),-90*dz if dx==0 else (180 if dx<0 else 0))
            # Keep the slide on the side opposite the lock tower.
            offset=[0,-15,-12][k]
            begin=[x+offset*dz,y-[11.5,2.5,13.5][k],z-offset*dx]
            place(name+'_Deck',deck(name),begin)
            route['scripts'].append(dict(id=name,kind='star_lock',target=name+'_Deck',sector=sector,
                         start=begin,end=[x,y-.5,z],shape='Elev_Sol_Platform',
                         key=name+'_Star',origin=origin,socket=socket,ring=name+'_Orbit',
                         radians=-tau if k==1 else tau,period_ms=[14500,21500,31500][k]))
    route.update(materials=list(paints()),prop_defs=defs,props=props)

def sphere(m,c,r,color,sides=20,n=10):
    x,y,z=c
    for i in range(n):
        a,b=pi*(i/n-.5),pi*((i+1)/n-.5)
        m.cylinder(color,(x,y+r*sin(a),z),(x,y+r*sin(b),z),r*cos(a) if i else 0,r*cos(b) if i<n-1 else 0,sides,False)

def loop(m,color,at,r=.5,n=64):
    for i in range(n):
        m.cylinder(color,at(tau*i/n),at(tau*(i+1)/n),r,r,7,False)

def orbit(color,r,tilt,phase):
    m=SculptMesh()
    def pt(a,rad=r):
        u,v=rad*cos(a),rad*sin(a)*cos(tilt)
        return u*cos(phase)-v*sin(phase),rad*sin(a)*sin(tilt),u*sin(phase)+v*cos(phase)
    loop(m,'Gold',pt,.53)
    loop(m,color,lambda a:pt(a,r-1.5),.32)
    for k in range(24):
        a=tau*k/24
        spar(m,pt(a,r-1.55),pt(a,r+(2.5 if k%3==0 else .95)),.42 if k%3==0 else .23,'Light')
    c=pt(.21)
    sphere(m,c,3.55,color,16,10)
    m.ring_prism('Light',c[1]-.22,c[1]+.22,3.9,5.5,20,center=(c[0],c[2]))
    m.bipyramid(color,pt(.21+pi),2.3,4,6)
    return m

def sun():
    m=SculptMesh()
    sphere(m,(0,0,0),10.8,'Light',24,14)
    m.ring_prism('Gold',-.65,.65,10.6,12.4,40)
    for j in range(16):
        a=tau*j/16
        spar(m,(11*cos(a),0,11*sin(a)),(16*cos(a),0,16*sin(a)),1.4,'Gold',0)
    for i in range(4):
        t=pi*i/4
        loop(m,'Gold',lambda a:(11*cos(t)*cos(a),11*sin(a),11*sin(t)*cos(a)),.34,32)
    for sign in (-1,1):
        spar(m,(0,sign*10,0),(0,sign*16,0),2.5,'Gold',.25,10)
    return m

def gear(radius,teeth):
    m=SculptMesh()
    m.ring_prism('Gold',-1,1,radius-2.5,radius+.1,teeth*2)
    m.ring_prism('Lapis',-.75,.75,radius-5,radius-2.3,teeth*2)
    m.ring_prism('Light',-.5,.5,radius-5.4,radius-4.95,teeth*2)
    for i in range(teeth):
        a=tau*i/teeth
        m.box('Gold',((radius+.6)*cos(a),0,(radius+.6)*sin(a)),(1.15,.95,1.55),-360*i/teeth)
        if i%3==0:
            spar(m,((radius-4)*cos(a),0,(radius-4)*sin(a)),(0,0,0),.67,'Gold',1.25)
    return m

def spire():
    m=SculptMesh()
    for y,top,r,s,col in [(-97,-65,.3,8,'Gold'),(-65,-41,8,17,'Ink'),
            (-41,-32,17,26,'Lapis'),(-32,-29,26,26,'Gold'),(-29,-25,25,15,'Ink'),
            (-25,-23,15,15,'Gold'),(-23,-5,11,3,'Lapis'),(-5,0,3,2,'Gold')]:
        spar(m,(0,y,0),(0,top,0),r,col,s,24)
    for k in range(12):
        t=k*tau/12
        def pt(r,h):
            return (r*cos(t),h,r*sin(t))
        spar(m,pt(7.9,-65),pt(17.2,-41),.52,'Gold',.85)
        spar(m,pt(17.2,-41),pt(26,-32),.85,'Gold',1.1)
        m.bipyramid('Tide',pt(22,-25),1.55,4.4,6)
        spar(m,pt(6,-12),pt(14,-23),.55,'Gold',.83)
    return m

def diamond(color):
    m=SculptMesh()
    m.bipyramid(color,(0,0,0),2.05,4,6)
    m.ring_prism('Light',-.23,.23,1.95,2.55,12)
    loop(m,'Gold',lambda a:(3.85*cos(a),4.4*sin(a),0),.32,24)
    loop(m,'Gold',lambda a:(0,4.4*sin(a),3.85*cos(a)),.28,24)
    return m

def tower(color,height=0):
    m=SculptMesh()
    for a,b,r,s,mat in [(-25,-9,.06,1.9,'Gold'),(-9,-6,1.9,3.25,'Ink'),(-6,-5,3.3,3.3,'Gold'),
                (-5,height+1,2.55,2.1,'Lapis'), (height+1,height+3,2.25,3.1,'Gold'),
                (height+3,height+3.5,3.1,3.1,'Ink')]:
        spar(m,(0,a,0),(0,b,0),r,mat,s,12)
    for i in range(6):
        t=tau*i/6
        spar(m,(2.6*cos(t),-4.85,2.6*sin(t)),(2.25*cos(t),height+1,2.25*sin(t)),.24,color)
    m.ring_prism(color,height+3.5,height+3.95,2.4,3.15,12)
    return m

def wings():
    m=diamond('Blue')
    for d in [-1,1]:
        for k in range(6):
            h=1-k*.8
            spar(m,(0,h,0),(0,h+4,d*(14-1.55*k)),.82,'Gold' if k==0 else 'Pearl',.12,5)
    return m


def signpost(color,dx,dz):
    m=SculptMesh()
    def p(right,up,forward=0):
        return (forward*dx+right*dz,up,forward*dz-right*dx)
    spar(m,p(0,-5),p(0,6),.33,'Gold')
    spar(m,p(0,-8),p(0,-5),0,'Ink',1.15)
    m.box('Gold',p(0,5),(.34,2.25,3.4) if dx else (3.4,2.25,.34))
    m.box('Ink',p(0,5),(.38,2.02,3.18) if dx else (3.18,2.02,.38))
    for side in [-.44,.44]:
        for u in [-2,0.4]:
            for v in [-1.3,1.3]:
                spar(m,p(u,5+v,side),p(u+1.55,5,side),.34,color, .36, 6)
    m.bipyramid(color,p(0,8.7),1,1.6,5)
    return m
