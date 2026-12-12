"""A separate build of Equilibrium, through checkpoint five."""
import os,sys,json,hashlib
from workspace import MAP,configure
if __name__=='__main__':configure(view=any(k in sys.argv for k in ('viewer','film')))
os.environ['OUT']=str(MAP/'build'/'Calibre')
from build import assemble,out,project,release,nmo
from course import Layout
from trial import simulate
import calibre,ratchet
from calibre import drive,halt,ISLES,STEPS
from gear_states import solve

from calibre_route import route

def result(tag):
    data=json.loads((out/tag/'result.json').read_text())
    assert data['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    return data

def check():
    from seam_check import check_seams
    from finish_check import inspect
    from verify import steering
    from gear_states import DIALS,START,GOAL,next_state
    from math import dist
    checks='gear cp5 viewer rim reverse undo wait wrong fall retry after resume cycles whole moving moving_retry north'.split()
    tests={t:result(t) for t in checks}
    states=solve()
    assert json.loads((out/'states.json').read_text())==json.loads(json.dumps(states))
    drives={calibre.name(k):k for k in DIALS}
    def signals(tag):return [name[8:] for f,name in tests[tag]['signals'] if name.startswith('EQ_Gear_')]
    for t in tests:
        d=tests[t]
        names=signals(t)
        pending=False
        q=START
        for n in names:
            if n in drives:
                assert not pending and q!=GOAL,(t,q,n)
                q=next_state(q,drives[n])
                pending=True
            if n=='Seated':
                assert pending
                pending=False
            if n in ('Meshed','Open'):assert q==GOAL
        assert not pending,t
        if t=='after':
            assert not d['finish'] and names.count('Open')==1
        elif t in ('wrong','wait','fall','moving'):
            assert not d['finish'] and 'Open' not in names
        else:
            assert d['finish'] and d['signals'][-1][1]=='Level_Finish',t
            assert sum(n=='Checkpoint reached' for f,n in d['signals'])==5,t
            if t!='cp5':
                assert q==GOAL and names.count('Meshed')==names.count('Open')==1,t
        if t not in ('wrong','fall','retry','moving','moving_retry','after','resume'):
            assert not d['falls'],t
    assert signals('wait')==['DialARight','Seated']
    assert signals('undo').count('Release')==1 and signals('undo').count('Lock')==2
    assert 'DialALeft' in signals('reverse') and signals('cycles').count('Seated')==55
    assert tests['wrong']['falls'] and 'Lock' not in signals('wrong')
    for a,b in [('fall','retry'),('moving','moving_retry'),('after','resume')]:
        assert len(tests[a]['falls'])==1 and tests[b]['falls']==tests[a]['falls']
        assert signals(a)==signals(b)[:len(signals(a))] and signals(b)==signals('gear')
    assert 'Lock' in signals('fall') and 'Open' in signals('after')
    assert signals('whole')==signals('north')==signals('viewer')==signals('gear')
    legs={}
    for t in ('gear','rim','viewer'):
        rows=steering(t)
        frames=[]
        for x,y,z in [(-86,-178.7,-70),(-32,-178.7,-124),(22,-178.7,-178),(125,-178.7,-178),
                      (432.5,-128,-178),(447.5,-128,-178),
                      (632.46,25.8,-534 if t=='rim' else -450),(205,176.3,-150)]:
            frames.append(next(f for f,row in rows.items() if dist((x,y,z),row[:3])<3.6))
        assert frames==sorted(frames)
        legs[t]=frames
    sha=tests['viewer']['map_sha256']
    keys=json.loads((out/f'keys-{sha}-viewer.json').read_text())
    assert keys['inputs_sha256']==hashlib.sha256((out/'Inputs.json').read_bytes()).hexdigest()
    assert sorted(keys['signals'])==sorted(e for e in tests['viewer']['signals'] if e[1]!='Life_Up')
    report=dict(map_sha256=sha,reachable_with_position=states['reachable'],
        reachable_gear_settings=sum(bool(r['reachable_islands']) for r in states['table']),
        max_actions_to_finish=states['max_actions'],keys_verified=True,crossings=legs,
        seams=check_seams(project,release,nmo),models=inspect(project),
        runs={t:{k:d[k] for k in ('finish','falls','signals','last')} for t,d in tests.items()})
    (out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(len(tests),'runs',report['seams'],report['models'],report['crossings'])

def test(tag):
    l=Layout(route())
    p=l.points
    start=l.sector_starts[4]['point']
    into=p[start:l.gear_entry]
    rest=p[l.gear_out:]
    sec=5
    frames=15000
    plan=p[start:]
    if tag=='whole':
        sec=1
        plan=p
        frames=76000
    variants={
        'reverse':[0,'A-',1,'B+',2,'C',1,0,'A+','A+',1,'B+','B+',2,3],
        'undo':[0,'A+',1,'B-',2,'C','C',1,'B+','B+',2,'C',1,'B-','B-',2,3],
        'wrong':[0,'A+',1,'B+',2,3],
        'wait':[0],
        'cycles':[0]+['A+','A-']*25+STEPS[1:],
    }
    if tag in variants:
        plan=into+drive(variants[tag])+rest
        if tag=='cycles':frames=29500
        if tag=='wait':
            frames=2350
            plan=into+drive([0])+[halt(*calibre.control('A+'),1400)]
        if tag=='wrong':frames=3010
    if tag=='moving':
        plan=into+drive([0])+[[-140,-24]]
        frames=1630
    if tag=='moving_retry':
        from recover import replay_keys
        t=result('moving')['falls'][0]
        plan=into+drive([0]+STEPS[2:])+rest
        return simulate(plan,tag,16000,start=5,keys=replay_keys('moving',t),handoff=t+125)
    if tag=='north':
        from axis import west
        from tide import district
        cp,north,_,weight,cross=district(l)
        sec=1
        plan=p[:l.sector_starts[1]['point']]+cp+north+weight+cross+p[l.k_entry:l.fork+1]+west()+p[l.wharf_index:l.fork+1]+p[l.deep_entry:]
        frames=76000
    if tag=='after':
        plan=into+drive(STEPS)+[[76,-214],[76,-235]]
        frames=5100
    if tag=='resume':
        from recover import replay_keys
        t=result('after')['falls'][0]
        plan=into+drive([0,1,2,3])+rest
        return simulate(plan,tag,18000,start=5,keys=replay_keys('after',t),handoff=t+125)
    if tag=='fall':
        plan=into+drive([0,'A+',1,'B+',2,'C'])+[[-65,-178],[-85,-178]]
        frames=3060
    if tag=='retry':
        from recover import replay_keys
        t=result('fall')['falls'][0]
        plan=into+drive([0,1,'B-','B-',2,3])+rest
        return simulate(plan,tag,17500,keys=replay_keys('fall',t),handoff=t+125,start=5)
    if tag=='rim':
        a=l.rim_entry-start
        plan=plan[:a]+ratchet.route(True)+plan[a+len(ratchet.route()):]
    if tag=='cp5':
        sec=6
        plan=p[l.sector_starts[5]['point']:]
        frames=3000
    return simulate(plan,tag,frames,start=sec,record=tag=='gear',
        shots=[int(f) for f in os.environ.get('SHOTS','').split(',') if f])

if __name__=='__main__':
    choices='build layout gear cp5 viewer issue film wait whole reverse undo cycles wrong fall retry after resume moving moving_retry north rim check'.split()
    if len(sys.argv)<2 or any(op not in choices for op in sys.argv[1:]):
        raise SystemExit('python3 engine.py '+' | '.join(choices))
    for op in sys.argv[1:]:
        if op=='layout':
            l=Layout(route())
            print(l.checkpoints[-1],l.sector_starts[-2:],l.warnings)
            print([(v['what'],[round(a,2) for a in v['end_pos']]) for v in l.main_segments if v['sector']>=5])
        elif op=='check':check()
        elif op=='issue':
            from recover import replay_keys
            d=result('viewer')
            assert d['finish'] and not d['falls']
            events=[e for e in d['signals'] if e[1]!='Life_Up']
            # trial deduplicates then sorts names. The final ratchet actually
            # emits Seated immediately before Meshed on the same frame.
            events.sort(key=lambda e:(e[0],e[1]=='EQ_Gear_Meshed'))
            inputs=dict(viewer=dict(events=events,finish=d['finish'],keys=replay_keys('viewer',d['finish'])),
                        map_sha256=d['map_sha256'],seed=1,delta_ms=16.667)
            (out/'Inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
        elif op=='film':
            from film import film
            film('viewer',5,out/'Calibre.mp4',batch_size=940)
        elif op=='build':
            out.mkdir(parents=True,exist_ok=True)
            (out/'states.json').write_text(json.dumps(solve(),indent=2)+'\n')
            assemble(route())
        else:test(op)
