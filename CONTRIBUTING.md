# Contributing to BallanceMaps

Thank you for contributing custom Ballance maps or tooling improvements!

## Map Standards

Every map under `maps/<slug>/` must follow these requirements:

1. **Naming**:
   - Directory slug: lowercase kebab-case (e.g. `skyrail-cross`).
   - Map file: Title Case with underscores matching the display name (e.g. `Skyrail_Cross.nmo`).
2. **Format & Compatibility**:
   - Exported as **Virtools 2.1 File Version 8** (`ck_version = 0x13022002`, `file_version = 8`).
   - Must pass `nmo validate all` with **0 errors and 0 warnings**.
   - **Stock Ballance compatibility**: use only stock Ballance `PH_Groups` and standard structural groups; do **not** include custom PH overrides, `mechanisms.instances` overrides, or external DLL dependencies. Every `.nmo` must be drop-in playable in original Ballance, Ballanced, and BallanceModLoaderPlus (BML+).
3. **Directory Layout**:
   ```text
   maps/<slug>/
   ├── map.json             # Required metadata manifest
   ├── <Display_Name>.nmo   # Required playable Virtools v8 level
   ├── README.md            # Required English level guide
   ├── README_zh-CN.md      # Required Simplified Chinese level guide
   ├── previews/            # Required: at least panorama.png (and overview.png)
   └── src/                 # Optional: route.json, generator scripts, scenario suites
   ```
4. **Manifest (`map.json`)**:
   - Required fields: `schema_version` (`1`), `id` (matches `<slug>`), `name`, `file`, `created_at` (ISO-8601 timestamp with timezone, e.g. `2026-11-30T17:41:42-05:00`), `format` (`"virtools-v8"`), `summary`, and `build` (`{"kind": "route" | "generator" | "patch" | "sculpted" | "scripted" | "puzzle" | "binary", ...}`).
   - Computed fields (`uses_scripts`, `size_bytes`, `sha256`, `stats`, `previews`, `readme`, `readme_zh`) and top-level `catalog.json` (sorted chronologically by `created_at`) are maintained by `tools/maps.py`. `uses_scripts` is verified against the `.nmo`'s actual `CKBehavior` count (`false` for standard maps with 0 behaviors; `true` for scripted maps).
5. **No Personal Paths or Original Game Assets**:
   - Never commit retail Ballance textures, sounds, `base.cmo`, `Levelinit.nmo`, stock `PH/*.nmo`, or hardcoded local machine paths (`/Users/...`, `C:\Users\...`, etc.).

## Workflow

The map toolchain is [BallanceToolkit](https://github.com/doyaGu/BallanceToolkit); keep a checkout beside this repository or pass `--toolchain` / set `BALLANCE_TOOLCHAIN`. libnmo supplies the `nmo` CLI and its `data/`.

```sh
# 1. Build from source (if applicable)
python3 tools/maps.py build <slug> --libnmo /path/to/libnmo --game /path/to/Ballance --nmo /path/to/nmo

# 2. Render textured panorama.png & overview.png previews
python3 tools/maps.py preview <slug> --libnmo /path/to/libnmo --game /path/to/Ballance --nmo /path/to/nmo

# 3. Refresh map.json and catalog.json
python3 tools/maps.py catalog --libnmo /path/to/libnmo --nmo /path/to/nmo

# 4. Run full verification (also runs in CI with --skip-nmo)
python3 tools/maps.py verify --libnmo /path/to/libnmo --nmo /path/to/nmo
```
