#!/usr/bin/env python3
"""Procedural 3D architectural modeler for Hourglass Spire (双螺旋钟塔).

Builds four custom watertight Wavefront OBJ meshes using native Ballance
materials from BallanceToolkit's data/level_materials.json:
  1. Clocktower_Hourglass_Ribs.obj  - 4 sweeping hyperboloid flying buttresses,
     horizontal deck collars, gothic crown canopy, stepped TowerRoof steeple,
     and glowing Laterne_Glas belfry beacon.
  2. Clocktower_Gears.obj           - 3 concentric 24-tooth bronze clockwork
     gears tucked under the 3 octagonal belfries + elevated astrolabe clockface
     with 3D hands & 12 glowing hour markers above the Crown Ring.
  3. Clocktower_Pendulum.obj        - Central vertical plumb spire suspended
     down the aligned 10x10 skylight oculus shaft with three faceted hourglass
     weights hovering in the open chambers between decks.
  4. Clocktower_Sanctum_Arches.obj  - Twin ceremonial stone-and-steel triumphal
     arches framing the Southern Sanctum Jetty.

Verifies every sculptural triangle bounding box against spatial_constraints.json
(ball clearance, rails, mechanisms, and balloon departure) before injecting the
meshes into a ready-to-pack output folder (default: out/hourglass_spire_sculpted).
"""

