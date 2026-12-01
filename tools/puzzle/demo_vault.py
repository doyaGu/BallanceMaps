"""Grid-grounded 2-sector (1-checkpoint), 2-deck pure-vanilla Ballance logic puzzle: 'Locksmith Vault'.

Single Source of Truth (`GridBoard`):
  1. Auto-derives exact `PuzzleSpec` (collinear Sokoban pushes, pit entries, doorway blockers,
     material gates, switches, chutes, and death-carry rules) and runs `audit_puzzle()`.
  2. Compiles directly to a standalone Virtools 2.1 (v8) `.nmo` (0 embedded scripts).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from .kit import DECK_H, PIT_WELL_LEN, TILE, GridBoard
from .solver import SwitchSpec, audit_puzzle


def build_locksmith_vault_board() -> GridBoard:
    """Build exact 3D coordinates for Locksmith Vault (zero overlaps, zero cheese exploits)."""
    b = GridBoard("Locksmith Vault", start_ball="Wood")

    # ------------------------------------------------------------------
    # 1. Authentic Start Pad -> Wood Trafo Pedestal -> Flat Apron -> P_Modul_29 -> B1 Throat
    # ------------------------------------------------------------------
    # Authentic Floor_Start (+x opening at sx + 7.39 = -49.08) -> 5.0 classic flat stone bridge ->
    # standalone 5x5 Floor_Trafo_Wood pedestal START_WOOD (-41.58, x in [-44.08, -39.08]) ->
    # 5x5 classic flat stone anchor apron START_APRON (-36.58, x in [-39.08, -34.08]) ->
    # P_Modul_29 Hanging Plates (exact 15.33 gap: -34.08 to -18.75) -> H_W (-15.0)!
    b.add_tile("START", -56.47, 0.0, 0.0, size=14.78, deck=0, native_pad="Floor_Start", note="Authentic Ballance start pad")
    b.add_tile("START_WOOD", -41.58, 0.0, 0.0, size=5.0, deck=0, trafo="Wood", no_walls=True, note="Wood reset pedestal before hanging plates")
    b.add_tile("START_APRON", -36.58, 0.0, 0.0, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Stone anchor apron before P_Modul_29")
    b.set_start("START", "+x")
    b.connect("START", "START_WOOD", "+x", "open", note="Classic 5-wide start runway")
    b.connect("START_WOOD", "START_APRON", "+x", "open", note="Flush stone apron anchoring P_Modul_29")

    # ------------------------------------------------------------------
    # 2. Central Sokoban Hall & Anti-Runup 2x2 Pit Court (Deck 0, Y = 0.0, TILE = 7.5)
    # ------------------------------------------------------------------
    # Key anti-jump law: H_C (0, 0) has a SOLID +z wall (z = +3.25), mathematically capping
    # collinear runway into PIT_SOUTH at 12.50 units (IVP-proven unjumpable for 6.1 stacked well!).
    b.add_tile("H_W", -15.0, 0.0, 0.0, deck=0, note="West landing from Hanging Plates")
    b.add_tile("H_THROAT", -7.5, 0.0, 0.0, deck=0, guide_width=5.5, note="1-tile throat initially sealed by Box B1")
    b.add_tile("H_C", 0.0, 0.0, 0.0, deck=0, note="North pit push pad (solid +z wall caps runway at 12.50)")
    b.add_tile("H_E", 7.5, 0.0, 0.0, deck=0, note="Central crossroads below Box B2 chute landing")
    b.add_tile("H_EE", 15.0, 0.0, 0.0, deck=0, note="East hub (leads to P_Modul_37 switch bridge SB_GOAL)")
    b.add_tile(
        "H_S", 0.0, 0.0, -7.5, deck=0, guide_width=6.2, bevel_entrances=True,
        note="South well mouth (flush -x wall auto-squares boxes pushed from H_SE!)",
    )
    b.add_tile("H_SE", 7.5, 0.0, -7.5, deck=0, note="South-east corner staging tile for pushing boxes west into H_S")
    b.add_tile("H_SEE", 15.0, 0.0, -7.5, deck=0, note="East push pad behind H_SE & corridor to Switch Court")
    b.add_tile("H_N", 7.5, 0.0, 7.5, deck=0, note="Box B2 vertical chute landing pad")
    b.add_tile("H_NE", 15.0, 0.0, 7.5, deck=0, note="Northeast hub linking Hall, Paper Alcove, and Drawbridge DB_FAN")
    b.add_tile("H_NN", 7.5, 0.0, 15.0, deck=0, note="North lane behind H_N for pushing Box B2 south")
    b.add_tile("H_DROP_LAND", 0.0, 0.0, 15.0, deck=0, note="Landing pad for Deck 1 one-way drop")

    # Quarantine airlock: START_APRON -> H_W via P_Modul_29 Hanging Plates (Wood/Paper only; Stone falls!)
    b.connect("START_APRON", "H_W", "+x", "plates", note="P_Modul_29 blocks Stone death-carry")
    # Throat sealed by Box B1 (5.5 clear width vs 5.0 box -> Paper death-carry cannot squeeze past!)
    b.connect("H_W", "H_THROAT", "+x", "open", blocked_by_box_at="H_THROAT")
    b.connect("H_THROAT", "H_C", "+x", "open")
    # Sokoban Hall & 2x2 Anti-Runup Pit Court (NOTE: H_C +z is deliberately CLOSED!)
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

    # ------------------------------------------------------------------
    # 3. South Wing: Anti-Cheese 2-Box Stacked Well -> Stone Transformer (Deck 0)
    # ------------------------------------------------------------------
    # H_S -z edge = -11.25. Stacked 2-box well gap = PIT_WELL_LEN (6.8, depth 10.08) -> STONE_ROOM +z edge = -18.05 -> cz = -21.8!
    stone_cz = -7.5 - TILE / 2.0 - PIT_WELL_LEN - TILE / 2.0  # -21.8
    b.add_tile(
        "STONE_ROOM", 0.0, 0.0, stone_cz, deck=0, trafo="Stone", guide_width=6.2,
        note="Stone transformer across 2-box stacked well (flush 6.2 width -> zero overlap)",
    )
    b.connect("H_S", "STONE_ROOM", "-z", "box_pit", pit_id="PIT_SOUTH", pit_capacity=2)

    # ------------------------------------------------------------------
    # 4. Paper Wing + Truthful P_Modul_25 Drawbridge (DB_FAN) -> Fan Lift -> Deck 1
    # ------------------------------------------------------------------
    # Ball-only 4.45 lintels prevent smuggling boxes into the Paper/Fan wing!
    # DB_FAN (P_Modul_25) tips for Wood/Stone ONLY (blocks Paper!) -> player must tip DB_FAN
    # while still Wood BEFORE visiting PAPER_ALCOVE to become Paper and ride FAN_WELL!
    b.add_tile("PAPER_ALCOVE", 22.5, 0.0, 7.5, deck=0, trafo="Paper", note="Paper transformer (side alcove)")
    b.add_tile("P_CORR", 15.0, 0.0, 15.0, deck=0, note="Approach corridor before Drawbridge DB_FAN")
    # P_CORR +x edge = 18.75. P_Modul_25 Drawbridge span = 20.0 -> FAN_WELL -x edge = 38.75 -> cx = 42.5!
    b.add_tile("FAN_WELL", 42.5, 0.0, 15.0, deck=0, note="P_Modul_18 vertical Paper wind lift")
    b.connect("H_NE", "PAPER_ALCOVE", "+x", "lintel", note="4.45 lintel blocks boxes")
    b.connect("H_NE", "P_CORR", "+z", "lintel", note="4.45 lintel blocks boxes")
    b.connect("P_CORR", "FAN_WELL", "+x", "drawbridge", latch_id="DB_FAN", note="P_Modul_25 Wood/Stone drawbridge (blocks Paper)")

    # Deck 1 (Y = +12.0)
    b.add_tile("U_EAST", 42.5, DECK_H, 22.5, deck=1, note="Deck 1 landing from Paper Fan Lift")
    # U_EAST -x edge = 38.75, U_NORTH +x edge = 11.25 -> gap = 27.5 (4 x P_Modul_41 Paper Slabs = 25.0 + 1.25 pads!)
    b.add_tile("U_NORTH", 7.5, DECK_H, 22.5, deck=1, trafo="Wood", note="Deck 1 Wood transformer")
    b.add_tile("U_CHUTE", 7.5, DECK_H, 15.0, deck=1, guide_width=5.6, note="Box B2 perch right north of chute onto H_N")
    b.add_tile("U_DROP", 0.0, DECK_H, 22.5, deck=1, note="One-way drop back to Deck 0 H_DROP_LAND")

    b.connect("FAN_WELL", "U_EAST", "+z", "paper_lift", note="P_Modul_18 Paper-only lift (+12)")
    b.connect("U_EAST", "U_NORTH", "-x", "paper_slabs", slab_count=4, note="4x P_Modul_41 Paper-only bridge")
    b.connect("U_NORTH", "U_CHUTE", "-z", "open", blocked_by_box_at="U_CHUTE")
    b.connect("U_NORTH", "U_DROP", "-x", "lintel")
    b.connect("U_DROP", "H_DROP_LAND", "-z", "drop", note="One-way 12-unit vertical drop")
    # Vertical Box Chute: Wood at U_NORTH pushes Box B2 (-z) off U_CHUTE straight down onto H_N!
    b.add_chute("U_NORTH", "U_CHUTE", "H_N", "-z")

    # ------------------------------------------------------------------
    # 5. South-East Stone-Only P_Modul_37 Switch Court & East Goal Wing
    # ------------------------------------------------------------------
    # H_EE (+15, 0) +x edge = 18.75. P_Modul_37 span = 20.0 -> GOAL_APPROACH -x edge = 38.75 -> cx = 42.5!
    # P_Modul_37 switch pad (switch_side="right" of +x -> -z) sits at x = 28.75, z = -13.77 (outer edge z = -22.50).
    # SWITCH_COURT at (+28.75, 0, -26.5) (+z edge = -22.75) joins seamlessly onto Floor_Modul_37!
    b.add_tile("SW_CORR1", 15.0, 0.0, -15.0, deck=0, note="Ball-only corridor to Switch Court")
    b.add_tile("SW_CORR2", 15.0, 0.0, -26.5, deck=0, note="South turn toward Switch Court")
    b.add_tile("SWITCH_COURT", 28.75, 0.0, -26.5, deck=0, note="P_Modul_37 Stone-only counterweight target pad")
    b.connect("H_SEE", "SW_CORR1", "-z", "lintel", note="4.45 lintel keeps boxes out of switch corridor")
    b.connect("SW_CORR1", "SW_CORR2", "-z", "open")
    b.connect("SW_CORR2", "SWITCH_COURT", "+x", "open")

    b.add_tile("GOAL_APPROACH", 42.5, 0.0, 0.0, deck=0, note="Landing across SB_GOAL before final Paper slabs")
    b.connect(
        "H_EE",
        "GOAL_APPROACH",
        "+x",
        "switch_bridge",
        latch_id="SB_GOAL",
        switch_side="right",
        switch_room="SWITCH_COURT",
        note="P_Modul_37 Stone-only counterweight switch bridge",
    )

    # Final Paper-only fragile slabs (3 slabs, exact 19.0 gap: -3.75 to -22.75) ->
    # solid 5x5 stone landing apron CP_IN (z in [-27.75, -22.75], seals Floor_Checkpoint +z opening!) ->
    # Authentic Floor_Checkpoint CP_1 (z in [-37.59, -27.75], cz = -32.67; activates ESC pause!) ->
    # solid 5x5 stone finish apron GOAL (z in [-42.59, -37.59], seals Floor_Checkpoint -z opening & meets PE_Balloon_01!)
    b.add_tile("CP_IN", 42.5, 0.0, -25.25, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Solid stone landing apron sealing checkpoint entry")
    b.add_tile("CP_1", 42.5, 0.0, -32.67, size=9.84, deck=0, native_pad="Floor_Checkpoint", note="Authentic Ballance checkpoint pad (sealed both ends)")
    b.add_tile("GOAL", 42.5, 0.0, -40.09, size=5.0, deck=0, top_mat="Floor_Top_Flat", no_walls=True, note="Solid stone finish apron leading into PE_Balloon_01")
    b.connect("GOAL_APPROACH", "CP_IN", "-z", "paper_slabs", slab_count=3, note="Final 3x P_Modul_41 Paper-only bridge")
    b.connect("CP_IN", "CP_1", "-z", "open", note="Seals Floor_Checkpoint entry")
    b.connect("CP_1", "GOAL", "-z", "open", note="Seals Floor_Checkpoint exit")
    b.set_goal("GOAL", "-z")

    # ------------------------------------------------------------------
    # 6. Boxes, Stone-Only Switch Spec, and Rewards
    # ------------------------------------------------------------------
    b.box_starts = ["H_THROAT", "U_CHUTE"]
    b.free_balls = []  # No free P_Ball_Stone -> player MUST become Ball_Stone to tip P_Modul_37!
    b.switches = [
        SwitchSpec(
            id="SW_GOAL",
            latch_id="SB_GOAL",
            room="SWITCH_COURT",
            player_balls=("Stone",),
            note="Roll onto P_Modul_37 counterweight pad as Ball_Stone to drop SB_GOAL",
        )
    ]
    b.extra_points = ["STONE_ROOM", "U_NORTH", "SWITCH_COURT", "GOAL_APPROACH"]
    b.extra_lives = ["PAPER_ALCOVE"]
    return b


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit and optionally build Locksmith Vault prototype.")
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
    args = parser.parse_args()

    board = build_locksmith_vault_board()
    runway_warnings = board.check_runways()
    spec = board.to_puzzle_spec()
    rep = audit_puzzle(spec)

    print(f"=== AUDIT: {rep.puzzle_name} ===")
    print(f"Runway physics lint  : {'PASS (0 jump risks)' if not runway_warnings else runway_warnings}")
    print(
        f"Clean solvable       : {rep.clean.solvable} "
        f"(min_steps={rep.clean.min_steps}, key_steps={rep.clean.key_steps}, states={rep.clean.states_explored})"
    )
    print(f"Death-carry(1) steps : {rep.death_carry_1.min_steps} (exploit={rep.death_carry_exploit})")
    print(
        f"Deadlock ratio       : {rep.unreachable_from_goal_ratio:.1%} "
        f"(max_delayed_deadlock_depth={rep.max_delayed_deadlock_depth})"
    )
    print(f"Mandatory milestones : {rep.mandatory_milestones}")
    print(f"Redundant elements   : {rep.redundant_elements}")
    print(f"Warnings             : {rep.warnings}")
    print("\n--- Ablations ---")
    for k, v in rep.ablations.items():
        print(f"  {k:36s} -> min_steps={v}")
    print("\n--- Optimal Zero-Death Witness ---")
    for i, step in enumerate(rep.clean.witness, 1):
        print(f"  {i:2d}. {step}")

    if args.build:
        if not (args.elements and args.nmo and args.libnmo):
            parser.error("--build requires --elements, --nmo (or NMO_BIN), and --libnmo (or LIBNMO_ROOT)")
        res = board.compile_level(args.build, args.elements, args.nmo, args.libnmo)
        print(f"\n[BUILT] {res['nmo']} ({res['size_bytes'] / 1024:.1f} KB, {len(res['tiles'])} tiles)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
