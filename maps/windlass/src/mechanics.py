"""BallanceToolkit authoring adapters for the reversible rooms. Runtime is entirely native."""
from ballance.route.adapters.dispatch import PIECE_REGISTRY
from ballance.route.adapters.primitives import lay_area,lay_module,lay_side_railings
from ballance.core.geometry import at

@PIECE_REGISTRY.decorator('module',replace=True)
def plant(layout,sector,part,piece,track):
    if piece.get('id')=='Trapdoor':
        # Guard the sides. The only opening is the seam when a stone
        # breaks the linked plates. Clamp each post to a fixed abutment.
        lay_side_railings(layout,sector,part,at(track.p,track.d,-12.5),track.d,
                          15.33+30,5,(track.h+.7,track.h+.7),'both',0.)
        layout.drop_origin=(at(track.p,track.d,15.33/2),track.d,track.h)
    return lay_module(layout,sector,part,piece,track)

@PIECE_REGISTRY.decorator('area',replace=True)
def room(layout,sector,part,piece,track):
    key=piece.get('id')
    if key=='Store':return labyrinth(layout,sector,part,piece,track)
    if key=='Basin':
        # After converting at the far end, the stone rolls back through the
        # chain break. The lower catcher's axis lies across the upper bridge.
        middle,d,h=layout.drop_origin
        layout.has_phase2b_vertical=True
        layout.points.extend([list(at(middle,d,a)) for a in (26,13,2,-4)])
        track.d=(-d[1],d[0])
        track.h=h-48
        track.p=at(middle,track.d,-piece['area'][0]/2)
        track.floor='fall'
    result=lay_area(layout,sector,part,piece,track)
    if key=='Gauge':
        layout.points.pop()
        layout.points[-1].extend([track.h-20,12])
    if key=="Millrace":del layout.points[-5]
    return result

from ballance.route.adapters.primitives import lay_road
from ballance.kit.pieces import block
FAST=False
BONUS=True
# Cell centres lie on a 15u pitch, with 10u corridors. Two paths through the
# upper store lead to the same weight-operated flaps.
ENTRY=[(0,3),(0,1),(2,1),(2,2)]
CACHE=[(4,2),(4,0),(6,0),(6,3)]
SHORT=[(2,3),(5,3),(6,3)]
RETURN=[(6,3),(6,5),(4,5),(4,4),(3,4),(3,6)]
SPURS=[[(0,1),(0,0),(2,0)],[(4,0),(3,0),(3,1)],[(0,3),(1,3),(1,5),(2,5),(2,6),(0,6),(0,3)],
       [(2,2),(1,2)],[(3,4),(2,4)],[(3,6),(5,6)],[(6,5),(6,6)],
       [(5,3),(5,1)],[(4,5),(3,5)],[(4,4),(5,4)]]

def tile(x,y):
    return (10+15*x,15*(y-3))

def barrier_tiles():
    # Interior wall junctions and the corridors that the specified walks carve away.
    # Build at half-cell offsets so both sides of a cut are 10 units wide.
    walls={(17.5+15*i, -37.5+5*j) for i in range(6) for j in range(-2,18)}
    walls|={(17.5+5*i,-37.5+15*j) for i in range(-2,18) for j in range(6)}
    for line in [ENTRY+CACHE,ENTRY+SHORT,RETURN,*SPURS]:
        for a,b in zip(line,line[1:]):
            x,y=tile(*a)
            p,q=tile(*b)
            while (x,y)!=(p,q):
                dx,dy=(p>x)-(p<x),(q>y)-(q<y)
                for w in (-2.5,2.5):
                    walls.discard((x+dx*7.5+dy*w,y+dy*7.5+dx*w))
                x,y=x+15*dx,y+15*dy
    return sorted((s,r) for s,r in walls if 2.5<=s<=107.5 and -52.5<=r<=52.5)

def labyrinth(layout,sector,part,piece,track):
    p,d,h=track.p,track.d,track.h
    base=len(layout.points)
    # Lay the ground plan first. Unlike a through fan, the high outlet is
    # accessed only on the second pass, from the changeover siding.
    rise=piece['rise']
    floor={k:piece[k] for k in ('area','railings','branches','exit')}
    assert floor['branches'][0]['rise']==0
    result=lay_area(layout,sector,part,floor,track)
    track.h=h+rise
    layout.floors=part.grid(track.p)
    for s,r in barrier_tiles():
        x,z=at(p,d,s,r)
        part.extras.append((block,(x,z),h,h+3.65))
    # This bay's actual exit is uphill. Its visitor must bring paper back
    # from the level outlet before aligning with the elevated door.
    layout.store=(base,p,d,h)
    return result

@PIECE_REGISTRY.decorator('road',replace=True)
def path(layout,sector,part,piece,track):
    if piece.get('id')=='Lintel':
        base,p,d,h=layout.store
        into_branch=layout.points[base+1:-1]
        assert into_branch[0]==list(at(p,d,110,0))
        def walk(cells):return [list(at(p,d,*tile(*q))) for q in cells]
        front=walk(ENTRY+(SHORT if FAST else CACHE))
        if BONUS:
            # A full lap of the outer pocket rejoins the original entrance.
            front=walk(SPURS[2][:-1])+front
        back=walk(RETURN)
        back[-1]+=[track.h+1.7]
        layout.points[base:-1]=front+into_branch+back
    return lay_road(layout,sector,part,piece,track)
