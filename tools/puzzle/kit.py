"""Calibrated 3D Ballance Puzzle Kit & Grid-Grounded Compiler.

Single Source of Truth: a `GridBoard` declares rooms, Sokoban grid tiles, walls,
ball-only lintels, 2-box pits, vertical box chutes, and stock Ballance PH connectors
(P_Modul_29 hanging plates, P_Modul_41 fragile paper slabs, P_Modul_18 paper wind lift,
P_Modul_25 stone drawbridge, P_Modul_37 counterweight switch bridge, one-way drops).

From ONE `GridBoard` definition, this module compiles:
  1. `to_puzzle_spec()` -> exact `PuzzleSpec` for `solver.audit_puzzle()`
     (collinear Sokoban push rules, pit entries, doorway blockers, and gates are
      derived directly from 3D coordinates so solver and geometry can never drift!).
  2. `compile_level()` -> standalone Virtools 2.1 v8 compressed `.nmo` (0 embedded
     scripts, 100% stock `Levelinit.nmo` compatible) plus build artifacts for headless
     IVP verification and preview rendering.
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from .solver import (
    BallKind,
    BoxPushRule,
    Edge,
    FreeBallSpec,
    PitSpec,
    PuzzleSpec,
    Room,
    SwitchSpec,
)

# --- Calibrated Physical Constants (verified against Ballance / IVP) --------
TILE = 7.5            # 3 x 2.5 native cells: 6.5 clear width in 1-tile lane (box=5.0, ball=4.0)
WALL_T = 0.5          # Wall inset thickness on each side of a tile boundary (7.5 - 2*0.5 = 6.5)
WALL_H = 6.0          # Solid Phys_Floors wall height (defeats flat-ground jump cheeses)
FLOOR_D = 5.0         # Standard floor slab thickness below top surface
LINTEL_BOTTOM = 4.45  # Ball-only overhead lintel clearance (ball dia=4.0 passes; P_Box h=5.0 blocked)
LINTEL_TOP = 6.5

BOX_SIZE = 5.0
PIT_WIDTH = 6.2       # Flush with beveled 6.2 guide_width chute -> self-aligns boxes, still << 5+4 so ball can't pass!
PIT_DEPTH = 5.08      # Single-layer depth (0.08 recess for IVP +0.02 contact margin)
PIT_WELL_LEN = 6.8    # Anti-cheese stacked k-box well length (unjumpable at runway<=12.5; 64%+ stack overlap!)
PIT_SLOT_LEN = 6.8    # Alias kept for compatibility with single-stack well geometry

DECK_H = 12.0         # Vertical rise for P_Modul_18 paper lift (FAN_REACH=16.0) & generous 7.0 headroom under Deck 1

DirName = Literal["+x", "-x", "+z", "-z"]
DIR_VEC: dict[DirName, tuple[int, int]] = {
    "+x": (1, 0),
    "-x": (-1, 0),
    "+z": (0, 1),
    "-z": (0, -1),
}
OPP_DIR: dict[DirName, DirName] = {"+x": "-x", "-x": "+x", "+z": "-z", "-z": "+z"}


def _turn_deg(dx: float, dz: float) -> float:
    """Virtools Y-rotation degrees where local +X aligns with (dx, dz)."""
    # In Ballance's left-handed Y-up frame, turn=90 rotates +X to -Z (matches ballance.core.geometry.turn_of).
    return (-math.degrees(math.atan2(dz, dx))) % 360.0


def _right_of(dx: float, dz: float) -> tuple[float, float]:
    """Right-hand perpendicular vector in Ballance's left-handed Y-up world."""
    return (dz, -dx)


def _add_textured_box(
    mesh: Any,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    top_mat: str = "Floor_Top_Boderless",
    side_mat: str = "Floor_Side",
    bottom_mat: str | None = None,
    uv_scale: float = 0.2,
) -> None:
    """Append an axis-aligned box with outward normals and clean Ballance UVs."""
    bmat = bottom_mat or side_mat
    # Top (+Y)
    mesh.quad(
        top_mat, (0.0, 1.0, 0.0),
        ((x0, y1, z0), (x0 * uv_scale, z0 * uv_scale)),
        ((x0, y1, z1), (x0 * uv_scale, z1 * uv_scale)),
        ((x1, y1, z1), (x1 * uv_scale, z1 * uv_scale)),
        ((x1, y1, z0), (x1 * uv_scale, z0 * uv_scale)),
    )
    # Bottom (-Y)
    mesh.quad(
        bmat, (0.0, -1.0, 0.0),
        ((x0, y0, z0), (x0 * uv_scale, z0 * uv_scale)),
        ((x1, y0, z0), (x1 * uv_scale, z0 * uv_scale)),
        ((x1, y0, z1), (x1 * uv_scale, z1 * uv_scale)),
        ((x0, y0, z1), (x0 * uv_scale, z1 * uv_scale)),
    )
    # -Z face
    mesh.quad(
        side_mat, (0.0, 0.0, -1.0),
        ((x0, y0, z0), (x0 * uv_scale, y0 * uv_scale)),
        ((x0, y1, z0), (x0 * uv_scale, y1 * uv_scale)),
        ((x1, y1, z0), (x1 * uv_scale, y1 * uv_scale)),
        ((x1, y0, z0), (x1 * uv_scale, y0 * uv_scale)),
    )
    # +Z face
    mesh.quad(
        side_mat, (0.0, 0.0, 1.0),
        ((x1, y0, z1), (x1 * uv_scale, y0 * uv_scale)),
        ((x1, y1, z1), (x1 * uv_scale, y1 * uv_scale)),
        ((x0, y1, z1), (x0 * uv_scale, y1 * uv_scale)),
        ((x0, y0, z1), (x0 * uv_scale, y0 * uv_scale)),
    )
    # -X face
    mesh.quad(
        side_mat, (-1.0, 0.0, 0.0),
        ((x0, y0, z1), (z1 * uv_scale, y0 * uv_scale)),
        ((x0, y1, z1), (z1 * uv_scale, y1 * uv_scale)),
        ((x0, y1, z0), (z0 * uv_scale, y1 * uv_scale)),
        ((x0, y0, z0), (z0 * uv_scale, y0 * uv_scale)),
    )
    # +X face
    mesh.quad(
        side_mat, (1.0, 0.0, 0.0),
        ((x1, y0, z0), (z0 * uv_scale, y0 * uv_scale)),
        ((x1, y1, z0), (z0 * uv_scale, y1 * uv_scale)),
        ((x1, y1, z1), (z1 * uv_scale, y1 * uv_scale)),
        ((x1, y0, z1), (z1 * uv_scale, y0 * uv_scale)),
    )


