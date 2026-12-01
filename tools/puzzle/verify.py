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
        # 4. Push B1 south (H_E -> H_SE) against H_SE's solid -z wall (auto-squares to z ~ -7.8..-8.2!)
        [5.5, -3.8, None, 25],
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


def locksmith_sector1_waypoints() -> list[list[Any]]:
    """Verified Sector 1 steering: Floor_Start -> CP_1 (Wood -> Paper)."""
    return [
        *_push_b1_to_pit_prefix(),
        # 7. Tip P_Modul_25 Drawbridge DB_FAN (P_CORR -> FAN_WELL) while STILL Wood
        [0.0, 0.0],
        [15.0, 0.0],
        [15.0, 15.0, None, 20],
        [26.0, 15.0, None, "rush"],
        [42.5, 15.0, None, 20],
        [15.0, 15.0],
        # 8. Transform Wood -> Paper at PAPER_ALCOVE (+22.5, +7.5)
        [15.0, 7.5],
        [22.5, 7.5, None, 50],
        # 9. Cross lowered DB_FAN as Paper -> FAN_WELL (+42.5, +15) -> ride P_Modul_18 lift (+12) -> U_EAST!
        [15.0, 7.5],
        [15.0, 15.0],
        [42.5, 15.0, 14.2],
        [42.5, 22.5, None, 25],
        # 10. Cross 4x P_Modul_41 Paper Slabs (-x) -> U_NORTH (+7.5, +22.5, Y=+12) -> TRAFO Paper -> Wood!
        [36.0, 22.5],
        [7.5, 22.5, None, 55],
        # 11. Shove Box B2 (-z) off U_CHUTE (+7.5, +15, Y=+12) down 12-unit chute onto H_N (+7.5, +7.5, Y=0)!
        [7.5, 17.5, None, "rush"],
        [7.5, 12.2, None, "rush"],
        [7.5, 22.5, None, 15],
        # 12. One-way drop U_DROP (0, +22.5, Y=+12) -> H_DROP_LAND (0, +15, Y=0) -> H_NN (+7.5, +15)!
        [0.0, 22.5],
        [0.0, 15.0, None, 45],
        [7.2, 15.0, None, 50],
        [7.2, 12.2, None, 20],
        # 13. Push Box B2 south: H_N -> H_E -> H_SE (flush against H_SE -z wall!)
        [7.2, 7.5],
        [7.2, 0.0],
        [7.2, -5.0, None, 25],
        [7.5, 0.0],
        # 14. Circle east to H_SEE (+15, -8.0) -> push B2 west flush against H_S's -x wall -> shove south into PIT_SOUTH (2/2 stacked!)
        [15.0, 0.0],
        [15.0, -8.0, None, 20],
        [2.8, -8.0, None, 25],
        [7.5, -8.0],
        [7.5, 0.0],
        [0.0, 0.0, None, 25],
        [0.0, -9.8, None, "rush"],
        [0.0, -5.0, None, 25],
        # 15. Cross completed 2-box stacked bridge -> STONE_ROOM (0, -21.8) -> TRAFO Wood -> Stone!
        [0.0, -21.8, None, 55],
        # 16. Return north -> SWITCH_COURT (+28.75, -26.5) -> tip SB_GOAL as Ball_Stone!
        [0.0, -7.5],
        [15.0, -7.5],
        [15.0, -26.5],
        [28.75, -26.5, None, 20],
        [28.75, -15.5, None, "rush"],
        [28.75, -15.5, None, 80],
        [28.75, -26.5, None, 20],
        # 17. Return to PAPER_ALCOVE (+22.5, +7.5) -> TRAFO Stone -> Paper!
        [15.0, -26.5],
        [15.0, 7.5],
        [22.5, 7.5, None, 55],
        # 18. Cross lowered SB_GOAL -> 3x P_Modul_41 -> CP1_IN -> CP_1 (triggers Sector_02!)
        [15.0, 7.5],
        [15.0, 0.0, None, 20],
        [42.5, 0.0, None, 20],
        [42.5, -25.25],
        [42.5, -32.67],
    ]


