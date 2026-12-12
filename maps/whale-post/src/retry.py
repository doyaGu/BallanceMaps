"""Press the same arrow keys through one fall, then steer from the real respawn."""
from trial import nmo,game,project,release,out,json,Path,shutil,steer_from,steer_text,BALLS,FRAME_MS,base_for,subprocess,tempfile,re,hashlib
import csv,sys
def test(name):
    old=json.load(open(out/(name+'.json')))['falls'][0]
    stop,sec=old['frame'],old['sector']
    initial=json.load(open(out/(name+'_points.json')))
    index=json.load(open(project/'route_sectors.json'))[sec-1]['point']
    destination=json.load(open(out/'main_points.json'))[index:]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        shutil.copyfile(release,tmp/'Level_01.NMO')
        def run(points,start,frames,keys=None):
            cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,'--seed','1',
             '--write',str(tmp),'--path',str(game),'-n',str(frames),
             '--steer',steer_text(points)+'@'+str(start),'--steer-object',BALLS,'--steer-log',str(tmp/'steer.csv')]
            if keys:cmd+=['--keys',','.join(keys)]
            with open(tmp/'log','wb') as f:
                subprocess.run(cmd+[str(base_for(project,nmo,1))],check=True,cwd=game,timeout=120,stdout=f)
            return [line.rstrip() for line in open(tmp/'log',errors='replace') if 'sends "' in line and ('Post_' in line or 'to All_Gameplay#' in line and any(t in line for t in ('Ball Off','Checkpoint reached','Level_Finish')))]
        sig=run(initial,steer_from(1),stop+5)
        assert any(f'[{stop}]' in s and 'Ball Off' in s for s in sig)
        keys=[]
        rows=list(csv.DictReader(open(tmp/'steer.csv')))
        for key in ('left','right','up','down'):
            active=[int(r['frame'])for r in rows if r[key]=='1' and int(r['frame'])<=stop]
            groups=[]
            for ix in active:
                if not groups or groups[-1][-1]!=ix-1:groups.append([ix])
                else:groups[-1].append(ix)
            keys.extend(f'{key.title()}@{r[0]}-{r[-1]}'for r in groups)
        sig=run(destination,stop+124,13800,keys)
        print(name,len(keys),sig[-5:],flush=True)
        falls=[int(s.split(']')[0][1:])for s in sig if 'Ball Off' in s]
        assert falls==[stop] and any('Level_Finish' in s for s in sig)
        (out/(name+'_retry.json')).write_text(json.dumps({'sha256':hashlib.sha256(release.read_bytes()).hexdigest(),'signals':sig,'fall':stop,'steer_from':stop+124},indent=2))
for q in sys.argv[1:]:test(q)
