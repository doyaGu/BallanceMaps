"""Assemble the four puzzle halls and the skyline."""
from math import cos,sin,pi,tau
from pathlib import Path
from ballance.kit.sculpt import SculptMesh
HERE=Path(__file__).resolve().parent
def paints():
    for name, code in PALETTE.items():
        rgb = [v/255 for v in bytes.fromhex(code)]
        def rgba(scale):
            return [round(scale*c, 4) for c in rgb] + [1.0]
        yield {'name': name, 'diffuse': rgba(.82), 'ambient':rgba(.35),
               'emissive':rgba(.85 if name == 'Light' else .38),
               'specular':rgba(.33 if name in ('Gold','Lapis','Ink') else .04),
               'specular_power':24.0, 'two_sided':True}


from puzzles import PUZZLES,NOTES,STEPS,WIRES,WALLS,ray,MIRRORS
from ballance.core.geometry import at
PALETTE={'Ink':'172336','Lapis':'1c4653','Gold':'efab44','Light':'ffe69c','Red':'e94232',
         'Jade':'14d6b7','Plum':'be89ff','Pearl':'fff5d3','Pine':'096657','Vermilion':'a82a28',
         'Bronze':'834329','Cream':'fee2a7','Ocean':'276f9a','Onyx':'0f1725','Orange':'ff7623'}

PALETTE.update(Malachite='109878',Lagoon='188992',Mint='5be4b0')
from tablets import pad,board,frame
from long import face,crown,pearl,river,limb,spine
from city import pagoda,sails,koi,barrage,lantern,lamps,arch

from tablets import glyph,stroke,arrow,COLORS
from mechanics import PORTS

def compass():
    m=SculptMesh()
    for r,t,col in [(5,1,'Gold'),(6,7,'Lapis'),(13,.7,'Gold'),(14,2,'Pine'),(16.5,.3,'Gold')]:
        m.ring_prism(col,.01,.075,r,r+t,48)
    for j in range(16):
        a=j*tau/16
        arrow(m,'Light' if j%4==0 else 'Gold',(8*cos(a),8*sin(a)),(12*cos(a),12*sin(a)),.45,.12,1.25)
    glyph(m,3,r=4,col='Gold')
    for i,(a,b) in enumerate(PORTS.values()):
        c=COLORS[i]
        stroke(m,'Ink',(-b*14,a*10),(-b*45,a*32.5),3,.04)
        stroke(m,c,(-b*14,a*10),(-b*45,a*32.5),1,.095)
        m.cylinder('Ink',(a*32.5,0,b*45),(a*32.5,.14,b*45),7,7,20)
        glyph(m,i,-b*45,a*32.5,r=4.8,col=c,y=.19)
        arrow(m,c,(-b*52,a*32.5),(-b*59,a*32.5),.95,.18,2.6)
        if i!=3:
            for j in (0,7,14):
                arrow(m,c,(-b*32.5,a*(59-j)),(-b*32.5,a*(55-j)),.7,.13,1.6)
        v=24+i*8.5
        glyph(m,i,0,v,3.15,'Ink')
    arrow(m,'Gold',(0,52),(0,59),1,.17,2.4)
    return m

def keystone(i):
    m=SculptMesh()
    m.box('Ink',(0,0,0),(5.05,.5,5))
    for k in [-1,1]:
        m.box(COLORS[i],(0,.51,k*4.4),(5.05,.055,.51))
        m.box('Gold',(0,.52,k*3.75),(5.05,.03,.09))
    glyph(m,i,0,0,2.85,COLORS[i],.57)
    return m

