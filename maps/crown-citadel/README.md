# Crown Citadel

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

An 8-sector multi-deck octagonal citadel (formerly *Rail Haven v2*) where every sector orbits one 4-deck central hub through timber/stone viaducts, domes, mechanism rings, and a towering box-yard puzzle.

![Crown Citadel Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Crown_Citadel.nmo`](Crown_Citadel.nmo) (Virtools 2.1 File Version 8, zlib-9, ~298.7 KB) |
| Created | `2026-11-09 00:30` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 8 sectors / 7 checkpoints / 34 rewards (31 Extra Points + 3 Extra Lives) |
| Build Kind | `generator` (`src/gen.py`) |

## Sector Overview

All 8 sectors weave around one **4-deck octagonal hub** (Top Deck, Mid Deck, Crown, and Base Deck):

1. **S1 — Cargo Lock**: Top-deck dome (`P_Dome`), 6-box wide causeway, stone switch (`P_Modul_37`), dual pushers (`P_Modul_01`), and a diamond-node drop.
2. **S2 — Undercroft**: Four back-and-forth lanes combining five swinging sacks (`P_Modul_26`), humped/dipped beams, and a braking bay.
3. **S3 — Spindle & Pressure Exchange**: Paper wind staircase (`P_Modul_18`) and hanging plates (`P_Modul_29`) into the Mid Deck, followed by six fragile paper slabs (`P_Modul_41`), flaps (`P_Modul_19`), and a fan lift up to the Crown.
4. **S4 — Crown**: Heavy Stone-ball 3/4 loop orbiting the hub directly beneath the Top Deck, featuring twin drawbridges (`P_Modul_25`) and a seesaw (`P_Modul_30`).
5. **S5 — Counterweight Return**: Three-block stone-box maze (`P_Modul_34`), mirrored stone switch (`P_Modul_37`), Wood rotating arm (`P_Modul_17`), and arched timber plank.
6. **S6 — Box Yard**: Stepped 1 / 3 / 6 / 9-high crate towers (`P_Box` ×25 across the level) framing a second dome, linked by a swing (`P_Modul_08`) and drawbridge (`P_Modul_25`).
7. **S7 — Troughs**: Crossed timber logs, parallel U-trough lane, jump ramp, and twisted track.
8. **S8 — Haven Approach**: Vertical lift (`P_Modul_03`), pushers (`P_Modul_01`), and final sweep into the Base Deck finish balloon.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Crown_Citadel.nmo`](Crown_Citadel.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Crown_Citadel.nmo`](Crown_Citadel.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
