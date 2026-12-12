"""Package the real IVP trace with a local, time-scrubbable three-dimensional field guide."""
import base64,gzip,hashlib,json,os,math
from pathlib import Path
import ballance
import numpy as np
from models import populate
from trace import read,out,project
from ballance.view.web3d import TextureFolder,web_scene

def poses(actors,track,times,sim):
    xyz=np.array([v[2:] for v in track])
    import re
    frame_numbers=np.asarray([v[0] for v in track])
    pickups=[a for a in actors if 'reward' in a]
    with (project/'run.log').open('rb') as f:
        for line in f:
            if b'Extrapoint_Hit' not in line and b'Life_Up' not in line:continue
            msg=re.search(rb'\[(\d+)\].*sends "(Extrapoint_Hit|Life_Up)" to All_Sound',line)
            if not msg:continue
            t=int(msg[1])
            key='P_Extra_'+('Point' if msg[2].startswith(b'Extra') else 'Life')
            point=xyz[np.argmin(abs(frame_numbers-t))]
            a=min((a for a in pickups if a['reward']==key),key=lambda a:math.dist(a['p'],point))
            assert math.dist(point,a['p'])<8,(t,point,a)
            a['hit']=t
            pickups.remove(a)
    assert not pickups
    for a in actors:
        p=np.array(a['p'])
        if not ('body' in a or 'player' in a):continue
        name=a.get('body',a.get('player'))
        if 'player' in a:
            ms=np.array(sim[name])
            anchor=np.eye(3)
        else:
            anchor=np.array(a.pop('rest'))
            sector=a['sector']
            candidates=[]
            for part,rows in sim.items():
                if part!=name and not(name=='P_Modul_41' and part.startswith(name)):continue
                sample=np.array([r for r in rows if times[sector-1]<=r[0]<times[sector] and
                    (name!='P_Modul_25_Bridge' or abs(r[13]-p[0])<5)])
                if sample.size:
                    candidates.append((np.linalg.norm(sample[0,13:16]-p),sample))
            if not candidates or min(x for x,_ in candidates)>5:continue
            ms=min(candidates,key=lambda x:x[0])[1]
        # Each rendered rest mesh was placed in world space. Remove the
        # initial orientation before applying each recorded world transform.
        data=ms[:,1:].reshape(-1,4,4)
        basis=np.linalg.inv(anchor)@data[:,:3,:3]
        vals=np.hstack([ms[:,:1],basis.reshape(-1,9),data[:,3,:3]])
        keep=[vals[0]]
        for v in vals[1:]:
            delta=v[0]-keep[-1][0]
            if delta>=4 and (delta>=32 or abs(v[1:]-keep[-1][1:]).max()>.005):keep.append(v)
        if keep[-1][0]!=vals[-1,0]:keep.append(vals[-1])
        a['frames']=np.round(keep,5).tolist()
    print('animated',sum('frames' in a for a in actors))
    return actors

def paint(batches):
    # Supply an offline palette without bundling the game's texture files.
    colors = dict(Floor_Top_Profile='dfbd88', Floor_Top_ProfileFlat='e8c998',
                  Floor_Top_Flat='edd7b7', Floor_Top_Border='b48558',
                  Floor_Wood='b27842', Floor_Side='8b6448', Rail='b6cedd',
                  Floor_Stopper_Wood='784126', Colums_blue='6386a1',
                  Colums_beige='b5a792', Columns_beige_fade='8f8c82',
                  TowerRoof='267478', Laterne_Glas='ffe4a3', Stick_Stripes='eca249',
                  Floor_Trafo_Stone='626a7a', Floor_Trafo_Wood='b37548',
                  Floor_Trafo_Paper='ede7d7', Laterne_Metal='bf8e45')
    for batch in batches:
        color = colors.get(batch['material'])
        if color:
            rgb = [v / 255 for v in bytes.fromhex(color)]
            batch.update(diffuse=[round(.88*v,3) for v in rgb]+[1.0],
                         emissive=[round(.3*v,3) for v in rgb], environment=False)


def create():
    scene,actors=populate(True)
    track,times,sim,proof=read()
    poses(actors,track,times,sim)
    atlas=web_scene(scene,TextureFolder(None))
    paint(atlas.meta['batches'])
    for b in atlas.meta['batches']:
        if b['sector']>=100:
            b['actor']=b['sector']-100
            b['sector']=actors[b['actor']].get('sector',0)
    paths=[]
    for mode in ('main','cargo','staywood','speed'):
        r=json.load(open(out/(mode+'.json')))
        paths.append([[*p,n] for p,n in zip(r['path']['points'][::3],r['path']['sectors'][::3])])
    names=json.loads((project/'route.json').read_text())['sector_names']
    content=dict(meta=atlas.meta,actors=actors,ball=track[::2]+[track[-1]],paths=paths,
        sections=times,proof=proof,names=names)
    pkg=Path(ballance.__file__).parent
    lib=(pkg/'view3d.js').read_text()
    lib=lib.replace('uniform mat4 m;', 'uniform mat4 m; uniform mat3 spin; uniform vec3 pivot, destination;',1)
    lib=lib.replace('gl_Position = m * vec4(p, 1.); normal = n; tc = uv; world = p;', '''
        world=spin*(p-pivot)+destination;
        gl_Position=m*vec4(world,1.);normal=spin*n;tc=uv;''')
    lib=lib.replace("['m', 'tex',","['m', 'pivot', 'destination', 'spin', 'tex',")
    lib=lib.replace('[0.106, 0.133, 0.188]','[0.53,0.69,0.803]')
    lib=lib.replace('o = vec4(mix(background, colour, fade), alpha);',
        '''float visibility=smoothstep(-218.,-103.,world.y);
        vec3 litFog=mix(background,colour,fade);
        if(cut>.25)o=vec4(litFog*visibility,visibility);
        else o=vec4(litFog,alpha*visibility);''')
    lib=lib.replace('gl.clearColor(...BACKGROUND, 1);','gl.clearColor(0.,0.,0.,0.);')
    lib=lib.replace('alpha: false','alpha: true')
    lib=lib.replace('if (b.blend !== blend) continue;', '''
        if(b.blend!==blend || b.hidden)continue;
        gl.uniform3fv(this.u.pivot,b.pivot||[0,0,0]);
        gl.uniform3fv(this.u.destination,b.dest||[0,0,0]);
        gl.uniformMatrix3fv(this.u.spin,false,b.spin||[1,0,0,0,1,0,0,0,1]);''')
    lib=lib.replace('5 * (window.devicePixelRatio','3 * (window.devicePixelRatio')
    root=Path(__file__).parent
    html=(root/'viewer.html').read_text()
    def encode(s):return base64.b64encode(s).decode()
    def js(data):return json.dumps(data,ensure_ascii=False,separators=(',',':'))
    for key,val in dict(LIB='/* '+(pkg.parent/'LICENSE').read_text()+' */\n'+lib,
           TEXTURES=js({k:encode(v)for k,v in atlas.textures.items()}),
           DATA=encode(gzip.compress(js(content).encode(),compresslevel=6)),
           MESH=encode(gzip.compress(atlas.data,compresslevel=6)),
           IMAGE=encode((out/'Windlass.png').read_bytes())).items():
        html=html.replace('@@'+key+'@@',val)
    (out/'Windlass.html').write_text(html)
if __name__=='__main__':create()
