# Fork Route

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A 4-sector branching course combining octagonal hub forks, optional reward spurs, hairpin single-beam gauntlets with swinging sacks, a stone-box maze and switch bridge, and chained diamond-node drops.

![Fork Route Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Fork_Route.nmo`](Fork_Route.nmo) (Virtools 2.1 File Version 8, zlib-9, ~211.9 KB) |
| Created | `2026-11-02 01:03` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 4 sectors / 3 checkpoints / 19 rewards (16 Extra Points + 3 Extra Lives) |
| Build Kind | `route` (`src/route.json`) |

## Sector Overview

1. **Sector 1**: Octagonal hub junctions with optional box-and-block reward spurs, a humped bypass rail loop, and dual swinging sacks (`P_Modul_26`).
2. **Sector 2**: Long double-rail lead-in → triple 115-unit hairpin beams with swinging sacks → diamond landing node → twin 80-unit humped hairpin beams → diamond Extra Life landing.
3. **Sector 3**: Optional stone transformer spur (`P_Trafo_Stone`) → 3-block stone-box maze (`P_Modul_34`) → drawbridge (`P_Modul_25`) → seesaw (`P_Modul_30`) → stone counterweight branch opening the switch bridge (`P_Modul_37`) → back to wood (`P_Trafo_Wood`).
4. **Sector 4**: Four chained precision drops onto diamond nodes linked by humped single beams and angled rails, finishing across a block-lined 30×30 arena.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Fork_Route.nmo`](Fork_Route.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS).
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Fork_Route.nmo`](Fork_Route.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
