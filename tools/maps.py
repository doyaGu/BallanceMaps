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
DEFAULT_TOOLCHAIN = Path(os.environ.get("BALLANCE_TOOLCHAIN", str(REPO_ROOT.parent / "BallanceToolkit")))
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
    if found:
        return Path(found)
    try:
        doctor = btk_json("doctor", env=dict(os.environ))
        cli = doctor["nmo_cli"]
        if cli["ok"] and Path(cli["path"]).is_file():
            return Path(cli["path"])
    except (RuntimeError, KeyError, TypeError, OSError):
        pass
    return None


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


def toolchain_root() -> Path:
    """The BallanceToolkit checkout: --toolchain, $BALLANCE_TOOLCHAIN or ../BallanceToolkit."""
    return Path(os.environ.get("BALLANCE_TOOLCHAIN", str(DEFAULT_TOOLCHAIN))).expanduser().resolve()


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


PUBLISHED_STAT_KEYS = (
    "sectors",
    "checkpoints",
    "extra_points",
    "extra_lives",
    "objects",
    "groups",
    "behaviors",
)


def btk_bin() -> str:
    """Prefer an explicit C++ CLI over the toolchain prefix and PATH."""
    if explicit := os.environ.get("BTK_BIN"):
        if path := shutil.which(explicit):
            return str(Path(path).resolve())
        raise RuntimeError(f"BTK_BIN is not executable: {explicit}")
    root = toolchain_root()
    for candidate in (root, root / "bin" / "btk", root / "btk", "btk"):
        if path := shutil.which(str(candidate)):
            return str(Path(path).resolve())
    raise RuntimeError("btk not found, set BTK_BIN or pass --toolchain <btk>")


def btk_json(*args: str | Path, env: dict[str, str]) -> dict[str, Any]:
    cmd = [btk_bin(), *map(str, args), "--json"]
    proc = subprocess.run(cmd, env=env, text=True, capture_output=True)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"btk {args[0]} failed: {proc.stderr or proc.stdout}")
    try:
        result = json.loads(proc.stdout)
    except ValueError as err:
        raise RuntimeError(f"invalid btk {args[0]} response: {proc.stderr or proc.stdout}") from err
    if not isinstance(result, dict):
        raise RuntimeError(f"expected a JSON object from btk {args[0]}")
    if proc.returncode and not (result.get("errors") or result.get("identical") is False):
        raise RuntimeError(f"btk {args[0]} failed: {proc.stderr or proc.stdout}")
    return result


