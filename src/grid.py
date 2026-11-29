"""Garage grid model: cells, walls, spaces and live occupancy.

Week 1 deliverable - currently a skeleton.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Tuple

Position = Tuple[int, int]  # (row, col)


class CellType(Enum):
    WALL = "#"
    LANE = "."          # normal driving lane, cost 1
    NARROW = "n"        # narrow aisle / ramp, higher cost
    SPACE = "P"         # parking space
    ENTRANCE = "E"


@dataclass
class Cell:
    pos: Position
    kind: CellType
    occupied: bool = False

    @property
    def step_cost(self) -> float:
        # TODO (week 1): return 1 for LANE, a higher value for NARROW.
        return 1.0


class Grid:
    """The garage as a 2D grid with live occupancy."""

    def __init__(self, rows: int, cols: int) -> None:
        self.rows = rows
        self.cols = cols
        self.cells: Dict[Position, Cell] = {}
        # TODO (week 1): build the default layout or load a scenario file.

    @classmethod
    def from_file(cls, path: str) -> "Grid":
        # TODO (week 1): parse a scenario layout from scenarios/.
        raise NotImplementedError("Scenario loading is planned for week 1.")

    def neighbors(self, pos: Position) -> List[Position]:
        # TODO (week 1): return drivable adjacent cells (Up/Down/Left/Right).
        raise NotImplementedError

    def free_spaces(self) -> List[Position]:
        return [p for p, c in self.cells.items()
                if c.kind is CellType.SPACE and not c.occupied]

    def occupy(self, pos: Position) -> None:
        self.cells[pos].occupied = True

    def release(self, pos: Position) -> None:
        self.cells[pos].occupied = False
