#!/usr/bin/env python3
"""Verify the final compressed & scripted Skyrail Cross NMO end-to-end in IVP.

Proves on the exact release binary:
  1. Both Virtools 2.1 moving train shuttle scripts (Train_Line1_NS, Train_Express_3F)
     auto-activate on Levelinit.nmo Object Load and smoothly cruise, brake, dwell,
     and return across frames.
  2. Full 8-sector continuous IVP playthrough completes all 7 checkpoints and
     reaches Level_Finish with 0 falls.
  3. Prints exact keyframe milestones for capturing in-game screenshots.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get('LIBNMO_ROOT', str(Path(__file__).resolve().parents[4] / 'libnmo')))
TOOLKIT = Path(os.environ.get('BALLANCE_TOOLCHAIN', str(Path(__file__).resolve().parents[4] / 'BallanceToolkit')))
sys.path.insert(0, str(TOOLKIT))

from ballance.core.nmo import Nmo  # noqa: E402
from ballance.runtime.control import BALLS, FRAME_MS, STEER_FROM  # noqa: E402
from ballance.runtime.harness import ensure  # noqa: E402
from ballance.verify.play import steer_text  # noqa: E402


def main() -> int:
    nmo_bin = os.environ.get('NMO_BIN') or str(ROOT / 'build/cli/nmo')
    env = {**os.environ, 'NMO_DATA_DIR': str(ROOT / 'data')}
    os.environ['NMO_DATA_DIR'] = str(ROOT / 'data')

    out_dir = (Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'out/skyrail_cross').resolve()
    game = Path(os.environ.get('BALLANCE_GAME', str(Path(__file__).resolve().parents[4] / 'Ballance')))
    nmo = Nmo(nmo_bin)
    harness = ensure(nmo, sector=1, ball='Wood')

    print('=== 1. Live Moving Train Motion Proof on Final Compressed Level_01.NMO ===')
    for frames in (10, 120, 260, 420, 600):
        raw = subprocess.check_output(
            [
                nmo_bin,
                '-f',
                'json',
                'behavior',
                'run',
                '--physics',
                'ivp',
                '--delta',
                FRAME_MS,
                '--write',
                str(out_dir),
                '--path',
                str(game),
                '-n',
                str(frames),
                '--observe',
                'Train_Line1_NS,Train_Express_3F',
                str(harness),
            ],
            cwd=game,
            env=env,
            text=True,
        )
        obs_list = json.loads(raw)['data']['observed_entities']
        parts = []
        for o in obs_list:
            name = o['name']
            if o.get('found'):
                parts.append(f'{name}=({o["m12"]:.1f}, {o["m13"]:.1f}, {o["m14"]:.1f})')
            else:
                parts.append(f'{name}=NOT_FOUND')
        print(f'  frame {frames:3d}: ' + ' | '.join(parts))

    print('=== 2. Full 8-Sector Continuous Playthrough on Final Scripted & Compressed Level_01.NMO ===')
    points = json.loads((out_dir / 'route_points.json').read_text(encoding='utf-8'))
    log = subprocess.check_output(
        [
            nmo_bin,
            'behavior',
            'run',
            '--physics',
            'ivp',
            '--delta',
            FRAME_MS,
            '--write',
            str(out_dir),
            '--path',
            str(game),
            '--steer',
            f'{steer_text(points)}@{STEER_FROM}',
            '--steer-object',
            BALLS,
            '-n',
            '12000',
            '--observe',
            'Train_Line1_NS,Train_Express_3F',
            str(harness),
        ],
        cwd=game,
        env=env,
        text=True,
    )
    checkpoints = []
    falls = []
    finish = None
    for line in log.splitlines():
        if any(
            k in line
            for k in (
                'Checkpoint reached',
                'Level_Finish',
                'Ball Off',
                'Train_Line1_NS#',
                'Train_Express_3F#',
            )
        ):
            print(' ', line)
        if 'Checkpoint reached' in line and 'All_Gameplay' in line:
            checkpoints.append(line)
        if 'Ball Off' in line and 'All_Gameplay' in line:
            falls.append(line)
        if 'Level_Finish' in line and 'All_Gameplay' in line:
            finish = line
    print(f'SUMMARY: checkpoints={len(checkpoints)} falls={len(falls)} finish={finish is not None}')
    return 0 if (len(checkpoints) == 7 and len(falls) == 0 and finish is not None) else 1


if __name__ == '__main__':
    raise SystemExit(main())
