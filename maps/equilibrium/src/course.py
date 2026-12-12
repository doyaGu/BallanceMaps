"""Equilibrium. World-space return to an already built street, no teleportation."""
from dataclasses import replace
from ballance.core.geometry import at, across
from ballance.route.adapters.dispatch import PIECE_REGISTRY
from ballance.route.adapters.primitives import lay_area
from ballance.route.ir.specs import PIECE_CATALOG, PieceSpec
from ballance.route.ir import ports
from ballance.route.layout import Layout
from ballance.route import freeform
from ballance.kit.shapes import sweep
from ballance.kit.floors import RISE


def flat_port(grid,p,d,width=10):
    """Seat a flat slab on a grid that normally raises the outer vertices.

    Only this grid's contact vertices change. Open edges suppress the V
    profile and the matching docks retain the end wall when a leaf moves.
    """
    assert width in (5,10,30)
    grid.open_edge(*across(p,d,width))
    ends=set()
    for start in range(0,width,5):
        block=across(at(p,d,0,start+2.5-width/2),d,5)
        grid.dock(*block)
        for x,z in (block[:2],block[2:]):
            ends.add((grid._grid(x,grid.ox),grid._grid(z,grid.oz)))
    original=grid._raised
    grid._raised=lambda i,j: (i,j) not in ends and original(i,j)


def register(kind):
    PIECE_CATALOG._specs[kind] = PieceSpec(kind, 'freeform', False, frozenset({kind}))
    return PIECE_REGISTRY.decorator(kind)


@PIECE_REGISTRY.decorator('area',replace=True)
def plaza(l,sec,part,piece,t):
    p,d,h=t.p,t.d,t.h
    label=piece.get('id')
    i=len(l.points)
    result=lay_area(l,sec,part,piece,t)
    if label in ('Near','Far'):
        # A separate rising return road between the two yards will be fixed
        # in place when the player reaches the far bearing as wood.
        x,z=at(p,d,piece['area'][0]/2)
        dz=-1 if label=='Near' else 1
        flat_port(l.floors,(x,z+dz*piece['area'][1]/2),(0,dz))
        if label=='Near':
            l.service=(x,h,z-12.5)
            l.near_point=i
        else:
            l.remote=(x,h,z+12.5)
            l.far_point=i
            assert abs(l.service[0]-x)<1e-5
        del l.pillars[-4:]
    if label=='Pivot':
        l.pivot=at(p,d,12.5)
        l.open(l.floors,at(l.pivot,(0,1),12.5),(0,1))
        l.retrace=i
        del l.pillars[-4:]
    if label=='Cradle':
        # Approach the captive load from behind. Its displacement, not the
        # player's proximity to the socket, makes the pin move.
        x,z=l.slot
        l.points[i:-1]=[[x,0],[x,11,h-10,24],[x,23],[x,43,h-10,28],
                        [x,14],[x+14,14],[x+14,61],[x+7.5,66]]
        l.elements.append(('P_Ball_Wood',sec,[x,h+2,28]))
        del l.pillars[-4:]
    if label=='Wharf':
        from west import station
        station(l,i,t)
    if label=='Compass':
        l.compass_index=i
        flat_port(l.floors,(302.42,0),(1,0),10)
    if label=='Magazine':
        del l.points[-5]
    if label=='Wind':
        del l.pillars[-4:]
    from east import entry
    entry(l,label,i,t)
    return result


@PIECE_REGISTRY.decorator('floor_path',replace=True)
def flange(l,sec,part,piece,t):
    k=len(part.extras)
    freeform.lay(l,sec,part,piece,t)
    if piece.get('id') in ('Mouth','Toe'):
        front=piece['id']=='Toe'
        args=list(part.extras[k if front else -1])
        assert args[0] is sweep
        args[-3 if front else -2]=True
        part.extras[k if front else -1]=tuple(args)


@register('drop_to_bed')
def under(l,sec,part,piece,t):
    assert t.d==(1,0) and t.free_port
    x,z=t.p
    l.span=(x,t.h,z)
    l.slot=(x+15,51)
    l.ledge=t.free_port
    l.upper=t.h
    l.retry_at=len(l.points)
    l.points.extend([[x+8,0],[x+15,0]])
    t.p=(x+22.5,-22.5)
    t.d=(0,1)
    t.h-=14.8
    t.floor='fall'
    t.free_port=None
    l.has_phase2b_vertical=True