def _verify_nmo_artifact(
    slug: str,
    nmo_path: Path,
    *,
    uses_scripts: bool,
    nmo: Path,
    libnmo: Path,
    env: dict[str, str],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run all release binary/structural/shadow checks on a single .nmo file."""
    hdr = read_nmo_header(nmo_path)
    if hdr["file_version"] != 8 or hdr["ck_version"] != 0x13022002:
        raise RuntimeError(f"expected Virtools 2.1 v8 compressed header, got {hdr}")
    val = subprocess.run(
        [str(nmo), "validate", "all", str(nmo_path)],
        env=env,
        text=True,
        capture_output=True,
    )
    if val.returncode != 0:
        raise RuntimeError(f"nmo validate all failed:\n{val.stdout}\n{val.stderr}")
    stats = inspect_nmo_stats(nmo, nmo_path, env)
    if stats["unknown_groups"]:
        raise RuntimeError(f"non-stock PH groups: {stats['unknown_groups']}")
    if stats["checkpoints"] < 1:
        raise RuntimeError(
            "has 0 checkpoints (PC_Checkpoints < 1 breaks Ballance's ESC pause menu)"
        )
    if stats["shared_shadow_meshes"] > 0:
        raise RuntimeError(
            f"{stats['shared_shadow_meshes']} Shadow mesh(es) shared across objects "
            f"(causes ghost ball shadows): {stats['shared_shadow_details'][:5]}"
        )
    report = btk_json("check", nmo_path, "--nmo", nmo, env=env)
    findings = report.get("findings")
    if not isinstance(findings, list):
        raise RuntimeError("missing btk check findings")
    lvl_errs = [it for it in findings if it["severity"] == "error"]
    lvl_warns = [it for it in findings if it["severity"] == "warning"]
    if report.get("errors") != len(lvl_errs) or report.get("warnings") != len(lvl_warns):
        raise RuntimeError("inconsistent btk check finding counts")
    if lvl_errs:
        raise RuntimeError(
            f"level_check reported {len(lvl_errs)} error(s): "
            + "; ".join(f"{it['code']}: {it['message']}" for it in lvl_errs[:5])
        )
    unexempt_shadows = _unexempt_shadow_findings(slug, lvl_warns)
    if unexempt_shadows:
        raise RuntimeError(
            "unexempt shadow finding(s): " + "; ".join(unexempt_shadows[:5])
        )
    actual_scripted = stats["behaviors"] > 0
    if actual_scripted != uses_scripts:
        raise RuntimeError(
            f"uses_scripts={uses_scripts} but .nmo has {stats['behaviors']} behaviors"
        )
    return stats, lvl_warns


def _published_stats_dict(stats: dict[str, Any]) -> dict[str, int]:
    return {k: stats[k] for k in PUBLISHED_STAT_KEYS}


def _valid_stats_dict(obj: Any) -> bool:
    return (
        isinstance(obj, dict)
        and set(obj.keys()) == set(PUBLISHED_STAT_KEYS)
        and all(isinstance(obj[k], int) and not isinstance(obj[k], bool) for k in PUBLISHED_STAT_KEYS)
    )


def cmd_verify(args: argparse.Namespace) -> int:
    libnmo = Path(args.libnmo).resolve()
    env = nmo_env(libnmo)
    nmo = None if args.skip_nmo else resolve_nmo(args.nmo)
    if not args.skip_nmo and nmo is None:
        print("ERROR: nmo CLI not found; pass --nmo <path> or --skip-nmo", file=sys.stderr)
        return 2
    if nmo is not None:
        try:
            btk_bin()
            if not libnmo.is_dir():
                raise RuntimeError(f"missing libnmo directory: {libnmo}")
        except RuntimeError as err:
            print(f"[FAIL] {err}", file=sys.stderr)
            return 1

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
    total_warnings = 0
    for slug in slugs:
        mdir = MAPS_DIR / slug
        m = load_manifest(slug)
        cat_entry = cat_by_id[slug]
        try:
            parse_iso_timestamp(m.get("created_at", ""))
        except ValueError:
            print(f"[FAIL] {slug}: invalid or missing created_at in map.json", file=sys.stderr)
            errors += 1
            continue
        if m["created_at"] != cat_entry.get("created_at"):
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
        if actual_size != cat_entry.get("size_bytes") or actual_sha != cat_entry.get("sha256"):
            print(f"[FAIL] {slug}: size/sha256 mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue
        if cat_entry.get("file") != f"maps/{slug}/{m['file']}" or cat_entry.get("filename") != m["file"]:
            print(f"[FAIL] {slug}: file/filename mismatch with catalog.json", file=sys.stderr)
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
        if cat_entry.get("uses_scripts") != m["uses_scripts"]:
            print(f"[FAIL] {slug}: uses_scripts mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue
        if cat_entry.get("build_kind") != m.get("build", {}).get("kind"):
            print(f"[FAIL] {slug}: build_kind mismatch with catalog.json", file=sys.stderr)
            errors += 1
            continue
        if not _valid_stats_dict(m.get("stats")):
            print(f"[FAIL] {slug}: map.json stats missing or malformed: {m.get('stats')!r}", file=sys.stderr)
            errors += 1
            continue
        if cat_entry.get("stats") != m["stats"]:
            print(
                f"[FAIL] {slug}: stats mismatch between map.json ({m['stats']}) and catalog.json ({cat_entry.get('stats')})",
                file=sys.stderr,
            )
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
            cat_entry.get("readme") != f"maps/{slug}/README.md"
            or cat_entry.get("readme_zh") != f"maps/{slug}/README_zh-CN.md"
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
            try:
                stats, lvl_warns = _verify_nmo_artifact(
                    slug,
                    nmo_path,
                    uses_scripts=m["uses_scripts"],
                    nmo=nmo,
                    libnmo=libnmo,
                    env=env,
                )
            except RuntimeError as err:
                print(f"[FAIL] {slug}: {err}", file=sys.stderr)
                errors += 1
                continue
            measured_stats = _published_stats_dict(stats)
            if measured_stats != m["stats"]:
                print(
                    f"[FAIL] {slug}: measured .nmo stats ({measured_stats}) mismatch map.json ({m['stats']})",
                    file=sys.stderr,
                )
                errors += 1
                continue
            if measured_stats != cat_entry.get("stats"):
                print(
                    f"[FAIL] {slug}: measured .nmo stats ({measured_stats}) mismatch catalog.json ({cat_entry.get('stats')})",
                    file=sys.stderr,
                )
                errors += 1
                continue
            if lvl_warns:
                total_warnings += len(lvl_warns)
                for it in lvl_warns:
                    print(f"[WARN] {slug:28s} {it['code']}: {it['message']}")
            actual_scripted = stats["behaviors"] > 0
            kind_tag = f"scripted/{stats['behaviors']} BBs" if actual_scripted else "standard"
            warn_tag = f", {len(lvl_warns)} warning(s)" if lvl_warns else ""
            print(
                f"[PASS] {slug:28s} ({actual_size/1024:6.1f} KB, v8, {kind_tag}, "
                f"{stats['sectors']} sectors, {stats['groups']} stock groups, {len(previews)} previews{warn_tag})"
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
    if nmo is None:
        print(
            f"\nAll {len(slugs)} maps passed metadata/header checks "
            "(lightweight --skip-nmo mode: nmo validation and shadow/geometry verification were NOT run)."
        )
    elif total_warnings:
        print(
            f"\nAll {len(slugs)} maps passed full verification with {total_warnings} exempt/informational warning(s) (0 errors)."
        )
    else:
        print(f"\nAll {len(slugs)} maps verified cleanly.")
    return 0


# Cryptographically pinned lossless shadow exemptions (ZERO name-substring matching).
#
# 1. Audited stock retail multi-tier meshes whose original geometry inherently
#    spans multiple elevations inside one Shadow mesh — bound strictly by the
#    lossless IEEE-754 local mesh SHA-256 (independent of world placement, so
#    custom objects named e.g. My_Spiral_Platform are never exempted).
EXEMPT_RETAIL_SHADOW_MESH_SHA256: dict[str, str] = {
    "9da60bec94cee93d1c45a5d588bebfe2827638e466c057d9ca68d396695d03c8": "Floor_Modul_01",
    "87e5ff7e5cf23a153eb868caeff7557fc3ee38c21e6b909c793b37b3bded9ebf": "Floor_Modul_34",
    "10ee9d559f0669f4a00a4bc6122fd62787dfeb17588791a9d40d0c8861bddc7b": "Log_Climb",
    "43d49d90c02f1be3a33c012c464137a12612be020be51cfb70f1b0be89f1b45b": "Spiral",
}

# Fingerprints use the optimized meshes from fb267d9. Receiver transforms and
# oriented triangles were checked against the pre-optimization meshes.
# 2. Per-map audited intra-mesh overlaps bound strictly to (name -> lossless world_sha256).
EXEMPT_SHADOW_OVERLAP_BY_MAP: dict[str, dict[str, str]] = {
    # Binary-only mod of retail Level_02.NMO (verified verbatim against retail Level_02).
    "plates-recovery-experiment": {
        "A04_Wood_03": "539d872eb80fe86fdae79bdf089f416a92af7be03fd485181230b592061bbfee",
        "A04_Wood_07": "50803c700d3a1e0f4a6a03292226c732ad7f794f9a550609f8b368a94b3ce233",
        "A04_Wood_09": "93cfe2d3ebb2fa4e6cd30d3785866379b5dcafd98000535cf52c831e466f2d54",
    },
}

# 3. Per-map audited AABB bleed pairs bound strictly to
#    (upper_name, lower_name) -> (lossless upper_world_sha256, lossless lower_world_sha256).
#    Any vertex or world-transform change on either endpoint invalidates the
#    exemption and forces re-audit. All Floor-over-Floor pairs block unconditionally.
EXEMPT_SHADOW_BLEED_BY_MAP: dict[str, dict[tuple[str, str], tuple[str, str]]] = {
    # Verbatim retail Level_02.NMO pairs on binary-only legacy map.
    "plates-recovery-experiment": {
        ("A01_Floor_01", "A01_Wood_04"): (
            "c9609090b67b978e5ce61f68be1bbcfa41a5323b45c45daa7fe4186da25718ad",
            "40c73c650202604426be5793f5a84f215a0e6226a161e87408be8952535c2448",
        ),
        ("A02_Floor_01", "A02_Wood_01"): (
            "ed1ed8ec40039011a785532f7609f312fa883e87914bfed393008e7ce3aa17ce",
            "f2b3d822ff317d2852c7d7653b638801e7e0c9222f1d37f74b75584c991f3ee1",
        ),
        ("A04_Wood_02", "A04_Wood_01"): (
            "a571c762ebaf3cc0316f39486822d7b9aef6174bfbbe7bfb7d3171e1f093d3d2",
            "2d53362265c4fdc0576d7a946eba129d2e0a96054f7da7a63fbd27fe5139ab7e",
        ),
        ("A04_Wood_05", "A04_Wood_03"): (
            "4153008e05e7646d55e02fc114f7fc0059b4547c9d38d1d0d4a1405ee415cb54",
            "539d872eb80fe86fdae79bdf089f416a92af7be03fd485181230b592061bbfee",
        ),
        ("A04_Wood_06", "A04_Wood_05"): (
            "8aff76e62094b9b57b5c91d100a256aaf99d45dddd26c97152cfe89e904d8975",
            "4153008e05e7646d55e02fc114f7fc0059b4547c9d38d1d0d4a1405ee415cb54",
        ),
        ("A04_Wood_07", "A04_Wood_09"): (
            "50803c700d3a1e0f4a6a03292226c732ad7f794f9a550609f8b368a94b3ce233",
            "93cfe2d3ebb2fa4e6cd30d3785866379b5dcafd98000535cf52c831e466f2d54",
        ),
        ("A04_Wood_10", "A04_Wood_06"): (
            "da7baa2bcad9c55890e2484954abfd330253c7e94642a47b5bc90a04e223640d",
            "8aff76e62094b9b57b5c91d100a256aaf99d45dddd26c97152cfe89e904d8975",
        ),
        ("A04_Wood_10", "A04_Wood_08"): (
            "da7baa2bcad9c55890e2484954abfd330253c7e94642a47b5bc90a04e223640d",
            "284b99eef7d8577c059a44dfb8ced372106431e57b386b26a61a38d8b556402e",
        ),
    },
    # Single flat slab / single stock retail Log/Trough/Log_Climb drop-lip or
    # tight-clearance (< 4u) transitions verified free of merged multi-deck bleed.
    "crown-citadel": {
        ("A07_Floor_02", "A07_Log_2_01"): (
            "d1ab0d3fc44bbfa451ba007c6de2fac59e06754faed18edf5afc9d96422c577b",
            "29a94224924804115384e882f315400848437c14fb5c2ece1dd258f6d9bb5c55",
        ),
    },
    "helix-viaduct": {
        ("A07_Floor_02", "A07_Log_2_01"): (
            "37810dff7d4a553e1006879300095a2041224d75d10bdd7400b698cfa552c51d",
            "b4f572eb849957b0d59efd3dc6bb41c7014a1061ac41578c468e6d6e244126d2",
        ),
    },
    "hourglass-spire": {
        ("A07_Log_1_01", "A07_Floor_04"): (
            "d6ff9535bb6b7487ddd3088d18cfef89f5683c84b771f19f91b6b501aff33050",
            "b3901bd83feb8c417372783639514a4a6f9ab16ba6c7f49ff8ab7549748dc6f5",
        ),
    },
    "ballance-sample": {
        ("A03_Floor_08", "A03_Log_2_01"): (
            "3b0ec92f5d02393a7f94d70e966444b3ba530206ee441bbf3ba5324538ff9fd2",
            "7a81b7d01c26bc760fd45d02661464e0e6f0ec4fa3388879f567762a0c13e123",
        ),
        ("A03_Floor_12", "A03_Log_2_02"): (
            "fb7707ffc578aaee1f8c8b332dd6c9c1d54593f3c2af48eaa51b8f1c89e2e619",
            "e74a45a74969b21ff4360db5eb799d2cf13bbf54b6f38f4a17a39828dfb3dc13",
        ),
        ("A03_Log_Climb_01", "A03_Floor_09"): (
            "b4babacc6e454e25b84f66ce13657e032e113f7b01085127ec0960644ac73a4a",
            "823ad4cc2cbc8aabaf4cec364f703f332382a8b38262e5da455370d21ff58bdf",
        ),
        ("A03_Log_Climb_01", "A03_Log_2_01"): (
            "b4babacc6e454e25b84f66ce13657e032e113f7b01085127ec0960644ac73a4a",
            "7a81b7d01c26bc760fd45d02661464e0e6f0ec4fa3388879f567762a0c13e123",
        ),
    },
    "knot-route": {
        ("A01_Log_1_01", "A01_Floor_03"): (
            "f24485e6643f0ee2f4e9ef7ea9a3f929644204aa83a63d1192c1d29efb7faedd",
            "2c71417c6cce9a642f6cb93e45fc6b37bcc71a69ed09121323d87f257d7852e1",
        ),
        ("A01_Trough_Holes_01", "A03_Floor_05"): (
            "df07aa6d0290c8d5c065c45a8db9a55d4c2a6a9b70824092e93cf5daddd3a774",
            "59b8876b9844b96fc83669f955c16b11e94d6c4728da152c77e2d0fd535db5df",
        ),
        ("A01_Trough_Holes_01", "A03_Floor_Modul_18_01"): (
            "df07aa6d0290c8d5c065c45a8db9a55d4c2a6a9b70824092e93cf5daddd3a774",
            "8fce23f641cb4aebfa7769cae0aa7091e8b5949c6e36fd48eb8d49099cee0879",
        ),
        ("A03_Floor_07", "A01_Trough_Holes_01"): (
            "52fee8894ec3cc0aa52718470884341212568817d41b9c860cce532823da00f0",
            "df07aa6d0290c8d5c065c45a8db9a55d4c2a6a9b70824092e93cf5daddd3a774",
        ),
        ("A03_Floor_09", "A03_Log_2_03"): (
            "267e37fe96b220fa609f79e302a9a34bf3b4b6a3312e1725d611f999afd6b4ec",
            "3dabf880b0d9052387ab8150853df7603371c4936537116e6067dba9aeb3ba2c",
        ),
        ("A03_Floor_FanBlock_01", "A01_Trough_Holes_01"): (
            "e479ddfc2ee80472a2e7aac1ea51b860fa99693cb036d46a3bf6cd4033301394",
            "df07aa6d0290c8d5c065c45a8db9a55d4c2a6a9b70824092e93cf5daddd3a774",
        ),
        ("A03_Log_Climb_01", "A03_Floor_10"): (
            "62e502a0fdd86d207340a61749e3b69506e4f3abb3a398b915131a8ab137044c",
            "526984845c0edd3e7f08ecb78863adac7246b2cfb7df559ccf28addac993fdcb",
        ),
    },
}


def _unexempt_shadow_findings(slug: str, items: list[dict[str, Any]]) -> list[str]:
    problems: list[str] = []
    exempt_objs = EXEMPT_SHADOW_OVERLAP_BY_MAP.get(slug, {})
    exempt_bleeds = EXEMPT_SHADOW_BLEED_BY_MAP.get(slug, {})
    for it in items:
        code = it.get("code")
        if code == "shared_shadow_mesh":
            problems.append(f"{code}: {it.get('message', '')}")
        elif code == "shadow_vertical_overlap":
            details = it.get("object_details")
            if isinstance(details, list) and details:
                bad: list[str] = []
                for entry in details:
                    if not isinstance(entry, dict):
                        bad.append(str(entry))
                        continue
                    name = str(entry.get("name", ""))
                    mesh_sha = entry.get("mesh_sha256")
                    world_sha = entry.get("world_sha256")
                    if isinstance(mesh_sha, str) and mesh_sha in EXEMPT_RETAIL_SHADOW_MESH_SHA256:
                        continue
                    if isinstance(world_sha, str) and exempt_objs.get(name) == world_sha:
                        continue
                    bad.append(name or str(entry))
                if bad:
                    problems.append(f"{code}: {', '.join(bad[:10])}")
            else:
                problems.append(f"{code}: {it.get('message', '')}")
        elif code == "shadow_aabb_bleed":
            details = it.get("pair_details")
            if isinstance(details, list) and details:
                bad_pairs: list[str] = []
                for entry in details:
                    if not isinstance(entry, dict):
                        bad_pairs.append(str(entry))
                        continue
                    u = str(entry.get("upper", ""))
                    lo = str(entry.get("lower", ""))
                    uw = entry.get("upper_world_sha256")
                    lw = entry.get("lower_world_sha256")
                    expected = exempt_bleeds.get((u, lo))
                    if expected is not None and (uw, lw) == expected:
                        continue
                    bad_pairs.append(f"{u} over {lo}")
                if bad_pairs:
                    problems.append(f"{code}: {', '.join(bad_pairs[:8])}")
            else:
                problems.append(f"{code}: {it.get('message', '')}")
    return problems


ELEMENTS_CACHE_MARKER = ".ballance_elements_cache"
ELEMENTS_CACHE_OWNER = "BallanceMaps/tools/maps.py"


def _has_elements_ownership_marker(elements_dir: Path) -> bool:
    marker = elements_dir / ELEMENTS_CACHE_MARKER
    if not marker.is_file() or marker.is_symlink():
        return False
    try:
        doc = json.loads(marker.read_text(encoding="utf-8"))
    except Exception:
        return False
    return (
        isinstance(doc, dict)
        and doc.get("owner") == ELEMENTS_CACHE_OWNER
        and doc.get("schema_version") == 1
    )


def _catalog_parts(env: dict[str, str]) -> set[str]:
    data = subprocess.check_output(
        [btk_bin(), "meta", "assets", "--dump", "data/resource_catalog.json"], env=env
    )
    return {part["name"] for rec in json.loads(data)["resources"].values() for part in rec["parts"]}


def ensure_elements(elements_dir: Path, game: Path, libnmo: Path, nmo: Path, env: dict[str, str]) -> None:
    index_path = elements_dir / "resource_index.json"
    file_digest = sha256_file
    cmd = [btk_bin(), "extract", "elements", "--game", str(game), "--nmo", str(nmo)]
    if index_path.is_file():
        result = subprocess.run([*cmd, "--check", "-o", str(elements_dir), "--json"],
                                text=True, capture_output=True, env=env)
        if result.returncode == 0 and json.loads(result.stdout).get("stale") == []:
            return
        if result.returncode != 1:
            raise RuntimeError(f"btk cache check failed: {result.stderr}")
    reason = "missing or stale elements"
    managed_names = {ELEMENTS_CACHE_MARKER, "resource_index.json"}
    if elements_dir.is_dir() and _has_elements_ownership_marker(elements_dir):
        # Only the embedded catalog can authorize replacing an asset, never the
        # potentially corrupted local index or an arbitrary OBJ filename.
        for name in _catalog_parts(env):
            managed_names.update((name + ".obj", name + ".mtl"))

    pre_snapshot: dict[str, str] = {}
    if elements_dir.exists() or elements_dir.is_symlink():
        if elements_dir.is_symlink() or not elements_dir.is_dir():
            raise RuntimeError(
                f"Refusing to replace non-directory --elements path: {elements_dir}"
            )
        existing_entries = list(elements_dir.iterdir())
        if existing_entries:
            if not _has_elements_ownership_marker(elements_dir):
                raise RuntimeError(
                    f"Refusing to overwrite existing non-owned directory {elements_dir} "
                    f"(missing {ELEMENTS_CACHE_MARKER}; reason for refresh: {reason}). "
                    f"Pass a dedicated empty or tool-owned --elements cache directory."
                )
            foreign = sorted(
                p.name
                for p in existing_entries
                if p.name not in managed_names or p.is_dir() or p.is_symlink()
            )
            if foreign:
                raise RuntimeError(
                    f"Refusing to replace {elements_dir}: contains non-cache entry(ies): "
                    f"{', '.join(foreign[:5])}. Pass a dedicated --elements cache directory."
                )
            for entry in existing_entries:
                pre_snapshot[entry.name] = file_digest(entry)

    print(f"Extracting stock Ballance elements to {elements_dir} ({reason}) ...")
    elements_dir.parent.mkdir(parents=True, exist_ok=True)
    # Extract into a fresh empty sibling staging directory so a corrupted index
    # or partial previous extraction is never read back in place.
    staging = Path(tempfile.mkdtemp(prefix=".elements-stage-", dir=elements_dir.parent))
    backup: Path | None = None
    published = False
    try:
        subprocess.run([*cmd, "-o", str(staging)], env=env, check=True)
        subprocess.run([*cmd, "--check", "-o", str(staging)], env=env, check=True)
        (staging / ELEMENTS_CACHE_MARKER).write_text(
            json.dumps({"owner": ELEMENTS_CACHE_OWNER, "schema_version": 1}, indent=2) + "\n",
            encoding="utf-8",
        )
        if elements_dir.exists():
            backup = Path(tempfile.mkdtemp(prefix=".elements-old-", dir=elements_dir.parent))
            backup.rmdir()
            os.replace(elements_dir, backup)
        os.replace(staging, elements_dir)
        published = True
    except Exception:
        if backup is not None and backup.exists() and not elements_dir.exists():
            try:
                os.replace(backup, elements_dir)
            except OSError as rb_err:
                print(
                    f"WARNING: rollback of elements cache failed ({rb_err}); "
                    f"preserving backup at {backup}",
                    file=sys.stderr,
                )
        raise
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        if published and backup is not None and backup.exists():
            # Post-swap TOCTOU protection: unlink ONLY files proven unchanged from
            # pre_snapshot; keep backup on disk if any new or modified entry appeared
            # during extraction.
            preserved: list[str] = []
            for entry in sorted(backup.iterdir(), key=lambda p: p.name):
                expected_sha = pre_snapshot.get(entry.name)
                if (
                    expected_sha is not None
                    and not entry.is_symlink()
                    and entry.is_file()
                    and file_digest(entry) == expected_sha
                ):
                    entry.unlink()
                else:
                    preserved.append(entry.name)
            if preserved:
                print(
                    f"WARNING: preserving elements backup at {backup} because new or modified "
                    f"entry(ies) appeared during refresh: {', '.join(preserved[:8])}",
                    file=sys.stderr,
                )
            else:
                try:
                    backup.rmdir()
                except OSError as rm_err:
                    print(
                        f"WARNING: could not remove emptied backup directory {backup}: {rm_err}",
                        file=sys.stderr,
                    )


def _publish_verified_nmo(
    slug: str,
    candidate_nmo: Path,
    out_nmo: Path,
    *,
    uses_scripts: bool,
    nmo: Path,
    libnmo: Path,
    env: dict[str, str],
) -> None:
    """Gate a finalized candidate .nmo with the full release verifier before
    atomically replacing out_nmo (preserving existing out_nmo bytes on failure)."""
    _verify_nmo_artifact(
        slug,
        candidate_nmo,
        uses_scripts=uses_scripts,
        nmo=nmo,
        libnmo=libnmo,
        env=env,
    )
    out_nmo.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{out_nmo.name}.", suffix=".tmp", dir=out_nmo.parent)
    os.close(fd)
    staged_out = Path(tmp_name)
    try:
        shutil.copyfile(candidate_nmo, staged_out)
        os.replace(staged_out, out_nmo)
    finally:
        if staged_out.exists():
            try:
                staged_out.unlink()
            except OSError:
                pass


def _stage_src_dir(slug: str, work_root: Path) -> tuple[Path, Path]:
    """Copy maps/<slug>/src into an isolated sibling staging dir under work_root
    (outside work_dir so project.generation() does not wipe it), keeping sibling
    maps read-only accessible via symlinks."""
    stage_root = Path(tempfile.mkdtemp(prefix=f"{slug}-src-", dir=work_root))
    stage_maps = stage_root / "maps"
    stage_maps.mkdir(parents=True, exist_ok=True)
    for other in MAPS_DIR.iterdir():
        if other.is_dir() and other.name != slug:
            link = stage_maps / other.name
            if not link.exists():
                os.symlink(other, link)
    dst_src = stage_maps / slug / "src"
    shutil.copytree(MAPS_DIR / slug / "src", dst_src)
    return dst_src, stage_root


def build_candidate(
    slug: str,
    libnmo: Path,
    nmo: Path,
    game: Path,
    elements_dir: Path,
    work_root: Path,
    *,
    backend: str = "unified",
    stage_src: bool = False,
) -> tuple[Path | None, list[Path]]:
    """Build a finalized Virtools v8 candidate .nmo inside work_root without modifying published files."""
    if backend not in ("legacy", "unified"):
        raise ValueError(f"unsupported build backend: {backend!r}")
    mdir = MAPS_DIR / slug
    m = load_manifest(slug)
    build = m["build"]
    kind = build["kind"]
    if kind == "binary":
        return None, []

    env = nmo_env(libnmo)
    work_root.mkdir(parents=True, exist_ok=True)
    # Always allocate fresh tool-owned subdirectories; never rmtree pre-existing
    # unowned folders under a caller-supplied --work-dir.
    work_dir = Path(tempfile.mkdtemp(prefix=f"{slug}-{backend}-", dir=work_root))
    owned_dirs: list[Path] = [work_dir]

    if build.get("scene") and backend == "unified":
        source = mdir / "src" / build["scene"]
        candidate = work_dir / "Level_01.NMO"
        cmd = [btk_bin(), "build", str(source), "-o", str(work_dir / "project"),
               "--elements", str(elements_dir), "--pack", str(candidate), "--nmo", str(nmo)]
        if build.get("strict_check"):
            cmd.append("--strict")
        subprocess.run(cmd, env=env, check=True)
        return candidate, owned_dirs

    if kind == "puzzle":
        module_name = build["module"]
        puzzle_env = {
            **env,
            "BALLANCE_GAME": str(game),
            "PYTHONPATH": f"{REPO_ROOT}{os.pathsep}{env.get('PYTHONPATH', '')}".rstrip(os.pathsep),
        }
        puzzle_cmd = [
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
            "--backend",
            backend,
        ]
        subprocess.run(
            puzzle_cmd,
            cwd=REPO_ROOT,
            env=puzzle_env,
            check=True,
        )
        return work_dir / "Level_01.NMO", owned_dirs

    if stage_src:
        sdir, stage_root = _stage_src_dir(slug, work_root)
        owned_dirs.append(stage_root)
    else:
        sdir = mdir / "src"
    route_path = sdir / build.get("route", "route.json")
    use_unified_sculpt = kind == "sculpted" and backend == "unified"
    use_unified_scripts = kind == "scripted" and backend == "unified"

    # Step 1: run generator / patcher if configured
    if build.get("generator"):
        gen_args = list(build.get("generator_args", []))
        if use_unified_sculpt:
            gen_args.append("--unified-props")
        elif use_unified_scripts:
            gen_args.append("--unified-scripts")
        elif kind == "scripted":
            gen_args.append("--legacy-scripts")
        gen_cmd = [sys.executable, str(sdir / build["generator"]), *gen_args]
        print(f"  Running generator ({backend}): {' '.join(gen_cmd)}")
        subprocess.run(gen_cmd, cwd=sdir, env=env, check=True)

    # Step 2: compile and pack the route with the native CLI.
    raw_nmo = work_dir / "Level_01_raw.NMO"
    build_cmd = [
        btk_bin(), "build", str(route_path), "-o", str(work_dir),
        "--elements",
        str(elements_dir),
        "--game",
        str(game),
        "--name",
        m["name"],
        "--nmo",
        str(nmo),
    ]
    if kind != "sculpted" or use_unified_sculpt:
        build_cmd += ["--pack", str(raw_nmo)]
    if build.get("strict_check"):
        build_cmd.append("--strict")
    subprocess.run(build_cmd, cwd=libnmo, env=env, check=True)

    # Reject builds that emit external dynamics sidecars
    if (work_dir / "native_dynamics.json").exists() or (work_dir / "3D Entities").exists():
        raise RuntimeError(f"{slug}: build produced external dynamics sidecars — forbidden!")

    # Step 3: optional sculpt or train-script post-processing
    to_compress = raw_nmo
    if kind == "sculpted" and not use_unified_sculpt:
        sculpt_dir = Path(tempfile.mkdtemp(prefix=f"{slug}_sculpted-", dir=work_root))
        owned_dirs.append(sculpt_dir)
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
    elif kind == "scripted" and not use_unified_scripts:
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

    # Step 4: finalize Virtools v8 NMO to staged candidate
    candidate_nmo = work_dir / f".candidate-{m['file']}"
    subprocess.run(
        [str(nmo), "convert", "copy", "--compress", "9", "--validate", "-o", str(candidate_nmo), str(to_compress)],
        cwd=libnmo,
        env=env,
        check=True,
    )
    return candidate_nmo, owned_dirs


def build_one(
    slug: str,
    libnmo: Path,
    nmo: Path,
    game: Path,
    elements_dir: Path,
    work_root: Path,
    *,
    backend: str = "unified",
) -> list[Path]:
    mdir = MAPS_DIR / slug
    m = load_manifest(slug)
    kind = m["build"]["kind"]
    if kind == "binary":
        print(f"[SKIP] {slug}: binary-only map (no route generator); validating existing {m['file']}")
        return []

    env = nmo_env(libnmo)
    out_nmo = mdir / m["file"]
    expected_scripted = bool(m.get("uses_scripts", kind == "scripted"))
    candidate_nmo, owned_dirs = build_candidate(
        slug,
        libnmo,
        nmo,
        game,
        elements_dir,
        work_root,
        backend=backend,
        stage_src=False,
    )
    assert candidate_nmo is not None
    _publish_verified_nmo(
        slug,
        candidate_nmo,
        out_nmo,
        uses_scripts=expected_scripted,
        nmo=nmo,
        libnmo=libnmo,
        env=env,
    )
    print(f"[BUILT] {slug} -> {out_nmo.relative_to(REPO_ROOT)} ({out_nmo.stat().st_size / 1024:.1f} KB)")
    return owned_dirs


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
    owned_dirs: list[Path] = []
    for slug in targets:
        owned_dirs.extend(
            build_one(slug, libnmo, nmo, game, elements_dir, work_root, backend=args.backend)
        )

    refresh_catalog(nmo, libnmo)
    if not args.keep_work:
        for sub in owned_dirs:
            if sub.exists():
                shutil.rmtree(sub)
        if use_default_work and work_root.is_dir():
            try:
                work_root.rmdir()
            except OSError:
                pass
    return 0


def _script_graphs(level: Path, nmo: Path, env: dict[str, str]) -> list[dict[str, Any]]:
    # Scene comparison covers placements and meshes only. Compare the graph
    # structure, values, target bindings, order and link delays separately.
    with tempfile.TemporaryDirectory(prefix="map-graphs-") as tmp:
        dest = Path(tmp) / "source"
        rep = btk_json("unpack", level, "-o", dest, "--nmo", nmo, env=env)
        if rep["warnings"]:
            raise RuntimeError(f"incomplete graph extraction: {rep['warnings']}")
        graphs = json.loads((dest / "script_graphs.json").read_text(encoding="utf-8"))["scripts"]
        if not graphs or len(graphs) != rep["counts"]["scripts"]:
            raise RuntimeError("missing or incomplete script graphs")

    def normalize(node):
        # btk pack gives anonymous parameters their own symbolic ID.
        for param in node.get("local_parameters", []):
            if param.get("name") == "" and param.get("sym"):
                param["name"] = param["sym"]
        for child in node.get("sub_behaviors", []):
            normalize(child)

    for graph in graphs:
        normalize(graph)
    return graphs


def _compare_levels(a: Path, b: Path, nmo: Path, env: dict[str, str], scripted: bool) -> dict[str, Any]:
    report = btk_json("compare", a, b, "--nmo", nmo, env=env)
    diffs = []
    counts = {}
    for key in ("only_in_a", "only_in_b", "modified"):
        for item in report[key]:
            counts[key] = counts.get(key, 0) + 1
            name = item["name"] if isinstance(item, dict) else item
            diffs.append({"category": key, "subject": name, "message": str(item)})
    if report["identical"] != (not diffs):
        raise RuntimeError("inconsistent btk compare result")
    if scripted:
        left, right = _script_graphs(a, nmo, env), _script_graphs(b, nmo, env)
        if left != right:
            counts["scripts"] = 1
            diffs.append({"category": "scripts", "subject": "script_graphs", "message": "behavior graphs differ"})
    summary = _published_stats_dict(inspect_nmo_stats(nmo, b, env))
    if summary != _published_stats_dict(inspect_nmo_stats(nmo, a, env)):
        counts["stats"] = 1
        diffs.append({"category": "stats", "subject": "level", "message": "published counts differ"})
    return {"equal": not diffs, "diffs": diffs, "diff_count": len(diffs),
            "counts_by_category": counts, "candidate_summary": summary}


def compare_one(
    slug: str,
    libnmo: Path,
    nmo: Path,
    game: Path,
    elements_dir: Path,
    work_root: Path,
    *,
    mode: str = "published",
    backend: str = "unified",
) -> tuple[dict[str, Any], list[Path]]:
    """Run read-only verification (binary-only maps) or temp-dir structural comparison."""
    mdir = MAPS_DIR / slug
    m = load_manifest(slug)
    kind = m["build"]["kind"]
    pub_nmo = mdir / m["file"]
    expected_scripted = bool(m.get("uses_scripts", kind == "scripted"))
    env = nmo_env(libnmo)

    if kind == "binary":
        stats, warns = _verify_nmo_artifact(
            slug,
            pub_nmo,
            uses_scripts=expected_scripted,
            nmo=nmo,
            libnmo=libnmo,
            env=env,
        )
        return (
            {
                "slug": slug,
                "build_kind": kind,
                "mode": "readonly",
                "passed": True,
                "warnings": len(warns),
                "stats": _published_stats_dict(stats),
            },
            [],
        )

    owned_dirs: list[Path] = []
    checks: list[dict[str, Any]] = []
    passed = True

    if mode == "published":
        cand_nmo, dirs = build_candidate(
            slug,
            libnmo,
            nmo,
            game,
            elements_dir,
            work_root,
            backend=backend,
            stage_src=True,
        )
        owned_dirs.extend(dirs)
        assert cand_nmo is not None
        _verify_nmo_artifact(
            slug,
            cand_nmo,
            uses_scripts=expected_scripted,
            nmo=nmo,
            libnmo=libnmo,
            env=env,
        )
        rep = _compare_levels(pub_nmo, cand_nmo, nmo, env, expected_scripted)
        checks.append({"pair": f"published_vs_{backend}", **rep})
        passed = rep["equal"]
    elif mode == "dual":
        leg_nmo, leg_dirs = build_candidate(
            slug,
            libnmo,
            nmo,
            game,
            elements_dir,
            work_root,
            backend="legacy",
            stage_src=True,
        )
        owned_dirs.extend(leg_dirs)
        uni_nmo, uni_dirs = build_candidate(
            slug,
            libnmo,
            nmo,
            game,
            elements_dir,
            work_root,
            backend="unified",
            stage_src=True,
        )
        owned_dirs.extend(uni_dirs)
        assert leg_nmo is not None and uni_nmo is not None
        for cand_nmo in (leg_nmo, uni_nmo):
            _verify_nmo_artifact(
                slug,
                cand_nmo,
                uses_scripts=expected_scripted,
                nmo=nmo,
                libnmo=libnmo,
                env=env,
            )
        rep_lu = _compare_levels(leg_nmo, uni_nmo, nmo, env, expected_scripted)
        rep_pu = _compare_levels(pub_nmo, uni_nmo, nmo, env, expected_scripted)
        checks.append({"pair": "legacy_vs_unified", **rep_lu})
        checks.append({"pair": "published_vs_unified", **rep_pu})
        passed = rep_lu["equal"] and rep_pu["equal"]
    else:
        raise ValueError(f"unsupported compare mode: {mode!r}")

    return (
        {
            "slug": slug,
            "build_kind": kind,
            "mode": mode,
            "backend": backend if mode == "published" else "legacy+unified",
            "passed": passed,
            "checks": checks,
        },
        owned_dirs,
    )


def cmd_compare(args: argparse.Namespace) -> int:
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
    owned_dirs: list[Path] = []
    results: list[dict[str, Any]] = []
    failures = 0

    try:
        for slug in targets:
            try:
                res, dirs = compare_one(
                    slug,
                    libnmo,
                    nmo,
                    game,
                    elements_dir,
                    work_root,
                    mode=args.mode,
                    backend=args.backend,
                )
                owned_dirs.extend(dirs)
            except Exception as err:
                failures += 1
                res = {"slug": slug, "passed": False, "error": str(err)}
                print(f"[FAIL] {slug:28s} {err}", file=sys.stderr)
                results.append(res)
                continue

            results.append(res)
            if res["mode"] == "readonly":
                print(
                    f"[READONLY PASS] {slug:20s} binary-only map verified "
                    f"({res['stats']['sectors']} sectors, {res['stats']['groups']} groups, {res['warnings']} exempt warning(s))"
                )
            elif res["passed"]:
                pairs = ", ".join(c["pair"] for c in res["checks"])
                summary = res["checks"][0]["candidate_summary"]
                print(
                    f"[MATCH] {slug:28s} ({res['build_kind']:9s}, {pairs}: "
                    f"0 diffs, {summary['objects']} objects, {summary['groups']} groups, "
                    f"{summary['checkpoints']} CPs, {summary['behaviors']} BBs)"
                )
            else:
                failures += 1
                print(f"[DIFF]  {slug:28s} ({res['build_kind']})", file=sys.stderr)
                for chk in res["checks"]:
                    if not chk["equal"]:
                        print(
                            f"  {chk['pair']}: {chk['diff_count']} diff(s) {chk['counts_by_category']}",
                            file=sys.stderr,
                        )
                        for d in chk["diffs"][:12]:
                            print(f"    [{d['category']}] {d['subject']}: {d['message']}", file=sys.stderr)
    finally:
        if not args.keep_work:
            for sub in owned_dirs:
                if sub.exists():
                    shutil.rmtree(sub)
            if use_default_work and work_root.is_dir():
                try:
                    work_root.rmdir()
                except OSError:
                    pass

    if args.json:
        save_json(
            Path(args.json),
            {
                "mode": args.mode,
                "backend": args.backend,
                "total": len(results),
                "failures": failures,
                "results": results,
            },
        )

    if failures:
        print(f"\nDual-run compare FAILED on {failures}/{len(results)} map(s).", file=sys.stderr)
        return 1
    print(f"\nAll {len(results)} map(s) passed structural comparison cleanly.")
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
    ballance_pkg = str(toolchain_root())
    if ballance_pkg not in sys.path:
        sys.path.insert(0, ballance_pkg)

    from ballance.core.nmo import Nmo
    from ballance.extract import scene as scenes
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
    p_cat.add_argument("--toolchain", default=str(DEFAULT_TOOLCHAIN))

    p_ver = sub.add_parser("verify", help="Validate all maps, hashes, and stock Ballance compatibility")
    p_ver.add_argument("--nmo", help="Path to nmo CLI binary")
    p_ver.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_ver.add_argument("--toolchain", default=str(DEFAULT_TOOLCHAIN))
    p_ver.add_argument("--skip-nmo", action="store_true", help="Skip invoking nmo CLI (check hashes/JSON only)")

    p_bld = sub.add_parser("build", help="Rebuild one or more maps from source")
    p_bld.add_argument("slugs", nargs="*", help="Map slug(s) to build")
    p_bld.add_argument("--all", action="store_true", help="Build all buildable maps")
    p_bld.add_argument("--backend", choices=("legacy", "unified"), default="unified", help="Build backend to run (default: unified)")
    p_bld.add_argument("--nmo", help="Path to nmo CLI binary")
    p_bld.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_bld.add_argument("--toolchain", default=str(DEFAULT_TOOLCHAIN))
    p_bld.add_argument("--game", default=str(DEFAULT_GAME))
    p_bld.add_argument("--elements", help="Cached stock Ballance elements directory")
    p_bld.add_argument("--work-dir", help="Scratch build directory (defaults to $BALLANCE_MAPS_WORK_DIR or system temp dir)")
    p_bld.add_argument("--keep-work", action="store_true", help="Keep scratch build artifacts after build")

    p_cmp = sub.add_parser("compare", help="Rebuild maps in temp dirs and structurally compare groups, checkpoints, transforms, meshes, and scripts")
    p_cmp.add_argument("slugs", nargs="*", help="Map slug(s) to compare")
    p_cmp.add_argument("--all", action="store_true", help="Compare all 11 rebuildable maps and read-only verify binary-only maps")
    p_cmp.add_argument("--mode", choices=("published", "dual"), default="published", help="Compare published vs rebuilt candidate, or dual-run legacy vs unified")
    p_cmp.add_argument("--backend", choices=("legacy", "unified"), default="unified", help="Backend used in published mode (default: unified)")
    p_cmp.add_argument("--nmo", help="Path to nmo CLI binary")
    p_cmp.add_argument("--libnmo", default=str(DEFAULT_LIBNMO))
    p_cmp.add_argument("--toolchain", default=str(DEFAULT_TOOLCHAIN))
    p_cmp.add_argument("--game", default=str(DEFAULT_GAME))
    p_cmp.add_argument("--elements", help="Cached stock Ballance elements directory")
    p_cmp.add_argument("--work-dir", help="Scratch directory for temporary builds")
    p_cmp.add_argument("--keep-work", action="store_true", help="Keep scratch build directories after comparison")
    p_cmp.add_argument("--json", help="Optional JSON report output path")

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
    p_pre.add_argument("--toolchain", default=str(DEFAULT_TOOLCHAIN))
    p_pre.add_argument("--game", default=str(DEFAULT_GAME))

    args = parser.parse_args()
    if getattr(args, "toolchain", None):
        os.environ["BALLANCE_TOOLCHAIN"] = str(Path(args.toolchain).expanduser().resolve())
    handlers = {
        "list": cmd_list,
        "catalog": cmd_catalog,
        "verify": cmd_verify,
        "build": cmd_build,
        "compare": cmd_compare,
        "sync": cmd_sync,
        "package": cmd_package,
        "preview": cmd_preview,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
