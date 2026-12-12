from build import nmo,out,game,project,Layout
import json,os
from pathlib import Path
from dataclasses import replace
import numpy as np
from PIL import Image
from ballance.extract.scene import load
from ballance.core.nmo_native import native_raster_ortho
from ballance.view.render import Camera,Textures,_pack_ortho_scene
from art import COLORS
from ballance.route.motions import instances
from ballance.core.geometry import turn_of
from models import yaw,placed

def scene_for(address=1):
    spec=json.loads((project/'route.json').read_text())
    l=Layout(spec)
    scene=[]
    moves={};show=set()
    for s in spec['scripts']:
        if s['kind']!='airmail' or s['id'] in (('Dawn','Azure') if address==1 else ('Dusk','Saffron')):continue
        for k,(a,b)in s['moves'].items():moves[s['id']+k]=np.array(b)-a
        show.add(s['id']+'_Seal')
        show.add(s['id']+'_Receipt')
    for o in load(out/'WhalePost.nmo',nmo,hidden=True):
        if o.name.startswith(('P_Modul','P_Extra','P_Ball','P_Trafo','PE_Balloon','P_Box')):continue
        if o.name in show:o.visible=True
        if not o.visible:continue
        if o.name in moves:
            o.packed=replace(o.packed,positions=(o.packed.positions+moves[o.name]).astype(np.float32))
            o.at=tuple(np.array(o.at)+moves[o.name])
        scene.append(o)
    def put(kind,pos,rot=0):
        for o in load(game/'3D Entities'/'PH'/(kind+'.nmo'),nmo,hidden=True):
            if not any(t in o.name for t in ('Kollisions','Shadow','UFO','PE_Box')):
                scene.append(placed(o,yaw(rot),pos,''))
    for ins in instances(l):put(ins['kind'],ins['position'],ins['yaw'])
    for key,s,p in l.elements:
        if key!='P_Modul_18':put(key,p)
    loc,d=l.balloon
    put('PE_Balloon',loc,turn_of(d)+180)
    return scene
scene=scene_for()
textures=Textures(game/'Textures')
for name,color in COLORS.items():
    textures.cache[name]=np.full((2,2,3),list(bytes.fromhex(color)),dtype=np.float32)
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
        fog=np.maximum(np.clip((-altitude-132)/160,0,1),np.clip((cz-dist-100)/1750,0,.25))
        fog[blank]=1
        sky=np.array([66,122,157])+np.array([180,104,54])*(.05+.95*v[:,:,None])
        haze=.45*np.exp(-((u-.28)**2+(v-.82)**2)*7.)
        sky=sky*(1-haze[:,:,None])+np.array([255,235,198])*haze[:,:,None]
        rgb[block]=np.clip(rgb[block]*(1-fog[:,:,None])+sky*fog[:,:,None],0,255)
    im=Image.fromarray(rgb)
    im.resize((width//supersample,height//supersample),Image.Resampling.LANCZOS).save(out/filename)

if __name__=='__main__':
    draw('View.png',(224,-24,130),740,23,39,1040,764)
    draw('Pilot.png',(217,16,126),206,7,24,990,694)
    draw('Dusk.png',(205,-14,-134),178,-28,53,854,608)
