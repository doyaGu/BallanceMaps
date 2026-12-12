"""Local BallanceToolkit extensions. Only native Virtools behaviors go into the map."""
from dataclasses import replace
from ballance.route.ir.specs import PIECE_CATALOG, PieceSpec
from ballance.route.adapters.dispatch import PIECE_REGISTRY
from ballance.route.ir import ports
from ballance.core.scripts import SCRIPT_EMITTERS, SCRIPT_SCHEDULERS
from ballance.route.scripts import ROUTE_SCRIPT_COMPILERS
from ballance.core.behavior_graph import (START_ACTIVATE_RESET, bb_guid, op_guid,
                                           type_guid, vec3_str, resolve_target)

def lay_crossing(layout, sector, part, piece, track):
    before = track.free_port
    assert before and before.section.kind == 'floor' and track.slope == 0
    entry = replace(ports.entry(piece, track, before.section, slope=0), distance=before.distance)
    layout.connections.append(ports.connect(before, entry))
    dh = piece['crossing']['rise']
    gap = piece['crossing']['width']
    dx, dz = track.d
    x,z = track.p
    cx,cz = x+dx*gap/2,z+dz*gap/2
    if not hasattr(layout,'spans'):
        layout.spans=[]
    layout.spans.append((sector,piece['id'],(cx,track.h,cz),(dx,dz),gap))
    track.h += dh
    track.p = (x+gap*dx,z+gap*dz)
    layout.points.append([cx,cz,track.h+1.75] if dh else [cx,cz])
    layout.points.append(list(track.p))
    track.free_port = replace(entry, name='exit', position=(track.p[0],track.h,track.p[1]),
                              distance=entry.distance+gap)
    layout.has_phase2b_vertical=True

PIECE_CATALOG._specs['crossing']=PieceSpec('crossing','freeform',False,frozenset({'crossing'}))
PIECE_REGISTRY.register('crossing', lay_crossing)

# Flat ends of these tapers abut open air whenever their moving deck is away.
from ballance.kit.shapes import sweep
from ballance.route import freeform
def lay_threshold(layout,sector,part,piece,track):
    i=len(part.extras)
    freeform.lay(layout,sector,part,piece,track)
    shape=piece['floor_path']
    if piece.get('id','').endswith('_lip'):
        inbound=shape['section']=='flat'
        ix=i if inbound else -1
        slab=list(part.extras[ix])
        assert slab[0] is sweep
        slab[-3 if inbound else -2]=True
        part.extras[ix]=tuple(slab)
PIECE_REGISTRY.register('floor_path',lay_threshold,replace=True)

ENTITY='5B8A05D5-31EA28D4'
from ballance.route.adapters.primitives import lay_area
from ballance.core.geometry import at
from ballance.kit.pieces import block
import os
SIDE=int(os.getenv('SIDE',1))
ORDER=int(os.getenv('ORDER',1))
SKIP=os.getenv('SKIP','')
@PIECE_REGISTRY.decorator('area',replace=True)
def island(layout,sector,part,piece,track):
    p,d,h=track.p,track.d,track.h
    key=piece.get('id','')
    if not hasattr(layout,'ports'):layout.ports={}
    i=len(layout.points)
    rv=lay_area(layout,sector,part,piece,track)
    if key:
        layout.ports[key]=(sector,p,d,h)
    def course(points):
        layout.points[i:-1]=[list(at(p,d,s,r))+([h-20,hold[0]] if hold else [])for s,r,*hold in points]
    if key=='Wind':
        # Two open approaches, one on each side of the parcel.
        a=SIDE
        course([(8,0),(8,-20*a),(20,-20*a),(20,-12*a),(20,0),(20,17*a,74),(32,20*a)]
               if SKIP!=key else [(8,0),(10,20),(32,20)])
        gap=36.1
        for k,n in ((-1,'Dawn'),(1,'Dusk')):
            layout.open(layout.floors,at(p,d,40,20*k),d,10)
            x,z=at(p,d,40+gap/2,20*k)
            layout.spans.append((sector,n,(x,h,z),d,gap))
        track.p=at(p,d,40+gap)
        layout.floors=part.grid(track.p)
        for k in (-1,1):layout.open(layout.floors,at(track.p,d,0,20*k),d,10)
        layout.points[-1:]=[list(at(p,d,40+k*gap,20*a))for k in (0,.5,1)]
        layout.has_phase2b_vertical=True
    if key=='Gale':
        course([(12.5,20*SIDE),(12.5,0)])
    if key=='Reply':
        # The route selected at the sorting table leaves a second boarding bridge.
        # Paper can reach it only at the top of the matching shaft.
        a=SIDE
        if os.getenv('WRONG'):a=-a
        gap=52.1
        rise=14.5
        x,z=at(p,d,17.5,15*a)
        layout.points[i:]=[list(at(p,d,8)),list(at(p,d,8,15*a)),[x,z,h+rise+2]]
        for k,n in ((-1,'Azure'),(1,'Saffron')):
            x,z=at(p,d,25+gap/2,15*k)
            layout.spans.append((sector,n,(x,h+rise,z),d,gap))
        track.p=at(p,d,25+gap)
        track.h=h+rise
        layout.floors=part.grid(track.p)
        for k in (-1,1):layout.open(layout.floors,at(track.p,d,0,15*k),d,10)
        layout.points.extend([list(at(p,d,25+k*gap,15*a))for k in (0,.5,1)])
        layout.has_phase2b_vertical=True
    if key=='Delivered':
        course([(12.5,15*SIDE),(12.5,0)])
    if key=='Stamp':
        # Remove four rows. The pit walls are cut to the parcel's measured size.
        a,b=at(p,d,30,5),at(p,d,40,-5)
        layout.floors.hole(*a,*b)
        course([(13,0),(23,0),(49,0)] if os.getenv('RUSH') else [(13,0),(23,0),(30,0,34),(25,0,44),(36,0),(49,0)])
    if key=='Launch':
        if SKIP!='Launch':
            from ballance.route.adapters.primitives import push_ball
            del layout.points[-2]
            store=[]
            q=layout.points.pop()
            push_ball(layout,sector,(at(p,d,25),d),h)
            layout.points.append(q)
        else:
            x,z=at(p,d,20)
            layout.elements.append(('P_Ball_Stone',sector,[x,h+2,z]))
    if key=='Quay' and not os.getenv('FAST'):
        course([(7,0),(13,4),(18,0)])
    return rv

