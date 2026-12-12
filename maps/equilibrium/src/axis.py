"""Two maintenance galleries from CP2, and the split bridge to CP3."""
from math import pi,sin,cos
from course import register,flat_port,PIECE_REGISTRY
from ballance.route.adapters.primitives import lay_module
from tide import LOW,BASE,Mesh,slab,ribbon,rose,arrow,pause,follow,sphere,district
from ornament import wheel

DEEP=-155.7
HUB=(-150,150)
@PIECE_REGISTRY.decorator('module',replace=True)
def shared_station(l,sec,part,piece,t):
    result=lay_module(l,sec,part,piece,t)
    expected={'SharedScales':'P_Modul_29','SharedHoist':'P_Modul_03'}.get(piece.get('id'))
    if expected:
        # One physical site and one set of approach floors. Both activation
        # markers belong to this site, including the return via CP2.
        kind,s,p,yaw=l.modules[-1]
        assert (kind,s,sec)==(expected,2,2)
        l.modules.append((kind,3,p[:],yaw))
    return result

def west():
    return [pause(-430,150),pause(-430,-96)]
def bypass(side):
    # Split around the suspended main bearing. The narrow, inside lane
    # dives under its rim. The outer arc stays level with the upper teeth.
    return [(-150+side*(8+(35 if side>0 else 59)*sin(pi*i/32)**2),
             -75.7-18*i/32+(-10 if side>0 else 9)*sin(pi*i/32)**2,
             35-200*i/32) for i in range(33)]

def north(side=-1,race=False,slow=False,empty=False):
    from pacer import approach
    run=approach(slow,empty) if race else [pause(280,-280)]
    return [pause(-150,45),pause(-150+8*side,45)]+follow(bypass(side))+[
            pause(-150+8*side,-175),pause(-150,-175),pause(-150,-280),
            *run,pause(280,-510)]
def ramp():
    # Descend through the split drums. Level out at both faces of the bearings.
    return [(-270-275.08*i/36,LOW+(DEEP-LOW)*i/36,210+36*sin(2*pi*i/36)**3) for i in range(37)]

@register('backstage')
def backstage(l,sec,part,piece,t):
    assert abs(t.p[0]+119.92)<.001 and t.p[1]==150
    flat_port(l.floors,t.p,t.d,5)
    for x,y,z in [(-150,LOW,150),(-430,-42.7,150),(-150,-102.7,-280),
                  (280,-85.7,-280),(-260,LOW,210)]:
        l.elements.append(('P_Extra_Life',sec,[x,y+2,z]))
    l.fork=len(l.points)
    l.points.append(pause(*HUB,28))
    _,wind,_,weight,cross=district(l)
    if piece['backstage']=='shuttle':
        l.elements.extend([('P_Extra_Life',sec,[155,-99.2,-384]),('P_Extra_Point',sec,[-302,-61.7,150])])
    elif piece['backstage']=='race':
        # The west workshop is still playable after visiting the wind tower
        # first. Keep one fixed floor and instantiate the moving parts in
        # whichever of the two sector groups is active.
        l.modules.extend([(kind,sec,pos[:],yaw) for kind,s,pos,yaw in l.modules
                          if s==sec-1 and kind in ('P_Modul_29','P_Modul_03')])
        l.elements.append(('P_Extra_Life',sec,[155,-99.2,-384]))
    l.points.extend(north(-1,piece['backstage'] in ('race','shuttle'))+wind[wind.index(pause(205,-510)):]+weight+cross+l.points[l.k_entry:l.fork+1])
    l.deep_entry=len(l.points)
    l.points.extend([pause(*HUB,110),pause(-150,210),pause(-150,235),pause(-75,235),
                     pause(-75,210),pause(-109,210,130),pause(-75,210),pause(-75,235),
                     pause(-150,235),pause(-150,210),pause(-260,210)]+follow(ramp()))
    t.p=(-545.08,210)
    t.h=DEEP
    t.d=(-1,0)
    t.free_port=None
    t.floor='road'
    t.slope=0
    l.floors=part.grid(t.p)
    flat_port(l.floors,t.p,t.d,5)

