"""Grid-grounded 4-sector (3-checkpoint), 2-deck pure-vanilla Ballance logic puzzle: 'Locksmith Vault'.

Single Source of Truth (`GridBoard`):
  1. Auto-derives exact per-sector `PuzzleSpec`s (collinear Sokoban & free-ball pushes,
     pit entries, doorway blockers, material gates, switches, chutes, and death-carry rules)
     and runs `audit_puzzle()` on all 4 sectors independently.
  2. Compiles directly to a standalone Virtools 2.1 (v8) `.nmo` (0 embedded scripts).

Four-Sector Escalating Architecture:
  - Sector 1 (Outer Vault,       entry Wood  -> CP_1 Paper): Tri-ball airlock, pre-tip drawbridge,
    Deck 1 crate chute, 2-box stacked pit, player-Stone counterweight switch, final paper slabs.
  - Sector 2 (Stone Courier,     entry Paper -> CP_2 Wood ): No Stone transformer! Ascend as Paper
    for Wood & Deck 1 crate drop, fill PIT_S2 first, then escort Free P_Ball_Stone across the crate
    bridge onto the P_Modul_37 counterweight pad.
  - Sector 3 (Twin-Bridge Spire, entry Wood  -> CP_3 Stone): Tight Sokoban unlock, dual P_Modul_25
    drawbridges (Deck 0 & Deck 1), Deck 1 Stone trafo, drop Crate B5 before taking the irreversible
    Stone drop onto an isolated switch bastion.
  - Sector 4 (Master Paradox,    entry Stone -> GOAL Paper): Immediate Stone-only entry switch,
    then a finale P_Modul_37 switch hidden behind Stone-blocking P_Modul_29 hanging plates! Drop a
    Free P_Ball_Stone from Deck 1 down a chute behind the plates, cross as Wood to push it, then
    finish as Paper across 4 fragile slabs into PE_Balloon_01.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from .kit import DECK_H, PIT_WELL_LEN, TILE, GridBoard
from .solver import BallKind, FreeBallSpec, SwitchSpec, audit_puzzle

SECTOR_ENTRY_BALLS: dict[int, BallKind] = {
    1: "Wood",
    2: "Paper",
    3: "Wood",
    4: "Stone",
}


def build_locksmith_vault_board() -> GridBoard:
    """Build exact 3D coordinates for the 4-sector Locksmith Vault (zero overlaps, zero cheese)."""
    b = GridBoard("Locksmith Vault", start_ball="Wood")

    # ==================================================================
    # SECTOR 1: THE OUTER VAULT (NW Quadrant, Wood -> CP_1 Paper)
    # ==================================================================
    b.set_sector(1)
    b.add_tile("START", -56.47, 0.0, 0.0, size=14.78, deck=0, native_pad="Floor_Start", note="Authentic Ballance start pad")
    b.add_tile("START_WOOD", -41.58, 0.0, 0.0, size=5.0, deck=0, trafo="Wood", no_walls=True, note="Wood reset pedestal")
    b.add_tile("START_APRON", -36.58, 0.0, 0.0, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Stone anchor apron before P_Modul_29")
    b.set_start("START", "+x")
    b.connect("START", "START_WOOD", "+x", "open", note="Classic 5-wide start runway")
    b.connect("START_WOOD", "START_APRON", "+x", "open", note="Flush stone apron anchoring P_Modul_29")

    # Central Sokoban Hall & Anti-Runup 2x2 Pit Court (Deck 0, Y = 0.0)
    b.add_tile("H_W", -15.0, 0.0, 0.0, deck=0, note="West landing from Hanging Plates")
    b.add_tile("H_THROAT", -7.5, 0.0, 0.0, deck=0, guide_width=5.5, note="1-tile throat initially sealed by Box B1")
    b.add_tile("H_C", 0.0, 0.0, 0.0, deck=0, note="North pit push pad (solid +z wall caps runway at 12.50)")
    b.add_tile("H_E", 7.5, 0.0, 0.0, deck=0, note="Central crossroads below Box B2 chute landing")
    b.add_tile("H_EE", 15.0, 0.0, 0.0, deck=0, note="East hub (leads to P_Modul_37 switch bridge SB_GOAL)")
    b.add_tile("H_S", 0.0, 0.0, -7.5, deck=0, guide_width=6.2, bevel_entrances=True, note="South well mouth")
    b.add_tile("H_SE", 7.5, 0.0, -7.5, deck=0, note="South-east corner staging tile")
    b.add_tile("H_SEE", 15.0, 0.0, -7.5, deck=0, note="East push pad behind H_SE & corridor to Switch Court")
    b.add_tile("H_N", 7.5, 0.0, 7.5, deck=0, note="Box B2 vertical chute landing pad")
    b.add_tile("H_NE", 15.0, 0.0, 7.5, deck=0, note="Northeast hub linking Hall, Paper Alcove, and Drawbridge DB_FAN")
    b.add_tile("H_NN", 7.5, 0.0, 15.0, deck=0, note="North lane behind H_N for pushing Box B2 south")
    b.add_tile("H_DROP_LAND", 0.0, 0.0, 15.0, deck=0, note="Landing pad for Deck 1 one-way drop")

    b.connect("START_APRON", "H_W", "+x", "plates", note="P_Modul_29 blocks Stone death-carry")
    b.connect("H_W", "H_THROAT", "+x", "open", blocked_by_box_at="H_THROAT")
    b.connect("H_THROAT", "H_C", "+x", "open")
    b.connect("H_C", "H_E", "+x", "open")
    b.connect("H_E", "H_EE", "+x", "open")
    b.connect("H_C", "H_S", "-z", "open")
    b.connect("H_E", "H_SE", "-z", "open")
    b.connect("H_EE", "H_SEE", "-z", "open")
    b.connect("H_S", "H_SE", "+x", "open")
    b.connect("H_SE", "H_SEE", "+x", "open")
    b.connect("H_E", "H_N", "+z", "open")
    b.connect("H_EE", "H_NE", "+z", "open")
    b.connect("H_N", "H_NE", "+x", "open")
    b.connect("H_N", "H_NN", "+z", "open")
    b.connect("H_DROP_LAND", "H_NN", "+x", "open")

    # South Wing: 2-Box Stacked Well -> Stone Transformer
    stone_cz = -7.5 - TILE / 2.0 - PIT_WELL_LEN - TILE / 2.0  # -21.8
    b.add_tile("STONE_ROOM", 0.0, 0.0, stone_cz, deck=0, trafo="Stone", guide_width=6.2, note="Stone transformer across 2-box well")
    b.connect("H_S", "STONE_ROOM", "-z", "box_pit", pit_id="PIT_SOUTH", pit_capacity=2)

    # Paper Wing + Drawbridge DB_FAN -> Fan Lift -> Deck 1
    b.add_tile("PAPER_ALCOVE", 22.5, 0.0, 7.5, deck=0, trafo="Paper", note="Paper transformer (side alcove)")
    b.add_tile("P_CORR", 15.0, 0.0, 15.0, deck=0, note="Approach corridor before Drawbridge DB_FAN")
    b.add_tile("FAN_WELL", 42.5, 0.0, 15.0, deck=0, note="P_Modul_18 vertical Paper wind lift")
    b.connect("H_NE", "PAPER_ALCOVE", "+x", "lintel", note="4.45 lintel blocks boxes")
    b.connect("H_NE", "P_CORR", "+z", "lintel", note="4.45 lintel blocks boxes")
    b.connect("P_CORR", "FAN_WELL", "+x", "drawbridge", latch_id="DB_FAN", note="P_Modul_25 Wood/Stone drawbridge")

    b.add_tile("U_EAST", 42.5, DECK_H, 22.5, deck=1, note="Deck 1 landing from Paper Fan Lift")
    b.add_tile("U_NORTH", 7.5, DECK_H, 22.5, deck=1, trafo="Wood", note="Deck 1 Wood transformer")
    b.add_tile("U_CHUTE", 7.5, DECK_H, 15.0, deck=1, guide_width=5.6, note="Box B2 perch north of chute onto H_N")
    b.add_tile("U_DROP", 0.0, DECK_H, 22.5, deck=1, note="One-way drop back to Deck 0 H_DROP_LAND")
    b.connect("FAN_WELL", "U_EAST", "+z", "paper_lift", note="P_Modul_18 Paper-only lift (+12)")
    b.connect("U_EAST", "U_NORTH", "-x", "paper_slabs", slab_count=4, note="4x P_Modul_41 Paper-only bridge")
    b.connect("U_NORTH", "U_CHUTE", "-z", "open", blocked_by_box_at="U_CHUTE")
    b.connect("U_NORTH", "U_DROP", "-x", "lintel")
    b.connect("U_DROP", "H_DROP_LAND", "-z", "drop", note="One-way 12-unit vertical drop")
    b.add_chute("U_NORTH", "U_CHUTE", "H_N", "-z")

    # Switch Court & East Exit to CP_1
    b.add_tile("SW_CORR1", 15.0, 0.0, -15.0, deck=0, note="Ball-only corridor to Switch Court")
    b.add_tile("SW_CORR2", 15.0, 0.0, -26.5, deck=0, note="South turn toward Switch Court")
    b.add_tile("SWITCH_COURT", 28.75, 0.0, -26.5, deck=0, note="P_Modul_37 Stone-only counterweight target pad")
    b.connect("H_SEE", "SW_CORR1", "-z", "lintel")
    b.connect("SW_CORR1", "SW_CORR2", "-z", "open")
    b.connect("SW_CORR2", "SWITCH_COURT", "+x", "open")

    b.add_tile("GOAL_APPROACH", 42.5, 0.0, 0.0, deck=0, note="Landing across SB_GOAL before Sector 1 exit slabs")
    b.connect(
        "H_EE", "GOAL_APPROACH", "+x", "switch_bridge",
        latch_id="SB_GOAL", switch_side="right", switch_room="SWITCH_COURT",
        note="P_Modul_37 Stone-only counterweight switch bridge",
    )
    b.add_tile("CP1_IN", 42.5, 0.0, -25.25, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Solid stone landing apron sealing CP_1 entry")
    b.add_checkpoint("CP_1", 42.5, 0.0, -32.67, "-z", sector_before=1, sector_after=2, note="Sector 1 -> Sector 2 checkpoint (arrive as Paper)")
    b.connect("GOAL_APPROACH", "CP1_IN", "-z", "paper_slabs", slab_count=3, sector=1, note="Sector 1 exit 3x P_Modul_41 Paper-only bridge")
    b.connect("CP1_IN", "CP_1", "-z", "open", sector=1, note="Seals CP_1 entry")

    b.box_starts.extend(["H_THROAT", "U_CHUTE"])
    b.switches.append(
        SwitchSpec(id="SW_GOAL", latch_id="SB_GOAL", room="SWITCH_COURT", player_balls=("Stone",))
    )
    b.extra_points.extend(["STONE_ROOM", "U_NORTH", "SWITCH_COURT", "GOAL_APPROACH"])
    b.extra_lives.append("PAPER_ALCOVE")

    # ==================================================================
    # SECTOR 2: THE STONE COURIER (SW Quadrant, Paper -> CP_2 Wood)
    # ==================================================================
    # No Stone transformer! Ascend as Paper for Wood & Deck 1 crate drop ->
    # fill PIT_S2 first -> escort Free P_Ball_Stone across the crate bridge
    # onto SB_S2's P_Modul_37 counterweight pad!
    b.set_sector(2)
    b.add_tile("S2_OUT", 42.5, 0.0, -40.09, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Seals CP_1 exit")
    b.add_tile("S2_ENTRY", 42.5, 0.0, -46.34, deck=0, note="Sector 2 arrival vestibule")
    b.add_tile("S2_PAPER", 50.0, 0.0, -46.34, deck=0, trafo="Paper", note="Paper recovery transformer (zero softlock)")
    b.connect("CP_1", "S2_OUT", "-z", "open", sector=2)
    b.connect("S2_OUT", "S2_ENTRY", "-z", "open", sector=2)
    b.connect("S2_ENTRY", "S2_PAPER", "+x", "lintel")

    # Deck 0 Hall (Z rows: -38.84, -46.34, -53.84, -61.34; X cols: 5.0, 12.5, 20.0, 27.5, 35.0, 42.5, 50.0)
    # Key design: S2_LANE_N (35.0, -61.34) has a SOLID +x backstop wall (x=38.1) so BOTH Crate B3 and
    # Free P_Ball_Stone FB1 pushed east stop dead-square at the mouth of PIT_S2 with zero overshoot!
    b.add_tile("S2_HUB", 42.5, 0.0, -53.84, deck=0, note="Sector 2 east entrance court")
    b.add_tile("S2_FAN", 50.0, 0.0, -53.84, deck=0, note="P_Modul_18 Paper lift to Sector 2 Deck 1")
    b.add_tile("S2_HALL_E", 35.0, 0.0, -53.84, deck=0, note="North push pad for PIT_S2 (solid +z wall caps runway at 12.50!)")
    b.add_tile("S2_HALL_C", 27.5, 0.0, -53.84, deck=0, note="Central Sokoban junction")
    b.add_tile("S2_HALL_N", 27.5, 0.0, -46.34, deck=0, note="North staging tile above S2_HALL_C")
    b.add_tile("S2_NN", 27.5, 0.0, -38.84, deck=0, note="North push pad behind S2_HALL_N")
    b.add_tile("S2_NNW", 20.0, 0.0, -38.84, deck=0, note="North lane linking S2_LAND to S2_NN")
    b.add_tile("S2_LAND", 20.0, 0.0, -46.34, deck=0, note="Crate B3 landing pad from Deck 1 chute")
    b.add_tile("S2_NW", 12.5, 0.0, -46.34, deck=0, note="West push pad behind S2_LAND")
    b.add_tile("S2_DROP_LAND", 12.5, 0.0, -53.84, deck=0, note="Landing pad for Sector 2 Deck 1 one-way drop")
    b.add_tile("S2_HALL_W", 20.0, 0.0, -53.84, deck=0, note="West hall tile")
    b.add_tile("S2_BALL_NW", 5.0, 0.0, -53.84, deck=0, note="West bypass to get behind Free Stone Ball FB1")
    b.add_tile("S2_BALL_W", 5.0, 0.0, -61.34, deck=0, note="West launch pad behind FB1")
    b.add_tile("S2_BALL_BAY", 12.5, 0.0, -61.34, deck=0, note="Free P_Ball_Stone FB1 holding bay")
    b.add_tile("S2_BALL_BACK", 20.0, 0.0, -61.34, deck=0, note="West push pad behind S2_STAGE & corridor to SB_S2")
    b.add_tile("S2_STAGE", 27.5, 0.0, -61.34, deck=0, note="South staging tile west of PIT_S2 mouth")
    b.add_tile("S2_LANE_N", 35.0, 0.0, -61.34, deck=0, guide_width=6.2, note="PIT_S2 north mouth with flat +x backstop wall")

    b.connect("S2_ENTRY", "S2_HUB", "-z", "lintel")
    b.connect("S2_HUB", "S2_FAN", "+x", "lintel")
    b.connect("S2_HUB", "S2_HALL_E", "-x", "open")
    b.connect("S2_HALL_E", "S2_HALL_C", "-x", "open")
    b.connect("S2_HALL_C", "S2_HALL_W", "-x", "open")
    b.connect("S2_HALL_W", "S2_DROP_LAND", "-x", "open")
    b.connect("S2_DROP_LAND", "S2_NW", "+z", "open")
    b.connect("S2_NW", "S2_LAND", "+x", "open")
    b.connect("S2_LAND", "S2_NNW", "+z", "open")
    b.connect("S2_NNW", "S2_NN", "+x", "open")
    b.connect("S2_NN", "S2_HALL_N", "-z", "open")
    b.connect("S2_LAND", "S2_HALL_N", "+x", "open")
    b.connect("S2_HALL_N", "S2_HALL_C", "-z", "open")
    b.connect("S2_LAND", "S2_HALL_W", "-z", "open")
    b.connect("S2_DROP_LAND", "S2_BALL_NW", "-x", "open")
    b.connect("S2_BALL_NW", "S2_BALL_W", "-z", "open")
    b.connect("S2_BALL_W", "S2_BALL_BAY", "+x", "open")
    b.connect("S2_BALL_BAY", "S2_BALL_BACK", "+x", "open")
    b.connect("S2_BALL_BACK", "S2_STAGE", "+x", "open")
    b.connect("S2_STAGE", "S2_LANE_N", "+x", "open")
    b.connect("S2_HALL_C", "S2_STAGE", "-z", "open")
    b.connect("S2_HALL_W", "S2_BALL_BACK", "-z", "lintel", note="Ball-only shortcut behind S2_STAGE so B3 and FB1 never jam")
    b.connect("S2_HALL_E", "S2_LANE_N", "-z", "open")

    # Deck 1 of Sector 2 (Y = +12.0): Paper Lift -> 3x P_Modul_41 -> Wood Trafo -> B3 Chute -> Drop
    b.add_tile("S2_U_E", 50.0, DECK_H, -61.34, deck=1, note="Sector 2 Deck 1 lift landing")
    b.add_tile("S2_U_W", 20.0, DECK_H, -61.34, deck=1, trafo="Wood", note="Sector 2 ONLY Wood transformer (Deck 1)")
    b.add_tile("S2_U_CHUTE", 20.0, DECK_H, -53.84, deck=1, guide_width=5.6, note="Crate B3 perch south of chute onto S2_LAND")
    b.add_tile("S2_U_DROP", 12.5, DECK_H, -61.34, deck=1, note="One-way drop to S2_DROP_LAND")
    b.connect("S2_FAN", "S2_U_E", "-z", "paper_lift", note="P_Modul_18 Paper lift (+12)")
    b.connect("S2_U_E", "S2_U_W", "-x", "paper_slabs", slab_count=3, note="3x P_Modul_41 Paper-only bridge")
    b.connect("S2_U_W", "S2_U_CHUTE", "+z", "open", blocked_by_box_at="S2_U_CHUTE")
    b.connect("S2_U_W", "S2_U_DROP", "-x", "lintel")
    b.connect("S2_U_DROP", "S2_DROP_LAND", "+z", "drop")
    b.add_chute("S2_U_W", "S2_U_CHUTE", "S2_LAND", "+z")

    # PIT_S2 (1-Box Pit, -z) -> S2_SW_COURT (Y=0) -> Steep One-Way Stone Launch Chute (dy=-4.5, L=8.0) -> SB_S2 (Y=-4.5) -> P_Modul_29 -> CP_2
    # Physics guarantee: Free P_Ball_Stone nudged over the lip slams SB_S2 flat (+1.000) automatically while player stays on S2_SW_COURT;
    # Ball_Wood diving down the 29.4-deg chute without FB1 is trapped at the bottom (cannot climb back up; dying resets SB_S2!).
    chute_drop = 4.5
    chute_len = 8.0
    y3 = -chute_drop  # -4.5
    s2_sw_cz = -61.34 - TILE / 2.0 - PIT_WELL_LEN - TILE / 2.0  # -75.64
    s2_br_cz = s2_sw_cz - TILE / 2.0 - chute_len - 22.50        # -109.89
    b.add_tile("S2_SW_COURT", 35.0, 0.0, s2_sw_cz, deck=0, guide_width=6.2, note="One-way stone launch terrace above P_Modul_37")
    b.connect("S2_LANE_N", "S2_SW_COURT", "-z", "box_pit", pit_id="PIT_S2", pit_capacity=1)

    b.add_tile("S2_BR_W", 20.0, y3, s2_br_cz, deck=0, note="West approach to SB_S2 (gentle ramp from S2_BALL_BACK)")
    b.add_tile("S2_BR_E", 50.0, y3, s2_br_cz, deck=0, note="East landing across SB_S2")
    b.connect("S2_BALL_BACK", "S2_BR_W", "-z", "lintel", note="Ball-only descending ramp to SB_S2")
    b.connect(
        "S2_BR_W", "S2_BR_E", "+x", "switch_bridge",
        latch_id="SB_S2", switch_side="left", switch_room="S2_SW_COURT",
        note="P_Modul_37 triggered by Free P_Ball_Stone FB1 launched down steep one-way chute",
    )

    b.add_tile("CP2_IN", 71.58, y3, s2_br_cz, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Solid stone apron sealing CP_2 entry")
    b.add_checkpoint("CP_2", 79.00, y3, s2_br_cz, "+x", sector_before=2, sector_after=3, note="Sector 2 -> Sector 3 checkpoint (arrive as Wood)")
    b.connect("S2_BR_E", "CP2_IN", "+x", "plates", sector=2, note="P_Modul_29 hanging plates into CP_2")
    b.connect("CP2_IN", "CP_2", "+x", "open", sector=2, note="Seals CP_2 entry")

    b.box_starts.append("S2_U_CHUTE")
    b.free_balls.append(FreeBallSpec(id="FB1", kind="Stone", start_room="S2_BALL_BAY"))
    b.switches.append(
        SwitchSpec(
            id="SW_S2", latch_id="SB_S2", room="S2_SW_COURT",
            player_balls=("Wood", "Stone"), needs_free_ball_kind="Stone", free_ball_room="S2_SW_COURT",
        )
    )
    b.extra_points.extend(["S2_U_W", "S2_BR_E"])
    b.extra_lives.append("S2_NW")

    # ==================================================================
    # SECTOR 3: THE TWIN-BRIDGE SPIRE (SE Quadrant, Wood -> CP_3 Stone)
    # ==================================================================
    # Tight Sokoban unlock for Paper + Dual P_Modul_25 drawbridges (Deck 0 & Deck 1) +
    # Deck 1 Stone trafo -> drop Crate B5 BEFORE irreversible Stone drop onto isolated Switch Bastion!
    b.set_sector(3)
    y3_u = y3 + DECK_H  # +7.5
    b.add_tile("S3_OUT", 86.42, y3, s2_br_cz, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Seals CP_2 exit")
    b.add_tile("S3_WOOD", 91.42, y3, s2_br_cz, size=5.0, deck=0, trafo="Wood", no_walls=True, note="Wood recovery pedestal")
    b.add_tile("S3_APRON", 96.42, y3, s2_br_cz, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Stone anchor apron before P_Modul_29")
    b.connect("CP_2", "S3_OUT", "+x", "open", sector=3)
    b.connect("S3_OUT", "S3_WOOD", "+x", "open", sector=3)
    b.connect("S3_WOOD", "S3_APRON", "+x", "open", sector=3)

    # Deck 0 Courtyard (X = 118.0, 125.5, 133.0; Z = -109.89, -102.39)
    z3 = s2_br_cz  # -109.89
    b.add_tile("S3_W", 118.0, y3, z3, deck=0, note="West landing across P_Modul_29 quarantine")
    b.add_tile("S3_C", 125.5, y3, z3, deck=0, guide_width=6.2, bevel_entrances=True, note="PIT_S3_A mouth (starts with Crate B6)")
    b.add_tile("S3_E", 133.0, y3, z3, deck=0, note="Approach to Deck 0 drawbridge DB_S3_LOW")
    b.add_tile("S3_NW", 118.0, y3, z3 + TILE, deck=0, note="North-west Sokoban lane")
    b.add_tile("S3_N", 125.5, y3, z3 + TILE, deck=0, note="North push pad for PIT_S3_A (runway=12.50)")
    b.add_tile("S3_NE", 133.0, y3, z3 + TILE, deck=0, note="North-east corner")

    b.connect("S3_APRON", "S3_W", "+x", "plates", note="P_Modul_29 blocks Stone death-carry from Deck 1")
    b.connect("S3_W", "S3_C", "+x", "open", blocked_by_box_at="S3_C")
    b.connect("S3_C", "S3_E", "+x", "open")
    b.connect("S3_W", "S3_NW", "+z", "open")
    b.connect("S3_NW", "S3_N", "+x", "open")
    b.connect("S3_N", "S3_NE", "+x", "open")
    b.connect("S3_N", "S3_C", "-z", "open")
    b.connect("S3_NE", "S3_E", "-z", "open")

    # PIT_S3_A (1-Box Pit, -z) -> S3_PAPER
    s3_paper_cz = z3 - TILE / 2.0 - PIT_WELL_LEN - TILE / 2.0  # -124.19
    b.add_tile("S3_PAPER", 125.5, y3, s3_paper_cz, deck=0, trafo="Paper", guide_width=6.2, note="Paper transformer behind 1-box pit")
    b.connect("S3_C", "S3_PAPER", "-z", "box_pit", pit_id="PIT_S3_A", pit_capacity=1)

    # DB_S3_LOW (P_Modul_25, +x, exact 20.0 span) -> S3_FAN (P_Modul_18)
    b.add_tile("S3_FAN", 160.5, y3, z3, deck=0, note="P_Modul_18 Paper lift to Sector 3 Deck 1")
    b.connect("S3_E", "S3_FAN", "+x", "drawbridge", latch_id="DB_S3_LOW", note="Deck 0 P_Modul_25 drawbridge")

    # Deck 1 of Sector 3 (Y = +7.5): S3_U_E -> 3x P_Modul_41 -> S3_U_C (Stone!) -> DB_S3_HIGH -> S3_U_N -> Chute B5 + Drop
    b.add_tile("S3_U_E", 160.5, y3_u, z3 + TILE, deck=1, note="Deck 1 lift landing")
    b.add_tile("S3_U_C", 133.0, y3_u, z3 + TILE, deck=1, trafo="Stone", note="Deck 1 Stone transformer")
    z3_un = (z3 + TILE) + TILE / 2.0 + 20.0 + TILE / 2.0  # -74.89
    b.add_tile("S3_U_N", 133.0, y3_u, z3_un, deck=1, note="Deck 1 north hub across upper drawbridge")
    b.add_tile("S3_U_CHUTE", 140.5, y3_u, z3_un, deck=1, guide_width=5.6, note="Crate B5 perch west of chute")
    b.add_tile("S3_U_DROP", 125.5, y3_u, z3_un, deck=1, note="Irreversible Stone drop onto isolated Switch Bastion")

    b.connect("S3_FAN", "S3_U_E", "+z", "paper_lift")
    b.connect("S3_U_E", "S3_U_C", "-x", "paper_slabs", slab_count=3)
    b.connect("S3_U_C", "S3_U_N", "+z", "drawbridge", latch_id="DB_S3_HIGH", note="Deck 1 elevated P_Modul_25 drawbridge")
    b.connect("S3_U_N", "S3_U_CHUTE", "+x", "open", blocked_by_box_at="S3_U_CHUTE")
    b.connect("S3_U_N", "S3_U_DROP", "-x", "lintel")
    b.add_chute("S3_U_N", "S3_U_CHUTE", "S3_ISLAND_LAND", "+x")

    # Isolated Deck 0 Switch Bastion (Y = -4.5, reachable ONLY by dropping from Deck 1 as Stone!)
    z3_isl_n = z3_un + TILE  # -67.39
    b.add_tile("S3_ISLAND_W", 125.5, y3, z3_isl_n, deck=0, note="Landing tile on isolated Switch Bastion")
    b.add_tile("S3_ISLAND_C", 133.0, y3, z3_isl_n, deck=0)
    b.add_tile("S3_ISLAND_E", 140.5, y3, z3_isl_n, deck=0)
    b.add_tile("S3_ISLAND_NE", 148.0, y3, z3_isl_n, deck=0)
    b.add_tile("S3_ISLAND_S", 140.5, y3, z3_un, deck=0, note="West push pad for PIT_S3_B (runway=12.50)")
    b.add_tile("S3_ISLAND_LAND", 148.0, y3, z3_un, deck=0, guide_width=6.2, bevel_entrances=True, note="Crate B5 chute landing & PIT_S3_B mouth")

    b.connect("S3_U_DROP", "S3_ISLAND_W", "+z", "drop")
    b.connect("S3_ISLAND_W", "S3_ISLAND_C", "+x", "open")
    b.connect("S3_ISLAND_C", "S3_ISLAND_E", "+x", "open")
    b.connect("S3_ISLAND_E", "S3_ISLAND_NE", "+x", "open")
    b.connect("S3_ISLAND_E", "S3_ISLAND_S", "-z", "open")
    b.connect("S3_ISLAND_S", "S3_ISLAND_LAND", "+x", "open")
    b.connect("S3_ISLAND_LAND", "S3_ISLAND_NE", "+z", "open")

    # PIT_S3_B (1-Box Pit, +x) -> S3_SW_COURT -> SB_S3_EXIT (P_Modul_37) -> CP_3 (heading +z)
    s3_sw_cx = 148.0 + TILE / 2.0 + PIT_WELL_LEN + TILE / 2.0  # 162.30
    s3_br_cz = z3_un + TILE / 2.0 + 0.25 + 22.50  # -48.39
    b.add_tile("S3_SW_COURT", s3_sw_cx, y3, z3_un, deck=0, guide_width=6.2, note="Stone switch pad for SB_S3_EXIT")
    b.connect("S3_ISLAND_LAND", "S3_SW_COURT", "+x", "box_pit", pit_id="PIT_S3_B", pit_capacity=1)

    b.add_tile("S3_BR_W", 148.0, y3, s3_br_cz, deck=0, note="West approach to SB_S3_EXIT")
    b.add_tile("S3_BR_E", 176.6, y3, s3_br_cz, deck=0, note="East landing across SB_S3_EXIT")
    b.connect("S3_ISLAND_NE", "S3_BR_W", "+z", "lintel")
    b.connect(
        "S3_BR_W", "S3_BR_E", "+x", "switch_bridge",
        latch_id="SB_S3_EXIT", switch_side="right", switch_room="S3_SW_COURT",
        note="P_Modul_37 Stone-only Sector 3 exit bridge",
    )

    b.add_tile("CP3_IN", 176.6, y3, s3_br_cz + TILE / 2.0 + 2.5, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Solid stone apron sealing CP_3 entry")
    cp3_cz = s3_br_cz + TILE / 2.0 + 5.0 + 4.92  # -34.72
    b.add_checkpoint("CP_3", 176.6, y3, cp3_cz, "+z", sector_before=3, sector_after=4, note="Sector 3 -> Sector 4 checkpoint (arrive as Stone)")
    b.connect("S3_BR_E", "CP3_IN", "+z", "open", sector=3)
    b.connect("CP3_IN", "CP_3", "+z", "open", sector=3)

    b.box_starts.extend(["S3_C", "S3_U_CHUTE"])
    b.switches.append(
        SwitchSpec(id="SW_S3_EXIT", latch_id="SB_S3_EXIT", room="S3_SW_COURT", player_balls=("Stone",))
    )
    b.extra_points.extend(["S3_PAPER", "S3_U_C", "S3_SW_COURT"])
    b.extra_lives.append("S3_ISLAND_W")

    # ==================================================================
    # SECTOR 4: THE MASTER PARADOX (NE Quadrant, Stone -> GOAL Paper)
    # ==================================================================
    # Enter as Stone -> trip SB_S4_ENTRY immediately -> finale P_Modul_37 switch
    # sits behind Stone-blocking P_Modul_29 plates with NO Stone trafo across!
    # Ascend as Paper -> swap to Wood -> clear Crate B8 -> drop Free P_Ball_Stone FB2
    # down a chute behind the plates -> cross plates as Wood -> launch FB2 down steep one-way chute onto SB_FINALE ->
    # finish as Paper across 4x P_Modul_41 into PE_Balloon_01!
    b.set_sector(4)
    y4 = y3              # -4.5
    y4_u = y4 + DECK_H   # +7.5
    y4_fin = y4 - chute_drop  # -9.0
    z4_out = cp3_cz + 4.92 + 2.5  # -27.30
    z4_stone = z4_out + 5.0       # -22.30
    z4_entry = z4_stone + 2.5 + TILE / 2.0  # -16.05
    b.add_tile("S4_OUT", 176.6, y4, z4_out, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Seals CP_3 exit")
    b.add_tile("S4_STONE", 176.6, y4, z4_stone, size=5.0, deck=0, trafo="Stone", no_walls=True, note="Stone recovery pedestal (zero softlock)")
    b.add_tile("S4_ENTRY", 176.6, y4, z4_entry, deck=0, note="Sector 4 entry vestibule")
    b.connect("CP_3", "S4_OUT", "+z", "open", sector=4)
    b.connect("S4_OUT", "S4_STONE", "+z", "open", sector=4)
    b.connect("S4_STONE", "S4_ENTRY", "+z", "open", sector=4)

    # Immediate Stone-only entry switch bridge SB_S4_ENTRY (+z, exact 20.0 span)
    z4_hall = z4_entry + TILE / 2.0 + 20.0 + TILE / 2.0  # +11.45
    z4_esw = (z4_entry + z4_hall) / 2.0  # -2.30
    x4_esw = 176.6 - 22.50 - 0.25 - TILE / 2.0  # 150.10
    b.add_tile("S4_ENTRY_W", x4_esw, y4, z4_entry, deck=0, note="West turn to Sector 4 entry switch")
    b.add_tile("S4_ENTRY_SW", x4_esw, y4, z4_esw, deck=0, note="Immediate Stone-only entry switch pad")
    b.add_tile("S4_HALL_SE", 176.6, y4, z4_hall, deck=0, note="Grand Vault arrival tile")
    b.connect("S4_ENTRY", "S4_ENTRY_W", "-x", "open")
    b.connect("S4_ENTRY_W", "S4_ENTRY_SW", "+z", "open")
    b.connect(
        "S4_ENTRY", "S4_HALL_SE", "+z", "switch_bridge",
        latch_id="SB_S4_ENTRY", switch_side="left", switch_room="S4_ENTRY_SW",
        note="Immediate Stone-only entry switch bridge",
    )

    # Grand Vault Deck 0 Hall (X = 161.6, 169.1, 176.6; Z = 11.45, 18.95, 26.45)
    b.add_tile("S4_HALL_E", 176.6, y4, z4_hall + TILE, deck=0, note="East hall leading north to P_Modul_29 hanging plates")
    b.add_tile("S4_HALL_S", 169.1, y4, z4_hall, deck=0)
    b.add_tile("S4_HALL_SW", 161.6, y4, z4_hall, deck=0)
    b.add_tile("S4_HALL_C", 169.1, y4, z4_hall + TILE, deck=0, note="East push pad for PIT_S4 (solid +x wall caps runway at 12.50!)")
    b.add_tile("S4_HALL_W", 161.6, y4, z4_hall + TILE, deck=0, guide_width=6.2, bevel_entrances=True, note="PIT_S4 mouth (starts with Crate B7)")
    b.add_tile("S4_PAPER", 161.6, y4, z4_hall + 2 * TILE, deck=0, trafo="Paper", note="Paper transformer behind Crate B7")

    b.connect("S4_HALL_SE", "S4_HALL_E", "+z", "lintel")
    b.connect("S4_HALL_SE", "S4_HALL_S", "-x", "open")
    b.connect("S4_HALL_S", "S4_HALL_SW", "-x", "open")
    b.connect("S4_HALL_S", "S4_HALL_C", "+z", "open")
    b.connect("S4_HALL_SW", "S4_HALL_W", "+z", "open", blocked_by_box_at="S4_HALL_W")
    b.connect("S4_HALL_C", "S4_HALL_W", "-x", "open", blocked_by_box_at="S4_HALL_W")
    b.connect("S4_HALL_W", "S4_PAPER", "+z", "lintel")

    # PIT_S4 (1-Box Pit, -x) -> S4_DB_NEAR -> DB_S4 (P_Modul_25) -> S4_FAN (P_Modul_18)
    x4_db_near = 161.6 - TILE / 2.0 - PIT_WELL_LEN - TILE / 2.0  # 147.30
    x4_fan = x4_db_near - TILE / 2.0 - 20.0 - TILE / 2.0         # 119.80
    b.add_tile("S4_DB_NEAR", x4_db_near, y4, z4_hall + TILE, deck=0, guide_width=6.2, note="West landing across PIT_S4")
    b.add_tile("S4_FAN", x4_fan, y4, z4_hall + TILE, deck=0, note="P_Modul_18 Paper lift to Sector 4 Deck 1")
    b.connect("S4_HALL_W", "S4_DB_NEAR", "-x", "box_pit", pit_id="PIT_S4", pit_capacity=1)
    b.connect("S4_DB_NEAR", "S4_FAN", "-x", "drawbridge", latch_id="DB_S4", note="P_Modul_25 drawbridge before S4_FAN")

    # Deck 1 of Sector 4 (Y = +7.5): Paper Lift -> 3x P_Modul_41 -> Wood -> clear B8 -> Drop FB2 down chute!
    z4_u1 = z4_hall + 2 * TILE  # 26.45
    z4_u2 = z4_u1 + TILE        # 33.95
    z4_u3 = z4_u2 + TILE        # 41.45
    b.add_tile("S4_U_W", x4_fan, y4_u, z4_u1, deck=1, note="Sector 4 Deck 1 lift landing")
    b.add_tile("S4_U_C", x4_db_near, y4_u, z4_u1, deck=1, trafo="Wood", note="Deck 1 Wood transformer")
    b.add_tile("S4_U_E", x4_db_near + TILE, y4_u, z4_u1, deck=1)
    b.add_tile("S4_U_NE", x4_db_near + TILE, y4_u, z4_u2, deck=1, note="East push pad to clear Crate B8 west")
    b.add_tile("S4_U_N", x4_db_near, y4_u, z4_u2, deck=1, guide_width=5.5, note="Chute throat initially sealed by Crate B8")
    b.add_tile("S4_U_POCKET", x4_db_near - TILE, y4_u, z4_u2, deck=1, note="Side pocket for Crate B8")
    b.add_tile("S4_U_CHUTE", x4_db_near, y4_u, z4_u3, deck=1, guide_width=5.4, note="Free P_Ball_Stone FB2 perch south of ball chute")
    b.add_tile("S4_U_DROP", 169.1, y4_u, z4_u1, deck=1, note="One-way drop back to Deck 0 S4_HALL_C")

    b.connect("S4_FAN", "S4_U_W", "+z", "paper_lift")
    b.connect("S4_U_W", "S4_U_C", "+x", "paper_slabs", slab_count=3)
    b.connect("S4_U_C", "S4_U_E", "+x", "open")
    b.connect("S4_U_E", "S4_U_NE", "+z", "open")
    b.connect("S4_U_NE", "S4_U_N", "-x", "open", blocked_by_box_at="S4_U_N")
    b.connect("S4_U_C", "S4_U_N", "+z", "open", blocked_by_box_at="S4_U_N")
    b.connect("S4_U_N", "S4_U_POCKET", "-x", "open")
    b.connect("S4_U_N", "S4_U_CHUTE", "+z", "lintel", note="4.45 lintel stops Crate B8 from entering FB2 ball chute")
    b.connect("S4_U_E", "S4_U_DROP", "+x", "lintel")
    b.connect("S4_U_DROP", "S4_HALL_C", "-z", "drop")
    b.add_ball_chute("S4_U_N", "S4_U_CHUTE", "S4_SW_LAND", "+z")

    # Far Side of P_Modul_29 Hanging Plates (Z = 48.95, Y = -4.5): Wood crosses plates & launches FB2 down steep chute onto SB_FINALE (Y = -9.0)!
    z4_sw = z4_u3 + TILE  # 48.95
    b.add_tile("S4_PLATES_S", 176.6, y4, z4_sw - TILE / 2.0 - 15.33 - 2.5, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="South stone apron before P_Modul_29")
    b.add_tile("S4_PLATES_N", 176.6, y4, z4_sw, deck=0, note="North landing across P_Modul_29 (Wood/Paper only!)")
    b.add_tile("S4_SW_BACK", x4_db_near + TILE, y4, z4_sw, deck=0, note="East push pad behind dropped Free Stone Ball FB2")
    b.add_tile("S4_SW_LAND", x4_db_near, y4, z4_sw, deck=0, guide_width=5.4, note="FB2 chute landing & one-way steep launch terrace onto SB_FINALE")

    b.connect("S4_HALL_E", "S4_PLATES_S", "+z", "open")
    b.connect("S4_PLATES_S", "S4_PLATES_N", "+z", "plates", note="P_Modul_29 blocks Stone from reaching SB_FINALE switch!")
    b.connect("S4_PLATES_N", "S4_SW_BACK", "-x", "open")
    b.connect("S4_SW_BACK", "S4_SW_LAND", "-x", "open")

    # Finale Switch Bridge SB_FINALE (+z, Y = -9.0) -> Grand Sky Lift (P_Modul_18 -> Y = +3.0) -> 4x P_Modul_41 Paper Slabs (-x) -> GOAL -> PE_Balloon_01!
    x4_fin = x4_db_near - TILE / 2.0 - chute_len - 22.50  # 113.05
    z4_fin_s = z4_sw - 10.0 - TILE / 2.0  # 35.20
    z4_fin_n = z4_sw + 10.0 + TILE / 2.0  # 62.70
    z4_sky = z4_fin_n + TILE              # 70.20
    y4_sky = y4_fin + DECK_H              # +3.0
    b.add_tile("S4_FIN_CORR", x4_db_near, y4, z4_fin_s, deck=0, note="Deck 0 corridor beneath Deck 1 to finale ramp")
    b.add_tile("S4_FIN_S", x4_fin, y4_fin, z4_fin_s, deck=0, note="South approach to SB_FINALE (gentle descending ramp)")
    b.add_tile("S4_FIN_N", x4_fin, y4_fin, z4_fin_n, deck=0, note="Finale P_Modul_18 Paper sky-lift tower across SB_FINALE")
    b.add_tile("S4_SKY_LAND", x4_fin, y4_sky, z4_sky, deck=1, note="Elevated sky terrace above SB_FINALE before final Paper slabs")
    b.connect("S4_DB_NEAR", "S4_FIN_CORR", "+z", "lintel")
    b.connect("S4_FIN_CORR", "S4_FIN_S", "-x", "open")
    b.connect(
        "S4_FIN_S", "S4_FIN_N", "+z", "switch_bridge",
        latch_id="SB_FINALE", switch_side="right", switch_room="S4_SW_LAND",
        note="P_Modul_37 finale bridge triggered by dropped Free Stone Ball FB2 launched down steep one-way chute",
    )
    b.connect("S4_FIN_N", "S4_SKY_LAND", "+z", "paper_lift", note="Finale P_Modul_18 Paper-only sky lift (+12 -> Y=+3.0)")

    x4_goal = x4_fin - TILE / 2.0 - 25.0 - 2.5  # 81.80
    b.add_tile("GOAL", x4_goal, y4_sky, z4_sky, size=5.0, deck=1, top_mat="Floor_Top_Flat", no_walls=True, note="Elevated stone sky-apron leading into PE_Balloon_01")
    b.connect("S4_SKY_LAND", "GOAL", "-x", "paper_slabs", slab_count=4, note="Finale 4x P_Modul_41 Paper-only sky bridge")
    b.set_goal("GOAL", "-x")

    b.box_starts.extend(["S4_HALL_W", "S4_U_N"])
    b.free_balls.append(FreeBallSpec(id="FB2", kind="Stone", start_room="S4_U_CHUTE"))
    b.switches.extend([
        SwitchSpec(id="SW_S4_ENTRY", latch_id="SB_S4_ENTRY", room="S4_ENTRY_SW", player_balls=("Stone",)),
        SwitchSpec(
            id="SW_FINALE", latch_id="SB_FINALE", room="S4_SW_LAND",
            player_balls=("Wood", "Stone"), needs_free_ball_kind="Stone", free_ball_room="S4_SW_LAND",
        ),
    ])
    b.extra_points.extend(["S4_ENTRY_SW", "S4_U_C", "S4_SW_BACK", "S4_SKY_LAND"])
    b.extra_lives.append("S4_PAPER")

    return b


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit and optionally build 4-sector Locksmith Vault.")
    parser.add_argument("--build", type=Path, help="Output directory to compile playable Level_01.NMO")
    parser.add_argument("--elements", type=Path, help="Extracted stock Ballance elements directory")
    parser.add_argument(
        "--nmo",
        type=Path,
        default=Path(os.environ["NMO_BIN"]) if "NMO_BIN" in os.environ else None,
        help="Path to nmo CLI binary (or set NMO_BIN)",
    )
    parser.add_argument(
        "--libnmo",
        type=Path,
        default=Path(os.environ["LIBNMO_ROOT"]) if "LIBNMO_ROOT" in os.environ else None,
        help="Path to libnmo repository root (or set LIBNMO_ROOT)",
    )
    parser.add_argument(
        "--backend",
        choices=("legacy", "unified"),
        default="unified",
        help="Room compiler backend to run (default: unified)",
    )
    args = parser.parse_args()

    board = build_locksmith_vault_board()
    runway_warnings = board.check_runways()
    print(f"=== AUDIT: {board.name} (4 Sectors, {len(board.tiles)} tiles) ===")
    print(f"Runway physics lint  : {'PASS (0 jump risks)' if not runway_warnings else runway_warnings}")

    total_steps = 0
    total_key_steps = 0
    total_states = 0
    ball_names = ("Wood", "Stone", "Paper")
    any_fail = bool(runway_warnings)

    for sec, spec in board.to_sector_specs(SECTOR_ENTRY_BALLS):
        rep = audit_puzzle(spec)
        exit_ball = ball_names[rep.clean.goal_state[1]] if rep.clean.goal_state else None
        total_steps += rep.clean.min_steps or 0
        total_key_steps += rep.clean.key_steps or 0
        total_states += rep.clean.states_explored
        print(f"\n--- Sector {sec}: {spec.name} (entry={spec.start_ball} -> exit={exit_ball}) ---")
        print(
            f"  Clean solvable       : {rep.clean.solvable} "
            f"(min_steps={rep.clean.min_steps}, key_steps={rep.clean.key_steps}, states={rep.clean.states_explored})"
        )
        print(f"  Death-carry(1) steps : {rep.death_carry_1.min_steps} (exploit={rep.death_carry_exploit})")
        print(
            f"  Deadlock ratio       : {rep.unreachable_from_goal_ratio:.1%} "
            f"(max_delayed_deadlock_depth={rep.max_delayed_deadlock_depth})"
        )
        print(f"  Mandatory milestones : {rep.mandatory_milestones}")
        print(f"  Redundant elements   : {rep.redundant_elements}")
        print("  Ablations:")
        for k, v in rep.ablations.items():
            print(f"    {k:38s} -> min_steps={v}")
        print("  Optimal Key Witness:")
        for i, step in enumerate(rep.clean.key_witness, 1):
            print(f"    {i:2d}. {step}")
        if not rep.clean.solvable or rep.death_carry_exploit:
            any_fail = True
        if sec + 1 in SECTOR_ENTRY_BALLS and exit_ball != SECTOR_ENTRY_BALLS[sec + 1]:
            print(f"  [WARN] Sector {sec} exit ball {exit_ball} != Sector {sec + 1} expected entry {SECTOR_ENTRY_BALLS[sec + 1]}")

    print(f"\n=== TOTAL ACROSS 4 SECTORS: min_steps={total_steps}, key_steps={total_key_steps}, states={total_states} ===")
    if any_fail:
        raise SystemExit(1)

    if args.build:
        if not (args.elements and args.nmo and args.libnmo):
            parser.error("--build requires --elements, --nmo (or NMO_BIN), and --libnmo (or LIBNMO_ROOT)")
        res = board.compile_level(
            args.build,
            args.elements,
            args.nmo,
            args.libnmo,
            backend=args.backend,
        )
        print(
            f"\n[BUILT] {res['nmo']} ({res['size_bytes'] / 1024:.1f} KB, "
            f"{res['sectors']} sectors, {res['checkpoints']} checkpoints, "
            f"{len(res['tiles'])} tiles, {res['solids_checked']} solids checked)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
