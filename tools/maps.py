#!/usr/bin/env python3
"""Unified CLI for managing, verifying, building, syncing, and packaging BallanceMaps."""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import importlib.util
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
MAPS_DIR = REPO_ROOT / "maps"
CATALOG_PATH = REPO_ROOT / "catalog.json"

DEFAULT_LIBNMO = Path(os.environ.get("LIBNMO_ROOT", str(REPO_ROOT.parent / "libnmo")))
DEFAULT_GAME = Path(os.environ.get("BALLANCE_GAME", str(REPO_ROOT.parent / "Ballance")))
DEFAULT_NMO_CANDIDATES = [
    os.environ.get("NMO_BIN", ""),
    str(DEFAULT_LIBNMO / "build/cli/nmo"),
]

# Stock Ballance PH_Groups (23 standard groups)
STOCK_PH_GROUPS = {
    "P_Extra_Life",
    "P_Extra_Point",
    "P_Trafo_Paper",
    "P_Trafo_Stone",
    "P_Trafo_Wood",
    "P_Ball_Paper",
    "P_Ball_Stone",
    "P_Ball_Wood",
    "P_Box",
    "P_Dome",
    "P_Modul_01",
    "P_Modul_03",
    "P_Modul_08",
    "P_Modul_17",
    "P_Modul_18",
    "P_Modul_19",
    "P_Modul_25",
    "P_Modul_26",
    "P_Modul_29",
    "P_Modul_30",
    "P_Modul_34",
    "P_Modul_37",
    "P_Modul_41",
}

