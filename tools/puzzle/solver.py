"""Abstract Puzzle IR, exact BFS solver, and anti-shortcut / deadlock auditor for Ballance logic maps.

Models stock Ballance (zero-script) state-space mechanics:
- Player ball material: Wood, Stone, Paper (switched via P_Trafo_* pads)
- Type-gated passages:
    * open: any ball
    * drop: one-way drop (any ball)
    * paper_lift: P_Modul_18 vertical wind lift (Paper only, directed)
    * paper_slabs: P_Modul_41 fragile paper bridge (Paper only)
    * plates: P_Modul_29 hanging plates (Wood or Paper; Stone falls through)
    * drawbridge: P_Modul_25 upright stone drawbridge (Stone from near side tips it open permanently)
    * switch_bridge: P_Modul_37 bridge opened permanently by a SwitchSpec latch
    * box_pit: chasm bridged permanently once required number of P_Box crates fill a PitSpec
    * stonebox: P_Modul_34 upper walkway gap bridged permanently once Stone shoves lower box
- Movable P_Box crates (Sokoban-style pushing, blocking corridors, filling pits, dropping ledges)
- Movable free balls (P_Ball_Stone / P_Ball_Wood / P_Ball_Paper) pushed to trigger switches
- Stock Ballance death-carry rule (`Ball Off` in current sector):
    preserves player's current ball material, resets all boxes/free balls/latches/pits in the sector,
    and spends 1 life — audited automatically to detect unintended death-carry exploits (or prove
    intentional death-carry puzzles).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Literal

BallKind = Literal["Wood", "Stone", "Paper"]
EdgeKind = Literal[
    "open",
    "drop",
    "paper_lift",
    "paper_slabs",
    "plates",
    "drawbridge",
    "switch_bridge",
    "box_pit",
    "stonebox",
]

ALL_BALLS: tuple[BallKind, ...] = ("Wood", "Stone", "Paper")


@dataclass(frozen=True)
class Room:
    id: str
    trafo: BallKind | None = None
    # Whether the player can intentionally jump off a ledge / into the void from this room.
    can_fall: bool = True
    # Optional semantic group / floor level for visualization & geometry compilation.
    deck: int = 0
    note: str = ""


@dataclass(frozen=True)
class Edge:
    u: str
    v: str
    kind: EdgeKind = "open"
    directed: bool = False
    # For drawbridge / switch_bridge / stonebox: ID of the permanent 0->1 latch that opens this edge.
    latch_id: str | None = None
    # For box_pit: ID of the PitSpec that must be filled to bridge this edge.
    pit_id: str | None = None
    # If set, a P_Box sitting in this room blocks passage across this edge (narrow corridor blocker).
    blocked_by_box_at: str | None = None
    # Whether a P_Box can be pushed across this edge (False for ball-only 4.4-high lintels,
    # Phys_FloorStopper barriers, paper lifts, hanging plates, fragile slabs, etc.).
    box_passable: bool = False
    # Whether a free P_Ball_* can be pushed across this edge.
    free_ball_passable: bool = False
    note: str = ""


@dataclass(frozen=True)
class PitSpec:
    id: str
    # Number of P_Box crates required to fill this pit (1 or 2).
    capacity: int = 1
    # Pairs of (pusher_room, box_room) from which a Wood/Stone player in pusher_room
    # can push a box located in box_room directly into this pit.
    entries: tuple[tuple[str, str], ...] = ()
    # Minimum ball kinds able to push a box into this pit (Wood and Stone; Paper cannot push P_Box).
    push_balls: tuple[BallKind, ...] = ("Wood", "Stone")


@dataclass(frozen=True)
class BoxPushRule:
    """Explicit Sokoban push transition: player in `pusher_room` pushes box from `from_room` to `to_room`.

    Player ends in `from_room` (or stays in `pusher_room` if `player_follows=False`, e.g. chute drop).
    If `requires_latch` is set, that latch must be open first.
    If `requires_pit` is set, that pit must be filled first.
    """

    pusher_room: str
    from_room: str
    to_room: str
    push_balls: tuple[BallKind, ...] = ("Wood", "Stone")
    player_follows: bool = True
    requires_latch: str | None = None
    requires_pit: str | None = None
    # Optional extra room that must NOT hold another box (for tight clearance checks).
    clear_rooms: tuple[str, ...] = ()


@dataclass(frozen=True)
class FreeBallSpec:
    id: str
    kind: BallKind  # Usually "Stone" for P_Ball_Stone counterweight
    start_room: str


@dataclass(frozen=True)
class SwitchSpec:
    """Permanent 0->1 latch trigger (P_Modul_37 counterweight switch or P_Modul_34 stonebox channel)."""

    id: str
    latch_id: str
    # Room the player must occupy to trigger (e.g. pushing stonebox or pushing free ball onto pad).
    room: str
    # Allowed player ball types to perform the action directly (e.g. ("Stone",) for P_Modul_34/direct P_Modul_37,
    # or ("Wood", "Stone") when pushing a free P_Ball_Stone onto P_Modul_37).
    player_balls: tuple[BallKind, ...] = ("Stone",)
    # If set, a free ball of this kind must currently be in `free_ball_room` (consumed onto the switch pad).
    needs_free_ball_kind: BallKind | None = None
    free_ball_room: str | None = None
    # Optional prerequisite latch/pit to access the trigger mechanism itself.
    requires_latch: str | None = None
    requires_pit: str | None = None
    note: str = ""


@dataclass(frozen=True)
class PuzzleSpec:
    name: str
    rooms: tuple[Room, ...]
    edges: tuple[Edge, ...]
    start_room: str
    goal_room: str
    start_ball: BallKind = "Wood"
    # Optional ball type restriction at goal (None = any ball can enter PE_Balloon / checkpoint).
    goal_balls: tuple[BallKind, ...] = ALL_BALLS
    # Initial rooms of each P_Box (sorted internally for symmetry reduction!).
    box_starts: tuple[str, ...] = ()
    # Explicit Sokoban push rules (gives total precision over 2D/3D room geometry & corner deadlocks).
    box_pushes: tuple[BoxPushRule, ...] = ()
    pits: tuple[PitSpec, ...] = ()
    free_balls: tuple[FreeBallSpec, ...] = ()
    switches: tuple[SwitchSpec, ...] = ()
    # Free-ball push rules: (pusher_room, from_room, to_room, allowed_pusher_balls, requires_latch, requires_pit)
    free_ball_pushes: tuple[BoxPushRule, ...] = ()
    # Rooms that can hold at most 1 box (default: all rooms hold at most 1 box).
    multi_box_rooms: tuple[str, ...] = ()
    # Whether each distinct action counts as 1 logical step (move/trafo/push/open/trigger/death).
    # Note: we collapse trivial zero-effect moves automatically via BFS state deduplication.

    def validate(self) -> None:
        room_ids = {r.id for r in self.rooms}
        if len(room_ids) != len(self.rooms):
            raise ValueError("Duplicate room IDs in PuzzleSpec")
        if self.start_room not in room_ids:
            raise ValueError(f"start_room {self.start_room!r} not in rooms")
        if self.goal_room not in room_ids:
            raise ValueError(f"goal_room {self.goal_room!r} not in rooms")
        pit_ids = {p.id for p in self.pits}
        for e in self.edges:
            if e.u not in room_ids or e.v not in room_ids:
                raise ValueError(f"Edge ({e.u}, {e.v}) references unknown room")
            if e.kind == "box_pit" and e.pit_id not in pit_ids:
                raise ValueError(f"box_pit edge ({e.u}, {e.v}) references unknown pit {e.pit_id!r}")
            if e.kind in ("drawbridge", "switch_bridge", "stonebox") and not e.latch_id:
                raise ValueError(f"{e.kind} edge ({e.u}, {e.v}) must specify latch_id")
            if e.blocked_by_box_at and e.blocked_by_box_at not in room_ids:
                raise ValueError(f"Edge blocked_by_box_at unknown room {e.blocked_by_box_at!r}")
        for r in self.box_starts:
            if r not in room_ids:
                raise ValueError(f"box_starts references unknown room {r!r}")
        for fb in self.free_balls:
            if fb.start_room not in room_ids:
                raise ValueError(f"FreeBall {fb.id!r} references unknown room {fb.start_room!r}")
        for sw in self.switches:
            if sw.room not in room_ids:
                raise ValueError(f"Switch {sw.id!r} references unknown room {sw.room!r}")
            if sw.free_ball_room and sw.free_ball_room not in room_ids:
                raise ValueError(f"Switch {sw.id!r} references unknown free_ball_room {sw.free_ball_room!r}")
        for p in self.pits:
            for pr, br in p.entries:
                if pr not in room_ids or br not in room_ids:
                    raise ValueError(f"Pit {p.id!r} entry ({pr}, {br}) references unknown room")
        for rule in (*self.box_pushes, *self.free_ball_pushes):
            for rid in (rule.pusher_room, rule.from_room, rule.to_room, *rule.clear_rooms):
                if rid not in room_ids:
                    raise ValueError(f"Push rule references unknown room {rid!r}")


# State representation (compact hashable tuple):
# (room_idx, ball_idx, boxes_sorted_tuple, free_balls_tuple, latches_mask, pit_counts_tuple, deaths_used)
State = tuple[int, int, tuple[int, ...], tuple[int, ...], int, tuple[int, ...], int]


@dataclass
class SolveResult:
    solvable: bool
    min_steps: int | None
    witness: list[str]
    states_explored: int
    dead_end_states: int
    exhausted: bool
    # All states on at least one shortest path (when solvable and full graph explored)
    goal_state: State | None = None
    # Key actions (excluding plain room-to-room walks) in witness for measuring pure puzzle depth
    key_steps: int | None = None
    key_witness: list[str] = field(default_factory=list)


@dataclass
class AuditReport:
    puzzle_name: str
    clean: SolveResult
    death_carry_1: SolveResult
    death_carry_exploit: bool
    # Map of ablation_name -> min_steps when that mechanism/resource is removed or pre-opened
    ablations: dict[str, int | None]
    redundant_elements: list[str]
    # Fraction of reachable states from which the goal is NO LONGER reachable (irreversible deadlocks)
    unreachable_from_goal_ratio: float
    # Maximum number of non-trivial actions a player can take AFTER entering a deadlocked state
    # (low = friendly short-feedback deadlock; very high = painful delayed deadlock)
    max_delayed_deadlock_depth: int
    # Mandatory milestones present in EVERY shortest zero-death solution
    mandatory_milestones: list[str]
    warnings: list[str]


class _CompiledPuzzle:
    """Indexed, fast-transition form of PuzzleSpec for BFS and reachability analysis."""

    def __init__(self, spec: PuzzleSpec) -> None:
        spec.validate()
        self.spec = spec
        self.rooms = spec.rooms
        self.room_idx = {r.id: i for i, r in enumerate(spec.rooms)}
        self.room_name = [r.id for r in spec.rooms]
        self.ball_idx = {b: i for i, b in enumerate(ALL_BALLS)}
        self.ball_name = list(ALL_BALLS)

        # Collect all latch IDs (from drawbridge/switch_bridge/stonebox edges and switches)
        latch_set: list[str] = []
        for e in spec.edges:
            if e.latch_id and e.latch_id not in latch_set:
                latch_set.append(e.latch_id)
        for sw in spec.switches:
            if sw.latch_id not in latch_set:
                latch_set.append(sw.latch_id)
        self.latch_idx = {lid: i for i, lid in enumerate(latch_set)}
        self.latch_name = latch_set

        self.pit_idx = {p.id: i for i, p in enumerate(spec.pits)}
        self.pit_cap = tuple(p.capacity for p in spec.pits)

        self.multi_box_rooms = {self.room_idx[r] for r in spec.multi_box_rooms}
        self.goal_room = self.room_idx[spec.goal_room]
        self.goal_balls = {self.ball_idx[b] for b in spec.goal_balls}
        self.start_room = self.room_idx[spec.start_room]
        self.start_ball = self.ball_idx[spec.start_ball]

        # Build adjacency lists per room: (to_idx, edge, is_forward)
        self.adj: list[list[tuple[int, Edge, bool]]] = [[] for _ in self.rooms]
        for e in spec.edges:
            u, v = self.room_idx[e.u], self.room_idx[e.v]
            self.adj[u].append((v, e, True))
            if not e.directed and e.kind not in ("drop", "paper_lift"):
                self.adj[v].append((u, e, False))

        # Index box push rules by pusher room
        self.box_pushes_by_room: list[list[tuple[int, int, tuple[int, ...], bool, int | None, int | None, tuple[int, ...]]]] = [
            [] for _ in self.rooms
        ]
        for rule in spec.box_pushes:
            pr = self.room_idx[rule.pusher_room]
            fr = self.room_idx[rule.from_room]
            tr = self.room_idx[rule.to_room]
            pballs = tuple(self.ball_idx[b] for b in rule.push_balls)
            rl = self.latch_idx[rule.requires_latch] if rule.requires_latch else None
            rp = self.pit_idx[rule.requires_pit] if rule.requires_pit else None
            cr = tuple(self.room_idx[r] for r in rule.clear_rooms)
            self.box_pushes_by_room[pr].append((fr, tr, pballs, rule.player_follows, rl, rp, cr))

        # Index pit pushes by pusher room
        self.pit_pushes_by_room: list[list[tuple[int, int, tuple[int, ...]]]] = [[] for _ in self.rooms]
        for pi, pit in enumerate(spec.pits):
            pballs = tuple(self.ball_idx[b] for b in pit.push_balls)
            for pr_name, br_name in pit.entries:
                self.pit_pushes_by_room[self.room_idx[pr_name]].append(
                    (self.room_idx[br_name], pi, pballs)
                )

        # Index free ball pushes by pusher room
        self.fb_pushes_by_room: list[list[tuple[int, int, tuple[int, ...], bool, int | None, int | None, tuple[int, ...]]]] = [
            [] for _ in self.rooms
        ]
        for rule in spec.free_ball_pushes:
            pr = self.room_idx[rule.pusher_room]
            fr = self.room_idx[rule.from_room]
            tr = self.room_idx[rule.to_room]
            pballs = tuple(self.ball_idx[b] for b in rule.push_balls)
            rl = self.latch_idx[rule.requires_latch] if rule.requires_latch else None
            rp = self.pit_idx[rule.requires_pit] if rule.requires_pit else None
            cr = tuple(self.room_idx[r] for r in rule.clear_rooms)
            self.fb_pushes_by_room[pr].append((fr, tr, pballs, rule.player_follows, rl, rp, cr))

        # Index switches by room
        self.switches_by_room: list[list[tuple[SwitchSpec, int, tuple[int, ...], int | None, int | None, int | None]]] = [
            [] for _ in self.rooms
        ]
        for sw in spec.switches:
            r = self.room_idx[sw.room]
            li = self.latch_idx[sw.latch_id]
            pballs = tuple(self.ball_idx[b] for b in sw.player_balls)
            fbr = self.room_idx[sw.free_ball_room] if sw.free_ball_room else None
            rl = self.latch_idx[sw.requires_latch] if sw.requires_latch else None
            rp = self.pit_idx[sw.requires_pit] if sw.requires_pit else None
            self.switches_by_room[r].append((sw, li, pballs, fbr, rl, rp))

        self.free_ball_kinds = tuple(self.ball_idx[fb.kind] for fb in spec.free_balls)
        self.init_boxes = tuple(sorted(self.room_idx[r] for r in spec.box_starts))
        self.init_free_balls = tuple(self.room_idx[fb.start_room] for fb in spec.free_balls)
        self.init_pits = tuple(0 for _ in spec.pits)

    def initial_state(self) -> State:
        return (
            self.start_room,
            self.start_ball,
            self.init_boxes,
            self.init_free_balls,
            0,
            self.init_pits,
            0,
        )

    def is_goal(self, s: State) -> bool:
        return s[0] == self.goal_room and s[1] in self.goal_balls

    def neighbors(
        self,
        s: State,
        *,
        allow_death_carry: bool = False,
        max_deaths: int = 0,
    ) -> list[tuple[str, State]]:
        r, b, boxes, fbs, latches, pits, deaths = s
        out: list[tuple[str, State]] = []

        # 1. Transform ball at current room's P_Trafo_* pad
        trafo = self.rooms[r].trafo
        if trafo is not None:
            nb = self.ball_idx[trafo]
            if nb != b:
                out.append((f"TRAFO {self.ball_name[b]}->{trafo} @{self.room_name[r]}", (r, nb, boxes, fbs, latches, pits, deaths)))

        # 2. Traverse edges (and tip upright P_Modul_25 drawbridge as Wood/Stone from near side)
        for nxt, e, is_fwd in self.adj[r]:
            if e.blocked_by_box_at is not None:
                blk = self.room_idx[e.blocked_by_box_at]
                if blk in boxes:
                    continue
            kind = e.kind
            if kind == "open" or kind == "drop":
                out.append((f"MOVE {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
            elif kind == "paper_lift":
                if b == 2:  # Paper
                    out.append((f"FAN_LIFT {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
            elif kind == "paper_slabs":
                if b == 2:  # Paper
                    out.append((f"PAPER_SLABS {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
            elif kind == "plates":
                if b != 1:  # Wood or Paper (Stone falls through P_Modul_29)
                    out.append((f"PLATES {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
            elif kind == "drawbridge":
                li = self.latch_idx[e.latch_id]  # type: ignore[index]
                if latches & (1 << li):
                    out.append((f"CROSS_BRIDGE({e.latch_id}) {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
                elif is_fwd and b in (0, 1):  # Stock P_Modul_25 tips under Wood or Stone from near side (blocks Paper!)
                    nlat = latches | (1 << li)
                    out.append((f"TIP_DRAWBRIDGE({e.latch_id}) {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, nlat, pits, deaths)))
            elif kind in ("switch_bridge", "stonebox"):
                li = self.latch_idx[e.latch_id]  # type: ignore[index]
                if latches & (1 << li):
                    out.append((f"CROSS_{kind.upper()}({e.latch_id}) {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))
            elif kind == "box_pit":
                pi = self.pit_idx[e.pit_id]  # type: ignore[index]
                if pits[pi] >= self.pit_cap[pi]:
                    out.append((f"CROSS_PIT({e.pit_id}) {self.room_name[r]}->{self.room_name[nxt]}", (nxt, b, boxes, fbs, latches, pits, deaths)))

        # 3. Push P_Box into another room (Sokoban move)
        for fr, tr, pballs, follows, rl, rp, clear_rooms in self.box_pushes_by_room[r]:
            if b not in pballs:
                continue
            if rl is not None and not (latches & (1 << rl)):
                continue
            if rp is not None and pits[rp] < self.pit_cap[rp]:
                continue
            if fr not in boxes:
                continue
            if tr not in self.multi_box_rooms and tr in boxes:
                continue
            if tr in fbs:
                continue
            if any(cr in boxes for cr in clear_rooms):
                continue
            bl = list(boxes)
            bl.remove(fr)
            bl.append(tr)
            bl.sort()
            nr = fr if follows else r
            out.append(
                (
                    f"PUSH_BOX {self.room_name[fr]}->{self.room_name[tr]} (from {self.room_name[r]})",
                    (nr, b, tuple(bl), fbs, latches, pits, deaths),
                )
            )

        # 4. Push P_Box into a PitSpec (fills bridge slot; box consumed into pit)
        for br, pi, pballs in self.pit_pushes_by_room[r]:
            if b not in pballs:
                continue
            if pits[pi] >= self.pit_cap[pi]:
                continue
            if br not in boxes:
                continue
            bl = list(boxes)
            bl.remove(br)
            npits = list(pits)
            npits[pi] += 1
            pit_id = self.spec.pits[pi].id
            out.append(
                (
                    f"FILL_PIT({pit_id} {npits[pi]}/{self.pit_cap[pi]}) box@{self.room_name[br]}",
                    (br, b, tuple(bl), fbs, latches, tuple(npits), deaths),
                )
            )

        # 5. Push free ball (e.g. P_Ball_Stone) to another room
        for fr, tr, pballs, follows, rl, rp, clear_rooms in self.fb_pushes_by_room[r]:
            if b not in pballs:
                continue
            if rl is not None and not (latches & (1 << rl)):
                continue
            if rp is not None and pits[rp] < self.pit_cap[rp]:
                continue
            if tr in boxes or tr in fbs:
                continue
            if any(cr in boxes for cr in clear_rooms):
                continue
            for i, pos in enumerate(fbs):
                if pos == fr:
                    nfbs = list(fbs)
                    nfbs[i] = tr
                    nr = fr if follows else r
                    fb_name = self.spec.free_balls[i].id
                    out.append(
                        (
                            f"PUSH_BALL({fb_name}) {self.room_name[fr]}->{self.room_name[tr]}",
                            (nr, b, boxes, tuple(nfbs), latches, pits, deaths),
                        )
                    )

        # 6. Trigger SwitchSpec (P_Modul_37 counterweight or P_Modul_34 stonebox)
        for sw, li, pballs, fbr, rl, rp in self.switches_by_room[r]:
            if latches & (1 << li):
                continue
            if b not in pballs:
                continue
            if rl is not None and not (latches & (1 << rl)):
                continue
            if rp is not None and pits[rp] < self.pit_cap[rp]:
                continue
            if sw.needs_free_ball_kind is not None:
                need_k = self.ball_idx[sw.needs_free_ball_kind]
                target_r = fbr if fbr is not None else r
                match_idx = next(
                    (i for i, pos in enumerate(fbs) if pos == target_r and self.free_ball_kinds[i] == need_k),
                    None,
                )
                if match_idx is None:
                    continue
                nfbs = list(fbs)
                nfbs[match_idx] = -1  # Consumed onto switch pad
                nlat = latches | (1 << li)
                out.append(
                    (
                        f"TRIGGER_SWITCH({sw.id}->{sw.latch_id}) with {self.spec.free_balls[match_idx].id}",
                        (r, b, boxes, tuple(nfbs), nlat, pits, deaths),
                    )
                )
            else:
                nlat = latches | (1 << li)
                out.append(
                    (
                        f"TRIGGER_SWITCH({sw.id}->{sw.latch_id}) @{self.room_name[r]}",
                        (r, b, boxes, fbs, nlat, pits, deaths),
                    )
                )

        # 7. Stock Ballance Death-Carry (`Ball Off`): keep current ball material `b`,
        #    respawn at start_room, reset all sector boxes/free balls/latches/pits, spend 1 life!
        if allow_death_carry and deaths < max_deaths and self.rooms[r].can_fall:
            reset_state: State = (
                self.start_room,
                b,
                self.init_boxes,
                self.init_free_balls,
                0,
                self.init_pits,
                deaths + 1,
            )
            if reset_state[:6] != s[:6]:
                out.append((f"DEATH_CARRY(keep {self.ball_name[b]}, life -{deaths + 1})", reset_state))

        return out


def _is_key_action(action: str) -> bool:
    return not action.startswith("MOVE ")


def solve_puzzle(
    spec: PuzzleSpec,
    *,
    allow_death_carry: bool = False,
    max_deaths: int = 0,
    max_states: int = 500_000,
    explore_all: bool = False,
) -> SolveResult:
    """Exact BFS shortest-path solver for a Ballance PuzzleSpec."""
    comp = _CompiledPuzzle(spec)
    start = comp.initial_state()
    if comp.is_goal(start):
        return SolveResult(True, 0, [], 1, 0, False, start, 0, [])

    parent: dict[State, tuple[State | None, str | None]] = {start: (None, None)}
    dist: dict[State, int] = {start: 0}
    q: deque[State] = deque([start])

    goal_state: State | None = None
    dead_ends = 0
    exhausted = False

    while q:
        cur = q.popleft()
        if not explore_all and goal_state is not None:
            break
        nbrs = comp.neighbors(cur, allow_death_carry=allow_death_carry, max_deaths=max_deaths)
        if not nbrs:
            dead_ends += 1
        d_next = dist[cur] + 1
        for act, nxt in nbrs:
            if nxt not in parent:
                if len(parent) >= max_states:
                    exhausted = True
                    break
                parent[nxt] = (cur, act)
                dist[nxt] = d_next
                if goal_state is None and comp.is_goal(nxt):
                    goal_state = nxt
                    if not explore_all:
                        break
                q.append(nxt)
        if exhausted:
            break

    if goal_state is None:
        return SolveResult(False, None, [], len(parent), dead_ends, exhausted, None, None, [])

    # Reconstruct witness
    witness: list[str] = []
    cur_s: State | None = goal_state
    while cur_s is not None:
        prev_s, act = parent[cur_s]
        if act is not None:
            witness.append(act)
        cur_s = prev_s
    witness.reverse()
    key_witness = [a for a in witness if _is_key_action(a)]
    return SolveResult(
        solvable=True,
        min_steps=len(witness),
        witness=witness,
        states_explored=len(parent),
        dead_end_states=dead_ends,
        exhausted=exhausted,
        goal_state=goal_state,
        key_steps=len(key_witness),
        key_witness=key_witness,
    )


def _ablate_preopen_latch(spec: PuzzleSpec, latch_id: str) -> PuzzleSpec:
    new_edges = tuple(
        Edge(
            e.u,
            e.v,
            kind="open" if e.latch_id == latch_id else e.kind,
            directed=False if e.latch_id == latch_id else e.directed,
            latch_id=None if e.latch_id == latch_id else e.latch_id,
            pit_id=e.pit_id,
            blocked_by_box_at=e.blocked_by_box_at,
            box_passable=e.box_passable,
            free_ball_passable=e.free_ball_passable,
        )
        for e in spec.edges
    )
    new_box_pushes = tuple(
        BoxPushRule(
            r.pusher_room, r.from_room, r.to_room, r.push_balls, r.player_follows,
            None if r.requires_latch == latch_id else r.requires_latch,
            r.requires_pit, r.clear_rooms,
        )
        for r in spec.box_pushes
    )
    new_fb_pushes = tuple(
        BoxPushRule(
            r.pusher_room, r.from_room, r.to_room, r.push_balls, r.player_follows,
            None if r.requires_latch == latch_id else r.requires_latch,
            r.requires_pit, r.clear_rooms,
        )
        for r in spec.free_ball_pushes
    )
    new_switches = tuple(
        SwitchSpec(
            sw.id, sw.latch_id, sw.room, sw.player_balls, sw.needs_free_ball_kind,
            sw.free_ball_room, None if sw.requires_latch == latch_id else sw.requires_latch,
            sw.requires_pit, sw.note,
        )
        for sw in spec.switches
        if sw.latch_id != latch_id
    )
    return PuzzleSpec(
        name=f"{spec.name} [preopen:{latch_id}]",
        rooms=spec.rooms,
        edges=new_edges,
        start_room=spec.start_room,
        goal_room=spec.goal_room,
        start_ball=spec.start_ball,
        goal_balls=spec.goal_balls,
        box_starts=spec.box_starts,
        box_pushes=new_box_pushes,
        pits=spec.pits,
        free_balls=spec.free_balls,
        switches=new_switches,
        free_ball_pushes=new_fb_pushes,
        multi_box_rooms=spec.multi_box_rooms,
    )


def _ablate_remove_trafo(spec: PuzzleSpec, room_id: str) -> PuzzleSpec:
    new_rooms = tuple(
        Room(r.id, trafo=None if r.id == room_id else r.trafo, can_fall=r.can_fall, deck=r.deck)
        for r in spec.rooms
    )
    return PuzzleSpec(
        name=f"{spec.name} [no_trafo:{room_id}]",
        rooms=new_rooms,
        edges=spec.edges,
        start_room=spec.start_room,
        goal_room=spec.goal_room,
        start_ball=spec.start_ball,
        goal_balls=spec.goal_balls,
        box_starts=spec.box_starts,
        box_pushes=spec.box_pushes,
        pits=spec.pits,
        free_balls=spec.free_balls,
        switches=spec.switches,
        free_ball_pushes=spec.free_ball_pushes,
        multi_box_rooms=spec.multi_box_rooms,
    )


def _ablate_remove_box(spec: PuzzleSpec, box_index: int) -> PuzzleSpec:
    nb = tuple(b for i, b in enumerate(spec.box_starts) if i != box_index)
    return PuzzleSpec(
        name=f"{spec.name} [no_box:{box_index}]",
        rooms=spec.rooms,
        edges=spec.edges,
        start_room=spec.start_room,
        goal_room=spec.goal_room,
        start_ball=spec.start_ball,
        goal_balls=spec.goal_balls,
        box_starts=nb,
        box_pushes=spec.box_pushes,
        pits=spec.pits,
        free_balls=spec.free_balls,
        switches=spec.switches,
        free_ball_pushes=spec.free_ball_pushes,
        multi_box_rooms=spec.multi_box_rooms,
    )


def _ablate_remove_free_ball(spec: PuzzleSpec, fb_index: int) -> PuzzleSpec:
    nfb = tuple(fb for i, fb in enumerate(spec.free_balls) if i != fb_index)
    return PuzzleSpec(
        name=f"{spec.name} [no_fb:{fb_index}]",
        rooms=spec.rooms,
        edges=spec.edges,
        start_room=spec.start_room,
        goal_room=spec.goal_room,
        start_ball=spec.start_ball,
        goal_balls=spec.goal_balls,
        box_starts=spec.box_starts,
        box_pushes=spec.box_pushes,
        pits=spec.pits,
        free_balls=nfb,
        switches=spec.switches,
        free_ball_pushes=spec.free_ball_pushes,
        multi_box_rooms=spec.multi_box_rooms,
    )


def audit_puzzle(spec: PuzzleSpec, *, max_states: int = 300_000) -> AuditReport:
    """Comprehensive mathematical audit: shortest solution, death-carry exploits, necessity, deadlocks."""
    clean = solve_puzzle(spec, allow_death_carry=False, max_states=max_states)
    dc1 = solve_puzzle(spec, allow_death_carry=True, max_deaths=1, max_states=max_states)

    death_exploit = False
    if clean.solvable and dc1.solvable and dc1.min_steps is not None and clean.min_steps is not None:
        if dc1.min_steps < clean.min_steps:
            death_exploit = True

    warnings: list[str] = []
    if not clean.solvable:
        warnings.append("Puzzle is UNSOLVABLE without death-carry!")
    if death_exploit:
        warnings.append(
            f"DEATH_CARRY_EXPLOIT: clean={clean.min_steps} steps vs death-carry(1)={dc1.min_steps} steps!"
        )

    # Full state-graph reachability & reverse reachability (deadlock & delayed-deadlock analysis)
    comp = _CompiledPuzzle(spec)
    start = comp.initial_state()
    fwd: dict[State, list[tuple[str, State]]] = {}
    rev: dict[State, list[State]] = {}
    dist: dict[State, int] = {start: 0}
    q: deque[State] = deque([start])
    goals: list[State] = []

    while q and len(fwd) < max_states:
        cur = q.popleft()
        if comp.is_goal(cur):
            goals.append(cur)
        nbrs = comp.neighbors(cur, allow_death_carry=False)
        fwd[cur] = nbrs
        for _, nxt in nbrs:
            rev.setdefault(nxt, []).append(cur)
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                q.append(nxt)

    # Backward BFS from all goal states to find all "live" (still-solvable) states
    live: set[State] = set(goals)
    rq: deque[State] = deque(goals)
    while rq:
        cur = rq.popleft()
        for prev in rev.get(cur, ()):
            if prev not in live:
                live.add(prev)
                rq.append(prev)

    total_states = max(len(fwd), 1)
    dead_states = [s for s in fwd if s not in live]
    dead_ratio = len(dead_states) / total_states

    # Compute max "delayed deadlock depth": how many key actions a player can still perform
    # after crossing from a live state into a dead state.
    max_delayed = 0
    if dead_states:
        entry_dead: list[State] = []
        for s in live:
            for _, nxt in fwd.get(s, ()):
                if nxt not in live and nxt in fwd:
                    entry_dead.append(nxt)
        # BFS inside dead subgraph counting key-action transitions from deadlock entry
        ddist: dict[State, int] = {s: 0 for s in entry_dead}
        dq: deque[State] = deque(entry_dead)
        while dq:
            cur = dq.popleft()
            d = ddist[cur]
            if d > max_delayed:
                max_delayed = d
            for act, nxt in fwd.get(cur, ()):
                if nxt not in live and nxt in fwd:
                    nd = d + (1 if _is_key_action(act) else 0)
                    if nxt not in ddist or nd < ddist[nxt]:
                        ddist[nxt] = nd
                        dq.append(nxt)

    # Mandatory milestones: find all states on ANY shortest path, intersect key actions
    mandatory: list[str] = []
    if clean.solvable and clean.min_steps is not None and goals:
        min_d = min(dist[g] for g in goals if g in dist)
        opt_goals = [g for g in goals if dist.get(g) == min_d]
        on_opt: set[State] = set(opt_goals)
        oq: deque[State] = deque(opt_goals)
        while oq:
            cur = oq.popleft()
            for prev in rev.get(cur, ()):
                if dist.get(prev) == dist[cur] - 1 and prev not in on_opt:
                    on_opt.add(prev)
                    oq.append(prev)
        # Check which latches & pits are guaranteed achieved in ALL optimal goal states
        for i, lid in enumerate(comp.latch_name):
            if all(g[4] & (1 << i) for g in opt_goals):
                mandatory.append(f"latch:{lid}")
        for i, pit in enumerate(spec.pits):
            if all(g[5][i] >= pit.capacity for g in opt_goals):
                mandatory.append(f"pit:{pit.id}")
        # Check mandatory ball transforms visited on every optimal path (by checking if removing trafo breaks optimal)
        # (also computed in ablations below)

    # Necessity / ablation checks
    ablations: dict[str, int | None] = {}
    redundant: list[str] = []
    for lid in comp.latch_name:
        r_ab = solve_puzzle(_ablate_preopen_latch(spec, lid), allow_death_carry=False, max_states=max_states)
        ablations[f"preopen_latch:{lid}"] = r_ab.min_steps
        if clean.solvable and r_ab.min_steps == clean.min_steps:
            redundant.append(f"latch:{lid} (pre-opening did not shorten solution)")
    for rm in spec.rooms:
        if rm.trafo is not None:
            r_ab = solve_puzzle(_ablate_remove_trafo(spec, rm.id), allow_death_carry=False, max_states=max_states)
            ablations[f"remove_trafo:{rm.id}({rm.trafo})"] = r_ab.min_steps
            if clean.solvable and r_ab.solvable and r_ab.min_steps == clean.min_steps:
                redundant.append(f"trafo:{rm.id}({rm.trafo}) (removing did not affect optimal solution)")
    # Deduplicate boxes by start room for ablation
    seen_box_rooms: set[str] = set()
    for idx, br in enumerate(spec.box_starts):
        if br in seen_box_rooms:
            continue
        seen_box_rooms.add(br)
        r_ab = solve_puzzle(_ablate_remove_box(spec, idx), allow_death_carry=False, max_states=max_states)
        ablations[f"remove_box@{br}"] = r_ab.min_steps
        if clean.solvable and r_ab.solvable and r_ab.min_steps is not None and clean.min_steps is not None:
            if r_ab.min_steps <= clean.min_steps:
                redundant.append(f"box@{br} (removing box keeps solution <= {clean.min_steps} steps)")
    for idx, fb in enumerate(spec.free_balls):
        r_ab = solve_puzzle(_ablate_remove_free_ball(spec, idx), allow_death_carry=False, max_states=max_states)
        ablations[f"remove_free_ball:{fb.id}@{fb.start_room}"] = r_ab.min_steps
        if clean.solvable and r_ab.solvable and r_ab.min_steps is not None and clean.min_steps is not None:
            if r_ab.min_steps <= clean.min_steps:
                redundant.append(f"free_ball:{fb.id} (removing keeps solution <= {clean.min_steps} steps)")

    if redundant:
        warnings.append(f"Redundant puzzle element(s) detected: {', '.join(redundant)}")

    return AuditReport(
        puzzle_name=spec.name,
        clean=clean,
        death_carry_1=dc1,
        death_carry_exploit=death_exploit,
        ablations=ablations,
        redundant_elements=redundant,
        unreachable_from_goal_ratio=dead_ratio,
        max_delayed_deadlock_depth=max_delayed,
        mandatory_milestones=mandatory,
        warnings=warnings,
    )
