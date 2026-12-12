"""Keep collision solids intact while giving stacked roads separate shadow UV channels."""
import json
from collections import defaultdict
from math import floor
from ballance.core import project as records
from finish_check import inlay_names,mark_height
from ballance.core.obj import Mesh, read_obj, drop_derivable_normals

# These have script-driven collision. Other scripted solids include gates, pins
# and rolling weights which must not pick up the player's shadow.
DECKS=set("""
Lintel Drawbar BalanceBeam SidingLeaf CastA CastB CastC EmptyLift LoadLift
FreightLeaf BreezeLeaf LoanSpan ReedSpan PropWalk ReturnWalk CogDeck0 CogDeck1
CogDeck2 AscentKey Cloud1Spur Cloud2Spur Cloud3Leaf0 Cloud3Leaf1 Cloud3Leaf2
KeyWalk MillRamp MillLink MillYard MillDoor
""".split())
# The scale channel is made entirely of guard walls.
def receives(name,collision):
    return (collision=='floor' and name!='WeighChannel') or name in DECKS

# The original starting road crosses over the return from the last court.
# Its deep skirt alone would admit a ball on the lower road into the AABB.
SPLIT=set("""
A01_Floor_02 FlapCradle WorksFloor PostRoad WharfWalk ServiceGalleries
VaultFloor SkyFloor HomeFloor CourtFloor MillDeck
""".split())
BLOCK=('shadow_vertical_overlap','shadow_aabb_bleed','shared_shadow_mesh')

def surface(name,t):
    (x,y,z),(a,b,c),(d,e,f)=t.points
    if (a-x)*(f-z)>=(c-z)*(d-x):return False
    if t.material.startswith(('Floor_Top','Floor_Trafo')):return True
    if t.material!='Floor_Wood':return False
    # Wooden end stops on the two flap lanes and at the dock. The only
    # wooden running surface of WorksFloor is the long cable-car incline.
    return name not in ('FlapCradle','WharfWalk') and (name!='WorksFloor' or max(y,b,e)>min(y,b,e))

def band(y):
    # Group by the lowest vertex, never cut or re-triangulate the road.
    # The tight double switchback in the sky passes within 5.4 units.
    return floor(y) if 200<=y<224 else 8*floor(y/8)

# These groups have markings on multiple elevations, or include support hardware.
MARKS=set("""
Graduations WestInlay CompassRuns MillFrame IndexRings ShuttleMarks SpindleInlay
VaultInlay RimMarks SkyDials HomeMarks CourtInlay MillMarks IndexCuts CloudCuts CrownCuts
""".split())

def configure(route):
    props=route['props']
    marks=inlay_names(props)|MARKS|{'JunctionNeedleWest','JunctionNeedleNorth','JunctionNeedleSouth'}
    for p in props:
        p['shadow']=p['visible'] and (receives(p['name'],p['collision']) or p['name'] in marks)

def partition(project):
    path=project/'manifest.json'
    doc=json.loads(path.read_text())
    objects=doc['scenes'][0]['objects']
    source={o['name']:o for o in objects if o['name'] in SPLIT|MARKS}
    assert set(source)==SPLIT|MARKS
    for name,o in source.items():
        meshes=defaultdict(Mesh)
        dy=o['transform']['position'][1]
        for t in read_obj(project/o['mesh']['obj']):
            low=min(p[1] for p in t.points)
            receive=mark_height(name,low) if name in MARKS else surface(name,t)
            key=band(dy+low) if receive else None
            corners=zip(t.points,t.uvs,t.normals) if t.normals else zip(t.points,t.uvs)
            meshes[key].triangle(t.material,(0,0,0),*corners)
        assert any(key is not None for key in meshes),name
        if name in SPLIT:
            o['visible']=False
            o['groups'].remove('Shadow')
        else:
            assert o['groups']==['Shadow'],name
        for i,(key,mesh) in enumerate(meshes.items()):
            part=f'{name}_View{i:02d}'
            file=part+'.obj'
            mesh.write(project/file)
            drop_derivable_normals(project/file)
            groups=[] if key is None else ['Shadow']
            if name in MARKS and i==0:
                o.update(mesh={'obj':file},groups=groups)
            else:
                objects.append({'name':part,'mesh':{'obj':file},'transform':o['transform'],
                                'groups':groups,'class':'CK3dObject'})
    path.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
    # The toolkit records its hashes before the final visual partition.
    build=json.loads((project/records.BUILD_RECORD).read_text())
    route=json.loads((project/records.ROUTE_SNAPSHOT).read_text())
    records.record(project,route,build['warnings'],build['native_assets'])

def audit(project,level,nmo):
    """Verify the packed mesh and group data, not just the input shadow flags."""
    from ballance.extract.scene import load
    from ballance.extract.check import check
    from collections import Counter
    route=json.loads((project.parent/'inputs/route.json').read_text())
    props=route['props']
    scene={o.name:o for o in load(level,nmo,hidden=True)}
    scripted={name for s in route['scripts'] for name in s.get('decks',[])}
    assert DECKS<=scripted,DECKS-scripted
    floors={p['name'] for p in props if p['collision']=='floor' and p['name']!='WeighChannel'}
    marks={p['name'] for p in props if p['shadow']}-floors-DECKS
    assert inlay_names(props)|MARKS<=marks
    def receiver(o):
        return o.visible and 'Shadow' in o.groups
    for name in (floors|DECKS|marks)-(SPLIT|MARKS):
        assert receiver(scene[name]),name
    for name in DECKS:
        assert 'Phys_Floors' not in scene[name].groups,name
    def face(t):
        return t.material,tuple(map(tuple,t.points)),tuple(map(tuple,t.uvs))
    checked=0
    for name in sorted(SPLIT|MARKS):
        original=scene[name]
        pieces=[o for n,o in scene.items() if n.startswith(name+'_View')]
        if name in MARKS:
            pieces.append(original)
        else:
            assert not original.visible and 'Phys_Floors' in original.groups,name
            # No triangle or UV may be lost, moved or drawn twice. Test even
            # the non-shadowed edges, stops and undersides of each solid.
            actual=Counter(face(t) for p in pieces for t in p.triangles)
            assert actual==Counter(map(face,original.triangles)),name
            checked+=original.triangle_count
        assert all(p.visible and 'Phys_Floors' not in p.groups for p in pieces),name
        assert any(receiver(p) for p in pieces),name
        for p in pieces:
            for t in p.triangles:
                if name in MARKS:
                    # Undo the float32 residue at the exact -0.7 plinth boundary.
                    local_y=round(min(q[1] for q in t.points)-p.at[1],5)
                    active=mark_height(name,local_y)
                else:
                    active=surface(name,t)
                assert receiver(p)==active,(name,p.name,t.material)
    failures=[i['message'] for i in check(level,nmo).items if i['code'] in BLOCK]
    assert not failures,failures
    return dict(custom_floors=len(floors),moving_decks=len(DECKS),markings=len(marks),
                receivers=sum(map(receiver,scene.values())),partitioned_roads=len(SPLIT),
                triangles_matched=checked,shadow_warnings=failures)
