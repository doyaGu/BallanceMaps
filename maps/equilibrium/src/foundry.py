"""Author one-shot mechanical interlocks as ordinary Virtools building blocks."""
from ballance.core.behavior_graph import START_ACTIVATE_RESET, bb_guid, type_guid, op_guid, resolve_target, vec3_str
from ballance.core.scripts import SCRIPT_EMITTERS, SCRIPT_SCHEDULERS
from ballance.route.scripts import ROUTE_SCRIPT_COMPILERS

ENTITY='5B8A05D5-31EA28D4'
SENSE='5321CACB-DCDC5213'


def lock(plan,owner,spec,context):
    key=spec['id']
    graph=plan.graph(owner,key+' governor')
    plan.set_activity(graph,START_ACTIVATE_RESET)
    start=plan.add_io(graph,'input','Start')
    plan.set_io_active(start,True)

    def ref(name):
        return 'object:'+str(resolve_target(context.objects_by_name,name))
    def node(kind,label,**args):
        return plan.node(graph,SENSE if kind=='Range' else bb_guid(kind),label,args)
    def link(source,dest,pin='In',delay=0):
        plan.link(graph,source,(dest,'input:'+pin),delay=delay)
    def message(source,label):
        sender=node('Send Message',key+' '+label,Dest='object:'+str(owner))
        plan.value((sender,'target'),'object:'+str(owner))
        plan.value((sender,'input_param:Message'),'EQ_'+key+'_'+label,message=True)
        link(source,sender)
        return sender,'output:Out'

    # Wait for the stock level to instantiate its sector elements.
    cell=node('Get Cell','Read active sector',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    test=node('Binary Switch','Station loaded')
    active=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Current',
         (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Sector',spec['sector']))
    plan.wire(active,(test,'input_param:Condition'))
    gate=spec.get('gate')
    if gate:
        keyhole=node('Physicalize','Close '+gate,**{'Fixed ?':True,'Friction':'0.8',
             'Elasticity':'0.0','Mass':'150','Start Frozen':False,'Enable Collision':True,
             'Automatic Calculate Mass Center':True,'Linear Speed Dampening':'0.1',
             'Rot Speed Dampening':'0.1','Collision Surface':gate+'_Surface',
             'Convex':f"object:{context.meshes_by_object[gate]}"})
        plan.value((keyhole,'target'),ref(gate))
        link(start,keyhole,'Physicalize')
        link((keyhole,'output:Out1'),cell,delay=75)
    else:
        link(start,cell,delay=75)
    link((cell,'output:Found'),test)
    link((test,'output:False'),cell,delay=20)
    trigger=(test,'output:True')
    for i,(material,target,radius) in enumerate(spec['required']):
        body=plan.operation(graph,'428009B4-1CAA5C78',ENTITY,'Load '+str(i),
                plan.local(graph,type_guid('String'),'Entity '+str(i),material))
        check=node('Range','Socket '+str(i),**{'Distance':str(radius),'Object B':ref(target),'Barycenter':False})
        plan.wire(body,(check,'input_param:Object A'))
        link(trigger,check)
        for event in ('Out Range','Exit Range'):
            link((check,'output:'+event),cell,delay=3)
        join=node('Identity','Seated '+str(i),**{'pIn 0':'1.0'})
        for event in ('In Range','Enter Range'):
            link((check,'output:'+event),join)
        trigger=(join,'output:Out')
    signal=message(trigger,'Engaged')
    clock=node('Linear Progression','Draw pin',Time=str(float(spec['time'])),A='0.0',B='1.0')
    plan.value((clock,'local_param:Time Based'),True)
    if gate:
        link(signal,keyhole,'Unphysicalize')
        signal=(keyhole,'output:Out2')
    link(signal,clock)
    tick=(clock,'output:Loop Out')
    final=(clock,'output:Out')
    for name,(origin,end) in spec['moves'].items():
        interp=node('Interpolator Vector','Travel '+name,A=vec3_str(origin),B=vec3_str(end))
        plan.wire((clock,'output_param:Progression'),(interp,'input_param:Value'))
        link(tick,interp)
        pos=node('Set Position','Translate '+name)
        plan.value((pos,'target'),ref(name))
        plan.wire((interp,'output_param:C'),(pos,'input_param:Position'))
        link((interp,'output:Out'),pos)
        tick=(pos,'output:Out')
        seat=node('Set Position','Stop '+name,Position=vec3_str(end))
        plan.value((seat,'target'),ref(name))
        link(final,seat)
        final=(seat,'output:Out')
    link(tick,clock,'Loop In',delay=1)
    # No moving collider catches the player. Enable the bridge at the stop.
    for name in spec['decks']:
        mesh=context.meshes_by_object[name]
        deck=node('Physicalize','Latch '+name,**{'Fixed ?':True,'Friction':'0.8',
            'Elasticity':'0.0','Mass':'150','Start Frozen':False,'Enable Collision':True,
            'Automatic Calculate Mass Center':True,'Linear Speed Dampening':'0.1',
            'Rot Speed Dampening':'0.1','Collision Surface':name+'_Surface','Convex':f'object:{mesh}'})
        plan.value((deck,'target'),ref(name))
        link(final,deck,'Physicalize')
        final=deck,'output:Out1'
    message(final,'Locked')


ROUTE_SCRIPT_COMPILERS.register('interlock',lambda i,entry,state:entry)
SCRIPT_SCHEDULERS.register('interlock',dict)
SCRIPT_EMITTERS.register('interlock',lock)
