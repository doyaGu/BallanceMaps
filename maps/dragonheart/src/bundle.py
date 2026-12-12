"""Check release evidence before creating the self-contained map download."""
from pathlib import Path
import json,zipfile,hashlib,re,os
here=Path(__file__).resolve().parent
out=Path(os.environ.get('OUT',here/'../build')).resolve()
def read(name):
    return json.loads((out/name).read_text())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

sha=digest(out/'Dragonheart.nmo')
evidence=read('orders.json')
results=evidence['runs']
assert evidence['map_sha256']==sha and len({tuple(r['order']) for r in results})==24
assert all(r['passed'] and r['cleared']==r['order'] and r['points'] in (35,37) for r in results)
assert sum(r['points']==35 for r in results)==6
assert read('gates.json')['sha256']==sha
assert all(not (g['passed'] or g['gate_signal']) and g['held_frames']>=1000 for g in read('gates.json')['gates'])
for name in ['main','recover','skip']:
    doc=read(name+'.json')
    assert doc['map_sha256']==sha
    if name=='skip':
        assert not doc['finished'] and len(doc['falls'])>=2
        seen=(out/'skip_signals.log').read_text()
        assert len(re.findall(r'Gong_\w+_Clear"',seen))==3 and 'Checkpoint reached' not in seen
        crossings=[]
        for index,(x,y,z) in enumerate(doc['path']['points']):
            if 188<x<192 and abs(z)<1 and 1.2<y<1.45:
                crossings.append(index)
        assert max(crossings)-min(crossings)>2500
        continue
    assert doc['finished'] and doc['falls']==[] and doc['departure_falls']==[]
    if name=='main':
        assert doc['missed']==[] and len(doc['life_frames'])==3
        crossing=[y for x,y,z in doc['path']['points'] if 162.5<x<202.9 and abs(z)<1]
        assert len(crossing)>20 and max(crossing)-min(crossing)<.05
    assert len(re.findall(r'Gong_\w+_Clear"',(out/(name+'_signals.log')).read_text()))==4
assert read('verification.json')['status']=='passed'
assert read('verification.json')['checks']['camera_occlusion']['occluded_samples']==0
assert (out/'Dragonheart.html').stat().st_mtime>=(out/'orders.json').stat().st_mtime
for name in ['Dragonheart']:
    root=out
    with zipfile.ZipFile(root/(name+'.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as package:
        for f in [name+'.nmo',name+'.html',name+'.png','Awakening.png']:
            package.write(root/f,f)
        if name=='Dragonheart':package.write(root/'Plaza.png','Plaza.png')
    with zipfile.ZipFile(root/(name+'.zip')) as z:
        assert z.testzip() is None
        assert z.read(name+'.nmo')==(root/(name+'.nmo')).read_bytes()
    print(name,'package checked')
print('Fastest',min(results,key=lambda x:x['time']))
print('Slowest',max(results,key=lambda x:x['time']))
