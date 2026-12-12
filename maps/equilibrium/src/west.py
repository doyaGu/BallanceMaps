"""Two approaches from CP1, the west weigh house and the high service loop."""
from course import register, flat_port, arc, curve, road, plaza_piece as plaza, gold, life

def west():
    # At the same fork the upper line bends north onto the freight viaduct,
    # the lower rolls south around the clock and arrives on a different face.
    low = dict(id='Quay',side='left',to='Wharf',role='alt_main',route=[
        road(22.5,guard=True),dict(rail=50,hump=-2.5,drop=5),road(12.5),
        curve(arc(110,-90,-11),bank=4),road(67.5,gold(28),guard=True),
        curve(dict(wave=dict(length=177.5,amplitude=13,cycles=1,rise=8))),
        road(35),plaza(25,25,life(10)),road(32.5,guard=True),
        curve(dict(line=[199.92,0,0]),arc(100,-90,8),bank=3.25),
        road(32.5),dict(rail=125,hump=6),road(27.5,guard=True)])
    high = [road(22.5,life(9),guard=True),plaza(30,30,id='Compass',exit='right',branches=[low]),
            road(35,guard=True,drop=-4),dict(rail=67.5,drop=-9,hump=1.2),road(12.5),
            curve(arc(90,90,12),bank=-3.5),
            road(65,gold(45),drop=-5,guard=True),
            curve(dict(wave=dict(length=120,amplitude=8,cycles=1,rise=0))),
            plaza(30,30,id='Crossover'),road(80,drop=8,guard=True),
            dict(rail=87.5,hump=4,drop=10),road(37.5,gold(21)),
            curve(dict(line=[87.42,0,0]),arc(50,90,-5),arc(50,-90,-7)),
            plaza(100,90,life(9),id='Wharf',name='Wharf')]
    loop = [dict(weighing='low'),plaza(60,90,id='Console',name='Console'),
            dict(weighing='siding'),road(22.5,guard=True),
            curve(arc(100,90,22),bank=-4),road(30,gold(12),guard=True),
            curve(arc(107.5,90,10),bank=-3),road(17.5),
            dict(rail=97.5,drop=8,hump=1.25),road(20),
            curve(arc(82.5,90,-14),bank=-3),road(110,drop=10,guard=True),
            dict(weighing='upper')]
    # The high outgoing track will eventually dispatch to E.
    exit_line = [road(50,guard=True,drop=-5),dict(rail=55,drop=-3),road(12.5),
                 curve(arc(62.5,-90,10),bank=3),road(27.5,gold(15),guard=True),
                 curve(dict(wave=dict(length=122.5,amplitude=8,cycles=1,rise=-8))),
                 road(30,guard=True),dict(rail=82.5,hump=3,drop=10),road(27.5,guard=True)]
    for piece in low['route']+high+loop+exit_line:
        if 'rail_path' in piece:
            piece['rail_path']['ribs']=dict(spacing=22,depth=2.3,keel=True)
    return high+loop+exit_line

def station(l, i, t):
    # Local x=0 is the hinge. Both ramps and the distant station reference it.
    x,z=t.p
    assert abs(x+510)<.001 and abs(z+120)<.001,(x,z)
    l.hall=(x,t.h,z)
    l.wharf_grid=l.floors
    l.open(l.floors,(x+50,z-45),(0,-1))
    l.open(l.floors,(x+20,z+45),(0,1))
    flat_port(l.floors,(x,z),(-1,0),10)
    flat_port(l.floors,(-430,-75),(0,1),10)
    l.wharf_index=i
    l.points[i:]=[[x+80,z]]
    del l.pillars[-4:]

def way(l,*coords):
    x,_,z=l.hall
    l.points.extend([[round(x+a,4),round(z+b,4),*hold] for a,b,*hold in coords])

def across(l,part,t,length):
    t.p=(t.p[0]-length,t.p[1])
    t.floor='fall'
    t.free_port=None
    t.slope=0
    l.has_phase2b_vertical=True

@register('weighing')
def weigh(l,sec,part,piece,t):
    phase=piece['weighing']
    x,h,z=l.hall
    if phase=='low':
        way(l,(70,-7),(6,-7,-12,18),(6,-17.5,-12,25),(18,-17.5),
            (33,-17.5,-12,90),(5,-17.5),(5,0,-12,12),(-20,0),(-65,0))
        across(l,part,t,80)
    elif phase=='siding':
        l.console_index=len(l.points)-2
        flat_port(l.floors,(x-80,z),(1,0),10)
        flat_port(l.floors,t.p,(-1,0))
        l.points[-2]=[x-110,z,-12,125]
        way(l,(-155,0),(-182.5,0))
        across(l,part,t,42.5)
        l.floors=part.grid(t.p)
        t.floor='road'
        flat_port(l.floors,t.p,(-1,0),5)
    else:
        assert abs(t.p[0]-x-20)<.001 and abs(t.p[1]-z-45)<.001 and abs(t.h-h)<.001,(t.p,t.h)
        l.open(l.floors,t.p,t.d)
        l.return_index=len(l.points)
        way(l,(20,13),(6,13),(6,-17.5,-12,25),(32,-17.5),
            (65,-17.5,-12,32),(5,-17.5),(5,-7,-12,110),(5,-30),(87,-30),(87,-17.5,-12,30),
            (57,-17.5,-12,118),(87,-17.5),(85,-32),(50,-32),(50,-45))
        t.p=(x+50,z-45)
        t.d=(0,-1)
        t.floor='area'
        t.free_port=None
        t.slope=0
        l.floors=l.wharf_grid


def low_pass(l, short=False):
    """Steering samples for the same fork. Keep published geometry unchanged."""
    from course import Layout, course
    source=course()
    quay=source['sectors'][1][1]['branches'][0]
    del quay['role']
    quay['take']=True
    walked=Layout(source).points
    begin=l.compass_index+1
    end=walked.index(l.points[l.wharf_index],begin)
    path=l.points[:begin]+walked[begin:end]+[[-460,-102],[-430,-110]]+l.points[l.wharf_index:]
    if short:
        # Take the beam backwards instead of doing the high loop.
        crank=path.index(l.points[l.console_index])
        end=path.index(l.points[l.return_index+2],crank)
        path=path[:crank+1]+[[-577, -120],[-533,-120],[-504,-120,-12,18]]+path[end:]
    return path