@register('cross_again')
def rejoin(l,sec,part,piece,t):
    assert abs(t.p[0]-l.pivot[0])<1e-5 and abs(t.p[1]-12.5)<1e-5,(t.p,l.pivot)
    assert abs(t.h-l.upper)<1e-5
    l.open(l.floors,t.p,t.d)
    l.points.extend(l.points[l.retrace:l.retry_at])
    x,y,z=l.span
    t.p=(x+45,z)
    t.d=(1,0)
    l.points.extend([[x+22.5,z],[x+45,z]])
    t.free_port=replace(l.ledge,position=(x+45,t.h,z),distance=l.ledge.distance+45)
    t.slope=0
    t.floor='road'


def item(kind,a,z=0):
    return dict(kind='P_'+kind,at=[a,z])
def gold(a,z=0):return item('Extra_Point',a,z)
def life(a):return item('Extra_Life',a)
def road(n,*items,guard=False,**kw):
    return dict(road=n,**({'railings':'both'} if guard else {}),
                **({'elements':list(items)} if items else {}),**kw)
def plaza_piece(x,w,*items,**kw):
    return dict(area=[x,w],railings=True,elements=list(items),**kw)
def arc(r,a,dy=0):
    return dict(arc=dict(radius=r,angle=a,rise=dy))
def curve(*parts,bank=0):
    return dict(rail_path=dict(segments=list(parts),step=2,tolerance=.025,
                     bank=[[0,0],[.23,bank],[.77,bank],[1,0]]))
def taper(name,start,end):
    return dict(id=name,floor_path=dict(segments=[dict(line=[10,0,0])],width=5,section=start,end_section=end))


def course():
    from gallery import crown
    street=[
        road(12.5,life(8),guard=True),plaza_piece(30,25,id='Near'),dict(rail=37.5,hump=2.5),road(22.5,gold(10),guard=True),
        plaza_piece(25,25,id='Pivot'),road(55,guard=True,id='Heel'),
        dict(module='P_Modul_30',id='Fulcrum'),road(12.5,id='Endstop'),
        taper('Mouth','v','flat'),dict(drop_to_bed=True),
        plaza_piece(95,85,id='Cradle'),road(12.5,gold(6)),
        curve(arc(39.9,-90,0),dict(line=[39.9,-87.4,0]),arc(39.9,-90,0),bank=3),
        road(12.5),dict(trafo='paper'),road(7.5),
        plaza_piece(25,20,item('Modul_18',17.5),rise=14.8,id='Wind'),
        road(12.5),dict(cross_again=True),taper('Toe','flat','v'),
        road(17.5),dict(trafo='wood'),road(20,gold(10)),*crown(road,plaza_piece,curve,arc,gold,life)]
    from west import west
    from east import extension
    import tide,axis,vault
    depot=west()+extension()+[dict(tide='junction'),road(25,guard=True)]
    undercity=[road(30,life(12),guard=True),dict(backstage='shaft'),road(25,guard=True)]
    vault_run=[road(45,life(14),guard=True),dict(vault='clock'),road(25,guard=True)]
    escape=[road(45,life(14),guard=True),curve(arc(340,90,80),arc(340,-90,90),bank=3),road(75,guard=True,drop=-11)]
    return dict(schema_version=1,name='Equilibrium',description='天衡 · 倒城解轴',
        sector_names=['留不住的桥','四方转运','轴下检修廊','倒城解轴','机芯入口'],start=dict(x=-240,z=0,heading='+x'),
        sectors=[street,depot,undercity,vault_run,escape],
        # Bound the stock group iterator period. A fast stone can otherwise
        # fall through both the local and the global slab between polls.
        death_zones=dict(tile=165,clearance=32,quantum=30,depth=100,margin=150),
        mechanisms=dict(interactions=[
            dict(mechanism='route/id/Fulcrum/mechanism/P_Modul_30/0',target='route/id/'+name,
                contacts=['route solid'],phases=['ready','moving'],reason='跷板只在两端落到对应的桥台。')
            for name in ('Heel','Endstop')]))

if __name__=='__main__':
    layout=Layout(course())
    print(layout.warnings,layout.pivot,layout.span,layout.slot,layout.checkpoints)
    for s in layout.main_segments:
        print(s['index'],s['what'],*[round(v,2) for v in s['end_pos']])
