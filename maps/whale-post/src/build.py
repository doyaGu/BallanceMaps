"""Set BALLANCE, BALLANCE_ELEMENTS_DIR and NMO. Run from the source directory."""
from course import route,Layout
from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.route.build import build
from pathlib import Path
import os,json

here=Path(__file__).resolve().parent
out=Path(os.environ.get('OUT',here/json.loads((here/'pipeline.json').read_text())['out'])).resolve()
project=out/'project'
class CourierNmo(Nmo):
    def create_object_with_fields(self,*args,mesh_targets=None,**kw):
        return super().create_object_with_fields(*args,mesh_targets=set(mesh_targets or ())|{k+'_Deck' for k in ('Spray','Dawn','Dusk','Stone','Crate','Azure','Saffron')},**kw)
nmo=CourierNmo(os.environ['NMO'])
pin_data_dir(nmo.executable)
game=Path(os.environ['BALLANCE'])
if __name__=='__main__':
    from art import decorate
    decorate(route,Layout(route))
    src=here/'route.json'
    src.write_text(json.dumps(route,indent=2,ensure_ascii=False)+'\n')
    if build(src,project,Path(os.environ['BALLANCE_ELEMENTS_DIR']),route['name'],game=game,nmo=nmo):
        raise SystemExit(1)
    from shadow import receive
    receive(project)
    from tools.puzzle.standalone import pack_release
    pack_release(project,out/(route['name']+'.nmo'),nmo,compress=9,check=True,strict=True)
