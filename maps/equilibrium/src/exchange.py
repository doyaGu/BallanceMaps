"""Rebuild and drive the alternate cut without touching the published release."""
import sys,os,json,hashlib
from workspace import configure, MAP
if __name__=='__main__':
    configure(view=any(op in ('viewer','film') for op in sys.argv[1:]))
os.environ['OUT']=str(MAP/'build'/'Exchange')
from build import assemble,project,out,release as level,nmo
if out!=MAP/'build'/'Exchange':
    raise RuntimeError('Run exchange.py in a separate process from the standard map build.')
from recover import replay_keys
from course import course,Layout
from trial import simulate
from loan import path,select,halt,release,descend,rise,unlock

def route():
    r=course()
    r['sectors'][3][1]['vault']='exchange'
    r['sector_names'][3]='借桥还风'
    return r

def test(tag):
    l=Layout(route())
    p=l.points
    start=l.sector_starts[3]['point']
    into=p[start:l.vault_hub+1]
    if tag in ('safe','brake'):
        from loan import dial_path
        line=dial_path(True)
        if tag=='brake':
            for i in (53,19):
                line[i]=halt(*line[i],65)
        into[-len(line)-1:-1]=line
    final=p[l.vault_hub+1+len(path()):]
    far=tag.startswith('far')
    plan=into+path(far)+final
    sector=4
    if tag=='whole':
        sector=1
        plan=p
    keys=[]
    handoff=None
    frames=63000 if sector==1 else 14000
    if tag=='early':
        plan=into+release()
        frames=4000
    elif tag=='windlock':
        plan=into+[halt(-490,-115),halt(-434,-115)]
        frames=3800
    elif tag=='shutter':
        plan=into+[halt(-490,-170),halt(-330,-170),halt(-270,-170)]
        frames=4100
    elif tag in ('wrong','far_wrong','correct'):
        plan=into+select(far)+release()+descend()+rise(not far)[:2]
        if tag=='correct':
            plan+=[halt(-416,-226,60),halt(-434,-226),halt(-434,-170)]+rise(False)[2:]+unlock()+final
            frames=16500
        else:
            plan+=rise(not far)[2:]
            frames=8600
    elif tag=='late':
        plan=into+select(False)+release()+descend()+rise(False)+[halt(-270,-170),[-231,-170]]
        frames=9600
    elif tag=='fall':
        plan=into+select(False)+release()+[halt(-330,40),[-330,95],[-300,95]]
        frames=7700
    elif tag in ('retry','late_retry'):
        previous='fall' if tag=='retry' else 'late'
        frame=result(previous)['falls'][0]
        keys=replay_keys(previous,frame)
        handoff=frame+125
        plan=into+[halt(-350,-70),halt(-350,40)]+descend()+rise(False)+unlock()+final
        frames=22000
    return simulate(plan,tag,frames,record=True,start=sector,keys=keys,handoff=handoff,
                    shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f])
def result(tag):
    data=json.loads((out/tag/'result.json').read_text())
    assert data['map_sha256']==hashlib.sha256(level.read_bytes()).hexdigest()
    return data

def issue():
    data=result('viewer')
    assert data['finish'] and not data['falls']
    trace=dict(events=[e for e in data['signals'] if e[1]!='Life_Up'],
               finish=data['finish'],keys=replay_keys('viewer',data['finish']))
    (out/'Inputs.json').write_text(json.dumps(dict(vault=trace,map_sha256=data['map_sha256'],
        seed=1,delta_ms=16.667),indent=2)+'\n')

def movie():
    from film import film
    cp=[f for f,n in result('viewer')['signals'] if n=='Checkpoint reached'][-1]
    film('viewer',4,out/'Exchange.mp4',cp+107)

