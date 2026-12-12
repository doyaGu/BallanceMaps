"""Deliberately miss a docking, respawn, then use the already latched bridge."""
from trial import nmo,release,out,base_for,project,FRAME_MS,BALLS,game,steer_text
import tempfile,shutil,subprocess,json
from pathlib import Path

def test():
    points=json.loads((project/'route_points.json').read_text())
    # Leave via the side of the deck after docking, and head straight on retry.
    respawn=[points[0],points[1],points[2],points[3]]+points[7:20]
    commands=['step 360 0','steer 1050 0 '+steer_text(points[:13]+[[60,19]]),
              'step 420 0','steer 920 0 '+steer_text(respawn),
              'steer 850 0 120,0;132.49,0,6;132.49,-15','step 420 0',
              'steer 1400 0 '+steer_text(points[19:51]),'quit']
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        shutil.copyfile(release,folder/'Level_01.NMO')
        cmd=[nmo.executable,'behavior','run','--control','--physics','ivp','--delta',FRAME_MS,
             '--seed','1','--write',str(folder),'--path',str(game),'--observe',
             'Dawn_Deck,Dawn_Orbit,Elev_Sol_Platform','--steer-object',BALLS,
             str(base_for(project,nmo,1))]
        proc=subprocess.run(cmd,input='\n'.join(commands)+'\n',text=True,capture_output=True,
                            cwd=game,timeout=120,errors='replace',check=True)
    rows=[json.loads(s) for s in proc.stdout.splitlines() if s.startswith('{')]
    for r in rows:
        print(r['frame'],r['gameplay']['deaths'],r['gameplay']['checkpoints'],
              [round(v,2) for v in r.get('ball',{}).get('position',[])],
              [(e['name'],round(e['matrix'][13],2)) for e in r['entities'] if e['name']!='Dawn_Orbit'])
    (out/'retry.json').write_text(json.dumps(rows))
if __name__=='__main__':
    test()