def locksmith_sector2_waypoints() -> list[list[Any]]:
    """Sector 2 steering: CP_1 (Paper) -> Stone Courier -> CP_2 (Wood)."""
    return [
        # 1. Exit CP_1 south -> S2_HUB -> S2_FAN (50.0, -53.84) -> Paper lift (+12) -> S2_U_E -> 3x P_Modul_41 -> S2_U_W (Wood!)
        [42.5, -40.09],
        [42.5, -53.84],
        [50.0, -53.84, 14.2],
        [50.0, -61.34, None, 25],
        [44.0, -61.34],
        [20.0, -61.34, None, 55],  # TRAFO Paper -> Wood @S2_U_W!
        # 2. Shove Crate B3 (+z) off S2_U_CHUTE (20.0, -53.84) down chute onto S2_LAND (20.0, 0, -46.34)!
        [20.0, -56.5, None, "rush"],
        [20.0, -51.0, None, "rush"],
        [20.0, -61.34, None, 15],
        # 3. One-way drop S2_U_DROP (12.5, -61.34) -> S2_DROP_LAND (12.5, -53.84) -> S2_NW -> push B3 dead-center east to S2_HALL_N!
        [12.5, -61.34],
        [12.5, -53.84, None, 45],
        [12.5, -45.1, None, 25],
        [24.5, -46.34, None, 25],  # Angles (+x,-z) onto B3 -> pushes dead-square into S2_HALL_N!
        [20.0, -46.34],
        # 4. Circle north (S2_NNW -> S2_NN) -> push B3 ALL THE WAY south flush against S2_STAGE's solid -z wall (z ~ -62.09)!
        [20.0, -38.84],
        [27.2, -38.84, None, 20],
        [27.2, -57.5, None, 25],
        [27.5, -53.84],
        # 5. Cut south through S2_HALL_W -> S2_BALL_BACK lintel (never touching FB1!) and press B3 flush against S2_LANE_N's +x wall!
        [20.0, -53.84],
        [20.0, -61.0, None, 20],
        [31.5, -61.0, None, 25],   # Presses B3 dead-square against S2_LANE_N's flat +x wall (x=38.1 -> center 35.6)!
        [20.0, -61.0],
        # 6. Return north via S2_HALL_W -> S2_HALL_E and shove B3 straight south into PIT_S2 (1/1)!
        [20.0, -53.84],
        [35.5, -53.84, None, 25],
        [35.5, -66.8, None, "rush"],
        [35.5, -58.0, None, 20],
        # 7. NOW circle west behind FB1 (S2_BALL_NW -> S2_BALL_W) and roll FB1 dead-straight east into S2_LANE_N!
        [35.5, -53.84],
        [5.0, -53.84],
        [5.0, -61.1, None, 45],     # Settle at z=-61.1 (no southward overshoot!)
        [15.0, -61.25, None, 25],   # Push FB1 dead-center east along z=-61.34!
        [30.5, -61.25, None, 25],   # Stops FB1 right inside S2_LANE_N against x=38.1 wall!
        [20.0, -61.34],
        # 8. Return north via S2_HALL_W -> S2_HALL_E -> push FB1 across filled PIT_S2 & gently over steep one-way launch lip (z=-79.39)!
        [20.0, -53.84],
        [36.5, -53.84, None, 25],
        [35.8, -76.8, None, "rush"],   # Nudges FB1 over z=-79.39 lip while player stays safely on S2_SW_COURT (Y=0)!
        [35.5, -61.34, None, 100],     # Retreat north while gravity rockets FB1 down steep chute to slam SB_S2 (+1.000)!
        # 9. Return west via S2_STAGE -> S2_BALL_BACK -> gentle descending ramp -> S2_BR_W -> cross lowered SB_S2 -> P_Modul_29 -> CP_2!
        [20.0, -61.34],
        [20.0, -109.89, None, 20],
        [50.0, -109.89, None, 20],
        [71.58, -109.89],
        [79.0, -109.89],
    ]


