#!/usr/bin/env python3
"""Capture 6 real in-game rendered PNG previews of Skyrail Cross (final compressed NMO)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get('LIBNMO_ROOT', str(Path(__file__).resolve().parents[4] / 'libnmo')))
TOOLKIT = Path(os.environ.get('BALLANCE_TOOLCHAIN', str(Path(__file__).resolve().parents[4] / 'BallanceToolkit')))
sys.path.insert(0, str(TOOLKIT))

from ballance.core.nmo import Nmo  # noqa: E402
from ballance.runtime.control import BALLS, FRAME_MS, steer_from  # noqa: E402
from ballance.verify.play import base_for, steer_text  # noqa: E402


def main() -> int:
    nmo_bin = os.environ.get('NMO_BIN') or str(ROOT / 'build/cli/nmo')
    env = {**os.environ, 'NMO_DATA_DIR': str(ROOT / 'data')}
    os.environ['NMO_DATA_DIR'] = str(ROOT / 'data')

    level_dir = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'out/skyrail_cross').resolve()
    previews_dir = (Path(__file__).resolve().parents[1] / 'previews').resolve()
    previews_dir.mkdir(parents=True, exist_ok=True)
    game = Path(os.environ.get('BALLANCE_GAME', str(Path(__file__).resolve().parents[4] / 'Ballance')))

    nmo = Nmo(nmo_bin)
    points = json.loads((level_dir / 'route_points.json').read_text(encoding='utf-8'))
    steer_body = steer_text(points)

    # (filename, sector, frame)
    shots = [
        ('01_1F_station_train_docked.png', 1, 512),
        ('02_1F_station_train_departing.png', 1, 595),
        ('03_S2_twin_train_canyon.png', 2, 1828),
        ('04_2F_cross_atrium.png', 4, 2070),
        ('05_3F_express_arch_vault.png', 7, 1205),
        ('06_S7_truss_bridge_drop.png', 7, 1345),
    ]

    for filename, sector, frame in shots:
        target = previews_dir / filename
        target.unlink(missing_ok=True)
        harness = base_for(level_dir, nmo, sector)
        cmd = [
            nmo_bin,
            'behavior',
            'run',
            '--window',
            '--mute',
            '--physics',
            'ivp',
            '--delta',
            FRAME_MS,
            '--write',
            str(level_dir),
            '--path',
            str(game),
            '--steer',
            f'{steer_body}@{steer_from(sector)}',
            '--steer-object',
            BALLS,
            '-n',
            str(frame + 4),
            '--shot',
            f'{target}@{frame}',
            str(harness),
        ]
        t0 = time.time()
        proc = subprocess.Popen(
            cmd, cwd=game, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True
        )
        saved_at = None
        last_size = -1
        while True:
            if proc.poll() is not None:
                break
            if target.is_file():
                sz = target.stat().st_size
                if sz > 10000 and sz == last_size:
                    if saved_at is None:
                        saved_at = time.time()
                    elif time.time() - saved_at >= 0.35:
                        proc.terminate()
                        try:
                            proc.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            proc.kill()
                        break
                else:
                    last_size = sz
                    saved_at = None
            if time.time() - t0 > 90:
                proc.kill()
                break
            time.sleep(0.15)
        ok = target.is_file() and target.stat().st_size > 10000
        dt = time.time() - t0
        print(
            f'{filename} (S{sector} @ f{frame}): saved={ok} '
            f'size={target.stat().st_size if target.is_file() else 0} ({dt:.1f}s)',
            flush=True,
        )
        if not ok:
            _, err = proc.communicate()
            print('  stderr:', (err or '')[-400:])
            return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
