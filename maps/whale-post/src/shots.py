"""A second run of the packaged level in libnmo, including the native in-game camera."""
from trial import (release,project,game,nmo,out,base_for,steer_from,steer_text,FRAME_MS,BALLS)
import json,shutil,tempfile,subprocess,csv
from pathlib import Path
import sys
alt='moon' in sys.argv
points=json.loads((out/('flight_points.json' if alt else 'main_points.json')).read_text())
shots=out/('moon' if alt else 'game')
shots.mkdir(exist_ok=True)
frames=[432,645,689,766,810,852,1196,1252,1360,1456,1570,1620,2014,3330,3790,3828,3896,3920,4066,4850,5045,5095,5205,5240,5800,5940,6350,6466,6510,6670,6900,7540,7980,8092,8325,8510,8890,9240,9360,9430,9810]
if alt:frames=[1454,1622,1673,5850,6080,6180,6245,6730,8469,8585,8652,9030]
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    shutil.copyfile(release,tmp/'Level_01.NMO')
    cmd=[nmo.executable,'behavior','run','--headless','--physics','ivp','--delta',FRAME_MS,'--seed','1',
         '--write',str(tmp),'--path',str(game),'-n','10320',
         '--steer',steer_text(points)+'@'+str(steer_from(1)),'--steer-object',BALLS,'--steer-log',str(tmp/'steer.csv'),
         '--shot',','.join(str(shots/(str(f)+'.png'))+'@'+str(f)for i in frames for f in (i-1,i)),str(base_for(project,nmo,1))]
    if alt:del cmd[cmd.index('--seed'):cmd.index('--seed')+2]
    subprocess.run(cmd,check=True,cwd=game,stdout=subprocess.DEVNULL,timeout=160)
    def read_points(p):
        with p.open() as stream:return [[r[k] for k in ['frame','object_name','x','y','z']] for r in csv.DictReader(stream)]
    t=read_points(tmp/'steer.csv');u=read_points(out/'debug.csv')
    if alt:
        shutil.copyfile(tmp/'steer.csv',out/'moon.csv')
        u=json.load(open(out/'flight.json'))['path']['points']
        # trial.summarize retains the final frame even between samples.
        sampled=t[::2]
        if len(t)%2==0:
            sampled.append(t[-1])
        t=[[round(float(v),2) for v in row[2:]] for row in sampled]
    assert t==u,(len(t),len(u),t[-1],u[-1])
    assert all((shots/(str(f)+'.png')).is_file() for f in frames)
    print('Verified identical path for',len(t),'samples on native screenshot run')