def deliver(plan,owner,spec,context):
    name=spec['id']
    g=plan.graph(owner,name+' Air mail')
    plan.set_activity(g,START_ACTIVATE_RESET)
    start=plan.add_io(g,'input','Start')
    plan.set_io_active(start,True)
    def node(kind,label,**params):
        return plan.node(g,'5321CACB-DCDC5213' if kind=='Sense' else bb_guid(kind),label,params)
    def ref(suffix):return 'object:'+str(resolve_target(context.objects_by_name,name+suffix))
    def link(src,b,pin='In',delay=0):plan.link(g,src,(b,'input:'+pin),delay=delay)
    def announce(source,label):
        n=node('Send Message','Mail '+label,Dest='object:'+str(owner))
        plan.value((n,'target'),'object:'+str(owner))
        plan.value((n,'input_param:Message'),'Post_'+name+'_'+label,message=True)
        link(source,n)
        return (n,'output:Out')
    # The item has to reach its own stamp, not just a spot visited by the player.
    cell=node('Get Cell','Current Pier',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(g,'IngameParameter',type_guid('Array')),(cell,'target'))
    eq=plan.operation(g,op_guid('Equal'),type_guid('Boolean'),'Address',
        (cell,'output_param:Cell Value'),plan.local(g,type_guid('Integer'),'Pier',spec['sector']))
    test=node('Binary Switch','Unload parcel')
    plan.wire(eq,(test,'input_param:Condition'))
    link(start,cell,delay=90)
    link((cell,'output:Found'),test)
    link((test,'output:False'),cell,delay=15)
    src=(test,'output:True')
    op=plan.operation(g,'428009B4-1CAA5C78',ENTITY,'Mail',
        plan.local(g,type_guid('String'),'Bag',spec['item']))
    for i in range(spec['count']):
        pad=node('Sense','Bag at stamp '+str(i),**{'Distance':str(spec['radius']),'Barycenter':False,
                                                'Object B':ref('_Port'+str(i))})
        plan.wire(op,(pad,'input_param:Object A'))
        link(src,pad)
        if i==0:end=node('Identity','Receipt',**{'pIn 0':'1.0'})
        for event in ('In Range','Enter Range'):link((pad,'output:'+event),end)
        link((pad,'output:Exit Range'),cell,delay=1)
        src=(pad,'output:Out Range')
    link(src,cell,delay=2)
    signed=announce((end,'output:Out'),'Arrived')
    show=plan.node(g,'A85A213A-EF78D52A','Raise flag',{'Hierarchy':False})
    plan.value((show,'target'),ref('_Seal'))
    link(signed,show)
    clock=node('Linear Progression','Surface',Time=str(float(spec['time'])),A='0.0',B='1.0')
    plan.value((clock,'local_param:Time Based'),True)
    link((show,'output:Out'),clock)
    tick=(clock,'output:Loop Out')
    final=(clock,'output:Out')
    for suffix,(origin,destination) in spec['moves'].items():
        a,b=map(vec3_str,(origin,destination))
        interp=node('Interpolator Vector','Approach '+suffix,A=a,B=b)
        plan.wire((clock,'output_param:Progression'),(interp,'input_param:Value'))
        link(tick,interp)
        move=node('Set Position','Float '+suffix)
        plan.value((move,'target'),ref(suffix))
        plan.wire((interp,'output_param:C'),(move,'input_param:Position'))
        link((interp,'output:Out'),move)
        tick=(move,'output:Out')
        snap=node('Set Position','Berth '+suffix,Position=b)
        plan.value((snap,'target'),ref(suffix))
        link(final,snap)
        final=(snap,'output:Out')
    link(tick,clock,'Loop In',delay=1)
    shape=context.meshes_by_object[name+'_Deck']
    bridge=node('Physicalize','Boarding pass',**{'Fixed ?':True,'Friction':'0.83','Elasticity':'0.0','Mass':'150',
        'Start Frozen':False,'Enable Collision':True,'Automatic Calculate Mass Center':True,
        'Linear Speed Dampening':'0.1','Rot Speed Dampening':'0.1','Collision Surface':name+'_DeckSurf','Convex':f'object:{shape}'})
    plan.value((bridge,'target'),ref('_Deck'))
    link(final,bridge,'Physicalize')
    berthed=announce((bridge,'output:Out1'),'Berthed')
    if name in ('Azure','Saffron'):
        receipt=plan.node(g,'A85A213A-EF78D52A','Stamp return address',{'Hierarchy':False})
        plan.value((receipt,'target'),ref('_Receipt'))
        link(berthed,receipt)

ROUTE_SCRIPT_COMPILERS.register('airmail',lambda idx,entry,state:entry)
SCRIPT_SCHEDULERS.register('airmail',dict)
SCRIPT_EMITTERS.register('airmail',deliver)
