"""Attempt the straight line from a checkpoint before touching the correct pads."""
from build import *
import mechanics
from ballance.verify.play import base_for,steer_text
from ballance.runtime import BALLS, FRAME_MS, steer_from
from ballance.core.geometry import at
from pathlib import Path
import tempfile,subprocess,csv,shutil,hashlib
def try_doors():

    level=out/'Dragonheart.nmo'
    result=dict(sha256=hashlib.sha256(level.read_bytes()).hexdigest(),gates=[])
    for name,(sector,p,d,h) in Layout(route).temples.items():
        mechanics.ORDER=[name]
        plan=Layout(route)
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            shutil.copyfile(level,folder/'Level_01.NMO')
            if sector in (1,3):
                sector=1
                k=plan.points.index(list(at(p,d,6,0)))
                path=plan.points[:k]
            else:path=[list(at(p,d,0,0))]
            # run straight down the middle of the hall, with no valid solution
            path=path+[list(at(p,d,t,0)) for t in (28,52.5,78)]
            start=steer_from(sector)
            cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,
                 '--seed','1','--write',str(folder),'--path',str(game),'-n',str(start+3200),
                 '--steer',steer_text(path)+'@'+str(start),'--steer-object',BALLS,
                 '--steer-log',str(folder/'steer.csv'),str(base_for(project,nmo,sector))]
            with (folder/'log').open('wb') as log:
                subprocess.run(cmd,cwd=game,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=160)
            with (folder/'steer.csv').open() as stream:
                samples=[(float(r['x'])-p[0])*d[0]+(float(r['z'])-p[1])*d[1]
                         for r in csv.DictReader(stream) if int(r['frame'])>=start]
            record=dict(name=name,furthest=max(samples),held_frames=sum(53<x<55 for x in samples),
                passed=max(samples)>62,gate_signal=('Gong_'+name+'_Open') in (folder/'log').read_text(errors='replace'))
            print(record,flush=True)
            result['gates'].append(record)
    (out/'gates.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':try_doors()
