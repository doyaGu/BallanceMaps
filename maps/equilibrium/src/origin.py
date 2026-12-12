"""The original balance and final polish. A separate release, retaining CP1–7."""
import os,sys,json,hashlib
from workspace import MAP,configure
if __name__=='__main__':configure(view=any(k in sys.argv for k in ('viewer','film','entrances','dial')))
SHUTTLE='--shuttle' in sys.argv
if SHUTTLE:sys.argv.remove('--shuttle')
EDITION='Shuttle' if SHUTTLE else 'Origin'
os.environ['OUT']=str(MAP/'build'/EDITION)
from build import assemble,out,project,release,nmo
from course import Layout,road,life
from home_route import route as previous
from trial import simulate
from vault import halt
import mill
assert out==MAP/'build'/EDITION

def route():
    r=previous()
    r['description']='天衡 · 初代工坊'
    r['sectors'][3][:1]=[road(15,life(9),guard=True),dict(origin=True)]
    if SHUTTLE:
        r['description']='天衡 · 飞梭'
        r['sectors'][2][1]['backstage']='shuttle'
        for piece in r['sectors'][1]:
            if piece.get('id') in ('Scales','Hoist'):piece['id']='Shared'+piece['id']
    return r

def result(tag):
    d=json.loads((out/tag/'result.json').read_text())
    assert d['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    return d

def plan(l,entry='window',leave=False):
    p=l.points
    start=l.sector_starts[3]['point']
    pre=p[start:l.scale_entry if entry=='direct' else l.vault_hub]
    walk=mill.tour(entry,leave)
    return pre+walk+([] if leave else mill.lever()+mill.overlook())+p[l.vault_hub:l.sector_starts[4]['point']+1]

def secret(l):
    p=l.points
    steps=p[:l.scale_entry]+mill.tour('direct')+mill.lever()+mill.overlook()+p[l.vault_hub:]
    changes=[
        ((21.19,14),[(21.19,36),(41,36),(21.19,36)]),
        ((-430,-120),[(-436,-120),(-436,-91),(-436,-120)]),
        ((480,178),[(480,178),(452,178),(480,178)]),
        ((205,-510),[(212,-503),(205,-510)]),
        ((-90,600),[(-51,600),(-90,600)]),
        ((-75,235),[(-75,282),(-75,235)])]
    for point,via in changes:
        j=next(i for i,a in enumerate(steps) if tuple(round(v,2) for v in a[:2])==point)
        steps[j+1:j+1]=[halt(*v) for v in via]
    return steps

def main_track(l,tag):
    p=l.points
    steps=list(p)
    if tag!='north':
        if tag=='secret':steps=secret(l)
        a=steps.index([164,-510,-130,32])
        steps[a]=[157,-510,-130,32]
        steps[a+4]=[170,-588,-130,760]
    else:
        from axis import west
        from tide import district
        cp,north,_,weight,cross=district(l)
        steps=p[:l.sector_starts[1]['point']]+cp+north+weight+cross+p[l.k_entry:l.fork+1]+west()+p[l.wharf_index:l.fork+1]+p[l.deep_entry:]
    return steps

def test(tag):
    l=Layout(route())
    p=l.points
    start=l.sector_starts[3]['point']
    sec=4
    frames=20400
    steps=plan(l)
    if tag in ('fall','retry'):
        if tag=='fall':
            steps=p[start:l.vault_hub]+mill.tour('window')+[[-670,383]]
            frames=8400
        else:
            from recover import replay_keys
            f=result('fall')['falls'][0]
            return simulate(plan(l,'direct'),tag,22100,start=4,keys=replay_keys('fall',f),handoff=f+125)
    if tag in ('flight','bank','short'):
        from shuttle_way import approach
        sec=3
        frames=5200
        steps=p[l.sector_starts[2]['point']:l.fork+1]+approach(tag)+[halt(-430,150),halt(-430,-96)]
    if tag=='wide':
        import skyway,court
        sec=6
        steps=p[l.sector_starts[5]['point']:l.sky_entry]+skyway.drive(alt=True)+p[l.sky_end:l.back_entry]+court.back(True)+p[l.back_exit:]
        frames=36000
    if tag=='weigh':
        import court
        sec=8
        steps=p[l.sector_starts[7]['point']:l.zero_entry]+court.finish([('Paper',1),('Stone',1),('Wood',0),(None,2),(None,1)])+p[l.zero_exit:]
        frames=13000
    if tag=='mixed':
        # Revisit the first two street repairs down in the workshop.
        sec=1
        steps=secret(l)
        initial=steps[:steps.index(halt(-436,-120))+3]
        steps=initial+p[l.wharf_index+1:start]+plan(l)
        a=steps.index([164,-510,-130,32])
        steps[a]=[157,-510,-130,32]
        steps[a+4]=[170,-588,-130,760]
        frames=66700
    if tag=='viewer':
        steps=steps[:-1]+p[l.sector_starts[4]['point']:]
        frames=70000
    if tag in ('drop','out','escape'):
        steps=plan(l,'drop' if tag!='out' else 'window',tag!='drop')
        if tag!='drop':frames=13500
    if tag in ('whole','north','secret'):
        sec=1
        frames=118000 if tag=='secret' else 106000
        steps=main_track(l,tag)
    return simulate(steps,tag,frames,start=sec,
        shots=[int(f) for f in os.environ.get('SHOTS','').split(',') if f])

def trim_check(rows):
    # Screen for decorative struts that penetrate the rolling ball. This
    # samples authored vertices, not the complete swept volume of a mesh.
    from collections import defaultdict
    from math import dist,floor
    cells=defaultdict(list)
    for f,row in rows.items():
        if f%4==0:cells[tuple(floor(a/4) for a in row[:3])].append((f,row[:3]))
    hit={}
    doc=json.loads((out/'inputs/route.json').read_text())
    moving=set(next(s for s in doc['scripts'] if s['id']=='West')['decks'])
    for obj in doc['props']:
        if obj['name'] in moving:continue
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

def inclined():
    """Test each inlay corner against an actual triangle of the sloping deck."""
    from finish_check import triangles
    from collections import defaultdict
    from math import floor
    def cell(x,z):return floor(x/10),floor(z/10)
    index=defaultdict(list)
    for name in ['SkyFloor','HomeFloor','CourtFloor']:
        for mat,t in triangles(project/('Prop_'+name+'.obj')):
            if mat not in ('Floor_Top_Boderless','Floor_Wood'):continue
            (x,y,z),(a,b,c),(d,e,f)=t
            det=(a-x)*(f-z)-(c-z)*(d-x)
            if det>=-1e-8:continue
            lo=cell(min(x,a,d),min(z,c,f))
            hi=cell(max(x,a,d),max(z,c,f))
            for i in range(lo[0],hi[0]+1):
                for j in range(lo[1],hi[1]+1):
                    index[i,j].append((x,y,z,a-x,b-y,c-z,d-x,e-y,f-z,det))
    def offsets(u,h,v):
        for x,y,z,a,b,c,d,e,f,det in index[cell(u,v)]:
            t=((u-x)*f-(v-z)*d)/det
            s=((v-z)*a-(u-x)*c)/det
            if min(t,s,1-t-s)>-1.e-5:yield h-y-b*t-e*s
    points={p for name in ['CloudCuts','CrownCuts'] for _,t in triangles(project/('Prop_'+name+'.obj')) for p in t}
    off=[p for p in points if not any(.009<v<.061 for v in offsets(*p))]
    assert points and not off,(len(off),off[:4])
    return len(points)

RUNS='whole north secret viewer mill drop out escape mixed fall retry wide weigh'.split()
GALLERY=['flight','bank','short'] if SHUTTLE else []
RUNS+=GALLERY

def check_shuttle(data,report,steering):
    from shared_sites import sites,active
    from build import game
    sites(Layout(route()),project)
    report['convex_failures']={k:d['convex_failures'] for k,d in data.items()}
    assert not any(report['convex_failures'].values()),report['convex_failures']
    for tag in ('north','whole','secret'):
        west=[s for f,s in data[tag]['signals'] if s.startswith('EQ_West_')]
        assert [s[8:] for s in west if s[8:] in ('Near','Far','Middle')]==['Near','Far','Middle'],west
    report['activation']=active(release,project,nmo,game)
    report['landings']={}
    for tag in ('flight','bank','short'):
        d=data[tag]
        rows=steering(tag)
        assert not d['falls'] and not d['finish'] and sum(s=='Checkpoint reached' for f,s in d['signals'])==2,tag
        assert abs(d['last'][1][0]+430)<2 and abs(d['last'][1][2]+96)<2,tag
        gap=[p for p in rows.values() if -288<p[0]<-279 and abs(p[2]-150)<7]
        pocket=[p for p in rows.values() if -304<p[0]<-262 and abs(p[2]-150)<13 and p[1]<-76]
        bank=any(-355<p[0]<-300 and p[2]<95 for p in rows.values())
        assert (bool(gap),bool(pocket),bank)==dict(flight=(True,False,False),short=(True,True,True),bank=(False,False,True))[tag],tag
        report['landings'][tag]=dict(airborne=bool(gap),recovered=bool(pocket),lower_bend=bank)

def check():
    from verify import steering
    from seam_check import check_seams
    from finish_check import inspect
    data={tag:result(tag) for tag in RUNS}
    suffix=['Assembled','Log','Balanced','Peg','Return']
    full=['whole','north','secret','viewer','wide','weigh']
    for tag,d in data.items():
        if tag in GALLERY:continue
        signals=[name for f,name in d['signals']]
        cp=signals.count('Checkpoint reached')
        assert len(d['falls'])==int(tag in ('fall','retry')),(tag,d['falls'])
        if tag in full:
            assert d['finish'] and d['ball']=='Wood' and cp==7 and signals[-1]=='Level_Finish',tag
        else:
            assert not d['finish'] and cp==(3 if tag=='fall' else 4),(tag,cp)
        seq=[s[8:] for s in signals if s.startswith('EQ_Mill_')]
        if tag in ('whole','north','wide','weigh'):assert not seq
        elif tag in ('out','escape'):assert sorted(seq)==['Repair2','Repair3']
        else:
            assert sorted(seq[:6])==['Repair'+str(i) for i in range(1,7)],(tag,seq)
            assert seq[6:]==(suffix[:1] if tag=='fall' else suffix),(tag,seq)
            assert seq.index('Assembled')==6
            if tag in ('secret','mixed'):
                cp3=[f for f,s in d['signals'] if s=='Checkpoint reached'][2]
                assert sum(f<cp3 and s.startswith('EQ_Mill_Repair') for f,s in d['signals'])==(6 if tag=='secret' else 2)
    assert data['fall']['falls']==data['retry']['falls']
    assert [s[9:] for f,s in data['weigh']['signals'] if s.startswith('EQ_Court_')]==[
        'Draw','Free','Light','Heavy','Light','Heavy','Middle','Level']
    sha=data['viewer']['map_sha256']
    keys=json.loads((out/f'keys-{sha}-viewer.json').read_text())
    assert keys['inputs_sha256']==hashlib.sha256((out/'Inputs.json').read_bytes()).hexdigest()
    assert keys['signals']==sorted([e for e in data['viewer']['signals'] if e[1]!='Life_Up'],
        key=lambda e:(e[0],e[1]=='EQ_Gear_Meshed'))
    report=dict(map_sha256=sha,keys_verified=True,seams=check_seams(project,release,nmo),models=inspect(project),
                sloping_inlays=inclined())
    if SHUTTLE:
        from receivers import audit
        check_shuttle(data,report,steering)
        report['shadows']=audit(project,release,nmo)
    print(report,flush=True)
    hits={}
    # Omit movable collision bodies. Their rest positions no longer
    # correspond to the geometry on screen once a mechanism has fired.
    for t in ['whole','north','secret','viewer','drop','wide']+GALLERY:
        hits[t]=trim_check(steering(t))
        assert not hits[t],(t,hits[t])
    report['decorative_vertex_hits']=hits
    report['runs']={tag:{k:d[k] for k in ['finish','ball','falls','signals','last']} for tag,d in data.items()}
    (out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Verified',len(data),'runs',len(full),'finishes')

def entrances():
    """Record all three approaches with the original camera and a single key route per approach."""
    from concurrent.futures import ThreadPoolExecutor
    from tempfile import TemporaryDirectory
    from pathlib import Path
    import subprocess
    def render(name,start,course,spans):
        shots=[i for a,b in spans for i in range(a,b,2)]
        d=simulate(course,name,shots[-1]+5,shots=shots,start=start)
        assert not d['falls'] and d['last'][0]>=shots[-1]
        if start==1:
            assert [s[8:] for _,s in d['signals'] if s.startswith('EQ_Mill_')]==[
                'Repair1','Repair2','Repair3','Repair4','Repair5','Repair6','Assembled']
        else:assert d['last'][1][1]<-240
        return [out/name/(str(t)+'.png') for t in shots]
    l=Layout(route())
    with ThreadPoolExecutor(max_workers=3) as pool:
        a=pool.submit(render,'exhibit',1,main_track(l,'secret'),
            [(f-60,f+76) for f in [1626,12846,26402,34510,40998,46066]]+[(48530,48910)])
        b=pool.submit(render,'shelves',4,plan(l,'drop'),[(2110,2750)])
        c=pool.submit(render,'window',4,plan(l),[(2190,2440),(3070,3290)])
        frames=a.result()+b.result()+c.result()
    with TemporaryDirectory() as folder:
        for j,p in enumerate(frames):
            assert p.is_file()
            (Path(folder)/('%05d.png'%j)).symlink_to(p)
        subprocess.run(['ffmpeg','-loglevel','error','-framerate','30','-i',folder+'/%05d.png','-an','-c:v','libx264',
                        '-threads','2','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',
                        '-y',str(out/'Entrances.mp4')],check=True)
    print(len(frames),'frames at 30 fps')

def bundle():
    from zipfile import ZipFile,ZIP_DEFLATED
    import subprocess
    sha=hashlib.sha256(release.read_bytes()).hexdigest()
    report=json.loads((out/'checks.json').read_text())
    assert report['map_sha256']==sha and set(report['runs'])==set(RUNS)
    for tag in (('film_flight','film_short','film_bank','viewer') if SHUTTLE else ('window','shelves','exhibit','viewer')):
        assert not result(tag)['falls']
    extra=[]
    if SHUTTLE:
        transfer=json.loads((out/'transfer.json').read_text())
        assert transfer['map_sha256']==sha and not transfer['simultaneous_duplicates']
        assert report['shadows']['receivers'] and not report['shadows']['shadow_warnings']
        extra=['transfer.json']
    videos=['Shuttle.mp4'] if SHUTTLE else ['Origin.mp4','Entrances.mp4']
    for name,count in zip(videos,(1165,) if SHUTTLE else (3050,1153)):
        file=out/name
        assert file.stat().st_mtime>=release.stat().st_mtime
        n=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',str(file)])
        assert int(n)==count,(file,n)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(file),'-f','null','-'],check=True)
    (out/'README_zh-CN.md').write_bytes((MAP/'docs'/(EDITION+'.md')).read_bytes())
    package=out/(EDITION+'.zip')
    with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=6) as archive:
        archive.write(release,f'Equilibrium-{EDITION}.nmo')
        for name in ['README_zh-CN.md','checks.json',*extra,*videos]:
            archive.write(out/name,name)
    with ZipFile(package) as archive:
        assert archive.testzip() is None
        assert hashlib.sha256(archive.read(f'Equilibrium-{EDITION}.nmo')).hexdigest()==sha
    print(package,package.stat().st_size,sha)

