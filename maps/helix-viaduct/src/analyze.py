#!/usr/bin/env python3
"""analyze.py SECTOR...: what each out/rh3_sN run came to -- its events, where
the ball fell (and the steer point it was heading for), and its stalls."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SENT = re.compile(r'^\[(\d+)\]\s+Send Message#\d+ sends "([^"]+)" to All_Gameplay')
EVENTS = ("Checkpoint reached", "Level_Finish", "Ball Off")


def main() -> int:
    for n in sys.argv[1:]:
        d = ROOT / "out" / f"rh3_s{n}"
        print(f"== sector {n}")
        report = (ROOT / "out" / f"rh3_s{n}.txt").read_text(errors="replace")
        for line in report.splitlines():
            if line.startswith("play:") or line.lstrip().startswith("still"):
                print("  " + line.strip())
        trace = {}
        steer = d / "steer.csv"
        if steer.exists():
            for line in steer.read_text().splitlines():
                if line[:1].isdigit():
                    v = line.split(",")
                    trace[int(v[0])] = (tuple(round(float(x), 1) for x in v[1:4]), int(v[5]))
        points = json.loads((d / "route_points.json").read_text())
        with open(d / "run.log", errors="replace") as log:
            for line in log:
                m = SENT.match(line)
                if m and m.group(2) in EVENTS:
                    frame = int(m.group(1))
                    where = ""
                    if m.group(2) == "Ball Off":
                        back = max((f for f in trace if f <= frame - 30), default=None)
                        if back is not None:
                            pos, idx = trace[back]
                            where = f" from {pos} heading for point {idx} {points[idx] if idx < len(points) else ''}"
                    print(f"  [{frame}] {m.group(2)}{where}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
