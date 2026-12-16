# Smart Parking

An interactive two-floor smart garage that decides where every arriving car should park, and shows what each AI technique of CS313 costs while deciding. It was built for the CS313 Artificial Intelligence course: intelligent agents, problem formulation, uninformed and informed search, adversarial search and genetic algorithms, all on one visual example.

Pure Python 3 standard library on the back end and a plain HTML canvas on the front end. There is nothing to install.

![Smart Parking: the two-floor garage, the tab bar and the search comparison table](https://github.com/user-attachments/assets/ae419742-6921-41bb-b7fb-9e60071bc5ae)

## What the project is about

A garage is a good AI problem because the answer is not "the nearest free spot". A car has to drive through lanes that differ in cost, take a ramp between floors, and it is not alone: other cars are choosing at the same time, so the spot it aimed at may be gone when it arrives. Walking matters too, because a driver who parks cheaply at the far end pays for it on foot.

So the project takes one garage and asks four questions with four techniques:

1. **Where can this car park, and how does it get there?** Formulated as a search problem and solved with BFS, DFS, IDS, UCS, Greedy and A*, plus a decision-point abstraction of the same problem.
2. **Which spot is best, not just reachable?** A utility-based agent scores every free spot by drive cost plus twice the walking distance, and re-plans when the world changes under it.
3. **What if two cars want the same spot?** A minimax duel with alpha-beta pruning for two cars, and, in the live traffic, an explicit reservation rule for many cars.
4. **What if twelve cars arrive together?** A genetic algorithm assigns a whole group to a whole set of spots at once, and is compared with first come, first served.

The garage is a real model, not a picture: 2 floors, 18 × 9 cells per floor, 114 spots of three types, 4 entrances and 4 exits on the corners of the floors, 2 lifts, a ramp that joins the two floors, congested lanes that cost three times a normal lane, and closed cells. Every number the app shows is computed by the same code the tests check.

## Team (7 members)

| # | Member | Role |
|---|--------|------|
| 1 | Abdallah Mohammed Elsayed Elkorashy | Team lead: integration, repo, final report |
| 2 | Eslam Gamal Elbana | Problem formulation and garage model (grid, states, PEAS) |
| 3 | Omar Abdelaziem Mohammed Soliman | Uninformed search (BFS, UCS) |
| 4 | Omar Elbakry Yehia Elbakry | Informed search (Greedy, A*) and the heuristic |
| 5 | Muhammed Saleh Fetouh Elsayad | Simulation and visualization (animation, live metrics panel) |
| 6 | Ziad Amir Mohammed Reda | Live re-routing and multi-car coordination |
| 7 | Mazen Nabil Mohammed Elrasi | Metrics, comparison plots and the GA layer |

## Quick start

Requires Python 3.9 or newer (tested on 3.13).

```bash
python server.py            # then open http://localhost:8000
python server.py 8001       # use another port if 8000 is busy
python -m unittest -v       # run the test suite (29 tests)
python make_results.py      # regenerate the numbers in this README
python benchmark.py         # regenerate the benchmark over 100 random garages
```

On Windows, double-click `run.bat`: it starts the server and opens the browser. It needs nothing installed except Python. Keep the terminal window open while you use the app, and press Ctrl+F5 in the browser after updating.

## The garage

```
X................O     X entrance   O exit      L lift, people only (no cars)
.PPP.PPP.PPP.PPP..     P regular    H accessible / disabled spot
.PPP.PPP.PPP.PPP..     E charging   R ramp: same cell one floor up (cost 5)
..MMM...........R.     . lane (1)   M congested lane (3)   # closed
.HHP.PPP.PPP.PEE..
.PPP.###.PPP.PPP..
L...........L.....
.PPP.PPP.PPP.PPP..
O................X
```

Two floors of that. The gates sit on the four corners of each floor: floor 0 has `X` top-left, `O` top-right, `O` bottom-left and `X` bottom-right, and floor 1 is the mirror image (`O`, `X`, `X`, `O`), so the gates are not stacked on one side of the building: a car that changes floor meets an entrance where it met an exit. Four entrances and four exits in total, two of each per floor, and every gate stands on the perimeter lane, so it has a clear lane into the garage and none of them sits on, or in front of, the lift or the ramp. A car may start at any entrance and may leave by any exit.

`R` is a real vertical transition: it joins the ramp cell of one floor to the ramp cell of the floor above, same row and column, and the move costs 5. Changing floor is therefore a cost the search weighs like any other move, and a car that comes back down lands where it left. The heuristic charges that 5 for every floor it has to change, which is what keeps A* optimal. `L` is a people lift: walking distance uses it, but a car may not drive into it.

| Part | In the garage |
|------|---------------|
| State | (floor, row, col) |
| Start states | every entrance `X`, so four states, not one |
| Actions | Up, Down, Left, Right, RampUp, RampDown |
| Transition model | the neighbouring cell, or, on a ramp, the same cell one floor up |
| Goal test | a free spot that suits the driver: `P` for regular, `H` or `P` for accessible, `E` or `P` for electric |
| Action cost | 1 per lane cell, 3 for a congested lane, 5 for a ramp |

Cars never drive through a parking spot, only into the goal spot, and never into the lift. The heuristic is the Manhattan distance to the nearest suitable goal plus 5 for every floor it has to change. It ignores walls and congestion (a relaxed problem), so it never overestimates and A* stays optimal.

## What each tab shows

| Tab | What you see | Course section |
|-----|--------------|----------------|
| Search | BFS, DFS, IDS, UCS, Greedy and A* on the garage, with Cost, Steps, Taken out and Max frontier, plus the decision-point abstraction. Choose the goal: the farthest free spot (hardest) or the nearest. Click a row to watch it search and then drive the path. | S3, S4, S5 |
| Best spot | A utility-based agent ranks every free spot by -(drive + 2 × walk) and drives to the best one. Change the garage while it drives and it re-plans from where it is. | S1, S2 |
| Agents | The five agent types of the course compared on the same 500 simulated worlds. | S2 |
| Duel | Two cars enter through different gates and compete for the same spots using minimax, alpha-beta pruning and an evaluation function. | S6 |
| Genetic | A genetic algorithm assigns 12 arriving cars to the 12 free spots of a full garage at once, compared with first come, first served. | S7 |
| Race | BFS, UCS and A* race side by side to the farthest free spot. | S4, S5 |
| Live traffic | Many cars arrive through several entrances, park, and leave through an exit. A switch compares the two spot-claim rules (reserved at choice time, or claimed on arrival). | S2 |
| Benchmark | The same comparison on 100 random garages, so the numbers are statistics and not one run. | S3-S5, S2 |
| Slides lab | Step-by-step traces that reproduce the exact numbers printed in the slides. | S5, S6, S7 |
| Auto demo | Runs eight of the nine tabs by itself in about 100 seconds. It skips Slides lab. | none |

You can click the garage to edit it: toggle parked cars, add congestion, or close a lane. Choose the driver type (regular, accessible, electric) from the toolbar.

## When each algorithm wins

No algorithm is best in every case, and the benchmark over 100 random garages says where each one wins and where it loses (median cost, mean states taken out, and how often it found the cheapest path):

| Algorithm | Wins when | Loses when | Benchmark |
|-----------|----------|------------|-----------|
| BFS | every move costs the same and you want the fewest moves | lanes differ in cost: it counts steps, not cost | 84% optimal, 140 states |
| DFS | memory is tight and any path will do | you want the cheapest or the shortest path | 0% optimal, 734 states |
| IDS | memory is the hard limit and the goal is shallow | the garage is deep: it re-explores the top levels | 84% optimal, 1652 states |
| UCS | costs differ and you have no usable estimate | you do have a good estimate: it spreads in every direction | 100% optimal, 143 states |
| Greedy | you need an answer now and the estimate is good | walls and congestion mislead the estimate | 83% optimal, 20 states |
| A* | you want the cheapest path and the estimate is admissible (our default) | the estimate overestimates, or memory is the limit | 100% optimal, 37 states |
| UCS on decision points | corridors are long and straight, so most cells are not decisions | nearly every cell is a decision | 100% optimal, 58 states, 5 steps instead of 12 |
| Utility agent | one car choosing between spots, with a map it can trust | many cars choosing at once: the chosen spot gets taken (the reservation in Live traffic fixes that) | - |
| Minimax + alpha-beta | two cars compete and both play | many cars at once: the tree explodes | - |
| Genetic algorithm | many cars and scarce spots: an assignment problem | plenty of free spots, where first come first served is already optimal | - |

The one-line version to say out loud: **BFS minimises moves, UCS minimises cost, A* minimises cost with less work, and the genetic algorithm is the only one that decides for a whole group at once.**

## The race for one spot

Two cars, one free spot: who parks? This is the part of the project the supervisor warned about, and it is now an explicit rule instead of an accident.

**Before.** A car picked its spot knowing only which spots were already occupied, never what the other cars were aiming at. So two cars routinely drove to the same spot. The spot belonged to whoever reached it first, the other car counted a re-plan and ranked the garage again from where it was, and if nothing was free it turned around and drove out. Ticks are processed one car at a time in arrival order, so the tie-break was "the older car wins", not "the nearer car wins" — a car that started closer still lost.

**Now.** A car reserves its spot when it chooses it. The ranking only offers spots that no other car has claimed, the claim becomes occupancy when the car parks, and a car that finds no unclaimed spot drives out through an exit. Two cars can no longer aim at the same spot, so the case disappears instead of being resolved. The old rule is kept behind one flag (`reserve=False`) so the two can be compared side by side.

**Why it is better.** The benchmark over 30 random garages, 150 ticks each:

| Rule | Cars parked | Left | Re-plans | Drive per parked car |
|------|-------------|------|----------|----------------------|
| Reserved at choice time (new) | 36.2 | 45.0 | 0 | 8.4 |
| Claimed on arrival (old) | 36.0 | 45.3 | 8.3 | 8.5 |

Throughput is the same; what disappears is the wasted trip. There is also no spot with two cars on it, ever: every frame of the simulation is checked by a test that the number of occupied cells equals the number of parked cars.

## Results

Every number below comes from `python make_results.py`, which calls the same functions the server calls and writes `results/results.md`, `results/results.svg` and `results/agents.json`. What you read here is what the app shows.

### Search comparison

Six algorithms on one garage: the default two floors, 85% of the spots taken (seed 2026), driver `regular`, all racing to the farthest free spot. Cost is the drive cost of the path found, "taken out" is how many states the algorithm examined before it stopped. With four entrances, each algorithm starts from all of them at once and returns the cheapest path from whichever entrance wins.

| Algorithm | Cost | Steps | Taken out | Max frontier |
|-----------|------|-------|-----------|--------------|
| BFS | 16 | 12 | 175 | 24 |
| DFS | 54 | 48 | 76 | 27 |
| IDS | 16 | 12 | 1648 | 13 |
| UCS | 13 | 13 | 169 | 23 |
| Greedy | 14 | 14 | 18 | 10 |
| A* | 13 | 13 | 34 | 18 |
| UCS on decision points (abstraction) | 13 | 9 | 67 | - |

UCS, A* and the decision-point abstraction find the optimal cost of 13. A* gets there after taking out 34 states where UCS needs 169: same answer, five times less work. Greedy took out the fewest (18) and came back one cost unit over the optimum (14 against 13), which is the guarantee it lacks: in the Slides lab, on the course road map, it returns 10 km where the optimum is 5, and on the 100-garage benchmark it misses the optimum in 17% of them. BFS and IDS minimise moves, not cost, so both come back with a 16-cost path in 12 moves, and IDS pays 1648 states for it. The decision-point abstraction reaches the optimum in 9 steps instead of 13.

### Agents

Performance measure: drive cost + 2 × walking distance to the lift, and 200 if the car never parks. Each agent is run on the same 500 random worlds with the garage 85% full (the Learning agent first trains on 500 separate worlds):

| Agent | Parked | Drive | Walk | Average score (lower is better) |
|-------|--------|-------|------|---------------------------------|
| Simple reflex | 32% | 10.8 | 6.6 | 144.1 |
| Model-based | 87% | 14.1 | 6.6 | 50.1 |
| Goal-based (A*) | 100% | 7.9 | 7.1 | 22.0 |
| Utility-based | 100% | 10.5 | 4.6 | 20.0 |
| Learning | 100% | 10.5 | 4.6 | 20.0 |

With four entrances the garage is much easier to get into: the goal-based and utility agents both park every time. The utility agent wins on score because it trades a longer drive for a much shorter walk (10.5 against 7.9 on the road, but 4.6 against 7.1 on foot). The learning agent ties the utility agent here, and the honest reason is in "What does not work yet" below.

### Genetic algorithm

The genetic algorithm is compared with first-come-first-served on a full garage: 12 cars and exactly 12 free spots, mixing regular, accessible and electric. That is where the assignment matters, because the greedy baseline hands out spots in arrival order and an early car can take the spot a later car needed, leaving some cars without a suitable one.

| Assignment | Total cost |
|------------|------------|
| First come, first served | 524 |
| Genetic algorithm (best of 8 seeds) | 360 |

When the garage has plenty of free spots the two are equal, because the problem is easy and the baseline is already good. A genetic algorithm gives no guarantee of the optimum.

### Benchmark over 100 random garages

One garage is an anecdote, so `python benchmark.py` builds 100 random garages (random fill between 60% and 95%, random congestion, up to two closed lanes), sends every algorithm to the farthest free spot of each one, and runs the live traffic both ways. The full table is in `results/benchmark.md` and in the Benchmark tab; the numbers are in "When each algorithm wins" above. The three that matter:

- A*, UCS and the decision-point abstraction found the cheapest path in **100%** of the 100 garages.
- A* needed **37** states on average against **143** for UCS, for the same answer.
- Greedy is the cheapest in states (20) but misses the optimum in 17% of the garages; BFS minimises steps and is optimal in 84%.

## How the course maps to the code

| File | Section | Content |
|------|---------|---------|
| `parking/problem.py` | S3, S4, S5 | The Problem base class (the five parts, several start states) and the road map used in the slides |
| `parking/garage.py` | S3, S5 | The garage and ParkingProblem: state, actions, transition model (ramp included), goal test, cost, and the heuristic that charges the ramp |
| `parking/abstraction.py` | S3 | Decision-point formulation: a corridor becomes one action |
| `parking/search.py` | S4, S5 | BFS, DFS, DLS, IDS, UCS, Greedy best-first and A*, all starting from every entrance |
| `parking/agents.py` | S1, S2 | PEAS description, the five agents, and the performance measure |
| `parking/adversarial.py` | S6 | Minimax, alpha-beta pruning, EVAL and the parking duel |
| `parking/genetic.py` | S7 | Roulette selection, crossover, mutation, elitism and the assignment problem |
| `parking/traffic.py` | S2 | Multi-agent, dynamic simulation: gates, exits and the reservation rule |
| `parking/lab.py` | S5, S6, S7 | Slide traces and the heuristic experiment |
| `server.py`, `web/index.html` | S1 | HTTP API and the browser front end |
| `benchmark.py` | all | The same questions on 100 random garages, with a fixed seed |
| `tests/test_parking.py` | all | Regression tests with numbers taken from the slides |

## Limits and lessons learned

**What works.** All six algorithms return a legal path to a suitable spot for every driver type, and A* matches the UCS optimum on every spot of the garage; so does the decision-point abstraction. On the same garage A* takes out fewer states than UCS (34 against 169 above, and fewer in every garage we tried), and across 100 random garages both were optimal every time. In the agent comparison, goal-based and utility-based both park in 100% of the 500 worlds, against 32% for simple reflex, and utility wins on score (20.0 against 22.0) because it buys a shorter walk. The genetic algorithm assigns a full garage for 360 against 524 for first-come-first-served. The reservation removes the race: 0 re-plans against 8.3 per run in the old rule, with the same throughput. Alpha-beta looks at a fraction of the leaves plain minimax does. The app recomputes the numbers printed in the course slides, and the tests check them.

**What does not work yet.** Everything is simulated, and the agent is handed perfect occupancy: there is no camera or sensor, so a real garage could not feed this today. The learning agent now ties the utility agent exactly (20.0 both): its risk is a count of how often a spot was stolen, and in a 114-spot garage with four entrances that count stays near zero, so it barely moves the ranking. It needs a per-hour arrival rate per spot to earn its place. The genetic algorithm has no optimality guarantee, needs the best of 8 seeds to look good, and ties the baseline once there are plenty of free spots. The duel is a six-move lookahead and the game is not truly zero-sum, because the rival is only modelled as "move toward the best spot". In the live traffic a blocked car squeezes past after two ticks, which prevents deadlock but is not real driving, and the reservation is per car, not per floor, so a car may reserve a spot on the other floor and pay the ramp. IDS and DLS skip a state already seen at an equal or smaller depth, so they are not textbook-pure, and DFS can return a 54-cost path where the optimum is 13. The costs are our own choices, not measurements: congestion 3, ramp 5, walking weight 2, failure score 200, risk factor 3.

**What we would improve next.** Feed it real occupancy (a camera over each row, or a sensor per spot) and measure how wrong the plan gets when the map is stale. Learn arrival rates per spot per hour instead of counting steals. Replace the genetic algorithm with an exact assignment (the Hungarian method) for a group of 12 and keep the GA for groups too large to solve exactly, reporting the gap to the optimum. Give the duel a deeper lookahead and a rival that reacts. Let the reservation expire, so a car that stops moving does not hold a spot for ever. Show the driver's walk to the lift, not only the car's path.

**What we learned.** The search was the easy part; the cost model and what the agent is allowed to know decided everything. More knowledge is not automatically better: the utility agent has to plan against a map that changes while it drives, which is why it re-plans and why the reservation was worth adding. An evolutionary algorithm only earns its place when the problem is constrained, which is why it is shown on a full garage and not on an empty one. And a number from one run is not a result: the same table on 100 random garages is what tells you which algorithm to trust.

## Tests

`python -m unittest -v` runs 29 tests. They check, among others, the numbers printed in the slides:

| Check | Expected |
|-------|----------|
| S5 road map: UCS, Greedy, A* | 5 km (7 nodes taken out), 10 km (3), 5 km (4) |
| S5 with an inflated h(D) = 9 | A* returns 9 km instead of 5 km |
| S6 minimax tree | value 3 |
| S6 alpha-beta | value 5 with 5 of 8 leaves; the exercise tree with 6 of 9 |
| S7 worked example | selection 1001, 1100, 0110, 1001; one-point crossover 1000, 1101; bit flip 1010; average fitness 82.5 → 93.5 |
| Committed `results/agents.json` | matches a fresh 500-world run of the agent comparison |
| Committed `results/benchmark.json` | same seed and garage count, A*/UCS/abstraction optimal in 100% |

They also verify that every algorithm returns a legal path to a suitable spot for every driver type, that A* and the abstraction match the UCS optimum, that a full garage returns no solution, that the genetic algorithm never uses a spot twice and beats first-come-first-served on a full garage. The gates, the ramp, the lift and the race have their own tests: more than one entrance and exit on both floors, every gate with a clear lane into the garage that never crosses a spot, a wall or the lift, every spot reachable from some entrance, the multi-start answer equal to the best single entrance, a car able to drive out through an exit, the ramp arriving on the same row and column one floor up for its cost of 5 and a round trip landing back where it started, no ramp dropping a car anywhere it could not have driven to, both duelists starting on different entrance gates, no car ever standing on a lift, zero re-plans with the reservation against a positive number with the old rule, occupancy equal to the number of parked cars in every frame, and the benchmark reproducible from its seed.

## Assumptions and simplifications

- Everything is simulated. There is no camera, sensor or other hardware.
- The ramp cost (5), the walking weight (2), the failure score (200) and the learning agent's risk factor are our own choices, not from the slides.
- The lift is a people lift: walking distance uses it, but `can_enter` refuses it, so it is never a route for a car.
- The ramp is one shaft per floor: a car that takes it comes out on the same row and column one floor up, and the 5 is what the floor change costs.
- The reservation is a simplification of real parking: a car keeps its claim while it drives, even if it is slow, and the claim is released only when it parks or gives up.
- Ticks are processed one car at a time in arrival order, so two cars never act in the same instant; the reservation is what makes the order stop mattering.
- IDS and DLS skip a state already visited at an equal or smaller depth, so the search stays fast on a large garage.
- The parking duel is a simplification: real parking is not fully zero-sum.
- In the live traffic, a car waits behind another for two ticks and then squeezes past, which avoids deadlock.

## Project layout

```
Smart-Parking-AI/
├── parking/        # problem formulation, search, agents, games, genetic, traffic
├── web/            # single-page front end (HTML canvas)
├── tests/          # unit tests
├── docs/           # slides (PPTX and PDF), demo script, discussion Q&A, proposal, changes
├── results/        # generated tables, chart, cached agent comparison and the benchmark
├── server.py       # standard-library HTTP server and JSON API
├── make_results.py # regenerates every number in this README
├── benchmark.py    # regenerates the benchmark over 100 random garages
├── run.bat         # double-click start on Windows
└── README.md
```

`docs/CHANGES.md` lists what changed after the discussion and why: the four notes from the supervisor, the multiple entrances and exits, the reservation rule, the benchmark and the tests, and the later rebalance of the gates with the ramp and the lift.

The course slides are not included in this repository. `docs/` holds the slides we made for our own project discussion.

The slides we presented are attached to the [v1.0 release](https://github.com/abdallahelkorashy/Smart-Parking-AI/releases/tag/v1.0): `1-Smart-Parking-AI-slides.pptx` and `2-Smart-Parking-AI-slides.pdf`.
