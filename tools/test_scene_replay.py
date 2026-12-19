"""Opt-in native IVP regressions for maps built from editable scene sources."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import maps

ROOT = Path(__file__).resolve().parents[1]
EVENT = re.compile(rb'\[ *(\d+)\].*?sends "(EQ_\w+|Checkpoint reached|Ball Off|Level_Finish|Mail\w*)"')


@unittest.skipUnless(os.environ.get("NMO_TEST_PHYSICS"), "enable native IVP with NMO_TEST_PHYSICS=1")
class SceneReplayTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.nmo = Path(os.environ["NMO_TEST_CLI"]).resolve()
        self.game = Path(os.environ["BALLANCE_GAME_DIR"]).resolve()
        self.elements = Path(os.environ["BALLANCE_ELEMENTS_DIR"]).resolve()
        self.env = maps.nmo_env(Path(os.environ.get("LIBNMO_ROOT", ROOT.parent / "libnmo")))
        self.harness = maps.btk_json("extract", "harness", "--nmo", self.nmo, env=self.env)["path"]

    def replay(self, slug: str, label: str, controls: list[str], frames: int) -> list[list]:
        folder = self.work / label
        folder.mkdir()
        source = ROOT / "maps" / slug
        level = folder / "Level_01.NMO"
        if label == "published":
            shutil.copyfile(source / maps.load_manifest(slug)["file"], level)
        else:
            maps.btk_json("build", source / "src/scene.json", "-o", folder / "project",
                          "--pack", level, "--strict", "--elements", self.elements,
                          "--nmo", self.nmo, env=self.env)
        cmd = [self.nmo, "behavior", "run", "--physics", "ivp", "--write", folder,
               "--path", self.game, "--delta", "16.667", "--seed", "1", *controls,
               "-n", str(frames), self.harness]
        events = []
        with subprocess.Popen(cmd, cwd=self.game, env=self.env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT) as proc:
            for line in proc.stdout:
                if b'sends "' in line and (match := EVENT.search(line)):
                    event = [int(match[1]), match[2].decode()]
                    # Gameplay and sound may both receive a checkpoint in the same frame.
                    if event[1].startswith("EQ_") or event not in events:
                        events.append(event)
        self.assertEqual(proc.returncode, 0, label)
        self.assertTrue(events, label)
        self.assertNotIn("Ball Off", [e[1] for e in events], label)
        return events

    def test_equilibrium_recorded_keys(self):
        source = ROOT / "maps/equilibrium/src"
        with patch.object(sys, "path", [str(source), *sys.path]):
            from play import arrow_script

        trace = json.loads((source / "Inputs.json").read_text(encoding="utf-8"))["viewer"]
        controls = ["--lua", arrow_script(trace, self.work)]
        self.assertEqual(trace["events"][-1], [60426, "Level_Finish"])
        for label in ("published", "rebuilt"):
            with self.subTest(label=label):
                events = self.replay("equilibrium", label, controls, trace["finish"] + 180)
                self.assertEqual(events, trace["events"])

    def test_whale_post_steering(self):
        points = json.loads((ROOT / "maps/whale-post/route_points.json").read_text(encoding="utf-8"))

        def field(value):
            return "" if value is None else value if isinstance(value, str) else f"{value:g}"

        route = ";".join(",".join(map(field, point)) for point in points) + "@276"
        logs = []
        for label in ("published", "rebuilt"):
            log = self.work / f"{label}.csv"
            controls = ["--steer", route, "--steer-object", "Ball_Wood,Ball_Stone,Ball_Paper",
                        "--steer-log", str(log)]
            events = self.replay("whale-post", label, controls, 22500)
            self.assertEqual(events, [[f, "Checkpoint reached"] for f in
                                      (1067, 3402, 4545, 5330, 7629, 8618)] + [[9922, "Level_Finish"]])
            logs.append(log.read_bytes())
        self.assertTrue(logs[0])
        self.assertEqual(logs[0], logs[1])
