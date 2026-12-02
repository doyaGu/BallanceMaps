#!/usr/bin/env python3
"""Skyrail Cross (天轨十字枢纽): 8-sector custom Ballance level generator.

Architectural centerpiece centered on (0, Y, 0) — Stacked Cross-Shaped Interchange Terminal:
  - 1F (Y =   0): North-South island station (floor_polygon with dual skylight voids,
                  physical glass screen doors, and an animated self-moving light-rail train
                  gliding along the West parallel siding + parked train on the East siding)
  - 2F (Y = +24): Cross-shaped transfer concourse (floor_polygon with 12x12 central skylight
                  atrium overlooking 1F platform/trains and looking up to the 3F express deck)
  - 3F (Y = +52): East-West elevated express viaduct cutting straight across the terminal roof
                  under 7 parabolic steel arch canopies, flanked by a second animated self-moving
                  express train on the parallel North viaduct, flowing into a 10-bay steel truss
                  bridge and precision split-rail plunge!

Writes route.json (and trains.json for animated shuttle scripts) next to this file.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import props_kit  # noqa: E402

RIBS = {"spacing": 16, "depth": 2.5}
KEEL = {"spacing": 12, "depth": 4.0, "keel": True}
SPARSE = {"spacing": 24, "depth": 3.0}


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


def pad(length=10, reward=None, pid=None, **kw):
    piece = {"road": length, **kw}
    if pid:
        piece["id"] = pid
    if reward is not None:
        piece["elements"] = [reward([length / 2, 0])]
    return piece


def rail_path(segments, ribs=RIBS, bank=None, gauge=None, elements=None, stops=None, pid=None):
    path = {"segments": segments, "ribs": ribs}
    if bank is not None:
        path["bank"] = bank
    if gauge is not None:
        path["gauge"] = gauge
    if stops is not None:
        path["stops"] = stops
    piece = {"rail_path": path}
    if elements:
        piece["elements"] = elements
    if pid:
        piece["id"] = pid
    return piece


def floor_path(
    segments,
    width=5,
    bank=None,
    section="v",
    end_section=None,
    depth=5,
    elements=None,
    stops=None,
    pid=None,
):
    path = {"segments": segments, "width": width, "section": section, "depth": depth}
    if bank is not None:
        path["bank"] = bank
    if end_section is not None:
        path["end_section"] = end_section
    if stops is not None:
        path["stops"] = stops
    piece = {"floor_path": path}
    if elements:
        piece["elements"] = elements
    if pid:
        piece["id"] = pid
    return piece


def beam_path(segments, bank=None, elements=None, pid=None):
    path = {"segments": segments}
    if bank is not None:
        path["bank"] = bank
    piece = {"beam_path": path}
    if elements:
        piece["elements"] = elements
    if pid:
        piece["id"] = pid
    return piece


def arc_rail(
    radius,
    angle,
    rise=0.0,
    bank=0.0,
    gauge=None,
    ribs=RIBS,
    reward_fracs=None,
    pid=None,
):
    lean = -bank if angle > 0 else bank
    stations = [[0, 0], [0.15, lean], [0.85, lean], [1, 0]] if bank else None
    elements = None
    if reward_fracs:
        arc_len = math.hypot(math.radians(abs(angle)) * radius, rise)
        elements = [
            {"resource": "ExtraPoint", "at": [round(f * arc_len, 2), 0]} for f in reward_fracs
        ]
    return rail_path(
        [{"arc": {"radius": radius, "angle": angle, "rise": rise}}],
        ribs=ribs,
        bank=stations,
        gauge=gauge,
        elements=elements,
        pid=pid,
    )


def wave_rail(
    length,
    amplitude,
    cycles=1,
    crest=0.0,
    rise=0.0,
    bank=0.0,
    gauge=None,
    ribs=RIBS,
    reward_fracs=None,
    pid=None,
):
    stations = None
    if bank:
        n = 4 * cycles
        stations = (
            [[0, 0]]
            + [[(k + 0.5) / n, bank if k % 2 == 0 else -bank] for k in range(n)]
            + [[1, 0]]
        )
    elements = None
    if reward_fracs:
        elements = [
            {"resource": "ExtraPoint", "at": [round(f * length, 2), 0]} for f in reward_fracs
        ]
    return rail_path(
        [
            {
                "wave": {
                    "length": length,
                    "amplitude": amplitude,
                    "cycles": cycles,
                    "crest": crest,
                    "rise": rise,
                }
            }
        ],
        ribs=ribs,
        bank=stations,
        gauge=gauge,
        elements=elements,
        pid=pid,
    )


# =============================================================================
# SECTOR 1: 1F Island Station & Outbound Viaduct (Y: 0 -> -4, Wood -> Stone)
# Start at (0, 0, -53.39) heading +z -> 1F island platform centered at (0, 0, 0)
# -> variable-width narrowing viaduct -> banked Northeast express curve -> CP1
# =============================================================================
S1 = [
    {"id": "s1-entry", "road": 15},
    {
        "id": "terminal-1f",
        "floor_polygon": {
            # Local [forward, right], entry edge 0 at forward=0 -> world z=-28
            # Center (0, 0, 0) is local [28, 0]; exit edge 2 at forward=56 -> world z=+28
            "outline": [
                [0, -11],
                [0, 11],
                [56, 11],
                [56, -11],
            ],
            "entry": {"edge": 0},
            "exit": {"edge": 2},
            "holes": [
                [[10, -8.5], [24, -8.5], [24, -5.5], [10, -5.5]],
                [[32, -8.5], [46, -8.5], [46, -5.5], [32, -5.5]],
                [[10, 5.5], [24, 5.5], [24, 8.5], [10, 8.5]],
                [[32, 5.5], [46, 5.5], [46, 8.5], [32, 8.5]],
            ],
            "supports": [[6, -9], [6, 9], [28, -9], [28, 9], [50, -9], [50, 9]],
            "depth": 5,
        },
        "elements": [pt([16, 0]), pt([40, 0])],
    },
    {"id": "s1-north-neck", "road": 5},
    floor_path(
        [{"line": [40, 0, -2.0]}],
        width=[[0, 5.0], [0.2, 7.5], [0.55, 3.4], [0.85, 3.8], [1, 5.0]],
        section="v",
        depth=[[0, 5.0], [0.5, 7.5], [1, 5.0]],
        elements=[pt([20, 0])],
        pid="s1-narrow-viaduct",
    ),
    {"id": "s1-pre-curve", "road": 5},
    arc_rail(
        24,
        90,
        rise=-2.0,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.5],
        pid="s1-ne-curve",
    ),  # +z -> +x
    {"id": "s1-depot-in", "road": 10},
    {"id": "s1-to-stone", "trafo": "stone"},
    {"id": "s1-exit", "road": 10},
]

# =============================================================================
# SECTOR 2: East Freight Depot & Twin-Train Canyon (Y: -4 -> -10.5, Stone -> Wood)
# Cargo crate clearing -> Switchyard turnout (sole P_Modul_37) -> Twin-Train
# Canyon flanked by static physical railcars + signal sack -> Wood -> CP2
# =============================================================================
S2 = [
    {"id": "s2-entry", "road": 5},
    {
        "id": "s2-cargo",
        "road": 20,
        "width": "wide",
        "elements": [box([5, -2.5]), box([10, 2.5]), box([15, -2.5])],
    },
    {"id": "s2-pre-yard", "road": 5},
    {
        "id": "s2-switchyard",
        "area": [25, 25],
        "name": "DEPOT_YARD",
        "exit": "left",  # heading +z -> loops East & South to unlock turnout
        "railings": True,
        "branches": [
            {
                "id": "s2-turnout-push",
                "side": "straight",  # heading +x
                "to": "DEPOT_TURNOUT",
                "push": True,
                "route": [{"id": "s2-turnout-rail", "rail": 20, "drop": 6.5}],
            }
        ],
    },
    {"id": "s2-loop-1", "road": 10},
    {"id": "s2-loop-r1", "rail": 5},
    {"id": "s2-loop-t1", "rail_turn": "right", "drop": 1.0},  # +z -> +x
    {"id": "s2-loop-r2", "rail": 35, "drop": 6.0, "hump": 2.5},
    {"id": "s2-loop-t2", "rail_turn": "right", "drop": 1.0},  # +x -> -z
    {"id": "s2-loop-r3", "rail": 5},
    {"id": "s2-loop-2", "road": 12.5},
    {"id": "s2-turnout", "module": "P_Modul_37", "side": "right", "name": "DEPOT_TURNOUT"},
    {"id": "s2-canyon-in", "road": 10, "elements": [pt([5, 0])]},
    # Twin-Train Canyon (heading -z): 35u tight corridor flanked by two physical 3D trains
    {"id": "s2-canyon-1", "road": 35, "elements": [pt([17.5, 0])]},
    {"id": "s2-signal-sack", "module": "P_Modul_26", "count": 1},
    {"id": "s2-canyon-2", "road": 5},
    {"id": "s2-to-wood", "trafo": "wood"},
    {"id": "s2-exit", "road": 10},
]

# =============================================================================
# SECTOR 3: Overhead Crane Single-Beam Gauntlet (Y: -10.5 -> +4, Wood)
# Level 12 technical single-beam yard: humped girder -> wide U-turn (gap=16)
# -> return girder -> U-turn (gap=14) -> curved ascending beam_path -> South
# Transfer Tower Base (CP3)
# =============================================================================
S3 = [
    {"id": "s3-entry", "road": 5},
    {"id": "s3-rail-in", "rail": 10},
    {"id": "s3-beam-1", "beam": 30, "hump": 3.0, "point": True},
    {"id": "s3-bturn-1", "beam_turn": "right", "gap": 16},  # -z -> +z
    {"id": "s3-beam-2", "beam": 25, "hump": 2.5, "point": True},
    {"id": "s3-bturn-2", "beam_turn": "left", "gap": 14},  # +z -> -z
    beam_path(
        [
            {"bezier": [[12, 0, 0], [22, -10, 4.0], [34, -10, 4.0]]},
            {"bezier": [[44, -10, 4.0], [52, 0, 8.0], [64, 0, 8.0]]},
        ],
        pid="s3-beam-curve",
    ),
    {"id": "s3-rail-out", "rail": 10},
    {"id": "s3-crane-rest", "road": 10, "elements": [life([5, 0])]},
    arc_rail(
        22,
        90,
        rise=6.0,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.5],
        pid="s3-se-sweep",
    ),  # -z -> -x
    {
        "id": "s3-to-lift-base",
        "connector": {
            "endpoint": {"placement": "route/id/s3-lift-pad", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 14,
        },
    },
    {"id": "s3-lift-pad", "road": 10},
]

# =============================================================================
# SECTOR 4: Station Vertical Lift & 2F Cross Concourse (Y: +4 -> +24, Wood)
# Sole P_Modul_03 vertical elevator (+17.64u) -> smooth +2.36u banked climb
# into 2F Cross Interchange Concourse centered at (0, +24, 0) with 12x12 open
# skylight atrium overlooking 1F platform/trains -> West exit -> CP4
# =============================================================================
S4 = [
    {"id": "s4-entry", "road": 5},
    {"id": "s4-lift", "module": "P_Modul_03"},  # climbs +17.64 -> Y = +21.64
    {"id": "s4-post-lift", "road": 10, "elements": [pt([5, 0])]},
    arc_rail(
        24,
        90,
        rise=4.5,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.5],
        pid="s4-sw-curve",
    ),  # -x -> +z
    {
        "id": "s4-to-2f",
        "connector": {
            "endpoint": {"placement": "route/id/terminal-2f", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 14,
        },
    },
    {
        "id": "terminal-2f",
        "floor_polygon": {
            # Entered at (0, +24, -29) heading +z; 5u adapter -> forward=0 at z=-24.
            # Center (0, +24, 0) is local [24, 0].
            # Cross (+) outline:
            #   edge 0: South entry [0, -10] -> [0, 10]
            #   edge 4: East terrace [14, 24] -> [34, 24]
            #   edge 7: North terrace [48, 10] -> [48, -10]
            #   edge 10: West exit [34, -24] -> [14, -24] (outward normal = -right = -x!)
            "outline": [
                [0, -10],
                [0, 10],
                [14, 10],
                [14, 24],
                [34, 24],
                [34, 10],
                [48, 10],
                [48, -10],
                [34, -10],
                [34, -24],
                [14, -24],
                [14, -10],
            ],
            "entry": {"edge": 0},
            "exit": {"edge": 9},
            "holes": [
                [[18, -6], [30, -6], [30, 6], [18, 6]],
            ],
            "supports": [],
            # Route around the South-West rim of the atrium looking down at 1F!
            "path": [[15, 0], [15, -12], [24, -13]],
            "depth": 5,
        },
        "elements": [pt([15, -12]), pt([24, -13])],
    },
    {"id": "s4-west-exit", "road": 15},
]

# =============================================================================
# SECTOR 5: West Variable-Gauge Banked Interchange (Y: +24 -> +16, Wood -> Paper)
# Breathing-gauge banked rail_path (wave + eased_turn + banked arc) sweeping
# West and North to the West Ventilation Tower Base -> Paper -> CP5
# =============================================================================
S5 = [
    {"id": "s5-entry", "road": 10},
    {"id": "s5-rail-0", "rail": 5},
    wave_rail(
        length=75,
        amplitude=11,
        cycles=1,
        crest=2.5,
        rise=-4.0,
        bank=6.0,
        gauge=[[0, 3.8], [0.25, 3.1], [0.5, 4.05], [0.75, 3.2], [1, 3.8]],
        ribs=KEEL,
        reward_fracs=[0.25, 0.75],
        pid="s5-var-gauge-wave",
    ),
    {"id": "s5-mid-pad", "road": 10, "elements": [pt([5, 0])]},
    rail_path(
        [{"eased_turn": {"length": 55, "angle": 90, "rise": -4.0}}],  # -x -> +z
        ribs=KEEL,
        bank=[[0, 0], [0.25, -7.0], [0.75, -7.0], [1, 0]],
        gauge=[[0, 3.8], [0.5, 3.15], [1, 3.8]],
        elements=[{"resource": "ExtraPoint", "at": [27.5, 0]}],
        pid="s5-eased-interchange",
    ),
    {"id": "s5-north-pad", "road": 10},
    {"id": "s5-to-paper", "trafo": "paper"},
    {"id": "s5-exit", "road": 10},
]

# =============================================================================
# SECTOR 6: Ventilation Shaft & Roof Catwalk (Y: +16 -> +52, Paper -> Wood)
# Fan updraft -> Sole Ventilation Shaft Tower -> P_Modul_41 paper grating slabs
# -> High-altitude curved catwalk wrapping into West 3F Approach -> Wood -> CP6
# =============================================================================
S6 = [
    {"id": "s6-entry", "road": 10},
    {"id": "s6-rail-f1", "rail": 10},
    {"id": "s6-fan1", "fan": 14},  # +14 -> Y = +30
    {"id": "s6-fan1-land", "area": [15, 15], "exit": "right", "elements": [pt([7.5, 0])]},  # -> +x
    {"id": "s6-pre-tower", "road": 10},
    {"id": "s6-rail-tower", "rail": 15},
    {"id": "s6-tower", "tower": True},  # exits left (+z) around Y = +46.5
    {"id": "s6-post-tower", "road": 15, "elements": [pt([7.5, 0])]},
    {"id": "s6-paper-slabs", "module": "P_Modul_41", "count": 4, "elements": [pt([15, 0])]},
    {"id": "s6-post-slabs", "road": 5},
    arc_rail(
        18,
        -90,
        rise=1.5,
        bank=4.0,
        ribs=SPARSE,
        reward_fracs=[0.5],
        pid="s6-nw-turn",
    ),  # +z -> -x
    {"id": "s6-pre-fan2", "road": 5},
    {"id": "s6-rail-f2", "rail": 10},
    {"id": "s6-fan2", "fan": 12},  # smooth lift past Y = +76
    {
        "id": "s6-fan2-land",
        "area": [15, 15],
        "exit": "left",  # -x -> -z (heading South toward z=0)
    },
    {"id": "s6-roof-wood-pre", "road": 5, "elements": [life([2.5, 0])]},
    {"id": "s6-to-wood", "trafo": "wood"},
    {"id": "s6-roof-neck", "road": 5},
    {
        "id": "s6-to-3f",
        "connector": {
            "endpoint": {"placement": "route/id/s6-3f-pad", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 16,
        },
    },
    {"id": "s6-3f-pad", "road": 10},
]

# =============================================================================
# SECTOR 7: 3F Through-Station Express, Truss Bridge & Split Drop (Y: +52 -> +30, Wood)
# Blasts East straight across (0, +52, 0) directly over 2F atrium & 1F platform
# under 7 steel arch canopies alongside animated 3F Express Train -> 10-bay
# steel truss speed drop -> precision split-rail plunge (fall split:true) -> CP7
# =============================================================================
S7 = [
    {"id": "s7-entry", "road": 10},
    floor_path(
        [{"line": [80, 0, 0.0]}],  # x = -45 -> +35 directly over (0, +52, 0)
        width=[[0, 5.0], [0.25, 7.5], [0.75, 7.5], [1, 5.0]],
        section="v",
        depth=[[0, 5.0], [0.5, 6.5], [1, 5.0]],
        elements=[pt([20, 0]), pt([45, 0]), pt([65, 0])],
        pid="terminal-3f-express",
    ),
    # 10-Bay Steel Truss Bridge speed drop (x = +35 -> +115, Y = +52 -> +42)
    floor_path(
        [{"line": [80, 0, -10.0]}],
        width=[[0, 5.0], [0.2, 4.2], [0.5, 3.4], [0.8, 4.2], [1, 5.0]],
        section="v",
        depth=[[0, 5.0], [0.5, 6.0], [1, 5.0]],
        elements=[pt([25, 0]), pt([55, 0])],
        pid="s7-truss-bridge",
    ),
    {"id": "s7-pre-split", "road": 5},
    {"id": "s7-split-rail", "rail": 20, "drop": 4.0},
    {"id": "s7-split-fall", "fall": 8.0, "split": True},  # drops to Y = +30
    {
        "id": "s7-split-land",
        "area": [20, 20],
        "exit": "straight",
        "elements": [life([16, 0])],
    },
    {"id": "s7-exit", "road": 10},
]

# =============================================================================
# SECTOR 8: East Wave Viaduct & Final Single-Beam Sprint (Y: +30 -> +22, Wood)
# Sweeping wave S-curve viaduct -> narrowing concrete ramp -> final beam_path
# single-beam sprint -> East Terminus Station & Finish Balloon
# =============================================================================
S8 = [
    {"id": "s8-entry", "road": 10},
    {"id": "s8-rail-0", "rail": 5},
    wave_rail(
        length=85,
        amplitude=12,
        cycles=1,
        crest=3.0,
        rise=-6.0,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.25, 0.5, 0.75],
        pid="s8-wave-viaduct",
    ),
    {"id": "s8-mid-pad", "road": 10, "elements": [pt([5, 0])]},
    floor_path(
        [{"line": [35, 0, -2.0]}],
        width=[[0, 5.0], [0.5, 3.4], [1, 5.0]],
        section="v",
        depth=5.0,
        elements=[pt([17.5, 0])],
        pid="s8-narrow-ramp",
    ),
    {"id": "s8-pre-beam", "road": 5},
    {"id": "s8-rail-beam-in", "rail": 10},
    beam_path(
        [
            {"bezier": [[10, 0, 0], [16, 4.5, 0.0], [22, 4.5, 0.0]]},
            {"bezier": [[28, 4.5, 0.0], [34, 0, 0.0], [42, 0, 0.0]]},
        ],
        pid="s8-final-beam",
    ),
    {"id": "s8-rail-beam-out", "rail": 10},
    {"id": "s8-terminus", "road": 20, "railings": "both", "elements": [pt([10, 0])]},
]

SECTORS = [S1, S2, S3, S4, S5, S6, S7, S8]


def build_route(upto: int = 8, *, unified_scripts: bool = True) -> dict:
    sectors = SECTORS[:upto]

    placements = {
        # S3 ends at South Transfer Tower Base heading -x (ready for S4 P_Modul_03 lift)
        "route/id/s3-lift-pad": {"position": [72, 12.0, -112], "heading": [-1, 0]},
        # S4 enters 2F Cross Concourse at Y=+38 (10u above 1F camera for zero occlusion!)
        "route/id/terminal-2f": {"position": [0, 38.0, -29], "heading": [0, 1]},
        # S6 exits onto West 3F Express Approach at Y=+76 (10u above 2F camera for zero occlusion!)
        "route/id/s6-3f-pad": {"position": [-70, 76.0, 0], "heading": [1, 0]},
    }
    if upto < 6:
        placements.pop("route/id/s6-3f-pad", None)
    if upto < 4:
        placements.pop("route/id/terminal-2f", None)
    if upto < 3:
        placements.pop("route/id/s3-lift-pad", None)

    interactions = []
    if upto >= 6:
        interactions.extend(
            [
                {
                    "mechanism": "route/id/s6-fan1/mechanism/P_Modul_18/0",
                    "target": "route/id/s6-rail-f1",
                    "contacts": ["ball clearance"],
                    "phases": ["ready", "moving"],
                    "reason": "Incoming paper rail enters lower ventilation fan lift field.",
                },
                {
                    "mechanism": "route/id/s6-fan2/mechanism/P_Modul_18/0",
                    "target": "route/id/s6-rail-f2",
                    "contacts": ["ball clearance"],
                    "phases": ["ready", "moving"],
                    "reason": "Incoming paper rail enters upper roof fan lift field.",
                },
            ]
        )

    route = {
        "schema_version": 1,
        "name": "Skyrail Cross",
        "description": (
            "An 8-sector elevated light-rail interchange centered on a 3-story stacked "
            "cross-shaped terminal (1F island station, 2F cross skylight concourse, 3F "
            "through-station express viaduct), combining self-moving Virtools 2.1 shuttle "
            "trains, single-beam crane gantries, variable-gauge banked interchanges, "
            "ventilation shaft ascent, and a 10-bay steel truss split-rail plunge."
        ),
        "sector_names": [
            "1F Island Terminal",
            "East Freight Depot",
            "Overhead Crane Beams",
            "2F Cross Concourse",
            "West Gauge Interchange",
            "Ventilation Shaft & Roof",
            "3F Express & Truss Drop",
            "Wave Viaduct & Terminus",
        ],
        # Start plate + road 15 + 5u adapter -> terminal-1f spans z=-28..+28, centered at (0,0,0)!
        "start": {"x": 0, "z": -60.39, "heading": "+z"},
        "death_zones": {
            "tile": 25,
            "clearance": 18,
            "quantum": 5,
            "depth": 35,
            "margin": 80,
        },
        "scenery": {
            "finish_poles": [
                [0, 22, 3.7],
                [0, -22, 3.7],
            ],
        },
        "placements": placements,
        "sectors": sectors,
    }
    if upto == 8:
        prop_defs, props, trains = props_kit.build_props_and_trains()
        route["prop_defs"] = prop_defs
        route["props"] = props
        if unified_scripts:
            route["scripts"] = {
                "dispatcher_name": "Train_Dispatcher",
                "items": [
                    {
                        "kind": "shuttle",
                        "target": t["object_name"],
                        "script_name": t["script_name"],
                        "start": t["start"],
                        "station": t["station"],
                        "end": t["end"],
                        "cruise_speed": t["cruise_speed"],
                        "accel_dist": t["accel_dist"],
                        "station_dwell_ms": t["station_dwell_ms"],
                        "end_dwell_ms": t["end_dwell_ms"],
                        "initial_delay_ms": t.get("initial_delay_ms", 0.0),
                    }
                    for t in trains
                ],
            }
        route["gameplay"] = {
            "contracts": [
                {"id": "s1-stone", "at": "route/id/s1-to-stone", "ball": "Stone", "after": []},
                {"id": "cp-1", "event": "Checkpoint reached", "sector": 1, "after": ["s1-stone"]},
                {"id": "s2-wood", "at": "route/id/s2-to-wood", "ball": "Wood", "after": ["cp-1"]},
                {"id": "cp-2", "event": "Checkpoint reached", "sector": 2, "after": ["s2-wood"]},
                {"id": "cp-3", "event": "Checkpoint reached", "sector": 3, "after": ["cp-2"]},
                {"id": "cp-4", "event": "Checkpoint reached", "sector": 4, "after": ["cp-3"]},
                {"id": "s5-paper", "at": "route/id/s5-to-paper", "ball": "Paper", "after": ["cp-4"]},
                {"id": "cp-5", "event": "Checkpoint reached", "sector": 5, "after": ["s5-paper"]},
                {"id": "s6-tower", "at": "route/id/s6-tower", "ball": "Paper", "after": ["cp-5"]},
                {"id": "s6-wood", "at": "route/id/s6-to-wood", "ball": "Wood", "after": ["s6-tower"]},
                {"id": "cp-6", "event": "Checkpoint reached", "sector": 6, "after": ["s6-wood"]},
                {"id": "cp-7", "event": "Checkpoint reached", "sector": 7, "after": ["cp-6"]},
                {"id": "finish", "event": "Level_Finish", "sector": 8, "after": ["cp-7"]},
            ]
        }
    if interactions:
        route["mechanisms"] = {"interactions": interactions}
    return route


def main() -> int:
    args = sys.argv[1:]
    if "--legacy-scripts" in args:
        unified_scripts = False
    elif "--unified-scripts" in args:
        unified_scripts = True
    else:
        unified_scripts = True
    pos_args = [a for a in args if a not in ("--unified-scripts", "--legacy-scripts")]
    upto = int(pos_args[0]) if pos_args else 8
    data = build_route(upto, unified_scripts=unified_scripts)
    (HERE / "route.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    _, _, trains = props_kit.build_props_and_trains()
    (HERE / "trains.json").write_text(json.dumps(trains, indent=2), encoding="utf-8")
    mode_tag = "unified scripts" if unified_scripts else "legacy trains.json"
    print(f"Wrote {HERE / 'route.json'} ({upto} sectors, {mode_tag}) and {HERE / 'trains.json'} ({len(trains)} trains)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
