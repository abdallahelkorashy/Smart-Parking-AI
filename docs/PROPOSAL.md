# Smart Parking: proposal and design

CS313 Artificial Intelligence, project discussion, 14–17 December 2026.
This document describes the project as it exists in this repository today: `parking/`, `server.py` and `web/index.html`. It replaces the earlier proposal, which described a skeleton that no longer exists.

## 1. The problem

A two-floor car park is a place where a simple question is hard to answer: where should this car park? The person who suffers is the driver arriving when the garage is nearly full. Today the driver has no map of what is free, so they drive every lane on both floors, and the spot they were heading for is taken while they are on their way. The second person who suffers is the driver behind them: parking is first come, first served, so the first car takes the nearest spot without thinking about anyone else, and a later car that needs an accessible or a charging spot can end up on the far floor, or with nothing suitable at all.

That is the real-world problem this project takes: not "find a path in a grid", but "decide, for one car and then for many, which spot to aim at and how to get there, with a map that changes while you drive".

## 2. The proposed system

An interactive simulator of one garage, plus the AI that drives it.

- **The garage.** Two floors of 18 × 9 cells: four entrances `X` and four exits `O` on the corners of each floor, a ramp `R` that comes out on the other floor at the opposite end of its row, two lifts `L` for the people (cars may not drive into them), regular spots `P`, accessible spots `H`, charging spots `E`, congested lanes `M` that cost more, and closed cells `#`. The map can be edited by clicking it, while the simulation runs.
- **The car.** It arrives at the entrance, plans to a suitable free spot, drives the path, and re-plans when its spot is taken or a lane is closed. It is animated on an HTML canvas, with the states the algorithm examined painted behind it.
- **The comparison layer.** The same garage is used to run the course's techniques side by side: six search algorithms on one problem, the five agent types of the course on 500 random worlds, the decision-point abstraction against the full grid, two drivers competing with minimax and alpha-beta, and a genetic algorithm assigning twelve cars to twelve spots at once.
- **The delivery.** A Python standard-library HTTP server and one HTML page, so the whole project runs with `python server.py` (or a double-click on `run.bat`) and nothing to install.

## 3. Where the AI is

| Technique | File | What it decides |
|-----------|------|-----------------|
| Uninformed search: BFS, DFS, DLS, IDS, UCS | `parking/search.py` | The path to a spot, with no estimate of the distance left |
| Informed search: Greedy and A* with our heuristic | `parking/search.py`, `parking/garage.py` (`h`) | The path to a spot, guided by an estimate |
| Decision-point abstraction | `parking/abstraction.py` | The same problem with corridors collapsed into single actions |
| Utility-based agent | `parking/agents.py` | Which spot to aim at, by `-(drive + 2 × walk)` |
| Learning agent | `parking/agents.py` | A risk term from spots that were taken before it arrived |
| Minimax with alpha-beta and an evaluation function | `parking/adversarial.py` | Which move to make when another car wants the same spot |
| Genetic algorithm | `parking/genetic.py` | Which of twelve cars gets which of twelve spots |
| Multi-agent simulation | `parking/traffic.py` | When to re-plan as other cars arrive, park and leave |

## 4. Problem formulation

| Part | In this garage |
|------|----------------|
| State | `(floor, row, column)` |
| Initial state | Any of the four entrance cells |
| Actions | Up, Down, Left, Right; RampUp and RampDown on a ramp cell |
| Transition model | The neighbouring cell, or, on a ramp, the opposite end of the ramp row on the other floor |
| Goal test | A free spot that suits the driver: `P` for regular, `H` or `P` for accessible, `E` or `P` for electric |
| Action cost | 1 for a lane, 3 for a congested lane, 5 for a ramp |
| Heuristic | The cheaper of Manhattan to the nearest suitable spot on this floor and the route through the ramp (5 for the ramp, then Manhattan from where it comes out) |

The heuristic ignores walls and congestion. That makes it a relaxed problem, so it never overestimates the real cost, so A* stays optimal. Cars may not drive through a spot, only into the goal spot.

## 5. How it is evaluated

- **The performance measure** is the drive cost plus twice the walking distance from the spot to the lift, and 200 if the car never parks. It is the same measure for every agent, so the comparison is fair.
- **The agent comparison:** five agents, each on the same 500 random worlds with the garage 85% full. Result: goal-based 96% parked at an average score of 31.1, utility-based 92% at 37.2, learning 93% at 35.6, model-based 66% at 84.5, simple reflex 27% at 151.7.
- **The search comparison:** six algorithms on one garage, all racing to the farthest free spot. UCS takes out 154 states and A* 23 for the same optimal cost of 12; Greedy takes out 13 but has no optimality guarantee; IDS pays 828 for the same answer; the decision-point abstraction needs 53 states and 4 steps instead of 10. The same comparison is repeated on 100 random garages, so the table is statistics and not one run.
- **The genetic algorithm** is compared with first come, first served on a full garage, twelve cars and exactly twelve free spots: 350 against 514, best of eight seeds.
- **Correctness** is checked by 14 tests: every algorithm parks legally for every driver type, A* matches the UCS optimum on every spot, the abstraction matches it too, a full garage returns no solution, the genetic algorithm never uses a spot twice, and the numbers printed in the course slides are reproduced exactly.
- **Reproducibility:** `python make_results.py` regenerates every number above from the same functions the app calls, and writes them to `results/results.md` with a chart. If the code and the README ever disagree, the script and the tests say so.

## 6. The four-week plan

| Week | Work | What it produced |
|------|------|------------------|
| 1 | The garage model and the problem formulation: layout, neighbours, ramps, costs, the five parts of a problem | `parking/problem.py`, `parking/garage.py` |
| 2 | The six search algorithms, the heuristic, the decision-point abstraction, and the slide traces that check them against the course | `parking/search.py`, `parking/abstraction.py`, `parking/lab.py` |
| 3 | The five agent types and the performance measure, the minimax duel, the genetic algorithm, the multi-agent traffic | `parking/agents.py`, `parking/adversarial.py`, `parking/genetic.py`, `parking/traffic.py` |
| 4 | The server and the canvas front end, the tests, the results, the slides and the demo | `server.py`, `web/index.html`, `tests/`, `results/`, `docs/` |

## 7. Team and roles

| # | Member | Role |
|---|--------|------|
| 1 | Abdallah Mohammed Elsayed Elkorashy | Team lead: integration, repo, final report |
| 2 | Eslam Gamal Elbana | Problem formulation and garage model (grid, states, PEAS) |
| 3 | Omar Abdelaziem Mohammed Soliman | Uninformed search (BFS, UCS) |
| 4 | Omar Elbakry Yehia Elbakry | Informed search (Greedy, A*) and the heuristic |
| 5 | Muhammed Saleh Fetouh Elsayad | Simulation and visualization (animation, live metrics panel) |
| 6 | Ziad Amir Mohammed Reda | Live re-routing and multi-car coordination |
| 7 | Mazen Nabil Mohammed Elrasi | Metrics, comparison plots and the GA layer |

## 8. Out of scope

Everything here is simulated. There is no camera, sensor or hardware, and the agent is given the true occupancy of the garage. The costs (congestion 3, ramp 5, walking weight 2, failure score 200) are our own choices, not measurements from a real garage. The garage has one fixed shape: two floors, four entrances, four exits and two lifts. Those limits are listed in the README, with what we would do next about each one.
