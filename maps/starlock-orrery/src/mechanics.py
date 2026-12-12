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
    gap = 10.10
    dx, dz = track.d
    x,z = track.p
    cx,cz = x+dx*gap/2,z+dz*gap/2
    if not hasattr(layout,'spans'):
        layout.spans=[]
    layout.spans.append((sector,piece['id'],(cx,track.h,cz),(dx,dz),dh))
    track.h += dh
    track.p = (x+gap*dx,z+gap*dz)
    layout.points.append([cx,cz,track.h+1.75] if dh else [cx,cz])
    layout.points.append(list(track.p))
    track.free_port = replace(entry, name='exit', position=(track.p[0],track.h,track.p[1]),
                              distance=entry.distance+gap)
    layout.has_phase2b_vertical=True

def emit_lock(plan,owner,spec,context):
    graph=plan.graph(owner, spec['id']+' Star Lock')
    plan.set_activity(graph,START_ACTIVATE_RESET)
    entry=plan.add_io(graph,'input','Start')
    plan.set_io_active(entry,True)
    def node(kind,label,**args):
        return plan.node(graph,bb_guid(kind),label,args)
    def target(bb,obj):
        plan.value((bb,'target'),f'object:{obj}')
    def link(a,b,delay=0):
        plan.link(graph,a,(b,'input:In'),delay=delay)
    sector=spec['sector']
    deck=resolve_target(context.objects_by_name,spec['target'])
    # A CP changes the active sector. Other keys rearm this listener.
    listen=node('Wait Message','Await Star')
    plan.value((listen,'input_param:Message'),'Life_Up',message=True)
    plan.wire(plan.by_name(graph,'All_Gameplay',type_guid('BeObject')),(listen,'target'))
    link(entry,listen)
    cell=node('Get Cell','Read Constellation',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    link((listen,'output:Out'),cell)
    goal=plan.local(graph,type_guid('Integer'),'Constellation',sector)
    same=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Matches Key',
                        (cell,'output_param:Cell Value'),goal)
    switch=node('Binary Switch','Latch Once')
    plan.wire(same,(switch,'input_param:Condition'))
    link((cell,'output:Found'),switch)
    link((switch,'output:False'),listen,1)
    # No return edge on success. Once docked, the bridge stays up through retries.
    clock=node('Linear Progression','Wind Capstan',Time='1150.0',A='0.0',B='1.0')
    plan.value((clock,'local_param:Time Based'),True)
    link((switch,'output:True'),clock)
    dest=vec3_str(spec['end'])
    motion=node('Interpolator Vector','Hoist',A=vec3_str(spec['start']),B=dest)
    plan.wire((clock,'output_param:Progression'),(motion,'input_param:Value'))
    move=node('Set Position','Lift Deck')
    target(move,deck)
    plan.wire((motion,'output_param:C'),(move,'input_param:Position'))
    link((clock,'output:Loop Out'),motion)
    link((motion,'output:Out'),move)
    key=resolve_target(context.objects_by_name,spec['key'])
    flight=node('Interpolator Vector','Return Star', A=vec3_str(spec['origin']), B=vec3_str(spec['socket']))
    plan.wire((clock,'output_param:Progression'),(flight,'input_param:Value'))
    follow=node('Set Position','Star Flight')
    target(follow,key)
    plan.wire((flight,'output_param:C'),(follow,'input_param:Position'))
    link((move,'output:Out'),flight)
    link((flight,'output:Out'),follow)
    plan.link(graph,(follow,'output:Out'),(clock,'input:Loop In'),delay=1)
    snap=node('Set Position','Engage Pins',Position=dest)
    target(snap,deck)
    insert=node('Set Position','Seat Star',Position=vec3_str(spec['socket']))
    target(insert,key)
    link((clock,'output:Out'),insert)
    link((insert,'output:Out'),snap)
    # Reuse the exact 10 x 1 x 10 convex hull of the first lift. Decoration is visual.
    hull=context.meshes_by_object[spec['shape']]
    body=node('Physicalize','Lock Deck',**{
        'Fixed ?':True,'Friction':'0.8','Elasticity':'0.0','Mass':'100',
        'Start Frozen':False,'Enable Collision':True,'Automatic Calculate Mass Center':True,
        'Linear Speed Dampening':'0.1','Rot Speed Dampening':'0.1',
        'Collision Surface':spec['id']+'_Surf','Convex':f'object:{hull}'})
    target(body,deck)
    plan.link(graph,(snap,'output:Out'),(body,'input:Physicalize'))
    ready=node('Send Message','Dock Signal',Dest=f'object:{owner}')
    target(ready,owner)
    plan.value((ready,'input_param:Message'),spec['id']+'_Docked',message=True)
    link((body,'output:Out1'),ready)
    # The matching orbit is motionless until this deck becomes solid.
    ring=resolve_target(context.objects_by_name,spec['ring'])
    spin=node('Linear Progression','Sidereal Period',Time=str(spec['period_ms']),
              A='0.0',B=str(spec['radians']))
    plan.value((spin,'local_param:Time Based'),True)
    link((ready,'output:Out'),spin)
    for port in ('Loop Out','Out'):
        turn=node('Rotate','Precess '+port,**{'Axis Of Rotation':'0,1,0','Hierarchy':True})
        target(turn,ring)
        plan.wire((spin,'output_param:Delta'),(turn,'input_param:Angle Of Rotation'))
        link((spin,'output:'+port),turn)
        plan.link(graph,(turn,'output:Out'),(spin,'input:Loop In' if port=='Loop Out' else 'input:In'),delay=1)

PIECE_CATALOG._specs['crossing']=PieceSpec('crossing','freeform',False,frozenset({'crossing'}))
PIECE_REGISTRY.register('crossing', lay_crossing)
ROUTE_SCRIPT_COMPILERS.register('star_lock', lambda idx,entry,state:entry)
SCRIPT_SCHEDULERS.register('star_lock',dict)
SCRIPT_EMITTERS.register('star_lock',emit_lock)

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