def check():
    from math import dist, hypot, atan2, pi
    from verify import steering
    from finish_check import inspect
    from seam_check import check_seams
    tags='near far safe brake correct fall retry late late_retry early windlock shutter wrong far_wrong viewer whole'.split()
    runs={t:result(t) for t in tags}
    def actions(t):
        return [n.removeprefix('EQ_Vault_') for _,n in runs[t]['signals'] if n.startswith('EQ_Vault_')]
    order='LoanSpan Borrowed Unloaded Withdrawn Returned Through Collected Open'.split()
    for t in ('near','far','safe','brake','correct','viewer','retry','late_retry','whole'):
        d=runs[t]
        assert actions(t)==(['ReedSpan']+order[1:] if t=='far' else order),t
        assert d['finish'] and d['signals'][-1]==[d['finish'],'Level_Finish']
        assert sum(n=='Checkpoint reached' for _,n in d['signals'])==4
        if t not in ('retry','late_retry'):assert not d['falls']
    for t,steps in [('fall',4),('late',6)]:
        assert actions(t)==order[:steps] and len(runs[t]['falls'])==1
        assert runs[t]['falls']==runs['retry' if t=='fall' else 'late_retry']['falls']
    for t,x,z,steps in [('early',-525,40,0),('shutter',-320,-170,2),('windlock',-481,-115,0),
                        ('wrong',-413,-226,5),('far_wrong',-413,-170,5)]:
        d=runs[t]
        seq=actions(t)
        assert not d['finish'] and not d['falls'] and len(seq)==steps
        assert seq==(['ReedSpan']+order[1:steps] if t=='far_wrong' else order[:steps])
        _,(u,_,v)=d['last']
        assert hypot(u-x,v-z)<1.25,(t,u,v)
    crossings={}
    for t,first,second in [('near',-170,-226),('far',-226,-170)]:
        s=steering(t)
        frames=[]
        for x,y,z,kind in [(-410,-178.7,first,'Wood'),(-410,-178.7,second,'Wood'),
                           (-490,-178.7,0,'Wood'),(-410,-178.7,40,'Wood'),
                           (-490,-192.2,0,'Paper'),(-490,-178.7,-70,'Paper'),
                           (-410,-192.2,first,'Paper'),(-330,-178.7,first,'Paper'),
                           (-270,-178.7,-170,'Wood')]:
            frames.append(next(f for f,(a,b,c,k) in s.items()
                if k=='Ball_'+kind and dist((x,y,z),(a,b,c))<2.25))
        assert frames==sorted(frames)
        crossings[t]=frames
    from loan import CUTS
    for t in ('near','safe','brake'):
        s=steering(t)
        for tick,length,side,_ in CUTS:
            offsets=[side*(hypot(x+634.92,z-70)-140) for f,(x,y,z,_) in s.items()
                     if f<2200 and tick+.1<atan2(-634.92-x,z-70)*80/pi<tick+length-.1]
            assert offsets and (max(map(abs,offsets))<1 if t=='near' else min(offsets)>4),t
    keys=(out/'Inputs.json').read_bytes()
    sha=runs['viewer']['map_sha256']
    playback=json.loads((out/f'keys-{sha}-vault.json').read_text())
    assert playback['inputs_sha256']==hashlib.sha256(keys).hexdigest()
    assert playback['signals']==[s for s in runs['viewer']['signals'] if s[1]!='Life_Up']
    def distance(r):
        l=Layout(r)
        p=l.points[l.sector_starts[3]['point']:l.sector_starts[4]['point']+1]
        return round(sum(dist(a[:2],b[:2]) for a,b in zip(p,p[1:])),2)
    proof=dict(map_sha256=sha,geometry=check_seams(project,level,nmo),inlays=inspect(project),
               cp3_cp4_horizontal_units=[distance(course()),distance(route())],
               crossing_frames=crossings,keys_verified=True,
               runs={t:{k:d[k] for k in ('finish','falls','signals','last')} for t,d in runs.items()})
    (out/'checks.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(len(tags),'runs',proof['geometry'],proof['inlays'],proof['cp3_cp4_horizontal_units'])

if __name__=='__main__':
    choices='build near safe brake far whole viewer fall retry late late_retry early shutter windlock wrong far_wrong correct issue check film'.split()
    if len(sys.argv)<2 or any(op not in choices for op in sys.argv[1:]):
        raise SystemExit('python3 exchange.py '+' | '.join(choices))
    for op in sys.argv[1:]:
        if op=='build':assemble(route())
        elif op=='issue':issue()
        elif op=='film':movie()
        elif op=='check':check()
        else:test(op)
