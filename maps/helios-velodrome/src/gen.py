#!/usr/bin/env python3
"""Helios Velodrome II (折光日晷 · 多轨立体竞速版):
100% bespoke parametric multi-path architectural Ballance showcase.

Design Manifesto:
  - FIVE true playable intra-sector `alt_main` fork-and-rejoin route splits (every
    sector offers a real risk/reward or mechanic choice, all live-IVP verified!).
  - SEVEN distinct 3D/parametric route morphologies (ZERO stock prefab module soup):
      1. Multi-port perforated octagonal Solar Atriums (`floor_polygon` hubs)
      2. Wide flared high-banked Velodrome Bowls & Double-Crest Wave Canyons (`floor_path`)
      3. 3D self-crossing Möbius Figure-8 Silver Ribbon (`weave`) & Bezier Express Chords (`rail_path`)
      4. High-Wire Single-Tube Silver Balance Beam (`beam_path`)
      5. 12u Heavy Stone Free-Fall Architectural Drop-Shaft (`drop_shaft`)
      6. 14u Paper Thermal Updraft Solar Chimney (`fan_shaft`) vs Kinetic Clothoid Sky-Climb (`eased_turn`)
      7. 1.5-Turn (540°) Corkscrew Silver Spiral Tower (`helix`) + Dual-Lane 5-Portal Finale
  - ONE unified Calatrava / Solar Observatory monument centered on (0.00, Y, 0.00),
    uniting 3 concentric skylight terraces (Y=-0.7, -26.7, -78.7) via 4 sweeping
    diagonal flying buttresses, tilted golden Sundial Gnomon, glowing Sundial Medallion,
    custom Solar Chimney glass tower, Helix Sun-Spire, spline-fitted gull-wing
    exoskeletons, 5 procedural embedded PNG textures, and pure Stock Virtools 2.1 scripts.

Run:
    python3 gen.py
Writes embedded textures and `route.json` next to this script.
"""

from __future__ import annotations

import json
import math
import os
import struct
import sys
import zlib
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TOOLKIT = Path(os.environ.get('BALLANCE_TOOLCHAIN', HERE.parents[3] / 'BallanceToolkit'))
if str(TOOLKIT) not in sys.path:
    sys.path.insert(0, str(TOOLKIT))

from ballance.core.path import interpolate, sample_path, stations  # noqa: E402
from ballance.route.layout import Layout  # noqa: E402

RIBS = {'spacing': 12, 'depth': 2.4}
KEEL = {'spacing': 10, 'depth': 3.6, 'keel': True}
CP_ADVANCE = 19.84


# ==============================================================================
# 1. Bespoke Procedural Embedded Architectural Texture Suite (5 PNGs)
# ==============================================================================


def _write_png_rgba(path: Path, size: int, pixel_fn) -> None:
    rows: list[bytes] = []
    for y in range(size):
        row = bytearray([0])
        v = (y + 0.5) / size
        for x in range(size):
            u = (x + 0.5) / size
            r, g, b, a = pixel_fn(u, v)
            row.extend(
                (
                    max(0, min(255, int(r))),
                    max(0, min(255, int(g))),
                    max(0, min(255, int(b))),
                    max(0, min(255, int(a))),
                )
            )
        rows.append(bytes(row))
    raw = b''.join(rows)

    def _chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack('>I', len(payload)) + tag + payload + struct.pack('>I', crc)

    ihdr = struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)
    png = (
        b'\x89PNG\r\n\x1a\n'
        + _chunk(b'IHDR', ihdr)
        + _chunk(b'IDAT', zlib.compress(raw, 6))
        + _chunk(b'IEND', b'')
    )
    path.write_bytes(png)


def generate_textures(out_dir: Path) -> None:
    """Paint 5 cohesive Solar Observatory textures (travertine, fluted teal, gold, solar glass, sundial)."""

    def _marble(u: float, v: float):
        vein = 0.5 + 0.5 * math.sin(6.283 * (u * 2.0 + 0.35 * math.sin(6.283 * v * 3.0)))
        grain = 0.5 + 0.5 * math.sin(6.283 * (v * 7.0 + u * 3.0))
        base = 236.0 - 14.0 * vein - 6.0 * grain
        seam_v = abs((v * 4.0) % 1.0 - 0.5) > 0.475
        row_idx = int(v * 4.0)
        seam_u = abs(((u * 2.0 + 0.5 * (row_idx % 2)) % 1.0) - 0.5) > 0.482
        if seam_v or seam_u:
            return (198, 178, 138, 255)
        return (base + 6, base + 1, base - 10, 255)

    def _teal(u: float, v: float):
        flute = 0.5 + 0.5 * math.cos(2.0 * math.pi * u * 16.0)
        band = abs((v * 2.0) % 1.0 - 0.5) > 0.465
        if band:
            return (218, 182, 102, 255)
        return (18 + 26 * flute, 86 + 44 * flute, 104 + 46 * flute, 255)

    def _gold(u: float, v: float):
        brush = 0.5 + 0.5 * math.sin(2.0 * math.pi * v * 28.0 + 0.4 * math.sin(2.0 * math.pi * u * 4.0))
        edge = abs((u * 4.0) % 1.0 - 0.5) > 0.45
        if edge:
            return (168, 128, 54, 255)
        return (226 + 22 * brush, 186 + 24 * brush, 96 + 24 * brush, 255)

    def _glow(u: float, v: float):
        dx = abs((u * 4.0) % 1.0 - 0.5)
        dy = abs((v * 4.0) % 1.0 - 0.5)
        if dx > 0.43 or dy > 0.43:
            return (190, 146, 68, 255)
        t = max(0.0, 1.0 - math.hypot(dx, dy) * 1.45)
        return (255, 212 + 40 * t, 118 + 90 * t, 255)

    def _dial(u: float, v: float):
        dx = (u - 0.5) * 2.0
        dy = (v - 0.5) * 2.0
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        ring = abs(r - 0.90) < 0.04 or abs(r - 0.65) < 0.03 or abs(r - 0.34) < 0.025
        rays = r < 0.88 and abs(math.cos(8.0 * ang)) > (0.93 - 0.12 * max(0.0, 1.0 - r))
        if r < 0.18:
            t = 1.0 - r / 0.18
            return (255, 226 + 28 * t, 140 + 95 * t, 255)
        if ring or rays:
            return (242, 198, 96, 255)
        t = max(0.0, 1.0 - r)
        return (20 + 28 * t, 78 + 56 * t, 98 + 64 * t, 255)

    _write_png_rgba(out_dir / 'helios_marble.png', 128, _marble)
    _write_png_rgba(out_dir / 'helios_teal.png', 128, _teal)
    _write_png_rgba(out_dir / 'helios_gold.png', 128, _gold)
    _write_png_rgba(out_dir / 'helios_glow.png', 128, _glow)
    _write_png_rgba(out_dir / 'helios_dial.png', 256, _dial)


def build_materials() -> list[dict[str, Any]]:
    return [
        {
            'name': 'Helios_Marble',
            'diffuse': [0.98, 0.96, 0.91, 1.0],
            'emissive': [0.36, 0.34, 0.30, 1.0],
            'specular': [0.45, 0.43, 0.38, 1.0],
            'specular_power': 18.0,
            'texture': 'helios_marble.png',
            'texture_save': 'embedded',
            'texture_format': 'argb8888',
        },
        {
            'name': 'Helios_Teal',
            'diffuse': [0.85, 0.96, 0.98, 1.0],
            'emissive': [0.22, 0.42, 0.48, 1.0],
            'specular': [0.75, 0.92, 0.95, 1.0],
            'specular_power': 38.0,
            'texture': 'helios_teal.png',
            'texture_save': 'embedded',
            'texture_format': 'argb8888',
        },
        {
            'name': 'Helios_Gold',
            'diffuse': [1.0, 0.92, 0.68, 1.0],
            'emissive': [0.52, 0.40, 0.16, 1.0],
            'specular': [1.0, 0.96, 0.78, 1.0],
            'specular_power': 52.0,
            'texture': 'helios_gold.png',
            'texture_save': 'embedded',
            'texture_format': 'argb8888',
        },
        {
            'name': 'Helios_Glow',
            'diffuse': [1.0, 0.95, 0.80, 1.0],
            'emissive': [0.92, 0.72, 0.32, 1.0],
            'specular': [1.0, 0.98, 0.88, 1.0],
            'specular_power': 60.0,
            'texture': 'helios_glow.png',
            'texture_save': 'embedded',
            'texture_format': 'argb8888',
        },
        {
            'name': 'Helios_Dial',
            'diffuse': [1.0, 1.0, 1.0, 1.0],
            'emissive': [0.46, 0.42, 0.34, 1.0],
            'specular': [0.85, 0.82, 0.70, 1.0],
            'specular_power': 32.0,
            'texture': 'helios_dial.png',
            'texture_save': 'embedded',
            'texture_format': 'argb8888',
        },
    ]


# ==============================================================================
# 2. Bespoke Parametric Geometry & Exact 3D Port-to-Port Bezier Helpers
# ==============================================================================


def pt(at_pos: list[float]) -> dict[str, Any]:
    return {'kind': 'P_Extra_Point', 'at': at_pos}


def _right_of(d: tuple[float, float]) -> tuple[float, float]:
    """Virtools left-handed right vector for heading d=(dx, dz)."""
    return (d[1], -d[0])


def _left_of(d: tuple[float, float]) -> tuple[float, float]:
    return (-d[1], d[0])


def _world_to_local(
    p0: tuple[float, float, float],
    d0: tuple[float, float],
    p: tuple[float, float, float],
) -> list[float]:
    """Convert world point p=(x, y, z) into local [forward, right, up] relative to (p0, d0)."""
    dx, dz = p[0] - p0[0], p[2] - p0[2]
    fwd = dx * d0[0] + dz * d0[1]
    rx, rz = _right_of(d0)
    right = dx * rx + dz * rz
    up = p[1] - p0[1]
    return [round(fwd, 6), round(right, 6), round(up, 6)]


def _dir_to_local(d0: tuple[float, float], d: tuple[float, float]) -> tuple[float, float]:
    fwd = d[0] * d0[0] + d[1] * d0[1]
    rx, rz = _right_of(d0)
    right = d[0] * rx + d[1] * rz
    return (fwd, right)


