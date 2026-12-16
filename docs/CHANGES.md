# What changed after the discussion

The supervisor's notes after the CS313 discussion, and what we did about each one. Everything below is on `v1` — the repository name and link did not change, only the content.

## 1. A real garage has more than one entrance and more than one exit

**Before.** One entrance `X` at the top of floor 0, one `R` ramp that only moved a car between the floors, and every car left through the same `X` it came in by. "Leaving the garage" was "driving back to the entrance".

**Now.** Two floors of 18 × 9 cells, with **four entrances and four exits**, two of each per floor, on the corners of the floor (see section 5 for where exactly). 114 spots instead of 78. `Garage` now exposes `entrances`, `exits` and `lifts` as lists.

**What it changes in the search.** Several entrances mean several start states. `Problem.starts()` returns all of them, and every algorithm seeds its frontier and its reached set with every start, so the answer is the cheapest path from whichever entrance is best, and `Result.start` records which entrance won. The heuristic is unchanged and still admissible at each start; the decision-point abstraction treats every entrance as a decision point.

**What it changes in occupancy accounting.** An exit is a goal of its own problem (`ExitProblem`), and it is not a spot. A car frees its spot the moment it drives off it, so `occupied` counts parked cars only, and `left` counts cars that actually reached an exit gate — not cars that drove back to the entrance. Every frame is checked by a test: the number of occupied cells equals the number of parked cars.

## 2. Two cars and one spot: who parks?

This is the note the supervisor said to be careful with, so it is now a rule with a name and a test.

**Before (claim on arrival).** A car ranked the free spots knowing only which spots were already occupied, never what the other cars were aiming at. Two cars therefore drove to the same spot all the time. The spot belonged to whoever reached it first; the loser counted a re-plan and ranked the garage again from where it was; if nothing was free it turned around and drove out. Ticks are processed one car at a time in arrival order, so the tie-break was "the older car wins", not "the nearer car wins".

**Now (reservation at choice time).** A car claims its spot when it chooses it. The ranking only offers spots that no other car has claimed, the claim becomes occupancy when the car parks, and a car with no unclaimed spot drives out through an exit. Two cars can no longer aim at the same spot: the case is removed instead of resolved, and the tie-break question disappears.

**The comparison** (`python benchmark.py`, 30 random garages, 150 ticks each):

| Rule | Cars parked | Left | Re-plans | Drive per parked car |
|------|-------------|------|----------|----------------------|
| Reserved at choice time (new) | 36.3 | 44.9 | 0 | 8.4 |
| Claimed on arrival (old) | 36.1 | 45.1 | 8.2 | 8.5 |

Throughput is unchanged. What disappears is the wasted trip: no car drives toward a spot that someone else is going to take. The old rule is still in the code (`simulate(..., reserve=False)`) and still selectable in the Live traffic tab, so the two can be shown side by side.

**Can one spot ever hold two cars?** No. A spot enters `occupied` only when a car steps onto it to park, and the claim is dropped at that moment. A test checks every frame of the simulation: `len(occupied) == number of parked cars`.

## 3. A fuller description of the project, not only numbers

The README now opens with what the problem is, why a garage is an AI problem, and which of the four course techniques answers which question, before any table. The discussion Q&A was updated to match.

## 4. No single algorithm is best in every case

The README has a "When each algorithm wins" table: for every algorithm, when it wins, when it loses, and what the 100-garage benchmark says. The one-line version: BFS minimises moves, UCS minimises cost, A* minimises cost with less work, greedy is the cheapest in states but misses the optimum in 21% of the garages, and the genetic algorithm is the only one that decides for a whole group at once.

## Also added

