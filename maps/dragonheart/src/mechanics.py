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
from puzzles import PUZZLES,positions
from ballance.route.adapters.primitives import lay_area, lay_road
from ballance.core.geometry import at

PORTS={'Drum':(-1,1),'Lamp':(1,1),'Carp':(-1,-1),'Prism':(1,-1)}
ORDER=['Drum','Lamp','Carp','Prism']
@PIECE_REGISTRY.decorator('road',replace=True)
def trail(layout,sector,part,piece,track):
    label=piece.get('id','')
    if label.endswith('Leave'):
        layout.tourStart=len(layout.points)-1
    if label=='Causeway':
        path=[]
        for i,key in enumerate(ORDER):
            a,b=PORTS[key]
            pts=layout.tours[key]
            if key=='Carp' and i and ORDER[i-1]=='Prism':
                path+=pts[layout.junction+1:]
            else:
                path+=[[80+a*32.5,b*47.5]]+pts
            if key=='Prism':
                path+=[[47.5,-190]]
                if i+1<len(ORDER) and ORDER[i+1]=='Carp':continue
                path+=layout.tours['Carp'][:layout.junction][::-1]+[[47.5,-47.5]]
            else:
                path+=[[80+a*47.5,b*32.5]]
            path+=[[80,0]]
        layout.points[-1:-1]=path
    result=lay_road(layout,sector,part,piece,track)
    if label.endswith('Home'):
        layout.tours[label[:-4]]=layout.points[layout.tourStart:]
    return result

@PIECE_REGISTRY.decorator('area',replace=True)
def room(layout,sector,part,piece,track):
    p,d,h=track.p,track.d,track.h
    name=piece.get('id')
    if name=='Heart':
        result=lay_area(layout,sector,part,dict(piece,branches=[],railings=True),track)
        layout.tours={}
        for br in piece['branches']:
            key=br['id'][:-4]
            a,b=PORTS[key]
            track.forks.append(((80+a*32.5,b*60),(0,b),h,layout.floors,br,'area'))
            if key!='Prism':
                layout.name_node(br['to'],layout.floors,h,[((80+60*a,b*32.5),(a,0))])
        return result
    result=lay_area(layout,sector,part,piece,track)
    if any(b.get('push') for b in piece.get('branches',[])):
        # Stop behind the loose boulder before making first contact.
        del layout.points[-5]
    if name=='Choices':layout.junction=len(layout.points)-2-layout.tourStart
    if name=='Drum':
        # Cantilever the near edge above the submerged road's camera corridor.
        del layout.pillars[-4:-2]
    if name in PUZZLES:
        game=PUZZLES[name]
        if not hasattr(layout,'temples'):layout.temples={}
        layout.temples[name]=(sector,p,d,h)
        layout.points[-2:-1]=[list(at(p,d,s,r)) for s,r in positions(game,game.path)]
    return result

