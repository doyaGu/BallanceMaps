"""Place the local game's runtime models for rendering instead of the editor markers."""
import numpy as np
import math, json
from dataclasses import replace
from ballance.extract.scene import load, SceneObject
from ballance.route.motions import catalog, instances
from ballance.core.geometry import turn_of
from build import nmo,game,out,project,Layout

def yaw(deg):
    a=math.radians(deg)
    return np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]])

def placed(ob,a,p,tag):
    g=ob.packed
    positions=(g.positions@a+p).astype(np.float32)
    b=positions.reshape(-1,3)
    g=replace(g,positions=positions,normals=(g.normals@a).astype(np.float32),
              bbox_min=tuple(b.min(0)),bbox_max=tuple(b.max(0)))
    return SceneObject(tag+ob.name,[],None,tuple(np.array(ob.at)@a+p),True,packed=g)

def populate(live=False):
    route=json.loads((project/'route.json').read_text())
    layout=Layout(route)
    scene=[];actors=[]
    ph=game/'3D Entities'/'PH'
    def add(obj,**kw):
        if kw:
            obj.groups.insert(0,'Sector_'+str(100+len(actors)))
            actors.append(dict(p=[float(v) for v in obj.at],**kw))
        scene.append(obj)
    script={s['target']:s for s in route['scripts']}
    for o in load(out/'Windlass.nmo',nmo):
        if o.name.startswith(('P_Modul','P_Extra','P_Ball','P_Trafo','PE_Balloon')):continue
        if o.name in script:
            m=script[o.name]
            add(o,rotate=m['axis'],omega=m['angle_deg']/m['period_ms'])
        else:add(o)
    def objects(kind):
        return [o for o in load(ph/(kind+'.nmo'),nmo,hidden=True)
                if not any(t in o.name for t in ('Kollisions','Shadow','UFO','PE_Box'))]
    for ins in instances(layout):
        key=ins['kind']
        for o in objects(key):
            ob=placed(o,yaw(ins['yaw']),ins['position'],str(ins['sector'])+'/')
            body=catalog()[key]['bodies'].get(o.name)
            if key=='P_Modul_18':
                add(ob,rotate=[0,1,0],omega=.54)
            elif body:
                rest=np.array(body['matrix']).reshape(4,4)[:3,:3]@yaw(ins['yaw'])
                add(ob,body=o.name,sector=ins['sector'],rest=rest.tolist())
            else:add(ob)
    for key,sector,p in layout.elements:
        if key=='P_Modul_18':continue
        for o in objects(key):
            ob=placed(o,np.eye(3),p,'')
            if key.startswith('P_Extra'):add(ob,reward=key)
            elif key.startswith('P_Ball'):add(ob,body=o.name,sector=sector,rest=np.eye(3).tolist())
            else:add(ob)
    loc,d=layout.balloon
    for o in objects('PE_Balloon'):
        add(placed(o,yaw(turn_of(d)+180),loc,''))
    if live:
        for o in load(game/'3D Entities/Balls.nmo',nmo,hidden=True):
            if o.name in ('Ball_Wood','Ball_Stone','Ball_Paper'):
                o.visible=True
                add(o,player=o.name)
    return scene,actors

if __name__=='__main__':
    scene,a=populate(True)
    print(len(scene),len(a),[v.get('player') for v in a if 'player'in v])
