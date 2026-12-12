"""Check the decorative meshes against the built level, including the bevels at exits."""
from collections import Counter, defaultdict
from math import floor
from pathlib import Path
import json

def triangles(p):
    verts=[]
    for line in p.read_text().splitlines():
        if line.startswith('v '):
            verts.append(tuple(map(float,line.split()[1:])))
        elif line.startswith('usemtl '):
            material=line.split()[1]
        elif line.startswith('f '):
            yield material,tuple(verts[int(q.split('/')[0])-1] for q in line.split()[1:])

def contains(t,x,z):
    edges=[(b[0]-a[0])*(z-a[2])-(b[2]-a[2])*(x-a[0]) for a,b in zip(t,t[1:]+t[:1])]
    return min(edges)>=-1e-5 or max(edges)<=1e-5

def flat_faces(project):
    index=defaultdict(list)
    for mesh in [*project.glob('sector*.obj'),*project.glob('Prop_MillDeck.obj'),*project.glob('Prop_EngineFloor.obj'),*project.glob('Prop_RimFloor.obj'),*project.glob('Prop_SkyFloor.obj'),*project.glob('Prop_HomeFloor.obj'),*project.glob('Prop_CourtFloor.obj'), project/'Prop_WorksFloor.obj',project/'Prop_PostRoad.obj',project/'Prop_WharfWalk.obj',project/'Prop_ServiceGalleries.obj',project/'Prop_VaultFloor.obj']:
        for material,t in triangles(mesh):
            if material!='Floor_Top_Boderless' and not (
                    mesh.name in ('Prop_ServiceGalleries.obj','Prop_SkyFloor.obj','Prop_MillDeck.obj') and material=='Floor_Wood'): continue
            xs,ys,zs=zip(*t)
            if max(ys)-min(ys)>.0001: continue
            for i in range(floor((min(xs)-.001)/5),floor((max(xs)+.001)/5)+1):
                for j in range(floor((min(zs)-.001)/5),floor((max(zs)+.001)/5)+1):
                    index[i,j].append((ys[0],t))
    return index

def mark_height(name,y):
    # These meshes also hold wall hardware, supports and bridge shoes.
    if name in ('WestInlay','Graduations'):return y<=.18
    if name=='CompassRuns':return min(abs(y-h) for h in (-.7,29.3))<=.18
    if name=='MillFrame':return any(0<y-h<.18 for h in (-.7,15.3))
    return True

def inlay_names(objects):
    inlays={'IndexRings','WestInlay','Graduations','CompassRuns','BrassEye','SidingCrank',
            'NearSocket','FarSocket','MiddleSocket','ReceiverSocket','Backstop','Trip',
            'DieA','DieB','DieC','OuterDie','FarWitness','HaulLever','CapstanEye','MillFrame','PilotA','PilotB','PilotC','Cleat','CapstanBrake','SpindleInlay','KeyPlate','VaultInlay','LoanCrank'}
    if any(obj['name']=='ShuttleMarks' for obj in objects):inlays.add('ShuttleMarks')
    if any(obj['name']=='MillDeck' for obj in objects):
        inlays.update(['MillMarks','MillDatum','IndexCuts'])
        inlays.update('Mill'+k+str(i) for i in range(6) for k in ('Old','Copy'))
    if any(obj['name']=='CourtFloor' for obj in objects):
        inlays.update(['CourtInlay','HomeMarks','DrawEye','Seat0','Seat1','Seat2'])
    if any(obj['name']=='SkyFloor' for obj in objects):
        inlays.add('SkyDials')
        inlays.update(obj['name'] for obj in objects if obj['name'].startswith('Cloud')
                      and any(key in obj['name'] for key in ('Cup','Key','Return')))
    if any(obj['name']=='EngineFloor' for obj in objects):
        inlays.update(['EngineMarks','RimMarks','Clutch','PawlSeat0','PawlSeat1'])
        inlays.update('Dial'+i+k for i in 'AB' for k in ('Right','Left'))
        inlays.update('Tick'+str(i)+str(j) for i in range(3) for j in range(4))
    if any(obj['name']=='Pacer' for obj in objects):inlays.update(['RaceLine','RaceCup'])
    if any(obj['name']=='ReedCrank' for obj in objects):
        inlays.update(['ReedCrank','VaultWindEye'])
    return inlays

