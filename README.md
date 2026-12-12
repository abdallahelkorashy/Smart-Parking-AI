# Smart Parking

An interactive two-floor smart garage that finds the best parking spot for every car. It was built for CS313 Artificial Intelligence and applies the course sections (intelligent agents, problem formulation, uninformed and informed search, adversarial search and genetic algorithms) to a single, visual example.

Pure Python 3 standard library on the back end and a plain HTML canvas on the front end. There is nothing to install.

![Smart Parking: the two-floor garage, the tab bar and the search comparison table](https://github.com/user-attachments/assets/ae419742-6921-41bb-b7fb-9e60071bc5ae)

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

## Quick start

Requires Python 3.9 or newer (tested on 3.13).

```bash
python server.py            # then open http://localhost:8000
python server.py 8001       # use another port if 8000 is busy
python -m unittest -v       # run the test suite
```

On Windows, double-click `run.bat`: it starts the server and opens the browser. It needs nothing installed except Python. Keep the terminal window open while you use the app, and press Ctrl+F5 in the browser after updating.

## What it does

A car enters at `X`, has to park, and then people walk to the lift `L`. The garage has regular (`P`), accessible (`H`) and electric-charging (`E`) spots, congested lanes (cost 3), closed areas, and a ramp (cost 5) between the floors.

| Tab | What you see | Course section |
|-----|--------------|----------------|
| Search | BFS, DFS, IDS, UCS, Greedy and A* run on the garage. Blue squares are the states each algorithm explored, then the car drives the path it found. Includes the decision-point abstraction. | S3, S4, S5 |
| Best spot | A utility-based agent ranks every free spot by -(drive + 2 × walk) and drives to the best one. Change the garage while it drives and it re-plans from its current position. | S1, S2 |
| Agents | The five agent types of the course compared on the same 500 simulated worlds. | S2 |
| Duel | Two drivers compete for the same spots using minimax, alpha-beta pruning and an evaluation function. | S6 |
| Genetic | A genetic algorithm assigns 12 arriving cars to the 12 free spots of a full garage at once and is compared with first-come-first-served. | S7 |
| Race | BFS, UCS and A* race side by side to the farthest free spot. | S4, S5 |
| Live traffic | Many cars arrive, park and leave. Each is an agent that re-plans when someone takes its spot. | S2 |
| Slides lab | Step-by-step traces that reproduce the exact numbers printed in the slides. | S5, S6, S7 |
| Auto demo | Runs seven of the eight tabs by itself in about 90 seconds. It skips Slides lab. | none |

You can click the garage to edit it: toggle parked cars, add congestion, or close a lane. Choose the driver type (regular, accessible, electric) from the toolbar.

## How the course maps to the code

| File | Section | Content |
|------|---------|---------|
| `parking/problem.py` | S3, S4, S5 | The Problem base class (the five parts) and the road map used in the slides |
| `parking/garage.py` | S3, S5 | The garage and ParkingProblem: state, actions, transition model, goal test, cost, and the Manhattan heuristic |
| `parking/abstraction.py` | S3 | Decision-point formulation: a corridor becomes one action |
| `parking/search.py` | S4, S5 | BFS, DFS, DLS, IDS, UCS, Greedy best-first and A* |
| `parking/agents.py` | S1, S2 | PEAS description, the five agents, and the performance measure |
| `parking/adversarial.py` | S6 | Minimax, alpha-beta pruning, EVAL and the parking duel |
| `parking/genetic.py` | S7 | Roulette selection, crossover, mutation, elitism and the assignment problem |
| `parking/traffic.py` | S2 | Multi-agent, dynamic simulation |
| `parking/lab.py` | S5, S6, S7 | Slide traces and the heuristic experiment |
| `server.py`, `web/index.html` | S1 | HTTP API and the browser front end |
| `tests/test_parking.py` | all | Regression tests with numbers taken from the slides |

## Problem formulation

| Part | In the garage |
|------|---------------|
| State | (floor, row, col) |
| Actions | Up, Down, Left, Right, RampUp, RampDown |
| Transition model | The neighbouring cell, or the same cell on the other floor for a ramp |
| Goal test | A free spot that suits the driver type |
| Action cost | 1 per lane cell, 3 for congestion, 5 for a ramp |

Cars never drive through a parking spot, only into the goal spot. The heuristic is the Manhattan distance plus 5 per floor change to the nearest goal. It ignores walls and congestion (a relaxed problem), so it never overestimates and A* stays optimal.

## Results

Every number below comes from `python make_results.py`, which calls the same functions the server calls and writes `results/results.md`, `results/results.svg` and `results/agents.json`. What you read here is what the app shows.

### Search comparison

Six algorithms on one garage: the default two floors, 85% of the spots taken, all racing to the farthest free spot (the Race tab). Cost is the drive cost of the path found, "taken out" is how many states the algorithm examined before it stopped.

| Algorithm | Cost | Steps | Taken out | Max frontier |
|-----------|------|-------|-----------|--------------|
| BFS | 30 | 26 | 105 | 6 |
| DFS | 70 | 66 | 81 | 21 |
| IDS | 30 | 26 | 2202 | 27 |
| UCS | 30 | 26 | 104 | 7 |
| Greedy | 30 | 26 | 60 | 8 |
| A* | 30 | 26 | 69 | 7 |
| UCS on decision points (abstraction) | 30 | 8 | 21 | - |

Everything except DFS finds the optimal cost of 30. A* gets there after taking out 69 states where UCS needs 104. Greedy took out the fewest (60) and happened to be optimal on this garage, but it has no optimality guarantee: in the Slides lab, on the course road map, it returns 10 km where the optimum is 5 km. IDS pays 2202 states for the same 30, and the decision-point abstraction needs 21.

### Agents

Performance measure: drive cost + 2 × walking distance to the lift, and 200 if the car never parks. Each agent is run on the same 500 random worlds with the garage 85% full (the Learning agent first trains on 500 separate worlds):

| Agent | Parked | Average score (lower is better) |
|-------|--------|---------------------------------|
| Simple reflex | 27% | 151.7 |
| Model-based | 66% | 84.5 |
| Goal-based (A*) | 96% | 31.1 |
| Utility-based | 92% | 37.2 |
| Learning | 93% | 35.6 |

Goal-based beats utility-based here because, in a crowded garage, the utility agent often aims at a distant spot that is taken before it arrives. The learning agent reduces this slightly. In a less crowded garage (70% full) utility-based is better.

### Genetic algorithm

The genetic algorithm is compared with first-come-first-served on a full garage: 12 cars and exactly 12 free spots, mixing regular, accessible and electric. That is where the assignment matters, because the greedy baseline hands out spots in arrival order and an early car can take the spot a later car needed, leaving some cars without a suitable one. The demo run costs 943 against 449 for the genetic algorithm, best of 8 seeds. When the garage has plenty of free spots the two are equal, because the problem is easy and the baseline is already good. A genetic algorithm gives no guarantee of the optimum.

## Limits and lessons learned

**What works.** All six algorithms return a legal path to a suitable spot for every driver type, and A* matches the UCS optimum on every spot of the garage; so does the decision-point abstraction. On the same garage A* takes out fewer states than UCS (69 against 104 above, and fewer in every garage we tried). In the agent comparison, goal-based parks in 96% of the 500 worlds and utility-based in 92%, against 27% for simple reflex. The genetic algorithm assigns a full garage for 449 against 943 for first-come-first-served. Alpha-beta looks at a fraction of the leaves plain minimax does (186 against 1551 in one demo run). The app recomputes the numbers printed in the course slides, and the tests check them.

**What does not work yet.** Everything is simulated, and the agent is handed perfect occupancy: there is no camera or sensor, so a real garage could not feed this today. The utility agent is worse than the goal-based one in a crowded garage (37.2 against 31.1) because it drives at a cheap distant spot that gets taken on the way; the learning agent only narrows that to 35.6, since its risk is a count of how often a spot was stolen, not a prediction of when it will fill. The genetic algorithm has no optimality guarantee, needs the best of 8 seeds to look good, and ties the baseline once there are plenty of free spots. The duel is a six-move lookahead and the game is not truly zero-sum, because the rival is only modelled as "move toward the best spot". In the live traffic a blocked car squeezes past after two ticks, which prevents deadlock but is not real driving. IDS and DLS skip a state already seen at an equal or smaller depth, so they are not textbook-pure, and DFS can return a 70-cost path where the optimum is 30. The costs are our own choices, not measurements: congestion 3, ramp 5, walking weight 2, failure score 200, risk factor 3. And the garage is one fixed shape, two floors with one entrance and one lift.

**What we would improve next.** Feed it real occupancy (a camera over each row, or a sensor per spot) and measure how wrong the plan gets when the map is stale. Learn arrival rates per spot per hour instead of counting steals, so the utility agent can predict which spot will still be free when it arrives. Replace the genetic algorithm with an exact assignment (the Hungarian method) for a group of 12 and keep the GA for groups too large to solve exactly, reporting the gap to the optimum. Give the duel a deeper lookahead and a rival that reacts. Generalize the layout to any number of floors and several entrances. Show the driver's walk to the lift, not only the car's path.

**What we learned.** The search was the easy part; the cost model and what the agent is allowed to know decided everything. More knowledge is not automatically better: the utility agent loses to the goal-based one because it plans against a map that changes while it drives. An evolutionary algorithm only earns its place when the problem is constrained, which is why it is shown on a full garage and not on an empty one. And the numbers on the slides are only worth trusting because the same code produces them: that is why they are recomputed by the app, printed by `make_results.py`, and checked by the tests.

## Tests

`python -m unittest -v` runs 14 tests. They check, among others, the numbers printed in the slides:

| Check | Expected |
|-------|----------|
| S5 road map: UCS, Greedy, A* | 5 km (7 nodes taken out), 10 km (3), 5 km (4) |
| S5 with an inflated h(D) = 9 | A* returns 9 km instead of 5 km |
| S6 minimax tree | value 3 |
| S6 alpha-beta | value 5 with 5 of 8 leaves; the exercise tree with 6 of 9 |
| S7 worked example | selection 1001, 1100, 0110, 1001; one-point crossover 1000, 1101; bit flip 1010; average fitness 82.5 → 93.5 |
| Committed `results/agents.json` | matches a fresh 500-world run of the agent comparison |

They also verify that every algorithm returns a legal path to a suitable spot for every driver type, that A* and the abstraction match the UCS optimum, that a full garage returns no solution, that the genetic algorithm never uses a spot twice, and that it beats first-come-first-served on a full garage.

## Assumptions and simplifications

- Everything is simulated. There is no camera, sensor or other hardware.
- The ramp cost (5), the walking weight (2), the failure score (200) and the learning agent's risk factor are our own choices, not from the slides.
- IDS and DLS skip a state already visited at an equal or smaller depth, so the search stays fast on a large garage.
- The parking duel is a simplification: real parking is not fully zero-sum.
- In the live traffic, a car waits behind another for two ticks and then squeezes past, which avoids deadlock.

## Project layout

```
Smart-Parking-AI/
├── parking/        # problem formulation, search, agents, games, genetic, traffic
├── web/            # single-page front end (HTML canvas)
├── tests/          # unit tests
├── docs/           # slides (PPTX and PDF), demo script, discussion Q&A, proposal
├── results/        # generated tables and chart, and the cached agent comparison
├── server.py       # standard-library HTTP server and JSON API
├── make_results.py # regenerates every number in this README
├── run.bat         # double-click start on Windows
└── README.md
```

The course slides are not included in this repository. `docs/` holds the slides we made for our own project discussion.

The slides we presented are attached to the [v1.0 release](https://github.com/abdallahelkorashy/Smart-Parking-AI/releases/tag/v1.0): `1-Smart-Parking-AI-slides.pptx` and `2-Smart-Parking-AI-slides.pdf`.
