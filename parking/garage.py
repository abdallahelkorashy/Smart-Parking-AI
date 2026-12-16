"""S3: the garage (the world) and ParkingProblem (its formulation).

State  : (floor, row, col)
Actions: Up, Down, Left, Right, RampUp, RampDown
Goal   : a free parking spot that suits the driver
Cost   : lane 1, congested lane 3 (the 'mud' of S3), ramp 5

The garage has several entrances (X) and several exits (O), on the four corners of
each floor: a real garage is not a single door. A car may start at any entrance, so
the problem has several start states and the search seeds its frontier with all of them.

The ramp R is a real vertical transition, not a copy of the same cell one floor up: a
car that takes it comes out at the opposite end of the ramp row on the other floor, so
changing floor costs 5 and moves the car across the floor as well. The lift L carries
people, not cars: it is walkable and counts for walking distance, but a car may not
drive into it.
"""
import math

from .problem import Problem

# X entrance, O exit, L lift (pedestrian exit), R ramp, . lane, M congestion, # wall
# P regular spot, H accessible spot, E electric-charging spot
LAYOUT = [
    # Gates sit on the corners, on a lane that runs along the top edge and on one that
    # runs along the bottom edge, so a car enters and leaves from opposite sides of the
    # floor and no single side carries all the traffic.
    ["X................O",
     ".PPP.PPP.PPP.PPP..",
     ".PPP.PPP.PPP.PPP..",
     "..MMM...........R.",
     ".HHP.PPP.PPP.PEE..",
     ".PPP.###.PPP.PPP..",
     "L...........L.....",
     ".PPP.PPP.PPP.PPP..",
     "O................X"],
    # Floor 1 is the mirror image of floor 0: a car that comes up the ramp meets a gate
    # straight ahead instead of driving the length of the floor to find one.
    ["O................X",
     ".PPP.PPP.PPP.PPP..",
     ".PPP.PPP.PPP.PPP..",
     "..MMM...........R.",
     ".HHP.PPP.PPP.PEE..",
     ".PPP.###.PPP.PPP..",
     "L...........L.....",
     ".PPP.PPP.PPP.PPP..",
     "X................O"],
]
DIRECTIONS = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
SPOTS = "PHE"
DRIVERS = {"regular": "P", "accessible": "HP", "electric": "EP"}
RAMP_COST, MUD_COST = 5, 3


class Garage:
    def __init__(self, layout=None, occupied=()):
        self.layout = [list(floor) for floor in (layout or LAYOUT)]
        self.occupied = {tuple(s) for s in occupied}
        self.entrances = self.find("X")
        self.exits = self.find("O")
        self.lifts = self.find("L")
        # older code (and the duel) talks about one entrance; keep that name working
        self.entrance = self.entrances[0] if self.entrances else (0, 0, 0)

    def cell(self, s):
        f, r, c = s
        return self.layout[f][r][c]

    def inside(self, s):
        f, r, c = s
        return (0 <= f < len(self.layout) and 0 <= r < len(self.layout[f])
                and 0 <= c < len(self.layout[f][r]))

    def find(self, letters):
        return [(f, r, c) for f, floor in enumerate(self.layout)
                for r, row in enumerate(floor)
                for c, ch in enumerate(row) if ch in letters]

    def free_spots(self, driver="regular"):
        return [s for s in self.find(DRIVERS[driver]) if s not in self.occupied]

    def ramp_arrival(self, s, df):
        """Where a car comes out after taking the ramp from s: the same row, on the
        other floor, at the opposite column. None when there is no such floor."""
        f, r, c = s
        if not 0 <= f + df < len(self.layout):
            return None
        return (f + df, r, len(self.layout[f + df][r]) - 1 - c)

    def ramp_links(self):
        """Every legal ramp move as (entry, arrival), read from the current layout."""
        links = []
        for f, r, c in self.find("R"):
            for df in (1, -1):
                n = self.ramp_arrival((f, r, c), df)
                if n is not None and self.inside(n) and self.cell(n) not in SPOTS + "#L":
                    links.append(((f, r, c), n))
        return links

    def neighbours(self, s):
        """All geometrically adjacent cells as (action, cell)."""
        f, r, c = s
        for name, (dr, dc) in DIRECTIONS.items():
            n = (f, r + dr, c + dc)
            if self.inside(n):
                yield name, n
        if self.cell(s) == "R":
            for name, df in (("RampUp", 1), ("RampDown", -1)):
                n = self.ramp_arrival(s, df)
                if n is not None and self.inside(n) and self.cell(n) not in SPOTS + "#L":
                    yield name, n

    def step_cost(self, s, n):
        if s[0] != n[0]:
            return RAMP_COST
        return MUD_COST if self.cell(n) == "M" else 1

    def walk_distances(self):
        """Walking distance from every cell to the nearest lift (people may cross spots)."""
        dist = {l: 0 for l in self.lifts}
        queue = list(self.lifts)
        for s in queue:
            f, r, c = s
            for df, dr, dc in ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                n = (f + df, r + dr, c + dc)
                if self.inside(n) and self.cell(n) != "#" and n not in dist:
                    dist[n] = dist[s] + 1
                    queue.append(n)
        return dist


