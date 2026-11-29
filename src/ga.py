"""Optional genetic-algorithm layer for spot assignment. Week 4 deliverable.

Chromosome: a mapping from active cars to free spaces.
Fitness: penalizes walking distance, driving distance and congestion.
"""

from typing import Dict, List

from .grid import Position


def assign_spaces(cars: List[Position], free: List[Position]) -> Dict[Position, Position]:
    # TODO (week 4): initialize a population, then selection, crossover and
    # mutation for a fixed number of generations; return the best assignment.
    raise NotImplementedError("The GA layer is optional and planned for week 4.")
