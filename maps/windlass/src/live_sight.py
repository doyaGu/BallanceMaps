"""Recast the toolkit's camera rays at recorded positions with moving bodies.
This extra test does not change or replace the toolkit verification report.
"""
from atlas import read,poses,populate,out
from ballance.verify import camera_occlusion as cam
from ballance.view.web3d import sector_of
from collections import Counter
import json
import numpy as np

def motion(a,ts):
    if 'frames' in a:
        f=np.array(a['frames'])
        m=np.stack([np.interp(ts,f[:,0],col)for col in f[:,1:].T],axis=1)
        # Remove scale introduced by component interpolation of rotation.
        u,_,v=np.linalg.svd(m[:,:9].reshape(-1,3,3))
        return u@v,m[:,9:]
    angle=np.deg2rad(ts*1000/60*a['omega'])
    cs,sn=np.cos(angle),np.sin(angle)
    r=np.tile(np.eye(3),(len(ts),1,1))
    axis=a['rotate'].index(1)
    i,j=(axis+1)%3,(axis+2)%3
    r[:,i,i]=r[:,j,j]=cs
    r[:,i,j],r[:,j,i]=sn,-sn
    return r,np.tile(a['p'],(len(ts),1))

def inspect(step=4):
    scene,actors=populate(True)
    track,times,sim,proof=read()
    poses(actors,track,times,sim)
    track=track[::step]
    ts=np.asarray([p[0]for p in track])
    centers=np.array([p[2:]for p in track])
    parts=[];moving=[]
    for ob in scene:
        n=sector_of(ob)
        if n<100:parts.append(ob);continue
        a=actors[n-100]
        if 'player' in a:continue
        if 'frames'in a or 'rotate'in a or 'hit'in a:moving.append((ob,a))
        else:parts.append(ob)
    rays=[]
    for name,value in cam.CAMERA_DIRECTIONS.items():
        off=np.array(value)
        for delta in cam._bundle_offsets(-off/np.linalg.norm(off),cam.BALL_RADIUS*cam._DEFAULT_BALL_RAY_RADIUS_SCALE):
            v=delta-off
            rays.append([off,v/np.linalg.norm(v),np.linalg.norm(v)-cam._DEFAULT_SELF_CLEARANCE])
    n=len(ts)
    hits=np.full((n,len(rays)), '',dtype=object)
    depth=np.full_like(hits,np.inf,dtype=float)
    def cast_static(objects,idx):
        tree=cam._SceneRayIndex(objects)
        for j,(off,v,length) in enumerate(rays):
            t,w=tree.cast_batch(centers[idx]+off,v,.05,length)
            ok=(w>=0)&(t<depth[idx,j])
            hits[idx[ok],j]=[tree.mesh_name(i)for i in w[ok]]
            depth[idx[ok],j]=t[ok]
        tree.close()
    cast_static(parts,np.arange(n))
    for ob,a in moving:
        if 'hit' in a:
            cast_static([ob],np.where((ts<a['hit'])&(np.linalg.norm(centers-a['p'],axis=1)<55))[0])
            continue
        tree=cam._SceneRayIndex([ob])
        if not tree.occluder_count:tree.close();continue
        rot,dest=motion(a,ts)
        radius=np.linalg.norm(ob.packed.positions.reshape(-1,3)-a['p'],axis=1).max()
        diff=centers-dest
        for j,(off,v,length) in enumerate(rays):
            start=diff+off
            near=start-np.clip(start@v,.05,length)[:,None]*v
            for i in np.where((near**2).sum(axis=1)<radius**2)[0]:
                result=tree.cast(start[i]@rot[i].T+a['p'],v@rot[i].T,.05,length)
                if result and result[0]<depth[i,j]:
                    depth[i,j],hits[i,j]=result
        tree.close()
    cast=hits.reshape(n,4,5)
    count=(cast!='').sum(axis=2)
    blocked=(count/5>=cam._DEFAULT_OCCLUDED_FRACTION)|((count>=2)&(cast[:,:,0]!=''))
    issues=[]
    for i in np.flatnonzero(blocked.any(axis=1)):
        issues.append(dict(frame=int(ts[i]),sector=int(np.searchsorted(times[:-1],ts[i],side='right')),
          pos=centers[i].tolist(),blocked={d:dict(Counter(k for k in cast[i,j]if k))
            for j,d in enumerate(cam.CAMERA_DIRECTIONS)if blocked[i,j]}))
    result=dict(sha256=proof['sha256'],step=step,samples=n,occluded=len(issues),blind=int(blocked.all(axis=1).sum()),
          method='20-ray IVP trajectory sample, physical keyframes interpolated, fan and scenery rotation estimated, pickup removal at recorded hit events',findings=issues)
    print({k:v for k,v in result.items()if k!='findings'})
    print(Counter(k for r in issues for d in r['blocked'].values()for k in d).most_common(15))
    print([r for r in issues if len(r['blocked'])==4][:3])
    (out/'live_sight.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':inspect(1)
