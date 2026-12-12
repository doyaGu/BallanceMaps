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
    for sector,name,(x,y,z),(dx,dz),rise in layout.spans:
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
        for sign in [-1,1]:
            place(name+'House'+str(sign+1),pagoda(2,11),pos(33,-8,sign*47),yaw)
        motions={'_Gate':[gate,pos(61,-10)]}
        motions['_Beacons']=[pos(61,-9),pos(61,10)]
        if name=='Prism':
            motions['_Pearl']=[[250,-67,342],[250,22,342]]
        route['scripts'].append(dict(id=name,kind='gong',target=name+'_Gate',sector=sector,motions=motions,
                                     reveal='_Fire'))
    for tag,m in river():
        place(tag,m,[0,0,0])
    place('Dragon',face(),[250,38,395])
    place('Prism_Fire',crown(),[250,38,395],visible=False)
    place('Prism_Pearl',pearl(),[250,-67,342])
    for i,(x,y,z) in enumerate([(349,53,151),(341,45,547)]):
        for k in (-1,1):place('Claw'+str(2*i+(k+1)//2),limb(k),[x+4*k,y-3,z],10*i)
    centers,radii,_,_,_=spine()
    for name,indices in [('Drum',range(5,40,4)),('Lamp',range(41,73,4)),('Carp',range(73,106,4))]:
        m=SculptMesh()
        for i in indices:
            x,y,z=centers[i]
            lantern(m,x,y+radii[i]+15,z,4.5,'Orange' if i%3 else 'Red')
        place(name+'_Fire',m,[0,0,0],visible=False)
    for i,(x,y,z) in enumerate([(18,-15,73),(176,-26,-62),(392,-35,112),(548,-12,258),
          (399,-43,455),(462,-28,662),(259,-18,717),(89,-37,830),(-26,-25,593),(-152,-14,531),
          (-55,-35,257),(124,-21,238),(269,-54,220)]):
        place('Palace'+str(i),pagoda(2+i%3,17+i%4),[x,y,z],i*13)
    for i,(x,y,z) in enumerate([(282,12,75),(530,11,172),(452,21,574),(246,20,829),(52,32,620),(15,35,390)]):
        tag='Wishes'+str(i)
        place(tag,sails(),[x,y,z])
        animate(tag,'bob',axis=[0,1,0],period_ms=7100+i*550,segments=8,amplitude=6+i)
    for i,points in enumerate([[[171,8,175],[304,28,185],[302,16,243],[140,2,216]],
            [[156,-5,710],[245,32,660],[375,10,698],[265,5,718]]]):
        tag='FlyingKoi'+str(i)
        place(tag,koi(),points[0])
        animate(tag,'waypoints',points=points,closed=True,leg_ms=5300,loop=True)
    route.update(materials=list(paints()),prop_defs=defs,props=props)