def connect_bezier_segments(
    src_pos: tuple[float, float, float],
    src_dir: tuple[float, float],
    dst_pos: tuple[float, float, float],
    dst_dir: tuple[float, float],
    *,
    via_world: tuple[float, float, float] | None = None,
    via_dir: tuple[float, float] | None = None,
    h1: float = 22.0,
    h2: float = 22.0,
    h_via_in: float = 20.0,
    h_via_out: float = 20.0,
    via_slope: float = 0.0,
) -> list[dict[str, Any]]:
    """Build exact 1- or 2-segment cubic Bezier connecting (src_pos, src_dir) -> (dst_pos, dst_dir).

    Guarantees exact 0.000000 endpoint position, exact target heading, and exact slope=0 at BOTH ends!
    """
    end_loc = _world_to_local(src_pos, src_dir, dst_pos)
    ed_f, ed_r = _dir_to_local(src_dir, dst_dir)

    if via_world is None:
        c1 = [round(h1, 6), 0.0, 0.0]
        c2 = [round(end_loc[0] - h2 * ed_f, 6), round(end_loc[1] - h2 * ed_r, 6), end_loc[2]]
        return [{'bezier': [c1, c2, end_loc]}]

    assert via_dir is not None
    v_loc = _world_to_local(src_pos, src_dir, via_world)
    vn = math.hypot(via_dir[0], via_dir[1]) or 1.0
    vd = (via_dir[0] / vn, via_dir[1] / vn)
    vd_f, vd_r = _dir_to_local(src_dir, vd)

    c1a = [round(h1, 6), 0.0, 0.0]
    c2a = [
        round(v_loc[0] - h_via_in * vd_f, 6),
        round(v_loc[1] - h_via_in * vd_r, 6),
        round(v_loc[2] - h_via_in * via_slope, 6),
    ]
    c1b = [
        round(v_loc[0] + h_via_out * vd_f, 6),
        round(v_loc[1] + h_via_out * vd_r, 6),
        round(v_loc[2] + h_via_out * via_slope, 6),
    ]
    c2b = [round(end_loc[0] - h2 * ed_f, 6), round(end_loc[1] - h2 * ed_r, 6), end_loc[2]]
    return [{'bezier': [c1a, c2a, v_loc]}, {'bezier': [c1b, c2b, end_loc]}]


def solar_octagon(
    radius: float,
    cut: float,
    hole_half: float,
    *,
    exit_edge: int,
    path: list[list[float]] | None = None,
    ports: dict[str, dict[str, Any]] | None = None,
    supports: list[list[float]] | None = None,
    depth: float = 5.0,
) -> dict[str, Any]:
    """Multi-port perforated octagonal Solar Terrace centered at local [radius, 0]."""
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
    poly: dict[str, Any] = {
        'outline': outline,
        'entry': {'edge': 0},
        'exit': {'edge': exit_edge},
        'depth': depth,
    }
    if path is not None:
        poly['path'] = path
    if ports:
        poly['ports'] = ports
    if hole_half > 0:
        hc = h * 0.42
        poly['holes'] = [
            [
                [r - h, -(h - hc)],
                [r - (h - hc), -h],
                [r + (h - hc), -h],
                [r + h, -(h - hc)],
                [r + h, h - hc],
                [r + (h - hc), h],
                [r - (h - hc), h],
                [r - h, h - hc],
            ]
        ]
    if supports is not None:
        poly['supports'] = supports
    return poly


def _auto_bank_for_path(
    segments: list[dict[str, Any]],
    *,
    max_bank: float = 20.0,
    num_stations: int = 17,
) -> list[list[float]]:
    """Compute exact into-the-turn bank stations from signed horizontal curvature."""
    samples = sample_path({'segments': segments})
    total = samples[-1].distance or 1.0
    curvs: list[tuple[float, float]] = []
    for i in range(1, len(samples) - 1):
        a, b, c = samples[i - 1], samples[i], samples[i + 1]
        ds = max(1e-5, c.distance - a.distance)
        ang_a = math.atan2(a.direction[1], a.direction[0])
        ang_c = math.atan2(c.direction[1], c.direction[0])
        dang = math.atan2(math.sin(ang_c - ang_a), math.cos(ang_c - ang_a))
        curvs.append((b.distance / total, dang / ds))
    peak = max((abs(k) for _, k in curvs), default=1.0) or 1.0

    out: list[list[float]] = [[0.0, 0.0]]
    for j in range(1, num_stations - 1):
        t = j / (num_stations - 1)
        vals = [k for u, k in curvs if abs(u - t) <= 0.045]
        avg_k = sum(vals) / len(vals) if vals else 0.0
        taper = min(1.0, t / 0.12, (1.0 - t) / 0.12)
        out.append([round(t, 4), round(-max_bank * (avg_k / peak) * taper, 2)])
    out.append([1.0, 0.0])
    return out


def velodrome_floor(
    segments: list[dict[str, Any]],
    *,
    flare_width: float = 8.5,
    bank_stations: list[list[float]] | float = 0.0,
    reward_fracs: list[float] | None = None,
    life_frac: float | None = None,
    pid: str,
) -> dict[str, Any]:
    spec: dict[str, Any] = {
        'segments': segments,
        'width': [[0.0, 5.0], [0.14, flare_width], [0.86, flare_width], [1.0, 5.0]]
        if abs(flare_width - 5.0) > 1e-6
        else 5.0,
        'section': 'v',
        'end_section': 'v',
        'depth': 5.0,
        'bank': bank_stations,
    }
    samples = sample_path(spec)
    total_len = samples[-1].distance
    elements: list[dict[str, Any]] = []
    if reward_fracs:
        elements.extend(
            {'resource': 'ExtraPoint', 'at': [round(f * total_len, 2), 0.0]} for f in reward_fracs
        )
    if life_frac is not None:
        elements.append({'resource': 'ExtraLife', 'at': [round(life_frac * total_len, 2), 0.0]})
    piece: dict[str, Any] = {'id': pid, 'floor_path': spec}
    if elements:
        piece['elements'] = elements
    return piece


def sculpted_rail(
    segments: list[dict[str, Any]],
    *,
    bank_stations: list[list[float]] | float = 0.0,
    gauge: list[list[float]] | float = 3.8,
    ribs: dict[str, Any] | None = KEEL,
    reward_fracs: list[float] | None = None,
    life_frac: float | None = None,
    pid: str,
) -> dict[str, Any]:
    spec: dict[str, Any] = {
        'segments': segments,
        'bank': bank_stations,
        'gauge': gauge,
    }
    if ribs is not None:
        spec['ribs'] = ribs
    samples = sample_path(spec)
    total_len = samples[-1].distance
    elements: list[dict[str, Any]] = []
    if reward_fracs:
        elements.extend(
            {'resource': 'ExtraPoint', 'at': [round(f * total_len, 2), 0.0]} for f in reward_fracs
        )
    if life_frac is not None:
        elements.append({'resource': 'ExtraLife', 'at': [round(life_frac * total_len, 2), 0.0]})
    piece: dict[str, Any] = {'id': pid, 'rail_path': spec}
    if elements:
        piece['elements'] = elements
    return piece


# ==============================================================================
# 3. 5-Sector Multi-Path Architecture (5 True alt_main Fork-Rejoin Splits!)
# ==============================================================================


