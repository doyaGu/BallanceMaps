"""Attach pure Virtools 2.1 self-moving shuttle scripts to train CK3dObjects.

Uses only stock Virtools 2.1 core building blocks (Logics.dll + 3DTransfo.dll):
  - Linear Progression (time-based)
  - Interpolator Vector
  - Set Position
  - Delayer

No binary 2D-curve blobs, no custom DLLs, 100% compatible with original
Ballance (Virtools 2.1), BML, and libnmo.

Each train runs on a pure-visual parallel siding (not in any Phys_* group),
with piecewise-linear legs (accelerate -> express cruise -> gentle brake ->
station dwell -> smooth pull-out -> turnaround -> return) in an infinite loop.
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

# Virtools 2.1 stock BB GUIDs (from data/virtools_building_blocks.json)
LINEAR_PROGRESSION = 'FFF45680-AA512A39'
INTERPOLATOR_VECTOR = '17171702-17171702'
SET_POSITION = 'E456E78A-456789AA'
DELAYER = '15D472A5-3BEA409F'

# CK_SCENEOBJECT_START_ACTIVATE (0x0001) | CK_SCENEOBJECT_START_RESET (0x0040)
START_ACTIVATE_RESET = 0x0001 | 0x0040
# CKBEHAVIOR_SCRIPT (0x0002) | CKBEHAVIOR_TOPMOST (0x4000)
SCRIPT_TOPMOST_FLAGS = 0x0002 | 0x4000


def _vec(p: tuple[float, float, float] | list[float]) -> str:
    return f'{float(p[0]):.4f},{float(p[1]):.4f},{float(p[2]):.4f}'


class _Plan:
    def __init__(self) -> None:
        self.ops: list[dict[str, Any]] = []

    def add(self, op: dict[str, Any]) -> int:
        self.ops.append(op)
        return len(self.ops) - 1

    @staticmethod
    def ref(key: str, where: tuple[int, str] | int) -> dict[str, Any]:
        if isinstance(where, int):
            return {f'{key}_id': where}
        return {f'{key}_operation': where[0] + 1, f'{key}_handle': where[1]}

    def graph(self, owner_id: int, name: str) -> tuple[int, str]:
        idx = self.add({'op': 'add_graph', 'behavior_id': owner_id, 'name': name})
        return (idx, 'node')

    def set_activity(self, behavior: tuple[int, str], flags: int) -> None:
        self.add(
            {
                'op': 'set_attributes',
                **self.ref('target', behavior),
                'kind': 'behavior',
                'flags': SCRIPT_TOPMOST_FLAGS,
                'has_activity': True,
                'activity_flags': flags,
            }
        )

    def set_io_active(self, io_port: tuple[int, str], active: bool = True) -> None:
        self.add(
            {
                'op': 'set_attributes',
                **self.ref('target', io_port),
                'kind': 'io',
                'active': active,
            }
        )

    def add_io(self, behavior: tuple[int, str], kind: str, name: str) -> tuple[int, str]:
        idx = self.add(
            {
                'op': 'add_io',
                **self.ref('behavior', behavior),
                'kind': kind,
                'name': name,
            }
        )
        return (idx, 'io')

    def node(
        self,
        parent: tuple[int, str],
        guid: str,
        name: str,
        values: dict[str, Any] | None = None,
    ) -> int:
        idx = self.add(
            {
                'op': 'add_node',
                **self.ref('behavior', parent),
                'guid': guid,
                'name': name,
            }
        )
        for pin, val in (values or {}).items():
            self.value((idx, f'input_param:{pin}'), val)
        return idx

    def value(self, parameter: tuple[int, str] | int, value: Any) -> None:
        op: dict[str, Any] = {'op': 'set_parameter_value', **self.ref('parameter', parameter)}
        if isinstance(value, bool):
            op['value'] = 'TRUE' if value else 'FALSE'
        else:
            op['value'] = str(value)
        self.add(op)

    def link(
        self,
        parent: tuple[int, str],
        source: tuple[int, str],
        target: tuple[int, str],
        delay: int = 0,
    ) -> None:
        op: dict[str, Any] = {
            'op': 'add_behavior_link',
            **self.ref('parent', parent),
            **self.ref('from', source),
            **self.ref('to', target),
        }
        if delay:
            op['activation_delay'] = delay
        self.add(op)

    def wire(self, source: tuple[int, str], target: tuple[int, str]) -> None:
        self.add(
            {
                'op': 'connect_parameter',
                **self.ref('source', source),
                **self.ref('target', target),
            }
        )


def _add_train_script(
    plan: _Plan,
    owner_id: int,
    target_id: int,
    script_name: str,
    legs: list[dict[str, Any]],
    initial_delay_ms: float = 0.0,
) -> None:
    """Append a looping multi-leg shuttle script onto owner_id targeting target_id.

    Each leg dict has:
      - 'start': (x, y, z)
      - 'end':   (x, y, z)
      - 'ms':    duration in ms (> 0)
      - 'dwell_ms': optional pause at 'end' in ms (default 0)
    """
    if not legs:
        raise ValueError(f'{script_name}: at least one leg is required')

    script = plan.graph(owner_id, script_name)
    plan.set_activity(script, START_ACTIVATE_RESET)
    entry = plan.add_io(script, 'input', 'Start')
    plan.set_io_active(entry, True)

    first_leg_in: tuple[int, str] | None = None
    prev_out: tuple[int, str] = entry

    if initial_delay_ms > 0:
        init_pos = plan.node(
            script,
            SET_POSITION,
            'Init Pos',
            {'Position': _vec(legs[0]['start'])},
        )
        plan.value((init_pos, 'target'), f'object:{target_id}')
        init_wait = plan.node(
            script,
            DELAYER,
            'Phase Offset',
            {'Time to Wait': f'{float(initial_delay_ms):.1f}'},
        )
        plan.link(script, prev_out, (init_pos, 'input:In'))
        plan.link(script, (init_pos, 'output:Out'), (init_wait, 'input:In'))
        prev_out = (init_wait, 'output:Out')

    for i, leg in enumerate(legs):
        p0 = _vec(leg['start'])
        p1 = _vec(leg['end'])
        dur = float(leg['ms'])
        dwell = float(leg.get('dwell_ms', 0.0))

        prog = plan.node(
            script,
            LINEAR_PROGRESSION,
            f'Leg {i} Prog',
            {'Time': f'{dur:.1f}', 'A': '0.0', 'B': '1.0'},
        )
        # Ensure Time Based setting (local 0) is TRUE
        plan.value((prog, 'local_param:Time Based'), True)

        interp = plan.node(
            script,
            INTERPOLATOR_VECTOR,
            f'Leg {i} Interp',
            {'A': p0, 'B': p1},
        )
        plan.wire((prog, 'output_param:Progression'), (interp, 'input_param:Value'))

        setpos = plan.node(script, SET_POSITION, f'Leg {i} Move')
        plan.value((setpos, 'target'), f'object:{target_id}')
        plan.wire((interp, 'output_param:C'), (setpos, 'input_param:Position'))

        # Loop body: Prog.Loop Out -> Interp -> SetPos -> (delay 1 frame) -> Prog.Loop In
        plan.link(script, (prog, 'output:Loop Out'), (interp, 'input:In'))
        plan.link(script, (interp, 'output:Out'), (setpos, 'input:In'))
        plan.link(script, (setpos, 'output:Out'), (prog, 'input:Loop In'), delay=1)

        if first_leg_in is None:
            first_leg_in = (prog, 'input:In')
        plan.link(script, prev_out, (prog, 'input:In'))

        leg_out = (prog, 'output:Out')
        if dwell > 0:
            snap = plan.node(
                script,
                SET_POSITION,
                f'Leg {i} Snap',
                {'Position': p1},
            )
            plan.value((snap, 'target'), f'object:{target_id}')
            wait = plan.node(
                script,
                DELAYER,
                f'Leg {i} Dwell',
                {'Time to Wait': f'{dwell:.1f}'},
            )
            plan.link(script, leg_out, (snap, 'input:In'))
            plan.link(script, (snap, 'output:Out'), (wait, 'input:In'))
            leg_out = (wait, 'output:Out')

        prev_out = leg_out

    # Close the loop cleanly with a 1-frame delay back to Leg 0
    assert first_leg_in is not None
    plan.link(script, prev_out, first_leg_in, delay=1)


def shuttle_legs(
    p_start: tuple[float, float, float],
    p_station: tuple[float, float, float],
    p_end: tuple[float, float, float],
    cruise_speed: float = 28.0,
    accel_dist: float = 18.0,
    station_dwell_ms: float = 3200.0,
    end_dwell_ms: float = 1600.0,
) -> list[dict[str, Any]]:
    """Build realistic smooth-braking shuttle legs: start -> station (dwell) -> end (dwell) -> station (dwell) -> start."""

    def _lerp(
        a: tuple[float, float, float], b: tuple[float, float, float], t: float
    ) -> tuple[float, float, float]:
        return (
            a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t,
        )

    def _dist(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
        return ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2) ** 0.5

    def _segment(
        a: tuple[float, float, float],
        b: tuple[float, float, float],
        dwell_ms: float,
    ) -> list[dict[str, Any]]:
        d = _dist(a, b)
        if d < 1e-3:
            return []
        ramp = min(accel_dist, d * 0.30)
        p_acc = _lerp(a, b, ramp / d)
        p_brk = _lerp(a, b, (d - ramp) / d)
        mid_d = max(0.0, d - 2.0 * ramp)
        # Ramp runs at ~45% of cruise speed for natural acceleration/braking feel
        ramp_ms = max(400.0, (ramp / (cruise_speed * 0.45)) * 1000.0)
        cruise_ms = max(300.0, (mid_d / cruise_speed) * 1000.0)
        out: list[dict[str, Any]] = [
            {'start': a, 'end': p_acc, 'ms': ramp_ms},
        ]
        if mid_d > 1.0:
            out.append({'start': p_acc, 'end': p_brk, 'ms': cruise_ms})
            out.append({'start': p_brk, 'end': b, 'ms': ramp_ms, 'dwell_ms': dwell_ms})
        else:
            out.append({'start': p_acc, 'end': b, 'ms': ramp_ms, 'dwell_ms': dwell_ms})
        return out

    legs: list[dict[str, Any]] = []
    legs.extend(_segment(p_start, p_station, station_dwell_ms))
    legs.extend(_segment(p_station, p_end, end_dwell_ms))
    legs.extend(_segment(p_end, p_station, station_dwell_ms))
    legs.extend(_segment(p_station, p_start, end_dwell_ms))
    return legs


def attach_train_scripts(
    nmo_in: Path,
    nmo_out: Path,
    trains: list[dict[str, Any]],
    nmo_bin: str | Path,
    data_dir: str | Path | None = None,
    dispatcher_name: str = 'Train_Dispatcher',
) -> None:
    """Create an auto-active CKBeObject dispatcher and attach shuttle scripts targeting each train."""
    env = dict(os.environ)
    if data_dir is not None:
        env['NMO_DATA_DIR'] = str(data_dir)
    nmo_cmd = str(nmo_bin)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        step0 = tmp_dir / 'step0_dispatcher.nmo'
        step1 = tmp_dir / 'step1_has_act.nmo'
        step2 = tmp_dir / 'step2_flags.nmo'

        for cmd in (
            [nmo_cmd, 'object', 'create', '--class', 'CKBeObject', '--name', dispatcher_name, str(nmo_in), '-o', str(step0)],
            [nmo_cmd, 'object', 'set-field', '--name', dispatcher_name, 'has_single_activity', 'true', str(step0), '-o', str(step1)],
            [nmo_cmd, 'object', 'set-field', '--name', dispatcher_name, 'single_activity_flags', str(START_ACTIVATE_RESET), str(step1), '-o', str(step2)],
        ):
            res = subprocess.run(cmd, env=env, capture_output=True, text=True)
            if res.returncode != 0:
                raise RuntimeError(f'{" ".join(cmd)} failed:\n{res.stdout}\n{res.stderr}')

        raw = subprocess.check_output(
            [nmo_cmd, '-f', 'json', 'object', 'list', str(step2)],
            env=env,
            text=True,
        )
        objects = json.loads(raw)['data']['objects']
        dispatcher_id = next(
            o['id']
            for o in objects
            if o.get('class_name') == 'CKBeObject' and o.get('name') == dispatcher_name
        )
        by_name = {
            o['name']: o['id']
            for o in objects
            if o.get('class_name') == 'CK3dObject' and o.get('name')
        }

        plan = _Plan()
        for spec in trains:
            name = spec['object_name']
            if name not in by_name:
                raise KeyError(f'Animated train CK3dObject {name!r} not found in {nmo_in}')
            _add_train_script(
                plan,
                owner_id=dispatcher_id,
                target_id=by_name[name],
                script_name=spec.get('script_name', f'{name} Shuttle'),
                legs=spec['legs'],
                initial_delay_ms=float(spec.get('initial_delay_ms', 0.0)),
            )

        plan_path = tmp_dir / 'train_scripts_plan.json'
        plan_path.write_text(
            json.dumps(
                {
                    'version': 2,
                    'input': str(step2),
                    'output': str(nmo_out),
                    'operations': plan.ops,
                },
                indent=1,
            ),
            encoding='utf-8',
        )
        res = subprocess.run(
            [nmo_cmd, 'patch', 'apply', str(plan_path)],
            env=env,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            raise RuntimeError(
                f'nmo patch apply failed ({res.returncode}):\n{res.stdout}\n{res.stderr}'
            )
