"""Drive the exported NMO itself on the main line and via the outer reward quay."""
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path
import shutil
import subprocess
import tempfile

from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.core.project import object_position
from ballance.route.layout import Layout
from ballance.runtime import BALLS, FRAME_MS, steer_from
from ballance.trial import summarize
from ballance.verify.play import base_for, read_run, steer_text

pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
game = Path(os.environ['BALLANCE']).resolve()
nmo=Nmo(os.environ['NMO'])
pin_data_dir(nmo.executable)
project = out/'project'
release = out/'Cloud_Harbor.nmo'
route=json.loads((project/'route.json').read_text())
manifest=json.loads((project/'manifest.json').read_text())
rewards={obj['name']:object_position(obj) for obj in manifest['scenes'][0]['objects']
         if obj['name'].startswith('P_Extra_')}


def via_quay():
    route['sectors'][0][3]['branches'][0]['take']=True
    return Layout(route).points


def collect():
    path = via_quay()
    def between(after, *names):
        for i,at in enumerate(path):
            if abs(at[0]-after[0])<.01 and abs(at[1]-after[1])<.01:
                stops=[]
                for name in names:
                    if isinstance(name, list):
                        stops.append(name)
                    else:
                        x,_,z=rewards['P_Extra_'+name]
                        stops.append([x,z])
                path[i+1:i+1]=stops
                return
        raise ValueError(after)
    between([244.23,160.34],'Point_10')
    between([203.23,228.84],'Point_12')
    between([-21.09,228.84],'Life_02',[-21.09,228.84],
            [-42,228.84],[-73,228.84],'Life_03',[-73,228.84],[-42,228.84],[-21.09,228.84])
    between([340.48,167],'Life_04',[340.48,167])
    between([317.98,167],'Point_27')
    between([307.98,167],'Point_28')
    return path


def run(name,points):
    frames=10200
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        shutil.copyfile(release,folder/'Level_01.NMO')
        shutil.copyfile(project/'manifest.json',folder/'manifest.json')
        (folder/'route_points.json').write_text(json.dumps(points))
        base=base_for(project,nmo,1)
        command=[nmo.executable, 'behavior','run','--physics','ivp','--delta',FRAME_MS,
                 '--seed','1','--write',str(folder),'--path',str(game),'-n',str(frames),
                 '--steer',steer_text(points)+'@'+str(steer_from(1)),'--steer-object',BALLS,
                 '--steer-log',str(folder/'steer.csv'),str(base)]
        with (folder/'run.log').open('wb') as stream:
            subprocess.run(command,cwd=game,stdout=stream,stderr=subprocess.STDOUT,
                           timeout=240,check=True)
        result=read_run(folder,frames)
        stats,track=summarize(result,1)
        log=(folder/'run.log').read_text(errors='replace')
        events = Counter(re.findall(r'sends "([^"]+)"',log))
        stats['reward_events']={k:v for k,v in events.items()
                                if 'extra' in k.lower() or 'life' in k.lower()}
        pickups=[line for line in log.splitlines() if 'sends "Life_Up"' in line]
        stats['life_frames']=sorted({int(line.split(']')[0].strip('[ ')) for line in pickups})
        print(stats['reward_events'], pickups)
        if name=='collector' and (len(stats['life_frames'])!=4 or
                                  events['Extrapoint_Hit']!=31 or stats['missed']):
            raise RuntimeError('Incomplete pickups')
        print(name,stats['finished'],stats['time'],'checkpoints',len(stats['sectors'])-1,
              'falls',stats['falls'],result.departure_falls,'near end',track['points'][-1])
        print('missed',[(k,v) for k,_,v in result.missed])
        print('stalls',stats['stalls'][-2:])
        record={'map_sha256':hashlib.sha256(release.read_bytes()).hexdigest(),
                **stats,'departure_falls':result.departure_falls,'path':track}
        (out/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False))
        (out/(name+'_points.json')).write_text(json.dumps(points))
        if not (stats['finished'] and len(stats['sectors'])==7 and not result.falls
                and not result.departure_falls and stats['ball']=='Wood'):
            raise RuntimeError(name+' did not finish cleanly')


if __name__=='__main__':
    import sys
    tests={'main':lambda:json.loads((project/'route_points.json').read_text()),
           'outer':via_quay,'collector':collect}
    for key in sys.argv[1:] or tests:
        run(key,tests[key]())
