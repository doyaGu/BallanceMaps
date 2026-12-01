"""Custom 3D architectural props & animated train timetable for Skyrail Cross.

All prop_defs use watertight SculptMesh declarative primitives and native
Ballance materials, automatically sharing identical CKMesh data via mesh.of.
"""

from __future__ import annotations

from typing import Any


def _train_def() -> dict[str, Any]:
    """3-car articulated commuter light-rail EMU along Z (len 38, width 4.4, height 5.1).

    Origin at center bottom (y = 0 = top of rail/deck).
    """
    parts: list[dict[str, Any]] = []
    # Three articulated cars at z = -12.8, 0.0, +12.8 (each 11.4u long)
    for cz in (-12.8, 0.0, 12.8):
        # Underframe dark skirt + bogie blocks
        parts.append(
            {
                'box': {
                    'center': [0.0, 0.55, cz],
                    'half': [1.85, 0.45, 5.2],
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        for bz in (cz - 3.3, cz + 3.3):
            parts.append(
                {
                    'box': {
                        'center': [0.0, 0.35, bz],
                        'half': [2.02, 0.30, 1.15],
                        'material': 'Rail',
                    }
                }
            )
        # Main sky-blue lower body shell
        parts.append(
            {
                'box': {
                    'center': [0.0, 1.45, cz],
                    'half': [2.15, 0.55, 5.6],
                    'material': 'Colums_blue',
                }
            }
        )
        # Architectural cream/stone horizontal livery stripe
        parts.append(
            {
                'box': {
                    'center': [0.0, 1.98, cz],
                    'half': [2.20, 0.12, 5.62],
                    'material': 'Colums_beige',
                }
            }
        )
        # Glowing panoramic passenger window band (recessed slightly inside structural roof/posts)
        parts.append(
            {
                'box': {
                    'center': [0.0, 2.58, cz],
                    'half': [2.14, 0.52, 5.35],
                    'material': 'Laterne_Glas',
                }
            }
        )
        # Window mullions / door pillars breaking up the glass ribbon
        for mz in (-4.4, -2.2, 0.0, 2.2, 4.4):
            parts.append(
                {
                    'box': {
                        'center': [0.0, 2.58, cz + mz],
                        'half': [2.19, 0.54, 0.22],
                        'material': 'Colums_blue',
                    }
                }
            )
        # Upper header frieze & dark metallic roof fairing
        parts.append(
            {
                'box': {
                    'center': [0.0, 3.32, cz],
                    'half': [2.15, 0.24, 5.6],
                    'material': 'Colums_blue',
                }
            }
        )
        parts.append(
            {
                'box': {
                    'center': [0.0, 3.68, cz],
                    'half': [1.85, 0.16, 5.45],
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        # Rooftop HVAC pod
        parts.append(
            {
                'box': {
                    'center': [0.0, 3.96, cz],
                    'half': [1.05, 0.16, 1.9],
                    'material': 'Colums_beige',
                }
            }
        )

    # Articulated dark rubber accordion gangways between cars
    for gz in (-6.4, 6.4):
        parts.append(
            {
                'box': {
                    'center': [0.0, 2.15, gz],
                    'half': [1.75, 1.35, 0.85],
                    'material': 'TowerRoof_Brim',
                }
            }
        )

    # Bidirectional aerodynamic front & rear driver cabs at z = ±18.4..±19.4
    for sign in (-1.0, 1.0):
        # Nose cowling
        parts.append(
            {
                'box': {
                    'center': [0.0, 1.35, sign * 18.85],
                    'half': [1.95, 0.65, 0.55],
                    'material': 'Colums_blue',
                }
            }
        )
        # Wrap-around cab windshield
        parts.append(
            {
                'box': {
                    'center': [0.0, 2.55, sign * 18.70],
                    'half': [1.90, 0.56, 0.42],
                    'material': 'Laterne_Glas',
                }
            }
        )
        # Coupler buffer beam
        parts.append(
            {
                'box': {
                    'center': [0.0, 0.52, sign * 19.35],
                    'half': [1.40, 0.24, 0.28],
                    'material': 'Rail',
                }
            }
        )
        # Twin headlights + red tail marker lamps
        for sx in (-1.25, 1.25):
            parts.append(
                {
                    'box': {
                        'center': [sx, 1.25, sign * 19.44],
                        'half': [0.30, 0.18, 0.08],
                        'material': 'Laterne_Glas' if sign > 0 else 'Stick_Red',
                    }
                }
            )
            parts.append(
                {
                    'box': {
                        'center': [sx, 3.32, sign * 18.70],
                        'half': [0.22, 0.12, 0.10],
                        'material': 'Stick_Green' if sign > 0 else 'Stick_Red',
                    }
                }
            )

    # Center-car diamond pantograph assembly (y = 3.85..5.10)
    parts.extend(
        [
            {
                'cylinder': {
                    'from': [0.0, 3.85, -1.2],
                    'to': [0.0, 4.95, 0.0],
                    'radius': 0.09,
                    'sides': 6,
                    'material': 'Rail',
                }
            },
            {
                'cylinder': {
                    'from': [0.0, 3.85, 1.2],
                    'to': [0.0, 4.95, 0.0],
                    'radius': 0.09,
                    'sides': 6,
                    'material': 'Rail',
                }
            },
            {
                'box': {
                    'center': [0.0, 5.02, 0.0],
                    'half': [1.55, 0.08, 0.18],
                    'material': 'TowerRoof_Brim',
                }
            },
        ]
    )

    return {'parts': parts, 'uv_scale': 0.25}


def _siding_viaduct_def(length: float = 40.0) -> dict[str, Any]:
    """Elevated parallel siding girder deck along Z (width 5.4, top at y = 0)."""
    half_l = length / 2.0
    parts: list[dict[str, Any]] = [
        # Main concrete box girder deck (top at y = -0.25, bottom at y = -3.4)
        {
            'box': {
                'center': [0.0, -1.825, 0.0],
                'half': [2.65, 1.575, half_l],
                'material': 'Floor_Side',
            }
        },
        # Side steel fascia trims
        {
            'box': {
                'center': [-2.72, -0.55, 0.0],
                'half': [0.18, 0.45, half_l],
                'material': 'Colums_blue',
            }
        },
        {
            'box': {
                'center': [2.72, -0.55, 0.0],
                'half': [0.18, 0.45, half_l],
                'material': 'Colums_blue',
            }
        },
        # Twin continuous chrome running rails (top at y = 0.0)
        {
            'box': {
                'center': [-1.45, -0.10, 0.0],
                'half': [0.14, 0.14, half_l],
                'material': 'Rail',
            }
        },
        {
            'box': {
                'center': [1.45, -0.10, 0.0],
                'half': [0.14, 0.14, half_l],
                'material': 'Rail',
            }
        },
    ]
    # Wooden/composite sleepers every 4 units
    n_ties = int(length // 4)
    for i in range(n_ties):
        z = -half_l + 2.0 + i * 4.0
        parts.append(
            {
                'box': {
                    'center': [0.0, -0.22, z],
                    'half': [2.05, 0.09, 0.32],
                    'material': 'Floor_Stopper_Wood',
                }
            }
        )
    return {'parts': parts, 'uv_scale': 0.2}


def _platform_screen_door_def() -> dict[str, Any]:
    """Physical 1F platform safety screen-door wall along Z (len 22, height 3.2, thick 0.5)."""
    parts: list[dict[str, Any]] = [
        # Lower concrete/steel kick plinth
        {
            'box': {
                'center': [0.0, 0.45, 0.0],
                'half': [0.26, 0.45, 11.0],
                'material': 'TowerRoof_Brim',
            }
        },
        # Continuous glowing frosted safety glass wall
        {
            'box': {
                'center': [0.0, 1.85, 0.0],
                'half': [0.14, 0.95, 10.8],
                'material': 'Laterne_Glas',
            }
        },
        # Top blue-steel header beam with route strip
        {
            'box': {
                'center': [0.0, 3.00, 0.0],
                'half': [0.28, 0.24, 11.0],
                'material': 'Colums_blue',
            }
        },
    ]
    # Vertical steel mullions every 4.4u
    for mz in (-10.8, -6.5, -2.2, 2.2, 6.5, 10.8):
        parts.append(
            {
                'box': {
                    'center': [0.0, 1.85, mz],
                    'half': [0.24, 1.10, 0.18],
                    'material': 'Rail',
                }
            }
        )
    return {'parts': parts, 'uv_scale': 0.25}


def _hub_mega_column_def() -> dict[str, Any]:
    """Towering 3-story structural steel H-column supporting 1F (0) -> 2F (+38) -> 3F (+76)."""
    parts: list[dict[str, Any]] = [
        # Core vertical beige stone/concrete pier shaft (y = -46..+78)
        {
            'box': {
                'center': [0.0, 16.0, 0.0],
                'half': [0.85, 62.0, 0.85],
                'material': 'Colums_beige',
            }
        },
        # Outer blue-steel H-flanges (y = -2..+78)
        {
            'box': {
                'center': [0.0, 38.0, 0.0],
                'half': [1.05, 40.0, 0.35],
                'material': 'Colums_blue',
            }
        },
        {
            'box': {
                'center': [0.0, 38.0, 0.0],
                'half': [0.35, 40.0, 1.05],
                'material': 'Colums_blue',
            }
        },
    ]
    # Floor collar rings + glowing accent bands at 1F (0), 2F (+38), and 3F (+76)
    for y in (-2.5, 35.5, 73.0):
        parts.append(
            {
                'box': {
                    'center': [0.0, y, 0.0],
                    'half': [1.15, 0.85, 1.15],
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        parts.append(
            {
                'box': {
                    'center': [0.0, y + 1.05, 0.0],
                    'half': [1.08, 0.22, 1.08],
                    'material': 'Laterne_Glas',
                }
            }
        )
    return {'parts': parts, 'uv_scale': 0.2}


def _station_arch_canopy_def() -> dict[str, Any]:
    """Grand 3F barrel-vault blue-steel station arch spanning Z (radius 17.5, height 16.5).

    Placed at (x, 51.5, +8.25) with yaw=90 so the arch springs from z = -9.25
    to z = +25.75, soaring high above BOTH the player's 3F express deck (z = 0)
    AND the animated 3F express train on the North viaduct (z = +16.5)!
    """
    parts: list[dict[str, Any]] = [
        # Parabolic main blue-steel arch rib spanning local X -> rotated to Z via turn=90
        {
            'arch': {
                'center': [0.0, 0.0, 0.0],
                'span_radius': 17.5,
                'height': 16.5,
                'profile': [0.85, 1.15],
                'segments': 22,
                'yaw': 0.0,
                'chamfer': 0.25,
                'material': 'Colums_blue',
            }
        },
        # Inner chrome arch soffit rib
        {
            'arch': {
                'center': [0.0, -0.35, 0.0],
                'span_radius': 16.7,
                'height': 15.6,
                'profile': [0.35, 0.40],
                'segments': 20,
                'yaw': 0.0,
                'chamfer': 0.10,
                'material': 'Rail',
            }
        },
        # Twin spring-point abutment shoes + longitudinal sill girder connecting all 7 arches
        {
            'box': {
                'center': [-17.5, -1.5, 0.0],
                'half': [1.25, 2.0, 1.25],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [17.5, -1.5, 0.0],
                'half': [1.25, 2.0, 1.25],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [-17.5, -2.1, 0.0],
                'half': [0.75, 0.85, 6.2],
                'material': 'Colums_blue',
            }
        },
        {
            'box': {
                'center': [17.5, -2.1, 0.0],
                'half': [0.75, 0.85, 6.2],
                'material': 'Colums_blue',
            }
        },
        # Deep underslung transverse steel box girder tying South arch foot -> 3F deck -> 3F siding -> North arch foot
        # Sits at y = -8.0 (cleanly below 3F 6.5u thickened deck soffit!)
        {
            'box': {
                'center': [0.0, -8.0, 0.0],
                'half': [18.2, 0.70, 0.65],
                'material': 'TowerRoof_Brim',
            }
        },
        # Vertical haunch drop-posts connecting arch abutment shoes down to the transverse box girder
        {
            'box': {
                'center': [-17.5, -5.0, 0.0],
                'half': [0.85, 3.0, 0.85],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [17.5, -5.0, 0.0],
                'half': [0.85, 3.0, 0.85],
                'material': 'TowerRoof_Brim',
            }
        },
        # Suspended overhead glowing glass luminaire bar beneath crown (y = +14.2)
        {
            'box': {
                'center': [0.0, 14.2, 0.0],
                'half': [7.0, 0.32, 0.55],
                'material': 'Laterne_Glas',
            }
        },
        # Roof purlin bar segments running along local Z (world X when turned 90)
        {
            'box': {
                'center': [0.0, 16.8, 0.0],
                'half': [1.3, 0.35, 6.2],
                'material': 'TowerRoof',
            }
        },
        {
            'box': {
                'center': [-9.2, 14.0, 0.0],
                'half': [0.55, 0.32, 6.2],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [9.2, 14.0, 0.0],
                'half': [0.55, 0.32, 6.2],
                'material': 'TowerRoof_Brim',
            }
        },
    ]
    return {'parts': parts, 'uv_scale': 0.2}


def _truss_bridge_bay_def() -> dict[str, Any]:
    """One 10-unit bay of the East Steel Truss Bridge along X (clear width 8.4, clear height 8.8)."""
    half_x = 5.0
    z_wall = 4.5
    h_top = 9.4
    parts: list[dict[str, Any]] = []
    for sz in (-z_wall, z_wall):
        # Vertical steel posts at bay ends
        for px in (-half_x, half_x):
            parts.append(
                {
                    'box': {
                        'center': [px, h_top / 2.0 - 1.5, sz],
                        'half': [0.42, h_top / 2.0 + 1.5, 0.42],
                        'material': 'Colums_blue',
                    }
                }
            )
        # Top longitudinal chord
        parts.append(
            {
                'box': {
                    'center': [0.0, h_top, sz],
                    'half': [half_x + 0.4, 0.45, 0.45],
                    'material': 'Colums_blue',
                }
            }
        )
        # Bottom longitudinal chord tucked outside deck
        parts.append(
            {
                'box': {
                    'center': [0.0, -3.2, sz],
                    'half': [half_x + 0.4, 0.45, 0.45],
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        # Pratt X-diagonals
        parts.append(
            {
                'cylinder': {
                    'from': [-half_x, -2.5, sz],
                    'to': [half_x, h_top, sz],
                    'radius': 0.26,
                    'sides': 6,
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        parts.append(
            {
                'cylinder': {
                    'from': [half_x, -2.5, sz],
                    'to': [-half_x, h_top, sz],
                    'radius': 0.26,
                    'sides': 6,
                    'material': 'TowerRoof_Brim',
                }
            }
        )
    # Overhead portal sway-bracing beam (well above 5.5u ball headroom!)
    parts.append(
        {
            'box': {
                'center': [0.0, h_top, 0.0],
                'half': [0.45, 0.42, z_wall + 0.4],
                'material': 'Colums_blue',
            }
        }
    )
    parts.append(
        {
            'box': {
                'center': [0.0, h_top - 0.55, 0.0],
                'half': [0.22, 0.16, 2.8],
                'material': 'Laterne_Glas',
            }
        }
    )
    # Underslung floor transom beam cleanly below thickened 6.0u bridge slab (y = -7.4)
    parts.append(
        {
            'box': {
                'center': [0.0, -7.4, 0.0],
                'half': [0.45, 0.55, z_wall + 0.4],
                'material': 'TowerRoof_Brim',
            }
        }
    )
    return {'parts': parts, 'uv_scale': 0.2}


def _crane_gantry_def() -> dict[str, Any]:
    """Overhead depot crane portal spanning 44u across X with trolley & worklights at y = +13."""
    half_span = 22.0
    h_girder = 13.5
    parts: list[dict[str, Any]] = []
    for sx in (-half_span, half_span):
        # Twin angled A-frame crane legs descending to y = -28
        parts.append(
            {
                'cylinder': {
                    'from': [sx, -28.0, -4.5],
                    'to': [sx, h_girder, -1.0],
                    'radius': 0.65,
                    'sides': 6,
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        parts.append(
            {
                'cylinder': {
                    'from': [sx, -28.0, 4.5],
                    'to': [sx, h_girder, 1.0],
                    'radius': 0.65,
                    'sides': 6,
                    'material': 'TowerRoof_Brim',
                }
            }
        )
        # Saddle box
        parts.append(
            {
                'box': {
                    'center': [sx, h_girder, 0.0],
                    'half': [1.3, 1.2, 2.6],
                    'material': 'Colums_blue',
                }
            }
        )
    # Twin parallel overhead crane box girders
    for gz in (-1.3, 1.3):
        parts.append(
            {
                'box': {
                    'center': [0.0, h_girder + 0.4, gz],
                    'half': [half_span + 1.5, 1.05, 0.55],
                    'material': 'Colums_blue',
                }
            }
        )
    # Overhead winch trolley & warm worklamp at center
    parts.append(
        {
            'box': {
                'center': [0.0, h_girder + 1.8, 0.0],
                'half': [2.8, 0.85, 2.1],
                'material': 'TowerRoof_Brim',
            }
        }
    )
    parts.append(
        {
            'box': {
                'center': [0.0, h_girder - 0.75, 0.0],
                'half': [2.2, 0.25, 0.6],
                'material': 'Laterne_Glas',
            }
        }
    )
    return {'parts': parts, 'uv_scale': 0.2}


def _t_pier_def() -> dict[str, Any]:
    """Architectural concrete-and-steel T-pier (top cap at y = 0, shaft down to y = -58)."""
    parts: list[dict[str, Any]] = [
        # Hammerhead pier cap
        {
            'box': {
                'center': [0.0, -1.1, 0.0],
                'half': [1.8, 1.1, 5.2],
                'material': 'Floor_Side',
            }
        },
        # Steel bearing collar
        {
            'box': {
                'center': [0.0, -2.6, 0.0],
                'half': [1.55, 0.45, 3.2],
                'material': 'Colums_blue',
            }
        },
        # Main vertical pier column
        {
            'box': {
                'center': [0.0, -30.5, 0.0],
                'half': [1.35, 27.5, 1.85],
                'material': 'Colums_beige',
            }
        },
        # Vertical dark steel rib accent
        {
            'box': {
                'center': [0.0, -30.5, 0.0],
                'half': [1.52, 27.0, 0.45],
                'material': 'TowerRoof_Brim',
            }
        },
    ]
    return {'parts': parts, 'uv_scale': 0.2}


def _signal_gantry_def() -> dict[str, Any]:
    """Railway signal gantry straddling track along Z (posts at x = ±4.8, bridge at y = +9.2)."""
    parts: list[dict[str, Any]] = [
        # Twin vertical steel masts
        {
            'box': {
                'center': [-4.8, 3.8, 0.0],
                'half': [0.42, 6.2, 0.42],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [4.8, 3.8, 0.0],
                'half': [0.42, 6.2, 0.42],
                'material': 'TowerRoof_Brim',
            }
        },
        # Overhead gantry truss beam
        {
            'box': {
                'center': [0.0, 9.5, 0.0],
                'half': [5.4, 0.55, 0.48],
                'material': 'Colums_blue',
            }
        },
        # Signal head housing with green clear aspect + amber route bar
        {
            'box': {
                'center': [0.0, 8.75, 0.0],
                'half': [1.65, 0.65, 0.58],
                'material': 'TowerRoof_Brim',
            }
        },
        {
            'box': {
                'center': [-0.75, 8.75, 0.0],
                'half': [0.35, 0.35, 0.64],
                'material': 'Stick_Green',
            }
        },
        {
            'box': {
                'center': [0.0, 8.75, 0.0],
                'half': [0.32, 0.32, 0.64],
                'material': 'Laterne_Glas',
            }
        },
        {
            'box': {
                'center': [0.75, 8.75, 0.0],
                'half': [0.35, 0.35, 0.64],
                'material': 'Stick_Red',
            }
        },
    ]
    return {'parts': parts, 'uv_scale': 0.25}


def _terminus_canopy_def() -> dict[str, Any]:
    """Sleek cantilevered East Terminus station canopy along X (len 22, span Z ±6.5, height 10)."""
    parts: list[dict[str, Any]] = []
    for px in (-8.5, 0.0, 8.5):
        for sz in (-6.0, 6.0):
            parts.append(
                {
                    'box': {
                        'center': [px, 4.2, sz],
                        'half': [0.5, 5.2, 0.5],
                        'material': 'TowerRoof_Brim',
                    }
                }
            )
        # Curved arch rib across Z (local X -> rotated via yaw=90 inside arch)
        parts.append(
            {
                'arch': {
                    'center': [px, 7.8, 0.0],
                    'span_radius': 6.2,
                    'height': 4.0,
                    'profile': [0.45, 0.65],
                    'segments': 14,
                    'yaw': 90.0,
                    'chamfer': 0.15,
                    'material': 'Colums_blue',
                }
            }
        )
    # Canopy roof panels & central glowing skylight strip
    parts.append(
        {
            'box': {
                'center': [0.0, 11.7, 0.0],
                'half': [11.0, 0.32, 2.2],
                'material': 'Laterne_Glas',
            }
        }
    )
    for sz in (-4.2, 4.2):
        parts.append(
            {
                'box': {
                    'center': [0.0, 10.6, sz],
                    'half': [11.2, 0.28, 2.3],
                    'material': 'TowerRoof',
                }
            }
        )
    return {'parts': parts, 'uv_scale': 0.2}


def build_props_and_trains() -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (prop_defs, props, animated_train_specs) for Skyrail Cross."""
    prop_defs = {
        'light_rail_train': _train_def(),
        'siding_viaduct': _siding_viaduct_def(40.0),
        'platform_screen_door': _platform_screen_door_def(),
        'hub_mega_column': _hub_mega_column_def(),
        'station_arch_canopy': _station_arch_canopy_def(),
        'truss_bridge_bay': _truss_bridge_bay_def(),
        'crane_gantry': _crane_gantry_def(),
        'viaduct_t_pier': _t_pier_def(),
        'signal_gantry': _signal_gantry_def(),
        'terminus_canopy': _terminus_canopy_def(),
    }

    props: list[dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # 1. ANIMATED SELF-MOVING LIGHT-RAIL TRAINS (pure visual on parallel sidings)
    # -------------------------------------------------------------------------
    # 1F West parallel siding at x = -17.5, y = -0.35 (runs N-S along z = -115..+110)
    props.append(
        {
            'name': 'Train_Line1_NS',
            'def': 'light_rail_train',
            'position': [-17.5, -0.35, -75.0],
            'turn': 0.0,
            'collision': 'none',
            'clearance': 'check',
        }
    )
    # 3F North parallel express siding at z = +16.5, y = +75.7 (runs E-W along x = -55..+125)
    props.append(
        {
            'name': 'Train_Express_3F',
            'def': 'light_rail_train',
            'position': [-55.0, 75.7, 16.5],
            'turn': 90.0,
            'collision': 'none',
            'clearance': 'check',
        }
    )

    # -------------------------------------------------------------------------
    # 2. STATIC TRAINS: 1F East siding display train + S2 Twin-Train Canyon walls!
    # -------------------------------------------------------------------------
    props.append(
        {
            'name': 'Station_1F_East_Train',
            'def': 'light_rail_train',
            'position': [17.5, -0.35, 0.0],
            'turn': 0.0,
            'collision': 'none',
            'clearance': 'check',
        }
    )
    # S2 Twin-Train Canyon (road centerline x=176.34, z=97..62, y=-12.0):
    # Flanking trains sit tightly at ±5.34u forming a dramatic physical canyon before P_Modul_26!
    props.append(
        {
            'name': 'Depot_Train_West',
            'def': 'light_rail_train',
            'position': [170.1, -12.0, 73.0],
            'turn': 0.0,
            'collision': 'railing',
            'sound': 'metal',
            'clearance': 'check',
        }
    )
    props.append(
        {
            'name': 'Depot_Train_East',
            'def': 'light_rail_train',
            'position': [182.58, -12.0, 73.0],
            'turn': 180.0,
            'collision': 'railing',
            'sound': 'metal',
            'clearance': 'check',
        }
    )

    # -------------------------------------------------------------------------
    # 3. ELEVATED PARALLEL SIDING TRACKS (supporting all 1F & 3F trains)
    # -------------------------------------------------------------------------
    for i, z in enumerate((-100.0, -60.0, -20.0, 20.0, 60.0, 100.0)):
        props.append(
            {
                'name': f'Siding_1F_West_{i:02d}',
                'def': 'siding_viaduct',
                'position': [-17.5, -0.35, z],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )
    for i, z in enumerate((-40.0, 0.0, 40.0)):
        props.append(
            {
                'name': f'Siding_1F_East_{i:02d}',
                'def': 'siding_viaduct',
                'position': [17.5, -0.35, z],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )
    for i, x in enumerate((-55.0, -15.0, 25.0, 65.0, 105.0, 145.0)):
        props.append(
            {
                'name': f'Siding_3F_North_{i:02d}',
                'def': 'siding_viaduct',
                'position': [x, 75.7, 16.5],
                'turn': 90.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )
    # S2 Depot siding sleepers beneath the two canyon trains
    for side, sx in (('W', 170.1), ('E', 182.58)):
        props.append(
            {
                'name': f'Siding_Depot_{side}',
                'def': 'siding_viaduct',
                'position': [sx, -12.0, 73.0],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 4. 1F PHYSICAL PLATFORM SCREEN DOORS (collision: "railing")
    # -------------------------------------------------------------------------
    for side, sx in (('W', -10.7), ('E', 10.7)):
        for seg, sz in (('S', -14.5), ('N', 14.5)):
            props.append(
                {
                    'name': f'PSD_1F_{side}_{seg}',
                    'def': 'platform_screen_door',
                    'position': [sx, -0.7, sz],
                    'turn': 0.0,
                    'collision': 'railing',
                    'sound': 'metal',
                    'clearance': 'allow',  # sits cleanly right on platform outer curb x=±10.7
                }
            )

    # -------------------------------------------------------------------------
    # 5. STACKED CROSS TERMINAL STRUCTURAL MEGA-COLUMNS (4 corners outside tracks!)
    # -------------------------------------------------------------------------
    for tag, (cx, cz) in (
        ('SW', (-13.2, -12.6)),
        ('SE', (13.2, -12.6)),
        ('NW', (-13.2, 12.2)),
        ('NE', (13.2, 12.2)),
    ):
        props.append(
            {
                'name': f'Hub_Column_{tag}',
                'def': 'hub_mega_column',
                'position': [cx, 0.0, cz],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 6. 3F GRAND BARREL-VAULT STATION ARCH CANOPIES (7 repeated arches over 3F + Train #2!)
    # -------------------------------------------------------------------------
    for i, ax in enumerate((-36.0, -24.0, -12.0, 0.0, 12.0, 24.0, 36.0)):
        props.append(
            {
                'name': f'Station_3F_Arch_{i:02d}',
                'def': 'station_arch_canopy',
                'position': [ax, 75.5, 8.25],
                'turn': 90.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 7. S7 8-BAY EAST STEEL TRUSS BRIDGE (x = 45..115 descending Y = 75.3 -> 66.5)
    # -------------------------------------------------------------------------
    for i in range(8):
        bx = 44.8 + i * 10.0
        # Exact slope along s7-truss-bridge (starts x=39.92, Y=76.0; drops -10 over 80u)
        t = (bx - 39.92) / 80.0
        by = 76.0 - 10.0 * t
        props.append(
            {
                'name': f'Truss_Bay_{i:02d}',
                'def': 'truss_bridge_bay',
                'position': [bx, by, 0.0],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 8. S3 OVERHEAD CRANE GANTRIES (framing the single-beam gauntlet!)
    # -------------------------------------------------------------------------
    for i, gz in enumerate((-28.0, -56.0, -84.0)):
        props.append(
            {
                'name': f'Crane_Gantry_{i:02d}',
                'def': 'crane_gantry',
                'position': [162.0, -13.0, gz],
                'turn': 0.0,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 9. ARCHITECTURAL VIADUCT T-PIERS (grounding elevated spans into the clouds)
    # -------------------------------------------------------------------------
    pier_spots = [
        # 1F North viaduct (deck depth reaches 7.5u at z=58 -> underside ~ -9.0)
        ('Pier_S1_N1', [0.0, -9.8, 55.0], 90.0),
        ('Pier_S1_N2', [0.0, -9.8, 78.0], 90.0),
        # 1F West siding piers
        ('Pier_Sid1F_S', [-17.5, -3.8, -60.0], 90.0),
        ('Pier_Sid1F_N', [-17.5, -3.8, 60.0], 90.0),
        # 3F North siding piers
        ('Pier_Sid3F_W', [-55.0, 72.2, 16.5], 0.0),
        ('Pier_Sid3F_E', [105.0, 72.2, 16.5], 0.0),
        # S5 West interchange piers (Y_2F = +38)
        ('Pier_S5_W1', [-92.0, 28.5, 0.0], 0.0),
        ('Pier_S5_W2', [-145.0, 24.5, 0.0], 0.0),
        # S7 Steel truss support piers (tucked cleanly under truss floor transoms)
        ('Pier_Truss_W', [44.0, 67.2, 0.0], 0.0),
        ('Pier_Truss_M', [80.0, 62.6, 0.0], 0.0),
        ('Pier_Truss_E', [116.0, 58.2, 0.0], 0.0),
        # S8 East wave & ramp piers (Y_S8 = 54 -> 46)
        ('Pier_S8_1', [250.0, 43.0, 0.0], 0.0),
        ('Pier_S8_2', [328.0, 40.0, 0.0], 0.0),
        ('Pier_S8_3', [420.0, 39.0, 0.0], 0.0),
    ]
    for pname, ppos, pturn in pier_spots:
        props.append(
            {
                'name': pname,
                'def': 'viaduct_t_pier',
                'position': ppos,
                'turn': pturn,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 10. RAILWAY SIGNAL GANTRIES (dispatch gateways across all 3 levels!)
    # -------------------------------------------------------------------------
    signal_spots = [
        ('Signal_1F_North', [0.0, -0.7, 36.0], 0.0),
        ('Signal_2F_West', [-34.0, 37.4, 0.0], 90.0),
        ('Signal_3F_West', [-42.0, 75.4, 0.0], 90.0),
        ('Signal_Terminus', [405.0, 46.0, 0.0], 90.0),
    ]
    for sname, spos, sturn in signal_spots:
        props.append(
            {
                'name': sname,
                'def': 'signal_gantry',
                'position': spos,
                'turn': sturn,
                'collision': 'none',
                'clearance': 'check',
            }
        )

    # -------------------------------------------------------------------------
    # 11. EAST TERMINUS STATION CANOPY (well before Finish Balloon at x=458.76!)
    # -------------------------------------------------------------------------
    props.append(
        {
            'name': 'Terminus_Canopy',
            'def': 'terminus_canopy',
            'position': [418.0, 46.0, 0.0],
            'turn': 0.0,
            'collision': 'none',
            'clearance': 'check',
        }
    )

    # -------------------------------------------------------------------------
    # 12. ANIMATED VIRTOOLS 2.1 TRAIN TIMETABLE SPECS (for animate_trains.py)
    # -------------------------------------------------------------------------
    animated_trains = [
        {
            'object_name': 'Train_Line1_NS',
            'script_name': 'Train_Line1_NS Shuttle',
            'start': [-17.5, -0.35, -92.0],
            'station': [-17.5, -0.35, 0.0],
            'end': [-17.5, -0.35, 92.0],
            'cruise_speed': 28.0,
            'accel_dist': 20.0,
            'station_dwell_ms': 3200.0,
            'end_dwell_ms': 1600.0,
            'initial_delay_ms': 0.0,
        },
        {
            'object_name': 'Train_Express_3F',
            'script_name': 'Train_Express_3F Shuttle',
            'start': [-55.0, 75.7, 16.5],
            'station': [0.0, 75.7, 16.5],
            'end': [125.0, 75.7, 16.5],
            'cruise_speed': 34.0,
            'accel_dist': 20.0,
            'station_dwell_ms': 2800.0,
            'end_dwell_ms': 1500.0,
            'initial_delay_ms': 1800.0,
        },
    ]

    return prop_defs, props, animated_trains
