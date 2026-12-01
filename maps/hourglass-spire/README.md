# Hourglass Spire

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

An 8-sector vertical double-helix clocktower level built with `libnmo`'s parametric level toolchain and procedural 3D architectural sculpting.

![Hourglass Spire Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo) (Virtools 2.1 File Version 8, zlib-9, ~1225.5 KB) |
| Created | `2026-11-30 14:46` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 8 sectors / 7 checkpoints / 42 rewards (39 Extra Points + 3 Extra Lives) |
| Build Kind | `sculpted` (`src/gen.py` + `src/model_spire.py`) |
| Physics Verification | Full end-to-end IVP playthrough verified (21,049 frames, 0 falls, 7/7 checkpoints, 42/42 rewards, finish reached) |

## Highlights

- **Vertical Hourglass Double-Helix Layout**: Three vertically aligned octagonal belfry rings with 10×10 skylight oculi centered on `(0, Y, 0)` (Lower Belfry `Y = 0`, Waist Ring `Y = +48`, Crown Ring `Y = +110`) spanning **174 units** of total elevation change, intertwined by ascending (S1–S4) and descending (S5–S8) keeled-rib rail helices.
- **Procedural 3D Clocktower Sculpture** (13,864 triangles using native Ballance materials):
  - Four sweeping hyperboloid blue-stone flying buttresses, gothic crown canopy, and stepped `TowerRoof` steeple;
  - Concentric 20/24-tooth bronze clockwork gears tucked beneath all three belfry decks, crowned by an elevated **astrolabe dial with 3D clock hands (10:10)**;
  - Central plumb cable running through all three skylight shafts with three glowing faceted hourglass weights;
  - Twin stone-and-steel triumphal arches framing the southern finish sanctum.
- **Three-Ball Teamwork & Classic Mechanisms**: Wood, Paper, and Stone balls each play distinct roles across stone switches (`P_Modul_37`), dual pushers (`P_Modul_01`), swinging sacks (`P_Modul_26`), drawbridges (`P_Modul_25`), vertical lift (`P_Modul_03`), hanging plates (`P_Modul_29`), flaps (`P_Modul_19`), wind lifts & fan tower (`P_Modul_18`), stone-box maze (`P_Modul_34`), seesaw (`P_Modul_30`), fragile slabs (`P_Modul_41`), swing (`P_Modul_08`), rotating arm (`P_Modul_17`), figure-eight variable-gauge weave, twist, jump, crossed logs, parallel U-troughs, and cradle.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Hourglass_Spire.nmo`](Hourglass_Spire.nmo) in its place as `Level_01.NMO`, and start Level 1.

## Previews

| Clocktower Closeup | Lower Belfry (In-Game) |
| :---: | :---: |
| ![Clocktower Closeup](previews/clocktower_closeup.png) | ![Lower Belfry](previews/ingame_01_lower_belfry.png) |

| Waist Belfry (In-Game) | Crown Belfry (In-Game) |
| :---: | :---: |
| ![Waist Belfry](previews/ingame_02_waist_belfry.png) | ![Crown Belfry](previews/ingame_03_crown_belfry.png) |

- [`previews/panorama.png`](previews/panorama.png) — Full textured isometric panorama
- [`previews/clocktower_closeup.png`](previews/clocktower_closeup.png) — 3D clocktower core and astrolabe dial closeup
- [`previews/ingame_01_lower_belfry.png`](previews/ingame_01_lower_belfry.png) · [`previews/ingame_02_waist_belfry.png`](previews/ingame_02_waist_belfry.png) · [`previews/ingame_03_crown_belfry.png`](previews/ingame_03_crown_belfry.png) · [`previews/ingame_04_undercroft_helix.png`](previews/ingame_04_undercroft_helix.png) — In-game rendered shots