def locksmith_sector3_waypoints() -> list[list[Any]]:
    """Sector 3 steering: CP_2 (Wood, Y=-4.5) -> Twin-Bridge Spire -> CP_3 (Stone, Y=-4.5)."""
    return [
        # 1. Exit CP_2 east -> S3_WOOD -> S3_APRON -> P_Modul_29 -> S3_W (118.0, -109.89)
        [86.42, -109.89],
        [96.42, -109.89],
        [118.0, -109.89, None, 15],
        # 2. Circle north S3_NW -> S3_N -> shove Crate B6 south into PIT_S3_A (1/1)!
        [118.0, -102.39],
        [125.5, -102.39, None, 25],
        [125.5, -112.2, None, "rush"],
        [125.5, -106.5, None, 20],
        # 3. Pre-tip Deck 0 drawbridge DB_S3_LOW (S3_E -> S3_FAN) while STILL Wood!
        [133.0, -109.89, None, 20],
        [144.0, -109.89, None, "rush"],
        [160.5, -109.89, None, 20],
        [133.0, -109.89],
        # 4. Cross filled PIT_S3_A -> S3_PAPER (125.5, -124.19) -> TRAFO Wood -> Paper!
        [125.5, -109.89],
        [125.5, -124.19, None, 55],
        # 5. Cross lowered DB_S3_LOW as Paper -> ride S3_FAN (+12 -> Y=+7.5) -> S3_U_E -> 3x P_Modul_41 -> S3_U_C (Stone!)
        [125.5, -109.89],
        [160.5, -109.89, 9.7],
        [160.5, -102.39, None, 25],
        [154.0, -102.39],
        [133.0, -102.39, None, 55],  # TRAFO Paper -> Stone @S3_U_C!
        # 6. Tip elevated Deck 1 drawbridge DB_S3_HIGH (+z) as Stone -> S3_U_N (133.0, 7.5, -74.89)!
        [133.0, -90.5, None, "rush"],
        [133.0, -74.89, None, 25],
        # 7. Shove Crate B5 (+x) off S3_U_CHUTE (140.5, 7.5, -74.89) down chute onto S3_ISLAND_LAND (148.0, -4.5, -74.89)!
        [138.0, -74.89, None, "rush"],
        [143.5, -74.89, None, "rush"],
        [133.0, -74.89, None, 15],
        # 8. Irreversible Stone drop S3_U_DROP (125.5, 7.5, -74.89) -> S3_ISLAND_W (125.5, -4.5, -67.39) -> push B5 east into PIT_S3_B!
        [125.5, -74.89],
        [125.5, -67.39, None, 45],
        [140.5, -67.39],
        [140.5, -74.89, None, 25],
        [150.5, -74.89, None, "rush"],
        [145.0, -74.89, None, 20],
        # 9. Cross filled PIT_S3_B as Stone -> S3_SW_COURT -> trip SB_S3_EXIT -> cross SB_S3_EXIT -> CP_3 (triggers Sector_04!)
        [162.3, -74.89, None, 20],
        [162.3, -62.5, None, "rush"],
        [162.3, -62.5, None, 80],
        [162.3, -74.89, None, 20],
        [148.0, -74.89],
        [148.0, -67.39],
        [148.0, -48.39, None, 20],
        [176.6, -48.39, None, 20],
        [176.6, -42.14],
        [176.6, -34.72],
    ]


