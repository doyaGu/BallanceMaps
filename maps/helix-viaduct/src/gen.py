#!/usr/bin/env python3
"""Helix Viaduct (formerly Rail Haven v3): eight sectors round one hub of four decks,
the track between the mechanisms laid in rails of many kinds.

v2's mechanisms and hub stay; the roads that joined them are rails now, each
sector with a rail style of its own: keeled S-bends, dips under the track
above, hairpins and beams, banked arcs, humped straights, a figure eight,
a helix, waves and eased turns.  Rewards stand on short floor pads between
the rails (the game puts none on a rail).

Writes route.json next to this file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# decorative ribs under the rails, as the originals' rails show none: three
# kinds, so a sector's rails look its own
RIBS = {"spacing": 16, "depth": 2.5}
KEEL = {"spacing": 12, "depth": 4, "keel": True}
SPARSE = {"spacing": 24, "depth": 3}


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


def pad(length=10, reward=None, **kw):
    """A short narrow road between rails, a reward on it."""
    piece = {"road": length, **kw}
    if reward is not None:
        piece["elements"] = [reward([length / 2, 0])]
    return piece


def rail_path(segments, ribs=RIBS, bank=None, gauge=None, pid=None):
    path = {"segments": segments, "ribs": ribs}
    if bank is not None:
        path["bank"] = bank
    if gauge is not None:
        path["gauge"] = gauge
    piece = {"rail_path": path}
    if pid:
        piece["id"] = pid
    return piece


def arc(radius, angle, rise=0.0, bank=0.0, ribs=RIBS, pid=None):
    """A circular bend, banked into the turn (the outer tube raised)."""
    lean = -bank if angle > 0 else bank
    stations = [[0, 0], [0.5, lean], [1, 0]] if bank else None
    return rail_path([{"arc": {"radius": radius, "angle": angle, "rise": rise}}], ribs, stations,
                     pid=pid)


def ess(length=40.0, aside=8.0, crest=3.0, bank=3.0, ribs=KEEL, pid=None):
    """An S-bend that steps aside and back, rising over a crest, banked."""
    half = length / 2
    return rail_path(
        [{"bezier": [[half * 0.35, 0, 0], [half * 0.65, aside, crest], [half, aside, crest]]},
         {"bezier": [[half * 1.35, aside, crest], [half * 1.65, 0, 0], [length, 0, 0]]}],
        ribs, [[0, 0], [0.25, bank], [0.5, 0], [0.75, -bank], [1, 0]], pid=pid)


def wave(length, amplitude, cycles=1, crest=0.0, rise=0.0, bank=0.0, ribs=RIBS, pid=None):
    stations = None
    if bank:
        n = 4 * cycles
        stations = [[0, 0]] + [[(k + 0.5) / n, bank if k % 2 == 0 else -bank]
                                for k in range(n)] + [[1, 0]]
    return rail_path([{"wave": {"length": length, "amplitude": amplitude, "cycles": cycles,
                                "crest": crest, "rise": rise}}], ribs, stations, pid=pid)


def octagon_deck(radius, cut, entry_edge, exit_edge, hole=None, supports=None, path=None):
    """A chamfered square deck, entered at the middle of its back edge."""
    r, c = radius, cut
    outline = [[0, -(r - c)], [0, r - c], [c, r], [2 * r - c, r], [2 * r, r - c],
               [2 * r, -(r - c)], [2 * r - c, -r], [c, -r]]
    poly = {"outline": outline, "entry": {"edge": entry_edge}, "exit": {"edge": exit_edge}}
    if hole:
        poly["holes"] = [hole]
    if supports is not None:
        poly["supports"] = supports
    if path:
        poly["path"] = path
    return poly


# --- sector 1: Cargo Lock -------------------------------------------------
# Off the hub's top deck east on a keeled S-bend, the box road, a stone
# ball sent down to a switch by rails round the yard, the pushers, a rail
# dropping into a diamond, and a banked wave back to wood.
S1 = [
    {"id": "s1-entry", "road": 10},
    {"id": "top-deck", "floor_polygon": octagon_deck(12, 4, 0, 4, supports=[[12, 0]],
                                                     path=[[5, 9], [19, 9]]),
     "elements": [dome([12, 0]), pt([12, 9])]},
    pad(10),
    ess(48, 8, 3, 4, KEEL, pid="s1-ess"),
    pad(10, pt),
    wave(80, 9, 1, 4, 0, 7, KEEL, pid="s1-swell"),
    pad(10),
    {"id": "s1-boxes", "road": 30, "width": "wide", "drop": 4,
     "elements": [box([6, -2.5]), box([13, 2.5]), box([20, -2.5]), box([27, 2.5])]},
    {"road": 10},
    {"trafo": "stone"},
    {"road": 10},
    {"id": "s1-yard", "area": [25, 25], "name": "YARD", "exit": "left",
     "branches": [{"side": "straight", "to": "LOCK", "push": True,
                   "route": [{"rail": 20, "drop": 6.5}]}]},
    {"road": 10},
    {"rail": 5},
    {"rail_turn": "right", "drop": 1},
    {"rail": 35, "drop": 6, "hump": 3},
    {"rail_turn": "right", "drop": 1},
    {"rail": 5},
    {"road": 12.5},
    {"id": "s1-lock", "module": "P_Modul_37", "side": "right", "name": "LOCK"},
    {"road": 35, "elements": [pt([24, 0])]},
    {"id": "s1-pushers", "module": "P_Modul_01"},
    {"road": 10},
    {"rail": 5},
    {"rail_turn": "right"},
    {"rail": 45, "hump": -4},
    {"fall": 8},
    {"id": "s1-diamond", "node": "diamond", "elements": [pt([12, 0])]},
    {"road": 10},
    wave(60, 6, 1, 2, -2, 6, RIBS, pid="s1-wave"),
    pad(10, pt),
    {"rail": 10},
    {"rail_turn": "left", "drop": 1},
    {"rail": 10},
    {"rail_turn": "right", "drop": 1},
    {"rail": 10},
    {"rail_turn": "right", "drop": 1},
    {"rail": 10},
    {"rail_turn": "left", "drop": 1},
    {"rail": 10},
    pad(10, pt),
    wave(80, 7, 1, 3, 0, 6, SPARSE, pid="s1-return"),
    pad(10),
    {"trafo": "wood"},
    {"road": 10},
]


# --- sector 2: Undercroft -------------------------------------------------
# Under the cargo yard: a rail dipping under the track above, then four
# lanes stepping north to the hub, joined by hairpins: one sack, three
# sacks, a beam with a sack under its crest, a beam dipping.
S2 = [
    {"road": 10},
    wave(100, 4, 2, 2, 0, 6, RIBS, pid="s2-wave"),
    pad(10),
    {"id": "s2-lane-1", "module": "P_Modul_26", "count": 1},
    pad(10, pt),
    {"rail": 45, "drop": 6},
    {"rail_turn": "right", "hairpin": True, "drop": 4},
    {"rail": 5},
    {"road": 5},
    {"id": "s2-lane-2", "module": "P_Modul_26", "count": 3},
    {"road": 10, "drop": 4, "elements": [pt([5, 0])]},
    wave(150, 6, 2, 3, 0, 7, KEEL, pid="s2-lane-2-wave"),
    pad(10, pt),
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


# --- sector 3: Spindle and Pressure ----------------------------------------
# Paper.  The wind staircase up the hub's east side into its middle deck;
# then west: the slabs, wood for the flaps between banked arcs, paper again,
# and a fan lifting it to the crown.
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
    {"road": 30},
    {"id": "s4-slabs", "module": "P_Modul_41", "count": 6, "elements": [pt([22.5, 0])]},
    {"road": 10},
    {"trafo": "wood"},
    {"road": 10},
    wave(60, 4, 1, 2, 0, 5, SPARSE, pid="s4-wave"),
    arc(20, 90, 0, 6, SPARSE, pid="s4-arc-1"),
    {"road": 10},
    {"id": "s4-flaps", "module": "P_Modul_19"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"trafo": "paper"},
    {"road": 10},
    arc(20, 90, 0, 6, SPARSE, pid="s4-arc-2"),
    {"rail": 10},
    {"id": "s4-fan", "fan": 14},
    {"area": [15, 15], "elements": [pt([7.5, 0])]},
    {"road": 10},
]


# --- sector 4: Crown --------------------------------------------------------
# Stone, three quarters round the hub just under its top deck: its corners
# banked rail arcs, its long sides humped rails, the drawbridges and the
# seesaw on pads between them.
S4 = [
    {"road": 10},
    {"rail": 50, "hump": 3},
    {"road": 10},
    {"id": "s5-in", "connector": {"endpoint": {"placement": "route/id/crown-entry", "slope": 0},
                                  "to": {"kind": "floor"}, "min_radius": 10}},
    {"id": "crown-entry", "road": 10},
    arc(12.5, 90, 0, 8, RIBS, pid="s5-corner-nw"),
    {"road": 10},
    {"trafo": "stone"},
    {"road": 10},
    {"id": "s5-bridge-w", "module": "P_Modul_25"},
    pad(10, pt),
    {"rail": 45, "hump": 4},
    {"road": 10},
    arc(12.5, -90, 0, 8, RIBS, pid="s5-corner-sw"),
    {"road": 10},
    {"id": "s5-seesaw", "module": "P_Modul_30"},
    pad(10, life),
    {"rail": 30, "hump": -3},
    {"road": 10},
    arc(12.5, -90, 0, 8, RIBS, pid="s5-corner-se"),
    {"road": 10},
    {"rail": 40, "hump": 3},
    pad(10, pt),
    {"id": "s5-bridge-e", "module": "P_Modul_25"},
    {"road": 10},
]


# --- sector 5: Counterweight Return -----------------------------------------
# Stone, north off the crown: the stone-box maze, a node's stone ball sent
# down to a switch round rails, back to wood for the rotating arm and the
# arched plank, and a figure eight crossing over itself.
S5 = [
    {"road": 10},
    {"id": "s6-maze", "module": "P_Modul_34", "maze": True},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s6-node", "area": [25, 25], "exit": "right",
     "elements": [{"kind": "P_Ball_Stone", "at": [6, -7]}],
     "branches": [{"side": "straight", "to": "WEIR", "push": True,
                   "route": [{"rail": 20, "drop": 6.5}]}]},
    {"road": 10},
    {"rail": 5},
    {"rail_turn": "left", "drop": 1},
    {"rail": 35, "drop": 6, "hump": 3},
    {"rail_turn": "left", "drop": 1},
    {"rail": 5},
    {"road": 12.5},
    {"id": "s6-weir", "module": "P_Modul_37", "side": "left", "name": "WEIR"},
    {"road": 10},
    {"trafo": "wood"},
    {"road": 10},
    {"id": "s6-arm", "module": "P_Modul_17"},
    {"road": 20, "drop": 3, "elements": [pt([10, 0])]},
    {"id": "s6-plank", "plank": True},
    {"road": 10},
    rail_path([{"line": [20, 0, 0]},
               {"weave": {"length": 100, "width": 50, "lift": 12, "rise": -12}},
               {"line": [45, 0, -12]}],
              RIBS, gauge=[[0, 3.8], [0.3, 4.0], [0.5, 3.6], [0.7, 4.0], [1, 3.8]],
              pid="s6-weave"),
    pad(10, pt),
    {"rail": 15},
    {"fall": 8, "split": True},
    {"area": [20, 20], "elements": [pt([15, 0])]},
    {"road": 10},
]


# --- sector 6: Box Yard -----------------------------------------------------
# Wood, west along the north edge: a banked arc in, the yard of box towers
# round a dome, the swing and the drawbridge, and a keeled helix down.
S6 = [
    {"road": 10},
    arc(15, -90, 0, 6, SPARSE, pid="s7-arc"),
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
    rail_path([{"arc": {"radius": 18, "angle": 360, "rise": -16}}], KEEL, pid="s7-helix"),
    pad(10, pt),
    {"rail": 25},
    {"id": "s7-cradle", "cradle": True},
    {"road": 10},
    {"turn": "left"},
    {"road": 10},
]


# --- sector 7: Troughs ------------------------------------------------------
# Wood, the lowest ground: down onto crossing logs, into a trough, off a log
# into a bay, the jump, a wave and the twist.
S7 = [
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
    wave(60, 5, 1, 2, 0, 5, SPARSE, pid="s8-wave"),
    {"road": 10},
    {"id": "s8-twist", "twist": True},
    {"road": 10},
    rail_path([{"eased_turn": {"length": 70, "angle": 50, "rise": -2}},
               {"eased_turn": {"length": 70, "angle": -50, "rise": -2}}], RIBS,
              [[0, 0], [0.25, -7], [0.5, 0], [0.75, 7], [1, 0]], pid="s8-sweep"),
    pad(10, pt),
]


# --- sector 8: Haven Approach -----------------------------------------------
# Wood, back under everything: eased rails round to the lift, the pushers,
# and a rail sweeping in under the hub to its bottom deck, the balloon north.
S8 = [
    {"road": 10},
    arc(15, -90, 0, 6, RIBS, pid="s9-arc-1"),
    {"rail": 25},
    arc(15, -90, 0, 6, RIBS, pid="s9-arc-2"),
    {"road": 10},
    {"id": "s9-lift", "module": "P_Modul_03"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"id": "s9-pushers", "module": "P_Modul_01"},
    {"road": 10, "elements": [pt([5, 0])]},
    {"rail": 10},
    {"id": "s9-to-helix", "connector": {"endpoint": {"placement": "route/id/hub-helix", "slope": -0.063662},
                                        "to": {"kind": "rail"}, "min_radius": 12}},
    rail_path([{"arc": {"radius": 30, "angle": 360, "rise": -12}}], KEEL,
              [[0, 0], [0.25, -6], [0.75, -6], [1, 0]], pid="hub-helix"),
    {"rail": 10},
    {"id": "s9-in", "connector": {"endpoint": {"placement": "route/id/base-deck", "slope": 0},
                                  "to": {"kind": "floor"}, "min_radius": 12}},
    {"id": "base-deck", "floor_polygon": octagon_deck(12, 4, 0, 4, supports=[[12, 0]],
                                                     path=[[6, -7], [18, -7]]),
     "elements": [dome([12, 0]), pt([12, -7])]},
    {"road": 10},
]

SECTORS = [S1, S2, S3, S4, S5, S6, S7, S8]


def route(sectors):
    return {
        "schema_version": 1,
        "name": "Helix Viaduct",
        "start": {"x": -39.39, "z": 0, "heading": "+x"},
        "placements": {
            "route/id/mid-deck": {"position": [20, -32.4, 0], "heading": [-1, 0]},
            "route/id/crown-entry": {"position": [-47.16, -18.6, 111.65], "heading": [1, 0]},
            "route/id/hub-helix": {"position": [-30, -113, 0], "heading": [0, 1]},
            "route/id/base-deck": {"position": [-30, -125, 25], "heading": [0, 1]},
        },
        "sectors": sectors,
    }


def main() -> int:
    upto = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    sectors = SECTORS[:upto]
    placements = route(sectors)
    if upto < 8:  # a tail taking the balloon out of the way while laying out
        sectors.append([{"road": 10}, {"trafo": "wood"}, {"road": 10},
                        {"rail": 150, "drop": 40}, {"road": 10}])
        placements["placements"].pop("route/id/base-deck")
        placements["placements"].pop("route/id/hub-helix")
        if upto < 4:
            placements["placements"].pop("route/id/crown-entry")
        if upto < 3:
            placements["placements"].pop("route/id/mid-deck")
    (HERE / "route.json").write_text(json.dumps(placements, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
