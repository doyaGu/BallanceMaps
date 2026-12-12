import os,json,hashlib
from pathlib import Path
from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.route.build import build
from ballance.extract.release import pack_release
import receivers
import foundry
import governor
from course import Layout,course
from city import dress

out=Path(os.environ['OUT']).resolve()
project=out/'project'
release=out/'Equilibrium.nmo'
game=Path(os.environ['BALLANCE'])
elements=Path(os.environ['BALLANCE_ELEMENTS_DIR'])

class FoundryNmo(Nmo):
    decks=set()
    def create_object_with_fields(self,*args,mesh_targets=None,**kw):
        return super().create_object_with_fields(*args,mesh_targets=set(mesh_targets or ())|self.decks,**kw)

nmo=FoundryNmo(os.environ['NMO'])
pin_data_dir(nmo.executable)

def assemble(route):
    layout=Layout(route)
    source=out/'inputs'
    source.mkdir(parents=True,exist_ok=True)
    dress(route,layout,source)
    shuttle=any(s.get('shuttle') for s in route['scripts'])
    if shuttle:receivers.configure(route)
    nmo.decks={name for s in route['scripts'] for name in s.get('decks',[])}
    nmo.decks.update(s['gate'] for s in route['scripts'] if s.get('gate'))
    src=source/'route.json'
    src.write_text(json.dumps(route,indent=2,ensure_ascii=False)+'\n')
    if build(src,project,elements,route['name'],game=game,nmo=nmo):
        raise SystemExit(1)
    if shuttle:receivers.partition(project)
    pack_release(project,release,nmo,compress=9,check=True,strict=True,
                 block_codes=receivers.BLOCK if shuttle else ())
    print(release,release.stat().st_size,hashlib.sha256(release.read_bytes()).hexdigest())

if __name__=='__main__':
    assemble(course())
