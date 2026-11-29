"""One module per search algorithm, all sharing the ParkingProblem interface.

Each search function takes a ParkingProblem and returns a SearchResult:
the path found, its cost, and the number of cells explored (for the
comparison table).
"""

from dataclasses import dataclass, field
from typing import List, Optional

from ..problem import State


@dataclass
class SearchResult:
    path: Optional[List[State]]
    path_cost: float
    cells_explored: int
    notes: str = field(default="")
