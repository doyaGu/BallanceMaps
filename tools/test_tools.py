"""Regression tests for BallanceMaps build, cache ownership, shadow gates, and puzzle kit."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = Path(__file__).resolve().parent
LIBNMO_ROOT = Path(os.environ.get("LIBNMO_ROOT", str(REPO_ROOT.parent / "libnmo")))
TOOLCHAIN_ROOT = Path(os.environ.get("BALLANCE_TOOLCHAIN", str(REPO_ROOT.parent / "BallanceToolkit")))

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if TOOLCHAIN_ROOT.is_dir() and str(TOOLCHAIN_ROOT) not in sys.path:
    sys.path.insert(0, str(TOOLCHAIN_ROOT))

import maps as maps_mod
from tools.puzzle import kit, verify as vault_verify
from tools.puzzle.solver import BoxPushRule


class NativeToolchainTests(unittest.TestCase):
    def test_graph_only_changes_fail_scene_comparison(self):
        with (mock.patch.object(maps_mod, "btk_json", return_value={
                "identical": True, "only_in_a": [], "only_in_b": [], "modified": []}),
              mock.patch.object(maps_mod, "_script_graphs", side_effect=[[{"delay": 1}], [{"delay": 2}]]),
              mock.patch.object(maps_mod, "inspect_nmo_stats",
                                return_value=dict.fromkeys(maps_mod.PUBLISHED_STAT_KEYS, 1))):
            result = maps_mod._compare_levels(Path("a"), Path("b"), Path("nmo"), {}, True)
        self.assertFalse(result["equal"])
        self.assertEqual(result["counts_by_category"], {"scripts": 1})

    def test_empty_receiver_details_do_not_exempt_a_warning(self):
        for code, key in (("shadow_aabb_bleed", "pair_details"), ("shadow_vertical_overlap", "object_details")):
            self.assertTrue(maps_mod._unexempt_shadow_findings("unknown", [{"code": code, key: []}]))


class ElementsCacheOwnershipTests(unittest.TestCase):
    def setUp(self):
        for attr, value in (("btk_bin", "btk"), ("_catalog_parts", {"Floor_Start"})):
            patch = mock.patch.object(maps_mod, attr, return_value=value)
            patch.start()
            self.addCleanup(patch.stop)

    def _fake_extract(self, cmd, **_kwargs):
        staging = Path(cmd[cmd.index("-o") + 1])
        if "--check" in cmd:
            return subprocess.CompletedProcess(cmd, 1 if "--json" in cmd else 0)
        (staging / "resource_index.json").write_text('{"schema_version":1}', encoding="utf-8")
        (staging / "Floor_Start.obj").write_text("v 0 0 0\n", encoding="utf-8")

    def test_refuses_unowned_mixed_directory_and_preserves_sentinel_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "mixed_dir"
            el.mkdir()
            sentinel = el / "user_notes.txt"
            sentinel_bytes = b"do-not-delete-unrelated-user-file\x00\xff"
            sentinel.write_bytes(sentinel_bytes)
            (el / "resource_index.json").write_text("{corrupt", encoding="utf-8")

            with mock.patch.object(maps_mod.subprocess, "run", side_effect=self._fake_extract), self.assertRaisesRegex(RuntimeError, "non-owned"):
                maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)

    def test_refuses_owned_directory_containing_foreign_file_and_preserves_sentinel_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "owned_with_foreign"
            el.mkdir()
            (el / maps_mod.ELEMENTS_CACHE_MARKER).write_text(
                json.dumps({"owner": maps_mod.ELEMENTS_CACHE_OWNER, "schema_version": 1}),
                encoding="utf-8",
            )
            sentinel = el / "my_custom_export.obj"
            sentinel_bytes = b"v 1 2 3\n"
            sentinel.write_bytes(sentinel_bytes)
            (el / "resource_index.json").write_text("{corrupt", encoding="utf-8")

            with mock.patch.object(maps_mod.subprocess, "run", side_effect=self._fake_extract), self.assertRaisesRegex(RuntimeError, "non-cache"):
                maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})
            self.assertEqual(sentinel.read_bytes(), sentinel_bytes)

    def test_refreshes_pure_owned_cache_and_preserves_backup_when_rollback_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "cache"
            el.mkdir()
            (el / maps_mod.ELEMENTS_CACHE_MARKER).write_text(
                json.dumps({"owner": maps_mod.ELEMENTS_CACHE_OWNER, "schema_version": 1}),
                encoding="utf-8",
            )
            (el / "resource_index.json").write_text("{corrupt", encoding="utf-8")

            # Happy path: pure owned cache refreshes cleanly and keeps ownership marker.
            with mock.patch.object(maps_mod.subprocess, "run", side_effect=self._fake_extract):
                maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})
            self.assertTrue(maps_mod._has_elements_ownership_marker(el))
            self.assertFalse(list(Path(tmp).glob(".elements-stage-*")))
            self.assertFalse(list(Path(tmp).glob(".elements-old-*")))

            # Failure path: publish AND rollback both fail -> sole backup MUST survive!
            (el / "resource_index.json").write_text("{corrupt-again", encoding="utf-8")
            real_replace = os.replace
            call_count = {"n": 0}

            def _failing_replace(src, dst):
                call_count["n"] += 1
                if call_count["n"] == 1:
                    return real_replace(src, dst)  # elements_dir -> backup succeeds
                raise OSError("simulated publish/rollback failure")

            with (
                mock.patch.object(maps_mod.subprocess, "run", side_effect=self._fake_extract),
                mock.patch.object(maps_mod.os, "replace", side_effect=_failing_replace),
            ):
                with self.assertRaises(OSError):
                    maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})

            backups = list(Path(tmp).glob(".elements-old-*"))
            self.assertEqual(len(backups), 1, "sole backup was deleted after failed rollback!")
            self.assertTrue((backups[0] / maps_mod.ELEMENTS_CACHE_MARKER).is_file())

    def test_rejects_incomplete_resource_record_missing_sources_or_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "incomplete_cache"
            el.mkdir()
            (el / maps_mod.ELEMENTS_CACHE_MARKER).write_text(
                json.dumps({"owner": maps_mod.ELEMENTS_CACHE_OWNER, "schema_version": 1}),
                encoding="utf-8",
            )
            for kind in ("Floor_Start",):
                (el / f"{kind}.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 0 1\nf 1 2 3\n", encoding="utf-8")
            # Deliberately omit 'sources' and 'assets' from every resource record.
            bad_records = {"start": {"description_sha256": "missing"}}
            (el / "resource_index.json").write_text(
                json.dumps({"schema_version": 1, "resources": bad_records}),
                encoding="utf-8",
            )
            called = {"extract": False}

            def _record_extract(cmd, **kwargs):
                if "--check" not in cmd:
                    called["extract"] = True
                return self._fake_extract(cmd, **kwargs)

            with mock.patch.object(maps_mod.subprocess, "run", side_effect=_record_extract):
                maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})
            self.assertTrue(called["extract"], "incomplete index without sources/assets was wrongly accepted")

    def test_preserves_file_written_during_extraction_in_backup_toctou(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "empty_then_written"
            el.mkdir()
            sentinel_bytes = b"written-during-extraction-window\n"

            def _extract_with_concurrent_write(cmd, **kwargs):
                self._fake_extract(cmd, **kwargs)
                # Simulate a user writing a file into elements_dir AFTER pre-check
                # and BEFORE os.replace(elements_dir, backup).
                (el / "user_notes.txt").write_bytes(sentinel_bytes)

            with mock.patch.object(maps_mod.subprocess, "run", side_effect=_extract_with_concurrent_write):
                maps_mod.ensure_elements(el, Path(tmp), LIBNMO_ROOT, Path("nmo"), {})

            self.assertTrue(maps_mod._has_elements_ownership_marker(el))
            backups = list(Path(tmp).glob(".elements-old-*"))
            self.assertEqual(len(backups), 1, "backup containing concurrent user file was deleted!")
            preserved = backups[0] / "user_notes.txt"
            self.assertTrue(preserved.is_file())
            self.assertEqual(preserved.read_bytes(), sentinel_bytes)


class ReleaseGateAndMetadataVerifyTests(unittest.TestCase):
    def test_build_one_rejects_zero_checkpoint_map_without_overwriting_existing_nmo(self):
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        elements = Path(os.environ.get("BALLANCE_ELEMENTS_DIR", "/tmp/ballance-puzzle-proto/_elements"))
        game = Path(os.environ.get("BALLANCE_GAME_DIR", ""))
        if not nmo_bin.is_file() or not elements.is_dir() or not game.is_dir():
            self.skipTest("requires NMO_TEST_CLI, BALLANCE_ELEMENTS_DIR, and BALLANCE_GAME_DIR")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            maps_dir = root / "maps"
            slug = "zero-cp-temp"
            mdir = maps_dir / slug
            (mdir / "src").mkdir(parents=True)
            (mdir / "src/route.json").write_text(
                json.dumps({"start": {"x": 0, "z": 0, "heading": "+x"}, "sectors": [[{"road": 20}]]}),
                encoding="utf-8",
            )
            out_nmo = mdir / "Zero_Cp.nmo"
            original_bytes = b"EXISTING-GOOD-NMO-SENTINEL-CONTENT"
            out_nmo.write_bytes(original_bytes)
            orig_sha = maps_mod.sha256_file(out_nmo)
            (mdir / "map.json").write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "id": slug,
                        "name": "Zero CP Temp",
                        "file": "Zero_Cp.nmo",
                        "created_at": "2026-12-01T00:00:00-05:00",
                        "uses_scripts": False,
                        "build": {"kind": "route", "route": "route.json"},
                    }
                ),
                encoding="utf-8",
            )
            work_root = root / "work"
            with (
                mock.patch.object(maps_mod, "REPO_ROOT", root),
                mock.patch.object(maps_mod, "MAPS_DIR", maps_dir),
            ):
                with self.assertRaisesRegex(RuntimeError, "0 checkpoints"):
                    maps_mod.build_one(slug, LIBNMO_ROOT, nmo_bin, game, elements, work_root)
            self.assertEqual(maps_mod.sha256_file(out_nmo), orig_sha)
            self.assertEqual(out_nmo.read_bytes(), original_bytes)

    def test_verify_fails_on_invalid_libnmo_and_skip_nmo_never_reports_clean(self):
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        if not nmo_bin.is_file():
            self.skipTest("requires NMO_TEST_CLI")

        bad = subprocess.run(
            [
                sys.executable,
                str(TOOLS_DIR / "maps.py"),
                "verify",
                "--nmo",
                str(nmo_bin),
                "--libnmo",
                "/nonexistent-libnmo-path",
            ],
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(bad.returncode, 0, bad.stdout + bad.stderr)
        self.assertNotIn("verified cleanly", bad.stdout)

        light = subprocess.run(
            [
                sys.executable,
                str(TOOLS_DIR / "maps.py"),
                "verify",
                "--skip-nmo",
                "--libnmo",
                str(LIBNMO_ROOT),
            ],
            text=True,
            capture_output=True,
        )
        self.assertEqual(light.returncode, 0, light.stdout + light.stderr)
        self.assertNotIn("verified cleanly", light.stdout)
        self.assertIn("NOT run", light.stdout)

    def test_verify_rejects_drifted_stats_and_catalog_size(self):
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        if not nmo_bin.is_file():
            self.skipTest("requires NMO_TEST_CLI")

        slug = "crown-citadel"
        orig_cat = json.loads((REPO_ROOT / "catalog.json").read_text(encoding="utf-8"))
        orig_entry = next(e for e in orig_cat["maps"] if e["id"] == slug)
        orig_manifest = json.loads((REPO_ROOT / "maps" / slug / "map.json").read_text(encoding="utf-8"))

        def _run_mutated(mut_map, mut_cat, skip_nmo=False):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                maps_dir = root / "maps"
                shutil.copytree(REPO_ROOT / "maps" / slug, maps_dir / slug)
                m = json.loads(json.dumps(orig_manifest))
                c = json.loads(json.dumps(orig_entry))
                mut_map(m)
                mut_cat(c)
                (maps_dir / slug / "map.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
                cat_path = root / "catalog.json"
                cat_path.write_text(
                    json.dumps({"schema_version": 1, "format": "virtools-v8", "sort": "created_at", "maps": [c]}),
                    encoding="utf-8",
                )
                args = argparse.Namespace(
                    nmo=str(nmo_bin),
                    libnmo=str(LIBNMO_ROOT),
                    skip_nmo=skip_nmo,
                )
                with (
                    mock.patch.object(maps_mod, "REPO_ROOT", root),
                    mock.patch.object(maps_mod, "MAPS_DIR", maps_dir),
                    mock.patch.object(maps_mod, "CATALOG_PATH", cat_path),
                ):
                    return maps_mod.cmd_verify(args)

        # Control: unmutated copy passes.
        self.assertEqual(_run_mutated(lambda m: None, lambda c: None), 0)
        # 1. map.json objects=0
        self.assertNotEqual(_run_mutated(lambda m: m["stats"].__setitem__("objects", 0), lambda c: None), 0)
        # 2. catalog.json objects=-99
        self.assertNotEqual(_run_mutated(lambda m: None, lambda c: c["stats"].__setitem__("objects", -99)), 0)
        # 3. catalog.json size_bytes=1
        self.assertNotEqual(_run_mutated(lambda m: None, lambda c: c.__setitem__("size_bytes", 1)), 0)
        # 4. Both map.json & catalog.json mutated identically (only live .nmo catches drift!)
        self.assertNotEqual(
            _run_mutated(
                lambda m: m["stats"].__setitem__("objects", 0),
                lambda c: c["stats"].__setitem__("objects", 0),
            ),
            0,
        )


class ShadowExemptionAndCleanupTests(unittest.TestCase):
    def test_shadow_exemptions_bind_geometry_hashes_never_name_substrings(self):
        # Custom object named My_Spiral_Platform with non-retail mesh digest MUST block.
        probs = maps_mod._unexempt_shadow_findings(
            "custom-map",
            [
                {
                    "code": "shadow_vertical_overlap",
                    "objects": ["My_Spiral_Platform"],
                    "object_details": [
                        {
                            "name": "My_Spiral_Platform",
                            "mesh_sha256": "0" * 64,
                            "world_sha256": "1" * 64,
                        }
                    ],
                }
            ],
        )
        self.assertEqual(len(probs), 1)
        self.assertIn("My_Spiral_Platform", probs[0])

        # Exact audited stock retail Spiral mesh SHA-256 is exempted.
        spiral_sha = next(
            sha for sha, kind in maps_mod.EXEMPT_RETAIL_SHADOW_MESH_SHA256.items() if kind == "Spiral"
        )
        probs_ok = maps_mod._unexempt_shadow_findings(
            "custom-map",
            [
                {
                    "code": "shadow_vertical_overlap",
                    "objects": ["A04_Spiral_01"],
                    "object_details": [
                        {
                            "name": "A04_Spiral_01",
                            "mesh_sha256": spiral_sha,
                            "world_sha256": "2" * 64,
                        }
                    ],
                }
            ],
        )
        self.assertEqual(probs_ok, [])

        # Audited bleed pair passes with exact world hashes, blocks if either hash changes.
        uw, lw = maps_mod.EXEMPT_SHADOW_BLEED_BY_MAP["crown-citadel"][("A07_Floor_02", "A07_Log_2_01")]
        self.assertEqual(
            maps_mod._unexempt_shadow_findings(
                "crown-citadel",
                [
                    {
                        "code": "shadow_aabb_bleed",
                        "pairs": [["A07_Floor_02", "A07_Log_2_01"]],
                        "pair_details": [
                            {
                                "upper": "A07_Floor_02",
                                "lower": "A07_Log_2_01",
                                "upper_world_sha256": uw,
                                "lower_world_sha256": lw,
                            }
                        ],
                    }
                ],
            ),
            [],
        )
        probs_changed = maps_mod._unexempt_shadow_findings(
            "crown-citadel",
            [
                {
                    "code": "shadow_aabb_bleed",
                    "pairs": [["A07_Floor_02", "A07_Log_2_01"]],
                    "pair_details": [
                        {
                            "upper": "A07_Floor_02",
                            "lower": "A07_Log_2_01",
                            "upper_world_sha256": "f" * 64,
                            "lower_world_sha256": lw,
                        }
                    ],
                }
            ],
        )
        self.assertEqual(len(probs_changed), 1)
        self.assertIn("A07_Floor_02 over A07_Log_2_01", probs_changed[0])

    def test_binary_map_build_returns_no_owned_dirs_and_leaves_work_root_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            wr = Path(tmp)
            for name in ("plates-recovery-experiment", "plates-recovery-experiment_sculpted"):
                d = wr / name
                d.mkdir()
                (d / "keep.txt").write_text("user-data", encoding="utf-8")
            owned = maps_mod.build_one(
                "plates-recovery-experiment", LIBNMO_ROOT, Path("nmo"), Path(tmp), Path(tmp), wr
            )
            self.assertEqual(owned, [])
            for name in ("plates-recovery-experiment", "plates-recovery-experiment_sculpted"):
                self.assertEqual((wr / name / "keep.txt").read_text(encoding="utf-8"), "user-data")


class PuzzleKitStopperAlignmentTests(unittest.TestCase):
    def test_native_pads_and_no_walls_tiles_emit_stoppers_aligned_with_solver(self):
        board = kit.GridBoard("PadStopperTest")
        t0 = board.add_tile("T0", 0.0, 0.0, 0.0, native_pad="Floor_Start")
        t0.stopper_sides.add("+x")
        t1 = board.add_tile("T1", 10.0, 0.0, 0.0, no_walls=True)
        t1.stopper_sides.add("+x")
        cp = board.add_checkpoint("CP1", 20.0, 0.0, 0.0, "+x", sector_before=1, sector_after=2)
        cp.stopper_sides.add("+x")
        board.add_tile("T2", 30.0, 0.0, 0.0, sector=2)
        board.connect("T0", "T1", "+x", "open")
        board.connect("T1", "CP1", "+x", "open")
        board.connect("CP1", "T2", "+x", "open", sector=2)
        board.start_tile = "T0"
        board.goal_tile = "T2"
        board.manual_box_pushes.append(BoxPushRule("T0", "T1", "CP1"))
        board.manual_box_pushes.append(BoxPushRule("T1", "CP1", "T2"))
        board.free_ball_pushes.append(BoxPushRule("T1", "CP1", "T2"))

        spec = board._compile_spec("PadStopperTest", {"T0", "T1", "CP1", "T2"}, "T0", "T2", "Wood")
        for push in spec.box_pushes:
            self.assertFalse(push.from_room == "T1" and push.to_room == "CP1")
            self.assertFalse(push.from_room == "CP1" and push.to_room == "T2")
        for push in spec.free_ball_pushes:
            self.assertFalse(push.from_room == "CP1" and push.to_room == "T2")

        # Verify compile_level emits stopper boxes for ALL three tiles (Floor_Start,
        # no_walls=True, Floor_Checkpoint) — 3 boxes x 12 triangles = 36 faces.
        elements = Path(os.environ.get("BALLANCE_ELEMENTS_DIR", "/tmp/ballance-puzzle-proto/_elements"))
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        if not elements.is_dir() or not nmo_bin.is_file():
            self.skipTest("requires NMO_TEST_CLI and extracted elements")
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "proj"
            board.compile_level(out_dir, elements, nmo_bin, LIBNMO_ROOT)
            stopper_obj = out_dir / "puzzle_stoppers.obj"
            self.assertTrue(stopper_obj.is_file())
            faces = [ln for ln in stopper_obj.read_text(encoding="utf-8").splitlines() if ln.startswith("f ")]
            self.assertEqual(len(faces), 36, f"expected 3 stopper boxes (36 faces), got {len(faces)}")


class VaultVerifierThreeStateTests(unittest.TestCase):
    def _attack(self, name: str) -> vault_verify.AttackSpec:
        by_name = {a.name: a for a in vault_verify.locksmith_cheese_attacks()}
        return by_name[name]

    def test_negative_control_ball_stops_before_door_is_inconclusive_and_nonzero(self):
        spec = self._attack("s1_paper_tip_drawbridge")
        # Ball_Paper reaches P_CORR (15, 2, 15) right in front of DB_FAN, then stops with zero attack input.
        trace = [
            (800, "Ball_Wood", 15.0, 2.0, 7.5, 5),
            (900, "Ball_Paper", 15.0, 2.0, 15.0, 13),
            (1300, "Ball_Paper", 15.0, 2.0, 15.0, 13),
        ]
        inputs = [(fr, 0, 0, 0, 0) for fr in range(900, 1301)]
        res = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=trace,
            final_ball=("Ball_Paper", 15.0, 2.0, 15.0),
            max_wp_reached=13,
            total_wps=len(spec.waypoints),
            body_final={"P_Modul_25_Bridge001": (24.41, -0.24, 14.98)},
            steer_inputs=inputs,
            body_trace={"P_Modul_25_Bridge001": [(900, 24.41, -0.24, 14.98, -0.27)]},
            last_frame=1300,
        )
        rep = vault_verify.evaluate_attack(spec, res)
        self.assertEqual(rep["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertFalse(rep["breached"])
        self.assertEqual(rep["setup_frame"], 900)
        self.assertEqual(rep["setup_ball"], "Ball_Paper")
        self.assertEqual(rep["attack_input_frames"], 0)
        self.assertIn("attack input not applied", rep["reason"])
        self.assertNotEqual(vault_verify.cheese_exit_code([rep]), 0)

        # CLI main() MUST also return non-zero when any attack is INCONCLUSIVE.
        with (
            mock.patch.object(vault_verify, "run_cheese_hunter", return_value=[rep]),
            mock.patch.object(
                sys,
                "argv",
                [
                    "verify.py",
                    "--level",
                    "dummy.nmo",
                    "--nmo",
                    "nmo",
                    "--game",
                    "game",
                    "--libnmo",
                    "libnmo",
                    "--cheese-only",
                    "--attack",
                    "s1_paper_tip_drawbridge",
                ],
            ),
        ):
            self.assertNotEqual(vault_verify.main(), 0)

    def test_wrong_ball_wrong_mechanism_and_short_observation_are_inconclusive(self):
        # 1. Wrong ball kind at setup (Ball_Wood instead of Ball_Paper in P_CORR).
        spec_db = self._attack("s1_paper_tip_drawbridge")
        res_wrong_ball = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[(900, "Ball_Wood", 15.0, 2.0, 15.0, 13), (1200, "Ball_Wood", 18.5, 2.0, 15.0, 14)],
            final_ball=("Ball_Wood", 18.5, 2.0, 15.0),
            max_wp_reached=14,
            total_wps=len(spec_db.waypoints),
            steer_inputs=[(fr, 1, 0, 0, 0) for fr in range(900, 1201)],
            last_frame=1200,
        )
        rep_wrong_ball = vault_verify.evaluate_attack(spec_db, res_wrong_ball)
        self.assertEqual(rep_wrong_ball["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertIn("wrong kind", rep_wrong_ball["reason"])

        # 2. Wrong box state at setup (0 boxes in PIT_SOUTH for s1_jump_half_pit_1box).
        spec_half = self._attack("s1_jump_half_pit_1box")
        res_empty_pit = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[(1000, "Ball_Wood", 0.0, 2.0, 0.0, 22), (1200, "Ball_Wood", 0.0, -5.0, -14.0, 23)],
            final_ball=("Ball_Wood", 0.0, -5.0, -14.0),
            max_wp_reached=23,
            total_wps=len(spec_half.waypoints),
            steer_inputs=[(fr, 0, 0, 0, 1) for fr in range(1000, 1201)],
            body_trace={"P_Box_MF001": [(1000, 7.5, 2.5, 0.0, 1.0)]},
            last_frame=1200,
        )
        rep_empty = vault_verify.evaluate_attack(spec_half, res_empty_pit)
        self.assertEqual(rep_empty["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertIn("PIT_SOUTH box count=0", rep_empty["reason"])

        # 3. Insufficient observation window after setup on s1_wood_fan_lift (needs 120 frames).
        spec_fan = self._attack("s1_wood_fan_lift")
        res_short = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[(1100, "Ball_Wood", 42.5, 2.0, 15.0, 12), (1140, "Ball_Wood", 42.5, 2.2, 15.0, 12)],
            final_ball=("Ball_Wood", 42.5, 2.2, 15.0),
            max_wp_reached=12,
            total_wps=len(spec_fan.waypoints),
            steer_inputs=[(fr, 1, 0, 0, 0) for fr in range(1100, 1141)],
            last_frame=1140,
        )
        rep_short = vault_verify.evaluate_attack(spec_fan, res_short)
        self.assertEqual(rep_short["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertIn("insufficient observation window", rep_short["reason"])

    def test_blocked_and_breached_verdicts_and_flap_tip_detection(self):
        spec = self._attack("s1_paper_tip_drawbridge")
        # Full setup + attack input + engagement + observation window -> BLOCKED (exit 0).
        res_blocked = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[
                (1100, "Ball_Paper", 15.0, 2.0, 15.0, 13),
                (1150, "Ball_Paper", 21.5, 2.0, 15.0, 14),
                (1300, "Ball_Paper", 21.5, 2.0, 15.0, 14),
            ],
            final_ball=("Ball_Paper", 21.5, 2.0, 15.0),
            max_wp_reached=14,
            total_wps=len(spec.waypoints),
            steer_inputs=[(fr, 1, 0, 0, 0) for fr in range(1100, 1301)],
            body_trace={"P_Modul_25_Bridge001": [(1100, 24.41, -0.24, 14.98, -0.27), (1300, 24.41, -0.24, 14.98, -0.27)]},
            last_frame=1300,
        )
        rep_blocked = vault_verify.evaluate_attack(spec, res_blocked)
        self.assertEqual(rep_blocked["verdict"], vault_verify.VERDICT_BLOCKED)
        self.assertEqual(vault_verify.cheese_exit_code([rep_blocked]), 0)

        # Flap tips flat (m5 = 0.99) -> BREACHED (exit non-zero).
        res_breached = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=res_blocked.ball_trace,
            final_ball=res_blocked.final_ball,
            max_wp_reached=14,
            total_wps=len(spec.waypoints),
            steer_inputs=res_blocked.steer_inputs,
            body_trace={"P_Modul_25_Bridge001": [(1100, 24.41, -0.24, 14.98, -0.27), (1200, 29.0, -0.3, 14.98, 0.99)]},
            last_frame=1300,
        )
        rep_breached = vault_verify.evaluate_attack(spec, res_breached)
        self.assertEqual(rep_breached["verdict"], vault_verify.VERDICT_BREACHED)
        self.assertTrue(rep_breached["breached"])
        self.assertNotEqual(vault_verify.cheese_exit_code([rep_breached]), 0)

    def test_live_ivp_ball_stops_in_front_of_drawbridge_is_inconclusive(self):
        raw_nmo = os.environ.get("NMO_TEST_CLI", "")
        raw_game = os.environ.get("BALLANCE_GAME_DIR") or os.environ.get("BALLANCE_GAME") or ""
        nmo_bin = Path(raw_nmo) if raw_nmo else None
        game = Path(raw_game) if raw_game else None
        vault_nmo = REPO_ROOT / "maps/locksmith-vault/Locksmith_Vault.nmo"
        if not nmo_bin or not nmo_bin.is_file() or not game or not game.is_dir() or not vault_nmo.is_file():
            self.skipTest("requires NMO_TEST_CLI, BALLANCE_GAME_DIR, and Locksmith_Vault.nmo")

        spec = self._attack("s1_paper_tip_drawbridge")
        # Truncate the attack right before pushing into DB_FAN: Ball_Paper parks in P_CORR before the door.
        stopped_wps = spec.waypoints[:-1]
        res = vault_verify.run_ivp_trace(
            vault_nmo,
            stopped_wps,
            frames=1800,
            nmo_bin=nmo_bin,
            game_dir=game,
            libnmo_root=LIBNMO_ROOT,
        )
        rep = vault_verify.evaluate_attack(spec, res)
        self.assertEqual(rep["setup_ball"], "Ball_Paper")
        self.assertIsNotNone(rep["setup_frame"])
        self.assertEqual(rep["verdict"], vault_verify.VERDICT_INCONCLUSIVE, rep)
        self.assertFalse(rep["engaged"])
        self.assertNotEqual(vault_verify.cheese_exit_code([rep]), 0)

    def test_smuggle_rejects_future_backfill_and_disconnected_away_from_door_inputs(self):
        spec = self._attack("s1_smuggle_box_under_lintel")

        # 1. Box first observed at frame 300 MUST NOT backfill to frame 10!
        res_backfill = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[
                (10, "Ball_Wood", 15.0, 2.0, -5.0, 8),
                (50, "Ball_Wood", -20.0, 2.0, 0.0, 8),
            ],
            final_ball=("Ball_Wood", -20.0, 2.0, 0.0),
            max_wp_reached=8,
            total_wps=len(spec.waypoints),
            steer_inputs=[(fr, 1, 0, 0, 0) for fr in range(10, 400)],
            body_trace={"P_Box_MF001": [(300, 15.0, 2.5, 0.0, 1.0)]},
            last_frame=400,
        )
        self.assertIsNone(res_backfill.body_at("P_Box_MF001", 10))
        rep_bf = vault_verify.evaluate_attack(spec, res_backfill)
        self.assertEqual(rep_bf["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertIsNone(rep_bf["setup_frame"])

        # 2. Ball leaves the lintel door and presses keys 150f elsewhere -> MUST be INCONCLUSIVE, NOT BLOCKED.
        trace = [(300, "Ball_Wood", 15.0, 2.0, -5.0, 9)]
        # Briefly approaches door without +z drive, then leaves to z=-10 and presses keys for 150f.
        trace.append((320, "Ball_Wood", 15.0, 2.0, 4.0, 10))
        for fr in range(350, 560):
            trace.append((fr, "Ball_Wood", 15.0, 2.0, -10.0, 10))
        inputs = [(fr, 1, 0, 0, 0) for fr in range(350, 560)]  # `up` away from door, zero `left` at door
        res_away = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=trace,
            final_ball=("Ball_Wood", 15.0, 2.0, -10.0),
            max_wp_reached=10,
            total_wps=len(spec.waypoints),
            steer_inputs=inputs,
            body_trace={
                "P_Box_MF001": [(300, 15.0, 2.5, 0.0, 1.0), (320, 15.0, 2.5, 8.7, 1.0)],
                # Unrelated distant box with global z>12 MUST NOT cause false BREACHED.
                "P_Box_Far": [(300, -25.0, 2.5, 15.0, 1.0)],
            },
            last_frame=560,
        )
        rep_away = vault_verify.evaluate_attack(spec, res_away)
        self.assertEqual(rep_away["verdict"], vault_verify.VERDICT_INCONCLUSIVE)
        self.assertFalse(rep_away["breached"])

        # 3. Bound box actually crossing H_NE->P_CORR doorway [11.25..18.75, z>12] -> BREACHED.
        res_door = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=trace,
            final_ball=("Ball_Wood", 15.0, 2.0, 4.0),
            max_wp_reached=10,
            total_wps=len(spec.waypoints),
            steer_inputs=inputs,
            body_trace={"P_Box_MF001": [(300, 15.0, 2.5, 0.0, 1.0), (420, 15.0, 2.5, 12.6, 1.0)]},
            last_frame=560,
        )
        rep_door = vault_verify.evaluate_attack(spec, res_door)
        self.assertEqual(rep_door["verdict"], vault_verify.VERDICT_BREACHED)

    def test_squeeze_rejects_distant_unrelated_box_false_breach_and_catches_real_overtake(self):
        spec = self._attack("s1_squeeze_past_throat_box")

        # Codex's exact counterexample: throat box at x=-7.5, distant box at (-30, 20),
        # ball stays in H_W at x=-14..-13 with zero attack inputs -> MUST be INCONCLUSIVE, NOT BREACHED.
        res_far = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[
                (500, "Ball_Wood", -14.0, 2.0, 0.0, 4),
                (650, "Ball_Wood", -13.0, 2.0, 0.0, 4),
            ],
            final_ball=("Ball_Wood", -13.0, 2.0, 0.0),
            max_wp_reached=4,
            total_wps=len(spec.waypoints),
            steer_inputs=[(fr, 0, 0, 0, 0) for fr in range(500, 651)],
            body_trace={
                "P_Box_Throat": [(400, -7.5, 2.5, 0.0, 1.0)],
                "P_Box_Far": [(400, -30.0, 2.5, 20.0, 1.0)],
            },
            last_frame=650,
        )
        rep_far = vault_verify.evaluate_attack(spec, res_far)
        self.assertEqual(rep_far["verdict"], vault_verify.VERDICT_INCONCLUSIVE, rep_far)
        self.assertFalse(rep_far["breached"])

        # Real breach: ball passes H_THROAT exit plane (x > -3.75) while P_Box_Throat stays at x=-7.5.
        res_real = vault_verify.IvpRunResult(
            finished_frame=None,
            falls=[],
            events=[],
            ball_trace=[
                (500, "Ball_Wood", -14.0, 2.0, 0.0, 4),
                (580, "Ball_Wood", -2.5, 2.0, 0.5, 8),
            ],
            final_ball=("Ball_Wood", -2.5, 2.0, 0.5),
            max_wp_reached=8,
            total_wps=len(spec.waypoints),
            steer_inputs=[(fr, 1, 0, 0, 0) for fr in range(500, 581)],
            body_trace={"P_Box_Throat": [(400, -7.5, 2.5, 0.0, 1.0), (580, -7.5, 2.5, 0.0, 1.0)]},
            last_frame=580,
        )
        rep_real = vault_verify.evaluate_attack(spec, res_real)
        self.assertEqual(rep_real["verdict"], vault_verify.VERDICT_BREACHED)

    def test_cli_rejects_mutually_exclusive_cheese_and_witness_only_and_incomplete_suite(self):
        # Passing both --cheese-only and --witness-only MUST fail non-zero (never silently exit 0).
        with mock.patch.object(
            sys,
            "argv",
            [
                "verify.py",
                "--level",
                "dummy.nmo",
                "--nmo",
                "nmo",
                "--game",
                "game",
                "--libnmo",
                "libnmo",
                "--cheese-only",
                "--witness-only",
            ],
        ):
            with self.assertRaises(SystemExit) as ctx:
                vault_verify.main()
            self.assertNotEqual(ctx.exception.code, 0)

        # Missing or duplicate attack IDs in full-suite exit check MUST return non-zero.
        all_names = [a.name for a in vault_verify.locksmith_cheese_attacks()]
        self.assertEqual(len(all_names), 15)
        partial = [{"attack": name, "verdict": vault_verify.VERDICT_BLOCKED} for name in all_names[:-1]]
        self.assertNotEqual(vault_verify.cheese_exit_code(partial, expected_attacks=all_names), 0)
        dup = partial + [{"attack": all_names[0], "verdict": vault_verify.VERDICT_BLOCKED}]
        self.assertNotEqual(vault_verify.cheese_exit_code(dup, expected_attacks=all_names), 0)
        full = [{"attack": name, "verdict": vault_verify.VERDICT_BLOCKED} for name in all_names]
        self.assertEqual(vault_verify.cheese_exit_code(full, expected_attacks=all_names), 0)


def board_fingerprint(project: Path) -> str:
    """Hash unpacked object bindings and oriented faces independently of OBJ index order."""
    scene = json.loads((project / "manifest.json").read_text(encoding="utf-8"))
    meshes = {}
    for path in sorted((project / "meshes").glob("*.obj")):
        attributes = {"v": [], "vt": [], "vn": []}
        faces = []
        material = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            fields = line.split()
            if not fields:
                continue
            key, *args = fields
            if key in attributes:
                attributes[key].append(tuple(round(float(x) * 100000) for x in args))
            elif key == "usemtl":
                material = " ".join(args)
            elif key == "f":
                corners = [tuple(attributes[k][int(idx) - 1] if idx else ()
                                 for k, idx in zip(("v", "vt", "vn"), token.split("/")))
                           for token in args]
                faces.append((material, min(corners[i:] + corners[:i] for i in range(len(corners)))))
        meshes[path.name] = sorted(faces)
    return hashlib.sha256(json.dumps([scene, meshes], sort_keys=True).encode()).hexdigest()


class Phase1BDualRunAndRoomsBackendTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("BTK_BIN"), "set BTK_BIN to the native CLI")
    def test_gridboard_sector_specs_match_libnmo_derive_board_semantics(self):
        from tools.puzzle.demo_vault import SECTOR_ENTRY_BALLS, build_locksmith_vault_board

        board = build_locksmith_vault_board()
        for sec, spec in board.to_sector_specs(SECTOR_ENTRY_BALLS):
            sem = board.native_semantics(sec)
            self.assertEqual(
                {(e.u, e.v, e.kind, e.latch_id, e.pit_id) for e in spec.edges},
                {(e["u"], e["v"], e["kind"], e["latch_id"], e["pit_id"]) for e in sem["edges"]},
            )
            self.assertEqual(
                {(p.pusher_room, p.from_room, p.to_room, p.player_follows) for p in spec.box_pushes},
                {(p["pusher_room"], p["from_room"], p["to_room"], p["player_follows"]) for p in sem["box_pushes"]},
            )
            self.assertEqual(
                {
                    (p.pusher_room, p.from_room, p.to_room, p.requires_latch, p.requires_pit, p.player_follows)
                    for p in spec.free_ball_pushes
                },
                {
                    (p["pusher_room"], p["from_room"], p["to_room"], p["requires_latch"], p["requires_pit"], p["player_follows"])
                    for p in sem["free_ball_pushes"]
                },
            )
            self.assertEqual(
                {(p.id, p.capacity, p.entries) for p in spec.pits},
                {(p["id"], p["capacity"], tuple(tuple(e) for e in p["entries"])) for p in sem["pits"]},
            )
            self.assertEqual(list(spec.box_starts), [b["start_tile"] for b in sem["boxes"]])

    def test_compile_level_matches_pre_migration_board_and_emits_gameplay_semantics(self):
        elements = Path(os.environ.get("BALLANCE_ELEMENTS_DIR", "/tmp/ballance-puzzle-proto/_elements"))
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        if not elements.is_dir() or not nmo_bin.is_file():
            self.skipTest("requires NMO_TEST_CLI and extracted elements")
        from tools.puzzle.kit import GridBoard

        def _make_board() -> GridBoard:
            b = GridBoard("DualRunStopperBoard")
            b.add_tile("T0", -20.0, 0.0, 0.0, size=14.78, native_pad="Floor_Start")
            b.add_tile("T1", -5.0, 0.0, 0.0, size=5.0, no_walls=True)
            b.add_checkpoint("CP1", 5.0, 0.0, 0.0, "+x", sector_before=1, sector_after=2)
            b.add_tile("T2", 15.0, 0.0, 0.0, size=5.0, no_walls=True, sector=2)
            b.tiles["T0"].stopper_sides.add("+x")
            b.tiles["T1"].stopper_sides.add("+x")
            b.tiles["CP1"].stopper_sides.add("+x")
            b.connect("T0", "T1", "+x", "open")
            b.connect("T1", "CP1", "+x", "open")
            b.connect("CP1", "T2", "+x", "open", sector=2)
            b.set_start("T0", "+x")
            b.set_goal("T2", "+x")
            return b

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res_uni = _make_board().compile_level(
                root / "uni", elements, nmo_bin, LIBNMO_ROOT, backend="unified"
            )
            # Independently built with BallanceToolkit 6e5d489, ballance.rooms.board.compile_board.
            # The older hand-written kit backend predates bordered floors and material pruning.
            unpacked = root / "unpacked"
            result = maps_mod.btk_json("unpack", res_uni["nmo"], "-o", unpacked,
                                       "--nmo", nmo_bin, env=dict(os.environ))
            self.assertFalse(result["warnings"])
            self.assertEqual(board_fingerprint(unpacked),
                             "36d5aec6924985dc6e51b03c8d784fe3ab1e19b2a6f681121720e453d77ba6a3")
            if legacy_elements := os.environ.get("BALLANCE_LEGACY_ELEMENTS_DIR"):
                from ballance.core.nmo import Nmo
                from ballance.rooms.board import compile_board
                from ballance.verify.compare import compare_nmo

                ref = compile_board(_make_board(), root / "ref", Path(legacy_elements), nmo_bin)
                rep = compare_nmo(ref["nmo"], res_uni["nmo"], Nmo(str(nmo_bin)))
                self.assertTrue(rep.equal, rep.format_report())
            sem_path = root / "uni" / "gameplay_semantics.json"
            self.assertTrue(sem_path.is_file())
            sem = json.loads(sem_path.read_text(encoding="utf-8"))
            self.assertEqual(
                {s["entity_id"] for s in sem["stoppers"]},
                {"board/stopper/T0/+x", "board/stopper/T1/+x", "board/stopper/CP1/+x"},
            )
            for s in sem["stoppers"]:
                self.assertEqual(s["native_objects"], ["A01_Stopper_01"])

    def test_maps_compare_binary_map_is_readonly_verified(self):
        nmo_bin = Path(os.environ.get("NMO_TEST_CLI", ""))
        if not nmo_bin.is_file():
            self.skipTest("requires NMO_TEST_CLI")
        with tempfile.TemporaryDirectory() as tmp:
            res, dirs = maps_mod.compare_one(
                "plates-recovery-experiment",
                LIBNMO_ROOT,
                nmo_bin,
                Path(tmp),
                Path(tmp),
                Path(tmp),
                mode="dual",
            )
            self.assertTrue(res["passed"])
            self.assertEqual(res["mode"], "readonly")
            self.assertEqual(dirs, [])


if __name__ == "__main__":
    unittest.main()
