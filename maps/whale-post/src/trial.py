"""Play the packed map with stock behavior scripts and IVP."""
import mechanics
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
release = out/'WhalePost.nmo'
route=json.loads((project/'route.json').read_text())
def run(name,points):
    frames=int(os.environ.get('FRAMES',22500))
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        shutil.copyfile(release,folder/'Level_01.NMO')
        shutil.copyfile(project/'manifest.json',folder/'manifest.json')
        (folder/'route_points.json').write_text(json.dumps(points))
        base=base_for(project,nmo,1)
        command=[nmo.executable, 'behavior','run','--physics','ivp','--delta',FRAME_MS,
                 '--seed','1','--write',str(folder),'--path',str(game),'-n',str(frames),
                 '--steer',steer_text(points)+'@'+str(steer_from(1)),'--steer-object',BALLS,
                 '--steer-log',str(folder/'steer.csv'),'--physics-log',str(out/(name+'_motion.csv')),str(base)]
        with (folder/'run.log').open('wb') as stream:
            subprocess.run(command,cwd=game,stdout=stream,stderr=subprocess.STDOUT,
                           timeout=240,check=True)
        if os.environ.get('DEBUG'):
            shutil.copyfile(folder/'run.log',out/'debug.log')
            shutil.copyfile(folder/'steer.csv',out/'debug.csv')
        result=read_run(folder,frames)
        stats,track=summarize(result,1)
        log=(folder/'run.log').read_text(errors='replace')

        events = Counter(re.findall(r'sends "([^"]+)"',log))
        stats['reward_events']={k:v for k,v in events.items()
                                if 'extra' in k.lower() or 'life' in k.lower()}
        pickups=[line for line in log.splitlines() if 'sends "Life_Up"' in line]
        stats['life_frames']=sorted({int(line.split(']')[0].strip('[ ')) for line in pickups})
        print(stats['reward_events'])
        print(name,stats['finished'],stats['time'],'checkpoints',events['Checkpoint reached']//2,
              'falls',stats['falls'],result.departure_falls,'near end',track['points'][-1])
        if name=='main': print('missed',[(k,v) for k,_,v in result.missed])
        print('stalls',stats['stalls'][-2:])
        record={'map_sha256':hashlib.sha256(release.read_bytes()).hexdigest(),
                **stats,'departure_falls':result.departure_falls,'path':track}
        (out/(name+'.json')).write_text(json.dumps(record,ensure_ascii=False))
        (out/(name+'_points.json')).write_text(json.dumps(points))

        print('signals',[(k,v) for k,v in events.items() if 'Post_' in k or 'Elev_' in k])
        signals=[line for line in log.splitlines() if any(k in line for k in ['Post_','Elev_Up','Elev_Down','Ball Off','Checkpoint reached','Life_Up']) and 'sends' in line]
        (out/(name+'_signals.log')).write_text('\n'.join(signals)+'\n')

if __name__=='__main__':
    import sys
    for key in sys.argv[1:] or ['main']:
        if key.startswith('skip'):
            alt=json.loads((project/'route.json').read_text())
            alt['sectors'][int(key[-1])-1][1]['branches'][0]['visit']=False
            points=Layout(alt).points
        else:
            points=json.loads((project/'route_points.json').read_text())
        run(key,points)
