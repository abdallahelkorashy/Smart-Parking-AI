"""Run:  python server.py   then open http://localhost:8000  (standard library only)."""
import json
import random
import sys
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path

from parking.abstraction import DecisionProblem
from parking.adversarial import ParkingDuel, play, rival_start
from parking.agents import UtilityBasedAgent, compare
from parking.garage import Garage, ParkingProblem, LAYOUT
from parking.genetic import Assignment, evolve_best
from parking.lab import (alphabeta_trace, genetic_example, heuristic_experiment,
                         inflated_map, trace_best_first)
from parking.problem import SLIDE_MAP
from parking.search import ALGORITHMS, ucs
from parking.traffic import simulate

WEB = Path(__file__).parent / "web"


def world(data):
    return Garage(data.get("layout"), data.get("occupied", []))


def api_init(data):
    g = Garage()
    spots = g.find("PHE")
    return {"layout": LAYOUT, "entrance": g.entrance, "entrances": g.entrances,
            "exits": g.exits, "occupied": random.sample(spots, int(len(spots) * 0.85))}


def api_search(data):
    g = world(data)
    driver = data.get("driver", "regular")
    p = ParkingProblem(g, driver, start=data.get("start"))
    if data.get("far"):                       # race to the most distant free spot
        costs = {s: ucs(ParkingProblem(g, driver, goal=s)).cost for s in p.goals}
        reachable = [s for s in costs if costs[s] is not None]
        if reachable:
            p = ParkingProblem(g, driver, goal=max(reachable, key=costs.get))
    results = {}
    for name, run in ALGORITHMS.items():
        r = run(p)
        results[name] = {"path": r.path, "cost": r.cost, "explored": r.explored[:3000],
                         "taken": len(r.explored), "memory": r.max_frontier,
                         "start": r.start}
    r = ucs(DecisionProblem(p))
    abstract = {"cost": r.cost, "taken": len(r.explored), "path": r.path}
    return {"results": results, "abstract": abstract}


def api_best(data):
    g = world(data)
    agent = UtilityBasedAgent(data.get("driver", "regular"))
    return {"options": agent.rank(g, tuple(data.get("start") or g.entrance))[:5]}


RESULTS = Path(__file__).parent / "results"
AGENT_FILE = RESULTS / "agents.json"

# The 500-world comparison takes about 25 s on a laptop, so it is computed once per
# driver, kept in memory and persisted in results/agents.json (make_results.py writes
# the committed copy, so the tab normally reads it from disk and never computes).
_AGENTS = {}
_AGENT_LOCK = threading.Lock()


def cached_agents(driver):
    """Rows from results/agents.json, or None when that file is missing or has no entry."""
    try:
        return json.loads(AGENT_FILE.read_text())["agents"][driver] or None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def save_agents(driver, rows):
    """Persist a freshly computed comparison; a read-only checkout must not break the tab."""
    try:
        RESULTS.mkdir(exist_ok=True)
        AGENT_FILE.write_text(json.dumps({"episodes": 500, "fill": 0.85,
                                          "agents": {driver: rows}}, indent=2) + "\n")
    except OSError:
        pass


def api_agents(data):
    driver = data.get("driver", "regular")
    rows = _AGENTS.get(driver)
    if rows is not None:                     # already in memory: instant
        return {"rows": rows}
    with _AGENT_LOCK:                        # one run at a time: a second click waits for the
        if driver not in _AGENTS:            # first instead of starting a second 25 s run
            rows = cached_agents(driver)
            if rows is None:
                rows = compare(500, driver)
                save_agents(driver, rows)
            _AGENTS[driver] = rows
    return {"rows": _AGENTS[driver]}


def warm_agents():
    """Load the committed comparison in the background so the tab opens instantly."""
    time.sleep(1)            # let the page load first
    try:
        api_agents({"driver": "regular"})
    except Exception:        # a warm-up must never take the server down
        pass


def api_duel(data):
    g = world(data)
    driver = data.get("driver", "regular")
    free = g.free_spots(driver)
    walk = g.walk_distances()
    contested = sorted((s for s in free if s[0] == 0), key=lambda s: walk[s])[:3]
    me = g.entrance
    rival = rival_start(g, me, contested)
    out = play(ParkingDuel(g, me, rival, contested, driver), depth=int(data.get("depth", 6)))
    out["contested"] = contested
    return out


def busy_garage(garage, cars):
    """A full garage with exactly as many free spots as cars, keeping a mix of types.

    The assignment problem only matters when spots are scarce: with plenty of free
    spots, first-come-first-served is already optimal and the GA can only tie it.
    Here an early car that takes the nearest spot pushes a later car far away, which
    is the situation the genetic algorithm is there to fix.
    """
    layout = garage.layout
    cells = [(f, r, c) for f in range(len(layout))
             for r in range(len(layout[f])) for c in range(len(layout[f][r]))]
    kind = lambda s: layout[s[0]][s[1]][s[2]]
    rng = random.Random(5)
    free = []
    for letter, share in (("H", 2), ("E", 2)):          # keep some special spots free
        pool = [s for s in cells if kind(s) == letter]
        rng.shuffle(pool)
        free += pool[:share]
    pool = [s for s in cells if kind(s) == "P"]
    rng.shuffle(pool)
    free += pool[:len(cars) - len(free)]
    garage.occupied = {s for s in cells if kind(s) in "PHE"} - set(free)
    return garage


def api_genetic(data):
    cars = ["regular"] * 8 + ["accessible"] * 2 + ["electric"] * 2
    random.Random(3).shuffle(cars)
    garage = busy_garage(world(data), cars)
    problem = Assignment(garage, cars)
    best = evolve_best(problem, runs=8)
    return {**best, "drivers": cars, "occupied": sorted(garage.occupied), "runs": 8}


def api_traffic(data):
    return {"frames": simulate(world(data), seed=random.randrange(10**6),
                               reserve=bool(data.get("reserve", True)))}


BENCHMARK_FILE = RESULTS / "benchmark.json"


def api_benchmark(data):
    """The committed benchmark over random garages (benchmark.py writes it)."""
    try:
        return json.loads(BENCHMARK_FILE.read_text())
    except (OSError, ValueError) as e:
        return {"error": f"run python benchmark.py first ({e})"}


def api_lab(data):
    traces = {m: trace_best_first(SLIDE_MAP, m) for m in ("UCS", "Greedy", "A*")}
    traces["A* (h(D) = 9)"] = trace_best_first(inflated_map(D=9), "A*")
    return {"traces": traces,
            "alphabeta": alphabeta_trace([[[3, 5], [6, 9]], [[1, 2], [0, -1]]]),
            "genetic": genetic_example(), "heuristics": heuristic_experiment(world(data))}


ROUTES = {"/api/lab": api_lab, "/api/traffic": api_traffic, "/api/benchmark": api_benchmark,
          "/api/init": api_init, "/api/search": api_search, "/api/best": api_best,
          "/api/agents": api_agents, "/api/duel": api_duel, "/api/genetic": api_genetic}


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        route = ROUTES.get(self.path)
        if not route:
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            body, status = route(json.loads(self.rfile.read(length) or b"{}")), 200
        except Exception as e:                       # report the problem to the page
            body, status = {"error": str(e)}, 400
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        try:
            self.wfile.write(raw)
        except ConnectionError:               # the browser left (changed tab): nothing to do
            pass

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    threading.Thread(target=warm_agents, daemon=True).start()
    print(f"Smart Parking is running on http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(WEB))).serve_forever()
