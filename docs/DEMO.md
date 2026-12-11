# Demo script: five minutes, two cases

This is the live part of the CS313 discussion. Follow it top to bottom; every click is written out. Total: 5 minutes, two cases, one optional flourish if you have time left.

## Before you start (2 minutes before, not counted)

1. Double-click `run.bat` in the project folder. A black window opens and your browser opens `http://localhost:8000`.
   If the browser does not open by itself, type `http://localhost:8000` in it.
2. Leave the page as it is. The garage it opens with is 85% full, which is what this script assumes. Do **not** press "New cars" during the demo: every tab recomputes from the same garage, so the numbers stay consistent.
3. Check the four boxes at the top of the page: free spots, occupied %, accessible free, charging free. If they are there, the server is running.
4. Do not press "▶ Auto demo" during the live demo. It runs by itself for 90 seconds and skips the Slides lab tab.
5. Keep the black window open. Closing it stops the server.

Timing to keep: Case 1 about 2 minutes, Case 2 about 3 minutes.

---

## Case 1: a normal park (2 minutes)

The easy case: one car, a garage with spots free, every algorithm finds a path.

### Step 1.1: the search table (30 s)

- **Click:** the `Search (S3-S5)` tab.
- **What appears:** a table of six algorithms (BFS, DFS, IDS, UCS, Greedy, A*) with Cost, Steps, Taken out and Max frontier, plus a line about the abstraction.
- **Say:** "Six search algorithms, same garage, same car. Cost is how expensive the drive is, 'taken out' is how many states the algorithm had to examine."

### Step 1.2: run A* (45 s)

- **Click:** the row that says `A*` in that table.
- **What appears:** blue squares spread across the garage one batch at a time (the states A* examined), then a yellow car drives the dashed teal path to a free spot. The hint line under the table counts the states for you.
- **Say:** "The blue is the work: every state A* looked at. Then the car drives the path it chose."
- **Say (the search number):** "A* and UCS find the same cost here, but A* examines fewer states: on the garage we measured, 69 against 104 for the same optimal cost of 30."

### Step 1.3: the utility agent (45 s)

- **Click:** the `Best spot` tab.
- **What appears:** the top five free spots, each with drive cost, walking distance and a utility value, best first. The car starts driving to the first one immediately.
- **Say:** "This is not a search for any spot, it is a choice between spots: utility is minus the drive cost plus twice the walk to the lift. The car takes the best one."

---

## Case 2: the hard one (3 minutes)

The harder case: the goal is far away, then twelve cars compete for twelve spots, then the world changes while the car drives.

### Step 2.1: the race to the farthest spot (60 s)

- **Click:** the `Race` tab.
- **What appears:** three small maps side by side, BFS, UCS and A*. Under each one a counter goes up ("N taken out") and ends with "cost X ✔".
- **Say:** "Same start, same destination, the farthest free spot, so the search has real work to do. Watch the counters: BFS and UCS examine the most, A* the fewest, and all three end on the same cost here."
- **Say (if asked why):** "BFS counts steps, not cost, so on a garage where the short route is also the congested one it can come back more expensive. UCS is optimal but blind. A* adds the heuristic and stops earlier."

### Step 2.2: twelve cars, twelve spots (60 s)

- **Click:** the `Genetic (S7)` tab.
- **What appears:** "First come, first served: 943" and "Genetic algorithm: 449", a curve of the best cost per generation, and a table of all twelve cars with the spot each one got. The garage on the left fills up with the assignment.
- **Say (the assignment number):** "Twelve cars and exactly twelve free spots, mixed drivers: eight regular, two who need an accessible spot, two electric. First come, first served costs 943; the genetic algorithm costs 449. Same cars, same spots, better assignment."
- **Say (why it matters):** "First come, first served gives the nearest spot to whoever arrives first, so a later car that needs an accessible spot is pushed to the far floor. The genetic algorithm looks at all twelve at once."

### Step 2.3: the flourish, if time allows (60 s)

The world changes while the car is driving, and the agent re-plans. This is the strongest 30 seconds in the demo; use it if Case 2 is running ahead.

- **Click:** the `Best spot` tab again.
- **Set:** the second dropdown in the toolbar, "Click edits", to `lane: closed`.
- **Click:** any lane cell on the dashed path the car is following, before the car reaches the end.
- **What appears:** the car stops, the table redraws with "Re-planned from the current position", and the car immediately drives a new path around the closed cell.
- **Say:** "The map changed under it. It does not keep driving into a wall: it re-plans from where it is now."
- **Then set** "Click edits" back to `spot: free / taken` so you do not close more lanes by accident.

---

## The two numbers to say out loud

| What | Number | Where it comes from |
|------|--------|---------------------|
| Search comparison | A* 69 states against UCS 104, same optimal cost 30 | `python make_results.py`, and the Race tab live |
| Genetic algorithm against first come, first served | 449 against 943 on a full garage | The Genetic tab, same every time |

The search numbers in the Race tab move a little between runs because the garage is random, so read them off the screen and say "same cost, fewer states". The 449 and 943 of the genetic tab are fixed: that garage is built the same way every time.

---

## If something goes wrong

| Problem | What to do |
|---------|------------|
| The browser says the site cannot be reached | The server window is not running. Double-click `run.bat` again and wait two seconds. |
| `OSError: [Errno 98] Address already in use` | Another copy is already running: just open `http://localhost:8000`. Or run `python server.py 8001` and open `http://localhost:8001`. |
| The Agents tab sits on "Running 500 identical worlds..." | `results/agents.json` is missing, so it is computing. It takes about 25 seconds. Do not click it twice; a second click waits for the first. Skip the tab in the live demo. |
| A tab shows "Error: ..." | The garage on screen was edited into something impossible, for example every spot of the chosen driver type closed. Press "New cars" and run the tab again. |
| Nothing animates after a click | Click the algorithm row again; the animation restarts. If it still does not, press Ctrl+F5 to reload the page. |
| You changed the code before the discussion | Press Ctrl+F5. The server serves the HTML file fresh; only Python changes need a restart of the window. |

## After the demo

The four individual questions come next (what the project does, which AI technique and where, what you built yourself, how it works inside the project). `docs/DISCUSSION-QA.md` has the answers and the part of the code each team member should be able to point at.
