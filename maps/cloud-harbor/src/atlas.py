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
from harbor import PALETTE

root = Path(__file__).parent
pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
file = out/'Cloud_Harbor.nmo'
sha = hashlib.sha256(file.read_bytes()).hexdigest()
scene=web_scene(load(file, Nmo(os.environ['NMO'])),TextureFolder(None))
scene.meta['bounds']=[[-103,-76,-50],[395,77,246]]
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
data={}
for tag in ['main','outer','collector']:
    r=json.loads((out/(tag+'.json')).read_text())
    assert r['map_sha256']==sha and r['finished'] and not r['falls']
    data[tag]={'time':r['time'],'splits':[s['time'] for s in r['sectors']], **r['path']}

pkg=Path(ballance.__file__).parent
js=(pkg/'view3d.js').read_text()
js=js.replace('o = vec4(mix(background, colour, fade), alpha);',
              'o = vec4(mix(background, colour, fade * smoothstep(-152.,-54.,world.y)), alpha);')
lic=(pkg.parent/'LICENSE').read_text() if (pkg.parent/'LICENSE').exists() else ''
html=(root/'atlas.html').read_text()
for token,v in [('VIEWER','/* '+lic+' */\n'+js), ('DATA', json.dumps(data, separators=(',',':'))),
                ('NAMES',json.loads((root/'route.json').read_text())['sector_names']),
                ('META',json.dumps(scene.meta)),
                ('MESH',base64.b64encode(gzip.compress(scene.data)).decode()),
                ('STILL',base64.b64encode((out/'Cloud_Harbor.png').read_bytes()).decode())]:
    html=html.replace('@@'+token+'@@',v if isinstance(v,str) else json.dumps(v,ensure_ascii=False))
(out/'Cloud_Harbor.html').write_text(html, encoding='utf-8')
