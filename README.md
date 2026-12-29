# BallanceMaps

English | [简体中文](README_zh-CN.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Format: Virtools 2.1 v8](https://img.shields.io/badge/Format-Virtools%202.1%20(v8)-green.svg)](#standards)

A standardized collection of standalone custom **Ballance** levels, procedural generators, route definitions, previews, and build/verification tooling built with [`libnmo`](https://github.com/doyaGu/libnmo).

The maps in this repository target **original Ballance (2004 Virtools 2.1)**, **[Ballanced](https://github.com/doyaGu/Ballanced)**, and **[BallanceModLoaderPlus (BML+)](https://github.com/doyaGu/BallanceModLoaderPlus)** with zero external DLL dependencies.

The [Equilibrium preview](maps/equilibrium/README.md) has been tested in libnmo with IVP. Retail playtesting is pending.

---

## Showcase

| [Skyrail Cross](maps/skyrail-cross/README.md) · `Scripted` | [Hourglass Spire](maps/hourglass-spire/README.md) · `Standard` |
| :---: | :---: |
| ![Skyrail Cross](maps/skyrail-cross/previews/01_1F_station_train_docked.png) | ![Hourglass Spire](maps/hourglass-spire/previews/clocktower_closeup.png) |
| 3-deck cross-shaped light-rail terminal with two self-driving Virtools 2.1 shuttle trains | Vertical double-helix clocktower with procedural 3D buttresses, gears, and astrolabe dial |

| [Rail Haven](maps/rail-haven/README.md) · `Standard` | [Helix Viaduct](maps/helix-viaduct/README.md) · `Standard` |
| :---: | :---: |
| ![Rail Haven](maps/rail-haven/previews/panorama.png) | ![Helix Viaduct](maps/helix-viaduct/previews/panorama.png) |
| Compact 7-sector aerial rail interchange revisiting shared rooms at multiple heights | 4-deck central hub linked by keeled S-bends, banked arcs, weave, and double helices |

---

## Map Catalog (21 Maps, Chronological)

- **`Standard`** (13 maps): Pure geometry + stock Ballance `PH_Groups` only, **0 embedded scripts** (same class layout as the 13 original retail levels).
- **`Scripted`** (8 maps): Embeds native Virtools 2.1 `CKBehavior` scripts using built-in building blocks only (zero external DLLs).

| # | Created | Name | Type | Download | Previews | Build | Sectors | Points | Lives | Size |
| -: | --- | --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 2026-11-01 | **[Knot Route](maps/knot-route/README.md)** | Standard | [`Knot_Route.nmo`](maps/knot-route/Knot_Route.nmo) | [Panorama](maps/knot-route/previews/panorama.png) · [Overview](maps/knot-route/previews/overview.png) | `route` | 4 | 5 | 1 | 309.5 KB |
| 2 | 2026-11-02 | **[Fork Route](maps/fork-route/README.md)** | Standard | [`Fork_Route.nmo`](maps/fork-route/Fork_Route.nmo) | [Panorama](maps/fork-route/previews/panorama.png) · [Overview](maps/fork-route/previews/overview.png) | `route` | 4 | 16 | 3 | 185.4 KB |
| 3 | 2026-11-02 | **[Ballance Sample](maps/ballance-sample/README.md)** | Standard | [`Ballance_Sample.nmo`](maps/ballance-sample/Ballance_Sample.nmo) | [Panorama](maps/ballance-sample/previews/panorama.png) · [Overview](maps/ballance-sample/previews/overview.png) | `route` | 3 | 6 | 1 | 336.0 KB |
| 4 | 2026-11-02 | **[Three Balls](maps/three-balls/README.md)** | Standard | [`Three_Balls.nmo`](maps/three-balls/Three_Balls.nmo) | [Panorama](maps/three-balls/previews/panorama.png) · [Overview](maps/three-balls/previews/overview.png) | `route` | 4 | 14 | 4 | 216.7 KB |
| 5 | 2026-11-04 | **[Rail Haven](maps/rail-haven/README.md)** | Standard | [`Rail_Haven.nmo`](maps/rail-haven/Rail_Haven.nmo) | [Panorama](maps/rail-haven/previews/panorama.png) · [Overview](maps/rail-haven/previews/overview.png) | `route` | 7 | 18 | 2 | 1009.1 KB |
| 6 | 2026-11-04 | **[Plates Recovery Experiment](maps/plates-recovery-experiment/README.md)** | Standard | [`Plates_Recovery_Experiment.nmo`](maps/plates-recovery-experiment/Plates_Recovery_Experiment.nmo) | [Panorama](maps/plates-recovery-experiment/previews/panorama.png) · [Overview](maps/plates-recovery-experiment/previews/overview.png) | `binary` | 5 | 16 | 4 | 347.4 KB |
| 7 | 2026-11-09 | **[Crown Citadel](maps/crown-citadel/README.md)** | Standard | [`Crown_Citadel.nmo`](maps/crown-citadel/Crown_Citadel.nmo) | [Panorama](maps/crown-citadel/previews/panorama.png) · [Overview](maps/crown-citadel/previews/overview.png) | `generator` | 8 | 31 | 3 | 262.6 KB |
| 8 | 2026-11-09 | **[Helix Viaduct](maps/helix-viaduct/README.md)** | Standard | [`Helix_Viaduct.nmo`](maps/helix-viaduct/Helix_Viaduct.nmo) | [Panorama](maps/helix-viaduct/previews/panorama.png) · [Overview](maps/helix-viaduct/previews/overview.png) | `generator` | 8 | 34 | 3 | 1061.5 KB |
| 9 | 2026-11-09 | **[Interlock Loop](maps/interlock-loop/README.md)** | Standard | [`Interlock_Loop.nmo`](maps/interlock-loop/Interlock_Loop.nmo) | [After](maps/interlock-loop/previews/after.png) · [Diff](maps/interlock-loop/previews/before_after.png) | `patch` | 7 | 29 | 2 | 1013.5 KB |
| 10 | 2026-11-30 | **[Hourglass Spire](maps/hourglass-spire/README.md)** | Standard | [`Hourglass_Spire.nmo`](maps/hourglass-spire/Hourglass_Spire.nmo) | [Panorama](maps/hourglass-spire/previews/panorama.png) · [Closeup](maps/hourglass-spire/previews/clocktower_closeup.png) | `sculpted` | 8 | 39 | 3 | 1078.0 KB |
| 11 | 2026-11-30 | **[Skyrail Cross](maps/skyrail-cross/README.md)** | **Scripted** | [`Skyrail_Cross.nmo`](maps/skyrail-cross/Skyrail_Cross.nmo) | [Hub](maps/skyrail-cross/previews/map_01_hub_architecture.png) · [Network](maps/skyrail-cross/previews/map_02_full_network.png) | `scripted` | 8 | 32 | 3 | 560.5 KB |
| 12 | 2026-12-01 | **[Locksmith Vault](maps/locksmith-vault/README.md)** | Standard | [`Locksmith_Vault.nmo`](maps/locksmith-vault/Locksmith_Vault.nmo) | [Panorama](maps/locksmith-vault/previews/panorama.png) · [Overview](maps/locksmith-vault/previews/overview.png) | `puzzle` | 4 | 13 | 4 | 88.4 KB |
| 13 | 2026-12-04 | **[Helios Velodrome](maps/helios-velodrome/README.md)** | **Scripted** | [`Helios_Velodrome.nmo`](maps/helios-velodrome/Helios_Velodrome.nmo) | [Panorama](maps/helios-velodrome/previews/panorama.png) · [Overview](maps/helios-velodrome/previews/overview.png) | `puzzle` | 5 | 66 | 3 | 1550.3 KB |
| 14 | 2026-12-11 | **[Cloud Harbor](maps/cloud-harbor/README.md)** | Standard | [`Cloud_Harbor.nmo`](maps/cloud-harbor/Cloud_Harbor.nmo) | [Panorama](maps/cloud-harbor/previews/panorama.png) · [Overview](maps/cloud-harbor/previews/overview.png) · [Offline viewer](maps/cloud-harbor/Cloud_Harbor.html) | `puzzle` | 7 | 31 | 4 | 690.5 KB |
| 15 | 2026-12-11 | **[Starlock Orrery](maps/starlock-orrery/README.md)** | **Scripted** | [`Starlock_Orrery.nmo`](maps/starlock-orrery/Starlock_Orrery.nmo) | [Panorama](maps/starlock-orrery/previews/panorama.png) · [Overview](maps/starlock-orrery/previews/overview.png) · [Offline viewer](maps/starlock-orrery/Starlock_Orrery.html) | `puzzle` | 7 | 24 | 3 | 922.0 KB |
| 16 | 2026-12-11 | **[Dragonwake](maps/dragonwake/README.md)** | **Scripted** | [`Dragonwake.nmo`](maps/dragonwake/Dragonwake.nmo) | [Panorama](maps/dragonwake/previews/panorama.png) · [Overview](maps/dragonwake/previews/overview.png) · [Offline viewer](maps/dragonwake/Dragonwake.html) | `puzzle` | 8 | 53 | 3 | 3054.3 KB |
| 17 | 2026-12-11 | **[Dragonheart](maps/dragonheart/README.md)** | **Scripted** | [`Dragonheart.nmo`](maps/dragonheart/Dragonheart.nmo) | [Panorama](maps/dragonheart/previews/panorama.png) · [Overview](maps/dragonheart/previews/overview.png) · [Offline viewer](maps/dragonheart/Dragonheart.html) | `puzzle` | 4 | 37 | 3 | 2693.1 KB |
| 18 | 2026-12-11 | **[Windlass](maps/windlass/README.md)** | **Scripted** | [`Windlass.nmo`](maps/windlass/Windlass.nmo) | [Panorama](maps/windlass/previews/panorama.png) · [Overview](maps/windlass/previews/overview.png) · [Offline viewer](maps/windlass/Windlass.html) | `puzzle` | 8 | 44 | 7 | 1056.6 KB |
| 19 | 2026-12-11 | **[Whale Post](maps/whale-post/README.md)** | **Scripted** | [`WhalePost.nmo`](maps/whale-post/WhalePost.nmo) | [Panorama](maps/whale-post/previews/panorama.png) · [Overview](maps/whale-post/previews/overview.png) · [Offline viewer](maps/whale-post/WhalePost.html) | `puzzle` | 7 | 26 | 3 | 2637.1 KB |
| 20 | 2026-12-11 | **[Equilibrium (the borrowed bridge)](maps/equilibrium/README.md)** | **Scripted** | [`Equilibrium.nmo`](maps/equilibrium/Equilibrium.nmo) | [Panorama](maps/equilibrium/previews/panorama.png) · [Overview](maps/equilibrium/previews/overview.png) · [Twin flaps](maps/equilibrium/previews/flaps.png) | `puzzle` | 5 | 13 | 23 | 6362.9 KB |
| 21 | 2026-12-22 | **[Hanging Cloister](maps/hanging-cloister/README.md)** | Standard | [`Hanging_Cloister.nmo`](maps/hanging-cloister/Hanging_Cloister.nmo) | [Panorama](maps/hanging-cloister/previews/panorama.png) · [Overview](maps/hanging-cloister/previews/overview.png) · [In-game](maps/hanging-cloister/previews/gameplay.png) | `scene` | 8 | 25 | 4 | 704.2 KB |

Machine-readable index: [`catalog.json`](catalog.json).

---

## How to Play

### Option 1: BallanceModLoaderPlus (BML+) — Recommended

Copy any `.nmo` file into your `ModLoader/Maps/` folder and launch it from the in-game **Custom Maps** menu:

- **Windows / Linux (standard install)**: `<Ballance>/ModLoader/Maps/`
- **macOS `.app` bundle (Ballanced + BML+)**: `Ballance.app/Contents/Resources/ModLoader/Maps/`

To sync all 21 maps, run the following command.

```sh
python3 tools/maps.py sync /path/to/Ballance
# macOS .app bundle (automatically re-signs ad-hoc signature after syncing):
python3 tools/maps.py sync /path/to/Ballance.app
```

By default, `sync` keeps other `.nmo` files in `ModLoader/Maps/` untouched, while overwriting any existing `.nmo` files with the same filenames as maps in this repository. Only pass `--clean` if you want to delete `.nmo` files in the target `Maps/` directory that do not belong to BallanceMaps.

### Option 2: Original Ballance (2004, without Mod Loader)

1. Back up `3D Entities/Level/Level_01.NMO` (or any slot `Level_01.NMO`–`Level_13.NMO`) in your Ballance installation.
2. Copy the chosen map `.nmo` to that path and rename it to `Level_01.NMO`.
3. Launch Ballance and play Level 1.

---

## Standards & Repository Layout

Every map under `maps/<slug>/` adheres to the following rules (enforced by `tools/maps.py verify` and GitHub Actions CI):

1. **Virtools 2.1 (File Version 8)**: Validated with `nmo validate all` (0 errors, 0 warnings) and verified binary header (`Nemo Fi\0`, `ck_version = 0x13022002`, `file_version = 8`).
2. **Stock Ballance compatibility**: Uses only the 23 stock `PH_Groups` and standard Ballance structural groups, with no custom PH overrides or external DLLs.
3. **Chronological catalog**: Every `map.json` carries an ISO-8601 `created_at` timestamp, and `catalog.json` is ordered chronologically.
4. **Uniform structure & bilingual docs**:
   ```text
   maps/<slug>/
   ├── map.json             # Metadata manifest (id, name, created_at, SHA-256, stats, build config)
   ├── <Display_Name>.nmo   # Standalone playable Virtools v8 compressed level
   ├── README.md            # English level guide (required)
   ├── README_zh-CN.md      # Simplified Chinese level guide (required)
   ├── previews/            # Textured panorama.png / overview.png / in-game screenshots
   └── src/                 # Route JSON, procedural generators, and scenario suites
   ```

---

## Tooling (`tools/maps.py`)

Requires Python 3.10+ (standard library only for `list`, `verify --skip-nmo`, `sync`, and `package`). Building maps from source or rendering previews additionally requires [`BallanceToolkit`](https://github.com/doyaGu/BallanceToolkit) (the map toolchain; `--toolchain`, default `../BallanceToolkit`), [`libnmo`](https://github.com/doyaGu/libnmo) (the `nmo` CLI and its `data/`) and a local copy of Ballance's retail assets.

```sh
# List all maps chronologically
python3 tools/maps.py list

# Verify manifests, SHA-256 hashes, v8 headers, previews, and catalog order (no nmo needed)
python3 tools/maps.py verify --skip-nmo

# Full verification with nmo CLI (nmo validate all + stock PH group audit)
python3 tools/maps.py verify --nmo /path/to/nmo --libnmo /path/to/libnmo

# Rebuild one or all buildable maps from source
python3 tools/maps.py build skyrail-cross --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance
python3 tools/maps.py build --all --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance

# Render textured panorama.png & overview.png previews
python3 tools/maps.py preview --missing --nmo /path/to/nmo --libnmo /path/to/libnmo --game /path/to/Ballance

# Package standalone release ZIP(s) containing .nmo, bilingual READMEs, and previews/
python3 tools/maps.py package skyrail-cross hourglass-spire -o /tmp/ballance-map-releases
```

Environment variables `NMO_BIN`, `LIBNMO_ROOT`, `BALLANCE_TOOLCHAIN`, `BALLANCE_GAME`, and `BALLANCE_MAPS_WORK_DIR` can be set to avoid repeating CLI flags.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for map submission standards and workflow.

## License & Legal Notice

This repository (maps, route definitions, generators, previews, and scripts) is licensed under the [MIT License](LICENSE).

*Ballance* is a trademark of Atari / Cyparade. This repository does **not** redistribute any original retail game assets (`Textures/`, `Sounds/`, `base.cmo`, `Levelinit.nmo`, or stock `PH/*.nmo` files); a legitimate copy of Ballance is required to play or rebuild the maps.
