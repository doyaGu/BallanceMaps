# Three Balls

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A 4-sector level built around cycling smoothly between Wood, Paper, and Stone balls across dedicated branches, wind climbs, stone mazes, swinging-sack beams, and holed U-troughs.

![Three Balls Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Three_Balls.nmo`](Three_Balls.nmo) (Virtools 2.1 File Version 8, zlib-9, ~256.6 KB) |
| Created | `2026-11-02 18:17` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 4 sectors / 3 checkpoints / 18 rewards (14 Extra Points + 4 Extra Lives) |
| Build Kind | `route` (`src/route.json`) |

## Sector Overview

1. **Sector 1 (Wood → Paper → Stone → Wood)**: S-bend rail drop onto a diamond node → central hub branching to a Paper transformer, 4 fragile paper slabs (`P_Modul_41`), wind lift (`P_Modul_18`), and Stone transformer → stone counterweight push opening the switch bridge (`P_Modul_37`) → back to Wood.
2. **Sector 2 (Wood → Stone → Wood → Paper)**: Rotating arm (`P_Modul_17`) → Stone transformer → 3-block stone-box maze (`P_Modul_34`) → drawbridge (`P_Modul_25`) & seesaw (`P_Modul_30`) → Wood spur for hanging plates (`P_Modul_29`) → Paper transformer.
3. **Sector 3 (Paper → Wood)**: 6 fragile paper slabs (`P_Modul_41`) → wind lift, rail fan, and fan tower (`P_Modul_18`) → swing (`P_Modul_08`) → back to Wood.
4. **Sector 4 (Wood)**: Four alternating 120-unit humped/dipped beams with two swinging sacks (`P_Modul_26`) → elevated rail return → twin U-trough jump with holed section → double diamond-node drops into a block-lined finish plaza.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Three_Balls.nmo`](Three_Balls.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS).
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Three_Balls.nmo`](Three_Balls.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
