"""Local paths for playing and testing Equilibrium from a BallanceMaps checkout."""
import json
import os
from pathlib import Path
import shutil
import sys

SOURCE = Path(__file__).resolve().parent
MAP = SOURCE.parent
ROOT = MAP.parents[1]
CACHE = MAP / 'build'
WORK = CACHE / 'Works'
LEVEL = MAP / 'Equilibrium.nmo'


def configure(view=False):
    local = CACHE / 'local.json'
    saved = json.loads(local.read_text()) if local.is_file() else {}

    def setting(key, default):
        return os.environ.get(key) or saved.get(key) or default

    toolkit = Path(setting('BALLANCE_TOOLCHAIN', ROOT.parent / 'BallanceToolkit')).expanduser()
    sys.path.insert(0, str(toolkit))
    from ballance.core import config, libnmo
    settings = config.resolved(ROOT)
    default_game = settings.get('game', (ROOT.parent / 'Ballance',))[0]
    game = Path(setting('BALLANCE_GAME', setting('BALLANCE', default_game))).expanduser()
    if not (game / '3D Entities').is_dir():
        raise SystemExit('请将 BALLANCE_GAME 指向含有 3D Entities 的游戏目录。')

    viewer = os.environ.get('NMO_VIEW') or os.environ.get('NMO') or saved.get('NMO_VIEW')
    exe = setting('NMO', None)
    if view:
        exe = viewer or exe
    if exe and shutil.which(str(exe)):
        os.environ['NMO'] = str(exe)
    cli = next((shutil.which(str(p)) for p in libnmo.cli_candidates() if shutil.which(str(p))), None)
    if not cli:
        raise SystemExit('请将 NMO 指向启用 IVP 的 libnmo 可执行文件，窗口试玩还需要 NMO_VIEWER。')
    WORK.mkdir(parents=True, exist_ok=True)
    os.environ.update(OUT=str(WORK), NMO=cli, BALLANCE=str(game.resolve()),
                      NMO_VIEW=str(viewer or cli), BALLANCE_TOOLCHAIN=str(toolkit),
                      BALLANCE_ELEMENTS_DIR=str(setting('BALLANCE_ELEMENTS_DIR', CACHE / 'elements')))
    os.environ['PYTHONPATH'] = os.pathsep.join(filter(None,[str(toolkit),os.environ.get('PYTHONPATH')]))
