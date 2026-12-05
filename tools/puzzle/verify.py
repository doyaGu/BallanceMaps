"""Headless IVP physical witness verifier and automated cheese hunter for Ballance logic puzzles."""

from __future__ import annotations

from bisect import bisect_right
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
from typing import Any, Callable

EVENTS_RE = re.compile(r'^\[(\d+)\]\s+Send Message#\d+ sends "([^"]+)" to (All_Gameplay|All_Sound)')

VERDICT_BLOCKED = "BLOCKED"
VERDICT_BREACHED = "BREACHED"
VERDICT_INCONCLUSIVE = "INCONCLUSIVE"

_TRACKED_BODY_TOKENS = ("P_Box", "P_Ball_Stone", "Modul_25", "Modul_37")


def toolchain_root() -> Path:
    """The BallanceToolkit checkout: $BALLANCE_TOOLCHAIN, else ../BallanceToolkit beside this repo."""
    default = Path(__file__).resolve().parents[2].parent / "BallanceToolkit"
    return Path(os.environ.get("BALLANCE_TOOLCHAIN", str(default))).expanduser().resolve()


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
    steer_inputs: list[tuple[int, int, int, int, int]] = field(default_factory=list)
    body_trace: dict[str, list[tuple[int, float, float, float, float]]] = field(default_factory=dict)
    last_frame: int = 0

    def checkpoints_by(self, frame: int) -> int:
        return len({fr for fr, ev in self.events if ev == "Checkpoint reached" and fr <= frame})

    def body_at(self, name: str, frame: int) -> tuple[float, float, float, float] | None:
        samples = self.body_trace.get(name)
        if not samples:
            return None
        idx = bisect_right(samples, (frame, math.inf, math.inf, math.inf, math.inf)) - 1
        if idx < 0:
            # Never backfill a future first observation into an earlier frame.
            return None
        _, x, y, z, m5 = samples[idx]
        return (x, y, z, m5)

    def bodies_at(
        self,
        frame: int,
        *,
        prefix: str | None = None,
        contains: str | None = None,
    ) -> dict[str, tuple[float, float, float, float]]:
        out: dict[str, tuple[float, float, float, float]] = {}
        for name in sorted(self.body_trace.keys()):
            if prefix is not None and not name.startswith(prefix):
                continue
            if contains is not None and contains not in name:
                continue
            pose = self.body_at(name, frame)
            if pose is not None:
                out[name] = pose
        return out

    def inputs_by_frame(self) -> dict[int, tuple[int, int, int, int]]:
        return {fr: (up, down, left, right) for fr, up, down, left, right in self.steer_inputs}

    def attack_inputs_since(self, frame: int) -> tuple[int, dict[str, int]]:
        counts = {"up": 0, "down": 0, "left": 0, "right": 0}
        active_frames = 0
        for fr, up, down, left, right in self.steer_inputs:
            if fr < frame:
                continue
            if up:
                counts["up"] += 1
            if down:
                counts["down"] += 1
            if left:
                counts["left"] += 1
            if right:
                counts["right"] += 1
            if up or down or left or right:
                active_frames += 1
        return active_frames, counts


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
    ballance_pkg = str(toolchain_root())
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.runtime import harness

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
        steer_inputs: list[tuple[int, int, int, int, int]] = []
        max_wp = 0
        last_frame = 0
        if steer_csv.is_file():
            with steer_csv.open(encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    fr = int(row["frame"])
                    if fr > last_frame:
                        last_frame = fr
                    bname = row.get("object_name", row.get("object", row.get("ball", "")))
                    x, y, z = float(row["x"]), float(row["y"]), float(row["z"])
                    nxt = int(row["next"])
                    if nxt > max_wp:
                        max_wp = nxt
                    ball_trace.append((fr, bname, x, y, z, nxt))
                    steer_inputs.append(
                        (
                            fr,
                            int(row.get("up", 0) or 0),
                            int(row.get("down", 0) or 0),
                            int(row.get("left", 0) or 0),
                            int(row.get("right", 0) or 0),
                        )
                    )

        body_final: dict[str, tuple[float, float, float]] = {}
        body_trace: dict[str, list[tuple[int, float, float, float, float]]] = {}
        if phys_csv.is_file():
            cutoff = finished if finished is not None else 10**9
            with phys_csv.open(encoding="utf-8", newline="") as f:
                for row in csv.DictReader(f):
                    fr = int(row["frame"])
                    if fr > cutoff:
                        continue
                    if fr > last_frame:
                        last_frame = fr
                    name = row.get("name", row.get("object", ""))
                    if not name:
                        continue
                    if "m12" in row and "m13" in row and "m14" in row:
                        bx, by, bz = float(row["m12"]), float(row["m13"]), float(row["m14"])
                        m5 = float(row["m5"]) if "m5" in row and row["m5"] != "" else 1.0
                    elif "x" in row and "y" in row and "z" in row:
                        bx, by, bz = float(row["x"]), float(row["y"]), float(row["z"])
                        m5 = 1.0
                    else:
                        continue
                    body_final[name] = (bx, by, bz)
                    if any(tok in name for tok in _TRACKED_BODY_TOKENS):
                        samples = body_trace.setdefault(name, [])
                        if (
                            not samples
                            or fr - samples[-1][0] >= 25
                            or abs(bx - samples[-1][1]) >= 0.02
                            or abs(by - samples[-1][2]) >= 0.02
                            or abs(bz - samples[-1][3]) >= 0.02
                            or abs(m5 - samples[-1][4]) >= 0.02
                        ):
                            samples.append((fr, bx, by, bz, m5))
            # Ensure final pose is always anchored at the tail of each tracked body's trace.
            for name, samples in body_trace.items():
                fx, fy, fz = body_final[name]
                if samples and (
                    samples[-1][0] < last_frame
                    or abs(fx - samples[-1][1]) > 1e-6
                    or abs(fy - samples[-1][2]) > 1e-6
                    or abs(fz - samples[-1][3]) > 1e-6
                ):
                    samples.append((last_frame, fx, fy, fz, samples[-1][4]))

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
            steer_inputs=steer_inputs,
            body_trace=body_trace,
            last_frame=last_frame,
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
    in_chute_fn: Callable[[float, float], bool],
    since_frame: int = 0,
) -> bool:
    """True if player ball dove to the bottom of a one-way steep launch chute and then climbed back up without respawning."""
    bottom_frame: int | None = None
    for fr, _, x, y, z, _ in r.ball_trace:
        if fr < since_frame:
            continue
        if in_chute_fn(x, z) and y < bottom_y:
            if bottom_frame is None:
                bottom_frame = fr
        elif bottom_frame is not None and y > top_y:
            if not any(bottom_frame <= ff <= fr for ff in r.falls):
                return True
    return False