def _add_convex_quad_prism(
    mesh: Any,
    pts_xz: list[tuple[float, float]],
    y0: float,
    y1: float,
    top_mat: str = "Colums_blue",
    side_mat: str = "Colums_blue",
    uv_scale: float = 0.2,
) -> None:
    """Append a vertical convex 4-gon prism in XZ with outward normals (non-degenerate beveled walls)."""
    assert len(pts_xz) == 4
    # Ensure consistent counter-clockwise order in XZ (signed area > 0 in (x, z))
    area2 = sum(
        pts_xz[i][0] * pts_xz[(i + 1) % 4][1] - pts_xz[(i + 1) % 4][0] * pts_xz[i][1]
        for i in range(4)
    )
    pts = list(pts_xz) if area2 > 0 else list(reversed(pts_xz))
    # Top (+Y) & Bottom (-Y)
    mesh.quad(
        top_mat, (0.0, 1.0, 0.0),
        *(( (x, y1, z), (x * uv_scale, z * uv_scale) ) for x, z in pts),
    )
    mesh.quad(
        side_mat, (0.0, -1.0, 0.0),
        *(( (x, y0, z), (x * uv_scale, z * uv_scale) ) for x, z in reversed(pts)),
    )
    # 4 vertical side faces with exact outward normal for CCW polygon in (x, z): edge (ex, ez) -> outward (ez, -ex)
    for i in range(4):
        ax, az = pts[i]
        bx, bz = pts[(i + 1) % 4]
        ex, ez = bx - ax, bz - az
        elen = math.hypot(ex, ez)
        if elen < 1e-6:
            continue
        nx, nz = ez / elen, -ex / elen
        u0, u1 = 0.0, elen * uv_scale
        mesh.quad(
            side_mat, (nx, 0.0, nz),
            ((ax, y0, az), (u0, y0 * uv_scale)),
            ((ax, y1, az), (u0, y1 * uv_scale)),
            ((bx, y1, bz), (u1, y1 * uv_scale)),
            ((bx, y0, bz), (u1, y0 * uv_scale)),
        )


@dataclass
class TileNode:
    """One logical & physical square cell in a puzzle zone."""

    id: str
    cx: float
    cy: float
    cz: float
    size: float = TILE
    deck: int = 0
    trafo: BallKind | None = None
    top_mat: str = "Floor_Top_Boderless"
    # Which sides (+x, -x, +z, -z) are OPEN (no outer wall). Walls auto-generated on closed sides.
    open_sides: set[DirName] = field(default_factory=set)
    # Sides that have a ball-only overhead lintel (4.45 clearance: ball passes, P_Box blocked).
    lintel_sides: set[DirName] = field(default_factory=set)
    # Sides that have a Phys_FloorStopper barrier (player passes, P_Box & free balls blocked).
    stopper_sides: set[DirName] = field(default_factory=set)
    # Floor hole for a P_Modul_18 fan housing or vertical chute.
    has_fan_hole: bool = False
    is_chute_pad: bool = False
    can_fall: bool = False
    # Optional narrower clear width (e.g. 5.5) for 1-tile box throats so P_Box (5.0) tracks dead-straight!
    guide_width: float | None = None
    # Smoothly chamfer open-neighbor ends of guide walls so rotated boxes self-align into the lane!
    bevel_entrances: bool = False
    note: str = ""


@dataclass
class LinkSpec:
    """Physical + logical connection between two TileNodes."""

    u: str
    v: str
    direction: DirName  # Direction leaving tile u toward tile v
    kind: Literal[
        "open",
        "lintel",
        "plates",
        "paper_slabs",
        "paper_lift",
        "drawbridge",
        "switch_bridge",
        "box_pit",
        "drop",
    ]
    latch_id: str | None = None
    pit_id: str | None = None
    pit_capacity: int = 2
    slab_count: int = 3
    blocked_by_box_at: str | None = None
    # For switch_bridge: side ("left" or "right" relative to u->v) where counterweight pad lies.
    switch_side: Literal["left", "right"] = "right"
    # Optional tile ID from which the player pushes a free P_Ball_Stone onto the switch pad.
    switch_room: str | None = None
    switch_player_balls: tuple[BallKind, ...] = ("Wood", "Stone")
    note: str = ""


@dataclass
class ChuteSpec:
    """Vertical chute: pushing a box from `box_tile` (from `pusher_tile`) drops it onto `landing_tile`."""

    pusher_tile: str
    box_tile: str
    landing_tile: str
    direction: DirName  # Push direction on upper deck


