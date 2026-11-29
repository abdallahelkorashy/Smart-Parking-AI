"""Shared Problem definition: the interface every search algorithm uses.

Week 1 deliverable - currently a skeleton.
"""

from __future__ import annotations

from typing import List, Tuple

from .grid import Grid, Position

State = Position  # the car's current cell


class ParkingProblem:
    """Route one car from the entrance to its assigned free space."""

    def __init__(self, grid: Grid, start: State, goal: State) -> None:
        self.grid = grid
        self.initial_state = start
        self.goal = goal

    def actions(self, state: State) -> List[str]:
        # TODO (week 1): return the legal moves among Up/Down/Left/Right.
        raise NotImplementedError

    def result(self, state: State, action: str) -> State:
        # TODO (week 1): apply a move and return the next cell.
        raise NotImplementedError

    def goal_test(self, state: State) -> bool:
        return state == self.goal

    def step_cost(self, state: State, action: str, next_state: State) -> float:
        # TODO (week 1): 1 for a normal lane cell, more for narrow/ramp cells.
        return 1.0

    def heuristic(self, state: State) -> float:
        """Manhattan distance to the goal - used by Greedy and A*."""
        return abs(state[0] - self.goal[0]) + abs(state[1] - self.goal[1])
