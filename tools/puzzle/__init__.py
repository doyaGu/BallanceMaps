"""Ballance pure-vanilla logic puzzle solver, geometry kit, and IVP verification toolkit."""

from .kit import GridBoard
from .solver import (
    AuditReport,
    BallKind,
    BoxPushRule,
    Edge,
    FreeBallSpec,
    PitSpec,
    PuzzleSpec,
    Room,
    SolveResult,
    SwitchSpec,
    audit_puzzle,
    solve_puzzle,
)

__all__ = [
    "AuditReport",
    "BallKind",
    "BoxPushRule",
    "Edge",
    "FreeBallSpec",
    "GridBoard",
    "PitSpec",
    "PuzzleSpec",
    "Room",
    "SolveResult",
    "SwitchSpec",
    "audit_puzzle",
    "solve_puzzle",
]
