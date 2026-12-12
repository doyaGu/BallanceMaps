"""Return to the original street and release the opening pin."""
import sys,os,json,hashlib
from workspace import MAP,configure
if __name__=='__main__':configure(view=any(k in sys.argv for k in ('viewer','film')))
os.environ['OUT']=str(MAP/'build'/'Homecoming')
from build import assemble,out,project,release,nmo
from course import Layout
from trial import simulate
import court

assert out==MAP/'build'/'Homecoming'
from home_route import route

def result(tag):
    d=json.loads((out/tag/'result.json').read_text())
    assert d['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    return d

def test(tag):
    l=Layout(route())
    p=l.points
    start=l.sector_starts[7]['point']
    before=p[start:l.zero_entry]
    after=p[l.zero_exit:]
    sec=8
    frames=9000
    plan=p[start:]
    if tag in ('home','wide','viewer'):
        sec=7
        frames=19000
        plan=p[l.sector_starts[6]['point']:l.back_entry]+court.back(tag=='wide')+p[l.back_exit:]
    if tag=='viewer':
        j=len(plan)-len(after)
        plan=plan[:j-l.zero_exit+l.zero_entry]+court.finish([(None,0),(None,2),(None,1)])+after
        frames=21000
    if tag=='sealed':
        plan=before+court.finish(opened=True)+after
        frames=3200
    if tag in ('light','heavy','near','far','pass','unpin','locked'):
        attempts={'light':[('Paper',1)],'heavy':[('Stone',1)],'near':[(None,0)],'far':[(None,2)],
                  'pass':[],'locked':[(None,1)],'unpin':[]}
        segment=court.finish(attempts[tag])
        if tag=='unpin':
            segment=court.approach()+[[141,176]]
            frames=4100
        elif tag=='locked':
            segment=segment[:-4]+[[119,152]]
            frames=6500
        else:
            frames=6500
        plan=before+segment+after
    if tag in ('unlock_retry','locked_retry'):
        from recover import replay_keys
        early=tag=='unlock_retry'
        name='unpin' if early else 'locked'
        t=result(name)['falls'][0]
        plan=before+court.finish([(None,1)] if early else [],opened=True)+after
        return simulate(plan,tag,16000,start=8,keys=replay_keys(name,t),handoff=t+125)
    if tag=='weigh':
        plan=before+court.finish([('Paper',1),('Stone',1),('Wood',0),(None,2),(None,1)])+after
        frames=13000
    if tag in ('whole','north'):
        sec=1
        frames=106000
        plan=list(p)
        if tag=='whole':
            a=plan.index([164,-510,-130,32])
            plan[a]=[157,-510,-130,32]
            plan[a+4]=[170,-588,-130,760]
        else:
            from axis import west
            from tide import district
            cp,north,_,weight,cross=district(l)
            plan=p[:l.sector_starts[1]['point']]+cp+north+weight+cross+p[l.k_entry:l.fork+1]+west()+p[l.wharf_index:l.fork+1]+p[l.deep_entry:]
    return simulate(plan,tag,frames,start=sec,
        shots=[int(f) for f in os.environ.get('SHOTS','').split(',') if f])

RUNS='whole north viewer home wide court weigh sealed pass near far light heavy unpin locked unlock_retry locked_retry'.split()

def trim_check(rows):
    # Screen for decorative struts that penetrate the rolling ball. This
    # samples authored vertices, not the complete swept volume of a mesh.
    from collections import defaultdict
    from math import dist,floor
    cells=defaultdict(list)
    for f,row in rows.items():
        if f%4==0:cells[tuple(floor(a/4) for a in row[:3])].append((f,row[:3]))
    hit={}
    for obj in json.loads((out/'inputs/route.json').read_text())['props']:
        if obj['collision']!='none':continue
        offsets=obj['position']
        name=obj['name']
        for line in (project/('Prop_'+name+'.obj')).read_text().splitlines():
            if not line.startswith('v '):continue
            p=tuple(a+float(b) for a,b in zip(offsets,line.split()[1:]))
            i,j,k=(floor(a/4) for a in p)
            for x in range(i-1,i+2):
                for y in range(j-1,j+2):
                    for z in range(k-1,k+2):
                        for frame,q in cells.get((x,y,z),()):
                            if dist(p,q)<1.84:hit.setdefault(name,frame)
    return hit

def check():
    from math import dist
    from verify import steering
    from finish_check import inspect
    from seam_check import check_seams
    data={tag:result(tag) for tag in RUNS}
    opening=['Draw','Free']
    done=['Middle','Level']
    blocked={'sealed':[], 'pass':opening, 'light':opening+['Light'],'heavy':opening+['Heavy'],
             'near':opening+['Light'],'far':opening+['Heavy']}
    def events(d):return [s[9:] for f,s in d['signals'] if s.startswith('EQ_Court_')]
    for name,d in data.items():
        seq=events(d)
        if name in blocked:
            assert not d['finish'] and not d['falls'] and seq==blocked[name],(name,seq)
            x,y,z=d['last'][1]
            if name=='sealed':assert 71<z<74 and abs(x-110)<2
            else:assert 41<x<43 and abs(z)<2
            continue
        if name in ('locked','unpin'):
            assert len(d['falls'])==1 and not d['finish']
            assert seq==opening+(done if name=='locked' else [])
            continue
        if not name.endswith('_retry'):assert not d['falls'],(name,d['falls'])
        assert d['finish'] and d['ball']=='Wood' and d['signals'][-1]==[d['finish'],'Level_Finish'],name
        assert sum(s=='Checkpoint reached' for _,s in d['signals'])==7
        wrong={'viewer':1,'weigh':2}.get(name,0)
        assert seq==opening+['Light','Heavy']*wrong+done,(name,seq)
        if name in ('whole','north'):
            signals=[s for _,s in d['signals']]
            milestones=['EQ_Street_Locked','EQ_Gear_Open','EQ_Sky_Return','EQ_Court_Draw','EQ_Court_Level']
            assert all(signals.count(m)==1 for m in milestones)
            indices=[signals.index(m) for m in milestones]
            assert indices==sorted(indices)
    for a,b in [('locked','locked_retry'),('unpin','unlock_retry')]:
        assert data[b]['falls']==data[a]['falls']
        assert events(data[a])==events(data[b])[:len(events(data[a]))]
    frames={}
    for tag in ('home','wide','viewer','whole','north'):
        rows=steering(tag)
        lead,rail,inner,outer,bend=court.home()
        choice=outer if tag=='wide' else inner
        last=0
        frames[tag]=[]
        for x,y,z in (lead[-45],rail[len(rail)//2],choice[len(choice)//2],bend[-26],
                      (275,-.7,-85),(court.KEY[0],-15.5,60),(69.19,court.CROWN,14),
                      (court.X,court.CROWN,0)):
            last=next(f for f,p in rows.items() if f>last and dist((x,y+2,z),p[:3])<3.5)
            frames[tag].append(last)
    rows=steering('weigh')
    response=[(s[9:],rows[f][3]) for f,s in data['weigh']['signals'] if s.startswith('EQ_Court_')][2:7]
    assert response==[('Light','Ball_Paper'),('Heavy','Ball_Stone'),('Light','Ball_Wood'),
                      ('Heavy','Ball_Wood'),('Middle','Ball_Wood')],response
    hits=trim_check(steering('viewer'))
    assert not hits,hits
    sha=data['viewer']['map_sha256']
    keys=json.loads((out/f'keys-{sha}-viewer.json').read_text())
    assert keys['inputs_sha256']==hashlib.sha256((out/'Inputs.json').read_bytes()).hexdigest()
    assert keys['signals']==[e for e in data['viewer']['signals'] if e[1]!='Life_Up']
    report=dict(map_sha256=sha,decorative_vertex_hits=hits,keys_verified=True,scale=response,passages=frames,
                seams=check_seams(project,release,nmo),models=inspect(project))
    print(len(data),'runs',report['seams'],report['models'],response)
    report['runs']={k:{q:d[q] for q in ('finish','ball','falls','signals','last')} for k,d in data.items()}
    (out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    for op in sys.argv[1:]:
        if op=='layout':
            l=Layout(route())
            print(l.checkpoints[-1],l.sector_starts[-2:],l.warnings)
            print([(s['what'],s['end_pos']) for s in l.main_segments if s['sector']>=7])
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
        elif op=='film':
            from film import film
            film('viewer',7,out/'Homecoming.mp4',windows=[
                (1510,1830),(2900,3260),(3510,3980),(5690,5950),(6280,6640),
                (8510,8760),(9290,9660),(10310,11160),(12430,14370),
                (15000,15300),(16100,result('viewer')['finish']-2)],batch_size=555)
        elif op in RUNS:test(op)
        else:raise SystemExit(op)
