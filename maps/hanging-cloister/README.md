# Hanging Cloister

[简体中文](README_zh-CN.md) · [Level](Hanging_Cloister.nmo) · [Panorama](previews/panorama.png) · [Overview](previews/overview.png) · [In-game atrium](previews/gameplay.png)

An extreme-difficulty, 8-sector, 4-tier interlocking miniature diorama (*Hakoniwa*) built purely with stock Ballance physics and zero custom scripts (`behaviors = 0`). Rather than circling an empty perimeter, the route cuts directly across the same sunken twin-hole stone basin **four times** from perpendicular axes and elevations.

![Hanging Cloister — Atrium Cross-Cut](previews/gameplay.png)

## Course Highlights

1. **Tier B1 — Abyssal Twin-Hole Basin & Two-Beat Broken Viaduct (Sector 1, Wood)**: Plunge into a sculpted octagonal bowl bisected by a raised diagonal stone ridge flanked by two eccentric abyssal holes (plus an elevated narrow north bonus spur for an Extra Life), then hold momentum across two sequential sky-gaps.
2. **Tier 1F — Stone Downhill Hairpin, Drawbridge & Twin-Rail Gauntlet (Sector 2, Stone)**: Bulldoze a hanging sack (`P_Modul_26`), brake hard into a steep downhill hairpin, weigh down the drawbridge (`P_Modul_25`), and climb S-curve twin rails (`Phys_FloorRails`).
3. **Tier 1F — Dual-Branch Cloister Fork (Sector 3, Wood / Stone)**: Choose between the inner precision **climbing S-weave twin rails** (Wood) or the outer heavy **Stone endurance bastion** (two hanging sacks + crate guarding an Extra Life).
4. **Tier 2F — Atrium Cross-Cut #2 (Sector 4, Wood)**: Climb straight into the courtyard airspace over the twin-hole basin across **double tilting slabs (`P_Modul_41`) → wooden seesaw (`P_Modul_30`) → nine-plates rope bridge (`P_Modul_29`)** leading dead-ahead into CP4.
5. **Tier 2F — Banked Wooden Trough & Over-Gate Jump (Sector 5, Wood)**: Carve a banked curved wooden trough into an inverse-solved jump flying directly over Sector 1's start plunge onto an asymmetrically tapered stone catwalk.
6. **Tier 2.5F — Atrium Cross-Cut #3 (Sector 6, Wood ↔ Stone)**: Clear a step-down momentum gap, switch to Stone to smash the east hanging sack, then switch back to Wood to ride **climbing twin rails perpendicularly right over Sector 4's seesaw and the B1 basin** into a hole-pierced West Belfry platform.
7. **Tier 3F — Wind-Chimney, Sky-Ribbon & Dual Wind-Fan Relay (Sector 7, Paper)**: Ascend the SW wind-chimney (`P_Modul_18`) onto a narrow banked upper eaves ribbon with a step-down Paper sky-gap, then chain two mid-air wind fans across a floating stone stepping island.
8. **Tier 3F — Crown Twin Rails & Central Finish (Sector 8, Paper)**: Balance down the final high-altitude Paper twin rails into a wind-assisted sky-leap landing directly at the finish airship (`PE_Balloon`) hovering over the heart of the sunken courtyard.

| [Panorama](previews/panorama.png) | [Belfry 4-Tier Stack](previews/belfry.png) | [Crown Rails Finale](previews/finale.png) |
| :---: | :---: | :---: |
| ![Panorama](previews/panorama.png) | ![Belfry](previews/belfry.png) | ![Finale](previews/finale.png) |

## Play & Verification

Copy `Hanging_Cloister.nmo` into `ModLoader/Maps/` and launch it from BML+'s **Custom Maps** menu (or replace `Level_01.NMO` in original 2004 Ballance).

- **Static audit**: `btk check --strict` and `nmo validate all` pass with 0 errors, 0 warnings, 0 shadow bleed, and 0 custom scripts.
- **Physics verification**: Full 8-sector playthrough independently replayed with zero deaths in `libnmo` + IVP and verified end-to-end in native `Ballanced + BML+` fixed-key replay (7 checkpoints, 0 falls).

## Rebuild

From the repository root, run:

```sh
python3 tools/maps.py compare hanging-cloister
```

Edit [src/generate_scene.py](src/generate_scene.py) to regenerate [src/scene.json](src/scene.json).