def dial():
    # With the viewer's IVP settings the courier can arrive later than
    # the first fan ride. Stay on the switch until the cargo has arrived.
    l=Layout(route())
    steps=main_track(l,'north')
    steps[steps.index([170,-588,-130,500])]=[170,-588,-130,1850]
    frames=[f for f in range(22800,23900,45)]+[f for f in range(41250,42500,45)]
    d=simulate(steps,'dial_wind',42700,start=1,shots=frames)
    assert not d['falls'] and not d['convex_failures']
    marks=[s for f,s in d['signals'] if s in ('EQ_Wind_Open','EQ_East_Open','EQ_Axis_Open')]
    assert marks==['EQ_Wind_Open','EQ_East_Open','EQ_Axis_Open'],marks

def shuttle_movie():
    """Re-run the three approaches and compare the selected frames with the tests."""
    from pathlib import Path
    import subprocess,tempfile
    from concurrent.futures import ThreadPoolExecutor
    from verify import steering
    from math import dist
    def render(case,start,stop):
        witness=result(case)
        steps=json.loads((out/case/'steering.json').read_text())
        shots=list(range(start,stop,2))
        name='film_'+case
        d=simulate(steps,name,stop+5,start=3,shots=shots)
        assert not d['falls'] and witness['map_sha256']==d['map_sha256']
        expected,actual=steering(case),steering(name)
        assert all(dist(expected[f][:3],actual[f][:3])<.1 for f in shots)
        return [out/name/(str(f)+'.png') for f in shots]
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs=[pool.submit(render,*args) for args in [('flight',810,1530),('bank',1010,1540),('short',1170,2250)]]
        frames=[p for job in jobs for p in job.result()]
    with tempfile.TemporaryDirectory() as folder:
        for j,p in enumerate(frames):
            assert p.is_file()
            (Path(folder)/('%05d.png'%j)).symlink_to(p)
        subprocess.run(['ffmpeg','-loglevel','error','-framerate','30','-i',folder+'/%05d.png',
                        '-an','-c:v','libx264','-threads','2','-crf','18','-preset','veryfast','-pix_fmt',
                        'yuv420p','-movflags','+faststart','-y',str(out/'Shuttle.mp4')],check=True)
    print(len(frames),'frames at 30 fps')

