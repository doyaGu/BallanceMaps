"""Compile the west scale as one Virtools graph. Each sensor advances exactly one ratchet."""
from ballance.core.behavior_graph import (
    START_ACTIVATE_RESET, bb_guid, type_guid, op_guid, resolve_target, vec3_str,
)
from ballance.core.scripts import SCRIPT_EMITTERS, SCRIPT_SCHEDULERS
from ballance.route.scripts import ROUTE_SCRIPT_COMPILERS
from foundry import SENSE, ENTITY


def scale(plan, owner, spec, context):
    graph = plan.graph(owner, 'West weigh house')
    plan.set_activity(graph, START_ACTIVATE_RESET)
    start = plan.add_io(graph, 'input', 'Start')
    plan.set_io_active(start, True)
    origins = spec['origins']

    def ref(name):
        return 'object:' + str(resolve_target(context.objects_by_name, name))

    def link(src, dest, pin='In', delay=0):
        plan.link(graph, src, (dest, 'input:' + pin), delay=delay)

    def node(kind, label, target=None, **pins):
        n = plan.node(graph, SENSE if kind == 'Range' else bb_guid(kind), label, pins)
        if target:
            plan.value((n,'target'),ref(target))
        return n

    def event(src, label):
        n=node('Send Message',label,Dest='object:'+str(owner))
        plan.value((n,'target'),'object:'+str(owner))
        plan.value((n,'input_param:Message'),('EQ_'+label if label.startswith(('East_','North_','South_','Wind_','Axis_','Vault_','Gear_','Sky_','Court_','Mill_')) else 'EQ_West_'+label),message=True)
        link(src,n)
        return n,'output:Out'

    def poll(src,body,eye,radius,second=None,rival=None):
        # Use actual positions of the two independent rigid bodies. Only the
        # lever and the reverse approach use the current player's position.
        check=node('Range','Test '+eye,**{'Distance':str(radius),'Object B':ref(eye),'Barycenter':False})
        if body in ('Ball_Wood','Ball_Stone','Ball_Paper'):
            ball=plan.operation(graph,'428009B4-1CAA5C78',ENTITY,'Operator',
                plan.local(graph,type_guid('String'),eye+' operator',body))
            plan.wire(ball,(check,'input_param:Object A'))
        else:
            plan.value((check,'input_param:Object A'),ref(body))
        link(src,check)
        retry=check
        if second:
            # A single polling loop, so the first selected die disables the other one.
            retry=node('Range','Test '+second,**{'Distance':str(radius),'Object B':ref(second),'Barycenter':False})
            if rival:
                plan.value((retry,'input_param:Object A'),ref(rival))
            elif body=='Ball_Wood':
                plan.wire(ball,(retry,'input_param:Object A'))
            else:
                plan.value((retry,'input_param:Object A'),ref('OutsideRoll'))
            for pin in ('Exit Range','Out Range'):
                link((retry,'output:'+pin),check,delay=2)
        for pin in ('Exit Range','Out Range'):
            link((check,'output:'+pin),retry,delay=2)
        join=node('Identity','Accept '+eye,**{'pIn 0':'1.0'})
        for pin in ('Enter Range','In Range'):
            link((check,'output:'+pin),join)
        if second:
            other=node('Identity','Accept '+second,**{'pIn 0':'1.0'})
            for pin in ('Enter Range','In Range'):
                link((retry,'output:'+pin),other)
            return (join,'output:Out'),(other,'output:Out')
        return join,'output:Out'

    def physics(src, name, mode='fixed', mass=1.0):
        n=node('Physicalize',mode+' '+name,name,**{
            'Fixed ?':mode=='fixed','Friction':'0.65','Elasticity':'0.0',
            'Mass':str(mass),'Start Frozen':False,'Enable Collision':True,
            'Automatic Calculate Mass Center':True,'Linear Speed Dampening':'0.10',
            'Rot Speed Dampening':'0.16','Collision Surface':name+'_Surface',
            'Convex':'object:'+str(context.meshes_by_object[name])})
        link(src,n,'Unphysicalize' if mode=='remove' else 'Physicalize')
        return n,'output:Out2' if mode=='remove' else 'output:Out1'

    def pose(src,name,point):
        n=node('Set Position','Seat '+name,name,Position=vec3_str(point))
        link(src,n)
        return n,'output:Out'

    def elevate(src,name,offset,ms):
        origin=origins[name]
        return move(src,[name],origin,[origin[0],origin[1]+offset,origin[2]],ms,False)

    def move(src,names,a,b,ms,rotate=True,*,yaw=False):
        # The hinge is the local origin. Vary the up vector, keeping the axle
        # parallel to world Z. Only an immobile, fully seated leaf is solid.
        clock=node('Linear Progression','Ratchet '+names[0],Time=str(float(ms)),A='0.0',B='1.0')
        plan.value((clock,'local_param:Time Based'),True)
        link(src,clock)
        interp=node('Interpolator Vector','Traverse',A=vec3_str(a),B=vec3_str(b))
        plan.wire((clock,'output_param:Progression'),(interp,'input_param:Value'))
        link((clock,'output:Loop Out'),interp)
        loop=(interp,'output:Out')
        end=(clock,'output:Out')
        for name in names:
            kind='Set Orientation' if rotate else 'Set Position'
            pin=('Dir' if yaw else 'Up') if rotate else 'Position'
            args=(dict(Up='0,1,0') if yaw else dict(Dir='0,0,1')) if rotate else {}
            now=node(kind,'Move '+name,name,**args)
            plan.wire((interp,'output_param:C'),(now,'input_param:'+pin))
            link(loop,now)
            loop=now,'output:Out'
            last=node(kind,'Seat '+name,name,**args,**{pin:vec3_str(b)})
            link(end,last)
            end=last,'output:Out'
        link(loop,clock,'Loop In',delay=1)
        return end

    if spec.get('origin'):
        import mill
        mill.script(plan,graph,start,node,link,event,physics,pose,elevate,move,poll,origins)
    if spec.get('home'):
        import court
        court.script(plan,graph,start,spec,node,ref,link,event,physics,pose,elevate,move,poll)
    if spec.get('skyway'):
        import skyway
        skyway.script(plan,graph,start,origins,node,ref,link,event,physics,pose,elevate,move,poll)
    if spec.get('calibre'):
        from escapement import clocks
        clocks(plan,graph,start,origins,node,ref,link,event,physics,pose,move)

    def tip(src,a,b):
        return move(src,['BalanceBeam','BalanceRibs'],[a,1,0],[b,1,0],1350)

    # One graph, no polling after completion. Retain physical state across
    # stock Ball Off / restart-point respawns within the same game.
    read=node('Get Cell','Read active sector',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(read,'target'))
    active=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'West in service',
            (read,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Sector',2))
    switch=node('Binary Switch','CP1 passed')
    plan.wire(active,(switch,'input_param:Condition'))
    link(start,read,delay=75)
    link((read,'output:Found'),switch)
    # The CP2 practice start has no prior progress. Initialise once on
    # either sector, with no reset when the player returns to an old room.
    at_three=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Service entrance',
        (read,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Below',3))
    service=node('Binary Switch','CP2 practice')
    plan.wire(at_three,(service,'input_param:Condition'))
    link((switch,'output:False'),service)
    link((service,'output:False'),read,delay=15)
    once=node('Identity','Start the four districts',**{'pIn 0':'1.0'})
    link((switch,'output:True'),once)
    link((service,'output:True'),once)
    launch=(once,'output:Out')
    if spec.get('race'):
        track=launch
        for gate in ('StartBolt','RaceBolt','CatchBolt'):
            track=physics(track,gate)
        track=physics(track,'Pacer','rolling',.85)
        track=event(poll(track,'Pacer','RaceStart',5.3),'Axis_Launch')
        # No clock. The marble reaching its cup ends the race. The longer
        # way around remains solid even if the player falls or arrives late.
        elevate(physics(track,'StartBolt','remove'),'StartBolt',-8,520)
        win,late=poll(track,'Ball_Wood','RaceLine',5.35,'RaceCup','Pacer')
        win=event(win,'Axis_Sprint')
        elevate(physics(win,'RaceBolt','remove'),'RaceBolt',-8,540)
        late=event(late,'Axis_Outside')
        settled=node('Identity','Wait for real arrival',**{'pIn 0':'1.0'})
        link(poll(win,'Pacer','RaceCup',5.35),settled)
        link(late,settled)
        caught=event((settled,'output:Out'),'Axis_Finish')
        caught=physics(caught,'Pacer','remove')
        caught=physics(pose(caught,'Pacer',[162,-124.45,-280]),'Pacer')
        elevate(physics(caught,'CatchBolt','remove'),'CatchBolt',-8,660)
    def seat(src,name):
        if spec.get('shuttle'):
            elevate(src,'JunctionNeedleWest' if name=='FreightLeaf' else 'JunctionNeedleNorth',-1.07,650)
        elevate(src,'WestFlag' if name=='FreightLeaf' else 'NorthFlag',-5,900)
        # Each transport takes up half the slack, leaving an eight-unit step.
        pos=origins[name]
        return move(src,[name,name+'Trim'],pos,[pos[0],(pos[1]-60.7)/2,pos[2]],1850,False)
    bolt=physics(launch,'SpindleBolt')
    bolt=poll(bolt,'FreightLeaf','CargoSocket',8.01)
    bolt=poll(bolt,'BreezeLeaf','AirSocket',8.01)
    if spec.get('shuttle'):elevate(bolt,'JunctionNeedleSouth',1.07,420)
    bolt=poll(bolt,'Ball_Wood','KeyPlate',7)
    bolt=elevate(physics(bolt,'SpindleBolt','remove'),'SpindleBolt',-7,1000)
    bolt=event(bolt,'Axis_Open')
    bolt=physics(bolt,'ClutchBall','rolling',.9)
    bolt=event(poll(bolt,'ClutchBall','ClutchCup',3.45),'Axis_Caught')
    bolt=physics(bolt,'ClutchBall','remove')
    bolt=physics(pose(bolt,'ClutchBall',origins['ClutchCup']),'ClutchBall')
    for name in ('BreezeLeaf','FreightLeaf'):
        x,h,z=origins[name]
        bolt=move(bolt,[name,name+'Trim'],[x,(h-60.7)/2,z],[x,-60.7,z],1350,False)
        bolt=physics(bolt,name)
    event(bolt,'Axis_Level')
    # The vault is independent of earlier districts, including CP3 practice.
    cell=node('Get Cell','Read vault sector',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    here=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Below clock',
        (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'Vault',4))
    enter=node('Binary Switch','CP3 passed')
    plan.wire(here,(enter,'input_param:Condition'))
    link(start,cell,delay=75)
    link((cell,'output:Found'),enter)
    link((enter,'output:False'),cell,delay=15)
    v=enter,'output:True'
    for name in ('LoanSpan','PropWalk','Notch','BoreWest','BoreEast','GuideWest','GuideEast','RopeLatch','AxleKey'):
        v=physics(v,name)
    v=physics(v,'PropDrum','rolling',.95)
    exchange=spec.get('exchange',False)
    if exchange:
        for name in ('ReedSpan','NearStop','FarStop','PaperShutter','WindLatch'):
            v=physics(v,name)
        picks=poll(v,'Ball_Wood','LoanCrank',5.6,'ReedCrank')
        joined=node('Identity','The load has a landing',**{'pIn 0':'1.0'})
        for branch,name,stop in zip(picks,('LoanSpan','ReedSpan'),('NearStop','FarStop')):
            b=event(branch,'Vault_'+name)
            b=physics(b,name,'remove')
            x,y,z=origins[name]
            beams=[name,name+'Trim']
            # Slide below the axle, avoiding the surface of the surviving bridge.
            b=move(b,beams,[x,y,z],[x,y-6,z],480,False)
            b=move(b,beams,[x,y-6,z],[x,y-6,40],2800,False)
            b=move(b,beams,[x,y-6,40],[x,y,40],480,False)
            b=physics(b,name)
            b=elevate(physics(b,stop,'remove'),stop,-8,670)
            link(b,joined)
        v=event((joined,'output:Out'),'Vault_Borrowed')
    else:
        v=event(poll(v,'Ball_Wood','LoanCrank',6.3),'Vault_Crank')
        v=physics(v,'LoanSpan','remove')
        # Lower the borrowed beam below the central crossing while in transit.
        beam=['LoanSpan','LoanBands']
        v=move(v,beam,origins['LoanSpan'],[-410,-190.7,-170],700,False)
        v=move(v,beam,[-410,-190.7,-170],[-410,-190.7,40],3500,False)
        v=move(v,beam,[-410,-190.7,40],[-410,-180.7,40],700,False)
        v=event(physics(v,'LoanSpan'),'Vault_Borrowed')
    v=elevate(physics(v,'Notch','remove'),'Notch',-8,650)
    v=event(poll(v,'PropDrum','PropCatch',3.1),'Vault_Unloaded')
    v=physics(v,'PropDrum','remove')
    v=physics(pose(v,'PropDrum',origins['PropCatch']),'PropDrum')
    v=physics(v,'PropWalk','remove')
    if exchange:
        x,y,z=origins['PropWalk']
        v=move(v,['PropWalk'],[x,y,z],[x,y-13.5,z+28],2100,False)
        v=physics(v,'PropWalk')
    else:
        v=elevate(v,'PropWalk',-28,2100)
    v=elevate(v,'ReturnWalk',28,2100)
    v=physics(v,'ReturnWalk')
    v=elevate(physics(v,'RopeLatch','remove'),'RopeLatch',-9,800)
    v=event(v,'Vault_Withdrawn')
    if exchange:
        v=event(poll(v,'Ball_Paper','VaultWindEye',6.4),'Vault_Returned')
        v=elevate(physics(v,'WindLatch','remove'),'WindLatch',-8,625)
        v=event(poll(v,'Ball_Paper','LoanCrank',6.4),'Vault_Through')
        v=elevate(physics(v,'PaperShutter','remove'),'PaperShutter',-8,760)
    v=physics(physics(v,'AxleKey','remove'),'AxleKey','rolling',1.25)
    v=event(poll(v,'AxleKey','KeyBin',4.75),'Vault_Collected')
    v=physics(v,'AxleKey','remove')
    v=physics(pose(v,'AxleKey',origins['KeyBin']),'AxleKey')
    # A quarter turn of the exposed escapement clears the passage.
    v=move(v,['FreeWheel'],[0,0,1],[1,0,0],1250,yaw=True)
    for name in ('GuideWest','GuideEast'):
        v=elevate(physics(v,name,'remove'),name,-8,460)
    for name in ('BoreWest','BoreEast'):
        v=elevate(physics(v,name,'remove'),name,-8,660)
    event(v,'Vault_Open')
    s=launch
    for name in ('BalanceBeam','BalanceRibs'):
        orient=node('Set Orientation','Park '+name,name,Dir='0,0,1',Up='0.11,1,0')
        link(s,orient)
        s=orient,'output:Out'
    for name in ('NearPawl','FarPawl','UpperShutter','LoopShutter','BridgeBolt'):
        s=physics(s,name)
    s=physics(s,'Poise','rolling',1.25)
    s=poll(s,'Poise','NearSocket',2.45)
    s=physics(s,'Poise','remove')
    s=pose(s,'Poise',origins['NearSocket'][:1]+[spec['seat'][1],spec['seat'][2]])
    s=physics(s,'Poise')
    s=event(s,'Near')
    s=tip(s,.11,0)
    s=physics(s,'BalanceBeam')
    s=physics(s,'BridgeBolt','remove')
    s=elevate(s,'BridgeBolt',-6,400)
    s=event(s,'Crossing')

    s=poll(s,'Ball_Wood','SidingCrank',6.75)
    s=event(s,'Crank')
    s=elevate(s,'SidingLeaf',18,900)
    s=physics(s,'SidingLeaf')
    for gate in ('LoopShutter','NearPawl'):
        s=physics(s,gate,'remove')
        s=elevate(s,gate,-6,450)
    s=physics(s,'Poise','remove')
    s=physics(s,'Poise','rolling',1.25)
    s=event(s,'Siding')

    s=poll(s,'Poise','FarSocket',3.75)
    s=event(s,'Far')
    # Capture the roller at the far end while the heavy carriage descends.
    s=physics(s,'Poise','remove')
    s=pose(s,'Poise',spec['seat'])
    s=physics(s,'Poise')
    s=physics(s,'BalanceBeam','remove')
    s=tip(s,0,.235)
    s=physics(s,'BalanceBeam')
    s=physics(s,'Carriage','rolling',6.0)
    s=event(s,'Dispatched')
    s=poll(s,'Carriage','ReceiverSocket',2.35)
    s=physics(s,'Carriage','remove')
    s=pose(s,'Carriage',spec['bay'])
    s=physics(s,'Carriage')
    s=event(s,'Received')
    s=physics(s,'FarPawl','remove')
    s=elevate(s,'FarPawl',-6,500)

    # Approach from the other end before freeing the weight. No timer can
    # complete the middle stroke and a missed approach leaves the latch set.
    s=poll(s,'Ball_Wood','Backstop',5.8)
    s=event(s,'Return')
    s=elevate(s,'MiddlePawl',6,480)
    s=physics(s,'MiddlePawl')
    s=physics(s,'Poise','remove')
    s=physics(s,'Poise','rolling',1.25)
    s=poll(s,'Poise','MiddleSocket',3.6)
    s=physics(s,'Poise','remove')
    s=pose(s,'Poise',spec['centre'])
    s=physics(s,'Poise')
    s=event(s,'Middle')
    s=physics(s,'BalanceBeam','remove')
    s=tip(s,.235,.11)
    s=physics(s,'BalanceBeam')
    s=physics(s,'UpperShutter','remove')
    s=elevate(s,'UpperShutter',-6,800)
    s=event(s,'Ready')

    # The free ball can arrive before or after the paper player.
    # The physical end stop and stationary gallery make both waits safe.
    n=launch
    for name in ('SlatA','SlatB','SlatC'):
        n=physics(n,name)
    n=physics(n,'Courier','rolling',.75)
    n=poll(n,'Courier','Inbox',4.4)
    n=event(n,'North_Delivered')
    def open_leaf(src,name):
        return elevate(physics(src,name,'remove'),name,-6,720)
    for suffix in 'ABC':
        n=poll(n,'Ball_Paper','Pilot'+suffix,4.3)
        n=event(open_leaf(n,'Slat'+suffix),'North_'+suffix)

    # The heavy basket descends while the empty one rises. Both baskets
    # have rigid collision only at rest. No passenger is moved by script.
    q=launch
    for name in ('LoadLift','EmptyLift','QuayBolt','LockEast'):
        q=physics(q,name)
    q=physics(q,'AnchorRoll','rolling',1.55)
    q=event(poll(q,'AnchorRoll','LoadEye',6.2),'South_Loaded')
    q=physics(q,'AnchorRoll','remove')
    q=pose(q,'AnchorRoll',[-158,-34.48,600])
    q=physics(q,'AnchorRoll')
    # Leave the basket solid until the operator steps back onto shore.
    q=poll(q,'Ball_Wood','CapstanBrake',5.5)
    q=physics(q,'AnchorRoll','remove')
    q=physics(elevate(q,'LoadStop',6,480),'LoadStop')
    q=physics(q,'LoadLift','remove')
    q=physics(q,'EmptyLift','remove')
    move(q,['AnchorRoll'],[-158,-34.48,600],[-158,-54.48,600],2800,False)
    move(q,['LoadLift','LoadEye'],origins['LoadLift'],[-160,-56.7,600],2800,False)
    q=event(move(q,['EmptyLift','Board'],origins['EmptyLift'],[-160,-36.7,555],2800,False),'South_Raised')
    q=event(poll(q,'Ball_Wood','Cleat',4.8),'South_Armed')
    q=poll(q,'SlatC','WindEye',1.1)
    q=move(q,['EmptyLift','Board','Trolley'],[-160,-36.7,555],[-160,-36.7,520],2450,False)
    q=event(open_leaf(physics(q,'EmptyLift'),'QuayBolt'),'Wind_Moored')
    q=poll(q,'Ball_Paper','Board',4.4)
    seat(event(open_leaf(q,'LockEast'),'Wind_Open'),'BreezeLeaf')

    # A second independent branch starts at CP1. The same physical leaves
    # are removed, guided onto their seats, and made solid again at rest.
    def drop(src,key,x):
        name='Cast'+key
        pos=origins[name]
        src=elevate(src,'Clamp'+key,-5,400)
        released=physics(src,name,'remove')
        landed=move(released,[name,'Lace'+key],pos,[x,-.7,pos[2]],1360,False)
        return event(physics(landed,name),'East_'+('Outer' if x==452 else key))

    e=launch
    for name in ('CastA','CastB','CastC','MillGate'):
        e=physics(e,name)
    for hand in ('InsideRoll','OutsideRoll'):
        e=physics(e,hand)
    e=event(poll(e,'Ball_Wood','FarWitness',7.2),'East_Witness')
    e=drop(poll(e,'Ball_Stone','DieC',4.8),'C',480)
    for hand in ('InsideRoll','OutsideRoll'):
        e=physics(physics(e,hand,'remove'),hand,'rolling',1.3)
    inner,outer=poll(e,'InsideRoll','DieB',2.85,'OuterDie')
    merge=node('Identity','Second leaf seated',**{'pIn 0':'1.0'})
    link(drop(inner,'B',480),merge)
    link(drop(outer,'B',452),merge)
    drop(poll((merge,'output:Out'),'Ball_Stone','DieA',4.8),'A',480)

    # Send the original weight on the overhead cable. Both orderings wait
    # here until the A leaf is physically seated and the player pulls the lever.
    s=move(s,['CableYoke'],origins['CableYoke'],spec['bay'],2400,False)
    s=physics(s,'Carriage','remove')
    top=[spec['bay'][0],86,-120]
    end=[380,86,328]
    s=move(s,['Carriage','CableYoke'],spec['bay'],top,3700,False)
    s=move(s,['Carriage','CableYoke'],top,end,30600,False)
    s=move(s,['Carriage','CableYoke'],end,[380,19.33,328],3200,False)
    s=event(s,'East_Berthed')
    s=poll(s,'CastA','LandingEye',1.1)
    s=poll(s,'Ball_Wood','HaulLever',4.65)
    s=move(s,['CableYoke'],[380,19.33,328],[380,29,328],600,False)
    s=event(physics(s,'Carriage','rolling',6.0),'East_Released')
    s=poll(s,'Carriage','CapstanEye',1.6)
    s=physics(s,'Carriage','remove')
    s=event(physics(s,'Carriage'),'East_Docked')
    s=physics(s,'MillGate','remove')
    seat(event(elevate(s,'MillGate',-6,810),'East_Open'),'FreightLeaf')


ROUTE_SCRIPT_COMPILERS.register('weigh_house',lambda i,entry,state:entry)
SCRIPT_SCHEDULERS.register('weigh_house',dict)
SCRIPT_EMITTERS.register('weigh_house',scale)