class ParkingProblem(Problem):
    """Several entrances means several start states: the search seeds its frontier
    with all of them and returns the cheapest path from whichever entrance wins."""

    def __init__(self, garage, driver="regular", start=None, goal=None, starts=None):
        self.garage = garage
        if starts is not None:
            self.initial_states = [tuple(s) for s in starts]
        elif start is not None:
            self.initial_states = [tuple(start)]
        else:
            self.initial_states = [tuple(s) for s in garage.entrances]
        self.initial_state = self.initial_states[0]
        self.ramps = garage.ramp_links()
        self.goals = set(garage.free_spots(driver))
        if goal is not None:
            self.goals &= {tuple(goal)}

    def can_enter(self, n):
        ch = self.garage.cell(n)
        if ch == "L":                        # the lift carries people, not cars
            return False
        if ch in SPOTS:                      # cars never drive *through* a spot
            return n in self.goals
        return ch != "#"

    def actions(self, state):
        return [a for a, n in self.garage.neighbours(state) if self.can_enter(n)]

    def result(self, state, action):
        f, r, c = state
        if action.startswith("Ramp"):
            return self.garage.ramp_arrival(state, 1 if action == "RampUp" else -1)
        dr, dc = DIRECTIONS[action]
        return (f, r + dr, c + dc)

    def is_goal(self, state):
        return state in self.goals

    def action_cost(self, state, action, next_state):
        return self.garage.step_cost(state, next_state)

    def h(self, state):
        """S5: the cheapest relaxed estimate over all goals. It ignores walls and
        congestion, so it never overestimates: admissible."""
        return min((self.h_to(state, g) for g in self.goals), default=0)

    def h_to(self, state, target):
        """Admissible estimate from a state to one target cell.

        On the same floor it is the Manhattan distance. On the other floor it is the
        Manhattan distance to a ramp, plus the ramp's own cost, plus the Manhattan
        distance from the cell the ramp comes out at. Before the ramp crossed the
        floor, `RAMP_COST * |floor difference|` was enough; now that a ramp move also
        moves the car to the opposite end of the ramp row, that older estimate could
        overestimate and break A*'s optimality.
        """
        f, r, c = state
        gf, gr, gc = target
        if gf == f:
            return abs(r - gr) + abs(c - gc)
        best = math.inf
        for (sf, sr, sc), (af, ar, ac) in self.ramps:
            if sf == f:
                best = min(best, abs(r - sr) + abs(c - sc) + RAMP_COST
                           + abs(ar - gr) + abs(ac - gc))
        return best if best < math.inf else 0
