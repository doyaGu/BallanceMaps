"""Regression cases for the native physics and GridBoard commands."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools import maps
from tools.puzzle.demo_vault import SECTOR_ENTRY_BALLS, build_locksmith_vault_board
from tools.puzzle.solver import solve_puzzle

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get("NMO_TEST_PHYSICS"), "set NMO_TEST_PHYSICS=1 to run native IVP")
class PhysicsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def replay(self, slug, suite=None, expected=0):
        root = ROOT / "maps" / slug
        path = root / "src/physics.json"
        if suite:
            path = self.work / "suite.json"
            path.write_text(json.dumps(suite), encoding="utf-8")
        proc = subprocess.run(
            [maps.btk_bin(), "verify", "physics", root / maps.load_manifest(slug)["file"], path,
             "-o", self.work, "--nmo", os.environ["NMO_TEST_CLI"], "--game", os.environ["BALLANCE_GAME_DIR"],
             "--json"], text=True, capture_output=True,
            env=maps.nmo_env(Path(os.environ.get("LIBNMO_ROOT", ROOT.parent / "libnmo"))))
        self.assertEqual(proc.returncode, expected, proc.stderr or proc.stdout[-1200:])
        report = json.loads(proc.stdout)
        self.assertEqual(report, json.loads((self.work / "physics.json").read_text()))
        self.assertEqual(report["status"], {0: "passed", 1: "failed", 3: "inconclusive"}[expected])
        return report["runs"]

    def test_whale_post(self):
        runs = self.replay("whale-post")
        self.assertEqual({r["ball"]: r["checks"][0]["exit_frame"] for r in runs if r["id"] == "launch"},
                         {"Wood": 385, "Stone": 438, "Paper": 378})
        baseline = {c["type"]: c for c in runs[3]["checks"]}
        self.assertEqual(baseline["timing"]["pairs"], [{"start": 626, "end": 697, "elapsed": 71}])
        self.assertEqual(baseline["swept_spheres"]["closest_frame"], 466)
        self.assertEqual(len(runs[4:]), 6)
        for run in runs[4:]:
            guard = run["checks"][0]
            self.assertLess(guard["first_changed_input"], guard["target_frame"])
            self.assertLessEqual(guard["frames_saved"], 0)

    def test_negative_controls(self):
        route = json.loads((ROOT / "maps/whale-post/route_points.json").read_text())
        # Skipping a deliberate backtrack must produce a faster witness.
        case = {"id": "detour", "frames": 1800, "points": route[:12] + [[63.838, -40]] + route[12:42],
                "shortcuts": {"before": "Post_Spray_Berthed", "target": "Checkpoint reached",
                              "max_gain": 0, "splices": [[11, 13]]}}
        runs = self.replay("whale-post", {"version": 1, "cases": [case]}, 1)
        self.assertEqual(runs[1]["checks"][0]["frames_saved"], 136)
        case["points"] = route
        case["frames"] = 1200
        case["shortcuts"]["splices"] = [[0, 2], [2, 15]]
        runs = self.replay("whale-post", {"version": 1, "cases": [case]}, 3)
        self.assertEqual(runs[1]["checks"][0]["reason"], "no distinct input before target")
        self.assertEqual(runs[2]["checks"][0]["target_frame"], -1)
        del case["shortcuts"]
        case["timing"] = [{"from": "Post_Spray_Arrived", "to": "Post_Spray_Berthed", "min": 0, "max": 70}]
        runs = self.replay("whale-post", {"version": 1, "cases": [case]}, 1)
        self.assertEqual(runs[0]["checks"][0]["reason"], "outside timing window")

    def test_equilibrium_decision_orders(self):
        source = ROOT / "maps/equilibrium/src"
        spec = json.loads((source / "design-replays.json").read_text(encoding="utf-8"))
        for case in spec["cases"]:
            case["recording"]["file"] = str(source / case["recording"]["file"])
        runs = self.replay("equilibrium", spec)
        paths = [self.work / run["directory"] for run in runs]
        report = maps.btk_json("view", "trace", paths[0], "--alternative", paths[1],
                               "--beats", source / "beats.json", "--areas", source / "areas.json",
                               env=dict(os.environ))
        tempo = report["tempo"]
        self.assertEqual({tuple(r["steps"]) for r in tempo["observed_orders"]},
                         {("西库", "东厂", "北井", "南坞"), ("北井", "南坞", "西库", "东厂")})
        self.assertEqual(sum(m["kind"] == "transform" for m in tempo["markers"]), 12)
        self.assertGreater(tempo["longest_straight_s"], 16)
        self.assertGreater(report["space"]["stacked"], 0)
        self.assertGreater(report["space"]["reverse_visits"], 0)

    def test_equilibrium(self):
        run, = self.replay("equilibrium")
        self.assertEqual(run["checks"][0]["matched"], 45)
        self.assertEqual([c["pairs"][0]["elapsed"] for c in run["checks"][1:]], [79, 103, 206])
        self.assertIn('[60426]', (self.work / run["directory"] / "runtime.log").read_text())


@unittest.skipUnless(os.environ.get("BTK_BIN"), "set BTK_BIN to the native CLI")
class GridBoardTests(unittest.TestCase):
    def test_locksmith_vault(self):
        board = build_locksmith_vault_board()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "board.json"

            def solve(spec):
                path.write_text(json.dumps(spec), encoding="utf-8")
                result = maps.btk_json("check", "puzzle", path, env=dict(os.environ))
                self.assertEqual(result["status"], "solved")
                self.assertEqual(len(result["actions"]), result["min_steps"])
                return result

            total = 0
            for sector, ref in board.to_sector_specs(SECTOR_ENTRY_BALLS):
                spec = board.native_spec(sector)
                spec["start_ball"] = SECTOR_ENTRY_BALLS[sector]
                actual = solve(spec)
                self.assertEqual(actual["min_steps"], solve_puzzle(ref).min_steps)
                self.assertEqual(actual["exit_ball"], SECTOR_ENTRY_BALLS.get(sector + 1, "Paper"))
                total += actual["min_steps"]
            self.assertEqual(total, 194)
            self.assertEqual(solve(board.native_spec())["min_steps"], total)
