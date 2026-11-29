# Smart Parking AI

**CS313 - Artificial Intelligence - Course Project** (simulation-based, 4 weeks)

A simulated smart-garage guidance system: instead of drivers circling the lanes
looking for a free space, the system assigns a space to every entering car and
guides it there by the shortest route, re-routing live as the garage changes.

## Team (7 members)

| # | Member | Role |
|---|--------|------|
| 1 | Abdallah Mohammed Elsayed Elkorashy | Team lead: integration, repo, final report |
| 2 | Muhammed Saleh Fetouh Elsayad | Problem formulation and garage model (grid, states, PEAS) |
| 3 | Omar Elbakry Yehia Elbakry | Uninformed search (BFS, UCS) |
| 4 | Omar Abdelaziem Mohammed Soliman | Informed search (Greedy, A*) and the heuristic |
| 5 | Mazen Nabil Mohammed Elrasi | Simulation and visualization (animation, live metrics panel) |
| 6 | Eslam Gamal Elbana | Live re-routing and multi-car coordination |
| 7 | Ziad Amir Mohammed Reda | Metrics, comparison plots and the GA layer |

## 1. Problem and today's natural logic

Drivers entering a multi-aisle parking garage circle the lanes looking for a
free space. The natural logic is pure trial and error: drive forward, look left
and right, turn when an aisle looks promising, backtrack when it is full. This
wastes time and fuel, adds congestion inside the garage, and produces queues at
the entrance. A driver has no information about space availability beyond what
he can see, and no plan beyond the next turn.

## 2. Proposed solution

The garage is modeled as a **grid** (driving lanes, walls, ramps, free and
occupied spaces). Several cars are active **at the same time**. For every car
entering, the system:

1. assigns a target space (nearest, or chosen by a smarter allocation layer),
2. computes the route from the entrance to that space with a search algorithm,
3. **re-routes live** when the lot changes while a car is moving - another car
   takes the target space, an aisle becomes blocked, or a better space opens.

The output is a visual grid simulation: cars move, arrows show assigned routes,
and a side panel reports metrics live.

## 3. Where the AI is

- **Search as the core.** Route finding is an explicit uninformed vs. informed
  search problem: **BFS**, **UCS**, **Greedy best-first**, and **A\*** with a
  Manhattan-distance heuristic over the garage grid.
- **Measured comparison, not a demo.** The four algorithms run on the same
  scenarios and are compared on **cells explored**, **path cost** and
  **re-planning time** when re-routing happens. Results go into a comparison
  table and plots.
- **Optional genetic-algorithm layer.** Space assignment (or a static layout)
  is optimized by a **genetic algorithm**: chromosomes map cars to spaces;
  fitness penalizes walking distance, driving distance and congestion;
  selection, crossover and mutation improve the assignment over generations.

## 4. Problem formulation

- **Initial state:** car at the entrance cell (row, col), with the current
  occupancy map.
- **Actions:** move Up / Down / Left / Right into a drivable cell.
- **Transition model:** move to the adjacent cell; walls, parked cars and other
  moving cars are blocked.
- **Goal test:** the current cell is a free parking space assigned to this car.
- **Path cost:** 1 per normal cell; higher cost for narrow aisles or ramps, so
  cheaper routes are preferred.

## 5. PEAS and environment type

| | |
|---|---|
| **Performance** | Minimized time and distance to a free space; fewer conflicts and re-routes |
| **Environment** | The garage: spaces, lanes, walls, other cars |
| **Actuators** | On-screen guidance (arrows / highlighted route) per car |
| **Sensors** | Simulated occupancy sensors (per-cell free/occupied), the role cameras play in a real garage |

The environment is **partially observable** (availability is known only where
sensors report), **multi-agent** (several cars), **dynamic** (it changes while
a car plans and moves), **discrete** and **sequential**.

## 6. What is new (not a re-run of last year's 8-puzzle)

- **A real problem with a stated benefit** - less circling, less fuel, less
  congestion - not an abstract puzzle.