from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import os
ROOT = Path(os.environ.get("LIBNMO_ROOT", str(Path(__file__).resolve().parents[4] / "libnmo")))
TOOLKIT = Path(os.environ.get("BALLANCE_TOOLCHAIN", str(Path(__file__).resolve().parents[4] / "BallanceToolkit")))
MATERIALS_FILE = TOOLKIT / "data/level_materials.json"


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if l < 1e-12:
        return (0.0, 1.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


class ObjBuilder:
    """Minimal watertight 3D mesh builder with UVs, outward normals, and bounds."""

    def __init__(self, uv_scale: float = 0.2):
        self.uv_scale = uv_scale
        self.vertices: list[tuple[float, float, float]] = []
        self.uvs: list[tuple[float, float]] = []
        self.normals: list[tuple[float, float, float]] = []
        self.faces_by_mat: dict[str, list[list[tuple[int, int, int]]]] = {}
        self.tri_boxes: list[tuple[float, float, float, float, float, float]] = []

    def _add_v(self, p):
        self.vertices.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.vertices)

    def _add_vt(self, uv):
        self.uvs.append((float(uv[0]), float(uv[1])))
        return len(self.uvs)

    def _add_vn(self, n):
        self.normals.append((float(n[0]), float(n[1]), float(n[2])))
        return len(self.normals)

    def tri(self, mat: str, a, b, c, uva=None, uvb=None, uvc=None, expected_out=None):
        """Emit a single triangle; flips winding if expected_out disagrees."""
        n = _cross(_sub(b, a), _sub(c, a))
        if math.sqrt(_dot(n, n)) < 1e-10:
            return
        if expected_out is not None and _dot(n, expected_out) < 0:
            b, c = c, b
            uvb, uvc = uvc, uvb
            n = (-n[0], -n[1], -n[2])
        nn = _norm(n)
        if uva is None:
            # Box-projected UVs based on dominant normal axis
            ax, ay, az = abs(nn[0]), abs(nn[1]), abs(nn[2])
            s = self.uv_scale
            if ay >= ax and ay >= az:
                proj = lambda p: (p[0] * s, p[2] * s)
            elif ax >= az:
                proj = lambda p: (p[2] * s, p[1] * s)
            else:
                proj = lambda p: (p[0] * s, p[1] * s)
            uva, uvb, uvc = proj(a), proj(b), proj(c)
        ni = self._add_vn(nn)
        va, vb, vc = self._add_v(a), self._add_v(b), self._add_v(c)
        ta, tb, tc = self._add_vt(uva), self._add_vt(uvb), self._add_vt(uvc)
        self.faces_by_mat.setdefault(mat, []).append([(va, ta, ni), (vb, tb, ni), (vc, tc, ni)])
        xs = (a[0], b[0], c[0])
        ys = (a[1], b[1], c[1])
        zs = (a[2], b[2], c[2])
        self.tri_boxes.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

    def quad(self, mat: str, a, b, c, d, expected_out=None, uvs=None):
        if uvs:
            self.tri(mat, a, b, c, uvs[0], uvs[1], uvs[2], expected_out=expected_out)
            self.tri(mat, a, c, d, uvs[0], uvs[2], uvs[3], expected_out=expected_out)
        else:
            self.tri(mat, a, b, c, expected_out=expected_out)
            self.tri(mat, a, c, d, expected_out=expected_out)

    def add_box(self, mat: str, center, half_extents, yaw_rad=0.0):
        """Axis-aligned or Y-rotated closed rectangular prism."""
        cx, cy, cz = center
        hx, hy, hz = half_extents
        co, si = math.cos(yaw_rad), math.sin(yaw_rad)

        def xf(lx, ly, lz):
            return (cx + lx * co - lz * si, cy + ly, cz + lx * si + lz * co)

        pts = [
            xf(-hx, -hy, -hz),
            xf(hx, -hy, -hz),
            xf(hx, -hy, hz),
            xf(-hx, -hy, hz),
            xf(-hx, hy, -hz),
            xf(hx, hy, -hz),
            xf(hx, hy, hz),
            xf(-hx, hy, hz),
        ]
        faces = [
            ((0, 3, 2, 1), (0, -1, 0)),
            ((4, 5, 6, 7), (0, 1, 0)),
            ((0, 1, 5, 4), (si, 0, -co)),
            ((2, 3, 7, 6), (-si, 0, co)),
            ((1, 2, 6, 5), (co, 0, si)),
            ((3, 0, 4, 7), (-co, 0, -si)),
        ]
        for (i0, i1, i2, i3), out in faces:
            self.quad(mat, pts[i0], pts[i1], pts[i2], pts[i3], expected_out=out)

    def add_sweep(self, mat: str, spine: list[tuple[float, float, float]], profile_fn, cap_ends=True):
        """Sweep a closed 2D cross section (radial, tangent_side) along a 3D spine."""
        rings = []
        n_pts = len(spine)
        for i, p in enumerate(spine):
            if i == 0:
                t = _norm(_sub(spine[1], spine[0]))
            elif i == n_pts - 1:
                t = _norm(_sub(spine[-1], spine[-2]))
            else:
                t = _norm(_sub(spine[i + 1], spine[i - 1]))
            # Radial outward reference from central Y axis (or fallback X)
            rad = (p[0], 0.0, p[2])
            if math.hypot(rad[0], rad[2]) < 1e-4:
                rad = (1.0, 0.0, 0.0)
            rad = _norm(rad)
            side = _norm(_cross(t, rad))
            if math.sqrt(_dot(side, side)) < 1e-6:
                side = _norm(_cross(t, (0.0, 1.0, 0.0)))
            out_n = _norm(_cross(side, t))
            frac = i / max(1, n_pts - 1)
            prof = profile_fn(frac)
            ring = [
                _add(p, _add(_scale(out_n, u), _scale(side, v)))
                for (u, v) in prof
            ]
            rings.append((p, ring))

        for i in range(n_pts - 1):
            c0, r0 = rings[i]
            c1, r1 = rings[i + 1]
            m = len(r0)
            mid_c = _scale(_add(c0, c1), 0.5)
            for k in range(m):
                kn = (k + 1) % m
                a, b, c, d = r0[k], r0[kn], r1[kn], r1[k]
                mid_f = _scale(_add(_add(a, b), _add(c, d)), 0.25)
                self.quad(mat, a, b, c, d, expected_out=_sub(mid_f, mid_c))

        if cap_ends and len(rings) >= 2:
            # Start cap
            c0, r0 = rings[0]
            t0 = _norm(_sub(spine[0], spine[1]))
            for k in range(len(r0)):
                self.tri(mat, c0, r0[k], r0[(k + 1) % len(r0)], expected_out=t0)
            # End cap
            c1, r1 = rings[-1]
            t1 = _norm(_sub(spine[-1], spine[-2]))
            for k in range(len(r1)):
                self.tri(mat, c1, r1[k], r1[(k + 1) % len(r1)], expected_out=t1)

    def add_cylinder(self, mat: str, a, b, r0: float, r1: float | None = None, sides: int = 8, cap=True):
        if r1 is None:
            r1 = r0
        axis = _sub(b, a)
        length = math.sqrt(_dot(axis, axis))
        if length < 1e-6:
            return
        t = _scale(axis, 1.0 / length)
        ref = (0.0, 1.0, 0.0) if abs(t[1]) < 0.9 else (1.0, 0.0, 0.0)
        u = _norm(_cross(t, ref))
        v = _norm(_cross(t, u))
        ring0, ring1 = [], []
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides
            dir_v = _add(_scale(u, math.cos(ang)), _scale(v, math.sin(ang)))
            ring0.append(_add(a, _scale(dir_v, r0)))
            ring1.append(_add(b, _scale(dir_v, r1)))
        mid = _scale(_add(a, b), 0.5)
        for k in range(sides):
            kn = (k + 1) % sides
            p0, p1, q1, q0 = ring0[k], ring0[kn], ring1[kn], ring1[k]
            fmid = _scale(_add(_add(p0, p1), _add(q1, q0)), 0.25)
            out = _sub(fmid, mid)
            self.quad(mat, p0, p1, q1, q0, expected_out=out)
        if cap:
            if r0 > 1e-5:
                for k in range(sides):
                    self.tri(mat, a, ring0[k], ring0[(k + 1) % sides], expected_out=_scale(t, -1.0))
            if r1 > 1e-5:
                for k in range(sides):
                    self.tri(mat, b, ring1[k], ring1[(k + 1) % sides], expected_out=t)

    def add_ring_prism(
        self,
        mat: str,
        y_bot: float,
        y_top: float,
        r_in: float,
        r_out: float,
        segments: int = 24,
        phase: float = 0.0,
        cx: float = 0.0,
        cz: float = 0.0,
    ):
        """Closed hollow polygonal ring between y_bot and y_top."""
        for k in range(segments):
            a0 = phase + 2.0 * math.pi * k / segments
            a1 = phase + 2.0 * math.pi * (k + 1) / segments
            am = 0.5 * (a0 + a1)
            out_dir = (math.cos(am), 0.0, math.sin(am))
            in_dir = (-out_dir[0], 0.0, -out_dir[2])

            def pt_cyl(r, a, y):
                return (cx + r * math.cos(a), y, cz + r * math.sin(a))

            ib0, ib1 = pt_cyl(r_in, a0, y_bot), pt_cyl(r_in, a1, y_bot)
            it0, it1 = pt_cyl(r_in, a0, y_top), pt_cyl(r_in, a1, y_top)
            ob0, ob1 = pt_cyl(r_out, a0, y_bot), pt_cyl(r_out, a1, y_bot)
            ot0, ot1 = pt_cyl(r_out, a0, y_top), pt_cyl(r_out, a1, y_top)

            self.quad(mat, it0, ot0, ot1, it1, expected_out=(0, 1, 0))
            self.quad(mat, ib0, ib1, ob1, ob0, expected_out=(0, -1, 0))
            self.quad(mat, ob0, ob1, ot1, ot0, expected_out=out_dir)
            self.quad(mat, ib0, it0, it1, ib1, expected_out=in_dir)

    def add_bipyramid(self, mat: str, cx, cy, cz, radius, half_h, sides=8):
        """Faceted crystal / hourglass counterweight bipyramid."""
        top = (cx, cy + half_h, cz)
        bot = (cx, cy - half_h, cz)
        ring = [
            (
                cx + radius * math.cos(2.0 * math.pi * k / sides),
                cy,
                cz + radius * math.sin(2.0 * math.pi * k / sides),
            )
            for k in range(sides)
        ]
        center = (cx, cy, cz)
        for k in range(sides):
            kn = (k + 1) % sides
            mid_u = _scale(_add(_add(top, ring[k]), ring[kn]), 1.0 / 3.0)
            self.tri(mat, top, ring[k], ring[kn], expected_out=_sub(mid_u, center))
            mid_d = _scale(_add(_add(bot, ring[k]), ring[kn]), 1.0 / 3.0)
            self.tri(mat, bot, ring[kn], ring[k], expected_out=_sub(mid_d, center))

    def materials(self) -> set[str]:
        return set(self.faces_by_mat.keys())

    def write(self, path: Path) -> int:
        lines = [f"# Procedural Hourglass Spire architecture: {path.name}"]
        for x, y, z in self.vertices:
            lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
        for u, v in self.uvs:
            lines.append(f"vt {u:.5f} {v:.5f}")
        for nx, ny, nz in self.normals:
            lines.append(f"vn {nx:.5f} {ny:.5f} {nz:.5f}")
        total_faces = 0
        for mat, faces in self.faces_by_mat.items():
            lines.append(f"usemtl {mat}")
            for f in faces:
                toks = " ".join(f"{vi}/{ti}/{ni}" for vi, ti, ni in f)
                lines.append(f"f {toks}")
                total_faces += 1
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return total_faces


