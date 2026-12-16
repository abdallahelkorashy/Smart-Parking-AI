# Discussion Q&A: the four questions, and who answers what

The guide asks every member four questions. Learn the four answers below, then find your name at the bottom and learn the one part of the code you should be able to point at. Numbers come from `results/results.md`; if you are asked for one, use those.

## The four questions in one line each

1. **What does the project do?** It simulates a two-floor garage and drives each car to the best free spot, and it compares the AI techniques of the course on that one example.
2. **Which AI technique, and where?** A* search with our own admissible heuristic for the path, a utility-based agent for choosing the spot, minimax with alpha-beta for two cars competing, and a genetic algorithm for assigning many cars at once.
3. **What did you build yourself?** The garage model, the cost model, the heuristic, the decision-point abstraction, the spot-ranking agent, the genetic encoding with repair, the game evaluation function, the API and the front end. No library does any of it.
4. **How does the technique work inside your project?** A* keeps a frontier ordered by g + h, where g is the real drive cost and h is our Manhattan-plus-ramps estimate; because h never overestimates, the first goal it takes out is optimal, and it takes out fewer states than UCS (34 against 171 on our measured garage) for the same cost of 13.

## Q1. What does the project do?

The app simulates a two-floor parking garage: 18 × 9 cells per floor, four entrances and four exits on the corners of each floor, one ramp that comes out on the other floor at the opposite end of its row, two lifts for people, 114 regular, accessible and charging spots, congested lanes that cost more, and closed cells. A car arrives at any entrance, the program formulates parking as a search problem, finds a path to a free spot that suits that driver, and animates the car driving it. The page also shows the rest of the course on the same garage: six search algorithms compared on one problem, the five agent types of the course compared on 500 random worlds, a decision-point abstraction, a duel between two cars using minimax and alpha-beta, a genetic algorithm that assigns twelve cars to twelve spots at once, and and a live traffic simulation where cars arrive through several gates, reserve a spot when they choose it, park, and drive out through an exit. A benchmark tab repeats the comparison on 100 random garages. Everything runs locally: `python server.py`, then a page in the browser. There is nothing to install because the whole project is the Python standard library plus one HTML file.

## Q2. Which AI technique, and where?

Four techniques, one per part of the problem:

- **Uninformed and informed search** (`parking/search.py`). BFS, DFS, DLS, IDS, UCS, Greedy best-first and A*. Used by the Search tab and by the Race tab, and A* is the planner inside the goal-based agent and the live traffic.
- **A utility-based agent** (`parking/agents.py`, `UtilityBasedAgent`). It does not search for "a" spot; it scores every free spot by `-(drive + 2 × walk)` and drives to the best one. This is the "Best spot" tab.
- **Adversarial search** (`parking/adversarial.py`). Minimax with alpha-beta pruning and an evaluation function, for two drivers competing for the same spots. This is the "Duel" tab.
- **A genetic algorithm** (`parking/genetic.py`). It solves an assignment problem: which of twelve cars gets which of twelve spots, to minimise the total cost. This is the "Genetic" tab.

If you only get one sentence, lead with the search: "the core is A* with our own heuristic on a problem we formulated ourselves."

## Q3. What did you build yourself?

Everything in `parking/`, `server.py` and `web/index.html`. There is no framework and no AI library; the only imports are the Python standard library. Specifically ours:

- the garage model and the layout (`garage.py`, `LAYOUT`), the neighbour and ramp rules, and the cost model: 1 per lane, 3 for a congested lane, 5 for a ramp.
- the heuristic `h`: the cheaper of Manhattan to the nearest suitable spot on this floor and the route through the ramp, with 5 for the ramp itself. It ignores walls and congestion, which makes it a relaxed problem, which is why it can never overestimate.
- the decision-point abstraction (`abstraction.py`): a corridor with no choice in it becomes a single action whose cost is the sum of its cells.
- the spot ranking in `UtilityBasedAgent`: one UCS flood from the car gives the drive cost to every spot, a breadth-first walk from the lift gives the walking distance to every cell, and the two are combined with our own weight of 2.
- the learning agent's risk: how often a spot was taken before we reached it, times the drive cost, times a fear factor of 3.
- the genetic algorithm: chromosome = one spot per car, uniform crossover with a repair step so no spot is used twice, swap mutation, elitism, and best-of-8 seeds.
- the game evaluation: for every contested spot, `value / (1 + distance)`, ours, plus move ordering so alpha-beta prunes more.
- the HTTP API (`server.py`) and the whole canvas front end (`web/index.html`).
- the slide labs (`lab.py`), which recompute the numbers printed in the course slides so we can check our algorithms against them.