def inspect(project):
    data=json.loads((project/'manifest.json').read_text())
    objects=data['scenes'][0]['objects']
    flat=flat_faces(project)
    inlays=inlay_names(objects)
    issues=[]
    inspected={}
    for o in objects:
        file=o.get('mesh',{}).get('obj','')
        name=o['name']
        if file==name+'_View00.obj':
            files=[i['mesh']['obj'] for i in objects if i['name']==name or i['name'].startswith(name+'_View')]
        elif file.startswith('Prop_'):files=[file]
        else:continue
        dx,dy,dz=o['transform']['position']
        if name=='DrawEye':dy+=22  # Raised to the old scale only in sector eight.
        faces=Counter()
        edges=Counter()
        marks=set()
        # Only horizontal, upward-facing inlays. A bevel can bury a line even
        # when the whole mesh passes the stock level's bounding-box checks.
        for mat,t in (face for part in files for face in triangles(project/part)):
            faces[tuple(sorted(t))]+=1
            edges.update(tuple(sorted(e)) for e in zip(t,t[1:]+t[:1]))
            if name not in inlays:continue
            xs,ys,zs=zip(*t)
            if max(ys)-min(ys)>.0001:continue
            if (xs[1]-xs[0])*(zs[2]-zs[0])-(zs[1]-zs[0])*(xs[2]-xs[0])>=0:continue
            if not mark_height(name,ys[0]):continue
            marks.update((x+dx,y+dy,z+dz) for x,y,z in t)
        if name in inlays:
            misses=[(x,z) for x,y,z in marks if not any(.005<y-h<.18 and contains(t,x,z)
                      for h,t in flat[floor(x/5),floor(z/5)])]
            inspected[name]=len(marks)
            if misses:issues.append(f'{name} has {len(misses)} inlay points off the flat floor')
        duplicates=sum(v-1 for v in faces.values())
        if duplicates:issues.append(f'{name} has {duplicates} duplicate faces')
        if any(v==1 for v in edges.values()):issues.append(f'{name} has open edges')
    assert set(inspected)==inlays and min(inspected.values())>0,inspected
    if issues:raise AssertionError('\n'.join(issues))
    return dict(inlay_vertices=sum(inspected.values()),inlay_meshes=len(inspected),duplicate_faces=0,open_edges=0)


def check_flap(run):
    """The player should find a loaded leaf, then see the stone land in the side lane."""
    import csv
    from math import atan2, degrees
    # Packing may swap the numeric suffixes of the two loose stones.
    # Use the lane at approach to identify the body, then follow the same ID.
    stones=defaultdict(dict)
    angles={}
    with (run/'motion.csv').open() as stream:
        for line in stream:
            if '"P_Ball_Stone_MF' not in line and '"P_Modul_19_Flaps"' not in line: continue
            fields=line.split(',')
            frame=int(fields[0])
            if '19_Flaps' in fields[2]:
                angles[frame]=degrees(atan2(float(fields[4]),float(fields[3])))
            else:
                stones[fields[1]][frame]=list(map(float,fields[15:18]))
    with (run/'steer.csv').open() as stream:
        contact=next(int(r['frame']) for r in csv.DictReader(stream)
                     if -135<float(r['x'])<-130 and abs(float(r['z'])+110)<2.6)
    matches=[samples for samples in stones.values()
             if contact in samples and abs(samples[contact][2]+125)<1]
    assert len(matches)==1, f'expected one loose stone in flap lane at {contact}'
    stone=matches[0]
    x,y,z=stone[contact]
    assert -138.6<x<-131 and y>7.5 and abs(z+125)<1 and abs(angles[contact])<4,(x,y,z,angles[contact])
    raised=next(f for f in angles if f>contact and angles[f]>80)
    arrival=next(f for f in stone if f>contact and stone[f][0]<-142)
    assert arrival-contact<300
    x,y,z=stone[max(stone)]
    assert max(stone)>raised+400 and x<-142 and y>6 and abs(z+125)<1,(x,y,z)
    return dict(approach=contact,raised=raised,caught=arrival,rest=[round(v,3) for v in (x,y,z)])


if __name__=='__main__':
    print(inspect(Path(__file__).resolve().parents[1]/'build'/'Works'/'project'))
