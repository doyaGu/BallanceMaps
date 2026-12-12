"""Set BALLANCE, BALLANCE_ELEMENTS_DIR and NMO. Run from the source directory."""
from course import route,Layout
from orrery import decorate
from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.route.build import build
from pathlib import Path
import os,json

here=Path(__file__).resolve().parent
out=Path(os.environ.get('OUT',here/json.loads((here/'pipeline.json').read_text())['out'])).resolve()
project=out/'project'
nmo=Nmo(os.environ['NMO'])
pin_data_dir(nmo.executable)
game=Path(os.environ['BALLANCE'])
if __name__=='__main__':
    decorate(route,Layout(route))
    src=here/'route.json'
    src.write_text(json.dumps(route,indent=2,ensure_ascii=False)+'\n')
    if build(src,project,Path(os.environ['BALLANCE_ELEMENTS_DIR']),route['name'],game=game,nmo=nmo):
        raise SystemExit(1)
    from tools.puzzle.standalone import pack_release
    pack_release(project,out/(route['name']+'.nmo'),nmo,compress=9,check=True,strict=True)
