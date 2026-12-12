"""Generate the harbor geometry before packaging the standalone map."""
import os
from pathlib import Path
import runpy

from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.route.build import build

if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    out = Path(os.environ.get('OUT', here.parent / 'build')).resolve()
    nmo = Nmo(os.environ['NMO'])
    pin_data_dir(nmo.executable)
    runpy.run_path(str(here / 'course.py'), run_name='__main__')
    if build(here / 'route.json', out / 'project', Path(os.environ['BALLANCE_ELEMENTS_DIR']),
             'Cloud_Harbor', game=Path(os.environ['BALLANCE']), nmo=nmo):
        raise SystemExit(1)
    from tools.puzzle.standalone import pack_release
    pack_release(out / 'project', out / 'Cloud_Harbor.nmo', nmo, compress=9, check=True)
