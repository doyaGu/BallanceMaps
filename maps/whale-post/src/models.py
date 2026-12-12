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
