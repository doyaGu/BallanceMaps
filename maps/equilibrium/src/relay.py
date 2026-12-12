"""The three-district revision keeps the vault and the stock camera."""
import os,sys,hashlib,json
from workspace import MAP, configure
if __name__=='__main__':
    configure(view=any(op in ('viewer','film','shots') for op in sys.argv[1:]))
os.environ['OUT']=str(MAP/'build'/'Relay')
from build import assemble,out,project,release,nmo
if out!=MAP/'build'/'Relay':
    raise RuntimeError('Run relay.py as a standalone process')
from course import course,Layout,road,arc,curve,gold
from trial import simulate
from tide import pause,follow,district

from revision import route

def evidence(tag):
    data=json.loads((out/tag/'result.json').read_text())
    assert data['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    return data

def check():
    from math import dist
    from seam_check import check_seams
    from finish_check import inspect
    from verify import steering
    names='first depot viewer low northfirst eastfirst outside idle blocked race late inside drop recover loss retry scenic'.split()
    tests={name:evidence(name) for name in names}
    def events(tag):return [n for _,n in tests[tag]['signals']]
    for tag in ('viewer','low','northfirst','eastfirst','outside','retry','scenic'):
        d=tests[tag]
        assert d['finish'] and d['signals'][-1]==[d['finish'],'Level_Finish'],tag
        for key in ('EQ_East_Open','EQ_Wind_Open','EQ_Axis_Level','EQ_Vault_Open'):
            assert events(tag).count(key)==1,(tag,key)
        assert events(tag).count('Checkpoint reached')==4
    for tag in names:
        if tag not in ('drop','recover','loss','retry'):assert not tests[tag]['falls'],tag
    for a,b in [('drop','recover'),('loss','retry')]:
        assert tests[a]['falls']==tests[b]['falls'] and len(tests[b]['falls'])==1
        assert events(b).count('EQ_Axis_Launch')==1
        assert 'EQ_Wind_Open' in events(b)
    for tag in ('viewer','race','inside','late','retry','scenic'):
        signals=events(tag)
        assert signals.count('EQ_Axis_Launch')==signals.count('EQ_Axis_Finish')==1
        won=tag in ('viewer','race','inside')
        assert signals.count('EQ_Axis_Sprint')==int(won)
        assert signals.count('EQ_Axis_Outside')==int(not won)
        assert any(abs(x-155)<6 and abs(z-(-300 if won else -384))<4 and -104<y<-83
                   for x,y,z,_ in steering(tag).values()),tag
    assert 'EQ_Axis_Launch' not in events('idle') and abs(tests['idle']['last'][1][0]+91)<1
    assert 'EQ_Axis_Open' not in events('blocked') and abs(tests['blocked']['last'][1][2]-170)<1
    assert 'EQ_East_Outer' in events('outside')
    assert events('northfirst').index('EQ_Wind_Open')<events('northfirst').index('EQ_West_Near')
    assert events('eastfirst').index('EQ_East_Witness')<events('eastfirst').index('EQ_West_Near')
    assert 'EQ_Axis_Launch' not in events('northfirst')
    for t in ('viewer','northfirst'):
        s=steering(t)
        for pos in [(-689,12,-12.5),(-76.63,2,-345),(-76.63,18,-345)]:
            assert any(dist(pos,(x,y,z))<5 for x,y,z,_ in s.values()),(t,pos)
    def motion(t,name,col,a,b):
        values=[]
        with (out/t/'motion.csv').open() as log:
            for line in log:
                if '"'+name+'"' not in line:continue
                row=line.split(',')
                if a<=int(row[0])<=b:values.append(float(row[col]))
        return [round(min(values),3),round(max(values),3)]
    ranges={}
    for t,obj,col,a,b,min_delta in [
            ('first','P_Modul_25_Bridge',3,1660,2250,1),
            ('depot','P_Modul_29_Platte04',16,4600,4950,1),
            ('depot','P_Modul_03_Floor',16,8200,9500,15),
            ('race','Pacer',15,2300,4200,235)]:
        lo,hi=motion(t,obj,col,a,b)
        assert hi-lo>min_delta,obj
        ranges[obj]=dict(field={3:'m0',16:'y',15:'x'}[col],span=[lo,hi])
    sha=tests['viewer']['map_sha256']
    saved=json.loads((out/f'keys-{sha}-viewer.json').read_text())
    assert saved['inputs_sha256']==hashlib.sha256((out/'Inputs.json').read_bytes()).hexdigest()
    assert saved['signals']==[e for e in tests['viewer']['signals'] if e[1]!='Life_Up']
    def circuit(r):
        l=Layout(r)
        p=l.points[l.console_index:l.return_index+1]
        return round(sum(dist(a[:2],b[:2]) for a,b in zip(p,p[1:])),2)
    proof=dict(map_sha256=sha,verified_keys=True,measurements=ranges,
               west_loop_horizontal=[circuit(course()),circuit(route())],
               joints=check_seams(project,release,nmo),details=inspect(project),
               runs={name:{k:d[k] for k in ('finish','falls','signals','last')} for name,d in tests.items()})
    (out/'checks.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(len(tests),'runs',proof['joints'],proof['details'],proof['west_loop_horizontal'])

def run(tag):
    l=Layout(route())
    p=l.points
    start=1
    frames=65000
    if tag in ('race','late','idle','chase','inside','cp2','loss','retry','scenic','blocked'):
        from pacer import approach
        from axis import west
        from recover import replay_keys
        from axis import north
        start=3
        p=p[l.sector_starts[2]['point']:l.fork+1]+north(1 if tag=='inside' else -1,True,tag=='late',tag=='idle')+p[l.fork+1+len(north(-1,True)):]
        frames=6500 if tag in ('race','late','idle') else 20500
        if tag in ('cp2','loss','retry','scenic','blocked'):
            # Both transports are initially outstanding at a practice start.
            # A death at the race retains the previous freight delivery.
            home=l.points[l.sector_starts[2]['point']:l.fork+1]
            if tag=='scenic':
                at=p.index(approach()[0])
                loop=approach(True)
                loop[2]=[-110,-280,-190,820]
                p[at:at+len(approach())]=loop
            p=home+west()+l.points[l.wharf_index:l.fork+1]+p[len(home):]
            frames=56800
            if tag=='loss':
                p=p[:p.index([36,-300])]+[[-45,-300],[-45,-340]]
                frames=22500
            if tag=='retry':
                t=evidence('loss')['falls'][0]
                i=p.index(approach()[0])
                after=home+l.points[l.fork+1:l.points.index(approach()[0],l.fork)]+approach(True,True)+p[i+len(approach()):]
                return simulate(after,tag,frames,start=3,keys=replay_keys('loss',t),handoff=t+125)
            if tag=='blocked':
                p=home+l.points[l.deep_entry:l.deep_entry+2]
                frames=2600
    if tag in ('northfirst','eastfirst','low','outside','recover','drop','wind'):
        from axis import west
        from east import east_first,outside
        cp,north,south,weight,cross=district(l)
        if tag=='northfirst':
            p=p[:l.sector_starts[1]['point']]+cp+north+weight+cross+p[l.k_entry:l.fork+1]+west()+p[l.wharf_index:l.fork+1]+p[l.deep_entry:]
        elif tag=='eastfirst':
            p=east_first(l)
        elif tag=='low':
            r=route()
            quay=r['sectors'][1][1]['branches'][0]
            del quay['role']
            quay['take']=True
            alt=Layout(r).points
            p=alt[:alt.index(p[l.wharf_index],l.compass_index+1)]+[[-460,-102],[-430,-110]]+p[l.wharf_index:]
        elif tag=='outside':
            p=outside(p)
        elif tag=='wind':
            start=2
            p=cp+north+weight+cross+p[l.k_entry:l.fork+1]
            frames=17500
        else:
            start=3
            p=p[l.sector_starts[2]['point']:]
            if tag=='drop':
                p=p[:p.index([36,-300])]+[[-45,-300],[-45,-340]]
                frames=5100
            else:
                from recover import replay_keys
                t=evidence('drop')['falls'][0]
                from pacer import approach
                a=p.index(approach()[0])
                p=p[:a]+approach(True,True)+p[a+len(approach()):]
                return simulate(p,'recover',26500,start=3,keys=replay_keys('drop',t),handoff=t+125)
    if tag=='first':frames=11300
    if tag=='depot':
        start=2
        p=p[l.sector_starts[1]['point']:]
        frames=20900
    return simulate(p,tag,frames,start=start,record=tag in ('race','late','idle'),
        shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f])

if __name__=='__main__':
    choices='layout build first depot race idle late drop recover inside northfirst eastfirst outside low wind cp2 loss retry blocked scenic viewer issue film check'.split()
    if len(sys.argv)<2 or any(op not in choices for op in sys.argv[1:]):
        raise SystemExit('python3 relay.py '+' | '.join(choices))
    for op in sys.argv[1:]:
        if op=='build':assemble(route())
        elif op=='check':check()
        elif op=='issue':
            from recover import replay_keys
            d=evidence('viewer')
            assert d['finish'] and not d['falls']
            trace=dict(events=[e for e in d['signals'] if e[1]!='Life_Up'],
                       finish=d['finish'],keys=replay_keys('viewer',d['finish']))
            (out/'Inputs.json').write_text(json.dumps(dict(viewer=trace,map_sha256=d['map_sha256'],
                seed=1,delta_ms=16.667),indent=2)+'\n')
        elif op=='film':
            from film import film
            film('viewer',1,out/'Relay.mp4',windows=[(1550,2420),(13900,14600),
                (17850,18820),(30600,32340)])
        elif op=='layout':
            l=Layout(route())
            print(l.sector_starts,l.warnings)
        else:run(op)