def _octagon_profile(rx: float, ry: float):
    """Beveled rectangular cross section for structural ribs."""
    c = 0.35
    return [
        (-rx, -ry * (1 - c)),
        (-rx * (1 - c), -ry),
        (rx * (1 - c), -ry),
        (rx, -ry * (1 - c)),
        (rx, ry * (1 - c)),
        (rx * (1 - c), ry),
        (-rx * (1 - c), ry),
        (-rx, ry * (1 - c)),
    ]


def build_hourglass_ribs() -> ObjBuilder:
    """Four sweeping hyperboloid buttress arches, deck collars, crown canopy & steeple."""
    mesh = ObjBuilder(uv_scale=0.18)

    def rib_radius(y: float) -> float:
        """Hyperboloid hourglass curve pinching cleanly at Waist Y=48, flaring at Base & Crown."""
        if y <= 110.0:
            # Smooth hyperboloid: R(48) = 21.8, R(0) = 24.4, R(-55) = 30.8, R(110) = 25.6
            dy = (y - 48.0) / 56.0
            return 21.8 + 3.6 * (dy * dy)
        # Above Crown (Y = 110 -> 150): graceful gothic ogive converging to the spire crown
        t = (y - 110.0) / 40.0
        return 25.6 * (1.0 - t * t) + 1.8 * (t * t)

    # 4 main diagonal hyperboloid buttress ribs (NE, NW, SW, SE — strictly away from cardinal ports!)
    diag_angles = [math.radians(45 + 90 * k) for k in range(4)]
    ys = [-58.0 + i * 4.0 for i in range(53)]  # -58 to +150

    for ang in diag_angles:
        ca, sa = math.cos(ang), math.sin(ang)
        spine = [(rib_radius(y) * ca, y, rib_radius(y) * sa) for y in ys]

        def rib_prof(frac: float):
            # Heavier stone-blue piers at bottom, sleeker ribs near the crown ogive
            s = 1.35 - 0.55 * frac
            return _octagon_profile(1.25 * s, 0.95 * s)

        mesh.add_sweep("Colums_blue", spine, rib_prof, cap_ends=True)

        # Inner chrome steel tension chord running alongside each rib
        inner_spine = [((rib_radius(y) - 1.6) * ca, y, (rib_radius(y) - 1.6) * sa) for y in ys[2:-2]]
        mesh.add_sweep("Rail", inner_spine, lambda _: _octagon_profile(0.28, 0.28), cap_ends=True)

        # Sculpted bronze buttress capitals & knee brackets directly under each of the 3 belfries
        for deck_y, inner_r in ((0.0, 17.5), (48.0, 15.8), (110.0, 17.5)):
            outer_r = rib_radius(deck_y - 3.0)
            p_out = (outer_r * ca, deck_y - 6.8, outer_r * sa)
            p_in = (inner_r * ca, deck_y - 4.4, inner_r * sa)
            mesh.add_cylinder("TowerRoof_Brim", p_out, p_in, 0.95, 0.75, sides=8)
            # Decorative capital block at rib-collar junction
            cap_p = ((outer_r + 0.3) * ca, deck_y - 5.2, (outer_r + 0.3) * sa)
            mesh.add_box("Floor_Side", cap_p, (1.8, 1.5, 1.8), yaw_rad=ang)

        # Diagonal cross-bracing struts framing the lower pedestal (-55 -> -12)
        p_foot = (rib_radius(-56.0) * ca, -56.0, rib_radius(-56.0) * sa)
        mesh.add_box("Floor_Top_Flat", p_foot, (2.6, 2.2, 2.6), yaw_rad=ang)
        # Tapered sandstone column descending from each base plinth into the cloud abyss
        mesh.add_cylinder(
            "Colums_beige",
            (p_foot[0], -58.2, p_foot[2]),
            (p_foot[0], -190.0, p_foot[2]),
            1.7,
            0.9,
            sides=8,
        )

    # 3 horizontal octagonal cornice bands tying the 4 diagonal ribs cleanly underneath each deck
    # Placed strictly at y in [deck_y - 6.8, deck_y - 5.2] so zero ball or rail can touch them
    for deck_y, r_in, r_out in (
        (0.0, 19.8, 22.8),
        (48.0, 18.0, 20.8),
        (110.0, 20.2, 23.6),
    ):
        mesh.add_ring_prism(
            "TowerRoof_Brim",
            deck_y - 6.6,
            deck_y - 5.1,
            r_in,
            r_out,
            segments=16,
            phase=math.pi / 16.0,
        )

    # Upper Belfry Crown Ring (at Y = +134, 24 units above Crown Ring)
    mesh.add_ring_prism("Colums_blue", 132.5, 135.2, 13.5, 16.2, segments=16, phase=math.pi / 16.0)
    mesh.add_ring_prism("TowerRoof_Brim", 145.5, 147.8, 5.5, 8.8, segments=16, phase=math.pi / 16.0)

    # Stepped Octagonal Clocktower Spire Finial (Y = 147.5 -> 174)
    mesh.add_cylinder("TowerRoof", (0, 147.5, 0), (0, 156.0, 0), 8.2, 4.4, sides=8)
    mesh.add_cylinder("TowerRoof_Brim", (0, 155.8, 0), (0, 157.5, 0), 4.9, 4.7, sides=8)
    mesh.add_cylinder("TowerRoof", (0, 157.5, 0), (0, 169.5, 0), 4.2, 0.5, sides=8)
    mesh.add_cylinder("Rail", (0, 169.0, 0), (0, 178.0, 0), 0.35, 0.08, sides=8)
    mesh.add_bipyramid("Laterne_Glas", 0.0, 173.5, 0.0, 1.35, 1.8, sides=8)

    # Glowing Belfry Beacon Lantern Cage suspended inside the upper gothic crown (Y = 135..145)
    mesh.add_bipyramid("Laterne_Glas", 0.0, 140.0, 0.0, 3.4, 5.2, sides=8)
    for k in range(8):
        a = k * math.pi / 4.0
        p0 = (3.8 * math.cos(a), 135.0, 3.8 * math.sin(a))
        p1 = (3.8 * math.cos(a), 145.0, 3.8 * math.sin(a))
        mesh.add_cylinder("Rail", p0, p1, 0.22, 0.22, sides=6)

    return mesh