def build_sectors() -> list[list[dict[str, Any]]]:
    """5 tightly choreographed multi-path sectors orbiting concentric Decks 1, 2, 3 at (0, Y, 0).

    Every single sector features a live-IVP-verified intra-sector `alt_main` fork & rejoin!
    """

    # ==========================================================================
    # SECTOR 1 (Wood, Y: -0.70 -> -26.70)
    #   Split Hub:  deck1-solstice (name="s1_split") at (0.00, -0.70, 0.00)
    #   Rejoin Hub: s1-meridian-gate (name="s1_join") at (0.00, -26.70, +70.84)
    #   Route 1A (main):     SE Flared Banked Sun-Bowl Velodrome (R1=62, R2=50.92, R3=26.08)
    #   Route 1B (alt_main): Inner Express Diving Silver Rail straight South -> East curve -> s1_join!
    # ==========================================================================
    # Geometry proof for s1_join -> Deck 2 (0.00, -26.70, 0.00):
    #   s1_join center = (0.00, -26.70, +70.84), R=11 -> inlet at +86.84, exit at +54.84 heading (0,-1)
    #   s1-pad (road 5) -> +49.84 -> CP1 (19.84) -> +30.00 -> s2-entry (5) -> +25.00
    #   deck2-meridian (R=20 + 5 inlet) -> center = (0.00, -26.70, 0.00) EXACTLY!
    # Route 1A closure to s1_join inlet (0.00, -26.70, +86.84) via s1-rail-out-dock (road 5):
    #   deck1 exit East: (+25, -0.70, 0), heading (+1, 0)
    #   R1=62.0 -> (+87.0, -9.70, +62.0) heading (0, +1)
    #   R2=53.42 -> (+33.58, -18.70, +115.42) heading (-1, 0)
    #   dock (road 10) -> (+23.58, -18.70, +115.42)
    #   R3=23.58 -> (0.00, -26.70, +91.84) heading (0, -1) -> s1-rail-out-dock (5) -> +86.84 EXACTLY!
    s1_alt_segs = connect_bezier_segments(
        (0.0, -0.70, 30.0),
        (0.0, 1.0),
        (21.0, -26.70, 70.84),
        (-1.0, 0.0),
        via_world=(40.0, -14.0, 52.0),
        via_dir=(0.35, 0.94),
        h1=16.0,
        h_via_in=18.0,
        h_via_out=16.0,
        h2=14.0,
        via_slope=-0.26,
    )

    s1 = [
        {'id': 's1-entry', 'road': 15, 'elements': [pt([7.5, 0])]},
        {
            'id': 'deck1-solstice',
            'name': 's1_split',
            'floor_polygon': solar_octagon(
                radius=20.0,
                cut=7.0,
                hole_half=7.5,
                exit_edge=2,  # right_of(+z) = +x (East -> Outer Sun-Bowl Velodrome)
                path=[[9.0, 13.0], [20.0, 13.0]],
                ports={
                    # Straight South (+z) express exit curving around the right/+x rim of the oculus!
                    'south_express': {'edge': 4, 'path': [[9.0, 13.0], [20.0, 13.0], [31.0, 10.0]]},
                },
                supports=[],
            ),
            'elements': [pt([10.0, 13.0]), pt([20.0, 13.0])],
            'branches': [
                {
                    'id': 's1_inner_express',
                    'port': 'south_express',
                    'role': 'alt_main',
                    'to': 's1_join',
                    'to_port': 'east_in',
                    'route': [
                        {'id': 's1-alt-start-dock', 'road': 5},
                        sculpted_rail(
                            s1_alt_segs,
                            bank_stations=_auto_bank_for_path(s1_alt_segs, max_bank=18.0, num_stations=19),
                            ribs=RIBS,
                            pid='s1-alt-express-rail',
                        ),
                        {'id': 's1-alt-end-dock', 'road': 5},
                    ],
                }
            ],
        },
        velodrome_floor(
            [{'arc': {'radius': 62.0, 'angle': -90.0, 'rise': -9.0}}],
            flare_width=8.5,
            bank_stations=[[0.0, 0.0], [0.14, 18.0], [0.86, 18.0], [1.0, 0.0]],
            reward_fracs=[0.20, 0.50, 0.80],
            pid='s1-velodrome-east',
        ),
        velodrome_floor(
            [{'arc': {'radius': 53.42, 'angle': -90.0, 'rise': -9.0}}],
            flare_width=8.0,
            bank_stations=[[0.0, 0.0], [0.15, 16.0], [0.85, 16.0], [1.0, 0.0]],
            reward_fracs=[0.20, 0.50, 0.80],
            pid='s1-velodrome-south',
        ),
        {'id': 's1-rail-dock', 'road': 10},
        sculpted_rail(
            [{'arc': {'radius': 23.58, 'angle': -90.0, 'rise': -8.0}}],
            bank_stations=[[0.0, 0.0], [0.15, 20.0], [0.85, 20.0], [1.0, 0.0]],
            gauge=[[0.0, 3.8], [0.5, 4.0], [1.0, 3.8]],
            reward_fracs=[0.22, 0.50, 0.78],
            pid='s1-velodrome-rail',
        ),
        {'id': 's1-rail-out-dock', 'road': 5},
        {
            'id': 's1-meridian-gate',
            'name': 's1_join',
            'floor_polygon': solar_octagon(
                radius=11.0,
                cut=4.0,
                hole_half=0.0,
                exit_edge=4,  # straight North (0, -1) toward CP1 & Deck 2
                ports={
                    # Heading North (0,-1): left_of = (+1,0) East -> edge 6!
                    'east_in': {'edge': 6},
                },
                supports=[],
            ),
            'elements': [pt([11.0, 0.0])],
        },
        {'id': 's1-pad', 'road': 5},
    ]

    # ==========================================================================
    # SECTOR 2 (Wood, Y: -26.70 -> -42.70)
    #   Split Hub:  deck2-meridian (name="s2_split") at (0.00, -26.70, 0.00)
    #   Rejoin Hub: s2-west-terrace (name="s2_join") at (-102.00, -42.70, 0.00)
    #   Route 2A (main):     3D Self-Crossing Möbius Figure-8 Silver Weave (`weave`)
    #   Route 2B (alt_main): North High-Wire Single-Tube Balance Beam (`beam_path`!)
    # ==========================================================================
    # Route 2B closure: launches off deck2-meridian's 45° NW chamfer (`edge 3`) straight into open NW sky!
    #   deck2 NW port (edge 3) -> curved floor_path (-4u) -> (-36, -30.7, -45) heading (-1,0)
    #   -> rail(10) -> razor-straight sloped high-wire `beam_path` (30u, -5u) -> rail(10)
    #   -> bezier rail dive (-7u) -> s2-alt-end-dock (road 5) -> s2_join north_in (-102, -42.7, -19)!
    weave_segs = [{'weave': {'length': 96.0, 'width': 42.0, 'lift': 10.0, 'rise': -16.0, 'hand': 1}}]
    inv_s2 = 1.0 / math.sqrt(2.0)
    nw_tip = -(16.5 + 5.0 * inv_s2)
    s2_alt_in_segs = connect_bezier_segments(
        (nw_tip, -26.70, nw_tip),
        (-inv_s2, -inv_s2),
        (-31.0, -30.70, -45.0),
        (-1.0, 0.0),
        h1=11.0,
        h2=12.0,
    )
    s2_alt_dive_segs = connect_bezier_segments(
        (-86.0, -35.70, -45.0),
        (-1.0, 0.0),
        (-102.0, -42.70, -24.0),
        (0.0, 1.0),
        h1=12.0,
        h2=13.0,
    )

    s2 = [
        {'id': 's2-entry', 'road': 5},
        {
            'id': 'deck2-meridian',
            'name': 's2_split',
            'floor_polygon': solar_octagon(
                radius=20.0,
                cut=7.0,
                hole_half=7.5,
                exit_edge=2,  # right_of(-z) = -x (West -> Möbius Figure-8)
                path=[[9.0, 13.0], [20.0, 13.0]],
                ports={
                    # 45° NW chamfer diagonal bridge launching into open NW sky -> High-Wire Beam!
                    'north_highwire': {'edge': 3, 'path': [[9.0, 13.0], [20.0, 13.0], [31.0, 13.0]]},
                },
                supports=[],
            ),
            'elements': [pt([10.0, 13.0]), pt([20.0, 13.0])],
            'branches': [
                {
                    'id': 's2_highwire_beam',
                    'port': 'north_highwire',
                    'role': 'alt_main',
                    'to': 's2_join',
                    'to_port': 'north_in',
                    'route': [
                        velodrome_floor(
                            s2_alt_in_segs,
                            flare_width=5.0,
                            bank_stations=_auto_bank_for_path(s2_alt_in_segs, max_bank=12.0, num_stations=15),
                            pid='s2-alt-arc-in',
                        ),
                        {'id': 's2-alt-rail-dock', 'road': 5},
                        {'id': 's2-alt-rail-in', 'rail': 10},
                        {
                            'id': 's2-highwire-beam-tube',
                            'beam_path': {'segments': [{'line': [30.0, 0.0, -5.0]}]},
                        },
                        {'id': 's2-alt-rail-out', 'rail': 10},
                        sculpted_rail(
                            s2_alt_dive_segs,
                            bank_stations=_auto_bank_for_path(s2_alt_dive_segs, max_bank=16.0, num_stations=15),
                            ribs=RIBS,
                            pid='s2-alt-dive-out',
                        ),
                        {'id': 's2-alt-end-dock', 'road': 5},
                    ],
                }
            ],
        },
        velodrome_floor(
            [{'line': [48.0, 0.0, 0.0]}],
            flare_width=8.0,
            bank_stations=0.0,
            reward_fracs=[0.35, 0.65],
            pid='s2-cantilever-span',
        ),
        {'id': 's2-weave-dock', 'road': 5},
        sculpted_rail(
            weave_segs,
            bank_stations=_auto_bank_for_path(weave_segs, max_bank=20.0, num_stations=21),
            gauge=[[0.0, 3.8], [0.25, 4.0], [0.50, 3.8], [0.75, 4.0], [1.0, 3.8]],
            ribs={'spacing': 16, 'depth': 1.8},
            reward_fracs=[0.10, 0.22, 0.34, 0.46, 0.58, 0.70, 0.82, 0.92],
            life_frac=0.50,
            pid='s2-mobius-weave',
        ),
        {'id': 's2-west-run', 'road': 5},
        {
            'id': 's2-west-terrace',
            'name': 's2_join',
            'floor_polygon': solar_octagon(
                radius=14.0,
                cut=5.0,
                hole_half=4.2,
                exit_edge=2,  # right_of(-x) = +z (South)
                path=[[6.5, 9.5], [14.0, 9.5]],
                ports={
                    # Heading (-1,0) West: left_of = (0,-1) North -> edge 6!
                    'north_in': {'edge': 6, 'path': [[6.5, -9.5], [14.0, -9.5]]},
                },
                supports=[],
            ),
            'elements': [pt([7.0, 9.5]), pt([14.0, 9.5])],
        },
        {'id': 's2-pad', 'road': 10},
    ]

    # ==========================================================================
    # Exact Algebraic Closure for Sectors 3, 4, 5 -> Deck 3 DEAD ON (0.00, -78.70, 0.00)!
    # ==========================================================================
    # CP2 at (-102.00, -42.70, +38.92) -> S3 entry at (-102.00, -42.70, +48.84) heading (0,+1)
    #   s3-entry(5) + s3-to-stone(15) + s3-launch(10) = 30 -> z = +78.84
    #   s3-canyon-drop (drop_shaft: drop=10.0, lip=5, gap=0, landing=[15,15], exit='straight'):
    #     advances 5 + 15 = 20 -> (-102.00, -52.70, +98.84) heading (0,+1)
    #   s3-drop-out(5) -> (-102.00, -52.70, +103.84)
    #   s3_split (R=14 + 5 inlet + 5 outlet): center=(-102.00, -52.70, +122.84), South exit at +141.84
    #   s3-stone-turn-east: arc(R=30, angle=+90, rise=-4) -> (-72.00, -56.70, +171.84) heading (+1, 0)
    #   S5 target:
    #     deck3-nadir center=(0, -78.70, 0), East entry=(+25, -78.70, 0) heading (-1, 0)
    #     s5-processional-runway (72u, rise=-10) -> entry (+97.00, -68.70, 0.00)
    #     s5_split (R=11 + 5+5): center=(+113.00, -68.70, 0.00), East entry=(+129.00, -68.70, 0.00)
    #     s5-finale-bowl: arc(R=28, angle=-90, rise=-4) -> entry (+157.00, -64.70, -28.00) heading (0, +1)
    #     s5-bowl-dock (road 10) -> entry (+157.00, -64.70, -38.00) heading (0, +1)
    #     s5-spiral-helix: 1.5 turns (540°), R=20, direction='right', surface='rail', rise=-16.0:
    #       from (+197.00, -48.70, -38.00) heading (0, -1) -> exits (+157.00, -64.70, -38.00) heading (0, +1)!
    #     Backwards from (+197.00, -48.70, -38.00) heading (0, -1) along x = +197.00:
    #       s5-launch(10, drop=2) -> (-28.00, y=-46.70)
    #       s5-to-wood(15) -> (-13.00)
    #       s5-entry(5) -> (-8.00)
    #       CP4(19.84) -> (+11.84)
    #       s4-pad(5) -> (+16.84)
    #       s4_join (R=14 + 5+5 -> 38u): exit=+16.84, center=(+197.00, -46.70, +35.84), entry=(+197.00, -46.70, +54.84)
    #       s4-paper-skywalk (wave length=L_sky, rise=+4.0) -> entry at z = +54.84 + L_sky, y = -50.70
    #       s4-chimney-out (road 10) -> z = +64.84 + L_sky
    #       s4-solar-chimney (fan_shaft [15, 15], rise=+14.0) -> advances 15u, enters at z = +79.84 + L_sky, y = -64.70!
    #       s4-chimney-in (road 10) -> z = +89.84 + L_sky
    #       s4_split (R=12 + 5+5, enters East (+1,0), exits North edge 2!):
    #         center = (+197.00, -64.70, +171.84), North exit = (+197.00, -64.70, +154.84)!
    #         => 89.84 + L_sky = 154.84  =>  L_sky = 65.00 EXACTLY!!
    #         s4_split West entry = (+180.00, -64.70, +171.84) heading (+1, 0)!
    #         Backwards from (+180.00, -64.70, +171.84) along z = +171.84:
    #           s4-approach(5) + s4-to-paper(15) + s4-entry(5) + CP3(19.84) + s3-pad(5) = 49.84
    #           s3_join (R=12 + 5+5 -> 34u): exit=+130.16, center=(+113.16, -64.70, +171.84), entry=(+96.16, -64.70, +171.84)
    #           s3-camelback-wave: from (-72.00, -56.70, +171.84) to (+96.16, -64.70, +171.84):
    #             L_wave = 96.16 - (-72.00) = 168.16u (2.5 or 3 smooth Stone camelback cycles — or 2 huge grand waves!)
    x_east_col = 197.00
    s3_join_cx = x_east_col - 17.0 - 49.84 - 17.0  # 113.16
    s3_join_in_x = s3_join_cx - 17.0  # 96.16
    l_wave_s3 = round(s3_join_in_x - (-72.00), 4)  # 168.16
    l_sky_s4 = 65.00

    # ==========================================================================
    # SECTOR 3 (Wood -> Stone, Y: -42.70 -> -64.70)
    #   Drop-In:    10u Heavy Stone Free-Fall Drop-Shaft (`drop_shaft`)
    #   Split Hub:  s3-canyon-hub (name="s3_split") at (-102.00, -52.70, +122.84)
    #   Rejoin Hub: s3-east-gate  (name="s3_join")  at (+113.16, -64.70, +171.84)
    #   Route 3A (main):     Outer Banked Turn + Grand Double-Crest Stone Camelback Wave Canyon
    #   Route 3B (alt_main): Inner Express Heavy-Steel Stone Rail Chord sweeping straight across canyon!
    # ==========================================================================
    # Route 3B closure with road(5) dock pads on both ends (0 open walls!):
    s3_alt_segs = connect_bezier_segments(
        (-78.00, -52.70, 122.84),
        (1.0, 0.0),
        (s3_join_cx, -64.70, 149.84),
        (0.0, 1.0),
        via_world=(28.0, -58.50, 132.0),
        via_dir=(0.98, 0.16),
        h1=36.0,
        h_via_in=34.0,
        h_via_out=40.0,
        h2=22.0,
        via_slope=-0.06,
    )

    s3_wave_seg = [{'wave': {'length': l_wave_s3, 'amplitude': 8.0, 'cycles': 2, 'crest': 3.5, 'rise': -8.0}}]
    s3 = [
        {'id': 's3-entry', 'road': 5},
        {'id': 's3-to-stone', 'trafo': 'stone'},
        {'id': 's3-launch', 'road': 10},
        # Dramatic cantilevered twin silver-rail free-fall drop (-2u launch + -8u air drop onto 15x15 deck!)
        # Advances 10 - 5 (overhang) + 15 = 20.0u -> exact zero-shift landing!
        {'id': 's3-drop-rail', 'rail': 10, 'drop': 2},
        {'id': 's3-canyon-drop', 'fall': 8.0},
        {'id': 's3-drop-landing', 'area': [15, 15], 'exit': 'straight'},
        {'id': 's3-drop-out', 'road': 5},
        {
            'id': 's3-canyon-hub',
            'name': 's3_split',
            'floor_polygon': solar_octagon(
                radius=14.0,
                cut=5.0,
                hole_half=4.2,
                exit_edge=4,  # straight South (+z -> Outer Camelback Wave Canyon)
                path=[[6.5, 9.5], [14.0, 9.5], [21.5, 7.5]],
                ports={
                    # Heading South (0,+1): right_of = (+1,0) East -> edge 2!
                    'stone_express': {'edge': 2, 'path': [[6.5, 9.5], [14.0, 9.5]]},
                },
                supports=[],
            ),
            'elements': [pt([7.0, 9.5]), pt([14.0, 9.5])],
            'branches': [
                {
                    'id': 's3_stone_rail_chord',
                    'port': 'stone_express',
                    'role': 'alt_main',
                    'to': 's3_join',
                    'to_port': 'north_in',
                    'route': [
                        {'id': 's3-alt-start-dock', 'road': 5},
                        sculpted_rail(
                            s3_alt_segs,
                            bank_stations=_auto_bank_for_path(s3_alt_segs, max_bank=16.0, num_stations=19),
                            ribs=KEEL,
                            pid='s3-alt-stone-chord',
                        ),
                        {'id': 's3-alt-end-dock', 'road': 5},
                    ],
                }
            ],
        },
        velodrome_floor(
            [{'arc': {'radius': 30.0, 'angle': 90.0, 'rise': -4.0}}],
            flare_width=8.5,
            bank_stations=[[0.0, 0.0], [0.15, -18.0], [0.85, -18.0], [1.0, 0.0]],
            reward_fracs=[0.22, 0.50, 0.78],
            pid='s3-stone-turn-east',
        ),
        velodrome_floor(
            s3_wave_seg,
            flare_width=8.5,
            bank_stations=_auto_bank_for_path(s3_wave_seg, max_bank=14.0, num_stations=21),
            reward_fracs=[0.12, 0.26, 0.40, 0.54, 0.68, 0.82, 0.92],
            life_frac=0.50,
            pid='s3-camelback-wave',
        ),
        {
            'id': 's3-east-gate',
            'name': 's3_join',
            'floor_polygon': solar_octagon(
                radius=12.0,
                cut=4.0,
                hole_half=0.0,
                exit_edge=4,  # straight East (+1, 0)
                ports={
                    # Heading East (+1,0): right_of = (0,-1) North -> edge 2!
                    'north_in': {'edge': 2},
                },
                supports=[],
            ),
            'elements': [pt([12.0, 0.0])],
        },
        {'id': 's3-pad', 'road': 5},
    ]

    # ==========================================================================
    # SECTOR 4 (Stone -> Paper, Y: -64.70 -> -46.70) — ZERO VANILLA MODULES!
    #   Split Hub:  s4-ascent-hub   (name="s4_split") at (+197.00, -64.70, +171.84)
    #   Rejoin Hub: s4-sky-pavilion (name="s4_join")  at (+197.00, -46.70,  +35.84)
    #   Route 4A (main):     360° Ascending Silver-Rail Helix (+12u, R=18) + Paper Sky-Wave (+6u)!
    #   Route 4B (alt_main): Outer Eastern Flared Banked Clothoid Sky-Ribbon (+18u `floor_path`!)
    # ==========================================================================
    # Route 4A closure along x = +197.00 heading (0, -1):
    #   s4_split North exit: (+197.00, -64.70, +154.84)
    #   s4-helix-in (road 10) -> (+197.00, -64.70, +144.84)
    #   s4-paper-helix (1.0 full turn = 360°, R=18, rise=+12.0, right -> loops West to x=161!) -> (+197.00, -52.70, +144.84)
    #   s4-helix-out (road 10) -> (+197.00, -52.70, +134.84)
    #   s4-paper-skywalk (wave length=80.0, rise=+6.0) -> (+197.00, -46.70, +54.84) = s4_join entry!
    clothoid_s4 = {'eased_turn': {'length': 72.0, 'angle': 90.0, 'rise': 8.0}}
    c4_end = sample_path({'segments': [clothoid_s4]})[-1].point
    c4_world = (214.00 + c4_end[0], -64.70 + 8.0, 171.84 - c4_end[1])
    s4_alt_upper_segs = connect_bezier_segments(
        c4_world,
        (0.0, -1.0),
        (x_east_col + 19.0, -46.70, 35.84),
        (-1.0, 0.0),
        via_world=(c4_world[0] - 4.0, -51.50, 72.0),
        via_dir=(-0.22, -0.975),
        h1=22.0,
        h_via_in=22.0,
        h_via_out=22.0,
        h2=22.0,
        via_slope=0.09,
    )

    s4_sky_seg = [{'wave': {'length': 80.0, 'amplitude': 5.0, 'cycles': 1, 'crest': 1.8, 'rise': 6.0}}]
    s4 = [
        {'id': 's4-entry', 'road': 5},
        {'id': 's4-to-paper', 'trafo': 'paper'},
        {'id': 's4-approach', 'road': 5},
        {
            'id': 's4-ascent-hub',
            'name': 's4_split',
            'floor_polygon': solar_octagon(
                radius=12.0,
                cut=4.0,
                hole_half=0.0,
                exit_edge=2,  # right_of(+x) = -z (North -> 360° Ascending Paper Helix!)
                ports={
                    # Straight East (+x) -> Outer Flared Clothoid Sky-Ribbon!
                    'clothoid_climb': {'edge': 4},
                },
                supports=[],
            ),
            'elements': [pt([7.0, 5.0])],
            'branches': [
                {
                    'id': 's4_clothoid_sky_climb',
                    'port': 'clothoid_climb',
                    'role': 'alt_main',
                    'to': 's4_join',
                    'to_port': 'east_in',
                    'route': [
                        velodrome_floor(
                            [clothoid_s4],
                            flare_width=8.0,
                            bank_stations=[[0.0, 0.0], [0.22, -12.0], [0.78, -12.0], [1.0, 0.0]],
                            pid='s4-alt-clothoid',
                        ),
                        velodrome_floor(
                            s4_alt_upper_segs,
                            flare_width=7.5,
                            bank_stations=_auto_bank_for_path(s4_alt_upper_segs, max_bank=12.0, num_stations=15),
                            pid='s4-alt-sky-glide',
                        ),
                    ],
                }
            ],
        },
        {'id': 's4-helix-in', 'road': 10},
        {
            'id': 's4-paper-helix',
            'helix': {
                'radius': 18.0,
                'turns': 1.0,
                'rise': 12.0,
                'direction': 'right',
                'surface': 'rail',
                'bank': [[0.0, 0.0], [0.10, -12.0], [0.90, -12.0], [1.0, 0.0]],
            },
            'elements': [
                {'resource': 'ExtraPoint', 'at': [28.0, 0.0]},
                {'resource': 'ExtraPoint', 'at': [56.0, 0.0]},
                {'resource': 'ExtraPoint', 'at': [84.0, 0.0]},
            ],
        },
        {'id': 's4-helix-out', 'road': 10},
        velodrome_floor(
            s4_sky_seg,
            flare_width=7.5,
            bank_stations=_auto_bank_for_path(s4_sky_seg, max_bank=10.0, num_stations=15),
            reward_fracs=[0.20, 0.50, 0.80],
            pid='s4-paper-skywalk',
        ),
        {
            'id': 's4-sky-pavilion',
            'name': 's4_join',
            'floor_polygon': solar_octagon(
                radius=14.0,
                cut=5.0,
                hole_half=4.2,
                exit_edge=4,  # straight North (0, -1)
                path=[[6.5, 9.5], [14.0, 9.5], [21.5, 7.5]],
                ports={
                    # Heading North (0,-1): left_of = (+1,0) East -> edge 6!
                    'east_in': {'edge': 6, 'path': [[6.5, -9.5], [14.0, -9.5]]},
                },
                supports=[],
            ),
            'elements': [pt([7.0, 9.5]), pt([14.0, 9.5])],
        },
        {'id': 's4-pad', 'road': 5},
    ]

    # ==========================================================================
    # SECTOR 5 (Paper -> Wood, Y: -46.70 -> -78.70) — GRAND FINALE!
    #   Corkscrew:  1.5-Turn (540°) Silver Rail `helix` Spiral Tower (-16u!)
    #   Split Hub:  s5-colonnade-gate (name="s5_split") at (+113.00, -68.70, 0.00)
    #   Rejoin Hub: deck3-nadir       (name="s5_join")  at (  0.00, -78.70, 0.00)
    #   Route 5A (main):     5-Portal Outward-Flaring Calatrava Sun-Sail Processional Runway
    #   Route 5B (alt_main): South Parallel High-Speed Banked Express Silver Rail into Deck 3!
    # ==========================================================================
    # Route 5B closure with road(5) dock pads on both ends (0 open walls!):
    s5_alt_segs = connect_bezier_segments(
        (113.00, -68.70, 21.00),
        (0.0, 1.0),
        (0.00, -78.70, 30.00),
        (0.0, -1.0),
        via_world=(56.0, -73.70, 52.0),
        via_dir=(-1.0, 0.0),
        h1=22.0,
        h_via_in=30.0,
        h_via_out=30.0,
        h2=20.0,
        via_slope=-0.08,
    )

    s5 = [
        {'id': 's5-entry', 'road': 5},
        {'id': 's5-to-wood', 'trafo': 'wood'},
        {'id': 's5-launch', 'road': 10, 'drop': 2, 'elements': [pt([5.0, 0])]},
        {
            'id': 's5-spiral-helix',
            'helix': {
                'radius': 20.0,
                'turns': 1.5,
                'rise': -16.0,
                'direction': 'right',
                'surface': 'rail',
                'bank': [[0.0, 0.0], [0.08, -20.0], [0.92, -20.0], [1.0, 0.0]],
            },
            'elements': [
                {'resource': 'ExtraPoint', 'at': [30.0, 0.0]},
                {'resource': 'ExtraPoint', 'at': [62.0, 0.0]},
                {'resource': 'ExtraLife', 'at': [94.0, 0.0]},
                {'resource': 'ExtraPoint', 'at': [126.0, 0.0]},
                {'resource': 'ExtraPoint', 'at': [158.0, 0.0]},
            ],
        },
        {'id': 's5-bowl-dock', 'road': 10},
        velodrome_floor(
            [{'arc': {'radius': 28.0, 'angle': -90.0, 'rise': -4.0}}],
            flare_width=9.0,
            bank_stations=[[0.0, 0.0], [0.15, 20.0], [0.85, 20.0], [1.0, 0.0]],
            reward_fracs=[0.22, 0.50, 0.78],
            pid='s5-finale-bowl',
        ),
        {
            'id': 's5-colonnade-gate',
            'name': 's5_split',
            'floor_polygon': solar_octagon(
                radius=11.0,
                cut=4.0,
                hole_half=0.0,
                exit_edge=4,  # straight West (-1, 0 -> 5-Portal Sun-Sail Processional Runway!)
                ports={
                    # Heading West (-1,0): right_of = (0,+1) South -> edge 2!
                    'south_sprint': {'edge': 2},
                },
                supports=[],
            ),
            'elements': [pt([11.0, 0.0])],
            'branches': [
                {
                    'id': 's5_south_express_rail',
                    'port': 'south_sprint',
                    'role': 'alt_main',
                    'to': 's5_join',
                    'to_port': 'south_in',
                    'route': [
                        {'id': 's5-alt-start-dock', 'road': 5},
                        sculpted_rail(
                            s5_alt_segs,
                            bank_stations=_auto_bank_for_path(s5_alt_segs, max_bank=18.0, num_stations=19),
                            ribs=KEEL,
                            pid='s5-alt-express-rail',
                        ),
                        {'id': 's5-alt-end-dock', 'road': 5},
                    ],
                }
            ],
        },
        velodrome_floor(
            [{'line': [72.0, 0.0, -10.0]}],
            flare_width=9.5,
            bank_stations=0.0,
            reward_fracs=[0.14, 0.30, 0.46, 0.62, 0.78, 0.90],
            pid='s5-processional-runway',
        ),
        {
            'id': 'deck3-nadir',
            'name': 's5_join',
            'floor_polygon': solar_octagon(
                radius=20.0,
                cut=7.0,
                hole_half=7.5,
                exit_edge=6,  # left_of(-x) = -z (North -> Finish Balloon!)
                path=[[9.0, -13.0], [20.0, -13.0]],
                ports={
                    # Heading West (-1,0): right_of = (0,+1) South -> edge 2!
                    'south_in': {'edge': 2, 'path': [[9.0, 13.0], [20.0, 13.0]]},
                },
                supports=[],
            ),
            'elements': [pt([10.0, -13.0]), pt([20.0, -13.0])],
        },
        {'id': 's5-finish-road', 'road': 15},
    ]

    return [s1, s2, s3, s4, s5]