def movie():
    if SHUTTLE:return shuttle_movie()
    from film import film
    film('viewer',4,out/'Origin.mp4',windows=[
        (860,1130),(2140,2490),(3080,3400),(3560,3830),(4350,4590),
        (5430,5660),(6570,6860),(7250,8110),(8240,8520),(8680,9390),
        (9500,9900),(11350,11670),(19740,20100),(37280,37620),
        (54230,54750),(57020,57360)],batch_size=560)

if __name__=='__main__':
    for op in sys.argv[1:]:
        if op=='layout':
            l=Layout(route())
            print(l.sector_starts,l.scale_entry,l.vault_hub,l.warnings)
            for tag in ['window','drop','direct']:print(tag,len(plan(l,tag)))
        elif op=='dial' and SHUTTLE:dial()
        elif op=='transfer' and SHUTTLE:
            from shared_sites import transition
            l=Layout(route())
            transition(l,main_track(l,'north'),out)
        elif op=='check':check()
        elif op=='entrances':entrances()
        elif op=='film':movie()
        elif op=='bundle':bundle()
        elif op=='issue':
            from recover import replay_keys
            d=result('viewer')
            assert d['finish'] and not d['falls']
            events=[e for e in d['signals'] if e[1]!='Life_Up']
            events.sort(key=lambda e:(e[0],e[1]=="EQ_Gear_Meshed"))
            inputs=dict(viewer=dict(events=events,finish=d['finish'],keys=replay_keys('viewer',d['finish'])),
                        map_sha256=d['map_sha256'],seed=1,delta_ms=16.667)
            (out/'Inputs.json').write_text(json.dumps(inputs,indent=2)+'\n')
        elif op=='build':
            out.mkdir(parents=True,exist_ok=True)
            assemble(route())
        elif op in RUNS:test(op)
        else:raise SystemExit(op)
