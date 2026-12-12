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

from harbor import PALETTE

pipeline = Path(__file__).with_name('pipeline.json')
out = Path(os.environ.get('OUT', pipeline.parent/json.loads(pipeline.read_text())['out'])).resolve()
scene = load(out/'Cloud_Harbor.nmo', Nmo(os.environ['NMO']))
textures = Textures(Path(os.environ['BALLANCE'])/'Textures')
for name, color in PALETTE.items():
    textures.cache[name]=np.full((2,2,3), list(bytes.fromhex(color)),dtype=np.float32)
packed=_pack_ortho_scene(scene,textures)


def draw(filename, focus, span, yaw, pitch, width, height, supersample=2):
    width,height=width*supersample,height*supersample
    bounds=(-120,590,-370,175,-160,370)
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
    # Shade the world from camera space. Long supports vanish into a shallow cloud bank.
    for base in range(0,height,192):
        block=slice(base,base+192)
        v = np.arange(base,min(height,base+192),dtype=np.float32)[:,None]/height
        buf=depth[block]
        blank=(buf < -10000) | ~np.isfinite(buf)
        dist=np.where(blank,cz,buf)
        altitude=(top-v*height/scale)*camera.rot[1,1]+dist*camera.rot[2,1]
        fog=np.maximum(np.clip((-altitude-43)/97,0,1),np.clip((cz-dist-42)/990,0,.32))
        fog[blank]=1
        sky=np.array([107,164,193])+np.array([138,78,37])*(1-(1-v)**1.4)[:,:,None]
        rgb[block]=np.clip(rgb[block]*(1-fog[:,:,None])+sky*fog[:,:,None],0,255)
    image=Image.fromarray(rgb)
    image.resize((width//supersample,height//supersample),Image.Resampling.LANCZOS).save(out/filename)


if __name__ == '__main__':
    draw('Cloud_Harbor.png',(171,1,97),506,-12,39,1600,1020)
    draw('Solstice.png',(112,22,166),186,169,39,1280,838)