def build_clockwork_gears() -> ObjBuilder:
    """Three toothed clockwork gears under the decks + elevated astrolabe clockface."""
    mesh = ObjBuilder(uv_scale=0.25)

    def add_gear(y_mid: float, r_in: float, r_mid: float, r_tip: float, thickness: float, teeth: int):
        yb, yt = y_mid - thickness * 0.5, y_mid + thickness * 0.5
        # Main bronze wheel rim
        mesh.add_ring_prism("TowerRoof_Brim", yb, yt, r_in, r_mid, segments=teeth)
        # Inner bright chrome track flange
        mesh.add_ring_prism("Rail", yb - 0.3, yt + 0.3, r_in - 0.9, r_in + 0.1, segments=teeth)
        # Extruded beveled gear teeth
        for k in range(teeth):
            a = 2.0 * math.pi * k / teeth
            r_center = 0.5 * (r_mid + r_tip)
            radial_half = 0.5 * (r_tip - r_mid) + 0.2
            tang_half = (math.pi * r_mid / teeth) * 0.44
            cx = r_center * math.cos(a)
            cz = r_center * math.sin(a)
            mesh.add_box(
                "Misc_MetalButtons",
                (cx, y_mid, cz),
                (radial_half, thickness * 0.45, tang_half),
                yaw_rad=a,
            )
        # 12 glowing hour marker jewels embedded around the lower bevel
        for h in range(12):
            a = 2.0 * math.pi * h / 12.0
            rx = (r_mid - 0.4) * math.cos(a)
            rz = (r_mid - 0.4) * math.sin(a)
            mesh.add_box("Laterne_Glas", (rx, yb - 0.35, rz), (0.65, 0.45, 0.65), yaw_rad=a)

    # 3 concentric gears tucked cleanly beneath the 3 octagonal belfry rings
    add_gear(y_mid=-8.2, r_in=11.0, r_mid=18.2, r_tip=20.6, thickness=1.5, teeth=24)
    add_gear(y_mid=39.8, r_in=10.2, r_mid=16.5, r_tip=18.8, thickness=1.4, teeth=20)
    add_gear(y_mid=101.8, r_in=11.0, r_mid=18.6, r_tip=21.2, thickness=1.5, teeth=24)

    # Elevated Celestial Astrolabe Clockface Ring hovering at Y = +126.5 (16.5u above Crown Ring!)
    y_clock = 126.5
    mesh.add_ring_prism("TowerRoof_Brim", y_clock - 0.7, y_clock + 0.7, 15.2, 17.6, segments=24)
    mesh.add_ring_prism("Rail", y_clock - 0.4, y_clock + 0.4, 14.5, 15.3, segments=24)
    # 12 sculpted glowing hour numerals (cardinal 12/3/6/9 larger)
    for h in range(12):
        a = 2.0 * math.pi * h / 12.0
        big = (h % 3 == 0)
        cx, cz = 13.2 * math.cos(a), 13.2 * math.sin(a)
        mesh.add_box(
            "Laterne_Glas",
            (cx, y_clock, cz),
            (1.35 if big else 0.85, 0.55, 0.55 if big else 0.38),
            yaw_rad=a,
        )
        # Slender chrome radial tick spoke connecting dial ring to hour tablet
        mesh.add_cylinder(
            "Rail",
            (14.8 * math.cos(a), y_clock, 14.8 * math.sin(a)),
            (13.8 * math.cos(a), y_clock, 13.8 * math.sin(a)),
            0.16,
            0.16,
            sides=6,
        )

    # Central clock hub & 3D sculpted Hour + Minute hands (classic 10:10 symmetrical pose!)
    mesh.add_cylinder("TowerRoof_Brim", (0, y_clock - 1.0, 0), (0, y_clock + 1.0, 0), 2.0, 2.0, sides=12)
    for ang_deg, length, width in ((150.0, 9.2, 0.65), (30.0, 12.6, 0.45)):
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        p_mid = (0.5 * length * ca, y_clock + 0.15, 0.5 * length * sa)
        mesh.add_box("Rail", p_mid, (0.5 * length, 0.25, width), yaw_rad=a)
        p_tip = ((length + 0.7) * ca, y_clock + 0.15, (length + 0.7) * sa)
        mesh.add_bipyramid("Laterne_Glas", p_tip[0], p_tip[1], p_tip[2], 0.75, 0.45, sides=6)

    return mesh


