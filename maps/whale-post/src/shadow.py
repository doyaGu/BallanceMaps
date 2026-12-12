from pathlib import Path
import json
def split(folder):
    # Separate receiving planes without changing any face, UV, normal or transform.
    name='Floor_Modul_34'
    src=folder/(name+'.obj')
    doc=folder/'manifest.json'
    if not src.exists():return
    m=json.loads(doc.read_text())
    objs=m['scenes'][0]['objects']
    origin=next(o for o in objs if o.get('mesh',{}).get('obj')==src.name)
    from ballance.core.obj import read_obj,Mesh
    from ballance.route.shadow_split import split_shadow_mesh
    layers=[Mesh()for _ in range(4)]
    for t in read_obj(src):
        y=[p[1] for p in t.points]
        index=0 if min(y)>-.85 else 1 if min(y)>-2.6 else 2 if max(y)<-4.65 else 3
        layers[index].triangle(t.material,t.normals[0],*zip(t.points,t.uvs,t.normals))
    for i,layer in enumerate(layers):
        path=folder/(name+'Part'+str(i)+'.obj')
        layer.write(path)
        if i==0:origin['mesh']['obj']=path.name
        else:objs.append(dict(origin,name=origin['name']+'Band'+str(i),mesh={'obj':path.name}))
    doc.write_text(json.dumps(m,indent=2)+'\n')


def receive(folder):
    """Keep TRI faces intact and isolate the upper turns from the road below."""
    from ballance.core import project as records
    from ballance.core.obj import Mesh, read_obj
    from collections import defaultdict
    from math import floor
    from ballance.core.shadow import index_upward_triangles, tris_bleed_upward, xz_tri_intersection

    path = folder / 'manifest.json'
    manifest = json.loads(path.read_text())
    objects = manifest['scenes'][0]['objects']
    for asset in ('Floor_FanTower.obj', 'Modul11.obj'):
        original = next(o for o in objects if o.get('mesh', {}).get('obj') == asset)
        groups = [g for g in original['groups'] if g != 'Shadow']
        bands = defaultdict(Mesh)
        faces = read_obj(folder / asset)
        # The tower rims and the folded timber have opposing lips less than
        # one ball diameter apart in projection. Keep the lower running lane
        # and leave only the conflicting upper lip out of the receiver group.
        tops = [tri for tri, _ in index_upward_triangles([t.points for t in faces])[0]]
        def height(tri):
            return floor(min(p[1] for p in tri) / 1.25)
        lips = set()
        for upper in tops:
            for lower in tops:
                if height(lower) >= height(upper):
                    continue
                overlap = xz_tri_intersection(upper, lower)
                if overlap and tris_bleed_upward(overlap, upper, lower, height(upper) * 1.25):
                    lips.add(tuple(upper))
                    break
        for face in faces:
            # Sort by the lowest corner so the receiving plane stays above
            # lower floors. Vertical fascias and undersides keep collision.
            up = (face.material.startswith('Floor_Top') if asset == 'Floor_FanTower.obj'
                  else sum(n[1] for n in face.normals) > .15)
            layer = height(face.points) if up and tuple(face.points) not in lips else None
            bands[layer].triangle(face.material, (0,0,0), *zip(face.points, face.uvs, face.normals))
        assert sum(m.face_count for m in bands.values()) == len(faces)
        name = original['name']
        for i, key in enumerate(sorted(k for k in bands if k is not None) + [None]):
            part = original if not i else dict(original, name=name + '_Part' + str(i))
            file = part['name'] + '.obj'
            bands[key].write(folder / file)
            part.update(mesh={'obj': file}, groups=groups + ([] if key is None else ['Shadow']))
            if i:
                objects.append(part)
    path.write_text(json.dumps(manifest, indent=2) + '\n')
    meta = json.loads((folder / records.BUILD_RECORD).read_text())
    route = json.loads((folder / records.ROUTE_SNAPSHOT).read_text())
    records.record(folder, route, meta['warnings'], meta['native_assets'])