- **A benchmark over 100 random garages** (`benchmark.py`): random fill, congestion and closed lanes, every algorithm to the farthest free spot of each garage, plus the live traffic under both claim rules. It writes `results/benchmark.md` and `results/benchmark.json`, and the Benchmark tab shows them. A* and UCS were optimal in 100% of the garages; A* needed 19 states on average against 112 for UCS.
- **A fixed seed and tests**: `benchmark.py` has one seed and two runs print the same numbers; 13 new tests cover the gates, the ramp, the lift, the exits, the reservation, the one-car-per-spot invariant and the reproducibility of the benchmark. 27 tests in total.
- **A goal switch in the Search tab** (farthest or nearest free spot), so the comparison is run on a goal that is hard enough to separate the algorithms.

## 5. Balanced gates, a real ramp and a lift for people

After the first version of the gates went in, all four of them sat in the top row of the grid. Two problems: every car came from the same side of the building, so "nearest entrance" and "farthest entrance" were almost the same drive and the algorithms all printed nearly the same number; and a real garage does not work that way.

**Where the gates are now.** On the four corners of each floor, so a car enters on one side of the floor and leaves on the opposite one:

| Floor | Top-left | Top-right | Bottom-left | Bottom-right |
|-------|----------|-----------|-------------|--------------|
| 0 | `X` entrance | `O` exit | `O` exit | `X` entrance |
| 1 | `O` exit | `X` entrance | `X` entrance | `O` exit |

Floor 1 is the mirror image of floor 0, so a car that comes up the ramp meets a gate straight ahead instead of driving the length of the floor to find one. The effect is measurable: the four entrances now win for 83, 91, 86 and 66 of the 326 spot-and-driver cases, instead of one side taking almost everything.

**One geometry change was needed.** A gate needs a clear lane in front of it, and it may not sit on, or be entered through, the lift or the ramp. The bottom row of the old grid was the parking row, and the only lane below it was the left column, which runs through the lift. So the garage gained one lane row at the bottom (18 × 9 instead of 18 × 8), and the two bottom gates stand on it. No spot was added or removed: still 114. A test checks every gate: from the gate, a car can reach both floors and the rows of spots without crossing a spot, a wall or the lift.

**The ramp is a real vertical transition.** Before, `RampUp` from `(0, 3, 16)` put the car at `(1, 3, 16)` — the same cell one floor up, which is a teleport that costs 5 and changes nothing else. Now the ramp crosses the floor: a car that takes it comes out on the other floor at the **opposite end of the same row**, `(0, 3, 16) -> (1, 3, 1)` and `(1, 3, 16) -> (0, 3, 1)`. The cost stays 5, and the car cannot use the ramp to appear anywhere it could not have driven to: every arrival cell is a lane on that floor's own lane network, and a test asserts it.

**The heuristic had to follow.** `h` used to be `Manhattan + 5 × |floor difference|`. That was admissible while the ramp landed on the same coordinate; with the ramp also moving the car across the floor it can overestimate (it would charge the whole row *and* the ramp), and A* would stop being optimal. `h` is now the cheaper of the two relaxed routes: straight across this floor, or to the ramp plus the ramp plus the drive from where it comes out. A*, UCS and the decision-point abstraction still agree on the cheapest cost for every spot of the garage, for every driver type, which is what the test checks. The abstraction also treats every ramp arrival as a decision point, because after a jump across the floor the car has to decide where to go.

**The lift carries people, not cars.** `L` is walkable, counts for the walking distance in the utility agent's score, and can no longer be driven into: `can_enter` refuses it, the two wandering agents no longer step onto it, and a test asserts that no path returned by any algorithm ever stands on a lift.

## Where to look

| Question | File |
|----------|------|
| Where are the gates and how do they connect? | `parking/garage.py` (`LAYOUT`, `Garage.neighbours`) |
| How does a search start from several entrances? | `parking/problem.py` (`starts`), `parking/search.py` |
| Where is the reservation? | `parking/traffic.py` (`simulate`, the `reserved` dict) |
| Where is the way out? | `parking/traffic.py` (`ExitProblem`) |
| Where is the ramp, and where does it come out? | `parking/garage.py` (`ramp_arrival`, `ramp_links`) |
| Where does the heuristic pay for the ramp? | `parking/garage.py` (`ParkingProblem.h_to`) |
| Where are the 100 random garages? | `benchmark.py` |
