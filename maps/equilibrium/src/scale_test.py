"""Sweep both directions of the poise from CP1, including real carriage transit."""
import csv
import hashlib
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from ballance.runtime import BALLS, FRAME_MS, steer_from
from ballance.verify.play import steer_text
from build import nmo, out, game, release
from boot import normal_game
from course import Layout, course

SEQUENCE = tuple('EQ_West_'+k for k in
                 'Near Crossing Crank Siding Far Dispatched Received Return Middle Ready'.split())


def run_sweep():
    l=Layout(course())
    p=l.points
    start=l.sector_starts[1]['point']
    c=l.console_index
    r=l.return_index
    w=l.wharf_index-start
    base=normal_game(2)
    digest=hashlib.sha256(release.read_bytes()).hexdigest()
    def one(i):
        offset=(-.4,-.2,0,.2,.4)[i%5]
        wait=(0,3,9,15,22,28,36,42,52,65)[i//5]
        # The short return is a genuine roll in reverse across the same beam.
        route=[v[:] for v in p[start:c+1]]+[[-577,-120],[-533,-120],[-504,-120,-12,18]]
        pos=len(route)
        route.extend(v[:] for v in p[r+2:r+16])
        for k in (w+3,w+4,w+5,pos,pos+1,pos+2):
            route[k][1]+=offset
        route[w+3][3]+=wait
        for k in (pos+7,pos+8):
            route[k][1]-=offset
        with TemporaryDirectory(prefix='eq-scale-') as root:
            tmp=Path(root)
            shutil.copyfile(release,tmp/'Level_01.NMO')
            cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,
                 '--seed',str(101+i),'--write',root,'--path',str(game),'-n','6500',
                 '--steer',steer_text(route)+'@'+str(steer_from(2)),'--steer-object',BALLS,
                 '--steer-log',str(tmp/'drive.csv'),str(base)]
            with (tmp/'run.log').open('wb') as stream:
                subprocess.run(cmd,cwd=game,stdout=stream,stderr=subprocess.STDOUT,timeout=180,check=True)
            events=[]
            pattern=re.compile(rb'\[ *(\d+)\][^\n]*?sends "(EQ_West_\w+|Ball Off)"')
            with (tmp/'run.log').open('rb') as log:
                for line in log:
                    if b'sends "' not in line: continue
                    if m:=pattern.search(line):
                        events.append((int(m[1]),m[2].decode()))
            with (tmp/'drive.csv').open() as stream:
                rows=list(csv.DictReader(stream))
            contact=max((float(q['speed']) for q in rows if -493<float(q['x'])<-490
                         and abs(float(q['z'])+137.5)<1 and int(q['frame'])<3500),default=0)
            passed=(tuple(e for f,e in events)==SEQUENCE and contact>0
                    and any(float(q['z'])<-180 and abs(float(q['x'])+460)<2 for q in rows))
            if not passed:
                shutil.copyfile(tmp/'drive.csv',out/f'scale-failed-{101+i}.csv')
            return dict(seed=101+i,offset=offset,settle=wait,contact_speed=contact,events=events,passed=passed)
    with ThreadPoolExecutor(4) as pool:
        trials=[]
        for result in pool.map(one,range(50)):
            trials.append(result)
            if not result['passed'] or len(trials)%10==0:
                print(len(trials),result,flush=True)
    summary=dict(map_sha256=digest,engine=nmo.executable,cases=trials,passed=sum(r['passed'] for r in trials))
    (out/'scale.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary['passed'],'of',len(trials))
    assert summary['passed']==len(trials)


if __name__=='__main__':
    run_sweep()