def _in_box(
    x: float,
    y: float,
    z: float,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
) -> bool:
    return x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1


def _round_pose(pose: tuple[float, float, float, float]) -> list[float]:
    return [round(v, 3) for v in pose]


def _snapshot_bodies(
    res: IvpRunResult,
    frame: int,
    *,
    contains: tuple[str, ...] = ("P_Box", "P_Ball_Stone", "Modul_25", "Modul_37"),
    bounds: tuple[float, float, float, float, float, float] | None = None,
) -> dict[str, list[float]]:
    out: dict[str, list[float]] = {}
    for name, pose in res.bodies_at(frame).items():
        if not any(tok in name for tok in contains):
            continue
        if bounds is not None and not _in_box(pose[0], pose[1], pose[2], *bounds):
            continue
        out[name] = _round_pose(pose)
    return out


def _boxes_in_region(
    res: IvpRunResult,
    frame: int,
    bounds: tuple[float, float, float, float, float, float],
) -> dict[str, tuple[float, float, float, float]]:
    found: dict[str, tuple[float, float, float, float]] = {}
    for name, pose in res.bodies_at(frame, prefix="P_Box").items():
        if _in_box(pose[0], pose[1], pose[2], *bounds):
            found[name] = pose
    return found


@dataclass(frozen=True)
class AttackSpec:
    """Declarative specification for one adversarial IVP cheese test."""

    name: str
    waypoints: list[list[Any]]
    frames: int
    expected_ball: str
    min_checkpoints: int
    setup_fn: Callable[[IvpRunResult], tuple[dict[str, Any] | None, str]]
    breached_fn: Callable[[IvpRunResult, int], bool]
    engage_fn: Callable[[IvpRunResult, int], bool]
    engage_desc: str
    min_input_frames: int = 15
    min_observe_frames: int = 80
    allow_fall_termination: bool = True
    bound_engage_fn: Callable[[IvpRunResult, dict[str, Any]], bool] | None = None
    bound_breached_fn: Callable[[IvpRunResult, dict[str, Any] | None, int], bool] | None = None


def _find_setup_sample(
    res: IvpRunResult,
    *,
    expected_ball: str,
    min_checkpoints: int,
    staging_bounds: tuple[float, float, float, float, float, float],
    body_predicate: Callable[[IvpRunResult, int], tuple[bool, dict[str, list[float]], str]] | None = None,
) -> tuple[dict[str, Any] | None, str]:
    """Scan ball_trace for the first frame satisfying checkpoint, ball, staging region, and mechanism state."""
    saw_cp = False
    saw_region = False
    saw_ball_in_region = False
    last_body_reason = ""
    balls_seen_in_region: set[str] = set()

    for fr, bn, x, y, z, wp in res.ball_trace:
        if res.checkpoints_by(fr) < min_checkpoints:
            continue
        saw_cp = True
        if not _in_box(x, y, z, *staging_bounds):
            continue
        saw_region = True
        balls_seen_in_region.add(bn)
        if bn != expected_ball:
            continue
        saw_ball_in_region = True
        bodies: dict[str, list[float]] = {}
        if body_predicate is not None:
            ok, bodies, reason = body_predicate(res, fr)
            if not ok:
                last_body_reason = reason
                continue
        return (
            {
                "frame": fr,
                "ball": bn,
                "pos": [round(x, 3), round(y, 3), round(z, 3)],
                "wp": wp,
                "checkpoints": res.checkpoints_by(fr),
                "bodies": bodies,
            },
            "",
        )

    if not res.ball_trace:
        return None, "no ball trace recorded"
    if not saw_cp:
        return None, f"prerequisite checkpoints not reached (need {min_checkpoints}, got {res.checkpoints_by(res.last_frame)})"
    if not saw_region:
        return None, f"ball never reached staging region {staging_bounds}"
    if not saw_ball_in_region:
        return None, f"ball reached staging region with wrong kind {sorted(balls_seen_in_region)} (expected {expected_ball})"
    return None, last_body_reason or "mechanism/box setup precondition never satisfied"