# ==============================================================================
# 4. Tightly-Coupled Parametric Bridge Exoskeletons & Calatrava Landmarks
# ==============================================================================


def _world_sample_points(
    path_spec: dict[str, Any],
    entry_pos: list[float],
    entry_dir: list[float],
) -> list[tuple[tuple[float, float, float], tuple[float, float], float, float]]:
    samples = sample_path(path_spec)
    banks = stations(path_spec.get('bank', 0.0), 'bank', -75, 75)
    total = samples[-1].distance or 1.0
    dx0, dz0 = float(entry_dir[0]), float(entry_dir[1])
    norm0 = math.hypot(dx0, dz0) or 1.0
    dx0, dz0 = dx0 / norm0, dz0 / norm0
    px0, py0, pz0 = float(entry_pos[0]), float(entry_pos[1]), float(entry_pos[2])

    out = []
    for s in samples:
        lx, ly_right, lz_up = s.point
        wx = px0 + lx * dx0 + ly_right * dz0
        wz = pz0 + lx * dz0 - ly_right * dx0
        wy = py0 + lz_up
        tdx = s.direction[0] * dx0 + s.direction[1] * dz0
        tdz = s.direction[0] * dz0 - s.direction[1] * dx0
        tn = math.hypot(tdx, tdz) or 1.0
        bdeg = interpolate(banks, s.distance / total)
        out.append(((wx, wy, wz), (tdx / tn, tdz / tn), bdeg, s.distance))
    return out