def cast(route,put):
    spec=next(s for s in route['scripts'] if s['id']=='West')
    m=Mesh()
    frame=Mesh()
    inlay=Mesh()
    def span(a,b,width=12):
        x,y,z=a
        u,h,v=b
        dx,dz=(0,width/2) if z==v else (width/2,0)
        ribbon(m,[((j-dx,k,l-dz),(j+dx,k,l+dz)) for j,k,l in (a,b)])
        for sign in (-1,1):
            def pt(t,d):
                return (x+(u-x)*t+sign*dx*d,y+(h-y)*t,z+(v-z)*t+sign*dz*d)
            n=max(1,round(max(abs(x-u),abs(v-z))/12))
            frame.cylinder('Brass',pt(0,.93),pt(1,.93),.14,sides=8)
            for i in range(n):
                if i%4==0:
                    p,q,r=pt(i/n,.93)
                    frame.cylinder('Iron',(p,q-1,r),(p,q-22,r),.72,.38,10)
                    frame.cylinder('Gold',(p,q-3,r),(p,q-4,r),.83,sides=10)
    def disc(x,y,z,r=7):
        slab(m,x,y,z,20,20)
        rose(inlay,x,z,y,r)
    slab(m,-127.46,LOW,150,15.08,5)
    slab(m,-150,LOW,150,30,30)
    rose(inlay,-150,150,LOW,9)
    for x,z,dx,dz,mat in [(-162,150,-1,0,'Brass'),(-150,138,0,-1,'Aged'),(-150,162,0,1,'Gold')]:
        arrow(inlay,mat,x,z,dx,dz,1.45,LOW)
    # West ramp joins the south face of the original weigh house.
    shuttle=route['sectors'][2][1].get('backstage')=='shuttle'
    if shuttle:
        import shuttle_way
        shuttle_way.cast(m,spec,put)
    else:span((-165,LOW,150),(-420,-42.7,150))
    disc(-430,-42.7,150)
    span((-430,-42.7,140),(-430,-.7,-75),10)
    # North ramp dives under the street, runs beside the old clock, then
    # climbs to the approach between the courier and the upper crossroads.
    span((-150,LOW,135),(-150,-75.7,55))
    span((-150,-93.7,-185),(-150,-102.7,-270))
    for z,y in [(45,-75.7),(-175,-93.7)]:
        slab(m,-150,y,z,32,20)
        rose(inlay,-150,z,y,5)
        for side in (-1,1):
            arrow(inlay,'Brass' if side<0 else 'Aged',-150+8*side,z,0,-1,1.32,y)
    for side,width in [(-1,12),(1,8)]:
        line=bypass(side)
        ribbon(m,[((x-width/2,y,z),(x+width/2,y,z)) for x,y,z in line])
        for k in (-1,1):
            frame.sweep('Brass' if side<0 else 'Aged',[(x+k*(width/2-.3),y+.02,z) for x,y,z in line],
                        [(-.06,-.16),(.06,-.16),(.06,.16),(-.06,.16)],reference=(0,1,0))
    frame.cylinder('Iron',(-150,-145,-65),(-150,-46,-65),7.5,sides=28)
    for i,h in enumerate((-111,-86,-69)):
        put('Escapement'+str(i),wheel((28,33,23)[i],40,i==1),[-150,h,-65])
        frame.cylinder('Brass',(-150,h+1,-65),(-150,h+3,-65),10,sides=24)
    for k in (-1,1):
        frame.cylinder('Aged',(-150,-115,-65),(-150+52*k,-106,-65),1.8,sides=14)
    for z in (-24,-106):
        frame.cylinder('Iron',(-211,-111,z),(-107,-111,z),1.9,sides=12)
    disc(-150,-102.7,-280)
    if route['sectors'][2][1].get('backstage') in ('race','shuttle'):
        from pacer import cast as chase
        chase(m,frame,inlay,spec,put)
    else:
        span((-140,-102.7,-280),(270,-85.7,-280))
    disc(280,-85.7,-280)
    span((280,-85.7,-290),(280,BASE,-504))
    # A guide on either side points to the gallery that still has work.
    # The bearings are below the rolling surface, keeping the overhead view clear.
    for x,z,y in [(-150,150,LOW),(-430,150,-42.7),(-150,-280,-102.7),(280,-280,-85.7)]:
        frame.cylinder('Iron',(x,y-4,z),(x,y-55,z),3.4,2.4,20)
        for drop in (6,12,36,49):
            frame.cylinder('Brass',(x,y-drop,z),(x,y-drop-1,z),4.25,sides=20)
        put('Bearing'+str(abs(x))+'_'+str(abs(z)),wheel(16,32),[x,y-4,z])
    slab(m,-150,LOW,182.5,12,35)
    disc(-150,LOW,210)
    slab(m,-259,LOW,210,22,20)
    rose(inlay,-260,210,LOW,7)
    # Each transport brings its leaf halfway to the landing.
    # The clutch can then be released from the far end of the trough.
    def part(name,mesh,pos,solid=False):
        spec['origins'][name]=list(pos)
        if solid:spec['decks'].append(name)
        put(name,mesh,pos)
    # The solid buffer at the heel prevents pushing the charge off the wrong end.
    # The rim walk takes the player behind it. The final 27 units are gravity driven.
    slab(m,-150,LOW,222.5,10,5)
    slab(m,-150,LOW,235,20,20)
    slab(m,-112.5,LOW,235,55,9)
    slab(m,-75,LOW,235,20,20)
    slab(m,-75,LOW,222.5,10,5)
    slab(m,-75,LOW,210,20,20)
    chute=[(-85,0),(-104,0),(-107,.55),(-110,.55),(-113,0),(-129,-6),(-140,-6)]
    ribbon(m,[((x,LOW+h,205),(x,LOW+h,215)) for x,h in chute],'Floor_Wood')
    for k in (-1,1):
        ribbon(m,[((x,LOW+h+3.1,210+4*k-.52),(x,LOW+h+3.1,210+4*k+.52))
                  for x,h in chute],'Floor_Side',3.32)
        frame.sweep('Brass',[(x,LOW+h+3.17,210+4*k) for x,h in chute],
                    [(-.1,-.47),(.1,-.47),(.1,.47),(-.1,.47)],reference=(0,1,0))
    m.box('Iron',(-139,LOW-3,210),(.68,3.1,4.8))
    m.box('Iron',(-66,LOW+1.8,210),(.66,2,9.6))
    m.box('Iron',(-75,LOW+1.5,200.5),(9,1.6,.45))
    for x,z,dx,dz in [(-150,218,0,1),(-136,235,1,0),(-111,235,1,0),(-75,222,0,-1),(-81,210,-1,0)]:
        arrow(inlay,'Aged',x,z,dx,dz,1.14,LOW)
    rose(inlay,-75,210,LOW,4.6,16)
    for name,x,z,material in [('WestFlag',-161,155,'Brass'),('NorthFlag',-145,139,'Aged')]:
        flag=Mesh()
        flag.cylinder('Iron',(0,-.1,0),(0,3.8,0),.49,sides=12)
        flag.cylinder(material,(0,.6,0),(0,3.4,0),.84,sides=12)
        flag.cylinder('Beacon',(0,3.6,0),(0,4.5,0),.73,sides=12)
        part(name,flag,[x,LOW,z])
    charge=sphere()
    part('ClutchBall',charge,[-99,LOW+2.27,210],True)
    cup=Mesh()
    rose(cup,0,0,-2.25,3.08,16)
    part('ClutchCup',cup,[-135,LOW-3.75,210])
    for name,x,h,mat in [('FreightLeaf',-182,LOW+16,'Brass'),('BreezeLeaf',-226,LOW-16,'Aged')]:
        leaf=Mesh()
        slab(leaf,0,0,0,44,10,'Floor_Wood')
        part(name,leaf,[x,h,210],True)
        ribs=Mesh()
        for sign in (-1,1):
            ribs.box(mat,(0,-.82,sign*4.85),(21.97,.91,.15))
            ribs.cylinder('Iron',(-21,-2,sign*4),(21,-2,sign*4),.52,sides=10)
        for i in range(-18,19,6):
            arrow(ribs,mat,i,0,-1,0,1.3,0)
        part(name+'Trim',ribs,[x,h,210])
        for k in (-1,1):
            frame.cylinder('Iron',(x,LOW-36,210+k*7),(x,LOW+20,210+k*7),.88,sides=12)
            for j in (-16,0,16):
                frame.cylinder(mat,(x,LOW+j-1,210+k*7),(x,LOW+j+1,210+k*7),1.36,sides=14)
    lock=Mesh()
    lock.box('Floor_Wood',(0,0,0),(6,2.8,.85))
    for i in (-1,1):
        lock.box('Brass' if i<0 else 'Aged',(i*3,0,0),(2.8,.7,.96))
    part('SpindleBolt',lock,[-150,LOW+2.7,173],True)
    dial=Mesh()
    dial.ring_prism('Gold',-1.99,-1.94,1.5,2.1,48)
    part('KeyPlate',dial,[-150,LOW+2,150])
    # The sockets sit at the final elevation of the deck.
    for name,x in [('AirSocket',-226),('CargoSocket',-182)]:
        shoe=Mesh()
        shoe.box('Iron',(0,-3.1,0),(2,1,8))
        part(name,shoe,[x,LOW,210])
    road_mesh=Mesh()
    line=ramp()
    ribbon(road_mesh,[((x,y,z-6),(x,y,z+6)) for x,y,z in line])
    for k in (-1,1):
        frame.sweep('Brass',[(x,y+.03,z+5.7*k) for x,y,z in line],
                    [(-.08,-.18),(.08,-.18),(.08,.18),(-.08,.18)],reference=(0,1,0))
    put('SpindleRamp',road_mesh,[0,0,0],'floor')
    put('ServiceGalleries',m,[0,0,0],'floor')
    put('ServiceFrame',frame,[0,0,0])
    put('SpindleInlay',inlay,[0,0,0])
