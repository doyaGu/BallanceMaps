from cases import probes
from trial import simulate, out, release, Layout, course
from itertools import groupby
from pathlib import Path
import csv,json,sys,hashlib

def replay_keys(name,upto):
    with (out/name/'steer.csv').open() as stream:
        rows=[r for r in csv.DictReader(stream) if int(r['frame'])<=upto]
    keys=[]
    for key in ('up','down','left','right'):
        for held,sequence in groupby(rows,lambda r:r[key]=='1'):
            if held:
                segment=list(sequence)
                keys.append(f"{key.title()}@{segment[0]['frame']}-{segment[-1]['frame']}")
    return keys

def recover(name,frames=71000):
    evidence=json.loads((out/name/'result.json').read_text())
    assert evidence['map_sha256']==hashlib.sha256(release.read_bytes()).hexdigest()
    fall=evidence['falls'][0]
    keys=replay_keys(name,fall)
    plan=probes()[dict(latched='finish',high='bridge',berth='after')[name]] if name in ('latched','high','berth') else Layout(course()).points
    return simulate(plan,name+'_retry',frames,keys=keys,handoff=fall+125)
if __name__=='__main__':
    for case in sys.argv[1:]:
        recover(case,71000)


def retry_with_paper():
    """Return via the fan without solving the socket. Push with the lighter ball."""
    layout = Layout(course())
    # A stop at the far edge of the catch tray disambiguates the upper road
    # at the same x,z. Otherwise libnmo steering snaps to the later road.
    x,z = layout.slot
    with (out/'miss/steer.csv').open() as stream:
        catch = next(r for r in csv.DictReader(stream) if int(r['frame'])==2840)
    assert float(catch['y']) < -12 and catch['object_name']=='Ball_Paper'
    landing = float(catch['x'])
    way = [[landing,float(catch['z']),-23,12],[landing,11,-23,12],[round(x,2),11,-23,24]]
    return simulate(way+layout.points[layout.retry_at+4:],'paper_retry',71000,
                    keys=replay_keys('miss',2840),handoff=2841)
