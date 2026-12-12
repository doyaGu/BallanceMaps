"""Original non-colliding port scenery for Cloud Harbor, in Y-up space."""
from math import cos, sin, pi, tau
from pathlib import Path

from ballance.kit.sculpt import SculptMesh

HERE = Path(__file__).resolve().parent
PALETTE = {
    'Teak':      '6e382d',
    'Iron':      '253248',
    'Peacock':   '15777e',
    'Verdigris': '2eb6ad',
    'Brass':     'efac4a',
    'Sun':       'ffdb82',
    'Glass':     'fff1a2',
    'Canvas':    'fff0cf',
    'Oxblood':   '9e3031',
    'Cinnabar':  'ec5139',
    'Flame':     'ff7d46',
    'Mist':      'c4e1df',
}


def paints():
    for name, code in PALETTE.items():
        rgb = [v/255 for v in bytes.fromhex(code)]
        def rgba(scale):
            return [round(scale*c, 4) for c in rgb] + [1.0]
        yield {'name': name, 'diffuse': rgba(.82), 'ambient':rgba(.35),
               'emissive':rgba(.85 if name == 'Glass' else .38),
               'specular':rgba(.33 if name in ('Brass','Iron','Peacock') else .04),
               'specular_power':24.0, 'two_sided':True}


def spar(m, a, b, r=.16, color='Iron', end=None, n=6):
    m.cylinder(color, a, b, r, end, sides=n)


def pennant(m, x, y, z, size=1, cloth='Cinnabar'):
    # The forked end is cut into two long points.
    def uv(s, h):
        return x-size*s, y+size*(h+.8*sin(.56*s)), z+size*sin(.56*s)
    for i in range(5):
        a,b = i*2,(i+1)*2
        m.quad('Sun' if i==1 else cloth, uv(a,0), uv(b,0),uv(b,-3),uv(a,-3),(0,0,1))
    for h in (0,-3):
        m.triangle(cloth,uv(10,h),uv(14,h),uv(10,-1.5),(0,0,1))


