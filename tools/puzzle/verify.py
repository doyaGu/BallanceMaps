"""Headless IVP physical witness verifier and automated cheese hunter for Ballance logic puzzles."""

from __future__ import annotations

import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

EVENTS_RE = re.compile(r'^\[(\d+)\]\s+Send Message#\d+ sends "([^"]+)" to (All_Gameplay|All_Sound)')


@dataclass
class IvpRunResult:
    finished_frame: int | None
    falls: list[int]
    events: list[tuple[int, str]]
    ball_trace: list[tuple[int, str, float, float, float, int]]
    final_ball: tuple[str, float, float, float] | None
    max_wp_reached: int
    total_wps: int
    body_final: dict[str, tuple[float, float, float]] = field(default_factory=dict)
    run_log: str = ""


def _steer_text(points: list[list[Any]]) -> str:
    def val(v: Any) -> str:
        return "" if v is None else v if isinstance(v, str) else f"{v:g}"

    return ";".join(",".join(val(v) for v in p) for p in points)


def run_ivp_trace(
    level_nmo: Path,
    waypoints: list[list[Any]],
    *,
    frames: int,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
    steer_from: int = 360,
    work_dir: Path | None = None,
) -> IvpRunResult:
    """Run level_nmo headless in libnmo + libivp with waypoint steering and collect ball + physics traces."""
    ballance_pkg = str(libnmo_root / "apps/ballance")
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.verify import harness

    nmo = Nmo(str(nmo_bin))
    base = harness.ensure(nmo)

    cleanup = False
    if work_dir is None:
        work_dir = Path(tempfile.mkdtemp(prefix="ballance-puzzle-ivp-"))
        cleanup = True
    else:
        work_dir.mkdir(parents=True, exist_ok=True)

    try:
        shutil.copyfile(level_nmo, work_dir / "Level_01.NMO")
        steer_csv = work_dir / "steer.csv"
        phys_csv = work_dir / "physics.csv"
        log_path = work_dir / "run.log"
        env = {**os.environ, "NMO_DATA_DIR": str(libnmo_root / "data")}

        cmd = [
            str(nmo_bin),
            "behavior",
            "run",
            "--physics",
            "ivp",
            "--write",
            str(work_dir),
            "--path",
            str(game_dir),
            "-n",
            str(frames),
            "--steer",
            f"{_steer_text(waypoints)}@{steer_from}",
            "--steer-object",
            "Ball_Wood,Ball_Stone,Ball_Paper",
            "--steer-log",
            str(steer_csv),
            "--physics-log",
            str(phys_csv),
            str(base),
        ]
        with log_path.open("wb") as log_f:
            proc = subprocess.run(cmd, cwd=game_dir, env=env, stdout=log_f, stderr=subprocess.STDOUT, check=False)

        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"IVP run failed (rc={proc.returncode}):\n{log_text[-1500:]}")

        events: list[tuple[int, str]] = []
        finished: int | None = None
        falls: list[int] = []
        for line in log_text.splitlines():
            m = EVENTS_RE.match(line)
            if m:
                fr, ev = int(m.group(1)), m.group(2)
                events.append((fr, ev))
                if ev == "Level_Finish" and finished is None:
                    finished = fr
                elif ev == "Ball Off":
                    falls.append(fr)

        ball_trace: list[tuple[int, str, float, float, float, int]] = []
        max_wp = 0
        if steer_csv.is_file():
            with steer_csv.open(encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    fr = int(row["frame"])
                    bname = row.get("object_name", row.get("object", row.get("ball", "")))
                    x, y, z = float(row["x"]), float(row["y"]), float(row["z"])
                    nxt = int(row["next"])
                    if nxt > max_wp:
                        max_wp = nxt
                    ball_trace.append((fr, bname, x, y, z, nxt))

        body_final: dict[str, tuple[float, float, float]] = {}
        if phys_csv.is_file():
            cutoff = finished if finished is not None else 10**9
            with phys_csv.open(encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    if int(row["frame"]) > cutoff:
                        continue
                    name = row.get("name", row.get("object", ""))
                    if name and "m12" in row and "m13" in row and "m14" in row:
                        body_final[name] = (float(row["m12"]), float(row["m13"]), float(row["m14"]))
                    elif name and "x" in row and "y" in row and "z" in row:
                        body_final[name] = (float(row["x"]), float(row["y"]), float(row["z"]))

        final_ball = None
        if ball_trace:
            cutoff = finished if finished is not None else 10**9
            before = [t for t in ball_trace if t[0] <= cutoff]
            _, bn, bx, by, bz, _ = (before[-1] if before else ball_trace[-1])
            final_ball = (bn, bx, by, bz)

        falls_before_finish = [fr for fr in falls if finished is None or fr < finished]
        return IvpRunResult(
            finished_frame=finished,
            falls=falls_before_finish,
            events=events,
            ball_trace=ball_trace,
            final_ball=final_ball,
            max_wp_reached=max_wp,
            total_wps=len(waypoints),
            body_final=body_final,
            run_log=log_text,
        )
    finally:
        if cleanup:
            shutil.rmtree(work_dir, ignore_errors=True)


def _push_b1_to_pit_prefix() -> list[list[Any]]:
    """Verified prefix: cross START_WOOD, START_APRON & P_Modul_29, push Box B1 out of H_THROAT into H_E -> H_SE -> H_S -> PIT_SOUTH (1/2)."""
    return [
        # 1. Cross Floor_Start (-56.47, 0) -> START_WOOD (-41.58, 0) -> START_APRON (-36.58, 0) -> P_Modul_29 -> H_W (-15, 0)
        [-47.0, 0.0],
        [-41.58, 0.0],
        [-36.58, 0.0],
        [-18.0, 0.0],
        [-15.0, 0.0, None, 15],
        # 2. Push Box B1 (+x) out of H_THROAT (-7.5, 0) cleanly into H_C/H_E seam ~(4.7, -3.0)
        [-12.5, 0.0, None, 25],
        [2.5, 0.0, None, 25],     # Parks Box B1 near (+4.7, -3.0)!
        [-1.0, 0.0, None, 15],
        # 3. Circle south hugging (-1.0, -8.8) -> (+15.5, -8.8) -> (+15.5, +7.5) -> (+5.5, +7.5) with zero B1 contact!
        [-1.0, -8.8],
        [15.5, -8.8],
        [15.5, 7.5],
        [5.5, 7.5, None, 20],
        # 4. Push B1 south (H_E -> H_SE) against H_SE's solid -z wall (auto-squares to z ~ -8.2!)
        [5.5, -3.5, None, 25],
        [7.5, 0.0],
        # 5. Circle east to H_SEE (+15.5, -8.0) and push B1 west (H_SE -> H_S) against H_S's flush -x wall!
        [15.5, 0.0],
        [15.5, -8.0, None, 20],
        [2.8, -8.0, None, 25],    # Presses B1 all the way flush against H_S's -x wall (-3.10 -> center -0.6)!
        [7.5, -8.0],
        # 6. Circle north to H_C (0, 0) and shove B1 south into bottom layer of 2-box stacked well (1/2)!
        [7.5, 0.0],
        [0.0, 0.0, None, 25],
        [0.0, -9.8, None, "rush"],
        [0.0, -5.0, None, 20],
    ]


def locksmith_witness_waypoints() -> list[list[Any]]:
    """Physical steering sequence executing the 62-step zero-cheese BFS witness of Locksmith Vault."""
    return [
        *_push_b1_to_pit_prefix(),
        # 7. Tip P_Modul_25 Drawbridge DB_FAN (P_CORR -> FAN_WELL) while STILL Wood (Paper cannot tip it!)
        [0.0, 0.0],
        [15.0, 0.0],
        [15.0, 15.0, None, 20],
        [26.0, 15.0, None, "rush"],  # Ram & tip upright P_Modul_25 DB_FAN east!
        [42.5, 15.0, None, 20],
        [15.0, 15.0],
        # 8. Transform Wood -> Paper at PAPER_ALCOVE (+22.5, +7.5)
        [15.0, 7.5],
        [22.5, 7.5, None, 50],      # TRAFO Wood -> Paper (+ Extra Life)!
        # 9. Cross lowered DB_FAN as Paper -> FAN_WELL (+42.5, +15) -> ride P_Modul_18 lift (+12) -> U_EAST!
        [15.0, 7.5],
        [15.0, 15.0],
        [42.5, 15.0, 14.2],         # Wait inside fan chimney until Paper rises above Y=14.2!
        [42.5, 22.5, None, 25],     # Land on U_EAST (Y=+12)
        # 10. Cross 4 P_Modul_41 Paper Slabs (-x) -> U_NORTH (+7.5, +22.5, Y=+12) -> TRAFO Paper -> Wood!
        [36.0, 22.5],
        [7.5, 22.5, None, 55],      # TRAFO Paper -> Wood (+ Extra Point)!
        # 11. Shove Box B2 (-z) off U_CHUTE (+7.5, +15, Y=+12) down 12-unit chute onto H_N (+7.5, +7.5, Y=0)!
        [7.5, 17.5, None, "rush"],
        [7.5, 12.2, None, "rush"],
        [7.5, 22.5, None, 15],
        # 12. One-way drop U_DROP (0, +22.5, Y=+12) -> H_DROP_LAND (0, +15, Y=0) -> H_NN (+7.5, +15)!
        [0.0, 22.5],
        [0.0, 15.0, None, 45],
        [7.5, 15.0, None, 50],
        [7.5, 12.2, None, 20],
        # 13. Push Box B2 south: H_N -> H_E -> H_SE (auto-squares against H_SE's solid -z wall!)
        [7.5, 7.5],
        [7.5, 0.0],
        [7.5, -3.5, None, 25],
        [7.5, 0.0],
        # 14. Circle east to H_SEE (+15, -8.0) -> push B2 west into H_S -> shove south into PIT_SOUTH (2/2 stacked!)
        [15.0, 0.0],
        [15.0, -7.2, None, 20],
        [3.9, -7.2, None, 25],
        [7.5, -7.2],
        [7.5, 0.0],
        [0.0, 0.0, None, 25],
        [0.0, -9.8, None, "rush"],  # B2 drops cleanly on top of B1 inside stacked 2-box well!
        [0.0, -5.0, None, 25],
        # 15. Cross completed 2-box stacked bridge -> STONE_ROOM (0, -21.8) -> TRAFO Wood -> Stone!
        [0.0, -21.8, None, 55],
        # 16. Return north -> H_S -> H_SE -> H_SEE -> SW_CORR1 -> SW_CORR2 -> SWITCH_COURT (+28.75, -26.5)!
        [0.0, -7.5],
        [15.0, -7.5],
        [15.0, -26.5],
        [28.75, -26.5, None, 20],
        # 17. Roll Ball_Stone (+z) onto P_Modul_37 Stone-only counterweight target pad (+28.75, -15.5) -> drops SB_GOAL!
        [28.75, -15.5, None, "rush"],
        [28.75, -15.5, None, 80],
        [28.75, -26.5, None, 20],
        # 18. Return to PAPER_ALCOVE (+22.5, +7.5) -> TRAFO Stone -> Paper!
        [15.0, -26.5],
        [15.0, 7.5],
        [22.5, 7.5, None, 55],      # TRAFO Stone -> Paper!
        # 19. Cross lowered SB_GOAL (H_EE -> GOAL_APPROACH) -> 3x P_Modul_41 -> CP_IN -> CP_1 (PC_TwoFlames) -> GOAL -> PE_Balloon_01!
        [15.0, 7.5],
        [15.0, 0.0, None, 20],
        [42.5, 0.0, None, 20],
        [42.5, -25.25],
        [42.5, -32.67],
        [42.5, -40.09],
        [42.5, -64.67],
    ]


def run_cheese_hunter(
    level_nmo: Path,
    *,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
) -> list[dict[str, Any]]:
    """Run 8 adversarial IVP cheese attacks against every physical gate in Locksmith Vault."""
    clear_throat_to_hc = [
        [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 15],
        [-12.5, 0.0, None, 25], [2.5, 0.0, None, 25], [0.0, 0.0, None, 15],
    ]
    witness = locksmith_witness_waypoints()
    # Index right after Ball_Stone leaves SWITCH_COURT and reaches SW_CORR2 (+15, -26.5) on the way back
    stone_after_switch = witness[:-9]

    attacks: list[tuple[str, list[list[Any]], int, Any]] = [
        (
            "cheese_jump_empty_pit",
            [
                # Push B1 out of H_THROAT to H_E, back up against H_C's solid +z wall (z=+1.25, max runway=12.50),
                # then RUSH full-speed south across EMPTY 6.8 stacked well PIT_SOUTH!
                *clear_throat_to_hc,
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            2600,
            lambda r: any(z < -18.2 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "cheese_jump_half_pit_1box",
            [
                # Push ONLY Box B1 into PIT_SOUTH (1/2 stacked -> top at y=-5.06), back up against H_C's
                # solid +z wall (z=+1.25, max runway=12.50), then RUSH full-speed south across 1-box well!
                *_push_b1_to_pit_prefix(),
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            3600,
            lambda r: any(z < -18.2 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "cheese_wood_tip_switch_bridge",
            [
                # Bypass PIT_SOUTH & STONE_ROOM completely: walk straight to SWITCH_COURT as Ball_Wood,
                # ram and park on P_Modul_37 target pad (+28.75, -15.5), then try crossing SB_GOAL (+x)!
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, -26.5], [28.75, -26.5, None, 20],
                [28.75, -15.5, None, "rush"], [28.75, -15.5, None, 120],
                [28.75, -26.5], [15.0, -26.5], [15.0, 0.0, None, 20],
                [42.5, 0.0, None, "rush"],
            ],
            4200,
            lambda r: any(x > 38.0 and z > -4.0 and z < 4.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "cheese_paper_tip_drawbridge",
            [
                # Transform Wood -> Paper BEFORE tipping DB_FAN (P_Modul_25), then sprint at DB_FAN as Ball_Paper!
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 7.5], [22.5, 7.5, None, 50],
                [15.0, 7.5], [15.0, 15.0, None, 20],
                [42.5, 15.0, None, "rush"],
            ],
            3400,
            lambda r: any(x > 38.0 and z > 11.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "cheese_smuggle_box_under_lintel",
            [
                # Push Box B1 into H_E -> H_EE -> H_NE, then ram B1 north against the 4.45 lintel into P_CORR!
                [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 15],
                [-12.5, 0.0, None, 25], [10.0, 0.0, None, 25],
                [7.5, 0.0], [7.5, -7.5], [15.0, -7.5, None, 20],
                [15.0, 13.5, None, "rush"],
            ],
            3000,
            lambda r: any(
                name.startswith("P_Box") and pos[2] > 12.0 and pos[1] < 6.0
                for name, pos in r.body_final.items()
            ),
        ),
        (
            "cheese_squeeze_past_throat_box",
            [
                # Try squeezing past Box B1 in 5.5-wide H_THROAT hugging +z wall (z=+2.6) without pushing B1 out!
                [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0],
                [-12.0, 2.6], [-7.5, 2.6], [-2.0, 2.6], [0.0, 0.0],
            ],
            2000,
            lambda r: (
                any(x > -2.5 for _, _, x, y, z, _ in r.ball_trace)
                and any(
                    name.startswith("P_Box") and pos[0] < -5.0 and pos[1] < 6.0
                    for name, pos in r.body_final.items()
                )
            ),
        ),
        (
            "cheese_wood_fan_lift",
            [
                # Tip DB_FAN as Ball_Wood, roll DIRECTLY into FAN_WELL (+42.5, +15) STILL AS Ball_Wood
                # (skipping PAPER_ALCOVE!) and wait inside P_Modul_18 fan shaft to verify Wood cannot lift!
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 15.0, None, 20],
                [26.0, 15.0, None, "rush"], [42.5, 15.0, 10.0], [42.5, 22.5],
            ],
            3200,
            lambda r: any(bn == "Ball_Wood" and y > 10.5 and z > 18.0 for _, bn, x, y, z, _ in r.ball_trace),
        ),
        (
            "cheese_stone_cross_goal_slabs",
            [
                # Execute full witness through lowering SB_GOAL as Ball_Stone, then SKIP PAPER_ALCOVE
                # and RUSH full-speed across SB_GOAL onto the final 3x P_Modul_41 Paper Slabs as Ball_Stone!
                *stone_after_switch,
                [15.0, 0.0, None, 20],
                [42.5, 0.0, None, 20],
                [42.5, -25.25, None, "rush"],
                [42.5, -40.09, None, "rush"],
            ],
            8500,
            lambda r: any(x > 38.0 and z < -23.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
    ]

    reports: list[dict[str, Any]] = []
    for name, wps, frames, breached_fn in attacks:
        res = run_ivp_trace(
            level_nmo, wps, frames=frames, nmo_bin=nmo_bin, game_dir=game_dir, libnmo_root=libnmo_root
        )
        breached = bool(breached_fn(res))
        reports.append(
            {
                "attack": name,
                "breached": breached,
                "falls": len(res.falls),
                "max_wp": f"{res.max_wp_reached}/{res.total_wps}",
                "final_ball": res.final_ball,
            }
        )
    return reports


def verify_esc_pause(
    level_nmo: Path,
    *,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
) -> bool:
    """Verify Gameplay_Events activates and ESC triggers 'Pause Level' after level entry."""
    ballance_pkg = str(libnmo_root / "apps/ballance")
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.verify import harness

    base = harness.ensure(Nmo(str(nmo_bin)))
    work_dir = Path(tempfile.mkdtemp(prefix="ballance-puzzle-esc-"))
    try:
        shutil.copyfile(level_nmo, work_dir / "Level_01.NMO")
        env = {**os.environ, "NMO_DATA_DIR": str(libnmo_root / "data")}
        proc = subprocess.run(
            [
                str(nmo_bin),
                "behavior",
                "run",
                "--physics",
                "ivp",
                "--write",
                str(work_dir),
                "--path",
                str(game_dir),
                "-n",
                "340",
                "--keys",
                "Esc@300-305",
                str(base),
            ],
            cwd=game_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        return proc.returncode == 0 and 'sends "Pause Level"' in proc.stdout
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Verify Locksmith Vault witness playthrough and cheese resistance in IVP.")
    parser.add_argument("--level", type=Path, required=True, help="Compiled Level_01.NMO to test")
    parser.add_argument(
        "--nmo",
        type=Path,
        default=Path(os.environ["NMO_BIN"]) if "NMO_BIN" in os.environ else None,
        help="Path to nmo CLI binary (or set NMO_BIN)",
    )
    parser.add_argument(
        "--game",
        type=Path,
        default=Path(os.environ["BALLANCE_GAME"]) if "BALLANCE_GAME" in os.environ else None,
        help="Path to Ballance game directory (or set BALLANCE_GAME)",
    )
    parser.add_argument(
        "--libnmo",
        type=Path,
        default=Path(os.environ["LIBNMO_ROOT"]) if "LIBNMO_ROOT" in os.environ else None,
        help="Path to libnmo repository root (or set LIBNMO_ROOT)",
    )
    parser.add_argument("--work-dir", type=Path, default=None, help="Optional directory to keep witness traces")
    parser.add_argument("--witness-only", action="store_true")
    parser.add_argument("--cheese-only", action="store_true")
    parser.add_argument("--frames", type=int, default=7500)
    args = parser.parse_args()

    if not (args.nmo and args.game and args.libnmo):
        parser.error("Provide --nmo, --game, --libnmo (or set NMO_BIN, BALLANCE_GAME, LIBNMO_ROOT)")

    exit_code = 0
    if not args.cheese_only:
        print("=== 1. RUNNING IVP WITNESS PLAYTHROUGH ===")
        witness_res = run_ivp_trace(
            args.level,
            locksmith_witness_waypoints(),
            frames=args.frames,
            nmo_bin=args.nmo,
            game_dir=args.game,
            libnmo_root=args.libnmo,
            work_dir=args.work_dir,
        )
        print(f"Finished frame : {witness_res.finished_frame}")
        print(f"Falls          : {witness_res.falls}")
        print(f"Events         : {witness_res.events}")
        print(f"Waypoints      : {witness_res.max_wp_reached}/{witness_res.total_wps}")
        print(f"Final ball     : {witness_res.final_ball}")
        for k in sorted(witness_res.body_final):
            if any(p in k for p in ("P_Box", "P_Ball_Stone", "Modul_25", "Modul_37")):
                print(f"  body {k:28s}: {witness_res.body_final[k]}")
        if witness_res.finished_frame is None or witness_res.falls:
            exit_code = 1
        esc_ok = verify_esc_pause(
            args.level, nmo_bin=args.nmo, game_dir=args.game, libnmo_root=args.libnmo
        )
        print(f"ESC pause menu : {'PASS (Pause Level fired)' if esc_ok else 'FAIL'}")
        if not esc_ok:
            exit_code = 1

    if not args.witness_only:
        print("\n=== 2. RUNNING AUTOMATED CHEESE HUNTER (8 ATTACKS) ===")
        cheese_reports = run_cheese_hunter(
            args.level, nmo_bin=args.nmo, game_dir=args.game, libnmo_root=args.libnmo
        )
        for rep in cheese_reports:
            status = "BREACHED!" if rep["breached"] else "BLOCKED (SAFE)"
            if rep["breached"]:
                exit_code = 1
            print(
                f"  [{status:14s}] {rep['attack']:32s} falls={rep['falls']} wp={rep['max_wp']} final={rep['final_ball']}"
            )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