def _make_curve_exoskeleton_parts(
    world_pts: list[tuple[tuple[float, float, float], tuple[float, float], float, float]],
    *,
    is_rail: bool = False,
    rib_spacing: float = 16.0,
    rib_wing: float = 9.0,
    keel_drop: float | None = None,
) -> list[dict[str, Any]]:
    parts: list[dict[str, Any]] = []
    if len(world_pts) < 2:
        return parts

    kdrop = keel_drop if keel_drop is not None else (3.5 if is_rail else 6.8)
    total_d = world_pts[-1][3]
    inset = min(4.0, total_d * 0.14)
    trimmed = [w for w in world_pts if inset <= w[3] <= total_d - inset]
    if len(trimmed) < 2:
        trimmed = world_pts
    step_idx = max(1, len(trimmed) // 36)
    keel_spine = [
        [round(p[0], 2), round(p[1] - kdrop, 2), round(p[2], 2)]
        for p, _t, _bdeg, _d in trimmed[::step_idx]
    ]
    p_last = trimmed[-1][0]
    end_pt = [round(p_last[0], 2), round(p_last[1] - kdrop, 2), round(p_last[2], 2)]
    if math.dist(keel_spine[-1], end_pt) > 0.5:
        keel_spine.append(end_pt)

    parts.append(
        {
            'sweep': {
                'material': 'Helios_Teal',
                'spine': keel_spine,
                'profile': [0.72, 0.90] if is_rail else [0.95, 1.15],
                'chamfer': 0.3,
            }
        }
    )
    gold_spine = [[pt[0], round(pt[1] - 1.3, 2), pt[2]] for pt in keel_spine]
    parts.append(
        {
            'sweep': {
                'material': 'Helios_Gold',
                'spine': gold_spine,
                'profile': [0.32, 0.28],
                'chamfer': 0.25,
            }
        }
    )

    next_d = max(inset + 2.0, rib_spacing * 0.65)
    wing_clear = 3.8 if is_rail else 6.0
    wing_outer = max(rib_wing, wing_clear + 2.4)
    for p, t, bdeg, d in trimmed:
        if d < next_d or d > total_d - max(inset + 2.0, rib_spacing * 0.50):
            continue
        next_d += rib_spacing
        rx, rz = t[1], -t[0]
        bank_tilt = math.sin(math.radians(bdeg))
        y_under = -(kdrop + 0.6)
        tip_y_base = -0.2 if is_rail else 0.4
        rib_ctrl = [
            (-wing_outer, tip_y_base - wing_outer * bank_tilt * 0.35),
            (-wing_clear, y_under + 0.8),
            (-wing_clear * 0.45, y_under),
            (0.0, y_under - 0.4),
            (wing_clear * 0.45, y_under),
            (wing_clear, y_under + 0.8),
            (wing_outer, tip_y_base + wing_outer * bank_tilt * 0.35),
        ]
        rib_spine = [
            [round(p[0] + lat * rx, 2), round(p[1] + dy, 2), round(p[2] + lat * rz, 2)]
            for lat, dy in rib_ctrl
        ]
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Marble',
                    'spine': rib_spine,
                    'profile': [0.34, 0.44] if is_rail else [0.44, 0.56],
                    'chamfer': 0.3,
                }
            }
        )
        for sign in (-1.0, 1.0):
            lat = sign * (wing_outer + 0.25)
            dy = tip_y_base + sign * wing_outer * bank_tilt * 0.35 + (1.4 if is_rail else 1.7)
            parts.append(
                {
                    'bipyramid': {
                        'material': 'Helios_Glow',
                        'center': [round(p[0] + lat * rx, 2), round(p[1] + dy, 2), round(p[2] + lat * rz, 2)],
                        'radius': 0.62 if is_rail else 0.82,
                        'half_height': 1.35 if is_rail else 1.75,
                        'sides': 6,
                    }
                }
            )
    return parts


