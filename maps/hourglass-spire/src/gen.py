#!/usr/bin/env python3
"""Hourglass Spire (双螺旋钟塔): 8-sector custom Ballance level generator.

Architectural layout centered on vertical axis (x = 0, z = 0):
  - Three concentric perforated octagonal belfry rings aligned at (0, Y, 0):
      lower-ring  at Y = 0    (R = 18, 10x10 central oculus, West Stone alcove)
      waist-ring  at Y = +48  (R = 16, 10x10 central oculus, North Paper alcove)
      crown-ring  at Y = +110 (R = 18, 10x10 central oculus, panoramic top belfry)
  - Ascending Helix Strand A (S1-S4): rises from Y = 0 to Y = +115
  - Descending Helix Strand B (S5-S8): counter-chirality outer crown helix,
    figure-eight weave, wooden timber cascade, log gorge & trough hop, tight
    undercroft pillar-weaving helix, and cantilevered South Sanctum Jetty with
    unobstructed sky for the finish balloon.

Writes route.json next to this file.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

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


def dome(at):
    return {"kind": "P_Dome", "at": at}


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


def arc_rail(radius, angle, rise=0.0, bank=0.0, ribs=RIBS, reward_fracs=None, pid=None):
    """Circular rail bend banked into the turn (outer tube raised)."""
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
        elements=elements,
        pid=pid,
    )


def wave_rail(
    length, amplitude, cycles=1, crest=0.0, rise=0.0, bank=0.0, ribs=RIBS, reward_fracs=None, pid=None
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
        elements=elements,
        pid=pid,
    )


def octagon_ring(
    radius,
    cut,
    hole_half,
    exit_edge=4,
    ports=None,
    supports=None,
    path=None,
    depth=5,
):
    """Chamfered square (octagon) deck centered at local [radius, 0] with a central oculus hole.

    Edge indices:
      0 = back (entry, forward = 0)
      2 = right (right = +radius)
      4 = front (forward = 2*radius)
      6 = left (right = -radius)
    """
    r, c, h = radius, cut, hole_half
    outline = [
        [0, -(r - c)],
        [0, r - c],
        [c, r],
        [2 * r - c, r],
        [2 * r, r - c],
        [2 * r, -(r - c)],
        [2 * r - c, -r],
        [c, -r],
    ]
    poly = {
        "outline": outline,
        "entry": {"edge": 0},
        "exit": {"edge": exit_edge},
        "depth": depth,
    }
    if hole_half > 0:
        poly["holes"] = [[[r - h, -h], [r + h, -h], [r + h, h], [r - h, h]]]
    if ports:
        poly["ports"] = ports
    if supports is not None:
        poly["supports"] = supports
    if path:
        poly["path"] = path
    return poly


# =============================================================================
# SECTOR 1: Pedestal & Counterweight (Y: 0 -> -8.7, Wood -> Stone -> Wood)
# =============================================================================
S1 = [
    {"id": "s1-entry", "road": 15},
    {
        "id": "lower-ring",
        "floor_polygon": octagon_ring(
            radius=18,
            cut=6,
            hole_half=5,
            exit_edge=2,  # exits East (+x) when entered heading +z
            ports={
                "stone_spur": {
                    "edge": 6,  # West (-x) alcove
                    "path": [[7, -11], [18, -11]],
                }
            },
            supports=[[6, -12], [6, 12], [30, -12], [30, 12]],
            path=[[7, 11], [20, 11]],
        ),
        "elements": [pt([18, 11]), pt([18, -11])],
        "branches": [
            {
                "id": "s1-stone-branch",
                "port": "stone_spur",
                "visit": True,
                "route": [
                    {"id": "s1-spur-r1", "road": 10},
                    {"id": "s1-to-stone", "trafo": "stone"},
                    {"id": "s1-spur-r2", "road": 5, "elements": [pt([2.5, 0])]},
                ],
            }
        ],
    },
    {"id": "s1-east-neck", "road": 5},
    {
        "id": "s1-boxes",
        "road": 20,
        "width": "wide",
        "elements": [box([5, -2.5]), box([10, 2.5]), box([15, -2.5])],
    },
    {"id": "s1-pre-yard", "road": 5},
    {
        "id": "s1-yard",
        "area": [25, 25],
        "name": "PEDESTAL_YARD",
        "exit": "left",  # heading +z
        "railings": True,
        "branches": [
            {
                "id": "s1-push-branch",
                "side": "straight",
                "to": "PEDESTAL_LOCK",
                "push": True,
                "route": [{"id": "s1-push-rail", "rail": 20, "drop": 6.5}],
            }
        ],
    },
    {"id": "s1-loop-1", "road": 10},
    {"id": "s1-loop-r1", "rail": 5},
    {"id": "s1-loop-t1", "rail_turn": "right", "drop": 1},
    {"id": "s1-loop-r2", "rail": 35, "drop": 6, "hump": 3},
    {"id": "s1-loop-t2", "rail_turn": "right", "drop": 1},
    {"id": "s1-loop-r3", "rail": 5},
    {"id": "s1-loop-2", "road": 12.5},
    {"id": "s1-lock", "module": "P_Modul_37", "side": "right", "name": "PEDESTAL_LOCK"},
    {"id": "s1-post-lock", "road": 10, "elements": [pt([5, 0])]},
    {"id": "s1-pushers", "module": "P_Modul_01"},
    {"id": "s1-post-pushers", "road": 10},
    arc_rail(12, 90, rise=0.0, bank=5.0, ribs=RIBS, pid="s1-se-turn"),  # turns -z -> -x
    {"id": "s1-south-neck", "road": 5},
    {"id": "s1-to-wood", "trafo": "wood"},
    {"id": "s1-exit", "road": 5},
]

# =============================================================================
# SECTOR 2: Ascending Helix A & Lift (Y: -8.7 -> +48, Wood)
# =============================================================================
HELIX_A1_RISE = 24.0
HELIX_A1_R = 76.0

S2 = [
    {"id": "s2-entry", "road": 5},
    {"id": "s2-rail-0", "rail": 5},
    {
        "id": "s2-to-helix",
        "connector": {
            "endpoint": {
                "placement": "route/id/helix-a1",
                "slope": HELIX_A1_RISE / (math.pi * HELIX_A1_R),
            },
            "to": {"kind": "rail"},
            "min_radius": 10,
        },
    },
    # Strand A: 180 deg CW around (0,0) at R=76, South -> West -> North, rising +24
    arc_rail(
        HELIX_A1_R,
        180,
        rise=HELIX_A1_RISE,
        bank=5.0,
        ribs=KEEL,
        reward_fracs=[0.25, 0.5, 0.75],
        pid="helix-a1",
    ),
    pad(10, pt, pid="s2-north-pad"),
    {"id": "s2-sacks", "module": "P_Modul_26", "count": 2},
    pad(5, pid="s2-post-sacks"),
    arc_rail(20, 90, rise=3.0, bank=5.0, ribs=RIBS, pid="s2-ne-turn"),  # +x -> -z
    {"id": "s2-east-1", "road": 5},
    {"id": "s2-plank", "plank": True},
    {"id": "s2-east-2", "road": 5, "elements": [pt([2.5, 0])]},
    {"id": "s2-bridge", "module": "P_Modul_25"},
    {"id": "s2-east-3", "road": 5},
    {"id": "s2-lift", "module": "P_Modul_03"},  # rises +17.64 to Y ~ +38.64
    pad(10, pt, pid="s2-post-lift"),
    arc_rail(18, -90, rise=2.5, bank=4.0, ribs=RIBS, pid="s2-se-loop1"),  # -z -> +x
    arc_rail(26, -90, rise=3.5, bank=5.0, ribs=RIBS, pid="s2-se-loop2"),  # +x -> +z
    {
        "id": "s2-to-waist-pad",
        "connector": {
            "endpoint": {"placement": "route/id/s2-waist-pad", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 12,
        },
    },
    {"id": "s2-waist-pad", "road": 10},
]

# =============================================================================
# SECTOR 3: Waist Belfry & Paper Wind Ascent (Y: +48 -> +93.1, Wood -> Paper)
# =============================================================================
S3 = [
    {"id": "s3-entry", "road": 10},
    {
        "id": "s3-to-waist",
        "connector": {
            "endpoint": {"placement": "route/id/waist-ring", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 10,
        },
    },
    {
        "id": "waist-ring",
        "floor_polygon": octagon_ring(
            radius=16,
            cut=5,
            hole_half=5,
            exit_edge=4,  # exits West (-x)
            ports={
                "paper_spur": {
                    "edge": 2,  # North (+z) when heading -x
                    "path": [[7, 10], [16, 10]],
                }
            },
            supports=[],
            path=[[7, -10], [25, -10]],
        ),
        "elements": [pt([16, -10])],
        "branches": [
            {
                "id": "s3-paper-branch",
                "port": "paper_spur",
                "visit": True,
                "route": [
                    {"id": "s3-spur-r1", "road": 10},
                    {"id": "s3-to-paper", "trafo": "paper"},
                    {"id": "s3-spur-r2", "road": 5, "elements": [pt([2.5, 0])]},
                ],
            }
        ],
    },
    {"id": "s3-west-neck", "road": 10},
    {"id": "s3-plates", "module": "P_Modul_29"},
    {"id": "s3-mid-1", "road": 10, "elements": [pt([5, 0])]},
    {"id": "s3-slabs", "module": "P_Modul_41", "count": 4, "elements": [pt([15, 0])]},
    {"id": "s3-post-slabs", "road": 5},
    arc_rail(16, 90, rise=0.0, bank=4.0, ribs=SPARSE, pid="s3-turn-n"),  # -x -> +z
    {"id": "s3-pre-fan1", "road": 5},
    {
        "id": "s3-fan1-area",
        "area": [15, 15],
        "rise": 13.5,
        "elements": [{"kind": "P_Modul_18", "at": [7.5, 0]}],
    },
    {
        "id": "s3-fan1-land",
        "area": [15, 15],
        "exit": "right",  # heading +x
        "elements": [pt([7.5, 2.0])],
    },
    {"id": "s3-pre-fan2", "road": 10},
    {"id": "s3-rail-fan2", "rail": 10},
    {"id": "s3-fan2", "fan": 14},
    {"id": "s3-fan2-land", "area": [15, 15], "elements": [pt([7.5, 0])]},
    {"id": "s3-pre-tower", "road": 10},
    {"id": "s3-rail-tower", "rail": 15},
    {"id": "s3-tower", "tower": True},  # exits heading +z
    {"id": "s3-post-tower", "road": 25},
    arc_rail(16, 90, rise=0.0, bank=4.0, ribs=SPARSE, pid="s3-turn-e"),  # +z -> +x
    {"id": "s3-pre-fan3", "road": 5},
    {"id": "s3-rail-fan3", "rail": 10},
    {"id": "s3-fan3", "fan": 14},
    {"id": "s3-fan3-land", "area": [15, 15], "exit": "right", "elements": [life([7.5, 2.5])]},
    {"id": "s3-exit", "road": 10},
]

# =============================================================================
# SECTOR 4: Crown Sanctuary & Box Maze (Y: +93.1 -> +115, Paper -> Wood -> Stone -> Wood)
# Crown Ring elevated to Y=+110 (BoxMaze exits at Y=+115 pinnacle) so Helix B
# clears S3 cleanly above it!
# =============================================================================
S4_ARC_RISE = 4.5
S4_ARC_R = 28.0

S4 = [
    {"id": "s4-entry", "road": 10},
    {"id": "s4-to-wood", "trafo": "wood"},
    {"id": "s4-wood-neck", "road": 10},
    {"id": "s4-rail-0", "rail": 10},
    {
        "id": "s4-to-turn",
        "connector": {
            "endpoint": {
                "placement": "route/id/s4-crown-turn",
                "slope": S4_ARC_RISE / (math.pi * S4_ARC_R),
            },
            "to": {"kind": "rail"},
            "min_radius": 14,
        },
    },
    arc_rail(
        S4_ARC_R,
        180,
        rise=S4_ARC_RISE,
        bank=5.0,
        ribs=KEEL,
        reward_fracs=[0.5],
        pid="s4-crown-turn",
    ),
    {
        "id": "s4-to-ramp",
        "connector": {
            "endpoint": {"placement": "route/id/s4-ramp", "slope": 0.1},
            "to": {"kind": "floor", "width": 8, "depth": 6, "section": "v"},
            "min_radius": 10,
        },
    },
    {
        "id": "s4-ramp",
        "floor_polygon": {
            "outline": [[0, -8], [20, -8], [20, 8], [0, 8]],
            "entry": {"edge": 3, "width": 8},
            "exit": {"edge": 1, "width": 8},
            "depth": 6,
            "slope": 0.1,
            "supports": [],
        },
        "elements": [pt([10, 0])],
    },
    {
        "id": "s4-ramp-out",
        "connector": {
            "endpoint": {"placement": "route/id/crown-ring", "slope": 0},
            "to": {"kind": "floor", "width": 5, "depth": 5, "section": "v"},
            "min_radius": 10,
        },
    },
    {
        "id": "crown-ring",
        "floor_polygon": octagon_ring(
            radius=18,
            cut=6,
            hole_half=5,
            exit_edge=2,  # exits East (+x)
            supports=[],
            path=[[7, 11], [20, 11]],
        ),
        "elements": [pt([10, 11]), life([18, 11])],
    },
    {"id": "s4-east-neck", "road": 10},
    {"id": "s4-to-stone", "trafo": "stone"},
    {"id": "s4-stone-neck", "road": 10},
    {"id": "s4-maze", "module": "P_Modul_34", "maze": True},  # exits -z at (80.5, 115, -57.5)
    {"id": "s4-post-maze", "road": 5},
    arc_rail(16, 90, rise=0.0, bank=4.0, ribs=RIBS, pid="s4-se-turn"),  # -z -> -x at z=-78.5
    {"id": "s4-south-1", "road": 10, "elements": [pt([5, 0])]},
    {"id": "s4-seesaw", "module": "P_Modul_30"},
    {"id": "s4-south-2", "road": 10},
    {"id": "s4-flaps", "module": "P_Modul_19"},
    {"id": "s4-south-3", "road": 5},
    {"id": "s4-to-wood2", "trafo": "wood"},
    {"id": "s4-exit", "road": 5},
]

# =============================================================================
# SECTOR 5: Counter-Helix B, Weave & Rotating Arm (Y: +115 -> +66, Wood)
# Outer Crown Helix Strand B (R = 84, Y = +114 -> +96) clears S3 Checkpoint 3
# cleanly above (+12 vertical clearance), crosses high-altitude Swing, drops
# smoothly under S4 Crown Balcony to Y=+84 -> +72 for the breathing-gauge
# figure-eight Weave and RotatingArm bridge!
# =============================================================================
HELIX_B1_RISE = -20.0
HELIX_B1_R = 120.0

S5 = [
    {"id": "s5-entry", "road": 10},
    {"id": "s5-rail-0", "rail": 10},
    {
        "id": "s5-to-helix-b",
        "connector": {
            "endpoint": {
                "placement": "route/id/helix-b1",
                "slope": HELIX_B1_RISE / (math.pi * HELIX_B1_R),
            },
            "to": {"kind": "rail"},
            "min_radius": 14,
        },
    },
    # Strand B: 180 deg CW descending around (0,0) at R=120, West -> North -> East
    arc_rail(
        HELIX_B1_R,
        180,
        rise=HELIX_B1_RISE,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.25, 0.5, 0.75],
        pid="helix-b1",
    ),
    pad(10, pt, pid="s5-east-pad"),
    {"id": "s5-swing", "module": "P_Modul_08"},  # heading -z at x=+120, Y=+94 (clear of s4-maze)
    pad(10, pt, pid="s5-post-swing"),
    arc_rail(22, 90, rise=-8.0, bank=5.0, ribs=RIBS, pid="s5-se-turn"),  # -z -> -x at z=-77, Y=+86
    {"id": "s5-pre-weave", "road": 35, "drop": 6.0},  # drops smoothly to Y=+80
    rail_path(
        [
            {"line": [12, 0, 0]},
            {"weave": {"length": 72, "width": 32, "lift": 8, "rise": -12}},
            {"line": [30, 0, -12]},
        ],
        ribs=RIBS,
        gauge=[[0, 3.8], [0.25, 4.0], [0.5, 3.65], [0.75, 4.0], [1, 3.8]],
        elements=[{"resource": "ExtraPoint", "at": [52, 0]}],
        pid="s5-weave",
    ),
    pad(10, pt, pid="s5-post-weave"),
    {"id": "s5-arm", "module": "P_Modul_17"},  # heading -x at Y=+68
    {"id": "s5-exit", "road": 10},
]

# =============================================================================
# SECTOR 6: Timber Cascade (Y: +68 -> +16, Wood)
# Sweeps West clear of S3's Fan1 (running along x ~ -138), plunges down a
# widening stone chute into Wooden Twist, Wooden Ski-Jump (-25 drop), banked
# Wave Rail across the North sky, and a Split-Rail drop into Diamond!
# =============================================================================
S6 = [
    {"id": "s6-entry", "road": 10},
    floor_path(
        [{"line": [65, 0, -4.0]}],
        width=[[0, 5], [0.4, 8.5], [0.7, 8.5], [1, 5]],
        depth=[[0, 5], [0.5, 7], [1, 5]],
        section="v",
        elements=[pt([32.5, 0])],
        pid="s6-west-chute",
    ),
    {"id": "s6-pre-turn", "road": 5},
    arc_rail(22, 90, rise=-4.0, bank=6.0, ribs=KEEL, pid="s6-sw-turn"),  # -x -> +z at x ~ -140
    {"id": "s6-pre-twist", "road": 10},
    {"id": "s6-twist", "twist": True},
    pad(5, pt, pid="s6-post-twist"),
    {"id": "s6-jump", "jump": True},  # drops -25.02 to Y ~ +34.98
    {"id": "s6-post-jump", "road": 5},
    arc_rail(20, 90, rise=-4.0, bank=6.0, ribs=RIBS, pid="s6-nw-turn"),  # +z -> +x
    {"id": "s6-pre-wave", "road": 5},
    wave_rail(
        85,
        6,
        cycles=1,
        crest=3,
        rise=-7.0,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.5],
        pid="s6-wave",
    ),
    pad(10, pt, pid="s6-pre-drop"),
    {"id": "s6-rail-drop", "rail": 15, "drop": 2.0},
    {"id": "s6-split", "fall": 8.0, "split": True},
    {"id": "s6-diamond", "node": "diamond", "elements": [pt([12, 0])]},
    {"id": "s6-exit", "road": 10},
]

# =============================================================================
# SECTOR 7: Log Gorge, Trough Flight & Cradle (Y: +14 -> -30, Wood)
# =============================================================================
S7 = [
    {"id": "s7-entry", "road": 10},
    {"id": "s7-rail-in", "rail": 15, "drop": 4.0},
    {"id": "s7-fall-1", "fall": 6.0},
    {"id": "s7-log-1", "log": 200},
    {"id": "s7-log-2", "log": 100, "turn": "right", "drop": 10.0},  # heads South (-z)
    {"id": "s7-fall-2", "fall": 8.0},
    {"id": "s7-trough-1", "trough": 150},
    {"id": "s7-trough-2", "trough": 150, "hop": "left"},  # hops outward East (clear of S1)
    {"id": "s7-log-out", "log": 50},
    {"id": "s7-fall-3", "fall": 8.0},
    {"id": "s7-bay", "area": [20, 20], "exit": "right", "elements": [pt([10, 4])]},  # heads -x
    {"id": "s7-pre-cradle", "road": 10},
    {"id": "s7-rail-cradle", "rail": 20, "drop": 2.0},
    {"id": "s7-cradle", "cradle": True},  # drops -9.09, exits right (+z)
    {"id": "s7-post-cradle", "road": 10},
    arc_rail(18, -90, rise=-2.0, bank=5.0, ribs=RIBS, pid="s7-turn-w"),  # +z -> -x
    {"id": "s7-exit", "road": 10},
]

# =============================================================================
# SECTOR 8: Undercroft Helix & Sanctum Finale (Y: -30 -> -52, Wood)
# Tight 270 deg pillar-weaving steel helix (R = 38 around (0,0)), emerging onto
# the cantilevered South Sanctum Jetty with twin oculus holes, Drawbridge,
# Wooden Wave Walkway, and the ceremonial Finish Balloon facing open sky!
# =============================================================================
HELIX_B2_RISE = -12.0
HELIX_B2_R = 38.0

S8 = [
    {"id": "s8-entry", "road": 10},
    {"id": "s8-rail-0", "rail": 10},
    {
        "id": "s8-to-undercroft",
        "connector": {
            "endpoint": {
                "placement": "route/id/helix-b2",
                "slope": HELIX_B2_RISE / (1.5 * math.pi * HELIX_B2_R),
            },
            "to": {"kind": "rail"},
            "min_radius": 14,
        },
    },
    arc_rail(
        HELIX_B2_R,
        270,
        rise=HELIX_B2_RISE,
        bank=6.0,
        ribs=KEEL,
        reward_fracs=[0.33, 0.67],
        pid="helix-b2",
    ),
    {"id": "s8-rail-out", "rail": 10},
    {
        "id": "s8-to-sanctum",
        "connector": {
            "endpoint": {"placement": "route/id/sanctum-deck", "slope": 0},
            "to": {"kind": "floor"},
            "min_radius": 16,
        },
    },
    {
        "id": "sanctum-deck",
        "floor_polygon": {
            "outline": [[0, -14], [0, 14], [36, 14], [36, -14]],
            "entry": {"edge": 0},
            "exit": {"edge": 2},
            "holes": [
                [[10, -10], [26, -10], [26, -5], [10, -5]],
                [[10, 5], [26, 5], [26, 10], [10, 10]],
            ],
            "supports": [[5, -11], [5, 11], [31, -11], [31, 11]],
            "depth": 5,
        },
        "elements": [pt([8, 0]), life([18, 0]), pt([28, 0])],
    },
    {"id": "s8-pre-bridge", "road": 10},
    {"id": "s8-bridge", "module": "P_Modul_25"},
    {"id": "s8-pre-plank", "road": 10},
    {"id": "s8-plank", "plank": True},
    {"id": "s8-finale", "road": 15, "railings": "both", "elements": [pt([7.5, 0])]},
]

SECTORS = [S1, S2, S3, S4, S5, S6, S7, S8]


def build_route(upto=8):
    sectors = SECTORS[:upto]
    placements = {
        "route/id/helix-a1": {"position": [0, -6, -76], "heading": [-1, 0]},
        "route/id/s2-waist-pad": {"position": [76, 48, 0], "heading": [-1, 0]},
        "route/id/waist-ring": {"position": [21, 48, 0], "heading": [-1, 0]},
        "route/id/s4-crown-turn": {"position": [56, 100.5, -85], "heading": [0, -1]},
        "route/id/s4-ramp": {"position": [0, 106.0, -70], "heading": [0, 1]},
        "route/id/crown-ring": {"position": [0, 110.0, -23], "heading": [0, 1]},
        "route/id/helix-b1": {"position": [-120, 114.0, 0], "heading": [0, 1]},
        "route/id/helix-b2": {"position": [0, -36.0, -38], "heading": [-1, 0]},
        "route/id/sanctum-deck": {"position": [0, -52.0, -130], "heading": [0, -1]},
    }
    if upto < 8:
        placements.pop("route/id/helix-b2", None)
        placements.pop("route/id/sanctum-deck", None)
    if upto < 5:
        placements.pop("route/id/helix-b1", None)
    if upto < 4:
        for k in ("route/id/s4-crown-turn", "route/id/s4-ramp", "route/id/crown-ring"):
            placements.pop(k, None)
    if upto < 3:
        placements.pop("route/id/waist-ring", None)
    if upto < 2:
        placements.pop("route/id/helix-a1", None)
        placements.pop("route/id/s2-waist-pad", None)

    return {
        "schema_version": 1,
        "name": "Hourglass Spire",
        "description": (
            "An 8-sector vertical double-helix clocktower centered on three stacked "
            "perforated octagonal belfry rings, combining three-ball teamwork, free-form "
            "curves and inclined architecture, classic mechanisms, and a sweeping timber cascade."
        ),
        "sector_names": [
            "Pedestal & Counterweight",
            "East Ascent Helix",
            "Waist Belfry & Wind Spire",
            "Crown Sanctuary & Maze",
            "Counter-Helix & Weave",
            "Timber Cascade",
            "Log Gorge & Cradle",
            "Undercroft & Sanctum Finale",
        ],
        "start": {"x": 0, "z": -50.39, "heading": "+z"},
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
            "instances": [
                {
                    "id": "crown-lamp-ne",
                    "resource": "LanternTower",
                    "parent": "route/id/crown-ring",
                    "at": [6, -24, -4.3],
                },
                {
                    "id": "crown-lamp-nw",
                    "resource": "LanternTower",
                    "parent": "route/id/crown-ring",
                    "at": [-42, -24, -4.3],
                },
            ],
        },
        "placements": placements,
        "mechanisms": {
            "interactions": [
                {
                    "mechanism": "route/id/s3-fan2/mechanism/P_Modul_18/0",
                    "target": "route/id/s3-rail-fan2",
                    "contacts": ["ball clearance"],
                    "phases": ["ready", "moving"],
                    "reason": "Incoming paper rail enters the fan lift field by design.",
                },
                {
                    "mechanism": "route/id/s3-fan3/mechanism/P_Modul_18/0",
                    "target": "route/id/s3-rail-fan3",
                    "contacts": ["ball clearance"],
                    "phases": ["ready", "moving"],
                    "reason": "Incoming paper rail enters the upper fan lift field by design.",
                },
            ]
        },
        "gameplay": {
            "contracts": [
                {
                    "id": "s1-stone",
                    "at": "route/id/lower-ring/branches/id/s1-stone-branch/id/s1-to-stone",
                    "ball": "Stone",
                    "after": [],
                },
                {
                    "id": "s1-wood",
                    "at": "route/id/s1-to-wood",
                    "ball": "Wood",
                    "after": ["s1-stone"],
                },
                {
                    "id": "cp-1",
                    "event": "Checkpoint reached",
                    "sector": 1,
                    "after": ["s1-wood"],
                },
                {
                    "id": "cp-2",
                    "event": "Checkpoint reached",
                    "sector": 2,
                    "after": ["cp-1"],
                },
                {
                    "id": "s3-paper",
                    "at": "route/id/waist-ring/branches/id/s3-paper-branch/id/s3-to-paper",
                    "ball": "Paper",
                    "after": ["cp-2"],
                },
                {
                    "id": "s3-tower-exit",
                    "at": "route/id/s3-tower",
                    "ball": "Paper",
                    "after": ["s3-paper"],
                },
                {
                    "id": "cp-3",
                    "event": "Checkpoint reached",
                    "sector": 3,
                    "after": ["s3-tower-exit"],
                },
                {
                    "id": "s4-crown-wood",
                    "at": "route/id/crown-ring",
                    "ball": "Wood",
                    "after": ["cp-3"],
                },
                {
                    "id": "s4-maze-stone",
                    "at": "route/id/s4-maze",
                    "ball": "Stone",
                    "after": ["s4-crown-wood"],
                },
                {
                    "id": "cp-4",
                    "event": "Checkpoint reached",
                    "sector": 4,
                    "after": ["s4-maze-stone"],
                },
                {
                    "id": "cp-5",
                    "event": "Checkpoint reached",
                    "sector": 5,
                    "after": ["cp-4"],
                },
                {
                    "id": "cp-6",
                    "event": "Checkpoint reached",
                    "sector": 6,
                    "after": ["cp-5"],
                },
                {
                    "id": "cp-7",
                    "event": "Checkpoint reached",
                    "sector": 7,
                    "after": ["cp-6"],
                },
                {
                    "id": "finish",
                    "event": "Level_Finish",
                    "sector": 8,
                    "after": ["cp-7"],
                },
            ]
        },
        "sectors": sectors,
    }


def main() -> int:
    args = sys.argv[1:]
    unified_props = "--unified-props" in args
    positional = [a for a in args if not a.startswith("--")]
    upto = int(positional[0]) if positional else 8
    data = build_route(upto)
    if unified_props:
        sys.path.insert(0, str(HERE))
        import model_spire  # noqa: E402

        data["props"] = model_spire.export_sculpt_props(HERE / "sculpt_objs")
    (HERE / "route.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    mode_tag = " + unified props" if unified_props else ""
    print(f"Wrote {HERE / 'route.json'} ({upto} main sectors{mode_tag})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
