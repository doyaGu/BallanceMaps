"""Foundry. The timber spans of the outward walk become the lower return."""
from ballance.kit.pieces import funnel
from ballance.kit.floors import WALL, REPEAT
from course import register, flat_port, plaza_piece as plaza, road, gold, life, curve, arc


def extension():
    return [
        curve(dict(wave=dict(length=202.5,amplitude=18,cycles=1,rise=16))),
        road(35,gold(20),guard=True),dict(rail=120,drop=-7,hump=-4),
        road(32.5),curve(dict(line=[147.5,0,-5]),arc(110,-90,-6),bank=-4),
        road(60,guard=True,drop=4),dict(rail=110,hump=4.5,drop=8),road(45,guard=True),
        plaza(40,80,life(20),id='CastingYard'),
        road(80,guard=True,drop=-16),plaza(20,20,id='CastingHead'),
        dict(casting='timber'),plaza(40,40,exit='right',id='Anvil'),
        road(10),dict(trafo='stone'),road(10),
        plaza(30,30,exit='right',id='Tempering'),
        dict(casting='cranes'),road(80,guard=True,drop=16),dict(trafo='wood'),
        dict(casting='reuse'),plaza(40,40,exit='straight',id='Capstan'),
        road(37.5,guard=True),curve(arc(70,-90,6),bank=3.0),road(25,gold(12)),
        dict(rail=60,hump=2,drop=6),road(30,guard=True)]


def transformer_exit(mesh,x,z,edge,height):
    """Continue the pad centreline downhill across the full width of the apron."""
    def pt(side,end,bottom=False):
        return (x+2.5*side,(height if end else edge)-(WALL if bottom else 0),z-5*end)
    for bottom in (False,True):
        points=[pt(k,i,bottom) for k,i in [(-1,0),(1,0),(1,1),(-1,1)]]
        mesh.quad('Floor_Side' if bottom else 'Floor_Top_Boderless',(0,-1 if bottom else 1,0),
                  *((p,(p[0]/REPEAT,p[2]/REPEAT)) for p in points))
    for side in (-1,1):
        mesh.quad('Floor_Side',(side,0,0),*((pt(side,i,b),(b,i)) for i,b in [(0,0),(1,0),(1,1),(0,1)]))


@register('casting')
def build_spans(l,sec,part,piece,t):
    def point(x,z,wait=0):
        l.points.append([x,z,-12,wait] if wait else [x,z])
    def fresh(x,z,d):
        t.p=(x,z)
        t.d=d
        t.free_port=None
        t.slope=0
        t.floor='fall'
        l.has_phase2b_vertical=True
    phase=piece['casting']
    if phase=='timber':
        assert abs(t.p[0]-540)<.01 and abs(t.p[1]-120)<.01 and abs(t.h-15.3)<.01,(t.p,t.h)
        flat_port(l.floors,t.p,t.d,10)
        for z in (142,178,214,250,286,308):point(540,z)
        fresh(540,308,(0,1))
    elif phase=='cranes':
        assert t.p==(610,313),t.p
        flat_port(l.floors,t.p,t.d,10)
        for z in (286,214,142):
            point(610,z,16)
            point(573,z,103)
            point(610,z,15)
        point(610,100)
        fresh(610,100,(0,-1))
        l.floors=part.grid(t.p)
        flat_port(l.floors,t.p,t.d,5)
        t.floor='road'
    else:
        assert t.p==(610,5),t.p
        # The transformer emits its own funnel outside the floor grid.
        fn,(x,z),d,edge,_=part.extras[-1]
        assert fn is funnel and (x,z,d)==(610,10,(0,-1))
        part.extras[-1]=(transformer_exit,(x,z),edge,t.h)
        point(610,0,16)
        point(540,0,15)
        l.east_lower=len(l.points)
        point(480,0,18)
        for z in (95,142,178,214,250,286,308):point(480,z)
        fresh(480,308,(0,1))


def entry(l,tag,i,t):
    if tag=='CastingYard':
        l.forge_entry=i
        flat_port(l.floors,(500,0),(-1,0),30)
        flat_port(l.floors,(580,0),(1,0),10)
        l.forge_top=len(l.points)
    if tag=='Anvil':
        flat_port(l.floors,(540,308),(0,-1),10)
    if tag=='Capstan':
        flat_port(l.floors,(480,308),(0,-1),10)
        flat_port(l.floors,(460,328),(-1,0),10)
        l.drum_at=i
        l.points[i:]=[[480,328,-12,16],[469,328,-12,460],[480,328,-12,18],[480,348]]
    if tag in ('Anvil','CastingYard','Tempering','Capstan','CastingHead'):
        del l.pillars[-4:]


def outside(path):
    p=[a[:] for a in path]
    i=p.index([573,214,-12,103])
    p[i]=[643,214,-12,115]
    a=p.index([480,178])
    p[a:a+3]=[[480,178,-12,16],[452,178,-12,16],[452,214],[452,250,-12,16],[480,250,-12,16]]
    return p


def direct(l):
    return l.points[l.sector_starts[1]['point']:l.compass_index+1]+[[320,0],[480,0],[540,0,-12,16]]+l.points[l.forge_top:]


def east_first(l):
    p=l.points
    to_yard=direct(l)
    j=to_yard.index([540,0,-12,15])
    i=p.index([287.42,0]) if [287.42,0] in p else l.compass_index
    return p[:l.sector_starts[1]['point']]+to_yard[:j+1]+[[480,0],[320,0],[287.42,0,-12,20]]+p[i+1:l.forge_top-1]+[[540,0,-12,15]]+p[l.east_lower:]