## Q4. How does that technique work inside your project?

Take A*, the planner behind the Best spot tab and the live traffic.

1. **The problem.** A state is `(floor, row, column)`. The actions are Up, Down, Left, Right, and RampUp / RampDown when the car is standing on a ramp cell. The result of an action is the neighbouring cell, or, on a ramp, the opposite end of the ramp row on the other floor. The goal is a free spot that suits the driver: `P` for a regular driver, `H` or `P` for an accessible driver, `E` or `P` for an electric one. The cost is 1 for a lane, 3 for a congested lane, 5 for a ramp.
2. **The search.** A* keeps a frontier as a priority queue ordered by `f = g + h`, where `g` is the real cost from the entrance and `h` is our estimate of what is left. It also keeps `reached`, the cheapest `g` found so far for each state. It takes out the state with the smallest `f`; if that state is a goal it stops and returns the path; otherwise it expands its actions and pushes a child only if the child is new or has been reached more cheaply.
3. **The heuristic.** `h` is the cheaper of two relaxed routes to the nearest suitable spot: straight across this floor (Manhattan), or drive to the ramp, pay its 5, and drive from the cell it comes out at on the other floor. It ignores walls and congestion, so it is always less than or equal to the true remaining cost: it is admissible. That is why the first goal A* takes out is optimal, exactly the cost UCS would return.
4. **Why it is worth it.** Ordering by `g + h` instead of `g` means A* walks towards the spot instead of spreading evenly. On the garage we measured for `results/results.md`, UCS takes out 171 states and A* takes out 34, and both return a cost of 13. Greedy takes out even fewer (18) but has no guarantee: on the course road map in the Slides lab it returns 10 km where the optimum is 5.
5. **What breaks it.** If the estimate is too big, the guarantee is gone. The Slides lab has the same map with `h(D) = 9`, which is more than the real distance to the goal: A* then returns 9 km instead of 5. That is the test we run to show why admissibility matters.

---

# Who points at what

Each member should be able to open their file and explain one function. Learn your own block; skim the others so you can answer a follow-up.

## 1. Abdallah Mohammed Elsayed Elkorashy, team lead: integration, repo, final report

- **Point at:** `server.py` (the `ROUTES` table and the `api_*` functions), `make_results.py` and `benchmark.py`.
- **Say:** "Every tab is one POST to `/api/<tab>`. The handler looks the tab up in `ROUTES`, calls the same function the tests call, and returns JSON that the page draws. `make_results.py` regenerates the numbers in the README from those same functions, so the slides, the README and the app cannot disagree."
- **Be ready for:** "How does the page talk to Python?" It does not: the browser posts JSON to the server, the server returns JSON, and the canvas draws it.

## 2. Eslam Gamal Elbana, problem formulation and garage model

- **Point at:** `parking/garage.py`: `LAYOUT`, `Garage.neighbours`, `Garage.step_cost`, `ParkingProblem.actions / result / is_goal / action_cost`, and `parking/problem.py` (`Problem`, the five parts).
- **Say:** "The five parts of the problem are the class: the start states are the four entrances, actions come from the neighbours, the transition model is the neighbour cell or the other floor on a ramp, the goal test is a free spot of the right type, and the cost is 1, 3 or 5. Cars may not drive through a spot, only into the goal spot, and they may not drive into the lift at all, because it carries people; those two rules are `can_enter`."
- **Be ready for:** "Why does the ramp cost 5?" It is our own choice: a ramp is slower than a lane, and it also moves the car to the opposite end of the ramp row on the other floor. The README lists it as an assumption.