def _make_helios_observatory_parts(
    center: tuple[float, float, float],
    deck_ys: list[float],
) -> list[dict[str, Any]]:
    cx, _cy, cz = center
    parts: list[dict[str, Any]] = [
        {
            'cylinder': {
                'material': 'Helios_Gold',
                'from': [cx - 2.2, -98.0, cz - 2.2],
                'to': [cx + 2.4, 26.0, cz + 2.4],
                'radius': [1.8, 0.35],
                'sides': 12,
            }
        },
        {
            'cylinder': {
                'material': 'Helios_Teal',
                'from': [cx + 1.8, -96.0, cz - 1.8],
                'to': [cx - 1.5, 18.0, cz + 1.5],
                'radius': [1.2, 0.25],
                'sides': 10,
            }
        },
        {
            'cylinder': {
                'material': 'Helios_Dial',
                'from': [cx, -100.2, cz],
                'to': [cx, -98.0, cz],
                'radius': [18.0, 18.0],
                'sides': 36,
            }
        },
        {
            'ring': {
                'material': 'Helios_Gold',
                'y_bottom': -100.5,
                'y_top': -97.6,
                'r_in': 17.5,
                'r_out': 20.5,
                'segments': 36,
            }
        },
        {
            'ring': {
                'material': 'Helios_Teal',
                'y_bottom': -101.2,
                'y_top': -98.6,
                'r_in': 20.5,
                'r_out': 24.5,
                'segments': 36,
            }
        },
        {
            'bipyramid': {
                'material': 'Helios_Glow',
                'center': [cx + 2.4, 28.0, cz + 2.4],
                'radius': 2.8,
                'half_height': 6.0,
                'sides': 8,
            }
        },
    ]

    for dy in deck_ys:
        parts.extend(
            [
                {
                    'ring': {
                        'material': 'Helios_Gold',
                        'y_bottom': round(dy - 7.0, 2),
                        'y_top': round(dy - 6.0, 2),
                        'r_in': 6.4,
                        'r_out': 8.4,
                        'segments': 16,
                    }
                },
                {
                    'ring': {
                        'material': 'Helios_Teal',
                        'y_bottom': round(dy - 7.4, 2),
                        'y_top': round(dy - 6.1, 2),
                        'r_in': 17.8,
                        'r_out': 22.0,
                        'segments': 16,
                    }
                },
                {
                    'ring': {
                        'material': 'Helios_Gold',
                        'y_bottom': round(dy - 8.0, 2),
                        'y_top': round(dy - 7.3, 2),
                        'r_in': 19.8,
                        'r_out': 22.8,
                        'segments': 16,
                    }
                },
            ]
        )
        for k in range(8):
            ang = math.radians(k * 45.0 + 22.5)
            ca, sa = math.cos(ang), math.sin(ang)
            parts.append(
                {
                    'cylinder': {
                        'material': 'Helios_Marble',
                        'from': [round(cx + 7.2 * ca, 2), round(dy - 7.6, 2), round(cz + 7.2 * sa, 2)],
                        'to': [round(cx + 21.4 * ca, 2), round(dy - 6.8, 2), round(cz + 21.4 * sa, 2)],
                        'radius': [0.55, 0.42],
                        'sides': 8,
                    }
                }
            )

    # Sweeping Calatrava flying buttresses: SE (45°), SW (135°), NE (315°), plus Twin-Arch NW Portal (202° & 248°)
    # framing the diagonal 225° NW High-Wire Bridge cleanly!
    for deg in (45.0, 135.0, 202.0, 248.0, 315.0):
        ang = math.radians(deg)
        ca, sa = math.cos(ang), math.sin(ang)
        spine = []
        for s in range(15):
            t = s / 14.0
            yy = -98.0 + t * 120.0
            rr = 34.5 + 4.5 * math.sin(math.pi * t) - 650.0 * max(0.0, t - 0.92) ** 2
            rr = max(29.0, rr)
            spine.append([round(cx + rr * ca, 2), round(yy, 2), round(cz + rr * sa, 2)])
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Marble',
                    'spine': spine,
                    'profile': [1.15, 1.45],
                    'chamfer': 0.35,
                }
            }
        )
        teal_spine = [
            [round(pt[0] + 1.9 * ca, 2), round(pt[1] - 0.8, 2), round(pt[2] + 1.9 * sa, 2)]
            for pt in spine
        ]
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Teal',
                    'spine': teal_spine,
                    'profile': [0.48, 0.62],
                    'chamfer': 0.25,
                }
            }
        )
        for ly in (-13.0, -52.0):
            t_l = (ly + 98.0) / 120.0
            rl = 34.5 + 4.5 * math.sin(math.pi * t_l) + 3.2
            parts.append(
                {
                    'bipyramid': {
                        'material': 'Helios_Glow',
                        'center': [round(cx + rl * ca, 2), ly, round(cz + rl * sa, 2)],
                        'radius': 1.45,
                        'half_height': 3.2,
                        'sides': 6,
                    }
                }
            )
    return parts


def _make_solar_chimney_cage_parts(rise: float) -> list[dict[str, Any]]:
    """Open-latticed Calatrava glass-and-gold Solar Chimney cage centered at local (0, 0, 0)!"""
    parts: list[dict[str, Any]] = []
    # Sweeping Calatrava flying buttresses: SE (45°), SW (135°), NE (315°), plus Twin-Arch NW Portal (202° & 248°)
    # framing the diagonal 225° NW High-Wire Bridge cleanly!
    for deg in (45.0, 135.0, 202.0, 248.0, 315.0):
        ang = math.radians(deg)
        ca, sa = math.cos(ang), math.sin(ang)
        spine = []
        for idx in range(9):
            t = idx / 8.0
            yy = -10.0 + t * (rise + 22.0)
            rr = 14.5 + 2.8 * math.sin(math.pi * t)
            spine.append([round(rr * ca, 2), round(yy, 2), round(rr * sa, 2)])
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Marble',
                    'spine': spine,
                    'profile': [0.70, 0.90],
                    'chamfer': 0.30,
                }
            }
        )
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Teal',
                    'spine': [[round(p[0] + 1.1 * ca, 2), p[1], round(p[2] + 1.1 * sa, 2)] for p in spine],
                    'profile': [0.35, 0.45],
                    'chamfer': 0.25,
                }
            }
        )
        top = spine[-1]
        parts.append(
            {
                'bipyramid': {
                    'material': 'Helios_Glow',
                    'center': [top[0], round(top[1] + 2.2, 2), top[2]],
                    'radius': 1.25,
                    'half_height': 2.6,
                    'sides': 6,
                }
            }
        )
    parts.append(
        {
            'ring': {
                'material': 'Helios_Gold',
                'y_bottom': -9.0,
                'y_top': -7.5,
                'r_in': 11.5,
                'r_out': 14.2,
                'segments': 24,
            }
        }
    )
    return parts


def _make_helix_spire_parts(drop: float) -> list[dict[str, Any]]:
    """Monumental fluted-teal & champagne-gold Sun-Spire column centered at local (0, 0, 0)!"""
    return [
        {
            'cylinder': {
                'material': 'Helios_Teal',
                'from': [0.0, -drop - 18.0, 0.0],
                'to': [0.0, 12.0, 0.0],
                'radius': [4.8, 1.8],
                'sides': 16,
            }
        },
        {
            'cylinder': {
                'material': 'Helios_Gold',
                'from': [0.0, -drop - 16.0, 0.0],
                'to': [0.0, 18.0, 0.0],
                'radius': [1.2, 0.35],
                'sides': 12,
            }
        },
        {
            'ring': {
                'material': 'Helios_Gold',
                'y_bottom': 2.0,
                'y_top': 3.4,
                'r_in': 5.5,
                'r_out': 8.2,
                'segments': 24,
            }
        },
        {
            'ring': {
                'material': 'Helios_Marble',
                'y_bottom': round(-drop - 10.0, 2),
                'y_top': round(-drop - 8.2, 2),
                'r_in': 6.5,
                'r_out': 11.0,
                'segments': 24,
            }
        },
        {
            'bipyramid': {
                'material': 'Helios_Glow',
                'center': [0.0, 20.5, 0.0],
                'radius': 2.6,
                'half_height': 5.6,
                'sides': 8,
            }
        },
    ]


def _make_armillary_ring_parts(
    r_in: float, r_out: float, mat: str, trim: str, nodes: int = 8
) -> list[dict[str, Any]]:
    parts: list[dict[str, Any]] = [
        {
            'ring': {
                'material': mat,
                'y_bottom': -0.75,
                'y_top': 0.75,
                'r_in': r_in,
                'r_out': r_out,
                'segments': 32,
            }
        },
        {
            'ring': {
                'material': trim,
                'y_bottom': 0.75,
                'y_top': 1.2,
                'r_in': r_in + 0.3,
                'r_out': r_out - 0.3,
                'segments': 32,
            }
        },
    ]
    rm = 0.5 * (r_in + r_out)
    for k in range(nodes):
        ang = 2.0 * math.pi * k / nodes
        parts.append(
            {
                'bipyramid': {
                    'material': 'Helios_Glow',
                    'center': [round(rm * math.cos(ang), 2), 0.0, round(rm * math.sin(ang), 2)],
                    'radius': 0.95,
                    'half_height': 1.9,
                    'sides': 6,
                }
            }
        )
    return parts


def _make_processional_portal_parts(span: float, height: float) -> list[dict[str, Any]]:
    """Outward-flaring Calatrava Sun-Sail Wing Gate (never crosses in front of ball!)."""
    parts: list[dict[str, Any]] = []
    for sign in (-1.0, 1.0):
        marble_spine = []
        teal_spine = []
        for idx in range(9):
            t = idx / 8.0
            yy = -20.0 + t * (height + 20.0)
            xx = sign * (span * (0.64 + 0.14 * t + 0.40 * (t ** 1.75)))
            marble_spine.append([round(xx, 2), round(yy, 2), 0.0])
            teal_spine.append([round(xx + sign * 1.25, 2), round(yy - 0.55, 2), 0.0])
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Marble',
                    'spine': marble_spine,
                    'profile': [0.92, 1.22],
                    'chamfer': 0.35,
                }
            }
        )
        parts.append(
            {
                'sweep': {
                    'material': 'Helios_Teal',
                    'spine': teal_spine,
                    'profile': [0.46, 0.58],
                    'chamfer': 0.28,
                }
            }
        )
        parts.append(
            {
                'cylinder': {
                    'material': 'Helios_Gold',
                    'from': [round(sign * (span * 0.68), 2), -14.0, 0.0],
                    'to': [round(sign * (span * 0.96), 2), round(height * 0.52, 2), 0.0],
                    'radius': [0.48, 0.32],
                    'sides': 8,
                }
            }
        )
        tip = marble_spine[-1]
        parts.append(
            {
                'bipyramid': {
                    'material': 'Helios_Glow',
                    'center': [round(tip[0] + sign * 0.3, 2), round(tip[1] + 2.0, 2), 0.0],
                    'radius': 1.25,
                    'half_height': 2.6,
                    'sides': 8,
                }
            }
        )
    return parts


