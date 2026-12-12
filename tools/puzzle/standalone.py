"""Run an authored map generator in a clean directory, including its local imports."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main(entry):
    parser = argparse.ArgumentParser()
    for name in ("build", "elements", "nmo", "libnmo"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--backend", choices=("unified", "legacy"), default="unified")
    args = parser.parse_args()
    source = Path(entry).resolve().parent
    work = args.build.resolve()
    config = json.loads((source / "pipeline.json").read_text(encoding="utf-8"))
    stage = work / "source"
    stage.mkdir(parents=True)
    for script in [*source.glob("*.py"), source / "pipeline.json"]:
        shutil.copy2(script, stage / script.name)
    toolkit = Path(os.environ.get("BALLANCE_TOOLCHAIN", source.parents[3] / "BallanceToolkit"))
    env = dict(os.environ, OUT=str(work), NMO=str(args.nmo.resolve()),
               LIBNMO_ROOT=str(args.libnmo.resolve()), BALLANCE=os.environ["BALLANCE_GAME"],
               BALLANCE_ELEMENTS_DIR=str(args.elements.resolve()),
               PYTHONPATH=os.pathsep.join((str(toolkit.resolve()), str(source.parents[2]))))
    subprocess.run([sys.executable, "build.py"], cwd=stage, env=env, check=True)
    if any((work / "project" / name).exists() for name in ("native_dynamics.json", "3D Entities")):
        raise RuntimeError("Expected a standalone level")
    (work / config["pack"]["out"]).replace(work / "Level_01.NMO")

def pack_release(project, output, nmo, *, keep_checkpoint_normals=True, **options):
    """Match the normal storage of the published levels."""
    from ballance.core import project as records
    from ballance.core.obj import drop_derivable_normals
    from ballance.extract.release import pack_release as pack

    meta = json.loads((project / records.BUILD_RECORD).read_text(encoding="utf-8"))
    route = json.loads((project / records.ROUTE_SNAPSHOT).read_text(encoding="utf-8"))
    # Scripted lifts are physicalized at runtime, outside the floor emitter.
    # Only their decks receive the ball shadow, never the vertical guides.
    lifts = {f"Elev_{e['id']}_Platform" for e in route.get("elevators", [])}
    if lifts:
        path = project / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        for obj in manifest["scenes"][0]["objects"]:
            if obj["name"] in lifts:
                groups = obj.setdefault("groups", [])
                if "Shadow" not in groups:
                    groups.append("Shadow")
                lifts.remove(obj["name"])
        if lifts:
            raise ValueError(f"Missing lift decks: {sorted(lifts)}")
        path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        records.record(project, route, meta["warnings"], meta["native_assets"])

    # Preserve the original OBJ hashes for native resource verification.
    # Only simplify normals in the temporary release copy.
    with tempfile.TemporaryDirectory(prefix="map-pack-") as tmp:
        stage = Path(tmp) / "project"
        shutil.copytree(project, stage, ignore=shutil.ignore_patterns("*.csv", "*.log", "Level_01.NMO"))
        for path in stage.glob("*.obj"):
            if keep_checkpoint_normals and path.name == "PC_TwoFlames.obj":
                continue
            if "vn " in path.read_text(encoding="utf-8"):
                drop_derivable_normals(path)
        records.record(stage, route, meta["warnings"], meta["native_assets"])
        result = pack(stage, output, nmo, **options)
    check_receivers(route, output, nmo)
    return result


def check_receivers(route, output, nmo):
    """Catch lost receiver membership even on initially hidden scripted props."""
    expected = {p["name"] for p in route.get("props", []) if p.get("shadow") is True}
    expected.update(f"Elev_{e['id']}_Platform" for e in route.get("elevators", []))
    members = {obj["name"] for obj in nmo.groups(output).get("Shadow", [])}
    if missing := expected - members:
        raise ValueError(f"Missing ball shadow receivers in {output.name}: {sorted(missing)}")