def sail(m, x, height, width, twist, main=False):
    """Battened lug sail. Its cross section bows between two taut edges."""
    foot = 7
    spar(m,(x,-1,0),(x,height+5,0),1.10,'Teak',.45,10)
    for y,r in [(0,1.55),(3,1.25),(height+1,.8),(height+5,.70)]:
        spar(m,(x,y,0),(x,y+.65,0),r,'Brass',n=10)
    m.bipyramid('Sun',(x,height+6.5,0),1.0,1.8)
    pennant(m,x,height+4.5,0,1.35 if main else .95,'Peacock' if main else 'Cinnabar')
    # The yard rises towards the windward tip, then rolls away at the head.
    def at(u,v,d=0):
        span = width*(1-.36*v**3)
        along = (u-.61)*span+width*.20*v**1.5
        bow = sin(pi*u)*width*(.13+.04*sin(pi*v))
        return (x+along, foot+(height-foot)*v+(v-.2)*width*.28*(.48-u)
                -1.25*sin(pi*u), 1.65+twist*along+bow+d)
    fields = 8 if main else 6
    for j in range(fields):
        lo,hi = j/fields,(j+1)/fields
        for i in range(12):
            a,b = i/12, (i+1)/12
            color = ('Cinnabar' if (j+i//4)%2 else 'Flame') if main else 'Canvas'
            if not main and j in (0,fields-2):
                color = 'Cinnabar'
            if i in (0,11):
                color = 'Oxblood' if main else 'Brass'
            m.quad(color,at(a,lo),at(b,lo),at(b,hi),at(a,hi),(0,0,1))
        for v in ([lo,hi] if j==fields-1 else [lo]):
            for i in range(6):
                spar(m,at(i/6,v),at((i+1)/6,v),.32 if v in (0,1) else .17,
                     'Teak' if not main else 'Oxblood')
            spar(m,(x,foot+(height-foot)*v,0),at(.59,v),.28,'Teak')
    if main:
        # A compass rose on both faces follows the billow of the cloth.
        for side in (-1,1):
            def emblem(a,r):
                return at(.45+r*cos(a),.50+r*.70*sin(a),side*.32)
            for j in range(48):
                a,b = tau*j/48,tau*(j+1)/48
                m.quad('Sun',emblem(a,.172),emblem(b,.172),emblem(b,.198),
                       emblem(a,.198),(0,0,side))
                m.triangle('Canvas',emblem(a,.043),emblem(b,.043),emblem(a,0),(0,0,side))
            for j in range(8):
                a = tau*j/8
                tip = emblem(a,.286 if j%2==0 else .155)
                for sign in (1,-1):
                    m.triangle('Sun' if sign>0 else 'Canvas',emblem(a,.05),
                               emblem(a+sign*.49,.088),tip,(0,0,side))
    for side in (-1,1):
        spar(m,(x,height+1,0),(x+3,1,side*11),.14,'Iron')
        spar(m,(x,height*.77,0),(x-9,1,side*10),.12,'Iron')


def vessel():
    m = SculptMesh(.14)
    # x, half beam at deck, sheer, depth below deck
    frames = [(-62,7,7,10),(-53,12,4,15),(-39,14,1.4,17),(-17,15,0,18),
              (10,15,0,18),(31,13.5,1,17),(45,10.5,3,15),(58,5.5,6,11),(67,.48,10,5)]
    bands = [(1,0,'Brass'),(1,.06,'Peacock'),(.99,.26,'Sun'),(.97,.30,'Teak'),
             (.91,.55,'Brass'),(.89,.59,'Iron'),(.62,.83,'Peacock'),(.12,1,None)]
    def hull(frame,k,side):
        x,beam,sheer,depth=frame
        width,level,_=bands[k]
        return (x,sheer-depth*level,side*beam*width)
    for a,b in zip(frames,frames[1:]):
        m.quad('Floor_Wood',hull(a,0,-1),hull(b,0,-1),hull(b,0,1),hull(a,0,1),(0,1,0))
        m.quad('Iron',hull(a,-1,-1),hull(b,-1,-1),hull(b,-1,1),hull(a,-1,1),(0,-1,0))
        for side in (-1,1):
            for k,(_,_,color) in enumerate(bands[:-1]):
                m.quad(color,hull(a,k,side),hull(b,k,side),hull(b,k+1,side),
                       hull(a,k+1,side),(0,-.3,side))
            def along(t,k=0,raise_by=0):
                p,q=hull(a,k,side),hull(b,k,side)
                return tuple(u+(v-u)*t+lift for u,v,lift in zip(p,q,(0,raise_by,0)))
            for high in (1.1,2.15):
                spar(m,along(0,0,high),along(1,0,high),.20,'Brass')
            count = max(1,round((b[0]-a[0])/5))
            for i in range(count):
                t = i/count
                spar(m,along(t),along(t,0,2.3),.21,'Iron')
                if i==0:
                    for k in range(3,7):
                        spar(m,along(t,k),along(t,k+1),.22,'Brass')
            for i in range(max(1,count//2)):
                t = (i+.5)/max(1,count//2)
                x,y,z = along(t,1)
                y -= 1.45
                if x<53:
                    for radius,depth,color in [(1.14,.19,'Iron'),(.90,.29,'Brass'),(.66,.36,'Glass')]:
                        spar(m,(x,y,z-side*.19),(x,y,z+side*depth),radius,color,n=10)
    for frame,normal in ((frames[0],(-1,0,0)),(frames[-1],(1,0,0))):
        for k,(_,_,color) in enumerate(bands[:-1]):
            m.quad(color,hull(frame,k,-1),hull(frame,k,1),hull(frame,k+1,1),
                   hull(frame,k+1,-1),normal)
    # A raised stern house, undercut roofs and backlit windows.
    m.box('Teak',(-51,7,0),(8,4,8))
    m.box('Brass',(-51,10.8,0),(9.5,.45,9.5))
    m.box('Peacock',(-51,11.7,0),(10,.55,10))
    m.box('Iron',(-51,12.35,0),(8,.4,8))
    for side in (-1,1):
        for i in range(5):
            m.box('Glass',(-57+3*i,8.6,side*8.08),(1.1,1.3,.14))
        for i in range(5):
            m.box('Glass',(-59.1,8.6,-6+3*i),(.15,1.3,1.1))
    spar(m,(48,2,0),(78,17,0),1.4,'Teak',.52,10)
    spar(m,(78,17,0),(36,55,0),.16)
    spar(m,(-60,9,0),(-32,51,0),.16)
    spar(m,(-32,51,0),(4,70,0),.16)
    spar(m,(4,70,0),(36,55,0),.16)
    for x,h,w,r in [(-32,50,31,-.31),(4,69,42,-.36),(36,54,30,-.29)]:
        sail(m,x,h,w,r,main=(x==4))
    # The paired paddle wheels and brass bearing caps.
    for side in (-1,1):
        x,y = -17,-7
        spar(m,(x,y,side*10),(x,y,side*23),2.4,'Iron',n=12)
        spar(m,(x,y,side*22),(x,y,side*24),1.55,'Sun',n=12)
        def wheel(a,r,z):
            return (x+r*cos(a),y+r*sin(a),z*side)
        for j in range(24):
            a,b=tau*j/24,tau*(j+1)/24
            for z in [16,22]:
                spar(m,wheel(a,11,z),wheel(b,11,z),.64,'Brass')
            if j%2==0:
                spar(m,wheel(a,2,22),wheel(a,11,22),.37,'Iron')
                m.quad('Verdigris',wheel(a-.15,10,15),wheel(a+.1,12.5,15),
                       wheel(a+.1,12.5,23),wheel(a-.15,10,23),(0,0,1))
    return m


def lighthouse():
    m = SculptMesh(.12)
    def drum(a,b,lo,hi,paint):
        spar(m,(0,a,0),(0,b,0),lo,paint,hi,16)
    drum(-15,-5,1,10,'Peacock')
    drum(-5,-3,10,10,'Brass')
    drum(-3,0,10,13,'Iron')
    drum(0,1,13,13,'Brass')
    drum(1,5,11.3,10,'Peacock')
    drum(5,6.5,10.6,10.6,'Iron')
    for i in range(5):
        h = 6.5+10*i
        r = 9.6-.82*i
        drum(h,h+10,r,r-.82,'Cinnabar' if i%2 else 'Canvas')
        if i%2==0:
            for j in range(6):
                a = j*tau/6
                for color, radius, length in [('Iron',1.32,.15),('Brass',1.1,.24),('Peacock',.82,.34)]:
                    spar(m,((r-1)*cos(a),h+5,(r-1)*sin(a)),
                         ((r+length)*cos(a),h+5,(r+length)*sin(a)),radius,color,n=10)
    drum(56.5,59,5.5,9,'Iron')
    drum(59,60,9.3,9.3,'Brass')
    drum(60,61,9.3,9.3,'Peacock')
    drum(61,63,6,5.7,'Iron')
    drum(63,71,5.27,5.27,'Glass')
    for j in range(12):
        a,b=tau*j/12,tau*(j+1)/12
        def polar(t,r,h):
            return r*cos(t),h,r*sin(t)
        spar(m,polar(a,5.42,62),polar(a,5.42,71.5),.28,'Iron')
        spar(m,polar(a,8.7,61),polar(a,8.7,64),.19,'Iron')
        spar(m,polar(a,8.7,64),polar(b,8.7,64),.23,'Brass')
    drum(71,72,6.8,6.8,'Brass')
    drum(72,77.5,7.6,1.4,'Peacock')
    drum(77.5,86,.45,.27,'Iron')
    m.bipyramid('Sun',(0,78,0),1.26,2)
    pennant(m,0,86,0,1.22)
    return m


def buoy():
    m = SculptMesh(.16)
    levels = [(-9,0,'Iron'), (-4,2,'Brass'), (-3.25,2,'Peacock'), (0,3.1,'Iron'),
              (.65,3.2,'Brass'), (1,3.1,'Cinnabar'), (3,1.45,'Canvas'),(4,1,'Iron'),
              (5,.75,'Glass'),(6.6,.75,'Peacock'),(7,.36,'Iron'),(16,.16,None)]
    for (y,r,col),(y2,r2,_) in zip(levels,levels[1:]):
        spar(m,(0,y,0),(0,y2,0),r,col,r2,10)
    pennant(m,0,15.85,0,.64)
    return m


def gulls():
    m=SculptMesh()
    for x,y,z,bank,size in [(0,0,0,.3,1.1),(9,2,-8,-.15,.84),(14,-2,9,.22,.72),
                            (26,4,15,.03,1.04), (19,-4,-14,-.35,.87)]:
        for side in [-1,1]:
            def wing(a,b,c):
                return x+size*a, y+size*(b+bank*c*side), z+size*c*side
            root, joint, tip = wing(.3,0,0),wing(-.6,1.5,3.1),wing(1.2,.28,6.8)
            elbow = wing(1,1,3)
            m.quad('Canvas',root,wing(2.3,0,0),elbow,joint,(0,1,0))
            m.triangle('Mist',joint,elbow,tip,(0,1,0))
    return m


def pilot_mark():
    # A brass eye and two open pennants. Local +X points towards the berth.
    m=SculptMesh()
    m.ring_prism('Brass',0,.042,.76,1.04,32)
    m.ring_prism('Peacock',0,.048,.34,.69,24)
    for x,col in ((2,'Verdigris'),(3.48,'Glass')):
        for sign in (-1,1):
            m.box(col,(x,.024,.67*sign),(.82,.024,.15),sign*45)
    return m


def bell():
    m=SculptMesh()
    spar(m,(0,-8,0),(0,6,0),1.2,'Iron',.64,12)
    for h in (-2,4,6):
        spar(m,(0,h,0),(0,h+.27,0),1.25,'Brass',1.25,12)
    spar(m,(0,6,0),(0,9,0),.86,'Glass',.86,12)
    spar(m,(0,9,0),(0,10,0),1.7,'Cinnabar',.25,12)
    spar(m,(0,10,0),(0,14,0),.13,'Brass')
    pennant(m,0,13.9,0,.6)
    return m


def add_port(route, layout):
    placements = []
    definitions = {}
    def place(model, name, p, yaw=0, floor=False):
        kind = model.__name__
        if kind not in definitions:
            mesh = model()
            mesh.write(HERE/(kind+'.obj'))
            definitions[kind]={'obj':kind+'.obj'}
        placements.append({'def':kind,'name':'Port_'+name, 'position':list(p),
                           'turn':yaw,'collision':'none','clearance':'allow' if floor else 'check','shadow':floor})
    place(pilot_mark,'Outer',(107.39,-6.7,0),90,True)
    place(pilot_mark,'FirstWind',(244.23,-9.7,166),-58,True)
    place(pilot_mark,'SecondWind',(197.57,5.1,228.84),157,True)
    place(pilot_mark,'BellRun',(-23,19.9,228.84),180,True)
    place(pilot_mark,'Home',(-83.59,19.9,228.84),0,True)
    place(bell,'FogBell',(-95,19.9,228.84))
    place(vessel,'Solstice',(115,-3,167),-8)
    # The centre of the descending 270-degree turn travels with its entry.
    entry = next(s for s in layout.main_segments if s['sector']==7 and s['index']==2)
    x,y,z=entry['start_pos']
    place(lighthouse,'EastLight',(x,y-37,z-37),-12)
    for k, (p,yaw) in enumerate([((132.39,-9,-46),0), ((132.39,-9,-29),0),
                                ((265,-11,91),-27),((221,3,193),45),
                                ((-39,16,131),48),((9,14,139),48),
                                ((267,-56,196),0),((295,-56,151),0)]):
        place(buoy, f'Buoy_{k+1:02}',p,yaw)
    place(gulls,'Wake',(28,6,74),-25)
    place(gulls,'Windward',(167,47,155),-29)
    place(gulls,'East',(314,7,106),-47)
    route.update(materials=list(paints()),prop_defs=definitions,props=placements)