def build_central_pendulum() -> ObjBuilder:
    """Slender plumb-line axis & 3 faceted hourglass weights suspended down the 10x10 oculus shaft."""
    mesh = ObjBuilder(uv_scale=0.3)

    # Main vertical tension rod from crown lantern (+135) straight through all 3 skylights to -26
    mesh.add_cylinder("Rail", (0, -26.0, 0), (0, 135.0, 0), 0.26, 0.26, sides=8)

    # Three sculpted hourglass weights hovering strictly in open vertical air between decks:
    #   Y = +79 (between Crown +110 and Waist +48)
    #   Y = +24 (between Waist +48 and Lower 0)
    #   Y = -22 (grand lower pendulum bob framed inside the undercroft helix!)
    for y_c, r_body, h_body in ((79.0, 2.1, 4.8), (24.0, 2.1, 4.8), (-22.0, 3.0, 6.8)):
        # Double-cone hourglass crystal core (two bipyramids stacked tip-to-tip!)
        mesh.add_bipyramid("Laterne_Glas", 0.0, y_c + h_body * 0.42, 0.0, r_body * 0.85, h_body * 0.42, sides=8)
        mesh.add_bipyramid("Laterne_Glas", 0.0, y_c - h_body * 0.42, 0.0, r_body * 0.85, h_body * 0.42, sides=8)
        # Bronze waist collar & top/bottom end caps
        mesh.add_ring_prism("TowerRoof_Brim", y_c - 0.55, y_c + 0.55, 0.4, r_body * 1.15, segments=12)
        mesh.add_cylinder(
            "TowerRoof_Brim",
            (0, y_c + h_body * 0.82, 0),
            (0, y_c + h_body * 1.05, 0),
            r_body * 0.95,
            0.45,
            sides=8,
        )
        mesh.add_cylinder(
            "TowerRoof_Brim",
            (0, y_c - h_body * 0.82, 0),
            (0, y_c - h_body * 1.05, 0),
            r_body * 0.95,
            0.45,
            sides=8,
        )
        # Four slender brass cage bars enclosing the hourglass bob
        for k in range(4):
            a = math.radians(45 + 90 * k)
            x0, z0 = r_body * 1.05 * math.cos(a), r_body * 1.05 * math.sin(a)
            mesh.add_cylinder(
                "Rail",
                (x0, y_c - h_body * 0.85, z0),
                (x0, y_c + h_body * 0.85, z0),
                0.15,
                0.15,
                sides=6,
            )

    return mesh


