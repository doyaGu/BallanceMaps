"""Orthographic map views from the packed level with altitude fog and custom paint."""
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image

from ballance.core.nmo import Nmo
from ballance.core.nmo_native import native_raster_ortho
from ballance.extract.scene import load
from ballance.view.render import Camera, Textures, _pack_ortho_scene

from dragon import PALETTE

pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
from dataclasses import replace
objects=load(out/'Dragonheart.nmo',Nmo(os.environ['NMO']),hidden=True)
scene=[]
for o in objects:
    if o.name.endswith('_Fire'):
        o.visible=True
    if o.name.endswith('_Link'):
        o.packed=replace(o.packed,positions=o.packed.positions+np.array([0.,21.5,0.],np.float32))
    if o.name=='Prism_Pearl':
        o.packed=replace(o.packed,positions=o.packed.positions+np.array([0.,70.,0.],np.float32))
    if o.visible:scene.append(o)
textures = Textures(Path(os.environ['BALLANCE'])/'Textures')
for name, color in PALETTE.items():
    textures.cache[name]=np.full((2,2,3), list(bytes.fromhex(color)),dtype=np.float32)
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
    # Midnight haze for the atlas only. The level uses the player's own Ballance sky.
    for base in range(0,height,192):
        block=slice(base,base+192)
        v = np.arange(base,min(height,base+192),dtype=np.float32)[:,None]/height
        buf=depth[block]
        blank=(buf < -10000) | ~np.isfinite(buf)
        dist=np.where(blank,cz,buf)
        altitude=(top-v*height/scale)*camera.rot[1,1]+dist*camera.rot[2,1]
        fog=np.maximum(np.clip((-altitude-78)/125,0,1),np.clip((cz-dist-95)/2000,0,.32))
        fog[blank]=1
        u=np.arange(width,dtype=np.float32)[None,:]/width
        halo=np.exp(-5*((u-.48)**2+(v-.4)**2))
        sky=(np.array([14,25,49])+np.array([95,46,42])*v[:,:,None]+
             np.array([4,28,38])*halo[:,:,None])
        rng=np.random.default_rng(71+base)
        for i in range(int(blank.size/5600)):
            j,l=rng.integers(0,blank.shape)
            if blank[j,l]:
                sky[j,l]+=rng.uniform(100,220)
                if i%8==0 and j*l>0:
                    sky[j-1:j+2,l]+=60
                    sky[j,l-1:l+2]+=60
        rgb[block]=np.clip(rgb[block]*(1-fog[:,:,None])+sky*fog[:,:,None],0,255)
    image=Image.fromarray(rgb)
    image.resize((width//supersample,height//supersample),Image.Resampling.LANCZOS).save(out/filename)


if __name__ == '__main__':
    draw('Dragonheart.png',(117,-19,-43),925,165,52,1680,1290)
    draw('Plaza.png',(101,0,-11),259,175,69,1120,716)
    draw('Vista.png',(117,-19,-43),925,165,52,884,680)
    draw('Awakening.png',(210,32,-106),186,158,18,1280,840)
    draw('Mirror.png',(112.5,0,-105),72,0,85,800,660)
