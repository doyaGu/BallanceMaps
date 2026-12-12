"""Render consecutive video chunks. Reproduce and check the entire input prefix of each."""
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

from ballance.runtime import BALLS, FRAME_MS, steer_from
from ballance.verify.play import steer_text
from build import game, nmo, out, project, release
from boot import normal_game


def film(tag="tide_showcase",sector=1,destination=None,end=None,windows=None,batch_size=1530):
    points = json.loads((out/tag/'steering.json').read_text())
    run = json.loads((out/tag/'result.json').read_text())
    expected = (out/tag/'steer.csv').read_bytes().splitlines()
    assert run['map_sha256'] == hashlib.sha256(release.read_bytes()).hexdigest()
    assert run['finish'] and not run['falls']
    base = normal_game(sector)
    first=steer_from(sector)
    frames = range(first,end or run['finish']+125,2)
    if windows:
        frames=[f for start,stop in windows for f in range(start,stop,2)]
        assert first<=frames[0] and frames[-1]<run['finish'] and sorted(set(frames))==frames
    folder = '/tmp' if os.name == 'posix' else None
    with TemporaryDirectory(dir=folder,prefix='eqfilm-') as root:
        def batch(index):
            if hashlib.sha256(release.read_bytes()).hexdigest()!=run['map_sha256']:
                raise RuntimeError('The level changed while filming. Re-record the route.')
            segment = frames[index*batch_size:(index+1)*batch_size]
            # A short path also keeps the CLI's list of frame names below ARG_MAX.
            with TemporaryDirectory(dir=folder,prefix='eq-') as td:
                temp = Path(td)
                copyfile(release,temp/'Level_01.NMO')
                shots = ','.join(f'{temp}/{i:05}.png@{f}' for i,f in enumerate(segment))
                cmd = [nmo.executable,'behavior','run','--physics','ivp','--delta',FRAME_MS,
                       '--seed','1','--write',td,'--path',str(game),'-n',str(segment[-1]+1),
                       '--steer',steer_text(points)+'@'+str(first),'--steer-object',BALLS,
                       '--steer-log',str(temp/'steer.csv'),'--headless','--shot',shots,str(base)]
                subprocess.run(cmd,cwd=game,check=True,stdout=subprocess.DEVNULL,timeout=1500)
                rows = (temp/'steer.csv').read_bytes().splitlines()
                assert len(rows)>1 and rows==expected[:len(rows)]
                if segment[-1] >= run['finish']:
                    assert rows==expected
                assert len(list(temp.glob('*.png')))==len(segment)
                name=f'clip-{index}.mp4'
                subprocess.run(['ffmpeg','-loglevel','error','-framerate','30','-i',td+'/%05d.png',
                                '-an','-c:v','libx264','-threads','2','-crf','18','-preset','veryfast',
                                '-pix_fmt','yuv420p',str(Path(root)/name)],check=True)
                print(name,segment[0],segment[-1],len(rows),flush=True)
                return name
        with ThreadPoolExecutor(max_workers=6) as pool:
            names=list(pool.map(batch,range((len(frames)+batch_size-1)//batch_size)))
        clips=Path(root)/'clips.txt'
        clips.write_text(''.join(f"file '{n}'\n" for n in names))
        video=out/'preview.mp4'
        subprocess.run(['ffmpeg','-loglevel','error','-f','concat','-i',str(clips),
                        '-c','copy','-movflags','+faststart','-y',str(video)],check=True)
        size=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames',
                                      '-of','csv=p=0',str(video)],text=True)
        assert int(size.strip())==len(frames)
        video.replace(destination or out.parent/'Equilibrium.mp4')
        print(run['finish'],len(frames),'frames at 30 fps')

if __name__=='__main__':
    film()