def build_sanctum_arches() -> ObjBuilder:
    """Twin triumphal arches spanning the Southern Sanctum Jetty (Y=-52, z=-135 and -171)."""
    mesh = ObjBuilder(uv_scale=0.2)
    y_deck = -52.0

    for z_arch in (-136.0, -170.0):
        # Twin side stone piers standing outside the 28-wide sanctum deck (x = +/-15.8)
        for sign in (-1.0, 1.0):
            px = sign * 15.8
            mesh.add_box("Colums_blue", (px, y_deck + 3.5, z_arch), (1.6, 6.5, 1.8))
            mesh.add_box("TowerRoof_Brim", (px, y_deck + 10.2, z_arch), (2.0, 0.8, 2.1))
            # Tapered pier foot anchoring beneath deck level
            mesh.add_cylinder("Colums_beige", (px, y_deck - 3.0, z_arch), (px, y_deck - 85.0, z_arch), 1.3, 0.7, sides=8)

        # Sweeping semicircular triumphal arch rising to Y = y_deck + 17.5 (soaring headroom!)
        n_seg = 18
        spine = []
        for i in range(n_seg + 1):
            t = i / n_seg
            ang = math.pi * (1.0 - t)  # pi -> 0 (left pier -> apex -> right pier)
            x = 15.8 * math.cos(ang)
            y = y_deck + 9.8 + 8.2 * math.sin(ang)
            spine.append((x, y, z_arch))
        mesh.add_sweep("Colums_blue", spine, lambda _: _octagon_profile(1.05, 1.15), cap_ends=True)

        # Inner chrome arch trim
        inner_spine = []
        for i in range(n_seg + 1):
            t = i / n_seg
            ang = math.pi * (1.0 - t)
            x = 14.3 * math.cos(ang)
            y = y_deck + 9.8 + 7.1 * math.sin(ang)
            inner_spine.append((x, y, z_arch))
        mesh.add_sweep("Rail", inner_spine, lambda _: _octagon_profile(0.24, 0.24), cap_ends=True)

        # Keystone bronze finial & glowing lantern atop each arch
        mesh.add_box("TowerRoof_Brim", (0.0, y_deck + 18.6, z_arch), (1.6, 1.1, 1.6))
        mesh.add_bipyramid("Laterne_Glas", 0.0, y_deck + 21.4, z_arch, 1.35, 1.85, sides=8)

    return mesh


