# Locksmith Vault

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A compact, high-density **2-sector (1-checkpoint), 2-deck pure-vanilla Ballance logic puzzle** (62-step minimum solution / 25 key mechanism actions, 0 embedded scripts) built and verified end-to-end with the [`tools/puzzle/`](../../tools/puzzle/) solver, 3D geometry compiler, and headless IVP cheese-hunter suite.

![Locksmith Vault Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) (Virtools 2.1 File Version 8, ~49.1 KB) |
| Created | `2026-12-01 02:20` |
| Map Type | Standard (pure-vanilla logic puzzle, 0 embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus |
| Scale | 2 sectors (1 checkpoint) / 2 decks / 30 grid tiles / 5 rewards (4 Extra Points + 1 Extra Life) |
| Build Kind | `puzzle` ([`tools.puzzle.demo_vault`](../../tools/puzzle/demo_vault.py)) |

## Puzzle Architecture & Mechanisms

Every mechanism in **Locksmith Vault** uses stock Ballance physics and authentic native visual assets (`Floor_Start`, `Floor_Checkpoint` sealed on both ends, textured `Floor_Trafo_Wood` / `Floor_Trafo_Stone` / `Floor_Trafo_Paper` pedestals, cohesive sandstone masonry, and zero-overlap geometry), formally audited by exact BFS (4,293 reachable states) and verified in headless IVP simulation:

- **Authentic Start & Tri-Ball Quarantine Airlock**: Spawns on a native `Floor_Start` pad (`PS_FourFlames_01`), crosses a standalone `Floor_Trafo_Wood` reset pedestal and stone anchor apron onto hanging plates (`P_Modul_29`, blocking Stone), then meets a narrow 1-tile throat sealed by Crate B1 (`P_Box`, blocking Paper), mathematically preventing death-carry material shortcuts.
- **Watertight 2-Box Stacked Well (`PIT_SOUTH`)**: A solid 4-sided 2-crate-deep masonry shaft (`6.8` gap) guarding the Stone transformer (`Floor_Trafo_Stone` + `P_Trafo_Stone`), with a capped approach runway so neither an empty nor a half-filled well can be jumped.
- **Timber Ball-Only Overhead Lintels**: Overhead `Floor_Wood` beams (`4.45` clearance) let all three ball types (`4.0` diameter) pass while blocking `5.0`-tall crates from entering the Paper or Switch corridors.
- **Drawbridge Ordering (`P_Modul_25`)**: Guards the fan chimney (`P_Modul_18`) — Wood or Stone can tip it down, whereas Paper cannot, forcing an explicit pre-unlock before transforming to Paper.
- **Upper Deck Vertical Crate Chute**: Paper ascends the guided `P_Modul_18` wind shaft (`+12` rise), crosses four fragile paper slabs (`P_Modul_41`), transforms to Wood on Deck 1 (`Floor_Trafo_Wood`), shoves Crate B2 down the guided vertical chute into the lower Sokoban hall, and returns via a one-way drop.
- **Stone-Only Counterweight Switch (`P_Modul_37`)**: No free stone ball is provided; only the player as **Ball_Stone** can tip the counterweight switch bridge toward the final three `P_Modul_41` fragile paper slabs, the sealed `Floor_Checkpoint` (`PC_TwoFlames_01`), and the stone finish apron leading into `PE_Balloon_01`.

## Automated Verification

- **Logic Audit**: 62-step shortest zero-death solution (`25` key steps), `Death-carry(1) = 62` (no exploit), every puzzle latch, box, and puzzle transformer strictly necessary under ablation.
- **Geometry & ESC Checks**: Automated solid-AABB overlap check and coplanar triangle audit report 0 floor/wall Z-fighting overlaps; pressing `ESC` in-level activates Ballance's native `Pause Level` flow via `PC_TwoFlames_01`.
- **IVP Physics**: Automated zero-fall playthrough triggers `Checkpoint reached` at frame `5506` and `Level_Finish` at frame `5658`; all 8 adversarial cheese attacks (empty/1-box well jumps, Wood on `P_Modul_37`, Paper on `P_Modul_25`, crate smuggling under lintel, throat squeezing, Wood in fan shaft, Stone on final paper slabs) are physically blocked.

<details>
<summary>Spoiler: High-Level Solution Outline</summary>

1. Cross `P_Modul_29` as **Wood**, push Crate **B1** out of the throat into the central hall, stage it via the south-east corner into the well mouth, and drop **B1** into the bottom layer of `PIT_SOUTH` (1/2).
2. While still **Wood**, tip the north-east `P_Modul_25` drawbridge down toward the fan well.
3. Visit the Paper alcove (`Wood → Paper`), cross the lowered drawbridge, ride `P_Modul_18` up to Deck 1, and cross the four `P_Modul_41` slabs.
4. Transform `Paper → Wood` on Deck 1, shove Crate **B2** down the vertical chute into the lower hall, and drop down the one-way chute behind it.
5. Push **B2** through the hall and stack it flush on top of **B1** inside `PIT_SOUTH` (2/2).
6. Cross the stacked crates to transform `Wood → Stone`, roll into the south-east switch court, and tip the `P_Modul_37` counterweight bridge as **Stone**.
7. Return to the Paper alcove (`Stone → Paper`), cross the lowered switch bridge and the final three `P_Modul_41` paper slabs into the finish balloon.

</details>

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
