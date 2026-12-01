# Ballance Sample

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A compact 3-sector mechanism showcase demonstrating nearly every classic Ballance module—pushers, sacks, seesaw, hanging plates, rotating arm, counterweight switch, flaps, fragile slabs, swing, fan tower, lift, and timber troughs.

![Ballance Sample Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Ballance_Sample.nmo`](Ballance_Sample.nmo) (Virtools 2.1 File Version 8, zlib-9, ~412.0 KB) |
| Created | `2026-11-02 17:12` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 3 sectors / 2 checkpoints / 7 rewards (6 Extra Points + 1 Extra Life) |
| Build Kind | `route` (`src/route.json`) |

## Sector Overview

1. **Sector 1**: Dual swinging sacks (`P_Modul_26`) → pushers (`P_Modul_01`) → split-rail drop → seesaw (`P_Modul_30`) → hanging plates (`P_Modul_29`) → plank, long walkway, and cradle.
2. **Sector 2**: Stone-on-box (`P_Modul_34`) → rotating arm (`P_Modul_17`) → stone counterweight branch opening the switch bridge (`P_Modul_37`) → box-and-ball plaza → drawbridge (`P_Modul_25`) and flaps (`P_Modul_19`).
3. **Sector 3**: Paper transformer (`P_Trafo_Paper`) → 4 fragile paper slabs (`P_Modul_41`) → swing (`P_Modul_08`) → twist → rail fan, spiral, fan tower, and wind lift (`P_Modul_18`) → climbing log → vertical lift (`P_Modul_03`) → jump → crossed logs and twin U-troughs to the finish.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Ballance_Sample.nmo`](Ballance_Sample.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS).
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Ballance_Sample.nmo`](Ballance_Sample.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
