"""Inlaid temple interfaces. Local x is forward, local -z points to the right."""
from math import atan2,degrees,cos,sin,tau
from ballance.kit.sculpt import SculptMesh
from puzzles import NOTES,STEPS,WIRES,WALLS,ray,MIRRORS
COLORS=['Red','Jade','Plum','Gold']

def tile(m,col,u,v,w,h,y=.08,angle=0):
    m.box(col,(v,y,-u),(h/2,.019,w/2),angle)

def stroke(m,col,a,b,width=.35,y=.13):
    u,v=a
    x,z=b
    tile(m,col,(u+x)/2,(v+z)/2,width,((u-x)**2+(v-z)**2)**.5+.07,y,
         degrees(atan2(x-u,z-v)))

def arrow(m,col,a,b,width=.5,y=.13,wing=1.5):
    stroke(m,col,a,b,width,y)
    u,v=b
    d=((u-a[0])**2+(v-a[1])**2)**.5
    dx,dz=wing*(u-a[0])/d,wing*(v-a[1])/d
    for k in (1,-1):
        stroke(m,col,(u-dx-k*.8*dz,v-dz+k*.8*dx),b,width,y+.01)

def glyph(m,i,u=0,v=0,r=2,col='Pearl',y=.17):
    n=[3,4,12,6][i]
    m.ring_prism(col,y-.02,y+.025,r*.61,r,n,0,center=(v,-u))
    if i==3:tile(m,col,u,v,r*.48,r*.48,y,45)

def pad(name,k):
    m=SculptMesh()
    m.cylinder('Onyx',(0,-.1,0),(0,.034,0),4.72,4.72,20)
    for r,th,col in [(4.45,.25,'Gold'),(3.52,.78,COLORS[k])]:
        m.ring_prism(col,.04,.12,r,r+th,20)
    if name=='Carp':
        dx,dy=STEPS[k]
        arrow(m,'Light',(-2*dx,-2*dy),(2*dx,2*dy),.66,.16,1.8)
    elif name=='Lamp':
        for i in range(4):
            tile(m,'Light' if WIRES[k]&(1<<i) else 'Lapis',(i-1.5)*1.32,0,1,2.5,.16)
    else:glyph(m,k,r=2.48)
    for j in (-1,1):
        tile(m,'Gold',j*5,0,.25,2.0)
    return m

