# Skyrail Cross

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

An 8-sector custom **Ballance** level centered on a **3-story stacked cross-shaped light-rail interchange terminal**, featuring procedural 3D transit architecture, **two genuinely self-driving Virtools 2.1 commuter shuttle trains**, elevated single-beam crane gantries, a variable-gauge banked interchange, a ventilation shaft paper ascent, and an 8-bay steel truss split-rail plunge.

![1F Island Station with Docked Light-Rail Train](previews/01_1F_station_train_docked.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo) (Virtools 2.1 File Version 8, zlib-9, ~624.4 KB) |
| Created | `2026-11-30 17:41` |
| Map Type | **Scripted** (92 embedded Virtools 2.1 behaviors / 2 shuttle train scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` & stock `Logics`/`3DTransfo` BBs only; zero external DLLs) |
| Scale | 8 sectors / 7 checkpoints / 35 rewards (32 Extra Points + 3 Extra Lives) |
| Build Kind | `scripted` (`src/gen.py` + `src/props_kit.py` + `src/animate_trains.py`) |
| Physics Verification | Continuous 10,227-frame IVP playthrough passed (7/7 checkpoints, 0 falls, 35/35 rewards, 13/13 gameplay contracts) |

## Architectural Highlights

### 1. Centerpiece: Three-Story Stacked Cross Terminal `(0, Y, 0)`
- **1F (`Y = 0`) North-South Island Platform**: Shaped island concourse with four skylight wells, physical glass screen doors (`Phys_FloorRails`), and 3-car articulated blue-steel light-rail trains running alongside both sides.
- **2F (`Y = +38`) Cross-Shaped Skylight Concourse**: 38 units of vertical clearance above 1F (avoiding top-down camera occlusion), featuring a central `12×12` atrium overlooking the 1F tracks below and looking up toward the 3F arched express hall above.
- **3F (`Y = +76`) East-West Elevated Express Viaduct**: Another 38 units above 2F, enclosed by 7 blue-steel parabolic arches and box girders running straight across the roof alongside a high-speed parallel express train.

### 2. Self-Driving Virtools 2.1 Light-Rail Trains
Two parallel visual sidings run native Virtools 2.1 scripted shuttle loops (`Linear Progression` + `Interpolator Vector` + `Set Position` + `Delayer` attached to `Train_Dispatcher`, with smooth acceleration/braking, 2.8–3.2 s station dwells, and return legs):
1. **`Train_Line1_NS`**: Runs north-south along the west 1F siding (`x = -17.5`), pulling into and departing from the 1F island platform.
2. **`Train_Express_3F`**: Runs east-west along the north 3F express track (`z = +16.5`), sweeping through the 3F blue-steel arch hall and paralleling the eastern steel truss bridge.

## 8-Sector Route Overview

1. **S1 · 1F Island Terminal (Wood → Stone)**: 1F island transfer station, glass screen doors, and departing light-rail train → tapering concrete viaduct → banked northeast curve.
2. **S2 · East Freight Depot (Stone → Wood)**: Eastern railyard box clearing → stone switch bridge (`P_Modul_37`) → **twin-train canyon** (two colliding parked trains framing a narrow depot corridor) and swinging signal sack (`P_Modul_26`).
3. **S3 · Overhead Crane Beams (Wood)**: Elevated gantry single-beam gauntlet (humped beam, wide-gap `16/14` beam hairpins, and climbing free-curve beam).
4. **S4 · 2F Cross Concourse (Wood)**: Vertical transfer lift (`P_Modul_03`) → banked southwest arc entering the **2F Cross Skylight Concourse**.
5. **S5 · West Gauge Interchange (Wood → Paper)**: Banked variable-gauge interchange (`rail_path` wave + eased curves with dynamic gauge `3.1–4.05`).
6. **S6 · Ventilation Shaft & Roof (Paper → Wood)**: Dual fans + ventilation shaft fan tower (`P_Modul_18`) climbing to roof height → 4 fragile paper slabs (`P_Modul_41`) and high roof catwalk onto the 3F western approach.
7. **S7 · 3F Express & Truss Drop (Wood)**: Climax — racing through the **3F blue-steel arched express hall** alongside the moving 3F train → 8-bay eastern steel truss drop → precision split-rail plunge (`fall split`).
8. **S8 · Wave Viaduct & Terminus (Wood)**: Eastern wave S-viaduct → narrowing concrete ramp → final free-curve beam sprint → eastern arched terminus and balloon finish.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and select it from **Custom Maps**.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Skyrail_Cross.nmo`](Skyrail_Cross.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

| Hub Architecture | Full 8-Sector Network |
| :---: | :---: |
| ![Hub Architecture](previews/map_01_hub_architecture.png) | ![Full Network](previews/map_02_full_network.png) |

| 3F Express Arch Vault | S7 Steel Truss Drop |
| :---: | :---: |
| ![3F Express Arch Vault](previews/05_3F_express_arch_vault.png) | ![S7 Truss Bridge Drop](previews/06_S7_truss_bridge_drop.png) |

- [`previews/map_01_hub_architecture.png`](previews/map_01_hub_architecture.png) · [`previews/map_02_full_network.png`](previews/map_02_full_network.png) — Multi-angle architecture & network diagrams
- [`previews/01_1F_station_train_docked.png`](previews/01_1F_station_train_docked.png) · [`previews/02_1F_station_train_departing.png`](previews/02_1F_station_train_departing.png) · [`previews/03_S2_twin_train_canyon.png`](previews/03_S2_twin_train_canyon.png) · [`previews/04_2F_cross_atrium.png`](previews/04_2F_cross_atrium.png) · [`previews/05_3F_express_arch_vault.png`](previews/05_3F_express_arch_vault.png) · [`previews/06_S7_truss_bridge_drop.png`](previews/06_S7_truss_bridge_drop.png) — In-game rendered shots
