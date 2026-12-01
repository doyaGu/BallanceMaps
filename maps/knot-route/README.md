# Knot Route

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A 4-sector woven knot course featuring a descending rail spiral, long log & U-trough runs, classic counterweight mechanisms, a vertical paper-ball fan ascent, and a final spiral finish.

![Knot Route Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Knot_Route.nmo`](Knot_Route.nmo) (Virtools 2.1 File Version 8, zlib-9, ~375.5 KB) |
| Created | `2026-11-01 23:23` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 4 sectors / 3 checkpoints / 6 rewards (5 Extra Points + 1 Extra Life) |
| Build Kind | `route` (`src/route.json`) |

## Sector Overview

1. **Sector 1**: Dual swinging sacks (`P_Modul_26`) → descending 4-turn rail loop → 400-unit log run with right-turning drops → twin U-trough jump with holed trough section.
2. **Sector 2**: Stone-on-box (`P_Modul_34`) → stone counterweight branch opening the switch bridge (`P_Modul_37`) → drawbridge (`P_Modul_25`) → seesaw (`P_Modul_30`) → rotating arm (`P_Modul_17`).
3. **Sector 3**: Paper transformer (`P_Trafo_Paper`) → 4 fragile paper slabs (`P_Modul_41`) → wind lift (`P_Modul_18`), rail fan, and fan tower → hanging plates (`P_Modul_29`) → climbing log run.
4. **Sector 4**: Vertical lift (`P_Modul_03`) → wooden twist → swing (`P_Modul_08`) → long walkway → triple swinging sacks (`P_Modul_26`) → wide railed straight and spiral finish.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Knot_Route.nmo`](Knot_Route.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS).
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Knot_Route.nmo`](Knot_Route.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
