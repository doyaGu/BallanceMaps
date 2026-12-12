"""West depot. Sight lines run along the gauge, through the hinge, and across the two arms."""
from math import sin,cos,pi
from ballance.kit.sculpt import SculptMesh as Mesh
from ornament import rose,segment,yoke,wheel,arrow


def needle(m):
    # Everything here turns about the road's real origin. Brass noses
    # sweep the three cutouts in the two racks on the far bank.
    for k in (-1,1):
        m.cylinder('Brass',(-79,-.3,4.9*k),(-79,-.3,8.5*k),.64,sides=12)
        m.cylinder('Gold',(-79,-.3,8.5*k),(-79,-.3,9.3*k),.92,.42,12)
        for i in range(10):
            m.box('Iron',(-4-8*i,.026,4.55*k),(3.85,.023,.24))
            m.box('Gold',(-4-8*i,.07,4.55*k),(.14,.022,.25))
    m.cylinder('Iron',(0,-1.4,-11),(0,-1.4,11),1.3,sides=16)
    for k in (-1,1):
        m.cylinder('Brass',(0,-1.4,k*6.1),(0,-1.4,k*9.5),1.75,sides=16)


def masonry(route,l,put):
    x,h,z=l.hall
    def home(name,m):
        put(name,m,[x,h,z])
    marks=Mesh()
    # From the inner edge of the bevel to the trough is 11.5 units.
    rose(marks,8.25,-17.5,0,4.45,12)
    # Three sockets. Rivet count and the position of the copper strip
    # on each cheek correspond to the height of the far stop.
    for u,count in ((38,1),(51,2),(72,3)):
        for k in (-1,1):
            c=-17.5+k*3.61
            marks.box('Brass',(u,3.41,c),(2.3,.09,.74))
            for j in range(count):
                a=u+(j-(count-1)*.5)*1.22
                marks.cylinder('Coal',(a,3.49,c),(a,3.62,c),.43,sides=10)
                marks.cylinder('Beacon',(a,3.62,c),(a,3.72,c),.21,sides=10)
            marks.box('Aged',(u,.048,c+k*1.65),(2,.04,1.1))
            for j in range(count):
                marks.box('Gold',(u+(j-(count-1)*.5)*1.1,.095,c+k*1.65),(.2,.038,.71))
    for k in (-1,1):
        c=-17.5+k*3.65
        marks.box('Iron',(47,3.33,c),(33.1,.052,.68))
        for a in (15,21,30,45,58,66,79):
            marks.box('Brass',(a,1.68,c),(.26,1.7,.67))
        for i in range(31):
            tick=17+i*2
            if min(abs(tick-pos) for pos in (38,51,72))<3:continue
            segment(marks,'Brass',tick,c+k*.92,0,k*(1.18 if not i%5 else .64),.106)
    for u in (18,24,30,44,60,66):
        arrow(marks,'Gold',u,-17.5,1,0,1.14)
    for u in (62,69,76):
        arrow(marks,'Aged',u,-28,1,0,1.15)
    arrow(marks,'Brass',79,-17.5,-1,0,1.1)
    # Taut linkage lines and their small direction-changing sheaves.
    for pts,mat in [([(38,-11),(38,8),(4.7,8)],'Brass'),
                    ([(51,-24),(51,-40.5)],'Aged'),
                    ([(72,-11),(72,14),(20,14),(20,0)],'Oxide')]:
        for i,((a,b),(c,d)) in enumerate(zip(pts,pts[1:])):
            delta=1.1 if i else 0
            dx=0 if c==a else (1 if c>a else -1)
            dz=0 if d==b else (1 if d>b else -1)
            segment(marks,mat,a+dx*delta,b+dz*delta,c-a-dx*(1.1+delta),d-b-dz*(1.1+delta),.18)
        for a,b in pts[1:]:
            marks.ring_prism(mat,.008,.064,.56,1.1,24,center=(a,b))
    for u in (-133,-127,-93,-87):
        arrow(marks,'Aged',u,0,-1,0,1.3)
    for d in (-38,-33):
        arrow(marks,'Aged',46,d,0,-1,1.1)
    home('WestInlay',marks)

    m=Mesh()
    m.box('Brass',(16.5,4.99,0),(.92,.14,4.73))
    for k in (-1,1):
        # The receiving shoe remains low enough to see the axle over it.
        m.box('Iron',(16.45,2.6,k*4.16),(1.1,2.7,.54))
        m.box('Brass',(5,0,k*4.6),(4.7,.086,.11))
        # Outboard ladder of three rests. Nothing spans the camera's path.
        for a in (-83,-74):
            m.box('Iron',(a,1,11*k),(.7,24,.66))
            m.box('Brass',(a,23.6,11*k),(.96,1.35,.87))
        for j,y in enumerate((0,8.65,18.1)):
            m.box('Brass',(-78.5,y-.42,11*k),(5,.37,.55))
            m.box('Aged',(-78.5,y-.42,11*k),(2.2,.88,.66))
            for i in range(j+1):
                m.cylinder('Beacon',(-78.5+(i-j*.5)*1.18,y-.42,10.3*k),
                           (-78.5+(i-j*.5)*1.18,y-.42,10*k),.37,sides=10)
        # Hanging hoist above the top rest, with an open centre.
        m.cylinder('Iron',(-68,12,k*7),(-68,30,k*7),.51)
        m.cylinder('Brass',(-68,23,k*7),(-68,23,k*4.1),.52)
        m.cylinder('Brass',(-68,12,k*7),(-68,10,k*7),.78,.32,12)
        m.cylinder('Brass',(-68,30,k*7),(-68,31,k*7),.85,.48,12)
        m.cylinder('Iron',(-68,23,k*4.1),(-68,18,k*4.1),.27)
        m.cylinder('Iron',(-68,28,k*7),(-78,22,k*11),.44)
        m.cylinder('Aged',(-68,13,k*7),(-77,9,k*11),.47)
        # Counterweights hang outside the two tracks.
        for i in range(3):
            u=-29-13*i
            c=k*(25+5*i)
            a=-12-5*i
            m.cylinder('Iron',(u,3,c),(u,a-28,c),.53)
            m.cylinder('Iron',(u,3,c),(u,3,c+k*8),.42)
            m.cylinder('Brass',(u,3,c+k*8),(u,a-28,c+k*8),.37)
            m.cylinder('Iron',(u,3,c),(u+9,-11,c),.55)
            m.cylinder('Aged',(u+9,-11,c),(u-9,-11,c),.68)
            m.cylinder('Iron',(u,a+5,c),(u,a-12,c),3.15,sides=16)
            for j in range(3):
                m.cylinder('Brass',(u,a+4-j*5,c),(u,a+3.25-j*5,c),3.36,sides=16)
        for a,c,y in [(0,k*9,-.9),(-110,k*30,-4),(94,k*34,-4),(7,k*35,-4)]:
            m.cylinder('Iron',(a,y,c),(a,-73,c),2.3,1.25,12)
            for depth in (6,9,31,67):
                m.cylinder('Brass',(a,y-depth,c),(a,y-depth-1,c),2.59,sides=12)
            m.cylinder('Aged',(a,y-23,c),(a+10,y-1,c),.64)
            m.cylinder('Iron',(a,-72.9,c),(a,-79,c),1.27,.31,12)
            m.cylinder('Brass',(a,-73,c),(a,-74,c),1.56,sides=12)
    yoke(m,(2,-3,0),(93,-3,0),width=32,bays=11)
    yoke(m,(-136,-4,0),(-84,-4,0),width=34,bays=7)
    # Seat the three wheel shafts in the subframe, below the swept beam.
    for ax,level,az,anchor in [(-24,-18,12,0),(-50,-18,14,-83),(-104,-12,52,-110)]:
        m.cylinder('Iron',(ax,level-.72,az),(ax,level-5,az),1.49,sides=16)
        m.cylinder('Brass',(ax,level-4,az),(ax,level-5.5,az),1.94,sides=16)
        m.cylinder('Aged',(ax,level-5,az),(anchor,-14,{0:9,-83:11,-110:30}[anchor]),1.12,sides=12)
    home('WestTrestle',m)

    # The silhouettes are strongest from the curving siding.
    m=Mesh()
    for i,(a,c) in enumerate([(-157,-48),(-180,-48),(-203,-48)]):
        height=32+16*i
        for k in (-1,1):
            m.cylinder('Iron',(a,-65,c+7*k),(a,height,c+7*k),1.4,sides=10)
            m.cylinder('Brass',(a,height-2,c+7*k),(a,height+2,c+7*k),1.78,sides=10)
        m.cylinder('Iron',(a,height,c-8),(a,height,c+8),1.1,sides=12)
        m.cylinder('Brass',(a,height,c),(a,-48,c),.56,sides=10)
        bottom=height-43
        for h0 in range(i+2):
            base=bottom+6*h0
            m.cylinder('Aged',(a,base,c),(a,base+5.4,c),5.35,sides=20)
            m.cylinder('Gold',(a,base+4.8,c),(a,base+5.5,c),5.49,sides=20)
    # Continuous upper and lower ties. Meeting capped rods had coplanar ends.
    m.cylinder('Iron',(-203,64,-48),(-157,32,-48),.92)
    m.cylinder('Aged',(-203,-48,-48),(-157,-48,-48),1.32,sides=12)
    for a in (-157,-180,-203):
        m.cylinder('Brass',(a,-45.7,-48),(a,-50.3,-48),1.68,sides=12)
        m.cylinder('Aged',(a,-48,-55),(a,-48,-41),.65)
        for k in (-1,1):
            m.cylinder('Brass',(a,-62,-48+7*k),(a,-68,-48+7*k),1.9,.58,12)
    home('ColumnBalances',m)

    for i,(a,b,c,r) in enumerate([(-24,-18,12,12),(-50,-18,14,13),(-104,-12,52,16)]):
        name='WestRatchet'+str(i)
        put(name,wheel(r,32),[x+a,h+b,z+c])
        route['scripts'].append(dict(id=name+'Cycle',kind='rotate',target=name,axis=[0,1,0],
                                     angle_deg=360*(-1 if i%2 else 1),period_ms=2300*r))

    m=Mesh()
    # One visual family, but distinct north and south arm markings.
    rose(m,287.42,0,-.7,11,32)
    rose(m,-2.58,-220,29.3,10,24)
    # The two routes have distinct arrows in the open band inside the dial.
    for a in (286.14,288.70):
        arrow(m,'Brass',a,-5.65,0,-1,.74,-.7)
    arrow(m,'Aged',287.42,5.65,0,1,.97,-.7)
    for a,y,c in [(287.42,-.7,0),(-2.58,29.3,-220)]:
        for i in (-1,1):
            for k in (-1,1):
                m.cylinder('Aged',(a+10*i,y-4,c+10*k),(a+10*i,y-46,c+10*k),.9)
                m.cylinder('Brass',(a+10*i,y-15,c+10*k),(a+10*i,y-16,c+10*k),1.3)
                m.cylinder('Brass',(a+10*i,y-44,c+10*k),(a+10*i,y-46.3,c+10*k),1.34,sides=12)
                m.cylinder('Iron',(a+10*i,y-46.2,c+10*k),(a+10*i,y-55,c+10*k),1.02,.16,12)
    yoke(m,(125,26,-220),(196,21,-220),width=3.6,bays=8)
    yoke(m,(-95,16,-220),(-19,24,-220),width=3.6,bays=9)
    yoke(m,(-113,-19,210),(-158,-17,210),width=4,bays=5)
    put('CompassRuns',m,[0,0,0])