def _make_solar_shuttle_parts() -> list[dict[str, Any]]:
    return [
        {
            'cylinder': {
                'material': 'Helios_Marble',
                'from': [-7.5, 0.0, 0.0],
                'to': [7.5, 0.0, 0.0],
                'radius': [0.4, 1.15],
                'sides': 10,
            }
        },
        {
            'cylinder': {
                'material': 'Helios_Gold',
                'from': [7.5, 0.0, 0.0],
                'to': [10.5, 0.0, 0.0],
                'radius': [1.15, 0.15],
                'sides': 10,
            }
        },
        {
            'box': {
                'material': 'Helios_Teal',
                'center': [0.5, 0.1, 3.6],
                'half': [3.4, 0.18, 2.8],
                'yaw': -20.0,
            }
        },
        {
            'box': {
                'material': 'Helios_Teal',
                'center': [0.5, 0.1, -3.6],
                'half': [3.4, 0.18, 2.8],
                'yaw': 20.0,
            }
        },
        {
            'box': {
                'material': 'Helios_Glow',
                'center': [1.5, 0.65, 0.0],
                'half': [4.2, 0.45, 0.65],
            }
        },
        {
            'bipyramid': {
                'material': 'Helios_Glow',
                'center': [-0.8, 0.15, 6.4],
                'radius': 0.55,
                'half_height': 1.2,
                'sides': 6,
            }
        },
        {
            'bipyramid': {
                'material': 'Helios_Glow',
                'center': [-0.8, 0.15, -6.4],
                'radius': 0.55,
                'half_height': 1.2,
                'sides': 6,
            }
        },
    ]


def _index_pieces(sectors: list[list[dict[str, Any]]]) -> dict[str, dict[str, Any]]:
    """Recursively index all pieces (including branch pieces!) by id."""
    out: dict[str, dict[str, Any]] = {}

    def _walk(items: list[dict[str, Any]]) -> None:
        for item in items:
            if 'id' in item:
                out[item['id']] = item
            for br in item.get('branches', []):
                _walk(br.get('route', []))

    for sec in sectors:
        _walk(sec)
    return out


