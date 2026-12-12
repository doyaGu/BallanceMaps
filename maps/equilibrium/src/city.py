from ballance.kit.sculpt import SculptMesh
from pathlib import Path

def material(name,rgb):
    c=[v/255 for v in bytes.fromhex(rgb)]
    def tint(f):return [round(v*f,5) for v in c]+[1.]
    return dict(name=name,diffuse=tint(.76),ambient=tint(.36),
                emissive=tint(.87 if name=='Beacon' else .31),
                specular=tint(.21),specular_power=18.,two_sided=True)

def dress(route,layout,folder):
    colors={'Brass':'c4823a','Gold':'f6d184','Iron':'383b3b','Coal':'20262a','Shell':'e1d6b3',
            'Oxide':'9d3925','Aged':'4f736a','Beacon':'fff198'}
    route.update(prop_defs={},props=[],materials=[material(*c) for c in colors.items()],
                 scripts=[],script_dispatcher='Equilibrium')
    def put(name,m,pos,collision='none',visible=True):
        m.write(folder/(name+'.obj'))
        route['prop_defs'][name]=dict(obj=name+'.obj')
        route['props'].append(dict(name=name,position=list(pos),turn=0,collision=collision,
                                   clearance='allow',visible=visible,shadow=False,**{'def':name}))
    x,z=layout.slot
    gx,h,gz=layout.span
    y=h-14.8
    m=SculptMesh()
    m.ring_prism('Brass',-2,-1.93,2.2,2.9,32)
    put('BrassEye',m,[x,y+2,z])
    m=SculptMesh()
    for k in (-1,1):
        m.box('Floor_Side',(3.55*k,1.8,9),(.65,1.8,18))
    m.box('Floor_Side',(0,1.85,27),(3,1.85,.8))
    put('Receiver',m,[x,y,27],'stopper')
    center=gx+22.5
    moves={}
    def moving(name,m,a,b):
        put(name,m,a)
        moves[name]=[a,b]
    deck=SculptMesh()
    deck.box('Floor_Wood',(0,0,0),(22.5,.5,4.5))
    moving('Lintel',deck,[center,h-.5,-22],[center,h-.5,0])
    m=SculptMesh()
    for k in (-1,1):
        m.box('Brass',(0,-.7,4.5*k),(22.44,.68,.23))
    for i in range(-20,21,5):
        m.box('Iron',(i,-1.32,0),(.22,.33,4.9))
    for k in (-1,1):
        m.box('Aged',(21.25*k,-1.36,0),(1.16,.36,4.53))
        m.box('Iron',(21.25*k,-1.87,-6.5),(.52,.19,10.85))
        for j in (-1,1):
            m.box('Gold',(21.25*k,-.37,4.73*j),(.36,.31,.10))
    moving('Truss',m,[center,h,-22],[center,h,0])
    pin=SculptMesh()
    pin.cylinder('Gold',(0,0,-6),(0,0,6),1.5,sides=20)
    moving('Pin',pin,[x,y+2,66.4],[x,y+2,60.4])
    route['scripts'].append(dict(id='Street',kind='interlock',target='Lintel',sector=1,
           required=[['P_Ball_Wood_MF','BrassEye',3.3]],moves=moves,decks=['Lintel'],time=1320))

    from ornament import etch
    etch(route,layout,put)

    # The solid deck is a single inclined prism. Its side members move with
    # it, and have no separate contact shapes at the seam.
    a,b=layout.service,layout.remote
    cx,cy,cz=[(v+w)*.5 for v,w in zip(a,b)]
    offset=(b[1]-a[1])*.5
    road=SculptMesh()
    z1=(a[2]-b[2])*.5
    def corner(i,j,k):return (3.2*i,-j*offset+k*.5,z1*j)
    for i in (-1,1):
        road.quad('Floor_Side',corner(i,1,-1),corner(i,-1,-1),corner(i,-1,1),corner(i,1,1),(i,0,0))
        road.quad('Floor_Side',corner(1,i,-1),corner(-1,i,-1),corner(-1,i,1),corner(1,i,1),(0,0,i))
        road.quad('Floor_Wood',corner(1,1,i),corner(-1,1,i),corner(-1,-1,i),corner(1,-1,i),(0,i,0))
    moves={}
    moving('Drawbar',road,[cx,cy-30.5,cz],[cx,cy-.5,cz])
    cage=SculptMesh()
    def beam(x,z,h):return (x,h-offset*z/z1,z)
    for k in (-1,1):
        for v,mat,rad in [(-1.2,'Iron',.38),(-3.5,'Brass',.25)]:
            cage.cylinder(mat,beam(k*3,-z1,v),beam(k*3,z1,v),rad)
        for n in range(12):
            z=-z1+n*z1/6
            cage.cylinder('Aged',beam(k*3,z,-1.2),beam(k*3,z+z1/12,-3.5),.15)
            cage.cylinder('Aged',beam(k*3,z+z1/12,-3.5),beam(k*3,z+z1/6,-1.2),.15)
            cage.cylinder('Gold',beam(k*2.9,z,.03),beam(k*2.9,z+z1/6-.35,.03),.085)
    for zbase in (-20,-90):
        zp=zbase-cz
        y=-offset*zp/z1
        cage.box('Iron',(0,y-1.22,zp),(3.14,.42,1.55))
        cage.cylinder('Brass',(0,y-1.55,zp),(0,y-4.15,zp),2.36,1.67,16)
        cage.cylinder('Aged',(0,y-4,zp),(0,y-41,zp),1.41,sides=16)
    moving('Girders',cage,[cx,cy-30,cz],[cx,cy,cz])
    mark=SculptMesh()
    mark.ring_prism('Brass',-2,-1.93,4,4.6,32)
    put('Trip',mark,[cx,b[1]+2,-110])
    stop=SculptMesh()
    stop.box('Floor_Wood',(0,0,0),(3.58,2,.68))
    moving('Barrier',stop,[cx,a[1]+2,a[2]+.7],[cx,a[1]-3.2,a[2]+.7])
    trim=SculptMesh()
    for k in (-1,1):
        trim.box('Iron',(2.8*k,0,0),(.31,2.13,.79))
        trim.box('Brass',(2.8*k,1.8,0),(.46,.25,.91))
        trim.box('Oxide',(0,1.6,k*.71),(2.48,.35,.06))
        trim.box('Gold',(0,0,k*.72),(.25,1.14,.055))
    moving('BarrierBands',trim,[cx,a[1]+2,a[2]+.7],[cx,a[1]-3.2,a[2]+.7])
    route['scripts'].append(dict(id='Winch',gate='Barrier',kind='interlock',target='Drawbar',sector=1,
          required=[['Ball_Wood','Trip',5.5]],moves=moves,decks=['Drawbar'],time=1730))

    from depot import construct
    construct(route,layout,put)
    from flap_lane import cradle
    cradle(layout,put)
    from casting import cast
    cast(route,layout,put)
    import tide
    tide.cast(route,put)
    import axis
    axis.cast(route,put)
    import vault
    vault.cast(route,put)
    if any('calibre' in p for p in route['sectors'][4]):
        import calibre
        calibre.cast(route,put)
    if len(route["sectors"])>=7 and any("skyway" in p for p in route["sectors"][5]):
        import skyway
        skyway.cast(route,put)
    if len(route["sectors"])>=8 and any("zero" in p for p in route["sectors"][7]):
        import court
        court.cast(route,put)
    if any("origin" in p for p in route["sectors"][3]):
        import mill
        mill.cast(route,put)
