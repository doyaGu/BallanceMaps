# Plates Recovery Experiment

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A 5-sector experimental level focused on paper-ball recovery around hanging plates, dense ball-transformer cycling, and multi-stage wind lifts.

![Plates Recovery Experiment Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo) (Virtools 2.1 File Version 8, zlib-9, ~353.3 KB) |
| Created | `2026-11-04 16:33` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 5 sectors / 4 checkpoints / 20 rewards (16 Extra Points + 4 Extra Lives) |
| Build Kind | `binary` (standalone `.nmo`) |

## Highlights

- **Hanging-Plates Recovery Mechanics**: Centers on paper-ball handling and recovery loops around a hanging-plates module (`P_Modul_29`) combined with spare paper/wood ball spawns (`P_Ball_Paper` ×4, `P_Ball_Wood` ×1).
- **Dense Wind-Lift Network**: Features **12** fan / wind-lift units (`P_Modul_18`) chained together for sustained vertical climbs and mid-air course corrections.
- **Frequent Material Switching**: Uses 16 transformers across the five sectors (`P_Trafo_Stone` ×8, `P_Trafo_Paper` ×5, `P_Trafo_Wood` ×3), paired with a pusher (`P_Modul_01`), drawbridge (`P_Modul_25`), seesaw (`P_Modul_30`), and pushable crates (`P_Box` ×3).

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Plates_Recovery_Experiment.nmo`](Plates_Recovery_Experiment.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
