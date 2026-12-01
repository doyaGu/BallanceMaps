#!/usr/bin/env python3
"""Inspect per-sector IVP runs in out/hs_sN: events, fall locations, and stalls."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SENT = re.compile(r'^\[(\d+)\]\s+Send Message#\d+ sends "([^"]+)" to All_Gameplay')
EVENTS = ("Checkpoint reached", "Level_Finish", "Ball Off")


def main() -> int:
    sectors = sys.argv[1:] or [str(i) for i in range(1, 9)]
    for n in sectors:
        d = ROOT / "out" / f"hs_s{n}"
        txt = ROOT / "out" / f"hs_s{n}.txt"
        print(f"== sector {n} ==")
        if txt.exists():
            for line in txt.read_text(errors="replace").splitlines():
                if any(k in line for k in ("play:", "still", "fell", "missed", "gameplay:", "error:")):
                    print("  " + line.strip())
        trace = {}
        steer = d / "steer.csv"
        if steer.exists():
            for line in steer.read_text().splitlines():
                if line[:1].isdigit():
                    v = line.split(",")
                    trace[int(v[0])] = (tuple(round(float(x), 1) for x in v[1:4]), int(v[5]))
        pts_file = d / "route_points.json"
        points = json.loads(pts_file.read_text()) if pts_file.exists() else []
        log_file = d / "run.log"
        if log_file.exists():
            with open(log_file, errors="replace") as log:
                for line in log:
                    m = SENT.match(line)
                    if m and m.group(2) in EVENTS:
                        frame = int(m.group(1))
                        where = ""
                        if m.group(2) == "Ball Off":
                            back = max((f for f in trace if f <= frame - 30), default=None)
                            if back is not None:
                                pos, idx = trace[back]
                                pt = points[idx] if idx < len(points) else ""
                                where = f" from {pos} -> pt[{idx}] {pt}"
                        print(f"  [{frame}] {m.group(2)}{where}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
