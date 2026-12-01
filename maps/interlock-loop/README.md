# Interlock Loop

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A 7-sector expanded edition of [Rail Haven](../rail-haven/README.md) (formerly *Rail Haven v4*) built via programmatic route patching, adding mid-rail reward pads, a second swinging sack on the Sector 2 zigzag beam, and 11 extra points along its signature curves and closing helix.

![Interlock Loop Panorama](previews/after.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Interlock_Loop.nmo`](Interlock_Loop.nmo) (Virtools 2.1 File Version 8, zlib-9, ~1050.0 KB) |
| Created | `2026-11-09 01:31` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 7 sectors / 6 checkpoints / 31 rewards (29 Extra Points + 2 Extra Lives) |
| Build Kind | `patch` (`src/patch.py` patching `../../rail-haven/src/route.json`) |
| Physics Verification | All 9 inherited IVP gameplay scenarios verified passing on stock `Levelinit.nmo` / stock `P_Modul_17` |

## What's Expanded Over Rail Haven

- **Dual Swinging Sacks (`P_Modul_26` ×2)**: Adds a second swinging sack obstacle on the Sector 2 zigzag beam, tightening timing rhythm across the undercroft crests.
- **Expanded Reward Line (+11 Extra Points, 29 Total)**: Places intermediate mid-rail floor pads in Sectors 1 and 4 and lines the sweeping curves and outer closing helix in Sectors 4, 5, and 7 with score rewards that guide optimal racing lines.
- **Non-Destructive Patch Architecture**: Generated cleanly by `src/patch.py` on top of Rail Haven's canonical `route.json`, keeping both levels synchronized while remaining 100% stock `Levelinit.nmo` compatible.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Interlock_Loop.nmo`](Interlock_Loop.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Interlock_Loop.nmo`](Interlock_Loop.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

| Interlock Loop (After) | Rail Haven vs. Interlock Loop |
| :---: | :---: |
| ![Interlock Loop](previews/after.png) | ![Before and After Comparison](previews/before_after.png) |

- [`previews/after.png`](previews/after.png) — Interlock Loop full view
- [`previews/before.png`](previews/before.png) — Baseline Rail Haven view
- [`previews/before_after.png`](previews/before_after.png) — Side-by-side before/after comparison
