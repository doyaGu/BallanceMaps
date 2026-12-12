"""Check authored shared sites, packed group membership and active bodies independently."""
from collections import Counter
import csv,json,subprocess,tempfile,shutil
from pathlib import Path
from ballance.route.assets import Assets
from ballance.route.clashes import clashes
from ballance.runtime import FRAME_MS

SITES={'P_Modul_29','P_Modul_03'}

def sites(layout,project):
    warnings=clashes(layout,Assets.existing(project))
    assert not warnings,warnings
    for k in SITES:
        owners=[p for p in layout.parts if any(e[0]==k for e in p.modules)]
        assert len(owners)==1 and owners[0].what==k,k
        entries=[(sector,tuple(at),yaw) for kind,sector,at,yaw in owners[0].modules if kind==k]
        assert len(entries)==2 and {s for s,*_ in entries}=={2,3}
        assert entries[0][1:]==entries[1][1:]
        assert len([m for m in layout.modules if m[0]==k])==2

def active(level,project,nmo,game):
    from boot import normal_game
    items=json.loads((project/'manifest.json').read_text())['scenes'][0]['objects']
    for k in SITES:
        places=[obj for obj in items if k in obj.get('groups',[])]
        assert len(places)==2 and places[0]['transform']==places[1]['transform'],k
        assert sorted(g for obj in places for g in obj['groups'] if g.startswith('Sector_'))==['Sector_02','Sector_03']
    expected={'P_Modul_03_Gate','P_Modul_03_Floor'} | {'P_Modul_03_Wall%02d'%i for i in range(1,8)} | {'P_Modul_29_Platte%02d'%i for i in range(1,10)}
    result={}
    for start in (2,3):
        base=normal_game(start)
        with tempfile.TemporaryDirectory() as root:
            shutil.copyfile(level,Path(root)/'Level_01.NMO')
            log=Path(root)/'log.csv'
            cmd=[nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,'--seed','1',
                '--write',root,'--path',str(game),'-n','1150','--physics-log',str(log),str(base)]
            run=subprocess.run(cmd,cwd=game,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
            assert b'Cannot convert' not in run.stderr,(start,run.stderr[-300:])
            counts=Counter()
            with log.open() as stream:
                for row in csv.reader(stream):
                    if row[2] in expected:counts[(int(row[0]),row[2])]+=1
            for frame in range(750,1150):
                for name in expected:
                    assert counts[frame,name]==1,(start,frame,name,counts[frame,name])
            result[start]=dict(bodies=len(expected),frames=400,convex_failures=0)
    return result

def transition(layout,steps,out):
    """Record a live CP1 to CP2 change and check for simultaneous duplicates."""
    from trial import simulate
    from tempfile import TemporaryDirectory
    steps=steps[layout.sector_starts[1]['point']:]
    with TemporaryDirectory() as folder:
        d=simulate(steps,folder,15100,start=2,record=True)
        assert not d['falls']
        cp=[f for f,s in d['signals'] if s=='Checkpoint reached']
        assert len(cp)==2,cp
        sample={}
        with (Path(folder)/'motion.csv').open() as stream:
            for row in csv.reader(stream):
                if not row[2].startswith(('P_Modul_03_','P_Modul_29_')):continue
                f=int(row[0])
                if abs(f-cp[1])>300:continue
                point=sample.setdefault(f,{})
                assert row[2] not in point,(f,row[2],row[1],point[row[2]])
                point[row[2]]=row[1]
        before,after=sample[cp[1]-300],sample[cp[1]+300]
        assert len(before)==18 and set(before)==set(after)
        # IDs may be reused after deactivation. Check the per-frame
        # population and the single handover interval, independent of IDs.
        blank=[i for i in range(cp[1]-300,cp[1]+301) if not sample.get(i)]
        assert blank and blank==list(range(blank[0],blank[-1]+1))
        assert cp[1]<=blank[0]<=blank[-1]<cp[1]+30
        assert all(set(p)==set(before) for p in sample.values())
        counts=Counter(len(sample.get(i,())) for i in range(cp[1]-300,cp[1]+301))
        result=dict(checkpoint=cp[1],observations=dict(counts),map_sha256=d['map_sha256'],inactive_frames=blank,simultaneous_duplicates=0)
        (out/'transfer.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result)
