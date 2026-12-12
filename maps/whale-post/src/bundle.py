from build import out,project,Path,json
import re,shutil,zipfile,hashlib
def read(key):return json.loads((out/(key+'.json')).read_text())
sha=hashlib.sha256((out/'WhalePost.nmo').read_bytes()).hexdigest()
checks=read('verification')['checks']
assert {k for k,v in checks.items()if v['status']!='passed'}=={'camera_occlusion','geometry'}
assert len(checks['geometry']['findings'])==1 and 'Cradle' in checks['geometry']['findings'][0]['what']
assert not checks['play']['falls_before_finish'] and not checks['play']['falls_during_departure']
proof=dict(map='鲸邮局 · WhalePost.nmo',sha256=sha,engine='libnmo / IVP',routes=[],recovery=[],checks={k:v['status']for k,v in checks.items()},geometry=checks['geometry']['findings'],camera={k:checks['camera_occlusion'][k]for k in ['occluded_samples','blind_spots']})
for key,desc in [('main','太阳 · 秋千'),('dawn','月亮 · 秋千'),('direct','太阳 · 直达'),('flight','月亮 · 直达'),('rush','太阳 · 秋千 · 全速推箱')]:
    d=read(key)
    assert d['map_sha256']==sha and d['finished'] and len(d['sectors'])==7 and not (d['falls'] or d['departure_falls'])
    log=(out/(key+'_signals.log')).read_text()
    events=re.findall(r'\[(\d+)\].*?sends "Post_(\w+)_(Arrived|Berthed)"',log)
    a,b=('Dawn','Azure') if '月' in desc else ('Dusk','Saffron')
    frames={name+'_'+event:int(n)for n,name,event in events}
    assert len(events)==10 and {p for f,p,e in events}=={a,b,'Crate','Spray','Stone'}
    assert frames[a+'_Arrived']==frames[b+'_Arrived'] and frames[a+'_Berthed']==frames[b+'_Berthed']
    for what in (a,b,'Crate','Spray','Stone'):assert frames[what+'_Berthed']>frames[what+'_Arrived']
    points=d['reward_events']['Extrapoint_Hit']
    lives=len(d['life_frames'])
    assert (points,lives)==((24,2) if '直达' in desc else (26,3))
    proof['routes'].append(dict(route=desc,time=d['time'],checkpoints=len(d['sectors'])-1,falls=0,extra_points=points,extra_lives=lives,signals=frames))
for key,label,sec in [('miss','漏投纸球',2),('late','未发出石球',5),('wrong','误入另一风口',7)]:
    d=read(key)
    assert d['map_sha256']==sha and not d['finished'] and d['falls'][0]['sector']==sec
    retry=read(key+'_retry')
    assert retry['sha256']==sha and d['falls'][0]['frame']==retry['fall']
    signals=retry['signals']
    assert sum('Ball Off' in e for e in signals)==1 and 'Level_Finish' in signals[-1]
    assert sum('Checkpoint reached' in e for e in signals)==6
    proof['recovery'].append(dict(case=label,sector=sec,fall=retry['fall'],finish=int(signals[-1].split(']')[0][1:]),events=signals))
(out/'proof.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2))
shutil.copyfile(out/'main_points.json',out/'route_points.json')
assert read('route_points')==json.load(open(project/'route_points.json'))
files=['WhalePost.nmo','WhalePost.png','WhalePost.html']
with zipfile.ZipFile(out/'WhalePost.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for name in files:z.write(out/name,name)
with zipfile.ZipFile(out/'WhalePost.zip')as z:
    assert z.testzip() is None and z.namelist()==files
    for name in files:assert z.read(name)==(out/name).read_bytes()
print(sha,[(k,(out/k).stat().st_size)for k in files+['WhalePost.zip']])