def locksmith_sector4_waypoints() -> list[list[Any]]:
    """Sector 4 steering: CP_3 (Stone, Y=-4.5) -> Master Paradox -> PE_Balloon_01 (Paper, Y=-9.0)."""
    return [
        # 1. Exit CP_3 north as Stone -> S4_ENTRY -> S4_ENTRY_W -> S4_ENTRY_SW -> trip SB_S4_ENTRY -> S4_HALL_SE!
        [176.6, -27.30],
        [176.6, -16.05],
        [150.1, -16.05],
        [150.1, -2.30, None, 20],
        [162.5, -2.30, None, "rush"],
        [162.5, -2.30, None, 80],
        [150.1, -2.30],
        [150.1, -16.05],
        [176.6, -16.05, None, 20],
        [176.6, 11.45, None, 20],
        # 2. Walk S4_HALL_S -> S4_HALL_C -> shove Crate B7 west into PIT_S4 (1/1)!
        [169.1, 11.45],
        [169.1, 18.55, None, 35],
        [159.0, 18.95, None, "rush"],
        [165.0, 18.95, None, 20],
        # 3. Cross filled PIT_S4 as Stone -> pre-tip DB_S4 (-x) -> return to S4_PAPER (161.6, 26.45) -> TRAFO Stone -> Paper!
        [147.3, 18.95, None, 20],
        [136.0, 18.95, None, "rush"],
        [119.8, 18.95, None, 20],
        [161.6, 18.95],
        [161.6, 26.45, None, 55],
        # 4. Cross PIT_S4 & DB_S4 as Paper -> ride S4_FAN (+12 -> Y=+7.5) -> S4_U_W -> 3x P_Modul_41 -> S4_U_C (Wood!)
        [161.6, 18.95],
        [119.8, 18.95, 9.7],
        [119.8, 26.45, None, 25],
        [126.0, 26.45],
        [147.3, 26.45, None, 55],  # TRAFO Paper -> Wood @S4_U_C!
        # 5. Clear Crate B8 west into S4_U_POCKET from S4_U_NE!
        [154.8, 26.45],
        [154.8, 33.95, None, 20],
        [145.5, 33.95, None, 25],
        [147.3, 33.95, None, 20],
        # 6. Push Free P_Ball_Stone FB2 (+z) off S4_U_CHUTE (147.3, 41.45) down ball chute onto S4_SW_LAND (147.3, -4.5, 48.95)!
        [147.3, 39.2, None, "rush"],
        [147.3, 44.2, None, "rush"],
        [147.3, 33.95, None, 15],
        # 7. One-way drop S4_U_DROP (169.1, 7.5, 26.45) -> S4_HALL_C (169.1, -4.5, 18.95) -> cross P_Modul_29 as Wood -> launch FB2 west down steep chute!
        [154.8, 33.95],
        [154.8, 26.45],
        [169.1, 26.45],
        [169.1, 18.95, None, 45],
        [169.1, 11.45],
        [176.6, 11.45],
        [176.6, 27.37],
        [176.6, 48.95, None, 20],
        [154.8, 48.95, None, 20],
        [146.2, 48.95, None, "rush"],  # Gently nudge FB2 west over x=143.55 lip while player stays on S4_SW_LAND (Y=-4.5)!
        [154.8, 48.95, None, 100],     # Retreat east while gravity rockets FB2 down steep chute to slam SB_FINALE (+1.000)!
        # 8. Return south across P_Modul_29 as Wood -> S4_PAPER (Wood -> Paper) -> descending ramp -> SB_FINALE ->
        #    ride Finale P_Modul_18 Sky Lift (Y=-9.0 -> +3.0) -> 4x P_Modul_41 -> PE_Balloon_01!
        [176.6, 48.95],
        [176.6, 27.37],
        [176.6, 11.45],
        [161.6, 11.45],
        [161.6, 26.45, None, 55],  # TRAFO Wood -> Paper @S4_PAPER!
        [161.6, 18.95],
        [147.3, 18.95],
        [147.3, 35.20],
        [113.05, 35.20, None, 20],
        [113.05, 62.70, 5.2],      # Finale P_Modul_18 Paper sky-lift tower (-9.0 -> +3.0)!
        [113.05, 70.20, None, 25], # S4_SKY_LAND (+3.0)
        [106.0, 70.20],
        [81.80, 70.20],
        [57.22, 70.20],
    ]


def locksmith_witness_waypoints() -> list[list[Any]]:
    """Full 4-sector continuous zero-fall steering witness (START -> CP_1 -> CP_2 -> CP_3 -> PE_Balloon_01)."""
    return [
        *locksmith_sector1_waypoints(),
        *locksmith_sector2_waypoints(),
        *locksmith_sector3_waypoints(),
        *locksmith_sector4_waypoints(),
    ]


def _escaped_steep_chute(
    r: IvpRunResult,
    *,
    bottom_y: float,
    top_y: float,
    in_chute_fn: Any,
) -> bool:
    """True if player ball dove to the bottom of a one-way steep launch chute and then climbed back up."""
    hit_bottom = False
    for _, _, x, y, z, _ in r.ball_trace:
        if in_chute_fn(x, z) and y < bottom_y:
            hit_bottom = True
        elif hit_bottom and y > top_y:
            # Make sure it wasn't a respawn after Ball Off!
            if not r.falls:
                return True
    return False