- **A system, not a static benchmark:** multiple concurrent cars and a **live
  re-routing loop** on a garage that changes during execution.
- **Metrics-first:** the same scenarios across algorithms, with a comparison
  table and plots, so conclusions are measured, not asserted.
- **An optional GA layer** that goes beyond the search sections and uses the
  Genetic Algorithms material.

## 7. Four-week plan

| Week | Goal | Output | Lead members |
|------|------|--------|--------------|
| 1 | Garage model + problem formulation | Grid representation, scenario generator, shared `Problem` class, proposal | #2, #1 |
| 2 | Search algorithms + visual simulation | BFS/UCS/Greedy/A* working; animated grid with moving cars and route arrows | #3, #4, #5 |
| 3 | Dynamic re-routing + metrics | Live re-planning on lot changes; metrics logging; comparison table and plots | #6, #7 |
| 4 | GA layer (optional) + packaging | Genetic assignment experiment; report; presentation rehearsal and slides | #7, #1, all |

## 8. Repository structure

```
Smart-Parking-AI/
|- src/
|  |- grid.py            # garage grid, cells, occupancy
|  |- problem.py         # state, actions, goal test, path cost
|  |- search/
|  |  |- bfs.py  ucs.py  greedy.py  astar.py
|  |- ga.py              # optional genetic spot assignment
|  `- simulate.py        # animation, live re-routing loop
|- docs/
|  `- Smart_Parking_AI_Proposal.pdf
|- scenarios/            # garage layouts + car streams (to be added)
`- README.md
```

## 9. How to run

Requires Python 3.9+ and matplotlib (`pip install matplotlib`) - everything
else is the standard library.

```bash
# one simulation run with live-rendered frames (one PNG per tick in results/frames/)
python -m src.simulate --scenario scenarios/garage_01.txt --algorithm astar --render

# comparison: all four algorithms on the same scenario -> results/comparison.csv + .png
python -m src.simulate --scenario scenarios/garage_01.txt --compare
```

`--algorithm` is one of `bfs`, `ucs`, `greedy`, `astar`. A scenario file is an
ASCII garage map (`#` wall, `.` lane, `n` narrow aisle, `P` space, `E`
entrance) followed by `spawn <tick>` lines for arriving cars and
`event <tick> take|block <row> <col>` lines that take a space or block an
aisle mid-run to force live re-routing.

## 10. Results (actual run on `scenarios/garage_01.txt`)

Four cars arrive one every 3 ticks; at tick 5 an outside car takes space
(4,2), at tick 8 the aisle cell (3,5) is blocked, so affected cars re-route
live. All four algorithms parked all 4 cars and handled all re-routes:

| Algorithm | Cells explored | Total driven cost | Plan time | Re-planning time | Re-routes |
|-----------|---------------:|------------------:|----------:|-----------------:|----------:|
| BFS     | 112 | 27 | 0.30 ms | 0.30 ms | 3 |
| UCS     | 115 | 27 | 0.33 ms | 0.41 ms | 3 |
| Greedy  |  63 | 27 | 0.20 ms | 0.14 ms | 3 |
| A*      |  69 | 27 | 0.21 ms | 0.21 ms | 3 |

What the numbers show:

- On this garage every algorithm finds equally good routes (driven cost 27),
  so the difference is **search effort**: the informed algorithms explore
  ~40% fewer cells (63 and 69 vs 112 and 115).
- **A*** matches Greedy's effort while keeping its optimality guarantee -
  the expected theory result, now measured.
- Re-planning after an incident is sub-millisecond for every algorithm, so
  **live re-routing is cheap enough** to run every tick in a real garage.
- Frames from the A* run (entrance routing, the tick-8 blocked aisle and
  re-routing, final state) are in `results/frames/`, and the plotted
  comparison is `results/comparison.png`.

> The genetic-algorithm layer (`src/ga.py`) remains an optional week-4
> extension; everything else is implemented and runnable.
