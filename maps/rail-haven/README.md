# Rail Haven

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A compact 7-sector aerial rail interchange where cargo, undercroft, spindle, and pressure routes revisit shared rooms at different heights with visible dependencies across Wood, Stone, and Paper tasks.

![Rail Haven Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Rail_Haven.nmo`](Rail_Haven.nmo) (Virtools 2.1 File Version 8, zlib-9, ~1048.6 KB) |
| Created | `2026-11-04 02:48` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 7 sectors / 6 checkpoints / 20 rewards (18 Extra Points + 2 Extra Lives) |
| Build Kind | `route` (`src/route.json`, with scenario suites in `src/scenarios.json`) |
| Physics Verification | All 9 authored IVP gameplay scenarios verified passing on stock `Levelinit.nmo` / stock `P_Modul_17` |

## Highlights & Progression

- **Layered Rail Interchange**: Rather than stretching linearly, Rail Haven stacks its routes around shared central spaces so earlier and later sectors cross above and below one another.
- **Route Flow**:
  1. **Cargo Gate**: Place the stone counterweight (`P_Ball_Stone`) to open the cargo switch (`P_Modul_37`), then return to Wood.
  2. **Undercroft Beams**: Read the swinging sack (`P_Modul_26`) across humped beam crests before dropping onto the lower rail.
  3. **Spindle & Pressure Spur**: Climb the shared spindle, switch to Paper (`P_Trafo_Paper`), and clear four fragile paper slabs (`P_Modul_41`) and dual wind lifts (`P_Modul_18`).
  4. **Wood Gauge & Mechanism Deck**: Return to Wood (`P_Trafo_Wood`) for variable-gauge rails, bank reversals, a rotating arm (`P_Modul_17`), and a drawbridge (`P_Modul_25`).
  5. **Outer Helix Return**: Finish through a curved single-beam balance, controlled drop, cradle recovery, and an outer helical sweep back to the goal.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Rail_Haven.nmo`](Rail_Haven.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Rail_Haven.nmo`](Rail_Haven.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
