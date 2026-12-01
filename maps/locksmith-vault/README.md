# Locksmith Vault

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

A carefully crafted **4-sector (3-checkpoint), 2-deck terraced pure-vanilla Ballance logic puzzle** (194-step BFS minimum / 84 core mechanism actions across 4 distinct wings, 0 embedded scripts) built and verified end-to-end with the [`tools/puzzle/`](../../tools/puzzle/) solver, 3D geometry compiler, and headless IVP anti-cheese verification suite.

![Locksmith Vault Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) (Virtools 2.1 File Version 8, ~100.4 KB) |
| Created | `2026-12-01 02:20` |
| Map Type | Standard (pure-vanilla logic puzzle, 0 embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus |
| Scale | 4 sectors (3 checkpoints) / 2 decks / 116 grid tiles / 17 rewards (13 Extra Points + 4 Extra Lives) |
| Build Kind | `puzzle` ([`tools.puzzle.demo_vault`](../../tools/puzzle/demo_vault.py)) |

## Four-Sector Escalating Architecture

Arranged as a terraced 4-quadrant horseshoe fortress (`NW -> SW -> SE -> NE`) linked by three authentic sealed `Floor_Checkpoint` pads (`PC_TwoFlames_01..03`), each sector hands off a different ball material (`Wood -> Paper -> Wood -> Stone -> Paper`) and introduces a distinct pure-vanilla Ballance deduction:

1. **Sector 1 — Outer Vault (NW Wing, `Wood -> CP_1 Paper`, `Y = 0 / +12`, 61 steps / 25 key actions)**
   - **Tri-Ball Quarantine Airlock**: Native `Floor_Start` (`PS_FourFlames_01`), standalone `Floor_Trafo_Wood` recovery pad, hanging plates (`P_Modul_29`, blocking Stone), and a narrow throat sealed by Crate **B1** (`P_Box`, blocking Paper).
   - **Drawbridge Ordering + Deck 1 Chute + 2-Box Stacked Well**: Pre-tip `P_Modul_25` as Wood before switching to Paper, ascend `P_Modul_18`, cross four `P_Modul_41` slabs, drop Crate **B2** down the diagonal-proof vertical chute, stack **B1 + B2** inside the watertight 2-box well `PIT_SOUTH`, transform to Stone, tip `P_Modul_37` (`SB_GOAL`), and cross three `P_Modul_41` slabs as Paper into `CP_1`.
2. **Sector 2 — Stone Courier (SW Wing, `Paper -> CP_2 Wood`, `Y = 0 / +12 -> -4.5`, 41 steps / 18 key actions)**
   - **No Stone Transformer**: Ascend as Paper via `S2_FAN`, cross three `P_Modul_41` slabs, transform `Paper -> Wood` on Deck 1, and drop Crate **B3** down the chute into the lower Sokoban hall.
   - **Crate Bridge + One-Way Steep Stone Launch Chute**: Fill `PIT_S2` (`1/1`) with **B3** first, then escort the loose `P_Ball_Stone` (**FB1**) across the crate bridge onto `S2_SW_COURT` and nudge it over a **2.5-unit vertical cliff drop** onto a walled launch ramp (`dy = -4.5`). Gravity accelerates **FB1** straight into `SB_S2` (`P_Modul_37`) while the player stays safely above, then descends a gentle stone ramp across `SB_S2` and `P_Modul_29` into `CP_2`.
3. **Sector 3 — Twin-Bridge Spire (SE Wing, `Wood -> CP_3 Stone`, `Y = -4.5 / +7.5`, 35 steps / 18 key actions)**
   - **Dual `P_Modul_25` Drawbridges & Irreversible Bastion Drop**: Enter across `P_Modul_29` quarantine, push Crate **B6** into `PIT_S3_A` (unlocking Paper) and pre-tip the lower `P_Modul_25` drawbridge before switching to Paper.
   - **Deck 1 Stone Transformation & Commit Order**: Ride `S3_FAN` to Deck 1, cross three `P_Modul_41` slabs, transform `Paper -> Stone`, tip the elevated Deck 1 `P_Modul_25` drawbridge, and **remember to drop Crate B5 down the chute BEFORE taking the irreversible Stone drop** onto the isolated Switch Bastion. Push **B5** into `PIT_S3_B`, trip `SB_S3_EXIT` as Stone, and carry Stone into `CP_3`.
4. **Sector 4 — Master Paradox (NE Wing, `Stone -> GOAL Paper`, `Y = -4.5 / +7.5 -> -9.0 -> +3.0`, 57 steps / 23 key actions)**
   - **Immediate Stone Switch + Material Paradox**: Arriving as Stone immediately trips `SB_S4_ENTRY`. Inside the Grand Vault, the finale `P_Modul_37` switch (`SB_FINALE`) sits **behind Stone-blocking `P_Modul_29` hanging plates** with no Stone transformer on the far side!
   - **Vertical Free-Ball Chute & Finale Sky-Lift Tower**: Fill `PIT_S4` with **B7**, pre-tip `DB_S4`, switch to Paper, ascend `S4_FAN` -> three `P_Modul_41` slabs -> Deck 1 Wood, clear blocking Crate **B8** into a side pocket, and drop Free `P_Ball_Stone` (**FB2**) down a vertical ball chute behind the hanging plates. Drop down as Wood, cross `P_Modul_29`, launch **FB2** down the steep one-way cliff chute to slam `SB_FINALE` flat, return to `S4_PAPER` (`Wood -> Paper`), cross `SB_FINALE`, ride the **Finale `P_Modul_18` Sky-Lift Tower** (`Y = -9.0 -> +3.0`), and glide across four sky-high `P_Modul_41` paper slabs into `PE_Balloon_01`.

## Automated Verification

- **Per-Sector Exact BFS & Ablation Audit**: All 4 sectors independently verified (`19,039` total explored states, `194` optimal steps / `84` core mechanism actions), **0 jumpable pit runways**, **0 death-carry exploits** (`Death-carry(1) == clean min_steps` in all 4 sectors), and every core latch, box, loose stone ball, and puzzle transformer proven necessary under ablation.
- **Geometry & Visual Integrity**: Automated 3D solid AABB audit checks all `495` solids with **0 overlaps**; coplanar triangle audit confirms **0 custom floor/wall Z-fighting overlaps**; all 3 `Floor_Checkpoint` pads are sealed flush on both ends with textured `Floor_Trafo_*` pedestals and native Ballance sandstone/timber materials.
- **Continuous Headless IVP & 15-Attack Anti-Cheese Suite**:
  - Zero-fall continuous playthrough (`Floor_Start -> CP_1 -> CP_2 -> CP_3 -> PE_Balloon_01`) triggers `Checkpoint reached` at frames `5366`, `8751`, `11895` (`last Checkpoint reached`), and `Level_Finish` at frame `16435` (`0` falls), with `ESC` pause verified (`Pause Level` fires).
  - **15/15 adversarial IVP attacks `BLOCKED (SAFE)`**: Sector 1 (empty/1-box well jumps, 500-frame continuous Wood push on `SB_GOAL`, Paper on `DB_FAN`, crate smuggling under lintel, throat squeezing, Wood in fan shaft, Stone on `CP_1` paper slabs), Sector 2 (empty `PIT_S2` jump, Wood diving down the 2.5-unit cliff launch chute without **FB1**), Sector 3 (Paper on `DB_S3_LOW`, skipping **B5** to jump `PIT_S3_B`), and Sector 4 (Stone rushing `P_Modul_29`, Wood diving down the finale cliff chute without **FB2**, Wood rushing the finale sky-lift tower).

<details>
<summary>Spoiler: 4-Sector High-Level Solution Outline</summary>

1. **Sector 1 (`Wood -> Paper`)**: Cross `P_Modul_29`, clear **B1** into the bottom layer of `PIT_SOUTH` (1/2), pre-tip `DB_FAN` as Wood, switch to Paper, ride `FAN_WELL` -> four `P_Modul_41` slabs -> Deck 1 Wood, drop **B2** down the chute and stack it onto **B1** (2/2), become Stone, trip `SB_GOAL`, return to Paper, cross `SB_GOAL` and three `P_Modul_41` slabs into `CP_1`.
2. **Sector 2 (`Paper -> Wood`)**: Ride `S2_FAN` -> three `P_Modul_41` slabs -> Deck 1 Wood, drop **B3** down the chute, stage **B3** into `PIT_S2` (1/1), then escort **FB1** (`P_Ball_Stone`) across the crate bridge and nudge it over the steep launch cliff onto `SB_S2`. Descend the west ramp across `SB_S2` and `P_Modul_29` into `CP_2`.
3. **Sector 3 (`Wood -> Stone`)**: Cross `P_Modul_29`, push **B6** into `PIT_S3_A`, pre-tip `DB_S3_LOW`, become Paper, ascend `S3_FAN` -> three `P_Modul_41` slabs -> Deck 1 Stone, tip elevated `DB_S3_HIGH`, push **B5** down the chute BEFORE dropping onto the Switch Bastion, push **B5** into `PIT_S3_B`, trip `SB_S3_EXIT` as Stone, and enter `CP_3`.
4. **Sector 4 (`Stone -> Paper`)**: Trip `SB_S4_ENTRY` as Stone, push **B7** into `PIT_S4`, pre-tip `DB_S4`, switch to Paper, ascend `S4_FAN` -> three `P_Modul_41` slabs -> Deck 1 Wood, push **B8** into the side pocket, drop **FB2** down the vertical ball chute, drop to Deck 0, cross `P_Modul_29` as Wood, launch **FB2** over the steep cliff onto `SB_FINALE`, return across `P_Modul_29` to `S4_PAPER` (`Wood -> Paper`), cross `SB_FINALE`, ride the finale `P_Modul_18` sky-lift tower, and cross the four sky-high `P_Modul_41` slabs into `PE_Balloon_01`.

</details>

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Locksmith_Vault.nmo`](Locksmith_Vault.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
