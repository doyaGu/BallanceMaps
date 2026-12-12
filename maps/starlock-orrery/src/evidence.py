"""Verify all locks in the packed file, including negative tests and control replay."""
import math,json,hashlib,csv,re
from build import out,project

def check():
    read=lambda name:json.loads((out/(name+'.json')).read_text())
    route=read('project/route')
    result=read('verification')
    assert result['status']=='passed' and all(c['status']=='passed' for c in result['checks'].values())
    sha=hashlib.sha256((out/'Starlock_Orrery.nmo').read_bytes()).hexdigest()
    trace=read('main')
    assert trace['map_sha256']==sha
    assert trace['finished'] and not trace['falls'] and not trace['departure_falls']
    assert trace['reward_events']['Extrapoint_Hit']==24 and len(trace['life_frames'])==3
    events=(out/'main_signals.log').read_text()
    poses=read('poses')
    assert poses[-1]['gameplay']['finished'] and poses[-1]['gameplay']['deaths']==0
    with (project/'steer.csv').open() as stream:
        xyz={int(r['frame']):[float(r[k]) for k in 'xyz'] for r in csv.DictReader(stream)}
    samples=[math.dist(row['ball']['position'],xyz[row['frame']]) for row in poses
             if row['frame'] in xyz and 'ball' in row]
    assert max(samples)<.002
    observed={o['name']:[] for o in poses[0]['entities']}
    for row in poses:
        for o in row['entities']:
            observed[o['name']].append((row['frame'],o['matrix']))
    assert all(len(pts)==len(poses) for pts in observed.values())
    report=dict(map_sha256=sha,replay_samples=len(samples),max_position_error=max(samples),
                monitored_objects=len(observed),locks=[],lifts=[])
    for i,spec in enumerate(s for s in route['scripts'] if s['kind']=='star_lock'):
        name=spec['id']
        f=trace['life_frames'][i]
        hits=re.findall(r'\[(\d+)\].* sends "'+name+'_Docked"',events)
        assert len(hits)==1
        dock=int(hits[0])
        assert 68<=dock-f<=71
        for target,a,b in [(spec['target'],spec['start'],spec['end']),(spec['key'],spec['origin'],spec['socket'])]:
            seq=observed[target]
            assert max(math.dist(a,m[12:15]) for t,m in seq if t<=f)<.01
            assert max(math.dist(b,m[12:15]) for t,m in seq if t>dock+2)<.01
            assert any(math.dist(a,m[12:15])>2 and math.dist(b,m[12:15])>2 for t,m in seq if f<t<dock)
        ring=observed[spec['ring']]
        assert min(m[0] for t,m in ring if t<dock)>.999
        assert min(m[0] for t,m in ring if t>dock)<-.99
        skip='skip'+str(spec['sector'])
        alt=read(skip)
        assert alt['map_sha256']==sha and alt['falls'][0]['sector']==spec['sector']
        assert name+'_Docked' not in (out/(skip+'_signals.log')).read_text()
        report['locks'].append(dict(name=name,life_frame=f,solid_frame=dock,orbit_started=True,
                                    skipped_key_fall=alt['falls'][0]))
    for i,e in enumerate(route['elevators']):
        name='Elev_'+e['id']+'_Platform'
        lo=e['position'][1]-.5
        hi=lo+e['rise']
        ball=['Wood','Stone','Paper'][i]
        ys=[m[13] for t,m in observed[name]]
        assert abs(max(ys)-hi)<.01
        gap=[]
        for row,y in zip(poses,ys):
            if lo+.15<y<hi-.15 and 'ball' in row:
                x,by,z=row['ball']['position']
                if max(abs(x-e['position'][0]),abs(z-e['position'][2]))<4:
                    assert row['ball']['name']=='Ball_'+ball
                    gap.append(by-y-.5)
        assert len(gap)>10 and min(gap)>1.8 and max(gap)<2.35
        report['lifts'].append(dict(name=name,ball=ball,rise=round(max(ys)-lo,3),
                                    ride_samples=len(gap),ball_height=[min(gap),max(gap)]))
    for s in route['scripts']:
        if s['kind']=='star_lock':continue
        d=observed[s['target']]
        if s['kind']=='rotate':
            assert min(m[0] for _,m in d)<-.99 and max(m[0] for _,m in d)>.99
        else:
            assert max(math.dist(m[12:15],d[0][1][12:15]) for t,m in d)>1.5
    retry=read('retry')
    assert retry[3]['gameplay']['deaths']>0 and retry[4]['gameplay']['checkpoints']==1
    assert retry[6]['gameplay']['deaths']>retry[3]['gameplay']['deaths'] and retry[-1]['gameplay']['checkpoints']==2
    report['respawn_bridge_and_lift']=True
    (out/'motion.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':
    check()
