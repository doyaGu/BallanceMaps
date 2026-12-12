"""Run 50 fresh load/approach/socket cycles in libnmo. No writes to the game or test state."""
import csv,hashlib,io,json,re,shutil,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from trial import BALLS, FRAME_MS, steer_from, steer_text, normal_game, nmo, game, release, out
from course import Layout,course

def sweep(through=False):
    level=Layout(course())
    path=level.points
    k=level.retry_at
    base=normal_game()
    digest=hashlib.sha256(release.read_bytes()).hexdigest()
    def one(cycle):
        offset=(-.50,-.25,0,.25,.50)[cycle%5]
        delay=(0,3,6,9,12,18,24,30,36,48)[cycle//5]
        x=level.slot[0]+offset
        way=path[:k+3]+[[x,11,-25,delay],[x,23],[x,43,-25,32],[x,13],
                              [x+14,14],[x+14,61]]+path[k+9:(95 if through else k+12)]
        with tempfile.TemporaryDirectory(prefix='equilibrium-load-') as d:
            temp=Path(d)
            shutil.copyfile(release,temp/'Level_01.NMO')
            cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,
                 '--seed',str(cycle+1),'--write',d,'--path',str(game),'-n','3350' if through else '1760',
                 '--steer',steer_text(way)+'@'+str(steer_from(1)),'--steer-object',BALLS,
                 '--steer-log',str(temp/'in.csv'),str(base)]
            proc=subprocess.run(cmd,cwd=game,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                timeout=90,check=True)
            hits=re.findall(rb'\[ *(\d+)\][^\n]*?sends "(EQ_Street_Engaged|EQ_Street_Locked|Ball Off|EQ_Winch_Engaged)"',proc.stdout)
            events=[(int(f),e.decode()) for f,e in hits]
            with (temp/'in.csv').open() as stream:
                rows=list(csv.DictReader(stream))
                approach=[r for r in rows if 19<float(r['z'])<24 and float(r['y'])<0 and abs(float(r['x'])-x)<2]
            names=[e for f,e in events]
            success=(names==['EQ_Street_Engaged','EQ_Street_Locked'] and bool(approach))
            crossed=any(23 < float(r['x']) < 30 and abs(float(r['z'])) < 3 and
                        float(r['y']) > 0 and r['object_name']=='Ball_Paper' for r in rows)
            if through:
                success = success and crossed
            return dict(crossed_paper=crossed,seed=cycle+1,offset=offset,settle=delay,
                        contact_speed=max([float(r['speed']) for r in approach] or [0]),
                        events=events,passed=success)
    with ThreadPoolExecutor(max_workers=5) as workers:
        samples=list(workers.map(one,range(50)))
    result={'map_sha256':digest,'engine':nmo.executable,'cases':samples,'passed':sum(s['passed'] for s in samples)}
    (out/('return.json' if through else 'socket.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['passed'],'of',len(samples),[s['seed'] for s in samples if not s['passed']])
    assert result['passed']==50
if __name__=='__main__':
    import sys
    sweep('--cross' in sys.argv)
