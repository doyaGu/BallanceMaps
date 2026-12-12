"""Export the custom level and its optional local replay and reference views."""
from build import out
import hashlib,json
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
sha=hashlib.sha256((out/'Windlass.nmo').read_bytes()).hexdigest()
proof=json.loads((out/'proof.json').read_text())
sight=json.loads((out/'live_sight.json').read_text())
assert proof['sha256']==sight['sha256']==sha
assert sight['blind']==0 and sight['samples']==14203
for m in ('main','cargo','staywood','speed','idle','untipped'):
    data=json.loads((out/(m+'.json')).read_text())
    assert data['map_sha256']==sha
    if m in ('untipped','idle'):
        assert not data['finished'] and data['path']['sectors'][-1]==(4 if m=='idle' else 1)
    else:
        assert data['finished'] and set(data['path']['sectors'])==set(range(1,9))
        assert not data['falls'] and not data['departure_falls']
assert proof['collected'][0]==[44,6]
assert '@@MESH@@' not in (out/'Windlass.html').read_text()
views=[(685,'01-卷扬门'),(3653,'02-吊桥'),(4650,'03-分流闸'),(6836,'04-转臂'),
       (8038,'05-升降笼'),(9390,'06-换槽'),(10080,'07-风仓'),(13810,'08-归航')]
with ZipFile(out/'Windlass.zip','w',compression=ZIP_DEFLATED,compresslevel=6) as bundle:
    for name in ('Windlass.nmo','Windlass.html','Windlass.png'):
        bundle.write(out/name,name)
    for frame,title in views:
        bundle.write(out/'game'/(str(frame)+'.png'),'截图/'+title+'.png',compress_type=ZIP_STORED)
with ZipFile(out/'Windlass.zip') as package:
    assert package.testzip() is None
    assert hashlib.sha256(package.read('Windlass.nmo')).hexdigest()==sha
    assert package.read('Windlass.html')==(out/'Windlass.html').read_bytes()
    print(sha,len(package.namelist()),'files verified')
