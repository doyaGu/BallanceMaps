# Helix Viaduct

English | [简体中文](README_zh-CN.md) | [All Maps](../../README.md)

An 8-sector 4-deck aerial hub (formerly *Rail Haven v3*) that reimagines Crown Citadel's central architecture by replacing its connecting spans with sculptural keeled-rib S-bends, banked arcs, a figure-eight variable-gauge weave, and two full 360° helices.

![Helix Viaduct Panorama](previews/panorama.png)

## Specifications

| Property | Value |
| --- | --- |
| File | [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo) (Virtools 2.1 File Version 8, zlib-9, ~1104.5 KB) |
| Created | `2026-11-09 01:13` |
| Map Type | Standard (no embedded scripts) |
| Compatibility | Original Ballance (2004), Ballanced, BallanceModLoaderPlus (stock `Levelinit.nmo` only) |
| Scale | 8 sectors / 7 checkpoints / 37 rewards (34 Extra Points + 3 Extra Lives) |
| Build Kind | `generator` (`src/gen.py`) |

## Highlights & Architectural Rail Grammar

Retaining the full 8-sector mechanism roster around the 4-deck central hub (`P_Dome` ×3, `P_Box` ×23, `P_Modul_37` ×2, `P_Modul_01` ×4, `P_Modul_26` ×5, `P_Modul_29` ×1, `P_Modul_41` ×6, `P_Modul_18` ×3, `P_Modul_19` ×1, `P_Modul_25` ×4, `P_Modul_30` ×1, `P_Modul_34` ×3, `P_Modul_17` ×1, `P_Modul_08` ×1, `P_Modul_03` ×1), Helix Viaduct elevates every transition into a signature rail set-piece:

- **Keeled-Rib Viaducts**: Custom ribbed and keeled rail profiles replace plain straight spans with keeled S-bends, banked wave tracks, dips, and sweeping hairpins.
- **Banked Crown Arcs (S4)**: Sweeping 90° banked curves carry the heavy Stone ball smoothly around the upper perimeter beneath the Top Deck.
- **Figure-Eight Weave & Split-Rail Drop (S5)**: A variable-gauge figure-eight interchange leads directly into a split-rail vertical drop after the counterweight return.
- **360° Keeled Helix & Cradle (S6)**: Descends from the Box Yard in a full-turn keeled helix terminating in a catching cradle.
- **Eased S-Sweep & Closing 360° Hub Helix (S7–S8)**: Flows out of the Troughs and twist via an eased-turn S-sweep, then coils down a grand 360° banked hub helix directly into the domed Base Deck finish.

## Installation

- **BallanceModLoaderPlus (BML+)**: Copy [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo) into `ModLoader/Maps/` (or `Ballance.app/Contents/Resources/ModLoader/Maps/` on macOS) and load it from the **Custom Maps** menu.
- **Original Ballance (2004)**: Back up `3D Entities/Level/Level_01.NMO`, copy [`Helix_Viaduct.nmo`](Helix_Viaduct.nmo) as `Level_01.NMO`, and play Level 1.

## Previews

- [`previews/panorama.png`](previews/panorama.png) — Textured isometric panorama
- [`previews/overview.png`](previews/overview.png) — Annotated overview with mechanism legend