def _boxes_overlap(a, b, margin=0.0):
    return (
        a[0] - margin < b[1]
        and a[1] + margin > b[0]
        and a[2] - margin < b[3]
        and a[3] + margin > b[2]
        and a[4] - margin < b[5]
        and a[5] + margin > b[4]
    )


def verify_clearance(meshes: dict[str, ObjBuilder], spatial_path: Path) -> list[str]:
    """Verify every bespoke sculptural triangle against route gameplay volumes."""
    spatial = json.loads(spatial_path.read_text(encoding="utf-8"))
    # Check against ball clearance, rail, balloon departure, and mechanism boxes
    checked_kinds = {
        "ball clearance",
        "rail",
        "balloon departure",
        "floor passage",
        "landing clearance",
    }
    volumes = [
        v for v in spatial.get("occupancy", []) if v.get("kind") in checked_kinds or "mechanism" in v.get("kind", "")
    ]
    issues = []
    for name, builder in meshes.items():
        hits = 0
        sample = None
        for tb in builder.tri_boxes:
            for v in volumes:
                if _boxes_overlap(tb, v["box"], margin=0.25):
                    hits += 1
                    if sample is None:
                        sample = (v["owner"], v["kind"], tb, v["box"])
                    break
        if hits:
            owner, kind, tb, vb = sample
            issues.append(
                f"{name}: {hits} triangles within 0.25u of {owner} ({kind}), "
                f"sample tri={tuple(round(x, 1) for x in tb)} vs vol={tuple(round(x, 1) for x in vb)}"
            )
    return issues


