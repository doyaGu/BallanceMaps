"""A second run of the packaged level in libnmo, including the native in-game camera."""
from trial import (release,project,game,nmo,out,base_for,steer_from,steer_text,FRAME_MS,BALLS)
import json,shutil,tempfile,subprocess,csv
from pathlib import Path
points=json.loads((out/'main_points.json').read_text())
shots=out/'game'
shots.mkdir(exist_ok=True)
frames=[685,745,2940,3653,3669,3710,4650,6700,6836,8038,8800,9390,10080,10546,11556,13810,14280,14508]
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    shutil.copyfile(release,tmp/'Level_01.NMO')
    cmd=[nmo.executable,'behavior','run','--headless','--physics','ivp','--delta',FRAME_MS,'--seed','1',
         '--write',str(tmp),'--path',str(game),'-n','14650',
         '--steer',steer_text(points)+'@'+str(steer_from(1)),'--steer-object',BALLS,'--steer-log',str(tmp/'steer.csv'),
         '--shot',','.join(str(shots/(str(f)+'.png'))+'@'+str(f)for f in frames),str(base_for(project,nmo,1))]
    subprocess.run(cmd,check=True,cwd=game,stdout=subprocess.DEVNULL,timeout=160)
    def read_points(p):
        with p.open() as stream:return [[r[k] for k in ['frame','object_name','x','y','z']] for r in csv.DictReader(stream)]
    t=read_points(tmp/'steer.csv');u=read_points(project/'steer.csv')
    assert t==u,(len(t),len(u),t[-1],u[-1])
    assert all((shots/(str(f)+'.png')).is_file() for f in frames)
    print('Verified identical path for',len(t),'samples on native screenshot run')
