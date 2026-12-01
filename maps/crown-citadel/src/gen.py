#!/usr/bin/env python3
"""Crown Citadel (formerly Rail Haven v2): nine sectors round one hub of four decks.

Writes route.json next to this file.  Sectors are added one at a time while
the level is laid out; SECTORS lists the ones in this build.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pt(at, up=None):
    e = {"kind": "P_Extra_Point", "at": at}
    if up is not None:
        e["up"] = up
    return e


def life(at):
    return {"kind": "P_Extra_Life", "at": at}


def box(at, pile=None):
    e = {"kind": "P_Box", "at": at}
    if pile:
        e["pile"] = pile
    return e


def dome(at):
    return {"kind": "P_Dome", "at": at}


def octagon_deck(radius, cut, entry_edge, exit_edge, hole=None, ports=None, supports=None,
                 path=None):
    """A chamfered square deck, entered at the middle of its back edge."""
    r, c = radius, cut
    # outline from the entry edge (back, forward = 0) clockwise seen from above
    outline = [[0, -(r - c)], [0, r - c], [c, r], [2 * r - c, r], [2 * r, r - c],
               [2 * r, -(r - c)], [2 * r - c, -r], [c, -r]]
    # edges: 0 back(entry side, left->right), 1 back-right chamfer, 2 right,
    # 3 front-right chamfer, 4 front, 5 front-left chamfer, 6 left, 7 back-left chamfer
    poly = {"outline": outline, "entry": {"edge": entry_edge}, "exit": {"edge": exit_edge}}
    if hole:
        poly["holes"] = [hole]
    if ports:
        poly["ports"] = ports
    if supports is not None:
        poly["supports"] = supports
    if path:
        poly["path"] = path
    return poly


# --- sector 1: Cargo Lock -------------------------------------------------
# Leaves the hub's top deck east.  A wide road with six boxes set by turns,
# a node whose stone ball the ball sends down to a switch, two pusher plazas
# taken as stone, and back to wood.
S1 = [
    {"id": "s1-entry", "road": 10},
    {"id": "top-deck", "floor_polygon": octagon_deck(12, 4, 0, 4, supports=[[12, 0]],
                                                     path=[[5, 9], [19, 9]]),
     "elements": [dome([12, 0]), pt([12, 9])]},
    {"id": "s1-out", "road": 10},
    {"id": "s1-boxes", "road": 40, "width": "wide", "drop": 4,
     "elements": [box([6, -2.5]), box([12, 2.5]), box([18, -2.5]), box([24, 2.5]),
                  box([30, -2.5]), box([36, 2.5]), pt([39, 0])]},
    {"road": 10},
    {"trafo": "stone"},
    {"road": 10},
    {"id": "s1-yard", "area": [25, 25], "name": "YARD", "exit": "left",
     "branches": [{"side": "straight", "to": "LOCK", "push": True,
                   "route": [{"rail": 20, "drop": 6.5}]}]},
    {"road": 10},
    {"turn": "right"},
    {"road": 50, "drop": 8, "elements": [pt([25, 0])]},
    {"turn": "right"},
    {"road": 12.5},
    {"id": "s1-lock", "module": "P_Modul_37", "side": "right", "name": "LOCK"},
    {"road": 35, "elements": [pt([24, 0])]},
    {"id": "s1-pushers-1", "module": "P_Modul_01"},
    {"road": 10},
    {"turn": "right"},
    {"road": 55},
    {"rail": 15},
    {"fall": 8},
    {"id": "s1-diamond", "node": "diamond", "elements": [pt([12, 0])]},
    {"road": 35, "elements": [pt([20, 0])]},
    {"trafo": "wood"},
    {"road": 10, "elements": [pt([5, 0])]},
]


# --- sector 2: Undercroft -------------------------------------------------
# Four lanes back and forth under the cargo yard, stepping north to the hub:
# one sack, then three over the road; then two beams, the first with a sack
# under its crest, the second dipping.  An extra point in every lane.  Off the last beam, the ball
# drops into a braking bay, a life on a spur off it.
S2 = [
    {"road": 45},
    {"id": "s2-lane-1", "module": "P_Modul_26", "count": 1},
    {"road": 40, "drop": 6, "elements": [pt([5, 0])]},
    {"rail": 5},
    {"rail_turn": "right", "hairpin": True, "drop": 4},
    {"rail": 5},
    {"road": 5},
    {"id": "s2-lane-2", "module": "P_Modul_26", "count": 3},
    {"road": 10, "drop": 4, "elements": [pt([5, 0])]},
    {"rail": 5},
    {"rail_turn": "left", "hairpin": True, "drop": 2},
    {"rail": 15},
    {"id": "s2-lane-3", "beam": 120, "hump": 12.9, "sack": True, "point": True},
    {"beam_turn": "right"},
    {"id": "s2-lane-4", "beam": 120, "hump": -12.9},
    {"rail": 10, "drop": 4},
    {"fall": 12},
    {"id": "s2-bay", "area": [20, 20], "exit": "straight", "elements": [pt([16, -2.5])],
     "branches": [{"side": "left", "visit": True,
                   "route": [{"road": 10, "elements": [life([5, 0])]}]}]},
    {"road": 10},
]


# --- sector 3: Spindle ------------------------------------------------------
# Paper.  A wind staircase up the hub's east side: a rail's fan, hung plates,
# two fans in areas, each landing turning a quarter round the hub, then in
# to the hub's middle deck.
S3 = [
    {"road": 15},
    {"trafo": "paper"},
    {"road": 10},
    {"rail": 10},
    {"id": "s3-fan-1", "fan": 14},
    {"area": [15, 15], "exit": "left"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s3-plates", "module": "P_Modul_29"},
    {"road": 10, "drop": 1},
    {"id": "s3-fan-2", "area": [15, 15], "rise": 13.5,
     "elements": [{"kind": "P_Modul_18", "at": [7.5, 0]}]},
    {"area": [15, 15], "exit": "left", "elements": [pt([7.5, -3])]},
    {"road": 10},
    {"id": "s3-in", "connector": {"endpoint": {"placement": "route/id/mid-deck", "slope": 0},
                                  "to": {"kind": "floor"}, "min_radius": 8}},
    {"id": "mid-deck", "floor_polygon": octagon_deck(15, 5, 0, 4,
                                                    hole=[[13, -2], [17, -2], [17, 2], [13, 2]],
                                                    supports=[[5, 9], [5, -9], [25, 9], [25, -9]],
                                                    path=[[8, 6], [22, 6]]),
     "elements": [pt([22, 6])]},
    {"road": 10},
]


# --- sector 4: Pressure Exchange --------------------------------------------
# West off the middle deck: six slabs only paper crosses, wood for the flaps,
# paper again, and a fan lifts it to the crown.
S4 = [
    {"road": 10},
    {"id": "s4-slabs", "module": "P_Modul_41", "count": 6, "elements": [pt([22.5, 0])]},
    {"road": 10},
    {"trafo": "wood"},
    {"road": 10},
    {"turn": "right"},
    {"road": 10},
    {"id": "s4-flaps", "module": "P_Modul_19"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"trafo": "paper"},
    {"road": 10},
    {"turn": "right"},
    {"road": 10},
    {"rail": 10},
    {"id": "s4-fan", "fan": 14},
    {"area": [15, 15], "elements": [pt([7.5, 0])]},
    {"road": 10},
]


# --- sector 5: Crown --------------------------------------------------------
# Stone, three quarters round the hub just under its top deck: drawbridges
# on the west and east sides, the seesaw on the south, the finish deck in
# sight far below.
S5 = [
    {"road": 10},
    {"turn": "right"},
    {"road": 10},
    {"trafo": "stone"},
    {"road": 10},
    {"id": "s5-bridge-w", "module": "P_Modul_25"},
    {"road": 30, "elements": [pt([15, 0])]},
    {"road": 40},
    {"turn": "left"},
    {"road": 25},
    {"id": "s5-seesaw", "module": "P_Modul_30"},
    {"road": 30, "elements": [life([15, 0])]},
    {"road": 25},
    {"turn": "left"},
    {"road": 50},
    {"road": 15, "elements": [pt([10, 0])]},
    {"id": "s5-bridge-e", "module": "P_Modul_25"},
    {"road": 10},
]


# --- sector 6: Counterweight Return -----------------------------------------
# Stone, north off the crown: the stone-box maze of three, then the yard's
# lesson again, mirrored -- a node's stone ball sent down to a switch -- and
# back to wood for two rotating arms.
S6 = [
    {"road": 10},
    {"id": "s6-maze", "module": "P_Modul_34", "maze": True},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s6-node", "area": [25, 25], "exit": "right",
     "elements": [{"kind": "P_Ball_Stone", "at": [6, -7]}],
     "branches": [{"side": "straight", "to": "WEIR", "push": True,
                   "route": [{"rail": 20, "drop": 6.5}]}]},
    {"road": 10},
    {"turn": "left"},
    {"road": 50, "drop": 8, "elements": [pt([25, 0])]},
    {"turn": "left"},
    {"road": 12.5},
    {"id": "s6-weir", "module": "P_Modul_37", "side": "left", "name": "WEIR"},
    {"road": 10},
    {"trafo": "wood"},
    {"road": 10},
    {"id": "s6-arm", "module": "P_Modul_17"},
    {"road": 20, "drop": 3, "elements": [pt([10, 0])]},
    {"id": "s6-plank", "plank": True},
    {"road": 22.5},
]


# --- sector 7: Box Yard -----------------------------------------------------
# Wood, west along the north edge: the level's own ground, a yard of box
# towers one, three, six and nine high, the rewards between them; then two
# swings over gaps.
S7 = [
    {"road": 10},
    {"turn": "left"},
    {"road": 10},
    {"id": "s7-yard", "floor_polygon": {
        "outline": [[0, -20], [0, 20], [30, 20], [30, -20]],
        "entry": {"edge": 0}, "exit": {"edge": 2},
        "path": [[6, 10], [24, 10]],
        "supports": [[6, -12], [6, 12], [24, -12], [24, 12]]},
     "elements": [dome([15, 0]),
                  box([5, -16], pile=1), box([11, 16], pile=3), box([19, -16], pile=6),
                  box([25, 16], pile=9),
                  pt([10, 10]), pt([19, 10]), life([23, 12])]},
    {"road": 10},
    {"id": "s7-swing", "module": "P_Modul_08"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s7-bridge", "module": "P_Modul_25"},
    {"road": 10},
]

# --- sector 8: Troughs ------------------------------------------------------
# Wood, the lowest ground: down into a trough, over its rim into the next,
# off a log into a bay, and the jump.
S8 = [
    {"road": 10},
    {"rail": 15, "drop": 2},
    {"fall": 6},
    {"id": "s8-log-1", "log": 100},
    {"id": "s8-log-2", "log": 100, "turn": "left", "drop": 10},
    {"fall": 6},
    {"id": "s8-trough", "trough": 150},
    {"log": 50},
    {"fall": 10},
    {"area": [20, 20], "elements": [pt([17, 0])]},
    {"road": 10},
    {"id": "s8-jump", "jump": True},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s8-twist", "twist": True},
    {"road": 10},
]

# --- sector 9: Haven Approach -----------------------------------------------
# Wood, back east under everything: the lift, the pushers, and in under the
# hub to its bottom deck, the balloon south of it.
S9 = [
    {"road": 10},
    {"turn": "left"},
    {"road": 40},
    {"turn": "left"},
    {"road": 10},
    {"id": "s9-lift", "module": "P_Modul_03"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s9-pushers", "module": "P_Modul_01"},
    {"road": 20, "drop": 6, "elements": [pt([14, 0])]},
    {"id": "s9-in", "connector": {"endpoint": {"placement": "route/id/base-deck", "slope": 0},
                                  "to": {"kind": "floor"}, "min_radius": 12}},
    {"id": "base-deck", "floor_polygon": octagon_deck(12, 4, 0, 4,
                                                     hole=[[10, -2], [14, -2], [14, 2], [10, 2]],
                                                     supports=[[12, 8]],
                                                     path=[[6, -6], [18, -6]]),
     "elements": [pt([12, -6])]},
    {"road": 10},
]


def route(sectors):
    return {
        "schema_version": 1,
        "name": "Crown Citadel",
        "start": {"x": -39.39, "z": 0, "heading": "+x"},
        "placements": {
            "route/id/mid-deck": {"position": [20, -26.4, 0], "heading": [-1, 0]},
            "route/id/base-deck": {"position": [0, -70, -17], "heading": [0, 1]},
        },
        "sectors": sectors,
    }


def main() -> int:
    upto = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    # The game takes eight sectors at most: the spindle and the pressure
    # exchange are one, the middle deck halfway along it.
    sectors = [S1, S2, S3 + [{"road": 20}] + S4, S5, S6, S7, S8, S9][:upto]
    if upto < 8:  # a tail taking the balloon out of the way while laying out
        sectors.append([{"road": 10}, {"trafo": "wood"}, {"road": 10},
                        {"rail": 150, "drop": 40}, {"road": 10}])
    (HERE / "route.json").write_text(json.dumps(route(sectors), indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