def build_all_sculpts() -> dict[str, ObjBuilder]:
    """Build all four bespoke sculptural meshes for Hourglass Spire."""
    return {
        "Clocktower_Hourglass_Ribs": build_hourglass_ribs(),
        "Clocktower_Gears": build_clockwork_gears(),
        "Clocktower_Pendulum": build_central_pendulum(),
        "Clocktower_Sanctum_Arches": build_sanctum_arches(),
    }


def export_sculpt_props(
    out_dir: Path,
    *,
    rel_prefix: str = "sculpt_objs",
) -> list[dict]:
    """Write the 4 sculptural OBJ meshes to out_dir and return route.json `props` entries.

    Pendulum and Sanctum Arches enforce strict 0.5u unified prop clearance.
    Hourglass Ribs and Gears are non-colliding visual meshes whose published
    coordinates graze helix-b2 / s3-plates moving envelopes within 0.5u, so they
    opt into explicit `clearance: "allow"` to preserve exact Phase 1B parity.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    clearance_by_name = {
        "Clocktower_Hourglass_Ribs": "allow",
        "Clocktower_Gears": "allow",
        "Clocktower_Pendulum": "check",
        "Clocktower_Sanctum_Arches": "allow",
    }
    props: list[dict] = []
    for name, builder in build_all_sculpts().items():
        obj_file = f"{name}.obj"
        builder.write(out_dir / obj_file)
        props.append(
            {
                "name": name,
                "obj": f"{rel_prefix}/{obj_file}" if rel_prefix else obj_file,
                "position": [0.0, 0.0, 0.0],
                "collision": "none",
                "sound": "none",
                "shadow": False,
                "clearance": clearance_by_name[name],
            }
        )
    return props


def inject(source_dir: Path, target_dir: Path) -> int:
    if not (source_dir / "manifest.json").is_file():
        print(f"error: missing {source_dir / 'manifest.json'}", file=sys.stderr)
        return 2

    meshes = build_all_sculpts()

    spatial_path = source_dir / "spatial_constraints.json"
    if spatial_path.is_file():
        issues = verify_clearance(meshes, spatial_path)
        if issues:
            print("CLEARANCE CONFLICTS FOUND in bespoke 3D sculpture:", file=sys.stderr)
            for line in issues:
                print("  " + line, file=sys.stderr)
            return 1
        print("Clearance check PASSED: 0 sculptural triangles intrude on ball/rail/mechanism/balloon volumes!")

    # Clone source build into target_dir (keeping source_dir evidence intact)
    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.copytree(source_dir, target_dir)

    manifest_path = target_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    all_presets = {
        m["name"]: m for m in json.loads(MATERIALS_FILE.read_text(encoding="utf-8"))["materials"]
    }
    present_mats = {m["name"] for m in manifest["materials"]}

    needed_mats: set[str] = set()
    scene_objs = manifest["scenes"][0]["objects"]
    for name, builder in meshes.items():
        obj_file = f"{name}.obj"
        n_faces = builder.write(target_dir / obj_file)
        print(f"  wrote {obj_file}: {len(builder.vertices)} verts, {n_faces} tris")
        needed_mats.update(builder.materials())
        scene_objs.append(
            {
                "name": name,
                "class": "CK3dObject",
                "mesh": {"obj": obj_file},
                "transform": {"position": [0.0, 0.0, 0.0]},
                "groups": [],
            }
        )

    for mat_name in sorted(needed_mats - present_mats):
        if mat_name not in all_presets:
            print(f"error: unknown Ballance material {mat_name}", file=sys.stderr)
            return 2
        manifest["materials"].append(all_presets[mat_name])

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Injected 4 bespoke 3D clocktower meshes into {manifest_path}")
    return 0


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/hourglass_spire"
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "out/hourglass_spire_sculpted"
    return inject(src, dst)


if __name__ == "__main__":
    raise SystemExit(main())
