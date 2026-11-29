"""Simulation entry point: animated garage, moving cars, live re-routing.

Weeks 2-3 deliverable - currently a placeholder.
"""

from __future__ import annotations

import argparse

ALGORITHMS = ("bfs", "ucs", "greedy", "astar")


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Parking AI simulation")
    parser.add_argument("--scenario", help="garage layout file under scenarios/")
    parser.add_argument("--algorithm", choices=ALGORITHMS, default="astar")
    args = parser.parse_args()

    # TODO (weeks 2-3):
    # 1. load the garage grid from args.scenario
    # 2. spawn cars at the entrance over time
    # 3. route each car with the selected algorithm
    # 4. re-route live when occupancy changes
    # 5. animate the grid and log metrics for the comparison table
    print("Smart Parking AI skeleton - the simulation loop is planned for weeks 2-3.")


if __name__ == "__main__":
    main()