def build_props_and_scripts(
    layout: Layout,
    sectors: list[list[dict[str, Any]]],
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    branch_route_by_id: dict[str, list[dict[str, Any]]] = {}
    for sec in sectors:
        for item in sec:
            for br_spec in item.get('branches', []):
                if 'id' in br_spec:
                    branch_route_by_id[br_spec['id']] = br_spec.get('route', [])

    poses = dict(layout.entry_poses)
    for br in layout.branch_records:
        br_route = branch_route_by_id.get(br.get('branch_id', ''), [])
        for bp in br.get('pieces', []):
            sp = bp['start_pos']
            pose_rec = {
                'position': [sp[0], round(sp[1] - 0.70, 6), sp[2]],
                'heading': list(bp['start_heading']),
            }
            idx_1 = int(bp.get('index', 0)) - 1
            if 0 <= idx_1 < len(br_route) and 'id' in br_route[idx_1]:
                poses.setdefault(f"route/id/{br_route[idx_1]['id']}", pose_rec)
            eid = str(bp.get('entity_id', ''))
            if eid:
                poses.setdefault(eid, pose_rec)

    def _pose(pid: str) -> tuple[list[float], list[float]]:
        e = poses[f'route/id/{pid}']
        return list(e['position']), list(e['heading'])

    def _along(p, d, dist: float, side: float = 0.0, dy: float = 0.0) -> list[float]:
        return [
            round(p[0] + dist * d[0] + side * d[1], 2),
            round(p[1] + dy, 2),
            round(p[2] + dist * d[1] - side * d[0], 2),
        ]

    def _arch_yaw(d) -> float:
        return 90.0 if abs(d[0]) > 0.5 else 0.0

    def _yaw_along(d) -> float:
        return round(math.degrees(math.atan2(-d[1], d[0])) % 360.0, 1)

    piece_by_id = _index_pieces(sectors)

    d1_p, d1_d = _pose('deck1-solstice')
    d2_p, _ = _pose('deck2-meridian')
    d3_p, _ = _pose('deck3-nadir')
    obs_center = (
        round(d1_p[0] + 25.0 * d1_d[0], 2),
        round(d1_p[1], 2),
        round(d1_p[2] + 25.0 * d1_d[1], 2),
    )

    # S4 Paper Ascending Helix landmark & S5 540° Descending Helix landmark (placed cleanly OUTSIDE rings!)
    h4_p, h4_d = _pose('s4-paper-helix')
    h4_r = _right_of((h4_d[0], h4_d[1]))
    h4_cx = round(h4_p[0] + 18.0 * h4_r[0], 2)
    h4_cz = round(h4_p[2] + 18.0 * h4_r[1], 2)
    hel_p, hel_d = _pose('s5-spiral-helix')
    hel_r = _right_of((hel_d[0], hel_d[1]))
    hel_cx = round(hel_p[0] + 20.0 * hel_r[0], 2)
    hel_cz = round(hel_p[2] + 20.0 * hel_r[1], 2)

    prop_defs: dict[str, Any] = {
        'helios_observatory': {
            'parts': _make_helios_observatory_parts(obs_center, [d1_p[1], d2_p[1], d3_p[1]]),
            'uv_scale': 0.14,
        },
        'solar_chimney_cage': {
            'parts': _make_helix_spire_parts(14.0),
            'uv_scale': 0.16,
        },
        'helix_sun_spire': {
            'parts': _make_helix_spire_parts(16.0),
            'uv_scale': 0.15,
        },
        'ring_mid_inner': {
            'parts': _make_armillary_ring_parts(12.5, 14.5, 'Helios_Teal', 'Helios_Gold', 8),
            'uv_scale': 0.16,
        },
        'ring_mid_outer': {
            'parts': _make_armillary_ring_parts(17.0, 19.0, 'Helios_Marble', 'Helios_Gold', 10),
            'uv_scale': 0.16,
        },
        'ring_lower': {
            'parts': _make_armillary_ring_parts(15.0, 17.5, 'Helios_Teal', 'Helios_Gold', 12),
            'uv_scale': 0.16,
        },
        'ring_helix': {
            'parts': _make_armillary_ring_parts(8.5, 10.5, 'Helios_Teal', 'Helios_Gold', 8),
            'uv_scale': 0.16,
        },
        'solar_prism': {
            'parts': [
                {
                    'bipyramid': {
                        'material': 'Helios_Glow',
                        'center': [0.0, 0.0, 0.0],
                        'radius': 2.3,
                        'half_height': 5.2,
                        'sides': 6,
                    }
                },
                {
                    'ring': {
                        'material': 'Helios_Gold',
                        'y_bottom': -0.35,
                        'y_top': 0.35,
                        'r_in': 2.8,
                        'r_out': 3.5,
                        'segments': 18,
                    }
                },
            ],
            'uv_scale': 0.18,
        },
        'solar_shuttle': {'parts': _make_solar_shuttle_parts(), 'uv_scale': 0.18},
    }

    props: list[dict[str, Any]] = [
        {
            'name': 'Helios_Observatory',
            'def': 'helios_observatory',
            'position': [0.0, 0.0, 0.0],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Paper_Helix_Beacon',
            'def': 'solar_chimney_cage',
            'position': [round(h4_cx - 32.0, 2), round(h4_p[1] + 12.0, 2), round(h4_cz, 2)],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Helix_Sun_Spire',
            'def': 'helix_sun_spire',
            'position': [round(hel_cx + 32.0, 2), round(hel_p[1], 2), round(hel_cz - 18.0, 2)],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Helix_Ring_Spin',
            'def': 'ring_helix',
            'position': [hel_cx, round(hel_p[1] - 25.0, 2), hel_cz],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Solar_Ring_Upper',
            'def': 'ring_mid_inner',
            'position': [obs_center[0], -13.0, obs_center[2]],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Solar_Ring_Outer',
            'def': 'ring_mid_outer',
            'position': [obs_center[0], -13.0, obs_center[2]],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Solar_Ring_Lower',
            'def': 'ring_lower',
            'position': [obs_center[0], -39.0, obs_center[2]],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Atrium_Prism_Upper',
            'def': 'solar_prism',
            'position': [obs_center[0], -13.0, obs_center[2]],
            'collision': 'none',
            'shadow': False,
        },
        {
            'name': 'Atrium_Prism_Lower',
            'def': 'solar_prism',
            'position': [obs_center[0], -39.0, obs_center[2]],
            'collision': 'none',
            'shadow': False,
        },
    ]

    scripts: list[dict[str, Any]] = [
        {
            'kind': 'rotate',
            'target': 'Solar_Ring_Upper',
            'script_name': 'Solar_Ring_Upper_Spin',
            'axis': [0.0, 1.0, 0.0],
            'angle_deg': 360.0,
            'period_ms': 9500.0,
        },
        {
            'kind': 'rotate',
            'target': 'Solar_Ring_Outer',
            'script_name': 'Solar_Ring_Outer_Spin',
            'axis': [0.0, 1.0, 0.0],
            'angle_deg': -360.0,
            'period_ms': 14500.0,
        },
        {
            'kind': 'rotate',
            'target': 'Solar_Ring_Lower',
            'script_name': 'Solar_Ring_Lower_Spin',
            'axis': [0.22, 0.95, 0.18],
            'angle_deg': 360.0,
            'period_ms': 12000.0,
        },
        {
            'kind': 'rotate',
            'target': 'Helix_Ring_Spin',
            'script_name': 'Helix_Ring_Spin_Script',
            'axis': [0.0, 1.0, 0.0],
            'angle_deg': -360.0,
            'period_ms': 7500.0,
        },
        {
            'kind': 'bob',
            'target': 'Atrium_Prism_Upper',
            'script_name': 'Atrium_Prism_Upper_Bob',
            'center': [obs_center[0], -13.0, obs_center[2]],
            'axis': [0.0, 1.0, 0.0],
            'amplitude': 2.2,
            'period_ms': 4400.0,
            'segments': 8,
        },
        {
            'kind': 'bob',
            'target': 'Atrium_Prism_Lower',
            'script_name': 'Atrium_Prism_Lower_Bob',
            'center': [obs_center[0], -39.0, obs_center[2]],
            'axis': [0.0, 1.0, 0.0],
            'amplitude': 2.8,
            'period_ms': 5000.0,
            'segments': 8,
        },
    ]

    # Spline-fitted Calatrava gull-wing exoskeletons across BOTH Main AND Alt_Main curves!
    exo_targets = [
        ('s1-velodrome-east', 'floor_path', False, 16.0, 8.8, None),
        ('s1-velodrome-south', 'floor_path', False, 16.0, 8.4, None),
        ('s1-velodrome-rail', 'rail_path', True, 14.0, 5.8, None),
        ('s1-alt-express-rail', 'rail_path', True, 15.0, 5.8, None),
        ('s2-cantilever-span', 'floor_path', False, 13.0, 9.8, None),
        ('s3-stone-turn-east', 'floor_path', False, 15.0, 8.2, None),
        ('s3-camelback-wave', 'floor_path', False, 18.0, 8.4, None),
        ('s3-alt-stone-chord', 'rail_path', True, 18.0, 5.8, None),
        ('s4-paper-skywalk', 'floor_path', False, 15.0, 7.6, None),
        ('s4-alt-clothoid', 'floor_path', False, 16.0, 8.2, None),
        ('s4-alt-sky-glide', 'floor_path', False, 18.0, 7.8, None),
        ('s5-finale-bowl', 'floor_path', False, 14.0, 8.6, None),
        ('s5-processional-runway', 'floor_path', False, 14.0, 9.0, None),
        ('s5-alt-express-rail', 'rail_path', True, 16.0, 5.8, None),
    ]
    for pid, path_key, is_rail, spacing, wing, kdrop in exo_targets:
        ep, ed = _pose(pid)
        wpts = _world_sample_points(piece_by_id[pid][path_key], ep, ed)
        exo_parts = _make_curve_exoskeleton_parts(
            wpts, is_rail=is_rail, rib_spacing=spacing, rib_wing=wing, keel_drop=kdrop
        )
        def_name = f'exo_{pid.replace("-", "_")}'
        prop_defs[def_name] = {'parts': exo_parts, 'uv_scale': 0.18}
        props.append(
            {
                'name': f'Exo_{pid.replace("-", "_")}',
                'def': def_name,
                'position': [0.0, 0.0, 0.0],
                'collision': 'none',
                'shadow': False,
                'clearance': 'allow',
            }
        )

    # Graduated 5-Portal Outward-Flaring Calatrava Sun-Sail Colonnade along S5 Processional Runway
    # + matching Sun-Sail Gates framing S3 Camelback Canyon & S4 Paper Skywalk!
    run_p, run_d = _pose('s5-processional-runway')
    run_yaw = _arch_yaw(run_d)
    for k in range(5):
        frac = 0.14 + k * 0.18
        span = round(17.5 - k * 0.7, 2)
        h = round(23.5 - k * 0.6, 2)
        pdef = f'portal_grad_{k + 1}'
        prop_defs[pdef] = {'parts': _make_processional_portal_parts(span, h), 'uv_scale': 0.15}
        props.append(
            {
                'name': f'Processional_Portal_{k + 1}',
                'def': pdef,
                'position': _along(run_p, run_d, frac * 72.0, dy=-frac * 10.0),
                'turn': run_yaw,
                'collision': 'none',
                'shadow': False,
            }
        )

    prop_defs['wing_landmark'] = {'parts': _make_processional_portal_parts(19.0, 21.0), 'uv_scale': 0.15}
    s3w_p, s3w_d = _pose('s3-camelback-wave')
    s4w_p, s4w_d = _pose('s4-paper-skywalk')
    for idx, frac in enumerate((0.25, 0.75), start=1):
        props.append(
            {
                'name': f'Canyon_Wing_Gate_{idx}',
                'def': 'wing_landmark',
                'position': _along(s3w_p, s3w_d, frac * 168.16, dy=-frac * 8.0 + 1.5),
                'turn': _arch_yaw(s3w_d),
                'collision': 'none',
                'shadow': False,
            }
        )
    props.append(
        {
            'name': 'Skywalk_Wing_Gate',
            'def': 'wing_landmark',
            'position': _along(s4w_p, s4w_d, 40.0, dy=3.0),
            'turn': _arch_yaw(s4w_d),
            'collision': 'none',
            'shadow': False,
        }
    )

    # Twin Racing Solar Shuttles bracketing BOTH S5 Processional Runway (North) & South Express Rail (South)!
    sh_yaw = _yaw_along(run_d)
    sl_start = _along(run_p, run_d, -4.0, side=-24.0, dy=6.0)
    sl_mid = _along(run_p, run_d, 30.0, side=-24.0, dy=1.5)
    sl_end = _along(run_p, run_d, 64.0, side=-24.0, dy=-3.0)

    sr_start = _along(run_p, run_d, 64.0, side=62.0, dy=-3.0)
    sr_mid = _along(run_p, run_d, 30.0, side=62.0, dy=1.5)
    sr_end = _along(run_p, run_d, -4.0, side=62.0, dy=6.0)

    w2_p, w2_d = _pose('s2-mobius-weave')
    # Orbit smoothly South of the Möbius Figure-8 (clear of North High-Wire Beam!)
    w2_pts = [
        _along(w2_p, w2_d, -18.0, side=-36.0, dy=16.0),
        _along(w2_p, w2_d, 32.0, side=-36.0, dy=20.0),
        _along(w2_p, w2_d, 32.0, side=22.0, dy=22.0),
        _along(w2_p, w2_d, -18.0, side=22.0, dy=18.0),
    ]

    props.extend(
        [
            {
                'name': 'Solar_Shuttle_Left',
                'def': 'solar_shuttle',
                'position': sl_start,
                'turn': sh_yaw,
                'collision': 'none',
                'shadow': False,
            },
            {
                'name': 'Solar_Shuttle_Right',
                'def': 'solar_shuttle',
                'position': sr_start,
                'turn': (sh_yaw + 180.0) % 360.0,
                'collision': 'none',
                'shadow': False,
            },
            {
                'name': 'Solar_Drone_Weave',
                'def': 'solar_shuttle',
                'position': w2_pts[0],
                'turn': _yaw_along(w2_d),
                'collision': 'none',
                'shadow': False,
            },
        ]
    )
    scripts.extend(
        [
            {
                'kind': 'shuttle',
                'target': 'Solar_Shuttle_Left',
                'script_name': 'Solar_Shuttle_Left_Run',
                'start': sl_start,
                'station': sl_mid,
                'end': sl_end,
                'cruise_speed': 32.0,
                'accel_dist': 14.0,
                'station_dwell_ms': 400.0,
                'end_dwell_ms': 800.0,
            },
            {
                'kind': 'shuttle',
                'target': 'Solar_Shuttle_Right',
                'script_name': 'Solar_Shuttle_Right_Run',
                'start': sr_start,
                'station': sr_mid,
                'end': sr_end,
                'cruise_speed': 32.0,
                'accel_dist': 14.0,
                'station_dwell_ms': 400.0,
                'end_dwell_ms': 800.0,
                'initial_delay_ms': 500.0,
            },
            {
                'kind': 'waypoints',
                'target': 'Solar_Drone_Weave',
                'script_name': 'Solar_Drone_Weave_Loop',
                'points': w2_pts,
                'speed': 24.0,
                'closed': True,
            },
        ]
    )

    return prop_defs, props, {'dispatcher_name': 'Helios_Dispatcher', 'items': scripts}


def build_route() -> dict[str, Any]:
    sectors = build_sectors()
    base: dict[str, Any] = {
        'schema_version': 1,
        'name': 'Helios Velodrome',
        'description': (
            'Multi-path bespoke parametric Solar Observatory & Sky Velodrome: 5 playable '
            'alt_main fork-and-rejoin splits across 7 track morphologies (velodrome bowls, '
            '3D Möbius figure-8 weave, high-wire single-tube beam, 10u Stone free-fall '
            'drop-shaft, double-crest camelback waves, 14u Paper thermal Solar Chimney vs '
            'Clothoid sky-climb, and 540-deg corkscrew silver helix into a dual-lane '
            '5-portal Sun-Sail Processional finale converging on 3 concentric Solar Decks).'
        ),
        'sector_names': [
            'Solstice Split: Sun-Bowl Velodrome vs Inner Express Rail',
            'Meridian Split: Möbius Figure-8 Weave vs High-Wire Beam',
            'Stone Drop-Shaft & Camelback Canyon vs Inner Rail Chord',
            'Paper Ascent: 360° Ascending Silver Helix vs Clothoid Sky-Ribbon',
            '540° Corkscrew Helix & Dual-Lane Sun-Sail Finale',
        ],
        'start': {'x': 0.0, 'z': -52.39, 'heading': '+z'},
        'death_zones': {
            'tile': 25,
            'clearance': 18,
            'quantum': 5,
            'depth': 20,
            'margin': 80,
        },
        'sectors': sectors,
    }

    layout = Layout(base)
    print('=== Pass 1 Multi-Path Layout Landmarks ===')
    print(f'  Start:  ({layout.start[0]:.2f}, 0.00, {layout.start[1]:.2f}) dir={layout.heading}')
    for key in ('deck1-solstice', 'deck2-meridian', 'deck3-nadir'):
        p = layout.entry_poses[f'route/id/{key}']
        pos, hd = p['position'], p['heading']
        cx, cz = pos[0] + 25.0 * hd[0], pos[2] + 25.0 * hd[1]
        print(f'  {key:16s} center: ({cx:.2f}, {pos[1]:.2f}, {cz:.2f}) dir={hd}')
    print(f'  Branches ({len(layout.branch_records)}):')
    for br in layout.branch_records:
        print(
            f"    S{br['sector']} {br['branch_id']:24s} role={br['role']} -> {br['to_node']} "
            f"entry={[round(v,2) for v in br['entry_pos']]} exit={[round(v,2) for v in br['exit_pos']]}"
        )
    for idx, (cp_pos, cp_dir) in enumerate(layout.checkpoints, start=1):
        print(f'  CP {idx}:   ({cp_pos[0]:.2f}, {cp_pos[1]:.2f}, {cp_pos[2]:.2f}) dir={cp_dir}')
    if layout.balloon is not None:
        bp, bd = layout.balloon
        print(f'  Finish: ({bp[0]:.2f}, {bp[1]:.2f}, {bp[2]:.2f}) dir={bd}')
    if layout.warnings:
        print('  Warnings:', layout.warnings)

    prop_defs, props, scripts = build_props_and_scripts(layout, sectors)
    base['materials'] = build_materials()
    base['prop_defs'] = prop_defs
    base['props'] = props
    base['scripts'] = scripts
    base['gameplay'] = {
        'contracts': [
            {'id': 'cp-1', 'event': 'Checkpoint reached', 'sector': 1, 'after': []},
            {'id': 'cp-2', 'event': 'Checkpoint reached', 'sector': 2, 'after': ['cp-1']},
            {'id': 's3-stone', 'at': 'route/id/s3-to-stone', 'ball': 'Stone', 'after': ['cp-2']},
            {'id': 'cp-3', 'event': 'Checkpoint reached', 'sector': 3, 'after': ['s3-stone']},
            {'id': 's4-paper', 'at': 'route/id/s4-to-paper', 'ball': 'Paper', 'after': ['cp-3']},
            {'id': 'cp-4', 'event': 'Checkpoint reached', 'sector': 4, 'after': ['s4-paper']},
            {'id': 's5-wood', 'at': 'route/id/s5-to-wood', 'ball': 'Wood', 'after': ['cp-4']},
            {'id': 'finish', 'event': 'Level_Finish', 'sector': 5, 'after': ['s5-wood']},
        ]
    }
    return base


def main() -> int:
    generate_textures(HERE)
    route = build_route()
    out_path = HERE / 'route.json'
    out_path.write_text(json.dumps(route, indent=2), encoding='utf-8')
    print(
        f"Wrote {out_path} ({len(route['sectors'])} sectors, "
        f"{len(route['props'])} architectural props, "
        f"{len(route['scripts']['items'])} Stock Virtools scripts)"
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