def frame(game):
    m=SculptMesh()
    # Steer between pads on the plain lane that runs behind them.
    tile(m,'Ink',0,0,48,25,-.055)
    tile(m,'Lapis',0,0,47.25,24,-.01)
    tile(m,'Ink',0,0,46.2,23,.035)
    for a in (-1,1):
        for b in (-1,1):
            tile(m,'Gold',a*20,b*11.4,6,.32)
            tile(m,'Gold',a*22.8,b*9,.32,5)
            tile(m,'Light',a*20.8,b*9.4,1.55,1.55,.097,45)
    for side in (-1,1):
        tile(m,'Lapis',side*25,-11.0,1.15,47,.01)
        for j in [-29,-23,-17,-11,-5,1,7]:
            arrow(m,'Gold',(side*25,j-1.2),(side*25,j+1.2),.24,.06,.8)
    # The turquoise line is outside every pressure sensor. Aim for the
    # matching stop before steering forwards to press a single key.
    for u in game.offsets:
        m.ring_prism('Jade',.019,.064,1.24,1.58,16,center=(-30,-u))
        for v in (-27,-25.4):
            tile(m,'Gold',u,v,.36,.86,.045)
    for l,r in zip(game.offsets,game.offsets[1:]):
        tile(m,'Jade',(l+r)/2,-30,r-l-3.6,.28,.045)
    if game.name=='Lamp':
        for i,u in enumerate(game.offsets):
            for j in range(4):
                if WIRES[i]&(1<<j):
                    stroke(m,'Bronze',(u,-14.6),(game.offsets[j]*.8,-2),.34,.086)
            tile(m,'Gold',u*.8,5.8,6,.24,.1)
            m.ring_prism('Light',.14,.17,.67,1,12,center=(7.8,-u*.8))
    if game.name=='Drum':
        for u in [-12,-4,4,12]:
            m.ring_prism('Lapis',.09,.13,3.3,3.7,16,center=(0,-u))
        arrow(m,'Gold',(-15,6),(15,6),.47,.13,1.9)
    if game.name=='Carp':
        for i in range(16):
            x,y=(i%4-1.5)*5,(i//4-1.5)*5
            tile(m,'Bronze' if i in WALLS else 'Lapis',x,y,4.6,4.6,.1)
            if i in WALLS:
                for s in (-1,1):stroke(m,'Gold',(x-1.2,y+s*1.2),(x+1.2,y-s*1.2),.43,.145)
        glyph(m,1,7.5,-7.5,2.05,'Light',.18)
        for k,(dx,dy) in enumerate(STEPS):
            x,y=15*dx,8*dy
            if not dx:x=15 if dy<0 else -15
            arrow(m,'Jade',(x-dx*1.6,y-dy*1.6),(x+dx*1.6,y+dy*1.6),.4)
    if game.name=='Prism':
        for a in (-8,-4,0,4,8):
            tile(m,'Lapis',a,0,.15,20,.105)
            tile(m,'Lapis',0,a,20,.15,.107)
        glyph(m,1,-4,10,1.5,'Gold',.16)
        arrow(m,'Light',(-4,-11),(-4,-8),.42,.2,1)
    return m

def board(game,state):
    m=SculptMesh()
    if game.name=='Drum':
        for j,note in enumerate(NOTES):
            x=(j-1.5)*8
            glyph(m,note,x,0,2.7,COLORS[note],.18)
            tile(m,'Light' if state>j else 'Bronze',x,-5,5.4,1.15,.13)
            if state==j:
                arrow(m,'Light',(x,-10.4),(x,-6.35),.56,.185,1.28)
            if state>j:m.ring_prism('Light',.16,.20,3.3,3.7,16,center=(0,-x))
    elif game.name=='Lamp':
        for i,x in enumerate(game.offsets):
            u=x*.8
            lit=state&(1<<i)
            tile(m,'Gold',u,1,4,7,.135)
            tile(m,'Orange' if lit else 'Lapis',u,1,5.7,5.5,.162)
            tile(m,'Light' if lit else 'Onyx',u,1,3.65,5.35,.19)
            glyph(m,i,u,1,1.4,'Ink' if lit else 'Gold',.24)
            if lit:
                for s in (-1,1):tile(m,'Light',u+3.55*s,1,.46,2.7,.15)
    elif game.name=='Carp':
        x,y=(state%4-1.5)*5,(state//4-1.5)*5
        # The paper fish projects wakes only into reachable neighbouring
        # cells. They change on each legal move, including backtracking.
        for dx,dy in STEPS:
            to=state+dx+4*dy
            if 0<=state%4+dx<4 and 0<=state//4+dy<4 and to not in WALLS:
                arrow(m,'Jade',(x+2.5*dx,y+2.5*dy),(x+4.1*dx,y+4.1*dy),.32,.27,.66)
        tile(m,'Orange',x,y+.25,2.5,2.5,.21,45)
        tile(m,'Pearl',x,y+.38,1.42,1.42,.24,45)
        for s in (-1,1):
            stroke(m,'Red',(x,y-.5),(x+1.4*s,y-2),.6,.23)
            tile(m,'Light',x+s*1.6,y+.2,.5,1.2,.225,45*s)
    else:
        def point(p):return (p[0]-2)*4,(p[1]-2)*3.4
        path=ray(state)
        # Distinguish a ray that leaves the board from one reaching the well.
        u,v=point(path[-1])
        m.ring_prism('Jade' if state==game.goal else 'Red',.25,.295,.69,1.08,12,center=(v,-u))
        for a,b in zip(path,path[1:]):
            stroke(m,'Light',point(a),point(b),.58,.17)
        for k,p in enumerate(MIRRORS):
            x,y=point(p)
            sign=-1 if state&(1<<k) else 1
            stroke(m,COLORS[k],(x-2,y-sign*2),(x+2,y+sign*2),.9,.225)
            glyph(m,k,x+(-1 if x<0 else 1)*9,y,1.65,COLORS[k],.24)
            stroke(m,COLORS[k],(x+(-1 if x<0 else 1)*3.4,y+.85),(x+(-1 if x<0 else 1)*6.5,y+.85),.21,.22)
    color='Jade' if state==game.goal else 'Red'
    for s in (-1,1):
        tile(m,color,s*19,0,.68,10,.19)
        if state==game.goal:arrow(m,'Pearl',(s*19,-3),(s*19,3),.37,.23,1.2)
    return m
