"""Capture the moving parts in a controlled run through the actual game harness."""
from trial import out, nmo, project, release, game, route
from ballance.verify.play import base_for
from ballance.runtime import BALLS, FRAME_MS
import re,csv,itertools,tempfile,shutil,subprocess,json
from pathlib import Path
def sample():
    names=[]
    for e in route['scripts']:
        names.append(e['target'])
        if e['kind']=='gong':
            from puzzles import PUZZLES
            key=e['id']
            names.extend([key+'_Link',key+'_Fire',key+'_Beacons',key+'_Scene'+str(PUZZLES[key].goal),
                          key+'_Scene'+str(PUZZLES[key].initial)])
    names.append('Prism_Pearl')
    names+=['Elev_'+e['id']+'_Platform' for e in route['elevators']]
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        shutil.copyfile(release,folder/'Level_01.NMO')
        cmd=[nmo.executable,'behavior','run','--control','--physics','ivp','--delta',FRAME_MS,
             '--seed','1','--write',str(folder),'--path',str(game),'--observe',','.join(names),
             '--steer-object',BALLS,
             str(base_for(project,nmo,1))]
        lines=['step 360 0']
        with (project/'steer.csv').open() as stream:
            keys={int(r['frame']):sum(int(r[c])<<i for i,c in enumerate(['up','down','left','right']))
                  for r in csv.DictReader(stream)}
        frames=range(360,max(keys)+3)
        cuts={int(t)+1 for t in re.findall(r'\[(\d+)\].*sends "Checkpoint reached" to All_Gameplay',(project/'run.log').read_text(errors='ignore'))}
        for (mask,_),group in itertools.groupby(frames,lambda i:(keys.get(i,0),i in cuts)):
            count=len(list(group))
            while count:
                n=min(8,count)
                lines.append(f'step {n} {mask}')
                count-=n
        lines.append('quit')
        proc=subprocess.run(cmd,input='\n'.join(lines)+'\n',text=True,capture_output=True,cwd=game,timeout=210,errors='replace')
        proc.check_returncode()
        replies=[json.loads(s) for s in proc.stdout.splitlines() if s.startswith('{')]
        print(replies[-1]['gameplay'])
        print(len(replies[-1]['entities']))
        assert replies[-1]['gameplay']['finished']
        print(len(replies)-1, 'controlled samples')
        (out/'poses.json').write_text(json.dumps(replies[1:]))

if __name__=='__main__':
    sample()
