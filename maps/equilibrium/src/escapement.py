"""Native block graph for three linked four-detent roadways."""
from ballance.core.behavior_graph import type_guid,op_guid
from foundry import ENTITY
from gear_states import START,DIALS
from calibre import name,pin

def clocks(plan,graph,start,origins,node,ref,link,event,physics,pose,move):
    def port(n,s='Out'):return n,'output:'+s
    def join(*sources,delay=0):
        n=node('Identity','Seat and release',**{'pIn 0':'1.0'})
        for src in sources:link(src,n,delay=delay)
        return port(n)
    player=plan.operation(graph,'428009B4-1CAA5C78',ENTITY,'Wood operator',
        plan.local(graph,type_guid('String'),'Operator kind','Ball_Wood'))
    def sense(src,body,eye,r):
        n=node('Range','Sense '+eye,**{'Distance':str(r),'Object B':ref(eye),'Barycenter':False})
        if body:plan.value((n,'input_param:Object A'),ref(body))
        else:plan.wire(player,(n,'input_param:Object A'))
        link(src,n)
        return join(port(n,'Enter Range'),port(n,'In Range')),join(port(n,'Exit Range'),port(n,'Out Range'))
    cell=node('Get Cell','Await engine house',**{'Row Index':0,'Column Index':1})
    plan.wire(plan.by_name(graph,'IngameParameter',type_guid('Array')),(cell,'target'))
    here=plan.operation(graph,op_guid('Equal'),type_guid('Boolean'),'Engine house',
        (cell,'output_param:Cell Value'),plan.local(graph,type_guid('Integer'),'CP4',5))
    enter=node('Binary Switch','CP4 reached')
    plan.wire(here,(enter,'input_param:Condition'))
    link(start,cell,delay=75)
    link(port(cell,'Found'),enter)
    link(port(enter,'False'),cell,delay=15)
    live=port(enter,'True')
    dirs=([0,0,1],[1,0,0],[0,0,-1],[-1,0,0])
    def meshes(i):return [s+str(i) for s in ('CogDeck','CogRim','CogBody')]
    for i,q in enumerate(START[:3]):
        for obj in meshes(i):
            n=node('Set Orientation','Park '+obj,obj,Up='0,1,0',Dir=','.join(map(str,dirs[q])))
            link(live,n)
            live=port(n)
        live=physics(live,meshes(i)[0])
    scan=node('Identity','Ready for next drive',**{'pIn 0':'1.0'})
    link(live,scan)
    missed=port(scan)
    commands={}
    for k in DIALS:
        hit,missed=sense(missed,None,name(k),4.0)
        commands[k]=event(hit,'Gear_'+name(k))
    link(missed,scan,delay=2)
    # Every drive has one shared B turn. Only one poll chain runs at
    # a time. The gold pins encode the actual seated angles in the NMO.
    def turn(src,i,sign):
        objects=meshes(i)
        test=physics(src,objects[0],'remove')
        seated=[]
        for q in range(4):
            if q<3:run,test=sense(test,'Hand'+str(i),'Tick'+str(i)+str(q),.7)
            else:run=test
            to=(q+sign)%4
            run=move(run,objects,dirs[q],dirs[to],1100,yaw=True)
            seated.append(pose(run,'Hand'+str(i),pin(i,to)))
        return physics(join(*seated),objects[0])
    settled=[]
    for sign,label in [(1,'+'),(-1,'-')]:
        a=commands['A'+label]
        b=commands['B'+label]
        turn(a,0,sign)
        free,_=sense(b,'PawlPin','PawlSeat0',.75)
        turn(free,2,-sign)
        settled.append(turn(join(a,commands['B'+('-' if sign==1 else '+')]),1,-sign))
    loose,held=sense(commands['C'],'PawlPin','PawlSeat0',.75)
    for src,i in ((loose,0),(held,1)):
        end=move(src,['PawlPin'],origins['PawlSeat'+str(i)],origins['PawlSeat'+str(1-i)],680,False)
        settled.append(event(end,'Gear_'+('Lock' if i==0 else 'Release')))
    test=event(join(*settled,delay=4),'Gear_Seated')
    failed=[]
    for i in range(3):
        test,miss=sense(test,'Hand'+str(i),'Tick'+str(i)+'0',.7)
        failed.append(miss)
    test,miss=sense(test,'PawlPin','PawlSeat1',.75)
    failed.append(miss)
    # Hysteresis. Rolling onto the same pad again requires rolling off first.
    clear=node('Identity','Wait until pads are clear',**{'pIn 0':'1.0'})
    for src in failed:link(src,clear)
    check=port(clear)
    for key in DIALS:
        on,check=sense(check,None,name(key),5.0)
        link(on,clear,delay=3)
    link(check,scan,delay=1)
    done=event(test,'Gear_Meshed')
    done=move(done,['AscentKey','AscentTrim'],origins['AscentKey'],[125,-180.7,-178],1800,False)
    event(physics(done,'AscentKey'),'Gear_Open')