class GridBoard:
    """Unified spatial & logical builder for calibrated pure-vanilla Ballance logic puzzles."""

    def __init__(self, name: str, start_ball: BallKind = "Wood") -> None:
        self.name = name
        self.start_ball: BallKind = start_ball
        self.tiles: dict[str, TileNode] = {}
        self.links: list[LinkSpec] = []
        self.chutes: list[ChuteSpec] = []
        self.box_starts: list[str] = []
        self.free_balls: list[FreeBallSpec] = []
        self.extra_points: list[str] = []
        self.extra_lives: list[str] = []
        self.start_tile: str | None = None
        self.start_dir: DirName = "+x"
        self.goal_tile: str | None = None
        self.goal_dir: DirName = "+x"
        self.switches: list[SwitchSpec] = []
        self.free_ball_pushes: list[BoxPushRule] = []
        self.manual_box_pushes: list[BoxPushRule] = []
        # Map of (u, v, direction) -> exact collinear neighbor lookup for auto Sokoban derivation
        self._adj_dir: dict[tuple[str, DirName], tuple[str, LinkSpec]] = {}

    def add_tile(
        self,
        tid: str,
        cx: float,
        cy: float,
        cz: float,
        *,
        size: float = TILE,
        deck: int = 0,
        trafo: BallKind | None = None,
        top_mat: str | None = None,
        can_fall: bool = False,
        guide_width: float | None = None,
        bevel_entrances: bool = False,
        note: str = "",
    ) -> TileNode:
        if tid in self.tiles:
            raise ValueError(f"Duplicate tile {tid!r}")
        if top_mat is None:
            if trafo == "Wood":
                top_mat = "Floor_Top_Flat"
            elif trafo == "Stone":
                top_mat = "Floor_Top_Border"
            elif trafo == "Paper":
                top_mat = "Floor_Top_Checkpoint"
            else:
                top_mat = "Floor_Top_Boderless"
        node = TileNode(
            id=tid, cx=cx, cy=cy, cz=cz, size=size, deck=deck,
            trafo=trafo, top_mat=top_mat, can_fall=can_fall,
            guide_width=guide_width, bevel_entrances=bevel_entrances, note=note,
        )
        self.tiles[tid] = node
        return node

    def add_grid_room(
        self,
        prefix: str,
        origin_x: float,
        y: float,
        origin_z: float,
        coords: list[tuple[int, int, str]],
        *,
        deck: int = 0,
        size: float = TILE,
        trafos: dict[str, BallKind] | None = None,
        open_interior: bool = True,
    ) -> dict[tuple[int, int], str]:
        """Add a connected 2D grid of Sokoban tiles on exact `size` pitch."""
        trafos = trafos or {}
        by_xy: dict[tuple[int, int], str] = {}
        for gx, gz, suffix in coords:
            tid = f"{prefix}_{suffix}" if prefix else suffix
            self.add_tile(
                tid,
                origin_x + gx * size,
                y,
                origin_z + gz * size,
                size=size,
                deck=deck,
                trafo=trafos.get(tid),
            )
            by_xy[(gx, gz)] = tid
        if open_interior:
            for (gx, gz), u in by_xy.items():
                for dname, (dx, dz) in (("+x", (1, 0)), ("+z", (0, 1))):
                    v = by_xy.get((gx + dx, gz + dz))
                    if v is not None:
                        self.connect(u, v, dname, "open")
        return by_xy

    def connect(
        self,
        u: str,
        v: str,
        direction: DirName,
        kind: Literal[
            "open",
            "lintel",
            "plates",
            "paper_slabs",
            "paper_lift",
            "drawbridge",
            "switch_bridge",
            "box_pit",
            "drop",
        ],
        *,
        latch_id: str | None = None,
        pit_id: str | None = None,
        pit_capacity: int = 2,
        slab_count: int = 3,
        blocked_by_box_at: str | None = None,
        switch_side: Literal["left", "right"] = "right",
        switch_room: str | None = None,
        switch_player_balls: tuple[BallKind, ...] = ("Wood", "Stone"),
        note: str = "",
    ) -> LinkSpec:
        tu, tv = self.tiles[u], self.tiles[v]
        opp = OPP_DIR[direction]
        tu.open_sides.add(direction)
        if kind not in ("paper_lift", "drop"):
            tv.open_sides.add(opp)
        if kind == "lintel":
            tu.lintel_sides.add(direction)
            tv.lintel_sides.add(opp)
        if kind == "paper_lift":
            tu.has_fan_hole = True
        if kind in ("plates", "paper_slabs", "drawbridge", "switch_bridge", "box_pit"):
            # Open chasm allows intentional falling from adjacent tiles!
            tu.can_fall = True
            tv.can_fall = True
        if kind == "switch_bridge" and switch_room and switch_room in self.tiles:
            dx, dz = DIR_VEC[direction]
            rx, rz = _right_of(dx, dz)
            sign = 1 if switch_side == "right" else -1
            out_dx, out_dz = sign * int(rx), sign * int(rz)
            self.tiles[switch_room].open_sides.add(OPP_DIR[self._dir_name(out_dx, out_dz)])
        link = LinkSpec(
            u=u, v=v, direction=direction, kind=kind,
            latch_id=latch_id, pit_id=pit_id, pit_capacity=pit_capacity,
            slab_count=slab_count, blocked_by_box_at=blocked_by_box_at,
            switch_side=switch_side, switch_room=switch_room,
            switch_player_balls=switch_player_balls, note=note,
        )
        self.links.append(link)
        self._adj_dir[(u, direction)] = (v, link)
        if kind not in ("drop", "paper_lift"):
            self._adj_dir[(v, opp)] = (u, link)
        return link

    def add_chute(self, pusher_tile: str, box_tile: str, landing_tile: str, direction: DirName) -> None:
        self.tiles[box_tile].open_sides.add(direction)
        self.tiles[box_tile].is_chute_pad = True
        self.tiles[box_tile].can_fall = True
        self.chutes.append(ChuteSpec(pusher_tile, box_tile, landing_tile, direction))

    def set_start(self, tile_id: str, exit_dir: DirName) -> None:
        self.start_tile = tile_id
        self.start_dir = exit_dir

    def set_goal(self, tile_id: str, entry_dir: DirName) -> None:
        self.goal_tile = tile_id
        self.goal_dir = entry_dir
        self.tiles[tile_id].open_sides.add(entry_dir)

    def check_runways(self, max_pit_runway: float = 12.6) -> list[str]:
        """Static anti-jump physics lint: verify no collinear runway > max_pit_runway feeds a box_pit.

        Empirically calibrated in IVP: Ball_Wood falls short of a 6.1-unit stacked well at runway <= 12.50,
        and can clear it starting around runway >= 15.0.
        """
        warnings: list[str] = []
        for lk in self.links:
            if lk.kind != "box_pit":
                continue
            dx, dz = DIR_VEC[lk.direction]
            opp = OPP_DIR[lk.direction]
            # Walk backward along opp from both sides (u along opp, v along lk.direction)
            for side_tile, back_dir in ((lk.u, opp), (lk.v, lk.direction)):
                cur = side_tile
                t_start = self.tiles[cur]
                lip_x = t_start.cx + (dx if side_tile == lk.u else -dx) * (t_start.size / 2.0)
                lip_z = t_start.cz + (dz if side_tile == lk.u else -dz) * (t_start.size / 2.0)
                visited = {cur}
                while True:
                    nxt_info = self._adj_dir.get((cur, back_dir))
                    if not nxt_info or nxt_info[1].kind not in ("open", "lintel"):
                        break
                    nxt_id = nxt_info[0]
                    if nxt_id in visited:
                        break
                    visited.add(nxt_id)
                    cur = nxt_id
                t_back = self.tiles[cur]
                bdx, bdz = DIR_VEC[back_dir]
                # Farthest ball center before hitting t_back's wall (inset WALL_T + ball radius 2.0)
                back_wt = (t_back.size - t_back.guide_width) / 2.0 if t_back.guide_width is not None else WALL_T
                wall_inset = back_wt if back_dir not in t_back.open_sides else 0.0
                ball_back_x = t_back.cx + bdx * (t_back.size / 2.0 - wall_inset - 2.0)
                ball_back_z = t_back.cz + bdz * (t_back.size / 2.0 - wall_inset - 2.0)
                runway = abs((lip_x - ball_back_x) * bdx + (lip_z - ball_back_z) * bdz)
                if runway > max_pit_runway:
                    warnings.append(
                        f"JUMP-CHEESE RISK: box_pit {lk.pit_id} side {side_tile} has straight runway={runway:.2f} "
                        f"> {max_pit_runway:.2f} (back tile={cur}); add a 90-degree turn or wall!"
                    )
        return warnings

    # ------------------------------------------------------------------
    # 1. Compile to exact Abstract PuzzleSpec (Single Source of Truth!)
    # ------------------------------------------------------------------
    def to_puzzle_spec(self) -> PuzzleSpec:
        assert self.start_tile and self.goal_tile, "start_tile and goal_tile must be set"
        rooms = tuple(
            Room(t.id, trafo=t.trafo, can_fall=t.can_fall, deck=t.deck, note=t.note)
            for t in self.tiles.values()
        )
        edges: list[Edge] = []
        pits_by_id: dict[str, PitSpec] = {}
        box_pushes: list[BoxPushRule] = list(self.manual_box_pushes)

        for lk in self.links:
            ekind = "open" if lk.kind == "lintel" else lk.kind
            box_ok = lk.kind == "open"
            fb_ok = lk.kind in ("open", "lintel")
            edges.append(
                Edge(
                    lk.u,
                    lk.v,
                    kind=ekind,  # type: ignore[arg-type]
                    directed=lk.kind in ("drop", "paper_lift"),
                    latch_id=lk.latch_id,
                    pit_id=lk.pit_id,
                    blocked_by_box_at=lk.blocked_by_box_at,
                    box_passable=box_ok,
                    free_ball_passable=fb_ok,
                    note=lk.note,
                )
            )
            if lk.kind == "box_pit":
                assert lk.pit_id
                # Derive collinear pit push entries from both sides of the pit!
                entries: list[tuple[str, str]] = []
                # Approach from behind u pushing along lk.direction into pit:
                behind_u = self._adj_dir.get((lk.u, OPP_DIR[lk.direction]))
                if behind_u and behind_u[1].kind == "open":
                    entries.append((behind_u[0], lk.u))
                # Approach from behind v pushing along OPP_DIR[lk.direction] into pit:
                behind_v = self._adj_dir.get((lk.v, lk.direction))
                if behind_v and behind_v[1].kind == "open":
                    entries.append((behind_v[0], lk.v))
                pits_by_id[lk.pit_id] = PitSpec(
                    id=lk.pit_id,
                    capacity=lk.pit_capacity,
                    entries=tuple(entries),
                    push_balls=("Wood", "Stone"),
                )

        # Auto-derive ALL collinear Sokoban box pushes across open edges!
        # For every tile M and every axis direction d:
        #   if P --(open/lintel)--> M --(open)--> T are collinear along d,
        #   player standing in P can push a box at M into T!
        seen_pushes: set[tuple[str, str, str]] = set()
        for mid in self.tiles:
            for dname in ("+x", "-x", "+z", "-z"):
                opp = OPP_DIR[dname]
                prev_info = self._adj_dir.get((mid, opp))
                next_info = self._adj_dir.get((mid, dname))
                if not prev_info or not next_info:
                    continue
                p_tile, p_lk = prev_info
                t_tile, t_lk = next_info
                # Player only needs to stand in p_tile (even behind a ball-only lintel if pushing away?
                # No: to push box at mid from p_tile, player must contact box at mid -> p_lk must allow ball).
                if p_lk.kind not in ("open", "lintel"):
                    continue
                if t_lk.kind != "open":
                    continue
                # Respect explicit blocker constraints
                if p_lk.blocked_by_box_at == mid:
                    # Wait: if mid has the box, player in p_tile CAN still push the box AWAY from p_tile into t_tile!
                    pass
                key = (p_tile, mid, t_tile)
                if key not in seen_pushes:
                    seen_pushes.add(key)
                    box_pushes.append(BoxPushRule(p_tile, mid, t_tile, push_balls=("Wood", "Stone")))

        # Vertical chutes: player in pusher_tile pushes box at box_tile down to landing_tile!
        for ch in self.chutes:
            box_pushes.append(
                BoxPushRule(
                    ch.pusher_tile,
                    ch.box_tile,
                    ch.landing_tile,
                    push_balls=("Wood", "Stone"),
                    player_follows=False,
                )
            )

        return PuzzleSpec(
            name=self.name,
            rooms=rooms,
            edges=tuple(edges),
            start_room=self.start_tile,
            goal_room=self.goal_tile,
            start_ball=self.start_ball,
            box_starts=tuple(self.box_starts),
            box_pushes=tuple(box_pushes),
            pits=tuple(pits_by_id.values()),
            free_balls=tuple(self.free_balls),
            switches=tuple(self.switches),
            free_ball_pushes=tuple(self.free_ball_pushes),
        )

    # ------------------------------------------------------------------
    # 2. Compile to standalone Virtools 2.1 v8 .nmo (0 scripts, stock Levelinit)
    # ------------------------------------------------------------------
    def compile_level(
        self,
        out_dir: Path,
        elements_dir: Path,
        nmo_bin: Path,
        libnmo_root: Path,
        out_nmo: Path | None = None,
    ) -> dict[str, Any]:
        """Emit meshes, manifest.json, build raw NMO, compress to v8 zlib-9, and validate."""
        ballance_pkg = str(libnmo_root / "apps/ballance")
        if ballance_pkg not in sys.path:
            sys.path.insert(0, ballance_pkg)

        from ballance.core.obj import Mesh, write_box
        from ballance.game.catalog import (
            LEVEL_GROUPS,
            RAILING_GROUPS,
            STONE_FLOOR_GROUPS,
            STOPPER_GROUPS,
        )
        from ballance.game.materials import load_presets as load_materials
        from ballance.game.measures import (
            BALLOON_BELOW_ROAD,
            BALLOON_REACH,
            BRIDGES,
            DRAWBRIDGE_HINGE,
            ELEMENT_LIFT,
            FALL_BOTTOM,
            FALL_MARGIN,
            FALL_TOP,
            FAN_BELOW,
            FIRST_RESET_ABOVE,
            ROAD_ABOVE_MARKER,
            SKY_BELOW,
            SLAB,
            SLAB_GAP,
            SWITCH_MODULE,
            SWITCH_SPAN,
            TRAFO_LIFTS,
        )
        from ballance.game.resources import resource
        from ballance.route.assets import Assets
        from ballance.route.manifest import FLAMES_TEXTURE, FLOOR_MATERIALS, Manifest
        from ballance.route.modules import MODULE_FLOORS

        out_dir = out_dir.resolve()
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)

        floor_mesh = Mesh()
        wall_mesh = Mesh()
        stopper_mesh = Mesh()

        elements: list[tuple[str, list[float], float]] = []
        modules: list[tuple[str, list[float], float]] = []
        module_floors: list[tuple[str, list[float], float]] = []
        fan_housings: list[list[float]] = []

        # --- A. Build floor tiles, walls, lintels, and box-pit/chute geometry ---
        for t in self.tiles.values():
            hs = t.size / 2.0
            x0, x1 = t.cx - hs, t.cx + hs
            z0, z1 = t.cz - hs, t.cz + hs
            y = t.cy

            if t.has_fan_hole:
                # 5.0 x 5.0 central hole for Floor_Modul_18 fan housing!
                hx0, hx1 = t.cx - 2.5, t.cx + 2.5
                hz0, hz1 = t.cz - 2.5, t.cz + 2.5
                # 4 surrounding border strips flush at y
                _add_textured_box(floor_mesh, x0, hx0, y - FLOOR_D, y, z0, z1, t.top_mat)
                _add_textured_box(floor_mesh, hx1, x1, y - FLOOR_D, y, z0, z1, t.top_mat)
                _add_textured_box(floor_mesh, hx0, hx1, y - FLOOR_D, y, z0, hz0, t.top_mat)
                _add_textured_box(floor_mesh, hx0, hx1, y - FLOOR_D, y, hz1, z1, t.top_mat)
                fan_housings.append([t.cx, y, t.cz])
                modules.append(("P_Modul_18", [t.cx, y - FAN_BELOW, t.cz], 0.0))
            else:
                _add_textured_box(floor_mesh, x0, x1, y - FLOOR_D, y, z0, z1, t.top_mat)

            # Solid walls on closed sides (inset by wall_t inside tile edge; guide_width narrows box lanes cleanly!)
            wt = (t.size - t.guide_width) / 2.0 if t.guide_width is not None else WALL_T
            b_len = 2.0 if t.bevel_entrances else 0.0
            tip_t = 0.08
            for dname in ("+x", "-x", "+z", "-z"):
                if dname not in t.open_sides:
                    if dname in ("+x", "-x"):
                        bev_lo = b_len if (b_len > 0 and self._adj_dir.get((t.id, "-z")) and self._adj_dir[(t.id, "-z")][1].kind == "open") else 0.0
                        bev_hi = b_len if (b_len > 0 and self._adj_dir.get((t.id, "+z")) and self._adj_dir[(t.id, "+z")][1].kind == "open") else 0.0
                        za, zb = z0 + bev_lo, z1 - bev_hi
                        if dname == "+x":
                            _add_textured_box(wall_mesh, x1 - wt, x1, y, y + WALL_H, za, zb, "Colums_blue", "Colums_blue")
                            if bev_lo > 0:
                                _add_convex_quad_prism(wall_mesh, [(x1 - tip_t, z0), (x1, z0), (x1, za), (x1 - wt, za)], y, y + WALL_H)
                            if bev_hi > 0:
                                _add_convex_quad_prism(wall_mesh, [(x1 - wt, zb), (x1, zb), (x1, z1), (x1 - tip_t, z1)], y, y + WALL_H)
                        else:
                            _add_textured_box(wall_mesh, x0, x0 + wt, y, y + WALL_H, za, zb, "Colums_blue", "Colums_blue")
                            if bev_lo > 0:
                                _add_convex_quad_prism(wall_mesh, [(x0, z0), (x0 + tip_t, z0), (x0 + wt, za), (x0, za)], y, y + WALL_H)
                            if bev_hi > 0:
                                _add_convex_quad_prism(wall_mesh, [(x0, zb), (x0 + wt, zb), (x0 + tip_t, z1), (x0, z1)], y, y + WALL_H)
                    else:
                        bev_lo = b_len if (b_len > 0 and self._adj_dir.get((t.id, "-x")) and self._adj_dir[(t.id, "-x")][1].kind == "open") else 0.0
                        bev_hi = b_len if (b_len > 0 and self._adj_dir.get((t.id, "+x")) and self._adj_dir[(t.id, "+x")][1].kind == "open") else 0.0
                        xa, xb = x0 + bev_lo, x1 - bev_hi
                        if dname == "+z":
                            _add_textured_box(wall_mesh, xa, xb, y, y + WALL_H, z1 - wt, z1, "Colums_blue", "Colums_blue")
                            if bev_lo > 0:
                                _add_convex_quad_prism(wall_mesh, [(x0, z1 - tip_t), (xa, z1 - wt), (xa, z1), (x0, z1)], y, y + WALL_H)
                            if bev_hi > 0:
                                _add_convex_quad_prism(wall_mesh, [(xb, z1 - wt), (x1, z1 - tip_t), (x1, z1), (xb, z1)], y, y + WALL_H)
                        else:
                            _add_textured_box(wall_mesh, xa, xb, y, y + WALL_H, z0, z0 + wt, "Colums_blue", "Colums_blue")
                            if bev_lo > 0:
                                _add_convex_quad_prism(wall_mesh, [(x0, z0), (xa, z0), (xa, z0 + wt), (x0, z0 + tip_t)], y, y + WALL_H)
                            if bev_hi > 0:
                                _add_convex_quad_prism(wall_mesh, [(xb, z0), (x1, z0), (x1, z0 + tip_t), (xb, z0 + wt)], y, y + WALL_H)

                if dname in t.lintel_sides:
                    # Overhead ball-only stone lintel (bottom at y + 4.45 -> ball dia 4.0 passes, box h=5.0 blocked!)
                    if dname == "+x":
                        _add_textured_box(wall_mesh, x1 - 0.6, x1, y + LINTEL_BOTTOM, y + LINTEL_TOP, z0, z1, "Stick_Stripes", "Stick_Stripes")
                    elif dname == "-x":
                        _add_textured_box(wall_mesh, x0, x0 + 0.6, y + LINTEL_BOTTOM, y + LINTEL_TOP, z0, z1, "Stick_Stripes", "Stick_Stripes")
                    elif dname == "+z":
                        _add_textured_box(wall_mesh, x0, x1, y + LINTEL_BOTTOM, y + LINTEL_TOP, z1 - 0.6, z1, "Stick_Stripes", "Stick_Stripes")
                    elif dname == "-z":
                        _add_textured_box(wall_mesh, x0, x1, y + LINTEL_BOTTOM, y + LINTEL_TOP, z0, z0 + 0.6, "Stick_Stripes", "Stick_Stripes")

                if dname in t.stopper_sides:
                    # Phys_FloorStopper barrier (player passes through, P_Box & P_Ball_* blocked!)
                    if dname == "+x":
                        _add_textured_box(stopper_mesh, x1 - 0.3, x1, y + 0.1, y + 4.5, z0, z1, "Stick_Red", "Stick_Red")
                    elif dname == "-x":
                        _add_textured_box(stopper_mesh, x0, x0 + 0.3, y + 0.1, y + 4.5, z0, z1, "Stick_Red", "Stick_Red")
                    elif dname == "+z":
                        _add_textured_box(stopper_mesh, x0, x1, y + 0.1, y + 4.5, z1 - 0.3, z1, "Stick_Red", "Stick_Red")
                    elif dname == "-z":
                        _add_textured_box(stopper_mesh, x0, x1, y + 0.1, y + 4.5, z0, z0 + 0.3, "Stick_Red", "Stick_Red")

            # Trafo pad
            if t.trafo is not None:
                elements.append((f"P_Trafo_{t.trafo}", [t.cx, y + TRAFO_LIFTS[t.trafo], t.cz], 0.0))

        # --- B. Build connectors & stock PH modules between tiles ---
        for lk in self.links:
            tu, tv = self.tiles[lk.u], self.tiles[lk.v]
            dx, dz = DIR_VEC[lk.direction]
            rx, rz = _right_of(dx, dz)
            # Edge center leaving tu along (dx, dz)
            u_edge_x = tu.cx + dx * (tu.size / 2.0)
            u_edge_z = tu.cz + dz * (tu.size / 2.0)
            v_edge_x = tv.cx - dx * (tv.size / 2.0)
            v_edge_z = tv.cz - dz * (tv.size / 2.0)
            gap = (v_edge_x - u_edge_x) * dx + (v_edge_z - u_edge_z) * dz
            y = tu.cy

            if lk.kind in ("open", "lintel"):
                # Fill any small connector bridge if gap > 0.01
                if gap > 0.01:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, gap, y, width=6.5)

            elif lk.kind == "box_pit":
                # Anti-cheese Stacked k-Box Well:
                # Length = PIT_WELL_LEN (6.1 -> unjumpable at any speed; 1 box in a 2-box well still leaves
                # an impassable 5.08-deep chasm!), depth = pit_capacity * BOX_SIZE + 0.08 so k stacked boxes
                # finish flush at y - 0.06. Front/back walls reach y - depth; right lower wall is
                # Phys_FloorStopper (locks all boxes while letting an accidentally fallen player roll out!).
                pw = PIT_WIDTH / 2.0
                depth = lk.pit_capacity * BOX_SIZE + 0.08
                mid_x = (u_edge_x + v_edge_x) / 2.0
                mid_z = (u_edge_z + v_edge_z) / 2.0
                hl = gap / 2.0
                # Well bottom floor
                self._add_oriented_box(floor_mesh, mid_x, mid_z, dx, dz, -hl - 0.5, hl + 0.5, y - depth - 2.0, y - depth, -pw - 1.0, pw + 1.0, "Floor_Top_Border", "Floor_Side")
                # Front (u) and Back (v) lower shaft walls down to y - depth so deep boxes can't slide under floors!
                self._add_oriented_box(wall_mesh, mid_x, mid_z, dx, dz, -hl - 0.6, -hl, y - depth, y, -pw - 1.0, pw + 1.0, "Floor_Side", "Floor_Side")
                self._add_oriented_box(wall_mesh, mid_x, mid_z, dx, dz, hl, hl + 0.6, y - depth, y, -pw - 1.0, pw + 1.0, "Floor_Side", "Floor_Side")
                # Left solid guide wall (blocks both boxes and balls)
                self._add_oriented_box(wall_mesh, mid_x, mid_z, dx, dz, -hl, hl, y - depth, y + WALL_H, -pw - 1.0, -pw, "Colums_blue", "Colums_blue")
                # Right guide wall: upper section solid above y, lower section Phys_FloorStopper so boxes stay
                # locked in the stack while any fallen player rolls straight out sideways to respawn!
                self._add_oriented_box(wall_mesh, mid_x, mid_z, dx, dz, -hl, hl, y, y + WALL_H, pw, pw + 1.0, "Colums_blue", "Colums_blue")
                self._add_oriented_box(stopper_mesh, mid_x, mid_z, dx, dz, -hl, hl, y - depth, y, pw, pw + 0.4, "Stick_Red", "Stick_Red")
                # Cheek collar on u and v edges if wider than pw
                for sign in (-1.0, 1.0):
                    c0, c1 = sorted((sign * pw, sign * (tu.size / 2.0)))
                    if c1 - c0 > 0.01:
                        self._add_oriented_box(wall_mesh, u_edge_x, u_edge_z, dx, dz, -0.35, 0.0, y, y + WALL_H, c0, c1, "Colums_blue", "Colums_blue")
                        self._add_oriented_box(wall_mesh, v_edge_x, v_edge_z, dx, dz, 0.0, 0.35, y, y + WALL_H, c0, c1, "Colums_blue", "Colums_blue")

            elif lk.kind == "plates":
                # P_Modul_29 Hanging Plates (15.33 gap, Wood/Paper only; Stone falls through!)
                need_gap, along, below = BRIDGES["P_Modul_29"]
                pad_each = max(0.0, (gap - need_gap) / 2.0)
                if pad_each > 0.01:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, pad_each, y, width=5.0)
                    self._add_bridge_corridor(floor_mesh, wall_mesh, v_edge_x - dx * pad_each, v_edge_z - dz * pad_each, dx, dz, pad_each, y, width=5.0)
                mx = u_edge_x + dx * (pad_each + along)
                mz = u_edge_z + dz * (pad_each + along)
                modules.append(("P_Modul_29", [mx, y - below, mz], _turn_deg(dx, dz)))

            elif lk.kind == "paper_slabs":
                # P_Modul_41 Fragile Paper Slabs (Paper only; Wood/Stone tip and fall!)
                step = SLAB + SLAB_GAP
                need_gap = step * lk.slab_count + SLAB_GAP
                pad_each = max(0.0, (gap - need_gap) / 2.0)
                if pad_each > 0.01:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, pad_each, y, width=5.0)
                    self._add_bridge_corridor(floor_mesh, wall_mesh, v_edge_x - dx * pad_each, v_edge_z - dz * pad_each, dx, dz, pad_each, y, width=5.0)
                turn = _turn_deg(-dx, -dz)
                for k in range(lk.slab_count):
                    along = pad_each + SLAB_GAP + SLAB / 2.0 + step * k
                    mx = u_edge_x + dx * along
                    mz = u_edge_z + dz * along
                    modules.append(("P_Modul_41", [mx, y, mz], turn))

            elif lk.kind == "drawbridge":
                # P_Modul_25 Heavy Stone Drawbridge (20.0 span: 5 near + 10 gap + 5 far, Stone tips from u!)
                need_gap = 20.0
                pad_each = max(0.0, (gap - need_gap) / 2.0)
                if pad_each > 0.01:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, pad_each, y, width=5.0)
                    self._add_bridge_corridor(floor_mesh, wall_mesh, v_edge_x - dx * pad_each, v_edge_z - dz * pad_each, dx, dz, pad_each, y, width=5.0)
                mx = u_edge_x + dx * (pad_each + DRAWBRIDGE_HINGE)
                mz = u_edge_z + dz * (pad_each + DRAWBRIDGE_HINGE)
                turn = _turn_deg(-dx, -dz)
                entry = ("P_Modul_25", [mx, y, mz], turn)
                modules.append(entry)
                module_floors.append(entry)
                # Side cheek walls narrowing 7.5 -> 5.0 cleanly into Floor_Modul_25
                for sign in (-1.0, 1.0):
                    c0, c1 = sorted((sign * 2.5, sign * (tu.size / 2.0)))
                    self._add_oriented_box(wall_mesh, u_edge_x, u_edge_z, dx, dz, -0.6, 0.0, y, y + WALL_H, c0, c1, "Colums_blue", "Colums_blue")
                    self._add_oriented_box(wall_mesh, v_edge_x, v_edge_z, dx, dz, 0.0, 0.6, y, y + WALL_H, c0, c1, "Colums_blue", "Colums_blue")

            elif lk.kind == "switch_bridge":
                # P_Modul_37 Counterweight Switch Bridge (20.0 span along u->v; counterweight pad 13.77 to side!)
                need_gap = 2 * SWITCH_SPAN  # 20.0
                pad_each = max(0.0, (gap - need_gap) / 2.0)
                if pad_each > 0.01:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, pad_each, y, width=5.0)
                    self._add_bridge_corridor(floor_mesh, wall_mesh, v_edge_x - dx * pad_each, v_edge_z - dz * pad_each, dx, dz, pad_each, y, width=5.0)
                sign = 1.0 if lk.switch_side == "right" else -1.0
                out_dx, out_dz = sign * rx, sign * rz
                mid_along = pad_each + SWITCH_SPAN
                mx = u_edge_x + dx * mid_along + out_dx * SWITCH_MODULE
                mz = u_edge_z + dz * mid_along + out_dz * SWITCH_MODULE
                entry = ("P_Modul_37", [mx, y, mz], _turn_deg(out_dx, out_dz))
                modules.append(entry)
                module_floors.append(entry)
                # Fill 0.25-unit collar between Floor_Modul_37 (±9.75) and ±10.0 gap ends
                self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x + dx * pad_each, u_edge_z + dz * pad_each, dx, dz, 0.3, y, width=5.0, walls=False)
                self._add_bridge_corridor(floor_mesh, wall_mesh, v_edge_x - dx * (pad_each + 0.3), v_edge_z - dz * (pad_each + 0.3), dx, dz, 0.3, y, width=5.0, walls=False)
                # Connect switch_room tile seamlessly onto Floor_Modul_37's counterweight target pad (+8.73 along out)
                if lk.switch_room and lk.switch_room in self.tiles:
                    sr = self.tiles[lk.switch_room]
                    pad_outer_x = mx + out_dx * 8.73
                    pad_outer_z = mz + out_dz * 8.73
                    sr_near_x = sr.cx - out_dx * (sr.size / 2.0)
                    sr_near_z = sr.cz - out_dz * (sr.size / 2.0)
                    conn_len = (sr_near_x - pad_outer_x) * out_dx + (sr_near_z - pad_outer_z) * out_dz
                    if conn_len > 0.05:
                        self._add_bridge_corridor(
                            floor_mesh, wall_mesh, pad_outer_x, pad_outer_z, out_dx, out_dz, conn_len, y, width=5.0, walls=True
                        )
                    sr.open_sides.add(OPP_DIR[self._dir_name(out_dx, out_dz)])

            elif lk.kind == "paper_lift":
                # Guided 5.6x5.6 vertical glass/stone shaft around the fan rising from tu.cy to tv.cy!
                # Open at the top toward tv (direction lk.direction) and open at bottom on tu's open sides!
                rise = tv.cy - tu.cy
                sh = 2.8  # half-width of shaft (5.6 clear)
                # Build 3 chimney walls around fan from tu.cy + 5.0 up to tv.cy + 5.0 (leaving bottom entry clear,
                # and leaving top exit toward lk.direction open above tv.cy!)
                for sdir in ("+x", "-x", "+z", "-z"):
                    sdx, sdz = DIR_VEC[sdir]
                    # Bottom lip starts at tu.cy + 4.5 if tile side is open, else tu.cy
                    bot = tu.cy + 4.8 if sdir in tu.open_sides else tu.cy
                    # Top ends at tv.cy on exit side (so ball rolls cleanly onto tv!), else tv.cy + 5.0
                    top = tv.cy if sdir == lk.direction else tv.cy + 5.0
                    if top > bot + 0.1:
                        self._add_oriented_box(
                            wall_mesh, tu.cx, tu.cz, sdx, sdz,
                            sh, sh + 0.6, bot, top, -sh - 0.6, sh + 0.6,
                            "Tower_Floor_Side", "Tower_Floor_Side",
                        )
                # Bridge lip from shaft edge (sh) to tv's near edge at height tv.cy
                lip_start_x = tu.cx + dx * sh
                lip_start_z = tu.cz + dz * sh
                lip_len = (v_edge_x - lip_start_x) * dx + (v_edge_z - lip_start_z) * dz
                if lip_len > 0.05:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, lip_start_x, lip_start_z, dx, dz, lip_len, tv.cy, width=5.6)

            elif lk.kind == "drop":
                # One-way drop chute from upper tile tu down to lower tile tv (ΔY = tu.cy - tv.cy)
                # Extend a short exit lip from tu and build outer guard rails so the ball lands squarely on tv!
                lip_len = max(0.0, gap - 4.5)
                if lip_len > 0.05:
                    self._add_bridge_corridor(floor_mesh, wall_mesh, u_edge_x, u_edge_z, dx, dz, lip_len, tu.cy, width=5.6)
                # High backstop wall behind landing tile tv on far side is already covered by tv's closed walls.

        # --- C. Build vertical box drop chutes (guided collar guiding pushed box straight onto landing tile) ---
        for ch in self.chutes:
            tb = self.tiles[ch.box_tile]
            tl = self.tiles[ch.landing_tile]
            dx, dz = DIR_VEC[ch.direction]
            # Flush cross-axis rails matching tb.guide_width (default 5.6 -> 2.8 half-width) eliminate any snag lip
            # while suppressing yaw spin; generous along-axis (6.1) lets the box tip cleanly off tb!
            sh_along = 3.05
            sh_cross = (tb.guide_width / 2.0) if tb.guide_width is not None else 2.80
            bot = tl.cy + 5.6   # 0.6 clearance above 5.0 box prevents any bounce-tilt edge catch under chute lip!
            top = tb.cy + 4.5
            for sdir in ("+x", "-x", "+z", "-z"):
                sdx, sdz = DIR_VEC[sdir]
                is_along = (sdx * dx + sdz * dz) != 0
                sh_this = sh_along if is_along else sh_cross
                sh_perp = sh_cross if is_along else sh_along
                s_top = tb.cy if sdir == OPP_DIR[ch.direction] else top
                if s_top > bot + 0.1:
                    self._add_oriented_box(
                        wall_mesh, tl.cx, tl.cz, sdx, sdz,
                        sh_this, sh_this + 0.5, bot, s_top, -sh_perp - 0.5, sh_perp + 0.5,
                        "Tower_Floor_Side", "Tower_Floor_Side",
                    )

        # --- D. Place P_Box crates, Free Balls, and Rewards ---
        for br in self.box_starts:
            t = self.tiles[br]
            elements.append(("P_Box", [t.cx, t.cy + ELEMENT_LIFT["P_Box"], t.cz], 0.0))
        for fb in self.free_balls:
            t = self.tiles[fb.start_room]
            elements.append((f"P_Ball_{fb.kind}", [t.cx, t.cy + ELEMENT_LIFT[f"P_Ball_{fb.kind}"], t.cz], 0.0))
        for ep in self.extra_points:
            t = self.tiles[ep]
            elements.append(("P_Extra_Point", [t.cx, t.cy + ELEMENT_LIFT["P_Extra_Point"], t.cz], 0.0))
        for el in self.extra_lives:
            t = self.tiles[el]
            elements.append(("P_Extra_Life", [t.cx, t.cy + ELEMENT_LIFT["P_Extra_Life"], t.cz], 0.0))

        # --- E. Assemble manifest.json using stock extracted Ballance assets ---
        used_kinds = sorted({k for k, _, _ in elements + modules})
        used_mod_kinds = sorted({k for k, _, _ in module_floors})
        assets = Assets(out_dir, used_kinds, used_mod_kinds, elements_dir)

        floor_mesh.write(out_dir / "puzzle_floors.obj")
        wall_mesh.write(out_dir / "puzzle_walls.obj")
        has_stoppers = stopper_mesh.face_count > 0
        if has_stoppers:
            stopper_mesh.write(out_dir / "puzzle_stoppers.obj")

        manifest = Manifest()
        # Markers: Start & Resetpoint at start_tile
        assert self.start_tile and self.goal_tile
        st = self.tiles[self.start_tile]
        sdx, sdz = DIR_VEC[self.start_dir]
        s_heading = _turn_deg(sdx, sdz)
        manifest.add(
            "PS_FourFlames_01",
            assets.mesh("PS_FourFlames"),
            [st.cx, st.cy - ROAD_ABOVE_MARKER, st.cz],
            ["PS_Levelstart"],
            turn=s_heading - 90.0,
        )
        manifest.add(
            "PR_Resetpoint_01",
            assets.mesh("PR_Resetpoint"),
            [st.cx, st.cy - ROAD_ABOVE_MARKER + FIRST_RESET_ABOVE, st.cz],
            ["PR_Resetpoints"],
            turn=s_heading + 180.0,
        )

        # Balloon finish attached to goal_tile along goal_dir!
        gt = self.tiles[self.goal_tile]
        gdx, gdz = DIR_VEC[self.goal_dir]
        g_edge_x = gt.cx + gdx * (gt.size / 2.0)
        g_edge_z = gt.cz + gdz * (gt.size / 2.0)
        balloon_res = resource("Balloon")
        b_marker = balloon_res["parts"][0]
        bx = g_edge_x + gdx * BALLOON_REACH
        bz = g_edge_z + gdz * BALLOON_REACH
        manifest.add(
            "PE_Balloon_01",
            assets.mesh(b_marker["name"]),
            [bx, gt.cy - BALLOON_BELOW_ROAD, bz],
            b_marker["groups"],
            turn=_turn_deg(gdx, gdz) + balloon_res["placement"]["yaw_offset"],
        )

        # Custom puzzle floors, walls, and stoppers
        manifest.add("A01_Floor_01", "puzzle_floors.obj", [0.0, 0.0, 0.0], STONE_FLOOR_GROUPS)
        manifest.add("A01_Floor_Walls", "puzzle_walls.obj", [0.0, 0.0, 0.0], STONE_FLOOR_GROUPS)
        if has_stoppers:
            manifest.add("A01_Stopper_01", "puzzle_stoppers.obj", [0.0, 0.0, 0.0], STOPPER_GROUPS)

        # Native fan housings
        for idx, pos in enumerate(fan_housings, 1):
            manifest.add(f"A01_Floor_Modul_18_{idx:02d}", assets.mesh("Floor_Modul_18"), pos, STONE_FLOOR_GROUPS)
        if fan_housings:
            manifest.materials.update(("Modul18_Top", "Modul18_Gitter"))

        # Native module floors & stoppers (P_Modul_25, P_Modul_37)
        for kind, pos, turn in module_floors:
            for mf in MODULE_FLOORS.get(kind, []):
                n = manifest.number(mf.name)
                manifest.add(f"{mf.name}_{n:02d}", assets.mesh(mf.name), pos, mf.groups, visible=mf.visible, turn=turn)

        # Stock PH elements & modules (all in Sector_01)
        for kind, pos, turn in elements + modules:
            n = manifest.number(kind)
            manifest.add(f"{kind}_{n:02d}", assets.mesh(kind), pos, [kind, "Sector_01"], turn=turn)

        # Materials used by our puzzle surfaces
        manifest.materials.update(
            FLOOR_MATERIALS
            | {"Floor_Top_Checkpoint", "Colums_blue", "Tower_Floor_Side", "Stick_Stripes", "Stick_Red"}
        )

        # DepthTestCubes (fall zone 25..60 below lowest floor)
        xs = [t.cx for t in self.tiles.values()] + [bx]
        zs = [t.cz for t in self.tiles.values()] + [bz]
        ys = [t.cy for t in self.tiles.values()]
        x0, x1 = min(xs) - FALL_MARGIN, max(xs) + FALL_MARGIN
        z0, z1 = min(zs) - FALL_MARGIN, max(zs) + FALL_MARGIN
        min_y = min(ys)
        write_box(out_dir / "fall_01.obj", (x0, x1, min_y - FALL_BOTTOM, min_y - FALL_TOP, z0, z1))
        manifest.add("Quader01", "fall_01.obj", [0.0, 0.0, 0.0], ["DepthTestCubes"], visible=False)

        # SkyLayer
        if assets.has("SkyLayer"):
            manifest.add(
                "SkyLayer",
                assets.mesh("SkyLayer"),
                [(x0 + x1) / 2.0, min_y - SKY_BELOW, (z0 + z1) / 2.0],
                [],
                visible=False,
            )
            manifest.materials.add("SkyLayer")

        presets = load_materials()
        # Keep only materials present in presets + FLAMES_TEXTURE (1-sector level without PC_TwoFlames!)
        mat_list = [m for m in presets if m["name"] in manifest.materials] + [FLAMES_TEXTURE]
        all_groups = list(LEVEL_GROUPS) + ["Sector_01"] + used_kinds
        # Deduplicate while preserving order
        seen_g: set[str] = set()
        groups_json = []
        for g in all_groups:
            if g not in seen_g:
                seen_g.add(g)
                groups_json.append({"name": g})

        manifest_doc = {
            "version": 1,
            "document": {"name": self.name, "kind": "objects"},
            "materials": mat_list,
            "groups": groups_json,
            "scenes": [{"name": self.name, "objects": manifest.objects}],
        }
        (out_dir / "manifest.json").write_text(json.dumps(manifest_doc, indent=2) + "\n", encoding="utf-8")

        # Pack raw NMO and compress to Virtools v8 zlib-9
        raw_nmo = out_dir / "Level_01_raw.NMO"
        final_nmo = out_nmo.resolve() if out_nmo else (out_dir / "Level_01.NMO")
        env = dict(**{"NMO_DATA_DIR": str(libnmo_root / "data")})
        import os
        full_env = {**os.environ, **env}

        subprocess.run(
            [str(nmo_bin), "patch", "apply", "--project", str(out_dir / "manifest.json"), "-o", str(raw_nmo)],
            env=full_env,
            check=True,
        )
        subprocess.run(
            [str(nmo_bin), "convert", "copy", "--compress", "9", "--validate", "-o", str(final_nmo), str(raw_nmo)],
            env=full_env,
            check=True,
        )
        subprocess.run(
            [str(nmo_bin), "validate", "all", str(final_nmo)],
            env=full_env,
            check=True,
        )
        # Also keep Level_01.NMO in out_dir for ballance.verify.play / checkpoint_pool
        if final_nmo != (out_dir / "Level_01.NMO"):
            shutil.copyfile(final_nmo, out_dir / "Level_01.NMO")

        # Write route_sectors.json so ballance.verify.play / harness recognize Sector 1's starting ball
        (out_dir / "route_sectors.json").write_text(
            json.dumps([{"sector": 1, "ball": self.start_ball}], indent=2) + "\n",
            encoding="utf-8",
        )
        return {
            "nmo": final_nmo,
            "out_dir": out_dir,
            "tiles": {tid: (t.cx, t.cy, t.cz) for tid, t in self.tiles.items()},
            "balloon": (bx, gt.cy, bz),
            "size_bytes": final_nmo.stat().st_size,
        }

    # --- Geometry Helpers ---
    @staticmethod
    def _dir_name(dx: float, dz: float) -> DirName:
        if dx > 0.5:
            return "+x"
        if dx < -0.5:
            return "-x"
        if dz > 0.5:
            return "+z"
        return "-z"

    def _add_oriented_box(
        self,
        mesh: Any,
        ox: float,
        oz: float,
        dx: float,
        dz: float,
        a0: float,
        a1: float,
        y0: float,
        y1: float,
        c0: float,
        c1: float,
        top_mat: str,
        side_mat: str,
    ) -> None:
        """Axis-aligned box expressed in (along=(dx,dz), right=(dz,-dx)) local coordinates."""
        rx, rz = _right_of(dx, dz)
        corners_x = [ox + dx * a + rx * c for a in (a0, a1) for c in (c0, c1)]
        corners_z = [oz + dz * a + rz * c for a in (a0, a1) for c in (c0, c1)]
        _add_textured_box(mesh, min(corners_x), max(corners_x), y0, y1, min(corners_z), max(corners_z), top_mat, side_mat)

    def _add_bridge_corridor(
        self,
        floor_mesh: Any,
        wall_mesh: Any,
        sx: float,
        sz: float,
        dx: float,
        dz: float,
        length: float,
        y: float,
        *,
        width: float = 5.6,
        walls: bool = True,
    ) -> None:
        hw = width / 2.0
        self._add_oriented_box(floor_mesh, sx, sz, dx, dz, 0.0, length, y - FLOOR_D, y, -hw, hw, "Floor_Top_Boderless", "Floor_Side")
        if walls:
            self._add_oriented_box(wall_mesh, sx, sz, dx, dz, 0.0, length, y, y + WALL_H, -hw - WALL_T, -hw, "Colums_blue", "Colums_blue")
            self._add_oriented_box(wall_mesh, sx, sz, dx, dz, 0.0, length, y, y + WALL_H, hw, hw + WALL_T, "Colums_blue", "Colums_blue")