def decorate(route,layout):
    defs,props={},[]
    def place(name,mesh,p,turn=0,visible=True,overlay=False):
        if isinstance(mesh,str):kind=mesh
        else:
            kind=name
            mesh.write(HERE/(kind+'.obj'))
            defs[kind]={'obj':kind+'.obj'}
        props.append({'def':kind,'name':name,'position':list(p),'turn':turn,'visible':visible,
                      'shadow':overlay and not name.endswith('_Gate'),
                      'collision':'none','clearance':'allow' if overlay else 'check'})
    def animate(name,kind,**args):
        route['scripts'].append(dict(id=name+'Cycle',kind=kind,target=name,**args))
    place('Compass',compass(),[80,.015,0],overlay=True)
    links={}
    for sector,name,(x,y,z),(dx,dz),rise in layout.spans:
        if not rise:
            links[name[:-4]]=[[x,y-22,z],[x,y-.5,z]]
            continue
        route['elevators'].append(dict(id=name,position=[x,y,z],size=[10,1,10],
              rise=rise,sector=sector,bottom_dwell_ms=4600,top_dwell_ms=3450,
              guide_wall_height=3,guide_walls=['+z','-z'] if dx else ['+x','-x'],
              material='Floor_Top_Checkpoint',side_material='Vermilion',guide_wall_material='Gold'))
    for name,(sector,p,d,h) in layout.temples.items():
        game=PUZZLES[name]
        def pos(s,y,r=0):
            x,z=at(p,d,s,r)
            return [x,h+y,z]
        yaw={(1,0):0,(0,1):-90,(-1,0):180,(0,-1):90}[d]
        place(name+'_Inlay',frame(game),pos(36,.068),yaw,overlay=True)
        for k,r in enumerate(game.offsets):
            place(name+'_Pad'+str(k),pad(name,k),pos(17,.06,r),yaw,overlay=True)
        for state in game.states:
            place(name+'_Scene'+str(state),board(game,state),pos(36,.04),yaw,state==game.initial,True)
        gate=pos(61,3.18)
        place(name+'_Gate',barrage(),gate,yaw,overlay=True)
        place(name+'_Posts',arch(),pos(61,0),yaw)
        place(name+'_Beacons',lamps(),pos(61,-9),yaw)
        i=list(PORTS).index(name)
        motions={'_Gate':[gate,pos(61,-10)],'_Beacons':[pos(61,-9),pos(61,10)],'_Link':links[name]}
        place(name+'_Link',keystone(i),links[name][0],overlay=True)
        mat=SculptMesh()
        glyph(mat,i,0,0,3.15,COLORS[i],.22)
        place(name+'_Fire',mat,[104+i*8.5,.015,0],visible=False,overlay=True)
        if name=='Prism':
            motions['_Pearl']=[[210,-54,-56],[210,16,-56]]
        route['scripts'].append(dict(id=name,kind='gong',target=name+'_Gate',sector=sector,motions=motions,
                                     reveal='_Fire'))
    for tag,mesh in river():place(tag,mesh,[0,0,0])
    place('Dragon',face(),[210,32,-106],180)
    place('Eyes',crown(),[210,32,-106],180)
    place('Prism_Pearl',pearl(),[210,-54,-56])
    for i,(x,y,z) in enumerate([(-218,36,-175),(225,31,-313)]):
        for k in (-1,1):
            place('Claw'+str(2*i+(k+1)//2),limb(k),[x+4*k,y-3,z],65*i)
    for i,(x,y,z,w) in enumerate([(4,4,111,10),(-13,-19,-67,15),(165,-1,96,10),
            (229,6,65,12),(-39,-6,-237,22),(-30,-23,-166,18),
            (100,-11,-256,15),(150,-23,-231,17),(418,-44,82,17),(505,-45,-59,20),
            (380,-49,-171,12),(-31,-124,222,18),(-168,-116,208,19),(185,-134,117,18)]):
        place('Palace'+str(i),pagoda(2+i%3,w),[x,y,z],13*i)
    for i,(x,y,z) in enumerate([(-5,46,95),(175,51,86),(-29,6,-188),(103,21,-276),
                                (414,-15,66),(-178,-74,235),(211,-90,168)]):
        tag='Wishes'+str(i)
        place(tag,sails(),[x,y,z])
        animate(tag,'bob',axis=[0,1,0],period_ms=7100+i*550,segments=8,amplitude=6+i)
    for i,points in enumerate([[[-30,19,-225],[4,28,-266],[8,13,-157],[-54,18,-170]],
                              [[115,-57,133],[244,-66,168],[175,-51,119],[164,-72,138]]]):
        tag='FlyingKoi'+str(i)
        place(tag,koi(),points[0])
        animate(tag,'waypoints',points=points,closed=True,leg_ms=5300,loop=True)
    route.update(materials=list(paints()),prop_defs=defs,props=props)
