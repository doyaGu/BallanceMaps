"""Play the actual packed level through the game harness, never touching installed levels."""
import csv, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from build import release, project, game, out, nmo
from ballance.runtime import FRAME_MS, BALLS, steer_from
from ballance.verify.play import steer_text, read_run, sector_start
from boot import normal_game
from course import course,Layout


def simulate(path,tag,frames,shots=(),record=False,start=1,keys=(),handoff=None):
    run=out/tag
    run.mkdir(parents=True,exist_ok=True)
    base=normal_game(start,sector_start(project,start))
    with TemporaryDirectory() as temp:
        tmp=Path(temp)
        shutil.copyfile(release,tmp/'Level_01.NMO')
        shutil.copyfile(project/'manifest.json',tmp/'manifest.json')
        (tmp/'route_points.json').write_text(json.dumps(path))
        cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,
             '--seed','1','--write',str(tmp),'--path',str(game),'-n',str(frames),
             '--steer',steer_text(path)+'@'+str(handoff or steer_from(start)),'--steer-object',BALLS,
             '--steer-log',str(tmp/'steer.csv')]
        if keys:
            from play import arrow_script
            cmd+=['--lua',arrow_script(dict(keys=keys,finish=frames),tmp)]
        if record:cmd+=['--physics-log',str(run/'motion.csv')]
        if shots:
            # The shadow pass sees the last rendered frustum. After a long
            # headless skip, render the preceding frame into the scratch dir.
            frames_out=[]
            last=None
            for frame in sorted(set(shots)):
                if frame>1 and (last is None or frame-last>2):
                    frames_out.append(f'{tmp}/warm-{frame}.png@{frame-1}')
                frames_out.append(f'{run}/{frame}.png@{frame}')
                last=frame
            cmd+=['--headless','--shot',','.join(frames_out)]
        with (tmp/'run.log').open('wb') as stream:
            ret=subprocess.run(cmd+[str(base)],stdout=stream,stderr=subprocess.STDOUT,cwd=game,timeout=600)
        if ret.returncode or os.getenv('SAVE_LOGS'):
            shutil.copyfile(tmp/'run.log',run/'run.log')
        ret.check_returncode()
        shutil.copyfile(tmp/'steer.csv',run/'steer.csv')
        result=read_run(tmp,frames,start)
        logs=(tmp/'run.log').read_text(errors='replace')
        signals=[(int(f),name) for f,name in re.findall(r'\[ *(\d+)\][^\n]*?sends "(EQ_\w+|Checkpoint reached|Life_Up|Ball Off|Level_Finish)"',logs)]
        summary=dict(map_sha256=hashlib.sha256(release.read_bytes()).hexdigest(),frames=frames,
                     finish=result.finished,ball=result.finish_ball,falls=result.falls,
                     convex_failures=logs.count('make_triangles:calc_triangle_representation: Cannot convert'),
                     departure_falls=result.departure_falls,signals=sorted(set(signals)),
                     stalls=[str(s) for s in result.stalls],last=result.trace[-1] if result.trace else None)
        print(tag,json.dumps(summary)[:950],flush=True)
        (run/'result.json').write_text(json.dumps(summary,indent=2)+'\n')
        (run/'steering.json').write_text(json.dumps(path)+'\n')
        return summary

if __name__=='__main__':
    tag=sys.argv[1] if len(sys.argv)>1 else 'walk'
    path=json.loads((project/'route_points.json').read_text())
    shots=[int(f) for f in os.getenv('SHOTS','').split(',') if f]
    simulate(path,tag,int(os.getenv('FRAMES',5000)),shots,bool(os.environ.get('MOTION')))
