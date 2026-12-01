#!/usr/bin/env python3
"""patch.py: route.json = the old Rail Haven (../../rail-haven/src/route.json)
with its empty stretches filled in place.  Each edit keeps the old pieces' ids
and, where it can, their lengths, so the level keeps its shape."""
import copy, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'rail-haven/src/route.json'


def pt(at):
    return {"kind": "P_Extra_Point", "at": at}


def life(at):
    return {"kind": "P_Extra_Life", "at": at}


def find(sector, pid):
    return next(i for i, p in enumerate(sector) if p.get('id') == pid)


def split_rail(sector, pid, parts):
    """Replaces rail pid by parts (same total length): rails and pads."""
    i = find(sector, pid)
    sector[i:i + 1] = parts


def main():
    d = json.loads(OLD.read_text(encoding='utf-8'))
    d['name'] = 'Interlock Loop'
    if isinstance(d.get('mechanisms'), dict):
        d['mechanisms'].pop('instances', None)
    s = d['sectors']

    # S1: the long rails round the cargo approach get pads with rewards
    s1 = s[0]
    split_rail(s1, 's01-rail-01', [
        {"id": "s01-rail-01a", "rail": 12.5, "drop": 1.5},
        {"id": "s01-pad-01", "road": 10, "elements": [pt([5, 0])]},
        {"id": "s01-rail-01b", "rail": 12.5, "drop": 1.5}])

    # S2: the second crest of the zigzag gets its sack too
    s2 = s[1]
    s2[find(s2, 's02-beam-03')]["sack"] = True

    def bezier_length(p0, segs):
        import math
        pts, prev, total = [], (0.0, 0.0, 0.0), 0.0
        for seg in segs:
            c1, c2, e = seg['bezier']
            a = prev
            for k in range(1, 201):
                t = k / 200
                q = tuple((1-t)**3*a[i] + 3*(1-t)**2*t*c1[i] + 3*(1-t)*t*t*c2[i] + t**3*e[i] for i in range(3))
                total += math.dist(p0, q); p0 = q
            prev = e
        return total

    def reward(sector, pid, fractions, kind='ExtraPoint'):
        piece = sector[find(sector, pid)]
        path = piece['rail_path']
        import math
        seg = path['segments'][0]
        if 'arc' in seg:
            a = seg['arc']
            length = math.hypot(math.radians(abs(a['angle'])) * a['radius'], a.get('rise', 0))
        else:
            length = bezier_length((0.0, 0.0, 0.0), path['segments'])
        piece.setdefault('elements', []).extend(
            {"resource": kind, "at": [round(f * length, 3), 0]} for f in fractions)

    # S4: the long straight gets a pad; rewards along its curves
    s4 = s[3]
    split_rail(s4, 's04-rail-01', [
        {"id": "s04-rail-01a", "rail": 15},
        {"id": "s04-pad-01", "road": 10, "elements": [pt([5, 0])]},
        {"id": "s04-rail-01b", "rail": 55}])
    reward(s4, 's04-rail_path-01', [0.5])
    reward(s4, 's04-rail_path-03', [0.5])

    # S5: a reward up its opening climb
    reward(s[4], 's05-rail_path-01', [0.55])

    # S7: rewards along its long opening curves and its closing helix and sweep
    s7 = s[6]
    reward(s7, 's07-rail_path-01', [0.5])
    reward(s7, 's07-rail_path-02', [0.5])
    reward(s7, 's07-rail_path-03', [0.45])
    reward(s7, 's07-rail_path-05', [0.33, 0.67])
    reward(s7, 's07-rail_path-06', [0.5])

    (HERE / 'route.json').write_text(json.dumps(d, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