EXTRA={'Sense':'5321CACB-DCDC5213','Show':'A85A213A-EF78D52A','Hide':'31D97D82-78D54D98'}
def emit_puzzle(plan,owner,spec,context):
    name=spec['id']
    puzzle=PUZZLES[name]
    g=plan.graph(owner,name+' Temple')
    plan.set_activity(g,START_ACTIVATE_RESET)
    start=plan.add_io(g,'input','Start')
    plan.set_io_active(start,True)
    def node(kind,label,**args):
        return plan.node(g,EXTRA[kind] if kind in EXTRA else bb_guid(kind),label,args)
    def ref(suffix):
        return 'object:'+str(resolve_target(context.objects_by_name,name+suffix))
    def link(src,b,pin='In',delay=0):
        plan.link(g,src,(b,'input:'+pin),delay=delay)
    def step(source,kind,label,target=None,**params):
        n=node(kind,label,**params)
        if target:plan.value((n,'target'),ref(target))
        link(source,n)
        return (n,'output:Out')
    def announce(source,label):
        n=node('Send Message','Gong '+label,Dest='object:'+str(owner))
        plan.value((n,'target'),'object:'+str(owner))
        plan.value((n,'input_param:Message'),'Gong_'+name+'_'+label,message=True)
        link(source,n)
        return (n,'output:Out')
    state=plan.local(g,type_guid('Float'),'Board',str(float(puzzle.initial)))
    def write(value):
        n=node('Identity','Remember '+str(value),**{'pIn 0':str(float(value))})
        plan.wire((n,'output_param:pOut 0'),state)
        return n
    # A 10 by 10 portcullis foot blocks the causeway until the game is solved.
    phys=node('Physicalize','Seal Pass',**{
        'Fixed ?':True,'Friction':'0.8','Elasticity':'0.0','Mass':'150',
        'Start Frozen':False,'Enable Collision':True,'Automatic Calculate Mass Center':True,
        'Linear Speed Dampening':'0.1','Rot Speed Dampening':'0.1',
        'Collision Surface':name+'_Doors','Convex':f"object:{context.meshes_by_object['Elev_Cloud_Platform']}"})
    plan.value((phys,'target'),ref('_Gate'))
    init=write(puzzle.initial)
    link(start,init)
    link((init,'output:Out'),phys,'Physicalize')
    # The sector test polls slowly until the player arrives. Each plate
    # responds only on entry, even if the ball stops on it for a long time.
    table=plan.by_name(g,'IngameParameter',type_guid('Array'))
    cell=node('Get Cell','Read District',**{'Row Index':0,'Column Index':1})
    plan.wire(table,(cell,'target'))
    is_here=plan.operation(g,op_guid('Equal'),type_guid('Boolean'),'In Room',
        (cell,'output_param:Cell Value'),plan.local(g,type_guid('Integer'),'District',spec['sector']))
    test=node('Binary Switch','Is Active')
    plan.wire(is_here,(test,'input_param:Condition'))
    link((phys,'output:Out1'),cell,delay=45)
    link((cell,'output:Found'),test)
    link((test,'output:False'),cell,delay=20)
    player=plan.operation(g,'428009B4-1CAA5C78',ENTITY,'Player',
        plan.local(g,type_guid('String'),'Material','Ball_'+puzzle.ball))
    # One shared display writer per destination and one eraser per source.
    writers={i:write(i) for i in puzzle.states}
    for i,w in writers.items():
        updated=step((w,'output:Out'),'Show','Illuminate '+str(i),'_Scene'+str(i),Hierarchy=False)
        signal=announce(updated,'State'+str(i))
        if i==puzzle.goal:
            link(signal,phys,'Unphysicalize')
    for k in range(len(puzzle.offsets)):
        pad=node('Sense','Pressure '+str(k),**{'Distance':'4.65','Barycenter':False,
                                               'Object B':ref('_Pad'+str(k))})
        plan.wire(player,(pad,'input_param:Object A'))
        link((test,'output:True'),pad)
        for event in ('In Range','Exit Range','Out Range'):
            link((pad,'output:'+event),pad,delay=2)
        src=(pad,'output:Enter Range')
        check=node('Switch On Parameter','Already Open',**{'Pin 1':str(float(puzzle.goal))})
        plan.wire(state,(check,'input_param:Test'))
        link(src,check)
        pressed=announce((check,'output:None'),'Pad'+str(k))
        link(pressed,pad,delay=2)
        src=pressed
        for i,edges in puzzle.edges.items():
            cmp=node('Switch On Parameter',f'From {i} Via {k}',**{'Pin 1':str(float(i))})
            plan.wire(state,(cmp,'input_param:Test'))
            link(src,cmp)
            change=step((cmp,'output:Out 1'),'Hide','Erase '+str(i),'_Scene'+str(i),Hierarchy=False)
            link(change,writers[edges[k]])
            src=(cmp,'output:None')
    # Two linked motions. The gate sinks and a piece of the dragon rises.
    sound=announce((phys,'output:Out2'),'Open')
    sound=step(sound,'Show','Wake Dragon',spec['reveal'],Hierarchy=False)
    timer=node('Linear Progression','Awaken',Time='1480.0',A='0.0',B='1.0')
    plan.value((timer,'local_param:Time Based'),True)
    link(sound,timer)
    tick=(timer,'output:Loop Out')
    final=(timer,'output:Out')
    for obj,pose in spec['motions'].items():
        a,b=map(vec3_str,pose)
        interpolate=node('Interpolator Vector','Animate '+obj,A=a,B=b)
        plan.wire((timer,'output_param:Progression'),(interpolate,'input_param:Value'))
        link(tick,interpolate)
        move=node('Set Position','Move '+obj)
        plan.value((move,'target'),ref(obj))
        plan.wire((interpolate,'output_param:C'),(move,'input_param:Position'))
        link((interpolate,'output:Out'),move)
        tick=(move,'output:Out')
        final=step(final,'Set Position','Seat '+obj,obj,Position=b)
    link(tick,timer,'Loop In',delay=1)
    bridge=node('Physicalize','Set Keystones',**{
        'Fixed ?':True,'Friction':'0.8','Elasticity':'0.0','Mass':'150',
        'Start Frozen':False,'Enable Collision':True,'Automatic Calculate Mass Center':True,
        'Linear Speed Dampening':'0.1','Rot Speed Dampening':'0.1',
        'Collision Surface':name+'_Deck','Convex':f"object:{context.meshes_by_object['Elev_Cloud_Platform']}"})
    plan.value((bridge,'target'),ref('_Link'))
    link(final,bridge,'Physicalize')
    announce((bridge,'output:Out1'),'Clear')

ROUTE_SCRIPT_COMPILERS.register('gong',lambda idx,entry,state:entry)
SCRIPT_SCHEDULERS.register('gong',dict)
SCRIPT_EMITTERS.register('gong',emit_puzzle)
