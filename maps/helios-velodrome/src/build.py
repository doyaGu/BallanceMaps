"""Generate the five race sectors and their textures in the staging directory."""
import os
from pathlib import Path

from ballance.core.libnmo import pin_data_dir
from ballance.core.nmo import Nmo
from ballance.route.build import build
from tools.puzzle.standalone import pack_release
import gen

if __name__ == "__main__":
    out = Path(os.environ["OUT"]).resolve()
    project = out / "project"
    nmo = Nmo(os.environ["NMO"])
    pin_data_dir(nmo.executable)
    gen.main()
    if build(gen.HERE / "route.json", project, Path(os.environ["BALLANCE_ELEMENTS_DIR"]),
             "Helios Velodrome", game=Path(os.environ["BALLANCE"]), nmo=nmo):
        raise SystemExit(1)
    # Helios also used derived normals for the checkpoint flames.
    pack_release(project, out / "Helios_Velodrome.nmo", nmo, keep_checkpoint_normals=False,
                 compress=9, check=True, strict=True)