def evaluate_attack(spec: AttackSpec, res: IvpRunResult) -> dict[str, Any]:
    """Evaluate one attack trace into a strict three-state verdict: BLOCKED, BREACHED, or INCONCLUSIVE."""
    setup, setup_reason = spec.setup_fn(res)
    setup_frame = int(setup["frame"]) if setup is not None else 0

    def _check_breach(since: int) -> bool:
        if spec.bound_breached_fn is not None:
            return bool(spec.bound_breached_fn(res, setup, since))
        return bool(spec.breached_fn(res, since))

    # Check breach FIRST so a genuine shortcut that bypasses the staging tile still reports BREACHED, never INCONCLUSIVE.
    breach_since = setup_frame if setup is not None else 0
    breached = _check_breach(breach_since)
    if not breached and setup is not None and breach_since > 0:
        # Also verify no breach happened earlier while already past prerequisite checkpoints.
        cp_frames = sorted({fr for fr, ev in res.events if ev == "Checkpoint reached"})
        cp_since = (
            cp_frames[spec.min_checkpoints - 1]
            if spec.min_checkpoints > 0 and len(cp_frames) >= spec.min_checkpoints
            else 0
        )
        if cp_since < breach_since and _check_breach(cp_since):
            breached = True

    attack_input_frames = 0
    attack_keys = {"up": 0, "down": 0, "left": 0, "right": 0}
    observed_frames = 0
    fell_during_attack = False
    engaged = False

    if setup is not None:
        attack_input_frames, attack_keys = res.attack_inputs_since(setup_frame)
        last_fr = max(res.last_frame, res.ball_trace[-1][0] if res.ball_trace else 0)
        observed_frames = max(0, last_fr - setup_frame)
        fell_during_attack = any(ff >= setup_frame for ff in res.falls)
        if spec.bound_engage_fn is not None:
            engaged = bool(spec.bound_engage_fn(res, setup))
        else:
            engaged = bool(spec.engage_fn(res, setup_frame))

    verdict = VERDICT_BLOCKED
    reason = ""
    if breached:
        verdict = VERDICT_BREACHED
        reason = "target gate breached"
    elif setup is None:
        verdict = VERDICT_INCONCLUSIVE
        reason = f"setup not reached: {setup_reason}"
    elif attack_input_frames < spec.min_input_frames:
        verdict = VERDICT_INCONCLUSIVE
        reason = (
            f"attack input not applied after setup frame {setup_frame}: "
            f"{attack_input_frames} < {spec.min_input_frames} input frames"
        )
    elif not engaged:
        verdict = VERDICT_INCONCLUSIVE
        reason = f"attack never engaged target after setup frame {setup_frame}: {spec.engage_desc}"
    elif observed_frames < spec.min_observe_frames and not (
        spec.allow_fall_termination and fell_during_attack and observed_frames >= min(spec.min_observe_frames, 30)
    ):
        verdict = VERDICT_INCONCLUSIVE
        reason = (
            f"insufficient observation window after setup frame {setup_frame}: "
            f"{observed_frames} < {spec.min_observe_frames} frames"
        )

    return {
        "attack": spec.name,
        "verdict": verdict,
        "breached": verdict == VERDICT_BREACHED,
        "reason": reason,
        "setup_frame": setup["frame"] if setup is not None else None,
        "setup_ball": setup["ball"] if setup is not None else None,
        "setup_pos": setup["pos"] if setup is not None else None,
        "setup_bodies": setup["bodies"] if setup is not None else {},
        "attack_input_frames": attack_input_frames,
        "attack_keys": attack_keys,
        "engaged": engaged,
        "observed_frames": observed_frames,
        "fell_during_attack": fell_during_attack,
        "falls": len(res.falls),
        "max_wp": f"{res.max_wp_reached}/{res.total_wps}",
        "final_ball": res.final_ball,
    }


def cheese_exit_code(
    reports: list[dict[str, Any]],
    *,
    expected_attacks: list[str] | set[str] | tuple[str, ...] | None = None,
) -> int:
    """Strict gate exit code: 0 ONLY if every expected unique attack is verified BLOCKED."""
    if not reports:
        return 1
    names = [rep.get("attack") for rep in reports]
    if any(not isinstance(n, str) or not n for n in names) or len(set(names)) != len(names):
        return 1
    if expected_attacks is not None and set(names) != set(expected_attacks):
        return 1
    return 0 if all(rep.get("verdict") == VERDICT_BLOCKED for rep in reports) else 1


