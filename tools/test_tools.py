"""Regression tests for BallanceMaps build, cache ownership, shadow gates, and puzzle kit."""

from __future__ import annotations

import argparse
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

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
if (LIBNMO_ROOT / "apps/ballance").is_dir() and str(LIBNMO_ROOT / "apps/ballance") not in sys.path:
    sys.path.insert(0, str(LIBNMO_ROOT / "apps/ballance"))

import maps as maps_mod
from tools.puzzle import kit
from tools.puzzle.solver import BoxPushRule


class ElementsCacheOwnershipTests(unittest.TestCase):
    def _fake_extract(self, cmd, **_kwargs):
        out_idx = cmd.index("-o") + 1
        staging = Path(cmd[out_idx])
        from ballance.extract.elements import every_kind
        from ballance.game.resources import catalog, identity

        (staging / "resource_index.json").write_text(
            json.dumps({"schema_version": 1, "resources": {k: {"description_sha256": identity(v), "sources": {}, "assets": {}} for k, v in catalog().items()}}),
            encoding="utf-8",
        )
        for kind in every_kind():
            (staging / f"{kind}.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 0 1\nf 1 2 3\n", encoding="utf-8")

    def test_refuses_unowned_mixed_directory_and_preserves_sentinel_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "mixed_dir"
            el.mkdir()
            sentinel = el / "user_notes.txt"
            sentinel_bytes = b"do-not-delete-unrelated-user-file\x00\xff"
            sentinel.write_bytes(sentinel_bytes)
            (el / "resource_index.json").write_text("{corrupt", encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "non-owned"):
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

            with self.assertRaisesRegex(RuntimeError, "non-cache"):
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
        from ballance.extract.elements import every_kind
        from ballance.game.resources import catalog, identity

        with tempfile.TemporaryDirectory() as tmp:
            el = Path(tmp) / "incomplete_cache"
            el.mkdir()
            (el / maps_mod.ELEMENTS_CACHE_MARKER).write_text(
                json.dumps({"owner": maps_mod.ELEMENTS_CACHE_OWNER, "schema_version": 1}),
                encoding="utf-8",
            )
            for kind in every_kind():
                (el / f"{kind}.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 0 1\nf 1 2 3\n", encoding="utf-8")
            # Deliberately omit 'sources' and 'assets' from every resource record.
            bad_records = {
                name: {"description_sha256": identity(spec)}
                for name, spec in catalog().items()
            }
            (el / "resource_index.json").write_text(
                json.dumps({"schema_version": 1, "resources": bad_records}),
                encoding="utf-8",
            )
            called = {"extract": False}

            def _record_extract(cmd, **kwargs):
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


if __name__ == "__main__":
    unittest.main()
