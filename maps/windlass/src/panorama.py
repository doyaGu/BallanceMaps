"""Orthographic map views from the packed level with altitude fog and a daylight sky."""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

from ballance.core.nmo import Nmo
from ballance.core.nmo_native import native_raster_ortho
from ballance.extract.scene import load
from ballance.view.render import Camera, Textures, _pack_ortho_scene



pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
from dataclasses import replace
objects=load(out/'Windlass.nmo',Nmo(os.environ['NMO']),hidden=True)
from models import populate
scene,_=populate()
textures=Textures(Path(os.environ['BALLANCE'])/'Textures')
packed=_pack_ortho_scene(scene,textures)


def draw(filename, focus, span, yaw, pitch, width, height, supersample=2):
    width,height=width*supersample,height*supersample
    bounds=(-285,633,-400,225,-525,510)
    scale=width/span
    camera=Camera(yaw,pitch,bounds,scale)
    cx,cy,cz=camera.rot @ np.array(focus)
    left,top=cx-width/2/scale,cy+height/2/scale
    light = np.array([.17,.75,-.64])
    rgb, depth=native_raster_ortho(
        packed.triangles_xyz, packed.tri_rgb,rot=camera.rot, bounds=bounds,
        left=left,top=top,scale=scale, light=light,
        background=(0,0,0), width=width,height=height,
        normals_xyz=packed.normals_xyz,uvs_uv=packed.uvs_uv,
        tri_flags=packed.tri_flags,tri_tex_ids=packed.tri_tex_ids,
        textures=packed.textures,ambient=.60,diffuse=.62)
    # Fade the very tall supporting columns into the cloud layer.
    for base in range(0,height,160):
        block=slice(base,base+160)
        v=np.arange(base,min(height,base+160),dtype=np.float32)[:,None]/height
        u=np.arange(width,dtype=np.float32)[None,:]/width
        buf=depth[block]
        blank=(buf < -10000) | ~np.isfinite(buf)
        dist=np.where(blank,cz,buf)
        altitude=(top-v*height/scale)*camera.rot[1,1]+dist*camera.rot[2,1]
        fog=np.maximum(np.clip((-altitude-100)/117,0,1),np.clip((cz-dist-100)/1750,0,.25))
        fog[blank]=1
        sky=np.array([87,135,178])+np.array([156,99,48])*(.05+.95*v[:,:,None])
        haze=.45*np.exp(-((u-.28)**2+(v-.82)**2)*7.)
        sky=sky*(1-haze[:,:,None])+np.array([255,242,203])*haze[:,:,None]
        rgb[block]=np.clip(rgb[block]*(1-fog[:,:,None])+sky*fog[:,:,None],0,255)
    im=Image.fromarray(rgb)
    im.resize((width//supersample,height//supersample),Image.Resampling.LANCZOS).save(out/filename)

if __name__=='__main__':
    draw('Windlass.png',(187,-20,141),798,-13,43,1730,1240)
    draw('View.png',(187,-20,141),798,-13,43,865,620)
    draw('Lock.png',(111,16,145),276,22,29,920,670)
    draw('Store.png',(280,-27,309),240,0,75,900,604)