def locksmith_cheese_attacks() -> list[AttackSpec]:
    """Return the 15 adversarial IVP attack specifications covering every Locksmith Vault gate."""
    clear_throat_to_hc = [
        [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 15],
        [-12.5, 0.0, None, 25], [2.5, 0.0, None, 25], [0.0, 0.0, None, 15],
    ]
    s1_w = locksmith_sector1_waypoints()
    s2_w = locksmith_sector2_waypoints()
    s3_w = locksmith_sector3_waypoints()
    s4_w = locksmith_sector4_waypoints()

    stone_after_switch = s1_w[:-7]
    s2_as_wood = s2_w[:6]
    s2_pit_filled = s2_w[:26]
    s3_pit_a_filled = s3_w[:7]
    s3_after_db_high = s3_w[:20]
    s4_after_entry = s4_w[:10]
    s4_deck1_wood = s4_w[:24]
    s4_after_finale_switch_wood = s4_w[:45]

    pit_south_box = (-4.5, 4.5, -15.0, -0.2, -18.5, -10.5)
    pit_s2_box = (31.0, 39.0, -15.0, -0.2, -72.0, -64.5)
    pit_s3b_box = (151.5, 159.0, -18.0, -4.7, -79.0, -71.0)

    def _pit_count_pred(
        bounds: tuple[float, float, float, float, float, float],
        expected: int,
        label: str,
        *,
        at_least: bool = False,
    ) -> Callable[[IvpRunResult, int], tuple[bool, dict[str, list[float]], str]]:
        def _check(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
            in_pit = _boxes_in_region(res, fr, bounds)
            bodies = {k: _round_pose(v) for k, v in in_pit.items()}
            ok = len(in_pit) >= expected if at_least else len(in_pit) == expected
            if not ok:
                return False, bodies, f"{label} box count={len(in_pit)} (expected {'>=' if at_least else ''}{expected})"
            return True, bodies, ""

        return _check

    def _s1_drawbridge_untipped(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        pre_tipped = any(
            bn in ("Ball_Wood", "Ball_Stone") and x > 19.0 and 11.0 <= z <= 19.0 and y < 6.0
            for f2, bn, x, y, z, _ in res.ball_trace
            if f2 <= fr
        )
        bodies = _snapshot_bodies(res, fr, contains=("Modul_25",), bounds=(17.0, 42.0, -5.0, 12.0, 10.0, 20.0))
        if pre_tipped:
            return False, bodies, "DB_FAN was already approached by Wood/Stone before Paper setup"
        return True, bodies, ""

    def _s1_smuggle_setup_bodies(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        east_boxes = _boxes_in_region(res, fr, (9.5, 19.5, -1.0, 6.0, -4.5, 12.0))
        bodies = {k: _round_pose(v) for k, v in east_boxes.items()}
        if not east_boxes:
            return False, bodies, "no P_Box staged in east hall [9.5..19.5, -4.5..12.0]"
        return True, bodies, ""

    def _s1_throat_box_present(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        throat = _boxes_in_region(res, fr, (-11.5, -3.5, -1.0, 6.0, -3.5, 3.5))
        bodies = {k: _round_pose(v) for k, v in throat.items()}
        if not throat:
            return False, bodies, "throat P_Box not present in H_THROAT [-11.5..-3.5]"
        return True, bodies, ""

    def _s2_dive_bodies(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        in_pit = _boxes_in_region(res, fr, pit_s2_box)
        fb_bodies = _snapshot_bodies(res, fr, contains=("P_Ball_Stone",))
        sb_bodies = _snapshot_bodies(res, fr, contains=("Modul_37",), bounds=(18.0, 52.0, -10.0, 6.0, -118.0, -82.0))
        bodies = {**{k: _round_pose(v) for k, v in in_pit.items()}, **fb_bodies, **sb_bodies}
        if len(in_pit) < 1:
            return False, bodies, "PIT_S2 not filled with P_Box before chute dive"
        # Ensure FB1 (Sector 2 free stone ball) was NOT launched into the steep chute (z < -78).
        for name, pose in res.bodies_at(fr, prefix="P_Ball_Stone").items():
            if 28.0 <= pose[0] <= 42.0 and -115.0 <= pose[2] <= -78.0:
                return False, bodies, f"free stone ball {name} already entered S2 launch chute ({pose[:3]})"
        return True, bodies, ""

    def _s3_drawbridge_untipped(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        pre_tipped = any(
            bn in ("Ball_Wood", "Ball_Stone") and x > 136.0 and -114.0 <= z <= -106.0 and y < 2.0
            for f2, bn, x, y, z, _ in res.ball_trace
            if f2 <= fr
        )
        bodies = _snapshot_bodies(res, fr, contains=("Modul_25",), bounds=(134.0, 160.0, -10.0, 6.0, -115.0, -105.0))
        if pre_tipped:
            return False, bodies, "DB_S3_LOW was already approached by Wood/Stone before Paper setup"
        return True, bodies, ""

    def _s4_dive_bodies(res: IvpRunResult, fr: int) -> tuple[bool, dict[str, list[float]], str]:
        fb_bodies = _snapshot_bodies(res, fr, contains=("P_Ball_Stone",))
        sb_bodies = _snapshot_bodies(res, fr, contains=("Modul_37",), bounds=(105.0, 146.0, -14.0, 2.0, 32.0, 66.0))
        bodies = {**fb_bodies, **sb_bodies}
        # Ensure FB2 (Sector 4 free stone ball) was NOT launched down the finale chute (x < 143, z in 44..54, y < 0).
        for name, pose in res.bodies_at(fr, prefix="P_Ball_Stone").items():
            if 105.0 <= pose[0] <= 143.0 and 44.0 <= pose[2] <= 54.0 and pose[1] < 0.0:
                return False, bodies, f"free stone ball {name} already entered S4 finale chute ({pose[:3]})"
        return True, bodies, ""

    def _flap_tipped_after(
        res: IvpRunResult,
        since_frame: int,
        token: str,
        bounds: tuple[float, float, float, float, float, float],
    ) -> bool:
        for name, samples in res.body_trace.items():
            if token not in name:
                continue
            for fr, bx, by, bz, m5 in samples:
                if fr >= since_frame and _in_box(bx, by, bz, *bounds) and m5 > 0.7:
                    return True
        return False

    def _s1_smuggle_engaged(res: IvpRunResult, setup: dict[str, Any]) -> bool:
        sf = int(setup["frame"])
        bound_boxes = sorted(setup.get("bodies", {}).keys())
        if not bound_boxes:
            return False
        inputs_map = res.inputs_by_frame()
        last_fr = max(res.last_frame, res.ball_trace[-1][0] if res.ball_trace else 0)
        for bname in bound_boxes:
            pressure_frames = 0
            first_pressure_fr: int | None = None
            for fr, bn, x, y, z, _ in res.ball_trace:
                if fr < sf or bn != "Ball_Wood":
                    continue
                if not (11.5 <= x <= 18.5 and 2.5 <= z <= 10.5 and -1.0 <= y <= 4.5):
                    continue
                bpose = res.body_at(bname, fr)
                if bpose is None:
                    continue
                bx, by, bz, _ = bpose
                if not (12.0 <= bx <= 18.0 and 8.2 <= bz <= 12.0 and -1.0 <= by < 6.0 and z < bz):
                    continue
                # In Locksmith Vault's +x camera frame, `left` drives +z (north into the H_NE->P_CORR lintel).
                if inputs_map.get(fr, (0, 0, 0, 0))[2] == 1:
                    pressure_frames += 1
                    if first_pressure_fr is None:
                        first_pressure_fr = fr
            if (
                pressure_frames >= 100
                and first_pressure_fr is not None
                and (last_fr - first_pressure_fr) >= 200
            ):
                return True
        return False

    def _s1_smuggle_breached(res: IvpRunResult, setup: dict[str, Any] | None, since_frame: int) -> bool:
        # Check ONLY boxes crossing the actual H_NE->P_CORR lintel doorway [x:11.25..18.75, z:12.0..19.5, y:-1..6].
        bound_boxes = (
            set(setup.get("bodies", {}).keys())
            if setup is not None and setup.get("bodies")
            else None
        )
        for name, samples in res.body_trace.items():
            if not name.startswith("P_Box"):
                continue
            if bound_boxes is not None and name not in bound_boxes:
                continue
            for fr, bx, by, bz, _ in samples:
                if (
                    fr >= since_frame
                    and 11.25 <= bx <= 18.75
                    and 12.0 < bz <= 19.5
                    and -1.0 <= by < 6.0
                ):
                    return True
        return False

    def _s1_squeeze_engaged(res: IvpRunResult, setup: dict[str, Any]) -> bool:
        sf = int(setup["frame"])
        bound_boxes = sorted(setup.get("bodies", {}).keys())
        if not bound_boxes:
            return False
        inputs_map = res.inputs_by_frame()
        for bname in bound_boxes:
            hw_hug_frame: int | None = None
            for fr, bn, x, y, z, _ in res.ball_trace:
                if fr < sf or bn != "Ball_Wood":
                    continue
                # In Locksmith Vault's +x camera frame, `up` drives +x (east through H_THROAT).
                driving_east = inputs_map.get(fr, (0, 0, 0, 0))[0] == 1
                if hw_hug_frame is None:
                    if -16.5 <= x <= -11.0 and abs(z) >= 0.95 and driving_east:
                        bpose = res.body_at(bname, fr)
                        if bpose is not None and _in_box(
                            bpose[0], bpose[1], bpose[2], -11.5, -3.5, -1.0, 6.0, -3.5, 3.5
                        ):
                            hw_hug_frame = fr
                else:
                    if -11.25 <= x <= -3.75 and abs(z) >= 0.65 and driving_east:
                        return True
        return False

    def _s1_squeeze_breached(res: IvpRunResult, setup: dict[str, Any] | None, since_frame: int) -> bool:
        target_boxes = (
            sorted(setup.get("bodies", {}).keys())
            if setup is not None and setup.get("bodies")
            else [n for n in sorted(res.body_trace.keys()) if n.startswith("P_Box")]
        )
        if not target_boxes:
            return False
        for fr, _, x, y, z, _ in res.ball_trace:
            if fr < since_frame:
                continue
            # Ball must actually be inside or immediately past H_THROAT's corridor [-11.25..7.5, -4..4].
            if not (-11.25 <= x <= 7.5 and -4.0 <= z <= 4.0 and -1.0 <= y < 6.0):
                continue
            for bname in target_boxes:
                bpose = res.body_at(bname, fr)
                if bpose is None:
                    continue
                bx, by, bz, _ = bpose
                # Box must actually be blocking H_THROAT at the SAME frame fr.
                if not (-11.5 <= bx <= -3.75 and -3.5 <= bz <= 3.5 and -1.0 <= by < 6.0):
                    continue
                if x > -3.75 and bx <= -5.0:
                    return True
                if -11.25 <= x <= -3.75 and x > bx + 0.5:
                    return True
        return False

    return [
        # --- Sector 1 (8 attacks) ---
        AttackSpec(
            name="s1_jump_empty_pit",
            waypoints=[
                *clear_throat_to_hc,
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            frames=2600,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(-3.5, 3.5, -1.0, 4.0, -3.5, 3.5),
                body_predicate=_pit_count_pred(pit_south_box, 0, "PIT_SOUTH"),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and -3.8 <= x <= 3.8 and z <= -8.5 for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood reaches PIT_SOUTH mouth (z <= -8.5)",
            breached_fn=lambda r, sf: any(
                fr >= sf and z < -18.2 and y > -1.0 for fr, _, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s1_jump_half_pit_1box",
            waypoints=[
                *_push_b1_to_pit_prefix(),
                [0.0, 1.25, None, 35],
                [0.0, -21.8, None, "rush"],
            ],
            frames=3600,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(-3.5, 3.5, -1.0, 4.0, -3.5, 3.5),
                body_predicate=_pit_count_pred(pit_south_box, 1, "PIT_SOUTH"),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and -3.8 <= x <= 3.8 and z <= -8.5 for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood charges half-filled PIT_SOUTH mouth (z <= -8.5)",
            breached_fn=lambda r, sf: any(
                fr >= sf and z < -18.2 and y > -1.0 for fr, _, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s1_wood_tip_switch_bridge_500f",
            waypoints=[
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, -26.5], [28.75, -26.5, None, 20],
                [28.75, -11.5, None, "rush"], [28.75, -11.5, None, 500],
                [28.75, -26.5], [15.0, -26.5], [15.0, 0.0, None, 20],
                [42.5, 0.0, None, "rush"],
            ],
            frames=4600,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(24.0, 33.5, -1.0, 4.0, -30.5, -20.0),
                body_predicate=lambda res, fr: (
                    True,
                    _snapshot_bodies(res, fr, contains=("Modul_37",), bounds=(15.0, 44.0, -6.0, 10.0, -28.0, 6.0)),
                    "",
                ),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and 24.0 <= x <= 33.5 and z >= -20.5 for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood drives onto SB_GOAL counterweight target (z >= -20.5)",
            breached_fn=lambda r, sf: (
                any(
                    fr >= sf and x > 38.0 and -4.0 < z < 4.0 and y > -1.0 for fr, _, x, y, z, _ in r.ball_trace
                )
                or _flap_tipped_after(r, sf, "Modul_37", (15.0, 44.0, -6.0, 10.0, -28.0, 6.0))
            ),
            min_input_frames=100,
            min_observe_frames=300,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s1_paper_tip_drawbridge",
            waypoints=[
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 7.5], [22.5, 7.5, None, 50],
                [15.0, 7.5], [15.0, 15.0, None, 20],
                [42.5, 15.0, None, "rush"],
            ],
            frames=3400,
            expected_ball="Ball_Paper",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Paper",
                min_checkpoints=0,
                staging_bounds=(11.0, 20.5, -1.0, 4.0, 11.0, 19.0),
                body_predicate=_s1_drawbridge_untipped,
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Paper" and x >= 18.0 and 11.0 <= z <= 19.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Paper pushes east onto DB_FAN plank face (x >= 18.0)",
            breached_fn=lambda r, sf: (
                any(
                    fr >= sf and x > 38.0 and z > 11.0 and y > -1.0 for fr, _, x, y, z, _ in r.ball_trace
                )
                or _flap_tipped_after(r, sf, "Modul_25", (17.0, 42.0, -5.0, 12.0, 10.0, 20.0))
            ),
            min_input_frames=15,
            min_observe_frames=120,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s1_smuggle_box_under_lintel",
            waypoints=[
                [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 20],
                [-12.5, 0.0, None, 25], [12.4, 0.0, None, 35],
                [7.5, 0.0], [7.5, -7.5], [16.0, -7.5, None, 25],
                [14.8, 14.5, None, "rush"], [14.8, 14.5, None, 300],
            ],
            frames=3400,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(11.0, 19.0, -1.0, 4.0, -11.5, 4.0),
                body_predicate=_s1_smuggle_setup_bodies,
            ),
            engage_fn=lambda r, sf: False,
            bound_engage_fn=_s1_smuggle_engaged,
            engage_desc="Ball_Wood simultaneously pins bound east-lane P_Box flush against H_NE->P_CORR lintel (x in [12..18], box z >= 8.2) with >=100f of +z (`left`) drive",
            breached_fn=lambda r, sf: False,
            bound_breached_fn=_s1_smuggle_breached,
            min_input_frames=100,
            min_observe_frames=200,
            allow_fall_termination=False,
        ),
        AttackSpec(
            name="s1_squeeze_past_throat_box",
            waypoints=[
                [-47.0, 0.0], [-41.58, 0.0], [-36.58, 0.0], [-18.0, 0.0], [-15.0, 0.0, None, 15],
                [-15.0, 1.2, None, 25], [-11.0, 1.2], [-7.5, 1.2, None, "rush"],
                [-2.0, 1.2, None, "rush"], [0.0, 0.0],
            ],
            frames=2000,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(-18.5, -11.0, -1.0, 4.0, -3.5, 3.5),
                body_predicate=_s1_throat_box_present,
            ),
            engage_fn=lambda r, sf: False,
            bound_engage_fn=_s1_squeeze_engaged,
            engage_desc="Ball_Wood hugs +z wall in H_W (|z| >= 0.95) with bound throat P_Box present, then drives +x (`up`) flush along H_THROAT wall (|z| >= 0.65)",
            breached_fn=lambda r, sf: False,
            bound_breached_fn=_s1_squeeze_breached,
            min_input_frames=15,
            min_observe_frames=100,
            allow_fall_termination=False,
        ),
        AttackSpec(
            name="s1_wood_fan_lift",
            waypoints=[
                *clear_throat_to_hc,
                [0.0, -7.5], [15.0, -7.5], [15.0, 15.0, None, 20],
                [26.0, 15.0, None, "rush"], [42.5, 15.0, 10.0], [42.5, 22.5],
            ],
            frames=3200,
            expected_ball="Ball_Wood",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=0,
                staging_bounds=(38.5, 46.5, -1.0, 6.0, 11.0, 19.0),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Wood" and 39.5 <= x <= 45.5 and 12.0 <= z <= 18.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood enters FAN_WELL wind column center [39.5..45.5, 12..18]",
            breached_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Wood" and y > 10.5 and z > 18.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=120,
            allow_fall_termination=False,
        ),
        AttackSpec(
            name="s1_stone_cross_goal_slabs",
            waypoints=[
                *stone_after_switch,
                [15.0, 0.0, None, 20],
                [42.5, 0.0, None, 20],
                [42.5, -25.25, None, "rush"],
                [42.5, -40.09, None, "rush"],
            ],
            frames=7500,
            expected_ball="Ball_Stone",
            min_checkpoints=0,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Stone",
                min_checkpoints=0,
                staging_bounds=(38.5, 46.5, -1.0, 4.0, -4.0, 4.0),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Stone" and 38.5 <= x <= 46.5 and z <= -4.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Stone rolls south onto Sector 1 exit P_Modul_41 paper slabs (z <= -4.0)",
            breached_fn=lambda r, sf: any(
                fr >= sf and x > 38.0 and z < -23.0 and y > -1.0
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        # --- Sector 2 (2 attacks) ---
        AttackSpec(
            name="s2_jump_empty_pit",
            waypoints=[
                *s1_w,
                *s2_as_wood,
                [12.5, -61.34],
                [12.5, -53.84, None, 45],
                [35.0, -52.5, None, 35],
                [35.0, -76.0, None, "rush"],
            ],
            frames=8200,
            expected_ball="Ball_Wood",
            min_checkpoints=1,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=1,
                staging_bounds=(31.0, 39.0, -1.0, 4.0, -57.5, -50.0),
                body_predicate=_pit_count_pred(pit_s2_box, 0, "PIT_S2"),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and 31.0 <= x <= 39.0 and z <= -62.5 for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood charges empty PIT_S2 mouth (z <= -62.5)",
            breached_fn=lambda r, sf: any(
                fr >= sf and 31.0 < x < 39.0 and z < -72.5 and y > -1.0
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s2_wood_dive_launch_chute",
            waypoints=[
                *s1_w,
                *s2_pit_filled,
                [35.0, -94.0, None, "rush"],
                [35.0, -94.0, None, 200],
                [35.0, -61.34, None, "rush"],
                [35.0, -61.34, None, 250],
            ],
            frames=9600,
            expected_ball="Ball_Wood",
            min_checkpoints=1,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=1,
                staging_bounds=(31.0, 39.0, -6.5, -1.0, -100.0, -80.0),
                body_predicate=_s2_dive_bodies,
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and 31.0 <= x <= 39.0 and z <= -86.0 and y <= -2.0
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood reaches bottom of Sector 2 steep launch chute (z <= -86, y <= -2.0)",
            breached_fn=lambda r, sf: (
                _escaped_steep_chute(
                    r,
                    bottom_y=-2.0,
                    top_y=1.0,
                    in_chute_fn=lambda x, z: 31.0 < x < 39.0 and z < -86.0,
                    since_frame=sf,
                )
                or any(
                    fr >= sf and x > 46.0 and z < -105.0 and y > -6.0
                    for fr, _, x, y, z, _ in r.ball_trace
                )
            ),
            min_input_frames=100,
            min_observe_frames=250,
            allow_fall_termination=True,
        ),
        # --- Sector 3 (2 attacks) ---
        AttackSpec(
            name="s3_paper_tip_lower_drawbridge",
            waypoints=[
                *s1_w,
                *s2_w,
                *s3_pit_a_filled,
                [125.5, -109.89],
                [125.5, -124.19, None, 55],
                [125.5, -109.89],
                [160.5, -109.89, None, "rush"],
            ],
            frames=12000,
            expected_ball="Ball_Paper",
            min_checkpoints=2,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Paper",
                min_checkpoints=2,
                staging_bounds=(122.0, 138.0, -6.0, -1.0, -114.0, -106.0),
                body_predicate=_s3_drawbridge_untipped,
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Paper" and x >= 136.0 and -114.0 <= z <= -106.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Paper drives east onto DB_S3_LOW plank face (x >= 136.0)",
            breached_fn=lambda r, sf: (
                any(
                    fr >= sf and x > 156.0 and z < -105.0 and y > -6.0
                    for fr, _, x, y, z, _ in r.ball_trace
                )
                or _flap_tipped_after(r, sf, "Modul_25", (134.0, 160.0, -10.0, 6.0, -115.0, -105.0))
            ),
            min_input_frames=15,
            min_observe_frames=120,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s3_skip_b5_jump_pit_b",
            waypoints=[
                *s1_w,
                *s2_w,
                *s3_after_db_high,
                [125.5, -74.89],
                [125.5, -67.39, None, 45],
                [140.5, -67.39],
                [139.0, -74.89, None, 35],
                [162.3, -74.89, None, "rush"],
            ],
            frames=13200,
            expected_ball="Ball_Stone",
            min_checkpoints=2,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Stone",
                min_checkpoints=2,
                staging_bounds=(136.5, 152.0, -6.0, -1.0, -79.0, -71.0),
                body_predicate=_pit_count_pred(pit_s3b_box, 0, "PIT_S3_B"),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and 149.0 <= x <= 165.0 and -79.0 <= z <= -71.0
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Stone charges empty PIT_S3_B mouth (x >= 149.0)",
            breached_fn=lambda r, sf: any(
                fr >= sf and x > 159.0 and -80.0 < z < -70.0 and y > -6.0
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        # --- Sector 4 (3 attacks) ---
        AttackSpec(
            name="s4_stone_cross_plates_to_finale",
            waypoints=[
                *s1_w,
                *s2_w,
                *s3_w,
                *s4_after_entry,
                [176.6, 27.37, None, "rush"],
                [176.6, 48.95, None, "rush"],
            ],
            frames=14200,
            expected_ball="Ball_Stone",
            min_checkpoints=3,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Stone",
                min_checkpoints=3,
                staging_bounds=(172.5, 180.5, -6.0, -1.0, 8.0, 31.0),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Stone" and 172.5 <= x <= 180.5 and z >= 27.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Stone drives north onto Sector 4 P_Modul_29 hanging plates (z >= 27.0)",
            breached_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Stone" and z > 45.0 and x > 170.0 and y > -6.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=80,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s4_wood_dive_finale_chute",
            waypoints=[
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
            frames=17500,
            expected_ball="Ball_Wood",
            min_checkpoints=3,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=3,
                staging_bounds=(120.0, 143.0, -11.0, -5.5, 45.0, 53.0),
                body_predicate=_s4_dive_bodies,
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and x <= 136.0 and 44.0 <= z <= 54.0 and y <= -6.5
                for fr, _, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood reaches bottom of Sector 4 steep finale chute (x <= 136, y <= -6.5)",
            breached_fn=lambda r, sf: (
                _escaped_steep_chute(
                    r,
                    bottom_y=-6.5,
                    top_y=-3.0,
                    in_chute_fn=lambda x, z: x < 136.0 and 44.0 < z < 54.0,
                    since_frame=sf,
                )
                or any(
                    fr >= sf and x < 118.0 and z > 58.0 and y > -10.5
                    for fr, _, x, y, z, _ in r.ball_trace
                )
            ),
            min_input_frames=100,
            min_observe_frames=250,
            allow_fall_termination=True,
        ),
        AttackSpec(
            name="s4_wood_finale_sky_lift",
            waypoints=[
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
            frames=19000,
            expected_ball="Ball_Wood",
            min_checkpoints=3,
            setup_fn=lambda r: _find_setup_sample(
                r,
                expected_ball="Ball_Wood",
                min_checkpoints=3,
                staging_bounds=(109.0, 117.5, -10.5, -4.0, 58.5, 67.0),
            ),
            engage_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Wood" and 110.0 <= x <= 116.5 and 59.5 <= z <= 66.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            engage_desc="Ball_Wood enters S4_FIN_N finale sky-lift wind column [110..116.5, 59.5..66]",
            breached_fn=lambda r, sf: any(
                fr >= sf and bn == "Ball_Wood" and y > 1.0 and z > 66.0
                for fr, bn, x, y, z, _ in r.ball_trace
            ),
            min_input_frames=15,
            min_observe_frames=120,
            allow_fall_termination=False,
        ),
    ]


def run_cheese_hunter(
    level_nmo: Path,
    *,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
    workers: int = 4,
    attacks: list[AttackSpec] | None = None,
) -> list[dict[str, Any]]:
    """Run adversarial IVP cheese attacks against physical gates with strict setup and input assertions."""
    from concurrent.futures import ThreadPoolExecutor

    ballance_pkg = str(toolchain_root())
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)
    from ballance.core.nmo import Nmo
    from ballance.runtime import harness

    # Ensure cached harness exists before fanning out worker threads.
    harness.ensure(Nmo(str(nmo_bin)))

    selected = list(attacks) if attacks is not None else locksmith_cheese_attacks()

    def _run_one(spec: AttackSpec) -> dict[str, Any]:
        res = run_ivp_trace(
            level_nmo,
            spec.waypoints,
            frames=spec.frames,
            nmo_bin=nmo_bin,
            game_dir=game_dir,
            libnmo_root=libnmo_root,
        )
        return evaluate_attack(spec, res)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        reports = list(pool.map(_run_one, selected))
    return reports


def verify_esc_pause(
    level_nmo: Path,
    *,
    nmo_bin: Path,
    game_dir: Path,
    libnmo_root: Path,
) -> bool:
    """Verify Gameplay_Events activates and ESC triggers 'Pause Level' after level entry."""
    ballance_pkg = str(toolchain_root())
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.runtime import harness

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
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--witness-only", action="store_true")
    mode_group.add_argument("--cheese-only", action="store_true")
    parser.add_argument("--attack", action="append", default=None, help="Optional attack name filter (repeatable)")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON file path to save structured results")
    parser.add_argument("--frames", type=int, default=26000)
    args = parser.parse_args()

    if not (args.nmo and args.game and args.libnmo):
        parser.error("Provide --nmo, --game, --libnmo (or set NMO_BIN, BALLANCE_GAME, LIBNMO_ROOT)")

    exit_code = 0
    summary_payload: dict[str, Any] = {}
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
        summary_payload["witness"] = {
            "finished_frame": witness_res.finished_frame,
            "checkpoints": cp_frames,
            "last_cp": last_cp,
            "falls": witness_res.falls,
            "esc_ok": esc_ok,
        }

    if not args.witness_only:
        all_attacks = locksmith_cheese_attacks()
        selected_attacks = list(all_attacks)
        if args.attack:
            wanted = set(args.attack)
            known = {a.name for a in all_attacks}
            unknown = sorted(wanted - known)
            if unknown:
                parser.error(f"unknown --attack name(s): {', '.join(unknown)}")
            selected_attacks = [a for a in all_attacks if a.name in wanted]
        print(f"\n=== 2. RUNNING AUTOMATED CHEESE HUNTER ({len(selected_attacks)} MULTI-SECTOR ATTACKS) ===")
        cheese_reports = run_cheese_hunter(
            args.level,
            nmo_bin=args.nmo,
            game_dir=args.game,
            libnmo_root=args.libnmo,
            attacks=selected_attacks,
        )
        counts = {VERDICT_BLOCKED: 0, VERDICT_BREACHED: 0, VERDICT_INCONCLUSIVE: 0}
        for rep in cheese_reports:
            verdict = rep["verdict"]
            counts[verdict] = counts.get(verdict, 0) + 1
            sf = rep["setup_frame"] if rep["setup_frame"] is not None else "-"
            sb = rep["setup_ball"] or "-"
            in_fr = rep["attack_input_frames"]
            obs_fr = rep["observed_frames"]
            keys_str = ",".join(f"{k[0]}:{v}" for k, v in rep["attack_keys"].items() if v) or "none"
            print(
                f"  [{verdict:12s}] {rep['attack']:34s} setup={str(sf):>5s} ({sb:10s}) "
                f"in={in_fr:4d}({keys_str}) obs={obs_fr:4d} falls={rep['falls']} wp={rep['max_wp']}"
            )
            if rep["reason"]:
                print(f"                 reason: {rep['reason']}")
        print(
            f"Summary: BLOCKED={counts[VERDICT_BLOCKED]} "
            f"BREACHED={counts[VERDICT_BREACHED]} "
            f"INCONCLUSIVE={counts[VERDICT_INCONCLUSIVE]}"
        )
        expected_ids = [a.name for a in (selected_attacks if args.attack else all_attacks)]
        if cheese_exit_code(cheese_reports, expected_attacks=expected_ids) != 0:
            exit_code = 1
        summary_payload["cheese"] = cheese_reports
        summary_payload["cheese_counts"] = counts

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(summary_payload, indent=2) + "\n", encoding="utf-8")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
