"""Build the sky circuit as a separate edition through CP6."""
import os,sys,json,hashlib
from workspace import MAP,configure
if __name__=='__main__':configure(view=any(k in sys.argv for k in ('viewer','film')))
os.environ['OUT']=str(MAP/'build'/'Skyline')
from build import assemble,out,project,release,nmo
from course import Layout
from trial import simulate
import skyway

assert out==MAP/'build'/'Skyline'
from skyline_route import route

def result(tag):
    data=json.loads((out/tag/'result.json').read_text())
    assert data['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    return data

def test(tag):
    l=Layout(route())
    p=l.points
    start=l.sector_starts[5]['point']
    into=p[start:l.sky_entry]
    rest=p[l.sky_end:]
    plan=p[start:]
    sec=6
    frames=21500
    if tag=='whole':
        sec=1
        plan=list(p)
        a=plan.index([164,-510,-130,32])
        plan[a]=[157,-510,-130,32]
        plan[a+4]=[170,-588,-130,760]
        frames=88000
    elif tag=='north':
        from axis import west
        from tide import district
        cp,north,_,weight,cross=district(l)
        sec=1
        plan=p[:l.sector_starts[1]['point']]+cp+north+weight+cross+p[l.k_entry:l.fork+1]+west()+p[l.wharf_index:l.fork+1]+p[l.deep_entry:]
        frames=88000
    elif tag=='cp6':
        sec=7
        plan=p[l.sector_starts[6]['point']:]
        frames=3200
    elif tag in ('drop1','drop2','drop3','adrift'):
        i=0 if tag=='adrift' else int(tag[-1])-1
        stop=skyway.stop
        frames=[5400,10000,16600][i]
        a=plan.index(stop(i,18))
        b=plan.index(stop(i,203,0,42))
        if tag=='adrift':
            plan=plan[:a+2]+[[-28,-561]]
            frames=5030
        else:
            x,_,z=skyway.point(i,203,-49 if i==1 else 49)
            plan=plan[:b+1]+([[x-90,z-320]] if i==1 else [[x,z]])
    elif tag in ('retry1','retry2','retry3','afloat'):
        from recover import replay_keys
        name='adrift' if tag=='afloat' else 'drop'+tag[-1]
        t=result(name)['falls'][0]
        plan=into+skyway.drive(resume=min(int(name[-1]),2) if name!='adrift' else 1)+rest
        return simulate(plan,tag,23000,start=sec,keys=replay_keys(name,t),handoff=t+125)
    elif tag=='empty':
        plan=into+skyway.drive(skip=(1,))+rest
        frames=8950
    elif tag=='unfixed':
        plan=into+skyway.drive((0,))+rest
        plan.remove(skyway.stop(0,205,-20,100))
        plan[plan.index(skyway.stop(0,195,-20))]=skyway.stop(0,190,-20)
        frames=5600
    elif tag=='alternate':
        plan=into+skyway.drive(alt=True)+rest
    elif tag=='wrong':
        plan=into+skyway.drive(range(3))+rest
    return simulate(plan,tag,frames,start=sec,
        shots=[int(f) for f in os.environ.get('SHOTS','').split(',') if f])

RUNS='sky whole north alternate wrong viewer cp6 empty unfixed drop1 retry1 drop2 retry2 drop3 retry3 adrift afloat'.split()

def check():
    from finish_check import inspect
    from seam_check import check_seams
    from verify import steering
    from math import dist
    data={tag:result(tag) for tag in RUNS}
    def events(d):
        return [s[7:] for f,s in d['signals'] if s.startswith('EQ_Sky_')]
    clean='1ReleaseS 1Dock 2Dock 3ReleaseS 3Dock Return'.split()
    corrected='1ReleaseN 1Miss 1Hoist 1Dock 2Miss 2Hoist 2Dock 3ReleaseN 3Miss 3Hoist 3Dock Return'.split()
    for tag,d in data.items():
        trace=events(d)
        if tag in ('empty','unfixed'):
            assert not d['finish'] and not d['falls']
            assert trace==(['1ReleaseN','1Miss'] if tag=='unfixed' else clean[:2])
            assert dist(d['last'][1],skyway.point(int(tag=='empty'),220,0,2-skyway.DROP))<1
            continue
        if tag.startswith('drop') or tag=='adrift':
            assert len(d['falls'])==1 and not d['finish']
            continue
        if not tag.startswith('retry') and tag!='afloat':assert not d['falls'],tag
        assert d['finish'] and d['signals'][-1]==[d['finish'],'Level_Finish'],tag
        assert sum(s=='Checkpoint reached' for _,s in d['signals'])==6
        assert trace==(corrected if tag=='wrong' else [] if tag=='cp6' else clean),tag
    recovery={}
    for pair in ('1','2','3',''):
        before,after=('drop'+pair,'retry'+pair) if pair else ('adrift','afloat')
        d=data[before]
        t=d['falls'][0]
        assert data[after]['falls']==[t]
        assert events(d)==clean[:{'1':2,'2':3,'3':6,'':2}[pair]]
        if not pair:assert t<next(f for f,s in d['signals'] if s=='EQ_Sky_1Dock')
        i=1 if pair in ('1','') else 2
        rows=steering(after)
        waypoints=[skyway.bypass(i)[len(skyway.bypass(i))//2],skyway.point(i,18)]
        last=t
        for x,y,z in waypoints:
            last=next(f for f,r in rows.items() if f>last and dist(r[:3],(x,y+2,z))<3)
        recovery[after]=round((last-t)/60,2)
        assert last-t<5400
    line=skyway.circuit()[2]
    for tag in ('alternate','sky'):
        rows=list(steering(tag).values())
        for a,b,k in skyway.SPLITS:
            x,y,z=skyway.south_road(line,tag=='alternate')[(a+b)//2]
            assert min(dist(r[:3],(x,y+2,z)) for r in rows)<3
    sha=data['sky']['map_sha256']
    keys=json.loads((out/f'keys-{sha}-viewer.json').read_text())
    assert keys['inputs_sha256']==hashlib.sha256((out/'Inputs.json').read_bytes()).hexdigest()
    assert keys['signals']==[e for e in data['viewer']['signals'] if e[1]!='Life_Up']
    p=skyway.drive()
    report=dict(map_sha256=sha,keys_verified=True,seconds_to_next_station=recovery,
        sky_plan_xz=round(sum(dist(a[:2],b[:2]) for a,b in zip(p,p[1:])),2),
        seams=check_seams(project,release,nmo),models=inspect(project))
    print(len(data),'runs',report)
    report['runs']={tag:{k:d[k] for k in ('finish','falls','signals','last')} for tag,d in data.items()}
    (out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    for op in sys.argv[1:]:
        if op=='layout':
            l=Layout(route())
            print(l.checkpoints[-1],l.sector_starts[-2:],l.warnings)
        elif op=='film':
            from film import film
            film('viewer',6,out/'Skyline.mp4',windows=[
                (1050,1390),(2240,2540),(3980,4780),(4920,5500),
                (7450,8390),(9200,9880),(11920,12520),(14020,15240)],batch_size=545)
        elif op=='issue':
            from recover import replay_keys
            d=result('viewer')
            assert d['finish'] and not d['falls']
            events=[e for e in d['signals'] if e[1]!='Life_Up']
            inputs=dict(viewer=dict(events=events,finish=d['finish'],keys=replay_keys('viewer',d['finish'])),
                        map_sha256=d['map_sha256'],seed=1,delta_ms=16.667)
            (out/'Inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
        elif op=='build':
            out.mkdir(parents=True,exist_ok=True)
            assemble(route())
        elif op=='check':check()
        elif op in RUNS:test(op)
        else:raise SystemExit(op)
