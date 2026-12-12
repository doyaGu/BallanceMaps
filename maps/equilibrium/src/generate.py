"""BallanceMaps puzzle builder. Keep generated assets in the requested scratch directory."""
import argparse
import os
from pathlib import Path
import runpy
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--elements', type=Path, required=True)
    parser.add_argument('--nmo', type=Path, required=True)
    parser.add_argument('--libnmo', type=Path, required=True)
    parser.add_argument('--backend', choices=['legacy', 'unified'], default='unified')
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    root = source.parents[2]
    toolkit = Path(os.environ.get('BALLANCE_TOOLCHAIN', root.parent / 'BallanceToolkit'))
    game = Path(os.environ.get('BALLANCE_GAME', root.parent / 'Ballance'))
    folder = args.build.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    os.environ.update(NMO=str(args.nmo.resolve()), LIBNMO_ROOT=str(args.libnmo.resolve()),
                      OUT=str(folder), BALLANCE=str(game.resolve()),
                      BALLANCE_ELEMENTS_DIR=str(args.elements.resolve()))
    sys.path[:0] = [str(source), str(toolkit)]
    runpy.run_path(str(source/'build.py'), run_name='__main__')
    if any((folder / 'project' / name).exists() for name in ('native_dynamics.json','3D Entities')):
        raise RuntimeError('This map requires a standalone NMO.')
    (folder / 'Equilibrium.nmo').replace(folder / 'Level_01.NMO')


if __name__ == '__main__':
    main()