def run_cheese_hunter(
    level_nmo: Path,
    *,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
    workers: int = 4,
) -> list[dict[str, Any]]:
    """Run 15 adversarial IVP cheese attacks against every physical gate across all 4 sectors."""
    from concurrent.futures import ThreadPoolExecutor

    ballance_pkg = str(libnmo_root / "apps/ballance")
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)
    from ballance.core.nmo import Nmo
    from ballance.verify import harness

    # Ensure cached harness exists before fanning out worker threads.
    harness.ensure(Nmo(str(nmo_bin)))

    clear_throat_to_hc = [
        [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 15],
        [-12.5, 0.0, None, 25], [2.5, 0.0, None, 25], [0.0, 0.0, None, 15],
    ]
    s1_w = locksmith_sector1_waypoints()
    s2_w = locksmith_sector2_waypoints()
    s3_w = locksmith_sector3_waypoints()
    s4_w = locksmith_sector4_waypoints()

    # Sector 1 prefix right after Ball_Stone leaves SWITCH_COURT on the way back
    stone_after_switch = s1_w[:-7]
    # Sector 2 prefix: arrived at CP_1 -> Wood @S2_U_W (index 6)
    s2_as_wood = s2_w[:6]
    # Sector 2 prefix: B3 filled PIT_S2 (index 26 = right after [35.5, -58.0, None, 20])
    s2_pit_filled = s2_w[:26]
    # Sector 3 prefix: B6 filled PIT_S3_A (index 7 = right after [125.5, -106.5, None, 20])
    s3_pit_a_filled = s3_w[:7]
    # Sector 3 prefix: tipped DB_S3_HIGH as Stone (index 20 = right after [133.0, -74.89, None, 25])
    s3_after_db_high = s3_w[:20]
    # Sector 4 prefix: triggered SB_S4_ENTRY as Stone -> S4_HALL_SE (index 10)
    s4_after_entry = s4_w[:10]
    # Sector 4 prefix: arrived at Deck 1 S4_U_C as Wood (index 24)
    s4_deck1_wood = s4_w[:24]
    # Sector 4 prefix: FB2 slammed SB_FINALE flat & player returned to S4_HALL_SE as Wood (index 45)
    s4_after_finale_switch_wood = s4_w[:45]

    attacks: list[tuple[str, list[list[Any]], int, Any]] = [
        # --- Sector 1 (8 attacks) ---
        (
            "s1_jump_empty_pit",
            [
                *clear_throat_to_hc,
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            2600,
            lambda r: any(z < -18.2 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s1_jump_half_pit_1box",
            [
                *_push_b1_to_pit_prefix(),
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            3600,
            lambda r: any(z < -18.2 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s1_wood_tip_switch_bridge_500f",
            [
                # Hard adversary: push continuously for 500 frames into SB_GOAL as Ball_Wood!
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, -26.5], [28.75, -26.5, None, 20],
                [28.75, -11.5, None, "rush"], [28.75, -11.5, None, 500],
                [28.75, -26.5], [15.0, -26.5], [15.0, 0.0, None, 20],
                [42.5, 0.0, None, "rush"],
            ],
            4600,
            lambda r: any(x > 38.0 and -4.0 < z < 4.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s1_paper_tip_drawbridge",
            [
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 7.5], [22.5, 7.5, None, 50],
                [15.0, 7.5], [15.0, 15.0, None, 20],
                [42.5, 15.0, None, "rush"],
            ],
            3400,
            lambda r: any(x > 38.0 and z > 11.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s1_smuggle_box_under_lintel",
            [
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
            "s1_squeeze_past_throat_box",
            [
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
            "s1_wood_fan_lift",
            [
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 15.0, None, 20],
                [26.0, 15.0, None, "rush"], [42.5, 15.0, 10.0], [42.5, 22.5],
            ],
            3200,
            lambda r: any(bn == "Ball_Wood" and y > 10.5 and z > 18.0 for _, bn, x, y, z, _ in r.ball_trace),
        ),
        (
            "s1_stone_cross_goal_slabs",
            [
                *stone_after_switch,
                [15.0, 0.0, None, 20],
                [42.5, 0.0, None, 20],
                [42.5, -25.25, None, "rush"],
                [42.5, -40.09, None, "rush"],
            ],
            7500,
            lambda r: any(x > 38.0 and z < -23.0 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        # --- Sector 2 (2 attacks) ---
        (
            "s2_jump_empty_pit",
            [
                # Skip pushing B3 down chute: drop as Wood, back up to S2_HALL_E's +z wall, rush south across empty PIT_S2!
                *s1_w,
                *s2_as_wood,
                [12.5, -61.34],
                [12.5, -53.84, None, 45],
                [35.0, -52.5, None, 35],
                [35.0, -76.0, None, "rush"],
            ],
            8200,
            lambda r: any(31.0 < x < 39.0 and z < -72.5 and y > -1.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s2_wood_dive_launch_chute",
            [
                # Fill PIT_S2 with B3, SKIP Free Stone Ball FB1, dive down steep one-way launch chute as Ball_Wood,
                # push SB_S2 for 200f, then rush back up to S2_SW_COURT (verifies Ball_Wood is permanently trapped!).
                *s1_w,
                *s2_pit_filled,
                [35.0, -94.0, None, "rush"],
                [35.0, -94.0, None, 200],
                [35.0, -61.34, None, "rush"],
                [35.0, -61.34, None, 250],
            ],
            9600,
            lambda r: (
                _escaped_steep_chute(r, bottom_y=-2.0, top_y=1.0, in_chute_fn=lambda x, z: 31.0 < x < 39.0 and z < -86.0)
                or any(x > 46.0 and z < -105.0 and y > -6.0 for _, _, x, y, z, _ in r.ball_trace)
            ),
        ),
        # --- Sector 3 (2 attacks) ---
        (
            "s3_paper_tip_lower_drawbridge",
            [
                # Fill PIT_S3_A, SKIP pre-tipping DB_S3_LOW, transform Wood -> Paper FIRST, then rush east into DB_S3_LOW!
                *s1_w,
                *s2_w,
                *s3_pit_a_filled,
                [125.5, -109.89],
                [125.5, -124.19, None, 55],
                [125.5, -109.89],
                [160.5, -109.89, None, "rush"],
            ],
            12000,
            lambda r: any(x > 156.0 and z < -105.0 and y > -6.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        (
            "s3_skip_b5_jump_pit_b",
            [
                # Tip DB_S3_HIGH as Stone, SKIP dropping Crate B5, drop to Switch Bastion, rush east across empty PIT_S3_B!
                *s1_w,
                *s2_w,
                *s3_after_db_high,
                [125.5, -74.89],
                [125.5, -67.39, None, 45],
                [140.5, -67.39],
                [139.0, -74.89, None, 35],
                [162.3, -74.89, None, "rush"],
            ],
            13200,
            lambda r: any(x > 159.0 and -80.0 < z < -70.0 and y > -6.0 for _, _, x, y, z, _ in r.ball_trace),
        ),
        # --- Sector 4 (3 attacks) ---
        (
            "s4_stone_cross_plates_to_finale",
            [
                # Cross SB_S4_ENTRY as Stone, SKIP Deck 1 & FB2, rush straight north across P_Modul_29 hanging plates as Stone!
                *s1_w,
                *s2_w,
                *s3_w,
                *s4_after_entry,
                [176.6, 27.37, None, "rush"],
                [176.6, 48.95, None, "rush"],
            ],
            14200,
            lambda r: any(bn == "Ball_Stone" and z > 45.0 and x > 170.0 and y > -6.0 for _, bn, x, y, z, _ in r.ball_trace),
        ),
        (
            "s4_wood_dive_finale_chute",
            [
                # Reach Deck 1 Wood, SKIP clearing B8 & dropping FB2, drop to Deck 0 -> cross P_Modul_29 as Wood ->
                # dive WEST down steep one-way finale chute onto SB_FINALE, hold 200f, try climbing back up!
                *s1_w,
                *s2_w,
                *s3_w,
                *s4_deck1_wood,
                [154.8, 26.45],
                [169.1, 26.45],
                [169.1, 18.95, None, 45],
                [169.1, 11.45],
                [176.6, 11.45],
                [176.6, 27.37],
                [176.6, 48.95, None, 20],
                [128.0, 48.95, None, "rush"],
                [128.0, 48.95, None, 200],
                [154.8, 48.95, None, "rush"],
                [154.8, 48.95, None, 250],
            ],
            17500,
            lambda r: (
                _escaped_steep_chute(r, bottom_y=-6.5, top_y=-3.0, in_chute_fn=lambda x, z: x < 136.0 and 44.0 < z < 54.0)
                or any(x < 118.0 and z > 58.0 and y > -10.5 for _, _, x, y, z, _ in r.ball_trace)
            ),
        ),
        (
            "s4_wood_finale_sky_lift",
            [
                # Launch FB2 to lower SB_FINALE, return across P_Modul_29 as Wood, SKIP S4_PAPER, cross SB_FINALE
                # as Ball_Wood into the Finale P_Modul_18 Sky-Lift tower (S4_FIN_N) and try to reach S4_SKY_LAND/GOAL!
                *s1_w,
                *s2_w,
                *s3_w,
                *s4_after_finale_switch_wood,
                [161.6, 11.45],
                [161.6, 18.95],
                [147.3, 18.95],
                [147.3, 35.20],
                [113.05, 35.20, None, 20],
                [113.05, 62.70, 5.2],
                [113.05, 70.20, None, "rush"],
                [81.80, 70.20, None, "rush"],
            ],
            19000,
            lambda r: any(bn == "Ball_Wood" and y > 1.0 and z > 66.0 for _, bn, x, y, z, _ in r.ball_trace),
        ),
    ]

    def _run_one(item: tuple[str, list[list[Any]], int, Any]) -> dict[str, Any]:
        name, wps, frames, breached_fn = item
        res = run_ivp_trace(
            level_nmo, wps, frames=frames, nmo_bin=nmo_bin, game_dir=game_dir, libnmo_root=libnmo_root
        )
        return {
            "attack": name,
            "breached": bool(breached_fn(res)),
            "falls": len(res.falls),
            "max_wp": f"{res.max_wp_reached}/{res.total_wps}",
            "final_ball": res.final_ball,
        }

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        reports = list(pool.map(_run_one, attacks))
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
    parser.add_argument("--frames", type=int, default=26000)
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
        cp_frames = sorted({f for f, ev in witness_res.events if ev == "Checkpoint reached"})
        last_cp = any(ev == "last Checkpoint reached" for _, ev in witness_res.events)
        print(f"Finished frame : {witness_res.finished_frame}")
        print(f"Checkpoints    : {cp_frames} (last_cp={last_cp})")
        print(f"Falls          : {witness_res.falls}")
        print(f"Waypoints      : {witness_res.max_wp_reached}/{witness_res.total_wps}")
        print(f"Final ball     : {witness_res.final_ball}")
        for k in sorted(witness_res.body_final):
            if any(p in k for p in ("P_Box", "P_Ball_Stone", "Modul_25", "Modul_37")):
                print(f"  body {k:28s}: {witness_res.body_final[k]}")
        if witness_res.finished_frame is None or witness_res.falls or len(cp_frames) < 3 or not last_cp:
            exit_code = 1
        esc_ok = verify_esc_pause(
            args.level, nmo_bin=args.nmo, game_dir=args.game, libnmo_root=args.libnmo
        )
        print(f"ESC pause menu : {'PASS (Pause Level fired)' if esc_ok else 'FAIL'}")
        if not esc_ok:
            exit_code = 1

    if not args.witness_only:
        print("\n=== 2. RUNNING AUTOMATED CHEESE HUNTER (15 MULTI-SECTOR ATTACKS) ===")
        cheese_reports = run_cheese_hunter(
            args.level, nmo_bin=args.nmo, game_dir=args.game, libnmo_root=args.libnmo
        )
        for rep in cheese_reports:
            status = "BREACHED!" if rep["breached"] else "BLOCKED (SAFE)"
            if rep["breached"]:
                exit_code = 1
            print(
                f"  [{status:14s}] {rep['attack']:34s} falls={rep['falls']} wp={rep['max_wp']} final={rep['final_ball']}"
            )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