## 3. Omar Abdelaziem Mohammed Soliman, uninformed search

- **Point at:** `parking/search.py`: `bfs`, `dfs`, `dls`, `ids`, and the `Result` object they all return (`path`, `cost`, `explored`, `max_frontier`).
- **Say:** "BFS uses a queue and counts steps, not cost, so on a garage where the short route is also the congested one it can come back more expensive. UCS uses a priority queue on `g` and is optimal. DFS and IDS are there to show the trade-off: on our measured garage IDS takes out 1798 states where UCS takes out 171, and DFS returns a path of cost 54 where the optimum is 13."
- **Be ready for:** "Why do your IDS and DLS skip states?" Otherwise a garage this size grows exponentially. It is a deviation from the textbook, and the README says so.

## 4. Omar Elbakry Yehia Elbakry , informed search and the heuristic

- **Point at:** `parking/search.py`: `_best_first`, `greedy`, `astar`, and `parking/garage.py`: `h`. Also `parking/abstraction.py`.
- **Say:** "One loop, three orders: UCS orders by `g`, Greedy by `h`, A* by `g + h`. Our `h` is the cheaper of Manhattan to the nearest suitable spot on this floor and the route through the ramp, and it ignores walls and congestion, so it is admissible: it never overestimates, and A* is optimal. Greedy is faster and not optimal: on the course map it returns 10 km against 5."
- **Be ready for:** "What if your heuristic were too big?" The Slides lab shows it: with `h(D) = 9`, A* returns 9 km instead of 5, and a test checks that number.

## 5. Muhammed Saleh Fetouh Elsayad, simulation and visualization

- **Point at:** `web/index.html`: `draw()`, `animate()`, the `tabs` object, and `parking/traffic.py`: `simulate` (the frames it returns).
- **Say:** "Every algorithm returns the list of states it took out and the path it found. `draw()` paints the taken-out states blue and the path as a dashed line, and `animate()` steps through them so you can watch the search. The live traffic tab plays one frame per tick: car positions, occupancy, parked, left and re-plans."
- **Be ready for:** "How long does an animation take?" It is fixed steps at about 60 ms, so the number of states does not make the demo longer.

## 6. Ziad Amir Mohammed Reda, live re-routing and multi-car coordination

- **Point at:** `parking/traffic.py`: `simulate` (the target check and the two-tick wait), `parking/agents.py`: `GoalBasedAgent.act`, and the click handler in `web/index.html` that re-plans mid-drive.
- **Say:** "A car reserves its spot the moment it chooses it, so two cars never aim at the same spot: the reservation is a dict of spot to car id, and the ranking only offers spots nobody has claimed. If another car is in the next cell it waits two ticks and then squeezes past, which is a simplification that stops two cars deadlocking. The old rule, where a spot belonged to whoever arrived first, is still there behind one flag, and the Live traffic tab switches between them: re-plans drop from about ten per run to zero."
- **Be ready for:** "What happens if the map changes while the car drives?" The page calls the same endpoint again from the car's current position; the Best spot tab shows "Re-planned from the current position".

## 7. Mazen Nabil Mohammed Elrasi, metrics, comparison plots and the GA layer

- **Point at:** `parking/genetic.py`: `Assignment`, `crossover`, `mutate`, `evolve`; `parking/agents.py`: `run_episode` and `compare`; `make_results.py`.
- **Say:** "The performance measure is drive cost plus twice the walking distance, and 200 if the car never parks; every agent runs on the same 500 worlds. The genetic algorithm assigns twelve cars to twelve spots: the chromosome is one spot per car, crossover is uniform with a repair so no spot repeats, and the best of eight seeds costs 350 against 514 for first come, first served."
- **Be ready for:** "Is the genetic algorithm optimal?" No, and we say so: it is stochastic, it needs the best of eight runs, and it only helps when the garage is tight. With plenty of free spots it ties the baseline.
