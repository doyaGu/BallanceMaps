"""Write an offline interactive map using the toolkit's WebGL renderer."""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path

import ballance
from ballance.core.nmo import Nmo
from ballance.extract.scene import load
from ballance.view.web3d import TextureFolder, web_scene
from dragon import PALETTE

root = Path(__file__).parent
pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
file = out/'Dragonheart.nmo'
sha = hashlib.sha256(file.read_bytes()).hexdigest()
import re
from puzzles import PUZZLES
objects=load(file,Nmo(os.environ['NMO']),hidden=True)
games=list(PUZZLES)
screens=[]
poses=json.loads((out/'poses.json').read_text())
names=[o['name'] for o in poses[0]['entities'] if '_Scene' not in o['name'] and not o['name'].endswith('_Fire')]
pivots=[None]*len(names)
rewards=[]
for obj in objects:
    if '_Scene' in obj.name or obj.name.endswith('_Fire'):
        game,code=obj.name.split('_')
        obj.groups.insert(0,'Sector_'+str(300+len(screens)))
        screens.append([games.index(game),int(code[5:]) if code.startswith('Scene') else -1])
        obj.visible=True
    elif obj.name in names:
        k=names.index(obj.name)
        obj.groups.insert(0,'Sector_'+str(100+k))
        pivots[k]=list(obj.at)
    elif obj.name.startswith('P_Extra_'):
        obj.groups.insert(0,'Sector_'+str(200+len(rewards)))
        rewards.append(obj.at)
assert all(pivots)
scene=web_scene(objects,TextureFolder(None))
scene.meta['bounds']=[[-185,-85,-65],[579,98,853]]
paint = dict(PALETTE,Floor_Wood='ad613a', Floor_Side='9a7455',Floor_Stopper_Wood='814931',
             Floor_Top_Profile='e5c699',Floor_Top_ProfileFlat='ebcfaa', Floor_Top_Flat='edd7b7',
             TowerRoof='227982',Laterne_Glas='ffe4a3',Colums_beige='b5a792',
             Colums_blue='5d94b0',Columns_beige_fade='8f8c82',Rail='bedee7',
             Floor_Trafo_Paper='eef8ff',Floor_Trafo_Stone='596079',Floor_Trafo_Wood='bd7946',
             Stick_Red='df5b40',Stick_Green='279595',Stick_Stripes='ffe0c4')
for batch in scene.meta['batches']:
    if batch['material'] in paint:
        rgb=[x/255 for x in bytes.fromhex(paint[batch['material']])]
        batch.update(diffuse=[round(.88*x,3) for x in rgb]+[1.0],
                     emissive=[round(.3*x,3) for x in rgb],environment=False)
import math
for b in scene.meta['batches']:
    k=b['sector']
    if k>=100:
        if k>=300:b['screen']=screens[k-300]
        elif k>=200:b['pickup']=k-200
        else:b['motion']=k-100
        b['sector']=0
play=json.loads((out/'main.json').read_text())
assert sha==play['map_sha256'] and play['finished']
events=(out/'main_signals.log').read_text()
boards=[]
route=json.loads((root/'route.json').read_text())
for key,g in PUZZLES.items():
    timeline=[[int(f),int(v)] for f,v in re.findall(r'\[(\d+)\].*sends "Gong_'+key+r'_State(\d+)"',events)]
    assert timeline[-1][1]==g.goal
    panels=[o for o in route['props'] if o['name']==key+'_Inlay'][0]
    motions=next(e['motions'] for e in route['scripts'] if e['id']==key)
    boards.append(dict(key=key,edges=g.edges,initial=g.initial,goal=g.goal,events=timeline,
        pos=panels['position'],yaw=panels['turn']+90,
        motions={key+k:v for k,v in motions.items()}))
frames=[]
for row in poses:
    if not row.get('ball'):continue
    state=[row['frame'],row['ball']['name'][5:],*[round(v,3) for v in row['ball']['position']]]
    by={e['name']:e['matrix'] for e in row['entities']}
    for name in names:
        m=by[name]
        state.extend([round(v,3) for v in m[12:15]])
    frames.append(state)
hits=[min(frames,key=lambda row:math.dist(pos,row[2:5]))[0] for pos in rewards]
ends=[360]
for section in play['sectors']:
    ends.append(ends[-1]+section['frames'])
data={'base':pivots,'rows':frames,'hits':hits,'ends':ends,'boards':boards,'tags':names}
from trips import trips
data['trips']=trips(out,sha,boards)
pkg=Path(ballance.__file__).parent
js=(pkg/'view3d.js').read_text()
js=js.replace('o = vec4(mix(background, colour, fade), alpha);',
              'o = vec4(mix(background, colour, fade * smoothstep(-176.,-82.,world.y)), alpha);')
js=js.replace('[0.106, 0.133, 0.188]','[0.045, 0.072, 0.149]')
js=js.replace('uniform mat4 m;', 'uniform mat4 m; uniform vec3 center, destination; uniform vec2 yaw;',1)
js=js.replace('gl_Position = m * vec4(p, 1.); normal = n; tc = uv; world = p;', '''
  mat3 turn=mat3(yaw.x,0.,yaw.y,0.,1.,0.,-yaw.y,0.,yaw.x);
  world=turn*(p-center)+destination;
  gl_Position=m*vec4(world,1.); normal=turn*n; tc=uv;
''')
js=js.replace("['m', 'tex',", "['m', 'center', 'destination', 'yaw', 'tex',")
js=js.replace('if (b.blend !== blend) continue;', '''
            if (b.blend !== blend || b.collected) continue;
            const pose=b.pose;
            if(pose) {
              gl.uniform3fv(this.u.center,b.pivot);
              gl.uniform3f(this.u.destination,pose[2],pose[3],pose[4]);
              gl.uniform2f(this.u.yaw,pose[0],pose[1]);
            } else {
              gl.uniform3f(this.u.center,0,0,0);
              gl.uniform3f(this.u.destination,0,0,0);
              gl.uniform2f(this.u.yaw,1,0);
            }''')
lic=(pkg.parent/'LICENSE').read_text() if (pkg.parent/'LICENSE').exists() else ''
html=(root/'atlas.html').read_text()
for token,v in [('VIEWER','/* '+lic+' */\n'+js), ('DATA', json.dumps(data, separators=(',',':'))),
                ('NAMES',json.loads((root/'route.json').read_text())['sector_names']),
                ('META',json.dumps(scene.meta)),
                ('MESH',base64.b64encode(gzip.compress(scene.data)).decode()),
                ('STILL',base64.b64encode((out/'Dragonheart.png').read_bytes()).decode())]:
    html=html.replace('@@'+token+'@@',v if isinstance(v,str) else json.dumps(v,ensure_ascii=False))
(out/'Dragonheart.html').write_text(html,encoding='utf-8')