ALLOWED_NON_PH_GROUPS = {
    "PS_Levelstart",
    "PE_Levelende",
    "PC_Checkpoints",
    "PR_Resetpoints",
    "Phys_Floors",
    "Phys_FloorRails",
    "Phys_FloorStopper",
    "Shadow",
    "DepthTestCubes",
    "Sound_RollID_01",
    "Sound_HitID_01",
    "Sound_RollID_02",
    "Sound_HitID_02",
    "Sound_RollID_03",
    "Sound_HitID_03",
    "SkyLayer",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def resolve_nmo(explicit: str | None) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    for cand in DEFAULT_NMO_CANDIDATES:
        if cand:
            p = Path(cand)
            if p.is_file():
                return p
    found = shutil.which("nmo")
    return Path(found) if found else None


def default_work_dir() -> Path:
    env_dir = os.environ.get("BALLANCE_MAPS_WORK_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return Path(tempfile.gettempdir()) / "ballance-maps-build"


def default_elements_dir() -> Path:
    env_dir = os.environ.get("BALLANCE_MAPS_ELEMENTS_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return Path(tempfile.gettempdir()) / "ballance-maps-elements"


def nmo_env(libnmo: Path) -> dict[str, str]:
    env = dict(os.environ)
    data_dir = libnmo / "data"
    if data_dir.is_dir():
        env["NMO_DATA_DIR"] = str(data_dir)
    env["LIBNMO_ROOT"] = str(libnmo)
    return env


def load_manifest(slug: str) -> dict[str, Any]:
    path = MAPS_DIR / slug / "map.json"
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def parse_iso_timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("missing created_at timestamp")
    return datetime.fromisoformat(value)


def list_slugs() -> list[str]:
    items: list[tuple[datetime, str]] = []
    for p in MAPS_DIR.iterdir():
        if p.is_dir() and (p / "map.json").is_file():
            m = json.loads((p / "map.json").read_text(encoding="utf-8"))
            ts = parse_iso_timestamp(m["created_at"]) if m.get("created_at") else datetime.max
            items.append((ts, p.name))
    items.sort(key=lambda item: (item[0], item[1]))
    return [slug for _, slug in items]


def read_nmo_header(nmo_file: Path) -> dict[str, Any]:
    with nmo_file.open("rb") as f:
        head = f.read(40)
    if len(head) < 40 or head[:8] != b"Nemo Fi\x00":
        raise ValueError(f"Invalid Virtools NMO header: {nmo_file}")
    crc, ck_ver, file_ver, file_ver2, write_mode, hdr1_pack, data_pack, data_unpack = struct.unpack(
        "<8I", head[8:40]
    )
    return {
        "crc": crc,
        "ck_version": ck_ver,
        "file_version": file_ver,
        "file_version2": file_ver2,
        "file_write_mode": write_mode,
        "compressed": write_mode != 0 and data_pack < data_unpack,
        "hdr1_pack_size": hdr1_pack,
        "data_pack_size": data_pack,
        "data_unpack_size": data_unpack,
    }


def inspect_nmo_stats(nmo: Path, nmo_file: Path, env: dict[str, str]) -> dict[str, Any]:
    hdr = read_nmo_header(nmo_file)
    info = json.loads(
        subprocess.check_output([str(nmo), "file", "info", "-f", "json", str(nmo_file)], text=True, env=env)
    )["data"]
    grps = json.loads(
        subprocess.check_output([str(nmo), "group", "list", "-f", "json", str(nmo_file)], text=True, env=env)
    )["data"]["groups"]
    behs = json.loads(
        subprocess.check_output([str(nmo), "behavior", "list", "-f", "json", str(nmo_file)], text=True, env=env)
    )["data"]
    by_name = {g["name"]: g.get("member_count", g.get("members", g.get("count", 0))) for g in grps}
    sectors = sum(1 for name in by_name if name.startswith("Sector_"))
    unknown = sorted(
        name
        for name in by_name
        if name not in STOCK_PH_GROUPS
        and name not in ALLOWED_NON_PH_GROUPS
        and not name.startswith("Sector_")
    )
    # Check that no Shadow-group object shares a CKMesh with any other CK3dObject
    # (Virtools TT Simple Shadow / TT RealShadowMapping mutate the CKMesh directly).
    shared_shadow_details: list[list[str]] = []
    shadow_grp = next((g for g in grps if g["name"] == "Shadow"), None)
    if shadow_grp is not None:
        raw_shadow_members = json.loads(
            subprocess.check_output(
                [str(nmo), "group", "show", "--id", str(shadow_grp["id"]), "-f", "json", str(nmo_file)],
                text=True,
                env=env,
            )
        )["data"]["members"]
        shadow_ids = {m["id"] for m in raw_shadow_members if m.get("id") is not None}
        shadow_names = {m["name"] for m in raw_shadow_members}
        objs = json.loads(
            subprocess.check_output(
                [str(nmo), "object", "export", "--class", "CK3dObject", "-f", "json", str(nmo_file)],
                text=True,
                env=env,
            )
        )["data"]["objects"]
        by_mesh: dict[int, list[tuple[int | None, str]]] = {}
        for obj in objs:
            fields = {f["name"]: f.get("value") for f in obj.get("fields", [])}
            mesh_id = fields.get("current_mesh")
            if mesh_id:
                by_mesh.setdefault(int(mesh_id), []).append((obj.get("id"), obj["name"]))
        shared_shadow_details = sorted(
            sorted(name for _, name in peers)
            for peers in by_mesh.values()
            if len(peers) > 1
            and any((oid in shadow_ids if oid is not None else name in shadow_names) for oid, name in peers)
        )
    return {
        "file_version": hdr["file_version"],
        "compressed": hdr["compressed"],
        "objects": info.get("object_count", info.get("objects")),
        "groups": len(grps),
        "behaviors": int(behs.get("count", 0)),
        "sectors": sectors,
        "checkpoints": by_name.get("PC_Checkpoints", 0),
        "extra_points": by_name.get("P_Extra_Point", 0),
        "extra_lives": by_name.get("P_Extra_Life", 0),
        "unknown_groups": unknown,
        "shared_shadow_meshes": len(shared_shadow_details),
        "shared_shadow_details": shared_shadow_details,
    }


def refresh_catalog(nmo: Path | None, libnmo: Path) -> list[dict[str, Any]]:
    env = nmo_env(libnmo)
    entries: list[dict[str, Any]] = []
    for slug in list_slugs():
        mdir = MAPS_DIR / slug
        manifest_path = mdir / "map.json"
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        nmo_path = mdir / m["file"]
        assert nmo_path.is_file(), f"Missing NMO file: {nmo_path}"
        m["size_bytes"] = nmo_path.stat().st_size
        m["sha256"] = sha256_file(nmo_path)
        previews_dir = mdir / "previews"
        m["previews"] = (
            sorted(f"previews/{p.name}" for p in previews_dir.glob("*.png"))
            if previews_dir.is_dir()
            else []
        )
        m["readme"] = "README.md" if (mdir / "README.md").is_file() else None
        m["readme_zh"] = "README_zh-CN.md" if (mdir / "README_zh-CN.md").is_file() else None
        if nmo is not None:
            stats = inspect_nmo_stats(nmo, nmo_path, env)
            assert not stats["unknown_groups"], f"{slug} has non-stock groups: {stats['unknown_groups']}"
            m["uses_scripts"] = stats["behaviors"] > 0
            m["stats"] = {
                "sectors": stats["sectors"],
                "checkpoints": stats["checkpoints"],
                "extra_points": stats["extra_points"],
                "extra_lives": stats["extra_lives"],
                "objects": stats["objects"],
                "groups": stats["groups"],
                "behaviors": stats["behaviors"],
            }
        else:
            m.setdefault("uses_scripts", m["build"]["kind"] == "scripted")
        m["format"] = "virtools-v8"
        m.pop("stock_levelinit_only", None)
        save_json(manifest_path, m)
        entries.append(
            {
                "id": m["id"],
                "name": m["name"],
                "created_at": m["created_at"],
                "file": f"maps/{slug}/{m['file']}",
                "filename": m["file"],
                "readme": f"maps/{slug}/{m['readme']}" if m["readme"] else None,
                "readme_zh": f"maps/{slug}/{m['readme_zh']}" if m["readme_zh"] else None,
                "uses_scripts": m["uses_scripts"],
                "build_kind": m["build"]["kind"],
                "size_bytes": m["size_bytes"],
                "sha256": m["sha256"],
                "stats": m.get("stats", {}),
                "summary": m.get("summary", ""),
            }
        )
    catalog = {
        "schema_version": 1,
        "format": "virtools-v8",
        "sort": "created_at",
        "maps": entries,
    }
    save_json(CATALOG_PATH, catalog)
    return entries


def cmd_list(args: argparse.Namespace) -> int:
    slugs = list_slugs()
    print(f"{'Created':16s} {'Slug':28s} {'Name':28s} {'Type':9s} {'Kind':10s} {'Sec':>3s} {'Pts':>3s} {'Life':>4s} {'Size':>9s}")
    print("-" * 119)
    for slug in slugs:
        m = load_manifest(slug)
        st = m.get("stats", {})
        kb = m.get("size_bytes", 0) / 1024.0
        created = parse_iso_timestamp(m["created_at"]).strftime("%Y-%m-%d %H:%M")
        map_type = "scripted" if m.get("uses_scripts") else "standard"
        print(
            f"{created:16s} {slug:28s} {m['name']:28s} {map_type:9s} {m['build']['kind']:10s} "
            f"{st.get('sectors', '-'):>3} {st.get('extra_points', '-'):>3} "
            f"{st.get('extra_lives', '-'):>4} {kb:7.1f} KB"
        )
    scripted_count = sum(1 for slug in slugs if load_manifest(slug).get("uses_scripts"))
    print(f"\nTotal: {len(slugs)} maps ({len(slugs) - scripted_count} standard, {scripted_count} scripted; sorted by created_at)")
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    nmo = resolve_nmo(args.nmo)
    libnmo = Path(args.libnmo).resolve()
    entries = refresh_catalog(nmo, libnmo)
    print(f"Updated {len(entries)} map manifests and {CATALOG_PATH.name}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    libnmo = Path(args.libnmo).resolve()
    env = nmo_env(libnmo)
    nmo = None if args.skip_nmo else resolve_nmo(args.nmo)
    if not args.skip_nmo and nmo is None:
        print("ERROR: nmo CLI not found; pass --nmo <path> or --skip-nmo", file=sys.stderr)
        return 2

    # 1. Reject accidentally committed retail Levelinit.nmo files
    stray = [str(p.relative_to(REPO_ROOT)) for p in REPO_ROOT.rglob("*Levelinit*")]
    if stray:
        print(f"ERROR: Found stray Levelinit files: {stray}", file=sys.stderr)
        return 1

    # 2. Verify catalog.json matches maps/*/map.json
    if not CATALOG_PATH.is_file():
        print("ERROR: catalog.json is missing; run 'tools/maps.py catalog'", file=sys.stderr)
        return 1
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_by_id = {entry["id"]: entry for entry in catalog.get("maps", [])}

    slugs = list_slugs()
    cat_ids = [entry["id"] for entry in catalog.get("maps", [])]
    if cat_ids != slugs:
        print("ERROR: catalog.json entries or chronological order mismatch with maps/ directories", file=sys.stderr)
        return 1

    errors = 0
    for slug in slugs:
        mdir = MAPS_DIR / slug
        m = load_manifest(slug)
        try:
            parse_iso_timestamp(m.get("created_at", ""))
        except ValueError:
            print(f"[FAIL] {slug}: invalid or missing created_at in map.json", file=sys.stderr)
            errors += 1
            continue
        if m["created_at"] != cat_by_id[slug].get("created_at"):
            print(f"[FAIL] {slug}: created_at mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue
        nmo_path = mdir / m["file"]
        if not nmo_path.is_file():
            print(f"[FAIL] {slug}: missing {m['file']}", file=sys.stderr)
            errors += 1
            continue

        actual_size = nmo_path.stat().st_size
        actual_sha = sha256_file(nmo_path)
        if actual_size != m.get("size_bytes") or actual_sha != m.get("sha256"):
            print(f"[FAIL] {slug}: size/sha256 mismatch with map.json", file=sys.stderr)
            errors += 1
            continue
        if actual_sha != cat_by_id[slug].get("sha256"):
            print(f"[FAIL] {slug}: sha256 mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue
        if m.get("id") != slug:
            print(f"[FAIL] {slug}: map.json id={m.get('id')!r} does not match directory", file=sys.stderr)
            errors += 1
            continue
        if not isinstance(m.get("uses_scripts"), bool):
            print(f"[FAIL] {slug}: map.json missing boolean uses_scripts; run 'tools/maps.py catalog'", file=sys.stderr)
            errors += 1
            continue
        if cat_by_id[slug].get("uses_scripts") != m["uses_scripts"]:
            print(f"[FAIL] {slug}: uses_scripts mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue

        # Verify Virtools 2.1 File Version 8 binary header even without nmo CLI.
        try:
            hdr = read_nmo_header(nmo_path)
        except ValueError as err:
            print(f"[FAIL] {slug}: {err}", file=sys.stderr)
            errors += 1
            continue
        if hdr["file_version"] != 8 or hdr["ck_version"] != 0x13022002:
            print(f"[FAIL] {slug}: expected Virtools 2.1 v8 compressed header, got {hdr}", file=sys.stderr)
            errors += 1
            continue

        # Verify bilingual READMEs exist and match map.json & catalog.json.
        missing_readmes = [
            name for name in ("README.md", "README_zh-CN.md") if not (mdir / name).is_file()
        ]
        if missing_readmes:
            print(f"[FAIL] {slug}: missing required bilingual README(s): {missing_readmes}", file=sys.stderr)
            errors += 1
            continue
        if m.get("readme") != "README.md" or m.get("readme_zh") != "README_zh-CN.md":
            print(f"[FAIL] {slug}: map.json readme/readme_zh fields out of sync; run 'tools/maps.py catalog'", file=sys.stderr)
            errors += 1
            continue
        if (
            cat_by_id[slug].get("readme") != f"maps/{slug}/README.md"
            or cat_by_id[slug].get("readme_zh") != f"maps/{slug}/README_zh-CN.md"
        ):
            print(f"[FAIL] {slug}: catalog.json readme/readme_zh fields out of sync; run 'tools/maps.py catalog'", file=sys.stderr)
            errors += 1
            continue

        # Verify previews exist and match map.json.
        previews = m.get("previews", [])
        if not previews:
            print(f"[FAIL] {slug}: missing preview images in previews/", file=sys.stderr)
            errors += 1
            continue
        missing_previews = [rel for rel in previews if not (mdir / rel).is_file()]
        if missing_previews:
            print(f"[FAIL] {slug}: listed preview(s) missing on disk: {missing_previews}", file=sys.stderr)
            errors += 1
            continue

        # Check no route.json has custom dynamics overrides
        route_json = mdir / "src/route.json"
        if route_json.is_file():
            rdata = json.loads(route_json.read_text(encoding="utf-8"))
            mech = rdata.get("mechanisms")
            if isinstance(mech, dict) and mech.get("instances"):
                print(f"[FAIL] {slug}: src/route.json contains unsupported mechanisms.instances overrides", file=sys.stderr)
                errors += 1
                continue

        if nmo is not None:
            val = subprocess.run(
                [str(nmo), "validate", "all", str(nmo_path)],
                env=env,
                text=True,
                capture_output=True,
            )
            if val.returncode != 0:
                print(f"[FAIL] {slug}: nmo validate all failed:\n{val.stdout}\n{val.stderr}", file=sys.stderr)
                errors += 1
                continue
            stats = inspect_nmo_stats(nmo, nmo_path, env)
            if stats["unknown_groups"]:
                print(f"[FAIL] {slug}: non-stock PH groups: {stats['unknown_groups']}", file=sys.stderr)
                errors += 1
                continue
            if stats["checkpoints"] < 1:
                print(
                    f"[FAIL] {slug}: has 0 checkpoints (PC_Checkpoints < 1 breaks Ballance's ESC pause menu)",
                    file=sys.stderr,
                )
                errors += 1
                continue
            if stats["shared_shadow_meshes"] > 0:
                print(
                    f"[FAIL] {slug}: {stats['shared_shadow_meshes']} Shadow mesh(es) shared across objects "
                    f"(causes ghost ball shadows): {stats['shared_shadow_details'][:5]}",
                    file=sys.stderr,
                )
                errors += 1
                continue
            # Run libnmo's full Virtools 2.1 level check when libnmo/apps/ballance is available.
            ballance_pkg = libnmo / "apps/ballance"
            if ballance_pkg.is_dir():
                if str(ballance_pkg) not in sys.path:
                    sys.path.insert(0, str(ballance_pkg))
                os.environ.update(env)
                from ballance.core.nmo import Nmo
                from ballance.extract.check import check as level_check

                lvl_rep = level_check(nmo_path, Nmo(str(nmo)))
                lvl_errs = [it for it in lvl_rep.items if it["severity"] == "error"]
                if lvl_errs:
                    print(
                        f"[FAIL] {slug}: level_check reported {len(lvl_errs)} error(s): "
                        + "; ".join(f"{it['code']}: {it['message']}" for it in lvl_errs[:5]),
                        file=sys.stderr,
                    )
                    errors += 1
                    continue
            actual_scripted = stats["behaviors"] > 0
            if actual_scripted != m["uses_scripts"]:
                print(
                    f"[FAIL] {slug}: uses_scripts={m['uses_scripts']} but .nmo has {stats['behaviors']} behaviors",
                    file=sys.stderr,
                )
                errors += 1
                continue
            kind_tag = f"scripted/{stats['behaviors']} BBs" if actual_scripted else "standard"
            print(
                f"[PASS] {slug:28s} ({actual_size/1024:6.1f} KB, v8, {kind_tag}, "
                f"{stats['sectors']} sectors, {stats['groups']} stock groups, {len(previews)} previews)"
            )
        else:
            kind_tag = "scripted" if m["uses_scripts"] else "standard"
            print(
                f"[PASS] {slug:28s} ({actual_size/1024:6.1f} KB, v8 header, {kind_tag}, "
                f"hash OK, {len(previews)} previews)"
            )

    if errors:
        print(f"\nVerification FAILED with {errors} error(s).", file=sys.stderr)
        return 1
    print(f"\nAll {len(slugs)} maps verified cleanly.")
    return 0


def ensure_elements(elements_dir: Path, game: Path, libnmo: Path, nmo: Path, env: dict[str, str]) -> None:
    index_path = elements_dir / "resource_index.json"
    if index_path.is_file() and (elements_dir / "PS_FourFlames.obj").is_file():
        try:
            ballance_pkg = str(libnmo / "apps/ballance")
            if ballance_pkg not in sys.path:
                sys.path.insert(0, ballance_pkg)
            from ballance.game.resources import catalog, identity

            records = json.loads(index_path.read_text(encoding="utf-8")).get("resources", {})
            if all(
                records.get(name, {}).get("description_sha256") == identity(spec)
                for name, spec in catalog().items()
            ):
                return
            print(f"Resource catalog changed; refreshing stock Ballance elements in {elements_dir} ...")
        except Exception:
            pass
    else:
        print(f"Extracting stock Ballance elements to {elements_dir} ...")
    elements_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            str(libnmo / "apps/ballance/scripts/ballance_level_elements.py"),
            str(game),
            "-o",
            str(elements_dir),
            "--nmo",
            str(nmo),
        ],
        cwd=libnmo,
        env=env,
        check=True,
    )


def build_one(
    slug: str,
    libnmo: Path,
    nmo: Path,
    game: Path,
    elements_dir: Path,
    work_root: Path,
) -> None:
    mdir = MAPS_DIR / slug
    m = load_manifest(slug)
    build = m["build"]
    kind = build["kind"]
    if kind == "binary":
        print(f"[SKIP] {slug}: binary-only map (no route generator); validating existing {m['file']}")
        return

    env = nmo_env(libnmo)
    work_dir = work_root / slug
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True)

    if kind == "puzzle":
        module_name = build["module"]
        out_nmo = mdir / m["file"]
        puzzle_env = {
            **env,
            "PYTHONPATH": f"{REPO_ROOT}{os.pathsep}{env.get('PYTHONPATH', '')}".rstrip(os.pathsep),
        }
        subprocess.run(
            [
                sys.executable,
                "-m",
                module_name,
                "--build",
                str(work_dir),
                "--elements",
                str(elements_dir),
                "--nmo",
                str(nmo),
                "--libnmo",
                str(libnmo),
            ],
            cwd=REPO_ROOT,
            env=puzzle_env,
            check=True,
        )
        shutil.copyfile(work_dir / "Level_01.NMO", out_nmo)
        subprocess.run([str(nmo), "validate", "all", str(out_nmo)], cwd=libnmo, env=env, check=True)
        print(f"[BUILT] {slug} -> {out_nmo.relative_to(REPO_ROOT)} ({out_nmo.stat().st_size / 1024:.1f} KB)")
        return

    sdir = mdir / "src"
    route_path = sdir / build.get("route", "route.json")

    # Step 1: run generator / patcher if configured
    if build.get("generator"):
        gen_cmd = [sys.executable, str(sdir / build["generator"]), *build.get("generator_args", [])]
        print(f"  Running generator: {' '.join(gen_cmd)}")
        subprocess.run(gen_cmd, cwd=sdir, env=env, check=True)

    # Step 2: run ballance_build_level.py
    raw_nmo = work_dir / "Level_01_raw.NMO"
    build_cmd = [
        sys.executable,
        str(libnmo / "apps/ballance/scripts/ballance_build_level.py"),
        str(route_path),
        str(work_dir),
        "--elements",
        str(elements_dir),
        "--game",
        str(game),
        "--name",
        m["name"],
        "--nmo",
        str(nmo),
    ]
    if kind != "sculpted":
        build_cmd += ["--pack", str(raw_nmo)]
    if build.get("strict_check"):
        build_cmd.append("--strict-check")
    subprocess.run(build_cmd, cwd=libnmo, env=env, check=True)

    # Reject builds that emit external dynamics sidecars
    if (work_dir / "native_dynamics.json").exists() or (work_dir / "3D Entities").exists():
        raise RuntimeError(f"{slug}: build produced external dynamics sidecars — forbidden!")

    # Step 3: optional sculpt or train-script post-processing
    to_compress = raw_nmo
    if kind == "sculpted":
        sculpt_dir = work_root / f"{slug}_sculpted"
        if sculpt_dir.exists():
            shutil.rmtree(sculpt_dir)
        subprocess.run(
            [sys.executable, str(sdir / build["sculpt_script"]), str(work_dir), str(sculpt_dir)],
            cwd=sdir,
            env=env,
            check=True,
        )
        sculpted_nmo = sculpt_dir / "Level_01_raw.NMO"
        subprocess.run(
            [str(nmo), "patch", "apply", "--project", str(sculpt_dir / "manifest.json"), "-o", str(sculpted_nmo)],
            cwd=libnmo,
            env=env,
            check=True,
        )
        to_compress = sculpted_nmo
    elif kind == "scripted":
        scripted_nmo = work_dir / "Level_01_scripted.NMO"
        spec = importlib.util.spec_from_file_location("animate_trains", sdir / build["trains_script"])
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        trains_cfg = json.loads((sdir / build["trains_config"]).read_text(encoding="utf-8"))
        train_specs = []
        for cfg in trains_cfg:
            legs = mod.shuttle_legs(
                tuple(cfg["start"]),
                tuple(cfg["station"]),
                tuple(cfg["end"]),
                cruise_speed=float(cfg["cruise_speed"]),
                accel_dist=float(cfg["accel_dist"]),
                station_dwell_ms=float(cfg["station_dwell_ms"]),
                end_dwell_ms=float(cfg["end_dwell_ms"]),
            )
            train_specs.append(
                {
                    "object_name": cfg["object_name"],
                    "script_name": cfg["script_name"],
                    "legs": legs,
                    "initial_delay_ms": float(cfg.get("initial_delay_ms", 0.0)),
                }
            )
        mod.attach_train_scripts(
            raw_nmo,
            scripted_nmo,
            train_specs,
            nmo_bin=str(nmo),
            data_dir=str(libnmo / "data"),
        )
        to_compress = scripted_nmo

    # Step 4: finalize Virtools v8 NMO and validate
    out_nmo = mdir / m["file"]
    subprocess.run(
        [str(nmo), "convert", "copy", "--compress", "9", "--validate", "-o", str(out_nmo), str(to_compress)],
        cwd=libnmo,
        env=env,
        check=True,
    )
    subprocess.run([str(nmo), "validate", "all", str(out_nmo)], cwd=libnmo, env=env, check=True)
    print(f"[BUILT] {slug} -> {out_nmo.relative_to(REPO_ROOT)} ({out_nmo.stat().st_size / 1024:.1f} KB)")


def cmd_build(args: argparse.Namespace) -> int:
    libnmo = Path(args.libnmo).resolve()
    game = Path(args.game).resolve()
    nmo = resolve_nmo(args.nmo)
    if nmo is None:
        print("ERROR: nmo CLI not found; pass --nmo <path>", file=sys.stderr)
        return 2
    use_default_work = not args.work_dir
    work_root = Path(args.work_dir).resolve() if args.work_dir else default_work_dir()
    elements_dir = Path(args.elements).resolve() if args.elements else default_elements_dir()

    targets = list_slugs() if args.all else args.slugs
    if not targets:
        print("ERROR: specify map slug(s) or --all", file=sys.stderr)
        return 2

    env = nmo_env(libnmo)
    ensure_elements(elements_dir, game, libnmo, nmo, env)
    for slug in targets:
        build_one(slug, libnmo, nmo, game, elements_dir, work_root)

    refresh_catalog(nmo, libnmo)
    if not args.keep_work:
        for slug in targets:
            for sub in (work_root / slug, work_root / f"{slug}_sculpted"):
                if sub.exists():
                    shutil.rmtree(sub)
        if use_default_work and work_root.is_dir():
            try:
                work_root.rmdir()
            except OSError:
                pass
    return 0


def resolve_maps_target(target: Path) -> tuple[Path, Path | None]:
    if target.suffix == ".app" and (target / "Contents/Resources").is_dir():
        return target / "Contents/Resources/ModLoader/Maps", target
    if (target / "ModLoader").is_dir() and (target / "base.cmo").is_file():
        return target / "ModLoader/Maps", None
    return target, None


def cmd_sync(args: argparse.Namespace) -> int:
    target = Path(args.target).expanduser().resolve()
    maps_dst, app_bundle = resolve_maps_target(target)
    maps_dst.mkdir(parents=True, exist_ok=True)

    wanted: dict[str, Path] = {}
    for slug in list_slugs():
        m = load_manifest(slug)
        wanted[m["file"]] = MAPS_DIR / slug / m["file"]

    copied = 0
    unchanged = 0
    for filename, src in sorted(wanted.items()):
        dst = maps_dst / filename
        if dst.is_file() and dst.stat().st_size == src.stat().st_size and sha256_file(dst) == sha256_file(src):
            unchanged += 1
            continue
        shutil.copy2(src, dst)
        copied += 1

    removed = 0
    if args.clean:
        for existing in sorted(maps_dst.glob("*.nmo")):
            if existing.name not in wanted:
                existing.unlink()
                removed += 1

    print(f"Synced {len(wanted)} maps to {maps_dst} (copied={copied}, unchanged={unchanged}, removed={removed})")

    if app_bundle is not None and not args.no_sign and (copied > 0 or removed > 0):
        subprocess.run(["codesign", "--force", "--sign", "-", str(app_bundle)], check=True)
        print(f"Re-signed {app_bundle.name}")
    return 0


def cmd_package(args: argparse.Namespace) -> int:
    out_dir = Path(args.output).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = list_slugs() if args.all else args.slugs
    if not targets:
        print("ERROR: specify map slug(s) or --all", file=sys.stderr)
        return 2

    for slug in targets:
        mdir = MAPS_DIR / slug
        m = load_manifest(slug)
        stem = Path(m["file"]).stem
        zip_path = out_dir / f"{stem}.zip"
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(mdir / m["file"], arcname=f"{stem}/{m['file']}")
            for doc in ("README.md", "README_zh-CN.md"):
                if (mdir / doc).is_file():
                    zf.write(mdir / doc, arcname=f"{stem}/{doc}")
            pdir = mdir / "previews"
            if pdir.is_dir():
                for png in sorted(pdir.glob("*.png")):
                    zf.write(png, arcname=f"{stem}/previews/{png.name}")
        print(f"[PACKAGED] {zip_path} ({zip_path.stat().st_size / 1024:.1f} KB)")
    return 0


def render_map_previews(
    slug: str,
    libnmo: Path,
    nmo: Path,
    game: Path,
    *,
    yaw: float = 35.0,
    pitch: float = 32.0,
    target_width: int = 1920,
    only_panorama: bool = False,
) -> list[Path]:
    env = nmo_env(libnmo)
    os.environ.update(env)
    ballance_pkg = str(libnmo / "apps/ballance")
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.view import scene as scenes
    from ballance.view.overlays import mechanism_labels
    from ballance.view.render import Textures
    from ballance.view.sheet import Frame, panels, sheet

    mdir = MAPS_DIR / slug
    m = load_manifest(slug)
    nmo_path = mdir / m["file"]
    scene = scenes.load(nmo_path, Nmo(str(nmo)))

    # Frame across all floors, rails, stoppers, and mechanisms so outer rails never clip.
    all_pts = [p for obj in scene for t in obj.triangles for p in t.points]
    floor_pts = [
        p for obj in scene if "Phys_Floors" in obj.groups for t in obj.triangles for p in t.points
    ] or all_pts
    x0, x1 = min(p[0] for p in all_pts) - 6.0, max(p[0] for p in all_pts) + 6.0
    z0, z1 = min(p[2] for p in all_pts) - 6.0, max(p[2] for p in all_pts) + 6.0
    y0, y1 = min(p[1] for p in all_pts) - 6.0, max(p[1] for p in all_pts) + 10.0
    framed = Frame(x0, x1, z0, z1, y0, y1, floor_pts)

    span = max(x1 - x0, z1 - z0, 40.0)
    scale = max(4.0, min(14.0, target_width / (span * 1.25)))

    tex_dir = game / "Textures"
    textures = Textures(tex_dir if tex_dir.is_dir() else None)

    pdir = mdir / "previews"
    pdir.mkdir(exist_ok=True)
    written: list[Path] = []

    # 1. Clean textured isometric panorama (no label clutter)
    pano_path = pdir / "panorama.png"
    rows = panels(scene, textures, framed, ["view"], yaw, pitch, scale, [])
    sheet(rows, {}).save(pano_path)
    written.append(pano_path)
    print(f"  [PREVIEW] {pano_path.relative_to(REPO_ROOT)} (scale={scale:.2f})")

    # 2. Annotated overview with mechanism labels + legend
    if not only_panorama:
        over_path = pdir / "overview.png"
        labels, present = mechanism_labels(scene, framed.box)
        rows = panels(scene, textures, framed, ["view"], yaw, pitch, scale, labels)
        sheet(rows, present).save(over_path)
        written.append(over_path)
        print(f"  [PREVIEW] {over_path.relative_to(REPO_ROOT)} (scale={scale:.2f})")

    return written


def cmd_preview(args: argparse.Namespace) -> int:
    libnmo = Path(args.libnmo).resolve()
    game = Path(args.game).resolve()
    nmo = resolve_nmo(args.nmo)
    if nmo is None:
        print("ERROR: nmo CLI not found; pass --nmo <path>", file=sys.stderr)
        return 2

    if args.missing:
        targets = [slug for slug in list_slugs() if not load_manifest(slug).get("previews")]
    elif args.all:
        targets = list_slugs()
    else:
        targets = args.slugs

    if not targets:
        print("No target maps to render previews for.")
        return 0

    for slug in targets:
        print(f"=== Rendering previews for {slug} ===")
        render_map_previews(
            slug,
            libnmo,
            nmo,
            game,
            yaw=args.yaw,
            pitch=args.pitch,
            target_width=args.width,
            only_panorama=args.panorama_only,
        )

    refresh_catalog(nmo, libnmo)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage standardized Ballance custom maps.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List all maps in BallanceMaps")

    p_cat = sub.add_parser("catalog", help="Refresh map.json stats/hashes and catalog.json")
    p_cat.add_argument("--nmo", help="Path to nmo CLI binary")
    p_cat.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))

    p_ver = sub.add_parser("verify", help="Validate all maps, hashes, and stock Ballance compatibility")
    p_ver.add_argument("--nmo", help="Path to nmo CLI binary")
    p_ver.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_ver.add_argument("--skip-nmo", action="store_true", help="Skip invoking nmo CLI (check hashes/JSON only)")

    p_bld = sub.add_parser("build", help="Rebuild one or more maps from source")
    p_bld.add_argument("slugs", nargs="*", help="Map slug(s) to build")
    p_bld.add_argument("--all", action="store_true", help="Build all buildable maps")
    p_bld.add_argument("--nmo", help="Path to nmo CLI binary")
    p_bld.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_bld.add_argument("--game", default=str(DEFAULT_GAME))
    p_bld.add_argument("--elements", help="Cached stock Ballance elements directory")
    p_bld.add_argument("--work-dir", help="Scratch build directory (defaults to $BALLANCE_MAPS_WORK_DIR or system temp dir)")
    p_bld.add_argument("--keep-work", action="store_true", help="Keep scratch build artifacts after build")

    p_sync = sub.add_parser("sync", help="Sync all .nmo maps to Ballance.app or ModLoader/Maps")
    p_sync.add_argument("target", help="Ballance.app, game root, or ModLoader/Maps directory")
    p_sync.add_argument("--clean", action="store_true", help="Remove .nmo files in target not in BallanceMaps")
    p_sync.add_argument("--no-sign", action="store_true", help="Do not re-sign macOS .app bundle")

    p_pkg = sub.add_parser("package", help="Create distributable ZIP release(s)")
    p_pkg.add_argument("slugs", nargs="*", help="Map slug(s) to package")
    p_pkg.add_argument("--all", action="store_true", help="Package all maps")
    p_pkg.add_argument("-o", "--output", required=True, help="Output directory for ZIP files")

    p_pre = sub.add_parser("preview", help="Render textured panorama & overview PNG previews")
    p_pre.add_argument("slugs", nargs="*", help="Map slug(s) to render")
    p_pre.add_argument("--all", action="store_true", help="Render previews for all maps")
    p_pre.add_argument("--missing", action="store_true", help="Render previews only for maps missing previews")
    p_pre.add_argument("--panorama-only", action="store_true", help="Only render clean panorama.png")
    p_pre.add_argument("--yaw", type=float, default=35.0)
    p_pre.add_argument("--pitch", type=float, default=32.0)
    p_pre.add_argument("--width", type=int, default=1920)
    p_pre.add_argument("--nmo", help="Path to nmo CLI binary")
    p_pre.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_pre.add_argument("--game", default=str(DEFAULT_GAME))

    args = parser.parse_args()
    handlers = {
        "list": cmd_list,
        "catalog": cmd_catalog,
        "verify": cmd_verify,
        "build": cmd_build,
        "sync": cmd_sync,
        "package": cmd_package,
        "preview": cmd_preview,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
