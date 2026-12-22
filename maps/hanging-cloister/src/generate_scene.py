#!/usr/bin/env python3
"""Generate maps/hanging-cloister/src/scene.json for Hanging Cloister (btk.scene.v1, 0 custom scripts).

Extreme-difficulty, 8-sector, 4-tier interlocking miniature diorama ("Hakoniwa") built with
pure vanilla Virtools 2.1 / stock Ballance physics (behaviors == 0):
  - Tier B1 (Y = -6..0): Twin-hole sculpted stone basin with raised diagonal stone ridge spine,
    multi-height ports, two-beat sequential broken wooden viaduct (gaps), and a steep Stone
    downhill braking hairpin leading into a crate-guarded Drawbridge and S-curve Twin Rails.
  - Tier 1F (Y = -2..+4): True dual-branch fork — Branch A (Wood climbing curved Twin Rails #2)
    vs Branch B (Stone outer endurance bastion with double P_Modul_26 Sacks + P_Box + Extra Life).
  - Tier 2F (Y = +4..+15): Atrium Cross-Cut #2 cutting directly over the B1 Twin-Hole Basin via
    Double Tilting Slabs (P_Modul_41) -> Seesaw (P_Modul_30) -> Nine Plates (P_Modul_29), followed
    by a banked S-curve wooden trough and an inverse-solved Wood jump directly over Sector 1's
    Start Plunge onto an asymmetrically tapered razor-narrow stone catwalk.
  - Tier 2.5F (Y = +12..+18): Gapped Stone balance beam + Atrium Cross-Cut #3 on Climbing Twin
    Rails #3 slicing perpendicularly RIGHT OVER Sector 4's Seesaw & the B1 Basin into a
    hole-pierced West Belfry platform.
  - Tier 3F (Y = +18..+28): Paper Wind-Chimney (+10 u lift) -> narrow banked Upper Eaves Sky-Ribbon
    with sky-gap -> Dual Mid-Air Wind-Fan Relay across a floating stepping island -> Final Narrow
    Paper Twin Rails #4 + Inverse-Solved Wind-Assisted Sky-Leap directly into the Finish Airship
    hovering over the heart of the sunken courtyard.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TOOLKIT_ROOT = HERE.parents[3] / "BallanceToolkit"
LEVEL_MATERIALS_PATH = TOOLKIT_ROOT / "data" / "level_materials.json"

# Retail Ballance alignment constants (matching BallanceToolkit/libs/route/include/btk/route/layout.hpp)
ROAD_ABOVE_MARKER = 1.26
START_OPENING = 7.39
CP_OPENING = 4.92
BALLOON_REACH = 22.08
BALLOON_BELOW_ROAD = 0.01
FIRST_RESET_ABOVE = 3.65
RESET_ABOVE = 3.33
FAN_BELOW = 0.35
SKY_BELOW = 180.0
RAIL_FLUSH_Y = 0.52  # ball center on gauge=3.8 r=0.35 rails sits ~0.10 u nestled below floor top
RAIL_EMBED = 0.80    # embed rail tips cleanly into entry/exit decks

STONE_FLOOR_GROUPS = ["Phys_Floors", "Sound_RollID_01", "Sound_HitID_01", "Shadow"]
WOOD_FLOOR_GROUPS = ["Phys_Floors", "Sound_RollID_02", "Sound_HitID_02", "Shadow"]
RAIL_GROUPS = ["Phys_FloorRails", "Sound_RollID_03", "Sound_HitID_03"]

ALL_GROUPS = [
    "PS_Levelstart",
    "PE_Levelende",
    "PC_Checkpoints",
    "PR_Resetpoints",
    "Phys_Floors",
    "Phys_FloorRails",
    "Phys_FloorStopper",
    "Shadow",
    "DepthTestCubes",
    "Sound_RollID_01",
    "Sound_HitID_01",
    "Sound_RollID_02",
    "Sound_HitID_02",
    "Sound_RollID_03",
    "Sound_HitID_03",
    "SkyLayer",
    "P_Trafo_Wood",
    "P_Trafo_Stone",
    "P_Trafo_Paper",
    "P_Modul_18",
    "P_Modul_25",
    "P_Modul_26",
    "P_Modul_29",
    "P_Modul_30",
    "P_Modul_41",
    "P_Box",
    "P_Extra_Point",
    "P_Extra_Life",
    "Sector_01",
    "Sector_02",
    "Sector_03",
    "Sector_04",
    "Sector_05",
    "Sector_06",
    "Sector_07",
    "Sector_08",
]

USED_MATERIALS = {
    "Columns_beige_fade",
    "Colums_beige",
    "Colums_blue",
    "Floor_Side",
    "Floor_Stopper_Wood",
    "Floor_Top_Boderless",
    "Floor_Top_Border",
    "Floor_Top_Checkpoint",
    "Floor_Top_Flat",
    "Floor_Top_Profile",
    "Floor_Top_ProfileFlat",
    "Floor_Trafo_Paper",
    "Floor_Trafo_Stone",
    "Floor_Trafo_Wood",
    "Floor_Wood",
    "Halfpipe_Wood",
    "Laterne_Glas",
    "Laterne_Metal",
    "Laterne_Schatten",
    "Laterne_Verlauf",
    "Modul18_Gitter",
    "Modul18_Top",
    "Rail",
    "SkyLayer",
    "TowerRoof",
    "TowerRoof_Brim",
    "Tower_Floor_Side",
    "Tower_Floor_Top_Flat",
}


def load_materials() -> list[dict[str, Any]]:
    data = json.loads(LEVEL_MATERIALS_PATH.read_text(encoding="utf-8"))
    mats = [m for m in data["materials"] if m["name"] in USED_MATERIALS]
    mats.sort(key=lambda m: m["name"])
    return mats


def turn_of(dx: float, dz: float) -> float:
    return round(math.degrees(math.atan2(-dz, dx)) % 360.0, 6)


def r3(x: float, y: float, z: float) -> list[float]:
    return [round(x, 4), round(y, 4), round(z, 4)]


def make_segments(ops: list[tuple]) -> tuple[list[dict[str, Any]], tuple[float, float, float, float]]:
    """Build tangential path.cpp segments and return (segments, (end_f, end_r, end_df, end_dr)).

    Positive arc angle turns +right (clockwise in XZ); negative turns -right (left).
    """
    f, r = 0.0, 0.0
    df, dr = 1.0, 0.0
    out: list[dict[str, Any]] = []
    for op in ops:
        if op[0] == "line":
            dist = float(op[1])
            f += df * dist
            r += dr * dist
            out.append({"line": [round(f, 6), round(r, 6), 0.0]})
        elif op[0] == "arc":
            radius = float(op[1])
            angle_deg = float(op[2])
            sign = 1.0 if angle_deg > 0.0 else -1.0
            cf = f + sign * (-dr) * radius
            cr = r + sign * df * radius
            rad = math.radians(angle_deg)
            c, s = math.cos(rad), math.sin(rad)
            vf, vr = f - cf, r - cr
            f = cf + vf * c - vr * s
            r = cr + vf * s + vr * c
            df, dr = df * c - dr * s, df * s + dr * c
            out.append({"arc": {"radius": radius, "angle": angle_deg}})
        else:
            raise ValueError(f"Unknown segment op: {op}")
    return out, (f, r, df, dr)


def sweep_end_world(origin: list[float], yaw_deg: float, ops: list[tuple], dy: float = 0.0) -> tuple[float, float, float, float]:
    """Compute world (x, y, z, end_yaw_deg) matching scene_tracks.cpp:
    forward = (cos(yaw), -sin(yaw)), +right_local = (dz, -dx) = (-sin(yaw), -cos(yaw)).
    Hence positive arc angle turns CCW (+yaw, left in XZ); negative turns CW (-yaw, right in XZ).
    """
    _, (ef, er, edf, edr) = make_segments(ops)
    yr = math.radians(yaw_deg)
    fx, fz = math.cos(yr), -math.sin(yr)
    rx, rz = fz, -fx
    wx = origin[0] + fx * ef + rx * er
    wz = origin[2] + fz * ef + rz * er
    wdf = fx * edf + rx * edr
    wdz = fz * edf + rz * edr
    return (round(wx, 4), round(origin[1] + dy, 4), round(wz, 4), turn_of(wdf, wdz))


class SceneBuilder:
    def __init__(self) -> None:
        self.meshes: dict[str, Any] = {}
        self.objects: list[dict[str, Any]] = []
        self.counts: dict[str, int] = {}

    def next_name(self, prefix: str) -> str:
        n = self.counts.get(prefix, 0) + 1
        self.counts[prefix] = n
        return f"{prefix}_{n:02d}"

    def add_mesh(self, filename: str, spec: dict[str, Any]) -> str:
        if filename in self.meshes:
            raise ValueError(f"Duplicate mesh filename: {filename}")
        self.meshes[filename] = spec
        return filename

    def ensure_element_mesh(self, element_name: str, *, underside: bool = False) -> str:
        fname = f"{element_name}_under.obj" if underside else f"{element_name}.obj"
        if fname not in self.meshes:
            spec: dict[str, Any] = {"element": f"{element_name}.obj"}
            if underside:
                spec["underside"] = True
            self.meshes[fname] = spec
        return fname

    def add_obj(
        self,
        name: str,
        mesh_file: str,
        pos: list[float] | None = None,
        yaw: float = 0.0,
        groups: list[str] | None = None,
        visible: bool = True,
    ) -> None:
        obj: dict[str, Any] = {
            "name": name,
            "class": "CK3dObject",
            "mesh": {"obj": mesh_file},
            "visible": visible,
        }
        if groups is not None:
            obj["groups"] = list(groups)
        tr: dict[str, Any] = {"position": pos if pos is not None else [0.0, 0.0, 0.0]}
        if abs(yaw % 360.0) > 1e-6:
            tr["rotation_euler_deg"] = [0.0, round(yaw % 360.0, 4), 0.0]
        obj["transform"] = tr
        self.objects.append(obj)

    def add_floor_obj(
        self,
        name: str,
        mesh_file: str,
        paving: str = "stone",
        pos: list[float] | None = None,
        yaw: float = 0.0,
    ) -> None:
        base = WOOD_FLOOR_GROUPS if paving == "wood" else STONE_FLOOR_GROUPS
        self.add_obj(name, mesh_file, pos=pos, yaw=yaw, groups=list(base), visible=True)

    def add_rail_obj(self, name: str, mesh_file: str) -> None:
        self.add_obj(name, mesh_file, groups=list(RAIL_GROUPS), visible=True)

    def add_element(
        self,
        kind: str,
        sector: int | None,
        pos: list[float],
        yaw: float = 0.0,
        *,
        groups: list[str] | None = None,
        name: str | None = None,
    ) -> str:
        mesh_file = self.ensure_element_mesh(kind)
        obj_name = name or self.next_name(kind)
        if groups is None:
            groups = [kind] + ([f"Sector_{sector:02d}"] if sector is not None else [])
        self.add_obj(obj_name, mesh_file, pos=pos, yaw=yaw, groups=groups, visible=True)
        return obj_name

    def add_start_pad(self, x: float, y: float, z: float, dx: float, dz: float) -> None:
        yaw = turn_of(dx, dz)
        my = y - ROAD_ABOVE_MARKER
        pad_mesh = self.ensure_element_mesh("Floor_Start")
        under_mesh = self.ensure_element_mesh("Floor_Start", underside=True)
        self.add_floor_obj("A01_Floor_01", pad_mesh, paving="stone", pos=r3(x, my, z), yaw=yaw)
        self.add_obj("A01_Floor_01_Under", under_mesh, pos=r3(x, my, z), yaw=yaw, groups=[], visible=True)
        self.add_element("PS_FourFlames", None, r3(x, my, z), yaw=yaw - 90.0, groups=["PS_Levelstart"])
        self.add_element(
            "PR_Resetpoint",
            None,
            r3(x, my + FIRST_RESET_ABOVE, z),
            yaw=yaw + 180.0,
            groups=["PR_Resetpoints"],
        )

    def add_checkpoint(self, cp_index: int, x: float, y: float, z: float, dx: float, dz: float) -> None:
        yaw = turn_of(dx, dz)
        my = y - ROAD_ABOVE_MARKER
        sector = cp_index + 1
        pad_mesh = self.ensure_element_mesh("Floor_Checkpoint")
        under_mesh = self.ensure_element_mesh("Floor_Checkpoint", underside=True)
        pad_name = f"A{sector:02d}_Floor_01"
        self.add_floor_obj(pad_name, pad_mesh, paving="stone", pos=r3(x, my, z), yaw=yaw)
        self.add_obj(f"{pad_name}_Under", under_mesh, pos=r3(x, my, z), yaw=yaw, groups=[], visible=True)
        self.add_element("PC_TwoFlames", None, r3(x, my, z), yaw=yaw, groups=["PC_Checkpoints"])
        self.add_element(
            "PR_Resetpoint",
            None,
            r3(x, my + RESET_ABOVE, z),
            yaw=yaw + 180.0,
            groups=["PR_Resetpoints"],
        )

    def add_fan(self, sector: int, x: float, floor_y: float, z: float, suffix: str) -> None:
        fy = floor_y - FAN_BELOW
        housing_mesh = self.ensure_element_mesh("Floor_Modul_18")
        self.add_floor_obj(f"A{sector:02d}_Floor_Modul_18_{suffix}", housing_mesh, paving="stone", pos=r3(x, fy, z))
        self.add_element("P_Modul_18", sector, r3(x, fy, z), yaw=0.0)

    def add_trafo(self, kind: str, sector: int, x: float, floor_y: float, z: float, yaw: float = 0.0) -> None:
        self.add_element(f"P_Trafo_{kind}", sector, r3(x, floor_y + 0.1, z), yaw=yaw)

    def add_point(self, sector: int, x: float, floor_y: float, z: float) -> None:
        self.add_element("P_Extra_Point", sector, r3(x, floor_y + 2.5, z), yaw=0.0)

    def add_life(self, sector: int, x: float, floor_y: float, z: float) -> None:
        self.add_element("P_Extra_Life", sector, r3(x, floor_y + 2.56, z), yaw=0.0)

    def add_box(self, sector: int, x: float, floor_y: float, z: float, yaw: float = 0.0) -> None:
        self.add_element("P_Box", sector, r3(x, floor_y + 2.5, z), yaw=yaw)

    def add_sack(self, sector: int, x: float, floor_y: float, z: float, yaw: float = 0.0) -> None:
        self.add_element("P_Modul_26", sector, r3(x, floor_y + 2.68, z), yaw=yaw)

    def add_drawbridge(self, sector: int, entry_x: float, floor_y: float, entry_z: float, dx: float, dz: float, suffix: str = "01") -> None:
        """Span 20.0 u forward along (dx, dz); hinge block sits +5.0 u from entry."""
        myaw = turn_of(-dx, -dz)
        mx = entry_x + dx * 5.0
        mz = entry_z + dz * 5.0
        fm25 = self.ensure_element_mesh("Floor_Modul_25")
        fm25_u = self.ensure_element_mesh("Floor_Modul_25", underside=True)
        fs25 = self.ensure_element_mesh("Floor_Stopper_25")
        self.add_floor_obj(f"A{sector:02d}_Floor_Modul_25_{suffix}", fm25, paving="stone", pos=r3(mx, floor_y, mz), yaw=myaw)
        self.add_obj(f"A{sector:02d}_Floor_Modul_25_{suffix}_Under", fm25_u, pos=r3(mx, floor_y, mz), yaw=myaw, groups=[], visible=True)
        self.add_obj(f"A{sector:02d}_Floor_Stopper_25_{suffix}", fs25, pos=r3(mx, floor_y, mz), yaw=myaw, groups=["Phys_FloorStopper"], visible=True)
        self.add_element("P_Modul_25", sector, r3(mx, floor_y, mz), yaw=myaw)

    def add_seesaw(self, sector: int, entry_x: float, floor_y: float, entry_z: float, dx: float, dz: float, suffix: str = "01") -> None:
        """Span 14.8 u forward along (dx, dz); pivot sits +7.4 u from entry."""
        myaw = turn_of(dx, dz)
        mx = entry_x + dx * 7.4
        mz = entry_z + dz * 7.4
        fs30 = self.ensure_element_mesh("Floor_Stopper_30")
        self.add_obj(f"A{sector:02d}_Floor_Stopper_30_{suffix}", fs30, pos=r3(mx, floor_y - 0.50, mz), yaw=myaw, groups=["Phys_FloorStopper"], visible=True)
        self.add_element("P_Modul_30", sector, r3(mx, floor_y - 0.50, mz), yaw=myaw)

    def add_plates(self, sector: int, entry_x: float, floor_y: float, entry_z: float, dx: float, dz: float) -> None:
        """Span 15.33 u forward along (dx, dz); anchor sits +6.87 u from entry."""
        myaw = turn_of(dx, dz)
        mx = entry_x + dx * 6.87
        mz = entry_z + dz * 6.87
        self.add_element("P_Modul_29", sector, r3(mx, floor_y - 0.17, mz), yaw=myaw)

    def add_tilting_slabs(self, sector: int, entry_x: float, floor_y: float, entry_z: float, dx: float, dz: float, count: int = 2) -> None:
        """Span (6*count + 1) u forward along (dx, dz); slabs at +3.5 + 6*k."""
        myaw = turn_of(-dx, -dz)
        for k in range(count):
            off = 3.5 + 6.0 * k
            mx = entry_x + dx * off
            mz = entry_z + dz * off
            self.add_element("P_Modul_41", sector, r3(mx, floor_y, mz), yaw=myaw)


def build_scene() -> dict[str, Any]:
    sb = SceneBuilder()

    # =========================================================================
    # SECTOR 1 (Wood, Tier B1): Start Plunge -> Twin-Hole Sculpted Stone Basin
    #                           with Raised Diagonal Spine -> Two-Beat Broken
    #                           Wooden Viaduct (gaps) -> East Corner -> CP1
    # =========================================================================
    # Start Pad at (-56, 3.0, 0), heading +X (canonical yaw = 0). Opening at x = -48.61.
    sb.add_start_pad(-56.0, 3.0, 0.0, 1.0, 0.0)

    # Steep Entry Plunge (-48.61 -> -21.0, y: 3.0 -> 0.0, width 4.6).
    # Sector 5's Over-Gate Jump will fly directly OVER this plunge at x = -35, y = +13!
    sb.add_mesh(
        "s1_entry.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.6,
                "depth": 5.0,
                "step": 1.5,
                "smooth": True,
                "origin": [-48.61, 3.0, 0.0],
                "yaw": 0.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, -3.0, 0.0]],
                "segments": [{"line": [27.61, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A01_EntryPlunge", "s1_entry.obj", paving="stone")

    # Two-Beat Sequential Broken Wooden Viaduct (x = 21 -> 47, y: 0 -> -4.2, narrowing 5.0 -> 4.0).
    # Two interior sky-gaps: 3.90 u (x=28.8..32.7) and 4.16 u (x=37.9..42.06) separated by a 5.2 u floating island!
    # Steep one-way drop (-4.2 u) prevents backtracking out of Sector 2.
    sb.add_mesh(
        "s1_broken_viaduct.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 5.0], [0.25, 4.4], [0.78, 4.4], [1.0, 5.0]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [21.0, 0.0, 0.0],
                "yaw": 0.0,
                "elevation": [[0.0, 0.0, 0.0], [0.28, -0.8, 0.0], [0.65, -1.6, 0.0], [0.81, -4.2, 0.0], [1.0, -4.2, 0.0]],
                "gaps": [[0.30, 0.45], [0.65, 0.81]],
                "segments": [{"line": [26.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A01_BrokenViaduct", "s1_broken_viaduct.obj", paving="wood")
    sb.add_point(1, 35.3, -2.1, 0.0)  # Floating mid-island reward between the two gaps!

    # Elevated North Bonus Spur off the Bowl (x = -6.0, y = +1.4, narrow 3.4 u stone lip -> Extra Life!)
    # Offset west of x=+3 so it stays completely clear of A04_AtriumClimb above.
    sb.add_mesh(
        "s1_north_spur.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 3.4,
                "depth": 5.0,
                "step": 1.5,
                "smooth": True,
                "origin": [-6.0, 1.4, -21.0],
                "yaw": 90.0,
                "segments": [{"line": [6.5, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A01_NorthBonusSpur", "s1_north_spur.obj", paving="stone")
    sb.add_point(1, -6.0, 1.4, -23.5)
    sb.add_life(1, -6.0, 1.4, -26.5)

    # Centerpiece Tier-B1 Sculpted Twin-Hole Stone Basin (Octagon R=21):
    # Deep concave bowl (depth 3.0) bisected by a raised diagonal stone ridge spine (negative-depth trough!)
    # with TWO eccentric abyssal openings flanking the spine and 3 ports at 2 elevations.
    sb.add_mesh(
        "s1_bowl.obj",
        {
            "platform": {
                "outline": [
                    [-11.0, -21.0],
                    [11.0, -21.0],
                    [21.0, -11.0],
                    [21.0, 11.0],
                    [11.0, 21.0],
                    [-11.0, 21.0],
                    [-21.0, 11.0],
                    [-21.0, -11.0],
                ],
                "height": 0.0,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
                "uv": "port",
                "smooth": True,
                "port_blend": 5.5,
                "openings": [
                    {"ellipse": [-5.5, -5.5, 4.4, 4.4]},
                    {"ellipse": [6.0, 5.5, 4.2, 4.2]},
                ],
                "ports": [
                    {"end": "s1_entry.obj"},
                    {"start": "s1_broken_viaduct.obj"},
                    {"start": "s1_north_spur.obj"},
                ],
                "surface": {
                    "step": 2.0,
                    "features": [
                        {"bowl": {"center": [0.0, 0.0], "radius": 19.5, "depth": 3.0, "profile": "smooth"}},
                        {"trough": {"from": [-12.0, 12.0], "to": [12.0, -12.0], "width": 7.5, "depth": -1.6}},
                    ],
                },
            }
        },
    )
    sb.add_floor_obj("A01_AbyssalBowl", "s1_bowl.obj", paving="stone")
    sb.add_point(1, -35.0, 1.5, 0.0)
    sb.add_point(1, -1.5, -1.0, 2.5)
    sb.add_point(1, 10.0, -1.2, -5.0)

    # East Catch Terrace turning 90 deg South into CP1 (x in [47, 57], z in [-5, +5], y = -4.2).
    sb.add_mesh(
        "s1_to_cp1.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.8,
                "depth": 5.0,
                "step": 1.5,
                "origin": [52.0, -4.2, 5.0],
                "yaw": 270.0,
                "segments": [{"line": [1.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A01_ToCP1", "s1_to_cp1.obj", paving="stone")

    sb.add_mesh(
        "s1_east_corner.obj",
        {
            "platform": {
                "outline": [[47.0, -5.0], [57.0, -5.0], [57.0, 5.0], [47.0, 5.0]],
                "height": -4.2,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
                "uv": "port",
                "ports": [{"end": "s1_broken_viaduct.obj"}, {"start": "s1_to_cp1.obj"}],
            }
        },
    )
    sb.add_floor_obj("A01_EastCorner", "s1_east_corner.obj", paving="stone")

    # =========================================================================
    # SECTOR 2 (Stone, Tier 1F): CP1 -> Stone Trafo -> Steep Downhill Braking
    #                            Hairpin -> Crate-Guarded Drawbridge (P_Modul_25)
    #                            -> Climbing S-Curve Twin Rails #1 -> CP2
    # =========================================================================
    # CP1 at (52.0, -4.2, 10.92), heading +Z (yaw 270). Exit at z = 15.84.
    sb.add_checkpoint(1, 52.0, -4.2, 10.92, 0.0, 1.0)

    # Steep Stone Downhill Braking Hairpin: (52, -4.2, 15.84) heading +Z -> (36, -7.2, 38.0) heading -X.
    # Drops -3.0 u straight into an R=11 bend — Stone smashes the hanging Sack and must control downhill speed around the apex!
    s2_ops = [("line", 11.16), ("arc", 11.0, -90.0), ("line", 5.0)]
    s2_segs, _ = make_segments(s2_ops)
    s2_end = sweep_end_world([52.0, -4.2, 15.84], 270.0, s2_ops, dy=-3.0)
    assert abs(s2_end[0] - 36.0) < 1e-3 and abs(s2_end[2] - 38.0) < 1e-3, s2_end
    sb.add_mesh(
        "s2_hairpin.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": [[0.0, 5.2], [0.40, 5.6], [0.78, 5.4], [1.0, 4.8]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [52.0, -4.2, 15.84],
                "yaw": 270.0,
                "elevation": [[0.0, 0.0, 0.0], [0.25, 0.0, 0.0], [0.75, -3.0, 0.0], [1.0, -3.0, 0.0]],
                "segments": s2_segs,
            }
        },
    )
    sb.add_floor_obj("A02_StoneHairpin", "s2_hairpin.obj", paving="stone")
    sb.add_trafo("Stone", 2, 52.0, -4.2, 19.2, yaw=270.0)
    # Heavy hanging Sack on the flat straight before the drop — Stone bulldozes straight through and then brakes into the hairpin!
    sb.add_sack(2, 52.0, -4.2, 23.5, yaw=90.0)
    sb.add_point(2, 48.5, -6.0, 34.5)

    # Stock Drawbridge (P_Modul_25) spanning x = 36.0 -> 16.0 at y = -7.2, z = 38.0, heading -X.
    sb.add_drawbridge(2, 36.0, -7.2, 38.0, -1.0, 0.0, suffix="01")

    # Post-drawbridge ramp climbing gently (-7.2 -> -6.4) to feed Twin Rails #1.
    sb.add_mesh(
        "s2_post_draw.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.4,
                "depth": 5.0,
                "step": 1.5,
                "smooth": True,
                "origin": [16.0, -7.2, 38.0],
                "yaw": 180.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 0.8, 0.0]],
                "segments": [{"line": [6.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A02_PostDraw", "s2_post_draw.obj", paving="stone")

    # Climbing S-Curve Twin Rails #1 (Phys_FloorRails): x = 10.0 -> -11.0, curving slightly SOUTH (z: 38.0 -> 42.34)
    # so CP2 stays far from the B1 Bowl rim (no shortcut jumps!). Climbs -6.4 -> -3.8 (+2.6 u)!
    s2r_ops = [("line", 2.8), ("arc", 12.0, 35.0), ("arc", 12.0, -35.0), ("line", 6.0342)]
    s2r_segs, _ = make_segments(s2r_ops)
    s2r_end = sweep_end_world([10.8, -6.4 + RAIL_FLUSH_Y, 38.0], 180.0, s2r_ops, dy=2.6)
    s2_rail_exit_x = round(s2r_end[0] + RAIL_EMBED, 4)  # -11.0
    s2_rail_exit_z = round(s2r_end[2], 4)               # 42.3404
    assert abs(s2_rail_exit_x - (-11.0)) < 1e-2, s2r_end
    sb.add_mesh(
        "s2_rails_1.obj",
        {
            "sweep": {
                "kind": "rail",
                "gauge": 3.8,
                "radius": 0.35,
                "step": 0.8,
                "origin": [10.8, -6.4 + RAIL_FLUSH_Y, 38.0],
                "yaw": 180.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 2.6, 0.0]],
                "segments": s2r_segs,
            }
        },
    )
    sb.add_rail_obj("A02_TwinRails1", "s2_rails_1.obj")
    sb.add_point(2, 0.0, -4.8, 40.2)

    # Disembark ramp into CP2: (-11.0, -3.8, 42.34) -> (-17.08, -3.2, 42.34)
    sb.add_mesh(
        "s2_to_cp2.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.6,
                "depth": 5.0,
                "step": 1.5,
                "smooth": True,
                "origin": [s2_rail_exit_x, -3.8, s2_rail_exit_z],
                "yaw": 180.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 0.6, 0.0]],
                "segments": [{"line": [6.08, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A02_ToCP2", "s2_to_cp2.obj", paving="stone")

    # =========================================================================
    # SECTOR 3 (Dual-Branch Extreme Fork, Tier 1F):
    #   Branch A (Wood Inner Precision): Narrow Funnel -> Climbing Curved Twin Rails #2
    #   Branch B (Stone Outer Endurance): Double P_Modul_26 Sacks + P_Box + Extra Life
    # =========================================================================
    # CP2 at (-22.0, -3.2, 42.34), heading -X (yaw 180). Exit at x = -26.92.
    sb.add_checkpoint(2, -22.0, -3.2, s2_rail_exit_z, -1.0, 0.0)

    sb.add_mesh(
        "s3_cp2_out.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.6,
                "depth": 5.0,
                "step": 1.5,
                "origin": [-26.92, -3.2, s2_rail_exit_z],
                "yaw": 180.0,
                "segments": [{"line": [3.08, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A03_CP2Out", "s3_cp2_out.obj", paving="stone")

    # Branch A (Inner Wood Precision): flared funnel mouth (-36, -3.2, 35.0 -> 30.0, width 6.4 -> 3.8)
    # tapering cleanly onto Climbing S-Weave Twin Rails #2 hovering right beside the B1 Twin-Hole Bowl!
    sb.add_mesh(
        "s3_inner_in.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 6.4], [1.0, 3.8]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-36.0, -3.2, 35.0],
                "yaw": 90.0,
                "segments": [{"line": [5.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A03_InnerRailEntry", "s3_inner_in.obj", paving="wood")

    # Climbing Twin Rails #2: (-36, 30.8) heading -Z -> S-weave inward toward B1 Bowl -> (-36, -20.0)
    # Rise: -3.2 -> +3.7 (+6.9 u over ~52 u = 13.2% grade, thrilling & clean for Wood ball!)
    s3r_ops = [("line", 10.8), ("arc", 14.0, -30.0), ("arc", 14.0, 60.0), ("arc", 14.0, -30.0), ("line", 12.0)]
    s3r_segs, _ = make_segments(s3r_ops)
    s3r_end = sweep_end_world([-36.0, -3.2 + RAIL_FLUSH_Y, 30.8], 90.0, s3r_ops, dy=6.9)
    s3r_exit_x = round(s3r_end[0], 4)
    s3r_exit_z = round(s3r_end[2] + RAIL_EMBED, 4)
    sb.add_mesh(
        "s3_inner_rails.obj",
        {
            "sweep": {
                "kind": "rail",
                "gauge": 3.8,
                "radius": 0.35,
                "step": 0.8,
                "origin": [-36.0, -3.2 + RAIL_FLUSH_Y, 30.8],
                "yaw": 90.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 6.9, 0.0]],
                "segments": s3r_segs,
            }
        },
    )
    sb.add_rail_obj("A03_InnerTwinRails2", "s3_inner_rails.obj")
    sb.add_point(3, -32.5, 0.5, 4.0)

    # Short disembark ramp from Twin Rails #2 (y = +3.7 -> +4.5) into NW Merge Terrace (z = -24.0).
    s3_out_len = round(s3r_exit_z - (-24.0), 4)
    assert s3_out_len > 2.0, (s3r_exit_x, s3r_exit_z, s3_out_len)
    sb.add_mesh(
        "s3_inner_out.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 3.8], [1.0, 4.6]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [s3r_exit_x, 3.7, s3r_exit_z],
                "yaw": 90.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 0.8, 0.0]],
                "segments": [{"line": [s3_out_len, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A03_InnerRailExit", "s3_inner_out.obj", paving="wood")

    # Branch B (Outer Stone Endurance Bastion): (-44, -3.2, 46.0) heading -X -> (-44, +4.5, -34.0) heading +X.
    # Climbs +7.7 u over ~102 u (7.5% grade) with 2 P_Modul_26 Sacks + P_Box + Extra Life!
    s3b_ops = [("arc", 10.0, -90.0), ("line", 60.0), ("arc", 10.0, -90.0)]
    s3b_segs, _ = make_segments(s3b_ops)
    s3b_end = sweep_end_world([-44.0, -3.2, 46.0], 180.0, s3b_ops, dy=7.7)
    assert abs(s3b_end[0] - (-44.0)) < 1e-3 and abs(s3b_end[2] - (-34.0)) < 1e-3, s3b_end
    sb.add_mesh(
        "s3_outer_stone.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 5.0,
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-44.0, -3.2, 46.0],
                "yaw": 180.0,
                "elevation": [[0.0, 0.0, 0.0], [0.78, 7.7, 0.0], [1.0, 7.7, 0.0]],
                "segments": s3b_segs,
            }
        },
    )
    sb.add_floor_obj("A03_OuterStoneBastion", "s3_outer_stone.obj", paving="stone")
    # Two Stone-pushable Sacks + Crate guarding the Outer Bastion Extra Life!
    sb.add_sack(3, -54.0, 1.0, 12.0, yaw=270.0)
    sb.add_sack(3, -54.0, 2.8, -5.0, yaw=90.0)
    sb.add_box(3, -54.0, 4.5, -18.0, yaw=0.0)
    sb.add_life(3, -54.0, 4.5, -23.0)
    sb.add_point(3, -54.0, 2.0, 3.0)

    # Fork Plaza (x in [-44, -30], z in [35, 51], y = -3.2)
    sb.add_mesh(
        "s3_fork_plaza.obj",
        {
            "platform": {
                "outline": [[-44.0, 35.0], [-30.0, 35.0], [-30.0, 51.0], [-44.0, 51.0]],
                "height": -3.2,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
                "uv": "port",
                "ports": [
                    {"end": "s3_cp2_out.obj"},
                    {"start": "s3_inner_in.obj"},
                    {"start": "s3_outer_stone.obj"},
                ],
            }
        },
    )
    sb.add_floor_obj("A03_ForkPlaza", "s3_fork_plaza.obj", paving="stone")
    sb.add_trafo("Wood", 3, -36.0, -3.2, 38.8, yaw=90.0)  # For Branch A Twin Rails!

    # Merge Terrace exit east into CP3 at (-26.0, 4.5, -31.0), heading +X (entry at -30.92).
    sb.add_mesh(
        "s3_to_cp3.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.8,
                "depth": 5.0,
                "step": 1.5,
                "origin": [-32.0, 4.5, -31.0],
                "yaw": 0.0,
                "segments": [{"line": [1.08, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A03_ToCP3", "s3_to_cp3.obj", paving="stone")

    # NW Merge Terrace (x in [-44, -32], z in [-39, -24], y = +4.5; clears A05_TaperedCatwalk at y=14.4 by 9.9 u!)
    sb.add_mesh(
        "s3_merge_plaza.obj",
        {
            "platform": {
                "outline": [[-44.0, -39.0], [-32.0, -39.0], [-32.0, -24.0], [-44.0, -24.0]],
                "height": 4.5,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
                "uv": "port",
                "ports": [
                    {"end": "s3_inner_out.obj"},
                    {"end": "s3_outer_stone.obj"},
                    {"start": "s3_to_cp3.obj"},
                ],
            }
        },
    )
    sb.add_floor_obj("A03_MergePlaza", "s3_merge_plaza.obj", paving="stone")

    # =========================================================================
    # SECTOR 4 (Wood, Tier 2F — ATRIUM CROSS-CUT #2):
    #   CP3 -> Climb to Y=+10 -> Double Tilting Slabs (P_Modul_41) -> Mid Pier ->
    #   Seesaw (P_Modul_30) -> Nine Plates (P_Modul_29) DIRECTLY OVER THE B1 BOWL! -> CP4
    # =========================================================================
    # CP3 at (-26.0, 4.5, -31.0), heading +X (yaw 0). Exit at x = -21.08.
    sb.add_checkpoint(3, -26.0, 4.5, -31.0, 1.0, 0.0)

    # Smooth curved wooden climb from (-21.08, 4.5, -31.0) turning right (+Z) onto x = +3.0, z = -21.0 at Y = +10.0!
    # 29.8 u run for +5.5 u rise (~18.5% grade) so Wood climbs straight down the centerline without zig-zagging!
    s4c_ops = [("line", 14.08), ("arc", 10.0, -90.0)]
    s4c_segs, _ = make_segments(s4c_ops)
    s4c_end = sweep_end_world([-21.08, 4.5, -31.0], 0.0, s4c_ops, dy=5.5)
    assert abs(s4c_end[0] - 3.0) < 1e-3 and abs(s4c_end[2] - (-21.0)) < 1e-3, s4c_end
    sb.add_mesh(
        "s4_climb.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 5.2], [0.45, 5.8], [0.80, 5.6], [1.0, 4.6]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-21.08, 4.5, -31.0],
                "yaw": 0.0,
                "elevation": [[0.0, 0.0, 0.0], [0.14, 0.0, 0.0], [0.92, 5.5, 0.0], [1.0, 5.5, 0.0]],
                "segments": s4c_segs,
            }
        },
    )
    sb.add_floor_obj("A04_AtriumClimb", "s4_climb.obj", paving="wood")
    # Ensures Wood ball even if player took the Stone Outer Bastion in Sector 3!
    sb.add_trafo("Wood", 4, -18.5, 4.5, -31.0, yaw=0.0)
    sb.add_point(4, 0.0, 8.8, -28.0)

    # ATRIUM CROSS-CUT #2 (x = 3.0, y = 10.0, heading +Z, z = -21.0 -> +31.13):
    # 1. Double Tilting Slabs (P_Modul_41 x2): z = -21.0 -> -8.0 (13.0 u)
    sb.add_tilting_slabs(4, 3.0, 10.0, -21.0, 0.0, 1.0, count=2)
    sb.add_point(4, 3.0, 10.0, -14.5)

    # 2. Central Floating Catch Pier (z = -8.0 -> -3.0, 5.0 u, width 4.2, right over B1 Bowl!)
    sb.add_mesh(
        "s4_mid_pier.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.2,
                "depth": 5.0,
                "step": 1.0,
                "origin": [3.0, 10.0, -8.0],
                "yaw": 270.0,
                "segments": [{"line": [5.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A04_MidAtriumPier", "s4_mid_pier.obj", paving="stone")

    # 3. Stock Wooden Seesaw (P_Modul_30): z = -3.0 -> +11.8 (14.8 u)
    sb.add_seesaw(4, 3.0, 10.0, -3.0, 0.0, 1.0, suffix="01")

    # 4. Seesaw-to-Plates Pier (z = +11.8 -> +15.8, 4.0 u, width 4.2)
    sb.add_mesh(
        "s4_seesaw_out.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.2,
                "depth": 5.0,
                "step": 1.0,
                "origin": [3.0, 10.0, 11.8],
                "yaw": 270.0,
                "segments": [{"line": [4.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A04_SeesawOutPier", "s4_seesaw_out.obj", paving="stone")

    # 5. Stock Nine-Plates Rope Bridge (P_Modul_29): z = +15.8 -> +31.13 (15.33 u)
    sb.add_plates(4, 3.0, 10.0, 15.8, 0.0, 1.0)
    sb.add_point(4, 3.0, 10.0, 23.5)

    # Straight exit deck dead-ahead from Nine Plates (x=3, z=31.13 -> 35.21) straight into CP4 at (3.0, 10.0, 40.13)!
    # Keeps Nine Plates sightline & ball trajectory 100% centered straight ahead into CP4's twin flames.
    sb.add_mesh(
        "s4_to_cp4.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 5.2,
                "depth": 5.0,
                "step": 1.0,
                "origin": [3.0, 10.0, 31.13],
                "yaw": 270.0,
                "segments": [{"line": [4.08, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A04_ToCP4", "s4_to_cp4.obj", paving="stone")

    # =========================================================================
    # SECTOR 5 (Wood, Tier 2F): CP4 -> Banked S-Curve Wooden Trough ->
    #                           Inverse-Solved Over-Gate Jump (flies OVER S1 Start Plunge!) ->
    #                           Asymmetric Tapered Razor Catwalk (edges) -> CP5
    # =========================================================================
    # CP4 at (3.0, 10.0, 40.13), heading +Z (yaw 270). Exit at z = 45.05.
    sb.add_checkpoint(4, 3.0, 10.0, 40.13, 0.0, 1.0)

    # Banked Wooden Trough wrapping SW around the courtyard from (3.0, 10.0, 45.05) heading +Z
    # to (-41.0, 16.4, 12.5) heading -Z (climbing to Y=+17.2 then diving gently to Y=+16.4 for launch!).
    # Placed at x=-41 (11 u west of A06_WestBelfry at x=-30) so it cannot be cheesed sideways onto Belfry!
    s5t_ops = [("arc", 8.0, -90.0), ("line", 26.0), ("arc", 10.0, -90.0), ("line", 30.55)]
    s5t_segs, _ = make_segments(s5t_ops)
    s5t_end = sweep_end_world([3.0, 10.0, 45.05], 270.0, s5t_ops, dy=6.4)
    assert abs(s5t_end[0] - (-41.0)) < 1e-3 and abs(s5t_end[2] - 12.5) < 1e-3, s5t_end
    sb.add_mesh(
        "s5_trough.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": 5.0,
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [3.0, 10.0, 45.05],
                "yaw": 270.0,
                "elevation": [[0.0, 0.0, 0.0], [0.72, 7.2, 0.0], [1.0, 6.4, 0.0]],
                "bank": [[0.0, 0.0], [0.15, -8.0], [0.45, -8.0], [0.68, 0.0], [1.0, 0.0]],
                "sections": [
                    [0.0, "flat"],
                    [0.10, {"trough": {"depth": 0.85, "segments": 8}}],
                    [0.85, {"trough": {"depth": 0.85, "segments": 8}}],
                    [1.0, "flat"],
                ],
                "segments": s5t_segs,
            }
        },
    )
    sb.add_floor_obj("A05_BankedTrough", "s5_trough.obj", paving="wood")
    sb.add_point(5, -41.0, 17.0, 28.0)

    # Signature Vertical Revisit Jump: flies perpendicular OVER Sector 1's Start Plunge (z=0, y=1.8) across a 7.0 u sky-gap!
    sb.add_mesh(
        "s5_overgate_jump.obj",
        {
            "jump": {
                "ball": "Wood",
                "from": "s5_trough.obj",
                "target": [-41.0, 14.4, -4.5],
                "length": 8.0,
                "entry_speed": 0.38,
                "max_grade": 0.24,
                "target_radius": 2.4,
                "paving": "wood",
                "smooth": True,
                "allow_balls": ["Wood"],
            }
        },
    )
    sb.add_floor_obj("A05_OverGateJump", "s5_overgate_jump.obj", paving="wood")

    # Asymmetric Tapered Stone Catwalk (edges): catches at 8.4 u wide, tapers razor-sharp to 3.4 u into an R=8 right bend!
    # Ends at (-21.0, 14.4, -38.0) — completely north of A04_AtriumClimb (z=-31) and 10.4 u above A03_MergePlaza (y=4.0)!
    s5c_ops = [("line", 27.5), ("arc", 8.0, -90.0), ("line", 12.0)]
    s5c_segs, _ = make_segments(s5c_ops)
    s5c_end = sweep_end_world([-41.0, 14.4, -2.5], 90.0, s5c_ops, dy=0.0)
    assert abs(s5c_end[0] - (-21.0)) < 1e-3 and abs(s5c_end[2] - (-38.0)) < 1e-3, s5c_end
    sb.add_mesh(
        "s5_catwalk.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "edges": [
                    [0.0, -4.2, 4.2],
                    [0.20, -4.2, 4.2],
                    [0.45, -1.7, 1.7],
                    [1.0, -1.7, 2.3],
                ],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-41.0, 14.4, -2.5],
                "yaw": 90.0,
                "segments": s5c_segs,
            }
        },
    )
    sb.add_floor_obj("A05_TaperedCatwalk", "s5_catwalk.obj", paving="stone")
    sb.add_point(5, -41.0, 14.4, -18.0)

    # =========================================================================
    # SECTOR 6 (Stone -> Wood, Tier 2.5F — ATRIUM CROSS-CUT #3):
    #   CP5 -> Stone Trafo -> Narrow Gapped Stone Beam (gaps + P_Box) ->
    #   East Climbing U-Turn -> Wood Trafo -> Climbing Twin Rails #3 SLICING
    #   PERPENDICULARLY OVER SECTOR 4'S SEESAW & B1 BOWL -> Hole-Pierced West Belfry -> CP6
    # =========================================================================
    # CP5 at (-16.08, 14.4, -38.0), heading +X (yaw 0). Exit at x = -11.16.
    sb.add_checkpoint(5, -16.08, 14.4, -38.0, 1.0, 0.0)

    # Narrow Gapped Momentum Beam (-11.16 -> +15.0, z = -38.0, y: 14.4 -> 12.8) with a crisp 2.62 u step-down sky-gap,
    # followed immediately by Stone Trafo + Sack smash on the climbing East U-Turn!
    sb.add_mesh(
        "s6_stone_beam.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 5.0,
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-11.16, 14.4, -38.0],
                "yaw": 0.0,
                "elevation": [[0.0, 0.0, 0.0], [0.42, -0.7, 0.0], [0.52, -1.6, 0.0], [1.0, -1.6, 0.0]],
                "gaps": [[0.42, 0.52]],
                "segments": [{"line": [26.16, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A06_StoneGapBeam", "s6_stone_beam.obj", paving="stone")
    sb.add_point(6, 1.4, 13.7, -38.0)
    sb.add_trafo("Stone", 6, 7.0, 12.8, -38.0, yaw=0.0)

    # East Climbing U-Turn: (15.0, 12.8, -38.0) heading +X -> (15.0, 16.4, +4.0) heading -X (+3.6 u climb = 6.7% grade).
    s6u_ops = [("arc", 10.0, -90.0), ("line", 22.0), ("arc", 10.0, -90.0)]
    s6u_segs, _ = make_segments(s6u_ops)
    s6u_end = sweep_end_world([15.0, 12.8, -38.0], 0.0, s6u_ops, dy=3.6)
    assert abs(s6u_end[0] - 15.0) < 1e-3 and abs(s6u_end[2] - 4.0) < 1e-3, s6u_end
    sb.add_mesh(
        "s6_east_uturn.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.6,
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [15.0, 12.8, -38.0],
                "yaw": 0.0,
                "elevation": [[0.0, 0.0, 0.0], [0.85, 3.6, 0.0], [1.0, 3.6, 0.0]],
                "segments": s6u_segs,
            }
        },
    )
    sb.add_floor_obj("A06_EastClimbUTurn", "s6_east_uturn.obj", paving="stone")
    sb.add_sack(6, 25.0, 14.6, -17.0, yaw=90.0)
    sb.add_point(6, 25.0, 14.6, -17.0)
    sb.add_trafo("Wood", 6, 19.0, 16.4, 4.0, yaw=180.0)

    # ATRIUM CROSS-CUT #3: Climbing Twin Rails #3 (Phys_FloorRails) slicing EAST -> WEST at z = +4.0
    # DIRECTLY OVER Sector 4's Seesaw (x=3, y=10 -> +7.5 u clearance!) AND the B1 Twin-Hole Bowl!
    # Spans x = 15.0 -> -20.0 (35.0 u + 1.6 u embed), rising y = 16.4 -> 18.6 (+2.2 u = 6.0% grade!).
    sb.add_mesh(
        "s6_sky_rails.obj",
        {
            "sweep": {
                "kind": "rail",
                "gauge": 3.8,
                "radius": 0.35,
                "step": 0.8,
                "origin": [15.8, 16.4 + RAIL_FLUSH_Y, 4.0],
                "yaw": 180.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, 2.2, 0.0]],
                "segments": [{"line": [36.6, 0.0, 0.0]}],
            }
        },
    )
    sb.add_rail_obj("A06_AtriumSkyRails3", "s6_sky_rails.obj")
    sb.add_point(6, 3.0, 17.5, 4.0)   # Hovering dead-above Sector 4's Seesaw!
    sb.add_point(6, -10.0, 18.2, 4.0)

    # West Belfry Platform (x in [-30, -20], z in [-5, +13], y = 18.6 — cleanly clears A05_TaperedCatwalk at x <= -30.8!):
    # Pierced by a central dry-well hole (-25, +4, r=2.6) right ahead of the rail exit!
    sb.add_mesh(
        "s6_to_cp6.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": 4.6,
                "depth": 5.0,
                "step": 1.0,
                "origin": [-25.0, 18.6, 13.0],
                "yaw": 270.0,
                "segments": [{"line": [2.0, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A06_ToCP6", "s6_to_cp6.obj", paving="stone")

    sb.add_mesh(
        "s6_belfry.obj",
        {
            "platform": {
                "outline": [[-30.0, -6.0], [-20.0, -6.0], [-20.0, 13.0], [-30.0, 13.0]],
                "height": 18.6,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
                "uv": "port",
                "openings": [{"ellipse": [-25.0, -0.5, 2.4, 2.4]}],
                "ports": [{"start": "s6_to_cp6.obj"}],
            }
        },
    )
    sb.add_floor_obj("A06_WestBelfry", "s6_belfry.obj", paving="stone")
    sb.add_life(6, -25.0, 18.6, -4.5)  # Bonus Extra Life on the north lip behind the Belfry hole!

    # =========================================================================
    # SECTOR 7 (Paper, Tier 3F): CP6 -> Paper Trafo -> SW Wind-Chimney (+9.4 u lift) ->
    #                            Narrow Banked Upper Eaves Sky-Ribbon (gaps + bank) ->
    #                            Dual Mid-Air Wind-Fan Relay across Floating Sky-Island -> CP7
    # =========================================================================
    # CP6 at (-25.0, 18.6, 19.92), heading +Z (yaw 270). Exit at z = 24.84.
    sb.add_checkpoint(6, -25.0, 18.6, 19.92, 0.0, 1.0)

    sb.add_mesh(
        "s7_wind_in.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": 4.8,
                "depth": 5.0,
                "step": 1.0,
                "origin": [-25.0, 18.6, 24.84],
                "yaw": 270.0,
                "segments": [{"line": [5.66, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A07_WindApproach", "s7_wind_in.obj", paving="wood")
    sb.add_trafo("Paper", 7, -25.0, 18.6, 27.6, yaw=270.0)

    # SW Wind-Chimney Fan #1 at (-25.0, 18.6, 33.0) lifting Paper ball +9.4 u to Y = 28.0!
    sb.add_fan(7, -25.0, 18.6, 33.0, "01")

    # Narrow Banked Upper Eaves Sky-Ribbon wrapping CCW from (-25, 28, 35.8) -> (+38, 26.8, -4.0) heading -Z!
    # Includes a thrilling 3.7 u step-down Paper sky-gap (-0.8 u drop) on the south high beam + inward banked corners!
    s7e_ops = [("line", 4.2), ("arc", 12.0, 90.0), ("line", 37.0), ("arc", 14.0, 90.0), ("line", 42.0)]
    s7e_segs, _ = make_segments(s7e_ops)
    s7e_end = sweep_end_world([-25.0, 28.0, 35.8], 270.0, s7e_ops, dy=-1.2)
    assert abs(s7e_end[0] - 38.0) < 1e-3 and abs(s7e_end[2] - (-4.0)) < 1e-3, s7e_end
    sb.add_mesh(
        "s7_eaves.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 5.2], [0.18, 4.0], [0.85, 4.0], [1.0, 4.6]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [-25.0, 28.0, 35.8],
                "yaw": 270.0,
                "elevation": [[0.0, 0.0, 0.0], [0.31, 0.0, 0.0], [0.36, -0.8, 0.0], [1.0, -1.2, 0.0]],
                "bank": [[0.0, 0.0], [0.12, 8.0], [0.22, 0.0], [0.52, 0.0], [0.62, 8.0], [0.72, 0.0], [1.0, 0.0]],
                "gaps": [[0.32, 0.35]],  # ~3.7 u step-down Paper sky-gap on the high south straight!
                "segments": s7e_segs,
            }
        },
    )
    sb.add_floor_obj("A07_UpperEavesRibbon", "s7_eaves.obj", paving="wood")
    sb.add_point(7, 5.0, 28.0, 52.0)
    sb.add_point(7, 38.0, 27.4, 18.0)

    # DUAL MID-AIR WIND-FAN RELAY (x = +38.0, heading -Z, z = -4.0 -> -28.0):
    # Gap 1 (z = -4.0 -> -10.0, 6.0 u) lifted smoothly onto Sky-Island by Fan #2 at (38.0, 19.8, -7.0)
    sb.add_fan(7, 38.0, 19.8, -7.0, "02")
    sb.add_point(7, 38.0, 28.0, -7.0)

    # Floating Stone Stepping Island (x in [33.5, 42.5], z in [-22.0, -10.0], y = 26.8)
    sb.add_mesh(
        "s7_sky_island.obj",
        {
            "platform": {
                "outline": [[33.5, -22.0], [42.5, -22.0], [42.5, -10.0], [33.5, -10.0]],
                "height": 26.8,
                "depth": 5.0,
                "paving": "plain",
                "border": True,
            }
        },
    )
    sb.add_floor_obj("A07_SkyIsland", "s7_sky_island.obj", paving="stone")
    sb.add_point(7, 38.0, 26.8, -16.0)

    # Gap 2 (z = -22.0 -> -28.0, 6.0 u) lifted by Fan #3 at (38.0, 19.8, -25.0)
    sb.add_fan(7, 38.0, 19.8, -25.0, "03")

    s7n_ops = [("line", 34.34), ("arc", 16.0, 90.0), ("line", 10.0), ("arc", 12.0, 90.0), ("line", 5.0)]
    s7n_segs, _ = make_segments(s7n_ops)
    s7n_end = sweep_end_world([38.0, 26.5, -28.0], 90.0, s7n_ops, dy=0.0)
    cp7_entry_z = round(s7n_end[2], 4)  # -61.34!
    assert abs(s7n_end[0] - 0.0) < 1e-3 and abs(cp7_entry_z - (-61.34)) < 1e-2, s7n_end
    sb.add_mesh(
        "s7_ne_curve.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": [[0.0, 8.2], [0.25, 8.2], [0.55, 7.4], [0.85, 6.6], [1.0, 5.6]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [38.0, 26.5, -28.0],
                "yaw": 90.0,
                "segments": s7n_segs,
            }
        },
    )
    sb.add_floor_obj("A07_NESkyCurve", "s7_ne_curve.obj", paving="wood")
    sb.add_point(7, 38.0, 26.5, -46.0)
    sb.add_point(7, 17.0, 26.5, -78.34)

    # =========================================================================
    # SECTOR 8 (Paper, Tier 3F — ATRIUM CROSS-CUT #4 FINALE):
    #   CP7 -> High Paper Twin Rails #4 -> Inverse-Solved Wind-Assisted Sky-Leap
    #   over Mid-Air Fan #4 -> Flared Crown Sanctuary -> PE_Balloon Hovering Over
    #   the Heart of the B1 Twin-Hole Stone Courtyard!
    # =========================================================================
    cp7_z = round(cp7_entry_z + CP_OPENING, 4)  # -56.42
    cp7_exit_z = round(cp7_z + CP_OPENING, 4)   # -51.50
    sb.add_checkpoint(7, 0.0, 26.5, cp7_z, 0.0, 1.0)

    # Final High-Altitude Paper Twin Rails #4: z = -51.50 -> -40.50 (11.0 u + 1.6 u embed), gentle downhill 26.5 -> 25.9!
    sb.add_mesh(
        "s8_sky_rails.obj",
        {
            "sweep": {
                "kind": "rail",
                "gauge": 3.8,
                "radius": 0.35,
                "step": 0.8,
                "origin": [0.0, 26.5 + RAIL_FLUSH_Y, cp7_exit_z - RAIL_EMBED],
                "yaw": 270.0,
                "elevation": [[0.0, 0.0, 0.0], [1.0, -0.6, 0.0]],
                "segments": [{"line": [11.0 + 2.0 * RAIL_EMBED, 0.0, 0.0]}],
            }
        },
    )
    sb.add_rail_obj("A08_CrownSkyRails4", "s8_sky_rails.obj")

    # Short flat wooden launch pad transitioning from Twin Rails #4 into the Crown Sky-Leap (z = -40.5 -> -38.0).
    sb.add_mesh(
        "s8_launch_pad.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "wood",
                "width": 5.4,
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [0.0, 25.9, -40.5],
                "yaw": 270.0,
                "segments": [{"line": [2.5, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A08_CrownLaunchPad", "s8_launch_pad.obj", paving="wood")

    # Mid-Air Central Wind-Lantern Fan #4 at (0.0, 20.0, -29.0) centered in the 6.0 u sky-gap (-32.0 -> -26.0)!
    sb.add_fan(8, 0.0, 20.0, -29.0, "04")

    # Inverse-Solved Paper Crown Sky-Leap (z = -38.0 -> -32.0, target [0.0, 25.5, -24.0])
    sb.add_mesh(
        "s8_crown_jump.obj",
        {
            "jump": {
                "ball": "Paper",
                "from": "s8_launch_pad.obj",
                "target": [0.0, 25.5, -24.0],
                "length": 6.0,
                "entry_speed": 0.25,
                "max_grade": 0.22,
                "target_radius": 2.5,
                "paving": "wood",
                "smooth": True,
                "wind": [
                    {
                        "center": [0.0, 19.65, -29.0],
                        "half_width": 3.0,
                        "height": 18.0,
                        "accel": [0.0, 0.025, 0.0],
                        "max_up_speed": 0.19,
                        "ball": "Paper",
                    }
                ],
                "require_wind": True,
                "allow_balls": ["Paper"],
                "reject_balls": ["Stone"],
            }
        },
    )
    sb.add_floor_obj("A08_CrownJump", "s8_crown_jump.obj", paving="wood")
    sb.add_point(8, 0.0, 27.0, -29.0)

    # Flared Crown Sanctuary Deck (z = -26.0 -> -16.08, y = 25.5) feeding directly into PE_Balloon!
    sb.add_mesh(
        "s8_sanctuary.obj",
        {
            "sweep": {
                "kind": "floor",
                "paving": "auto",
                "width": [[0.0, 8.6], [0.42, 8.6], [0.75, 5.4], [1.0, 5.4]],
                "depth": 5.0,
                "step": 1.0,
                "smooth": True,
                "origin": [0.0, 25.5, -26.0],
                "yaw": 270.0,
                "segments": [{"line": [9.92, 0.0, 0.0]}],
            }
        },
    )
    sb.add_floor_obj("A08_CrownSanctuary", "s8_sanctuary.obj", paving="stone")
    sb.add_life(8, 0.0, 25.5, -21.0)

    # Finish Airship (PE_Balloon_01): road ends at z = -16.08 heading +Z -> center at z = +6.0, y = 25.49, yaw = 90!
    # Hovers directly above the B1 Twin-Hole Stone Courtyard, Sector 4's Seesaw, and Sector 6's Sky-Rails!
    sb.add_element(
        "PE_Balloon",
        None,
        r3(0.0, 25.5 - BALLOON_BELOW_ROAD, -16.08 + BALLOON_REACH),
        yaw=90.0,
        groups=["PE_Levelende"],
    )

    # =========================================================================
    # ARCHITECTURAL CLOISTER FRAMING (Minimal, strictly structural piers directly
    # under high fans/islands/belfries with zero obstruction or clutter)
    # =========================================================================
    frame_prims: list[dict[str, Any]] = []

    def add_pier(x: float, z: float, y_top: float, y_bot: float = -16.0, r: float = 1.2) -> None:
        h = (y_top - y_bot) * 0.5
        cy = (y_top + y_bot) * 0.5
        frame_prims.append({"box": {"material": "Colums_beige", "center": r3(x, cy, z), "half": r3(r, h, r)}})
        frame_prims.append(
            {"box": {"material": "Floor_Side", "center": r3(x, y_top - 0.5, z), "half": r3(r + 0.45, 0.5, r + 0.45)}}
        )

    # Clean structural load-bearing piers directly under the isolated high wind-fans & sky-island (flush to undersides!):
    add_pier(-25.0, 33.0, 17.8, -16.0, 1.5)   # SW Wind-Chimney Fan #1 tower pier (meets Floor_Modul_18 at y=18.25)
    add_pier(38.0, -7.0, 19.0, -16.0, 1.3)    # East Relay Fan #2 pier (meets Floor_Modul_18 at y=19.45)
    add_pier(38.0, -16.0, 21.8, -16.0, 1.2)   # Floating Sky-Island pier (meets deck underside at y=21.8)
    add_pier(38.0, -25.0, 19.0, -16.0, 1.3)   # East Relay Fan #3 pier (meets Floor_Modul_18 at y=19.45)

    sb.add_mesh("cloister_frame.obj", {"sculpt": frame_prims})
    sb.add_obj("Cloister_StructuralPiers", "cloister_frame.obj", groups=[], visible=True)

    # SkyLayer below the diorama
    sky_mesh = sb.ensure_element_mesh("SkyLayer")
    sb.add_obj("SkyLayer", sky_mesh, pos=r3(0.0, -6.0 - SKY_BELOW, 0.0), groups=["SkyLayer"], visible=False)

    return {
        "format": "btk.scene.v1",
        "manifest": {
            "version": 1,
            "document": {
                "name": "Hanging_Cloister",
                "kind": "objects",
            },
            "materials": load_materials(),
            "groups": [{"name": g} for g in ALL_GROUPS],
            "scenes": [
                {
                    "name": "Hanging_Cloister",
                    "objects": sb.objects,
                }
            ],
        },
        "meshes": sb.meshes,
        "shadow_split": True,
        "death_zones": {
            "mode": "under",
            "clearance": 14.0,
        },
    }


def main() -> None:
    scene = build_scene()
    out_path = HERE / "scene.json"
    out_path.write_text(json.dumps(scene, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(scene['manifest']['scenes'][0]['objects'])} objects, {len(scene['meshes'])} meshes)")


if __name__ == "__main__":
    main()
