"""Verify repeated passages against the live player, indexed by the active sector.
The game may reuse one body in multiple sectors, returning it to a new origin.
"""
from build import out,project,route
import re,json,csv,hashlib,math
from collections import defaultdict
import numpy as np

def read():
    runs=[json.loads((out/(k+'.json')).read_text()) for k in ('main','cargo','staywood','speed')]
    sha=hashlib.sha256((out/'Windlass.nmo').read_bytes()).hexdigest()
    for d in runs:assert d['map_sha256']==sha and d['finished'] and not d['falls'] and not d['departure_falls']
    assert not runs[0]['missed']
    idle=json.loads((out/'idle.json').read_text())
    assert idle['map_sha256']==sha and idle['falls'] and idle['falls'][0]['sector']==4
    assert abs(idle['path']['points'][-1][0]-97.495)<8
    stats=json.loads((out/'verification.json').read_text())['checks']
    assert stats['play']['status']=='passed' and stats['gameplay']['status']=='passed'
    with (project/'steer.csv').open() as f:
        track=[[int(r['frame']),r['object_name'],*[float(r[k]) for k in 'xyz']]for r in csv.DictReader(f)]
    sig=(out/'main_signals.log').read_text()
    sections=[360]+[int(t)+1 for t in re.findall(r'\[(\d+)\].*sends "Checkpoint reached" to All_Gameplay',sig)]+[track[-1][0]]
    assert len(sections)==9
    checks=[]
    for num,position,ks in [(1,[75,2,-39],['Wood','Paper']),
                            (3,[98,46,237.34],['Wood','Stone']),
                            (7,[336,-34,301.25],['Wood','Paper'])]:
        hit=[]
        for t,k,x,y,z in track:
            if sections[num-1]<=t<sections[num] and math.dist([x,y,z],position)<5:
                if not hit or hit[-1][1]!=k[5:]:hit.append([t,k[5:]])
        assert [k for t,k in hit]==ks,(num,hit)
        checks.append(dict(sector=num,position=position,visits=hit))
    phys=defaultdict(list)
    with (project/'physics.csv').open() as f:
        rows=csv.reader(f);next(rows)
        for row in rows:
            t=int(row[0]);name=row[2]
            if t<360 or t>sections[-1]:continue
            if name not in ('Ball_Wood','Ball_Stone','Ball_Paper') and not name.startswith(('P_Modul_','P_Ball_','Modul17_')):continue
            mat=[float(v) for v in row[3:]]
            phys[name].append([t,*mat])
    def body(name,num):
        return np.array([m for m in phys[name] if sections[num-1]<=m[0]<sections[num]])
    def delta(name,num):
        ms=body(name,num)
        return np.linalg.norm(ms[:,13:16]-ms[0,13:16],axis=1).max()
    def angle(name,num):
        ms=body(name,num)
        axes=ms[:,1:].reshape(-1,4,4)[:,:3,:3]
        return math.degrees(math.acos(max(-1,min(1,((axes*axes[0]).sum(axis=(1,2)).min()-1)/2))))
    swing=angle('P_Modul_25_Bridge',1)
    carrier=delta('P_Ball_Stone_MF',4)
    plates=stats['mechanism_motion']['observed_states']
    print(checks,round(swing,1),carrier,plates)
    assert swing>65 and carrier>25 and any(s.get('state')=='split' for s in plates)
    summary=dict(sha256=sha,visits=checks,first_bridge_degrees=swing,stone_travel=carrier,
        plates=plates,flap_degrees=angle('P_Modul_19_Flaps',7),
        swing_travel=delta('P_Modul_08_Schaukel',6),lift_travel=delta('P_Modul_03_Floor',5),
        seesaw_degrees=angle('P_Modul_30_Wippe',5),times=[r['time'] for r in runs],
        collected=[[r['reward_events']['Extrapoint_Hit'],len(r['life_frames'])]for r in runs],
        checkpoints=sections,failed_attempt=idle['falls'])
    (out/'proof.json').write_text(json.dumps(summary,indent=2))
    return track,sections,phys,summary

if __name__=='__main__':read()
